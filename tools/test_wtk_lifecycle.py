"""Contract checks for safe transient feature cleanup."""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def make_feature(root: Path, name: str = "fixture") -> Path:
    validator = root / ".agents" / "skills" / "wtk-lean" / "scripts" / "validate_verification.py"
    validator.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / ".agents/skills/wtk-lean/scripts/validate_verification.py", validator)
    shutil.copy2(ROOT / ".agents/skills/wtk-lean/scripts/native_evidence.py", validator.parent / "native_evidence.py")
    target = root / ".specs" / "features" / name
    target.mkdir(parents=True)
    fixtures = ROOT / ".agents" / "skills" / "wtk-lean" / "scripts" / "fixtures"
    for filename in ("plan.md", "checks.md", "verification.md", "proofs.md"):
        shutil.copy2(fixtures / filename, target / filename)
    return target


def tree_state(root: Path) -> dict[Path, tuple[str, bytes | str | None]]:
    if root.is_symlink():
        return {Path("."): ("symlink", str(root.readlink()))}
    if root.is_file():
        return {Path("."): ("file", root.read_bytes())}
    state: dict[Path, tuple[str, bytes | str | None]] = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_symlink():
            state[relative] = ("symlink", str(path.readlink()))
        elif path.is_file():
            state[relative] = ("file", path.read_bytes())
        elif path.is_dir():
            state[relative] = ("directory", None)
    return state


def load_module():
    import importlib.util

    path = ROOT / ".agents/skills/wtk-ship/scripts/close_feature.py"
    spec = importlib.util.spec_from_file_location("close_feature", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


class WtkLifecycleTests(unittest.TestCase):
    def test_cleanup_waits_for_required_promotions(self) -> None:
        module = load_module()
        root = Path(tempfile.mkdtemp())
        outside = Path(tempfile.mkdtemp())
        try:
            target = make_feature(root)
            (target / "target-sentinel").write_bytes(b"target sentinel")
            (outside / "outside-sentinel").write_bytes(b"outside sentinel")
            before_target = tree_state(target)
            before_outside = tree_state(outside)
            with self.assertRaisesRegex(ValueError, "promotion receipt is required"):
                module.close_feature(root, "fixture")
            self.assertEqual(tree_state(target), before_target)
            self.assertEqual(tree_state(outside), before_outside)
        finally:
            shutil.rmtree(root)
            shutil.rmtree(outside)

    def test_verified_feature_is_deleted(self) -> None:
        module = load_module()
        root = Path(tempfile.mkdtemp())
        try:
            target = make_feature(root)
            (root / "AGENTS.md").write_text("## wtk-settings\n\n- deep review: on demand\n", encoding="utf-8")
            module.close_feature(root, "fixture", promoted=True, no_review_on_demand=True)
            self.assertFalse(target.exists())
            self.assertTrue(not (root / ".specs" / "features").exists() or (root / ".specs" / "features").is_dir())
        finally:
            shutil.rmtree(root)

    def test_cleanup_fails_closed_without_review_state(self) -> None:
        module = load_module()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = make_feature(root)
            before = tree_state(target)
            with self.assertRaisesRegex(ValueError, "--review-state is required"):
                module.close_feature(root, "fixture", promoted=True)
            self.assertEqual(tree_state(target), before)

            with self.assertRaisesRegex(ValueError, "deep review: on demand"):
                module.close_feature(root, "fixture", promoted=True, no_review_on_demand=True)
            self.assertEqual(tree_state(target), before)

            (root / "AGENTS.md").write_text("## wtk-settings\n\n- deep review: on demand\n", encoding="utf-8")
            review_state = root / ".wtk-deep-review" / "fixture" / "state.json"
            review_state.parent.mkdir(parents=True)
            review_state.write_text(json.dumps({"rounds": [{"n": 1, "verdict": "REWORK"}]}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Deep Review state exists"):
                module.close_feature(root, "fixture", promoted=True, no_review_on_demand=True)
            self.assertEqual(tree_state(target), before)

    def test_review_gate_before_deletion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = make_feature(root)
            state = root / "state.json"
            script = ROOT / ".agents/skills/wtk-ship/scripts/close_feature.py"

            def git(*args):
                return subprocess.check_output(
                    ["git", "-c", "user.name=fixture", "-c", "user.email=test@example.com",
                     "-c", "commit.gpgsign=false", *args], cwd=root, text=True,
                ).strip()

            def close(error=None):
                before = tree_state(target)
                result = subprocess.run(
                    [sys.executable, str(script), "fixture", "--root", str(root),
                     "--promoted", "--review-state", state.name], capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 1 if error else 0, result.stderr)
                if error:
                    self.assertIn(error, result.stderr)
                    self.assertEqual(tree_state(target), before)
                else:
                    self.assertFalse(target.exists())

            git("init", "-q")
            lessons = root / ".specs/LESSONS.md"
            lessons.write_text("original")
            git("add", ".")
            git("commit", "-qm", "initial")
            head = git("rev-parse", "HEAD")
            for name, field in (("verification.md", "verified_sha"), ("proofs.md", "**HEAD**")):
                path = target / name
                path.write_text(re.sub(rf"(?m)^{re.escape(field)}: .*", f"{field}: {head}", path.read_text()))
            reviewed = {"head": head, "verdict": "SHIP", "n": 1}
            close("state.json")
            state.write_text(json.dumps({"rounds": [reviewed, dict(reviewed, n=2, verdict="REWORK")]}))
            close("latest Deep Review round must be SHIP")
            tree = git("rev-parse", "HEAD^{tree}")
            state.write_text(json.dumps({"rounds": [dict(reviewed, head=tree)]}))
            close("Deep Review head is not a commit")
            state.write_text(json.dumps({"rounds": [reviewed]}))
            lessons.write_text("promoted")
            git("commit", "-qam", "promote outside feature")
            close("Deep Review does not cover")
            reviewed["head"] = git("rev-parse", "HEAD")
            state.write_text(json.dumps({"rounds": [reviewed]}))
            git("mv", ".specs/LESSONS.md", ".specs/features/fixture/notes.md")
            git("commit", "-qm", "move into feature")
            close("Deep Review does not cover")
            reviewed["head"] = git("rev-parse", "HEAD")
            # Real render_review.py dict-keyed ledger: open Major defect blocks; open Major advisory does not.
            state.write_text(json.dumps({
                "rounds": [reviewed],
                "ledger": {"fp-1": {"status": "open", "severity": "major", "result_kind": "defect"}},
            }))
            close("open Critical or Major")
            state.write_text(json.dumps({
                "rounds": [reviewed],
                "ledger": {"fp-2": {"status": "open", "severity": "major", "result_kind": "advisory"}},
            }))
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as external:
                external.write(json.dumps({"rounds": [reviewed]}))
                external_path = Path(external.name)
            try:
                before = tree_state(target)
                escape = subprocess.run(
                    [sys.executable, str(script), "fixture", "--root", str(root),
                     "--promoted", "--review-state", str(external_path)], capture_output=True, text=True,
                )
                self.assertEqual(escape.returncode, 1, escape.stderr)
                self.assertIn("must remain inside --root", escape.stderr)
                self.assertEqual(tree_state(target), before)
            finally:
                external_path.unlink(missing_ok=True)
            (root / "dirty.txt").write_text("uncommitted", encoding="utf-8")
            close("uncommitted changes outside")
            (root / "dirty.txt").unlink()
            (target / "notes.md").write_text("transient")
            git("commit", "-qam", "feature-only update")
            close()

    def test_untracked_specs_feature_dir_passes_and_on_demand_checks_dirty_tree(self) -> None:
        module = load_module()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(
                    ["git", "-c", "user.name=fixture", "-c", "user.email=test@example.com",
                     "-c", "commit.gpgsign=false", *args], cwd=root, text=True,
                ).strip()

            git("init", "-q")
            (root / "AGENTS.md").write_text("## wtk-settings\n\n- deep review: on demand\n", encoding="utf-8")
            (root / "app.py").write_text("x = 1\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "initial")
            head = git("rev-parse", "HEAD")

            # Create .specs/ entirely untracked (no files under .specs/ tracked yet).
            target = make_feature(root)
            for name, field in (("verification.md", "verified_sha"), ("proofs.md", "**HEAD**")):
                path = target / name
                path.write_text(re.sub(rf"(?m)^{re.escape(field)}: .*", f"{field}: {head}", path.read_text()))
            # Uncommitted change outside .specs/ must fail even under --no-review-on-demand.
            (root / "app.py").write_text("x = 2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "uncommitted changes outside"):
                module.close_feature(root, "fixture", promoted=True, no_review_on_demand=True)
            (root / "app.py").write_text("x = 1\n", encoding="utf-8")
            # Untracked validator/feature files under .specs/features/fixture/ must NOT false-positive;
            # commit the test-scaffolded validator under .agents/ so only .specs/features/fixture/ is untracked.
            git("add", ".agents")
            git("commit", "-qm", "add validator")
            head = git("rev-parse", "HEAD")
            for name, field in (("verification.md", "verified_sha"), ("proofs.md", "**HEAD**")):
                path = target / name
                path.write_text(re.sub(rf"(?m)^{re.escape(field)}: .*", f"{field}: {head}", path.read_text()))
            state = root / "state.json"
            state.write_text(json.dumps({"rounds": [{"head": head, "verdict": "SHIP", "n": 1}], "ledger": {}}))
            module.close_feature(root, "fixture", promoted=True, review_state=Path("state.json"))
            self.assertFalse(target.exists())

    def test_cleanup_refuses_unsafe_states(self) -> None:
        module = load_module()
        cases = (
            (
                "missing verification",
                lambda target, outside: (target / "verification.md").unlink(),
                "verification.md is required",
                "fixture",
            ),
            (
                "failed verification",
                lambda target, outside: (target / "verification.md").write_text(
                    (target / "verification.md").read_text(encoding="utf-8").replace(
                        "**Verdict**: PASS", "**Verdict**: FAIL", 1
                    ),
                    encoding="utf-8",
                ),
                "verdict is FAIL",
                "fixture",
            ),
            (
                "profile mismatch",
                lambda target, outside: (target / "verification.md").write_text(
                    (target / "verification.md").read_text(encoding="utf-8").replace(
                        "**Profile**: standard", "**Profile**: light", 1
                    ),
                    encoding="utf-8",
                ),
                "checks.md was approved under",
                "fixture",
            ),
            (
                "pending checks",
                lambda target, outside: (target / "checks.md").unlink(),
                "checks.md is required",
                "fixture",
            ),
            (
                "symlink target",
                lambda target, outside: (
                    shutil.rmtree(target),
                    target.symlink_to(outside, target_is_directory=True),
                ),
                "must not be a symlink",
                "fixture",
            ),
            (
                "path escape",
                lambda target, outside: None,
                "feature must be a lowercase slug",
                "../outside",
            ),
        )
        for name, mutate, message, feature in cases:
            with self.subTest(name=name):
                root = Path(tempfile.mkdtemp())
                outside = Path(tempfile.mkdtemp())
                try:
                    target = make_feature(root)
                    (target / "target-sentinel").write_bytes(b"target sentinel")
                    (outside / "outside-sentinel").write_bytes(b"outside sentinel")
                    mutate(target, outside)
                    before_target = tree_state(target)
                    before_outside = tree_state(outside)
                    with self.assertRaisesRegex(ValueError, message):
                        module.close_feature(root, feature, promoted=True)
                    self.assertEqual(tree_state(target), before_target)
                    self.assertEqual(tree_state(outside), before_outside)
                finally:
                    shutil.rmtree(root)
                    shutil.rmtree(outside)

    def test_cleanup_validates_the_intended_feature_directory(self) -> None:
        module = load_module()
        root = Path(tempfile.mkdtemp())
        try:
            target = make_feature(root)
            (target / "target-sentinel").write_bytes(b"target sentinel")
            (target / "verification.md").write_text(
                "# Verification\n\nVerdict: FAIL\nProfile: standard\nRound: initial\n\nEvidence: checks.md:1\n",
                encoding="utf-8",
            )
            decoy = root / "fixture"
            decoy.mkdir()
            fixtures = ROOT / ".agents" / "skills" / "wtk-lean" / "scripts" / "fixtures"
            for filename in ("checks.md", "verification.md"):
                shutil.copy2(fixtures / filename, decoy / filename)
            (decoy / "decoy-sentinel").write_bytes(b"decoy sentinel")
            before_target = tree_state(target)
            before_decoy = tree_state(decoy)
            with self.assertRaisesRegex(ValueError, "verdict is FAIL"):
                module.close_feature(root, "fixture", promoted=True)
            self.assertEqual(tree_state(target), before_target)
            self.assertEqual(tree_state(decoy), before_decoy)
        finally:
            shutil.rmtree(root)

    def test_unrequested_legacy_feature_is_untouched(self) -> None:
        module = load_module()
        root = Path(tempfile.mkdtemp())
        try:
            (root / "AGENTS.md").write_text("## wtk-settings\n\n- deep review: on demand\n", encoding="utf-8")
            legacy = make_feature(root, "legacy-pending")
            before = {path.relative_to(legacy): path.read_bytes() for path in legacy.rglob("*") if path.is_file()}
            make_feature(root, "fixture")
            module.close_feature(root, "fixture", promoted=True, no_review_on_demand=True)
            after = {path.relative_to(legacy): path.read_bytes() for path in legacy.rglob("*") if path.is_file()}
            self.assertEqual(after, before)
        finally:
            shutil.rmtree(root)


if __name__ == "__main__":
    unittest.main()
