"""Regression tests for the pinned TLC Lean validators and commit contract."""

from __future__ import annotations

import ast
import base64
import contextlib
import io
import json
import os
import re
import shutil
import tempfile
import unittest
import unittest.mock
import subprocess
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parents[1] / ".agents/skills/wtk-lean/scripts"
sys.path.insert(0, str(SCRIPTS))

import check_commit  # noqa: E402
import validate_checks  # noqa: E402
import check_proofs  # noqa: E402
import validate_plan  # noqa: E402
import validate_verification  # noqa: E402
import workflow_route  # noqa: E402

FIXTURES = SCRIPTS / "fixtures"
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aGv0AAAAASUVORK5CYII=")


def scaffold(root: Path, *, ui: bool = False) -> Path:
    feature = root / ".specs/features/fixture"
    feature.mkdir(parents=True)
    for name in ("request.md", "plan.md", "checks.md", "verification.md", "proofs.md"):
        body = (FIXTURES / name).read_text(encoding="utf-8")
        if ui:
            body = body.replace("Profile: standard", "Profile: ui").replace("**Profile**: standard", "**Profile**: ui")
            if name == "verification.md":
                body += "\n" + (FIXTURES / "visual.md").read_text(encoding="utf-8")
        (feature / name).write_text(body, encoding="utf-8")
    if ui:
        (feature / "screens.md").write_text((FIXTURES / "screens.md").read_text(encoding="utf-8"), encoding="utf-8")
        for name in ("reference.png", "full.png", "viewport.png"):
            (feature / name).write_bytes(PNG)
    return feature


def run_gate(root: Path, gate: str, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / f"{gate}.py"), "fixture", "--root", str(root), "--strict", *extra],
        capture_output=True, text=True,
    )


def run_script(root: Path, script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / f"{script}.py"), *args, "--root", str(root)],
        capture_output=True, text=True,
    )


def commit_all(root: Path) -> str:
    """Make `root` a git repository with everything committed; return its short HEAD."""
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run([*git, "commit", "-q", "-m", "chore: fixture"], cwd=root, check=True)
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


PROOF_CHECKS = """# Proof fixture checks

Profile: standard
Run g: printf 'x\\n' >> .specs/count-g.log; printf '\\033[32mPASS\\033[0m alpha\\n'; echo PASS beta; echo PASS; echo gamma
Plan: n/a

## Checks

**C1** - alpha passes (AC 1)
Proof: run g | PASS alpha

**C2** - beta passes (AC 2)
Proof: run g | PASS beta

**C3** - a lone command passes (AC 3)
Proof: `printf 'x\\n' >> .specs/count-lone.log`
"""


FIXTURE_SHA = "e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3"
# A locale that cannot hold non-ASCII text, with Python's own UTF-8 rescue switched off.
C_LOCALE = {**os.environ, "LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}


def full_head(root: Path) -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


AUDIT_LINE = "**Persistence audit**: persistence-audit.md"
AUDIT_HOLDS = "| `src/orders.py:12` | N+1 | measured | `run orders`: 3 queries at 10 items, 3 at 100 | holds | - |"
AUDIT_RACE = "| `src/stock.py:30` | lost update | measured | two connections, 20 runs | holds - no loss in 20 runs | - |"
AUDIT_UNPROVEN = "| `src/report.py:8` | plan | static | no plan command | unproven - no plan command | - |"
AUDIT_FAILS = "| `src/orders.py:12` | N+1 | measured | 3 queries at 10 items, 12 at 100 | fails - growth | `Order.includes(:lines)` |"
AUDIT_HEADER = "| Path | Concern | Method | Evidence | Verdict | Proposed fix |\n| --- | --- | --- | --- | --- | --- |"


def audit_text(head: str, rows: list[str], round_value: str = "1", header: str = AUDIT_HEADER) -> str:
    return (f"# Fixture persistence audit\n\n**HEAD**: {head}\n**Round**: {round_value}\n\n{header}\n"
            + "\n".join(rows) + "\n")


def proof_feature(root: Path, checks: str = PROOF_CHECKS) -> Path:
    feature = root / ".specs/features/fixture"
    feature.mkdir(parents=True)
    (feature / "checks.md").write_text(checks, encoding="utf-8")
    return feature


class WorkflowValidatorTests(unittest.TestCase):
    def test_plan_fixture_passes(self) -> None:
        errors, _warnings = validate_plan.check_file(str(FIXTURES / "plan.md"))
        self.assertEqual(errors, [])

    def test_plan_missing_shape_section_is_rejected(self) -> None:
        source = (FIXTURES / "plan.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "plan.md"
            path.write_text(source.replace("## Impact", "## Missing", 1), encoding="utf-8")
            errors, _warnings = validate_plan.check_file(str(path))
        self.assertTrue(any("missing required section: ## Impact" in error for error in errors))

    def test_checks_fixture_passes(self) -> None:
        errors, _warnings, _summary = validate_checks.check_file(str(FIXTURES / "checks.md"))
        self.assertEqual(errors, [])

    def test_checks_missing_proof_is_rejected(self) -> None:
        source = (FIXTURES / "checks.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "checks.md"
            path.write_text(source.replace("Proof:", "No proof:", 1), encoding="utf-8")
            errors, _warnings, _summary = validate_checks.check_file(str(path))
        self.assertTrue(any("has no `Proof:` line" in error for error in errors))

    def test_verification_fixture_passes(self) -> None:
        errors, _warnings = validate_verification._check_feature(str(FIXTURES), "fixture")
        self.assertEqual(errors, [])

    def test_surface_accepts_non_http_interfaces_and_outcomes(self) -> None:
        source = (FIXTURES / "plan.md").read_text(encoding="utf-8")
        http_row = "| `POST /webhooks/provider` | the provider envelope as sent | `{}` · `{error}` | `200`, `409`, `422` |"
        self.assertIn(http_row, source)
        rows = {
            "billing suspend <account>": "| `billing suspend <account>` | account id | summary line | exit `0`, exit `2`, `AccountNotFound` |",
            "billing.subscription_suspended": "| `billing.subscription_suspended` | charge result | event payload | `emitted`, `skipped` |",
        }
        for interface, row in rows.items():
            with self.subTest(interface=interface), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root)
                (feature / "plan.md").write_text(source.replace(http_row, row), encoding="utf-8")
                errors, _warnings = validate_plan.check_file(str(feature / "plan.md"))
                self.assertEqual(errors, [])
                _errors, warnings, _profile = validate_checks.check_file(str(feature / "checks.md"))
                self.assertTrue(any(f"`{interface}`" in warning for warning in warnings), warnings)
                checks = feature / "checks.md"
                checks.write_text(checks.read_text(encoding="utf-8") + f"\nCovers `{interface}`.\n", encoding="utf-8")
                _errors, warnings, _profile = validate_checks.check_file(str(checks))
                self.assertFalse(any(f"`{interface}`" in warning for warning in warnings), warnings)
                empty = source.replace(http_row, row.rsplit("|", 2)[0] + "|  |")
                (feature / "plan.md").write_text(empty, encoding="utf-8")
                errors, _warnings = validate_plan.check_file(str(feature / "plan.md"))
                self.assertTrue(any("Outcomes names no outcome" in error for error in errors), errors)

    def test_surface_rejects_placeholder_outcomes(self) -> None:
        source = (FIXTURES / "plan.md").read_text(encoding="utf-8")
        outcomes = "| `200`, `409`, `422` |"
        for placeholder in ("-", "n/a", "none", "TBD", "`-` · n/a"):
            with self.subTest(placeholder=placeholder), tempfile.TemporaryDirectory() as raw:
                feature = scaffold(Path(raw))
                (feature / "plan.md").write_text(source.replace(outcomes, f"| {placeholder} |"), encoding="utf-8")
                errors, _warnings = validate_plan.check_file(str(feature / "plan.md"))
                self.assertTrue(any("Outcomes names no outcome" in error for error in errors), errors)

    def test_fault_disposition_accepts_only_killed_or_reasoned_survivors(self) -> None:
        source = (FIXTURES / "verification.md").read_text(encoding="utf-8")
        row = "| `app/webhooks/ingest.rb:31` | killed |"
        self.assertIn(row, source)
        cases = {
            "killed": True,
            "equivalent - same result on every input": True,
            "arid - logging only": True,
            "survived": False,
            "no": False,
            "equivalent": False,
            "arid - n/a": False,
        }
        for value, accepted in cases.items():
            with self.subTest(disposition=value), tempfile.TemporaryDirectory() as raw:
                feature = scaffold(Path(raw))
                (feature / "verification.md").write_text(
                    source.replace(row, f"| `app/webhooks/ingest.rb:31` | {value} |"), encoding="utf-8"
                )
                errors, _warnings = validate_verification._check_feature(str(feature), "fixture")
                self.assertEqual(errors == [], accepted, errors)

    def test_checks_rejects_plan_without_approval(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            plan = feature / "plan.md"
            source = plan.read_text(encoding="utf-8")
            plan.write_text(source[:source.index("## Approval")] + source[source.index("## Problem"):], encoding="utf-8")
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("plan.md: no `## Approval` receipt with a non-empty `- Decision:` line", result.stdout)

    def test_checks_only_rejects_missing_approval(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            (feature / "plan.md").unlink()
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("checks.md: no `## Approval` receipt with a non-empty `- Decision:` line", result.stdout)

    PROCEED = "- Decision: proceed - no open question"

    def _proceed_plan(self, root: Path, *, doors: bool = False, edit=lambda source: source) -> subprocess.CompletedProcess:
        """The fixture plan with an agent-written `proceed` decision; its Landing doors removed unless `doors`."""
        feature = scaffold(root)
        plan = feature / "plan.md"
        source = plan.read_text(encoding="utf-8")
        line = next(ln for ln in source.splitlines() if ln.startswith("- Decision:"))
        source = source.replace(line, self.PROCEED)
        if not doors:
            head, rest = source.split("## Landing\n", 1)
            body, tail = rest.split("\n## ", 1)
            kept = [ln for ln in body.splitlines() if not ln.startswith("|")]
            source = head + "## Landing\n" + "\n".join(kept) + "\n## " + tail
        plan.write_text(edit(source), encoding="utf-8")
        return run_gate(root, "validate_checks")

    def test_proceed_is_accepted_with_nothing_for_the_user(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            result = self._proceed_plan(Path(raw))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("proceed", result.stdout)

    def test_proceed_is_refused_beside_a_landing_door(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            result = self._proceed_plan(Path(raw), doors=True)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("`Decision: proceed` is refused because `## Landing` holds a one-way door", result.stdout)
            self.assertIn("record the user's actual decision", result.stdout)

    def test_proceed_is_refused_beside_an_open_question(self) -> None:
        cases = {
            "outcome counts one": (lambda s: s.replace("0 for the user", "1 for the user"), "outcome does not read `0 for the user`"),
            "outcome counts ten": (lambda s: s.replace("0 for the user", "10 for the user"), "outcome does not read `0 for the user`"),
            "outcome missing": (lambda s: s.replace("- Outcome: 1 applied, 0 declined, 0 for the user\n", ""), "outcome does not read `0 for the user`"),
            "outcome counts one decimal": (lambda s: s.replace("0 for the user", "1.0 for the user"), "outcome does not read `0 for the user`"),
            "outcome contradicts itself": (lambda s: s.replace("0 for the user", "1 for the user, was 0 for the user"), "outcome does not read `0 for the user`"),
            "question row": (lambda s: s.replace("| verifier | applied |", "| verifier | question |"), "a plan-review finding is a `question`"),
            "open question row": (lambda s: s.replace("| verifier | applied |", "| verifier | open question |"), "a plan-review finding is a `question`"),
            "question in the last column": (lambda s: s.replace("| verifier | applied | Surface, Landing door 4 |", "| verifier | - | question |"), "a plan-review finding is a `question`"),
        }
        for title, (change, fragment) in cases.items():
            with self.subTest(title), tempfile.TemporaryDirectory() as raw:
                result = self._proceed_plan(Path(raw), edit=change)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(fragment, result.stdout)

    def test_user_decision_is_accepted_beside_a_landing_door(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            scaffold(root)  # the fixture: a user's recorded decision and four Landing doors
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for words in ("proceed, approved by user in comment 7", "User said proceed", "Proceed with both slices"):
            with self.subTest(words), tempfile.TemporaryDirectory() as raw:
                original = self.PROCEED
                try:
                    self.PROCEED = f"- Decision: {words}"
                    result = self._proceed_plan(Path(raw), doors=True)
                finally:
                    self.PROCEED = original
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_proceed_literal_is_matched_however_it_is_dressed(self) -> None:
        for words in (
            "Proceed - no open question",
            "**proceed - no open question**",
            "proceed -  no open question.",
            "proceed - no open questions",
            "proceed \u2014 no open question",
            "auto-proceed - no open question",
        ):
            with self.subTest(words), tempfile.TemporaryDirectory() as raw:
                original = self.PROCEED
                try:
                    self.PROCEED = f"- Decision: {words}"
                    result = self._proceed_plan(Path(raw), doors=True)
                finally:
                    self.PROCEED = original
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("`## Landing` holds a one-way door", result.stdout)

    def test_proceed_blocks_landing_variants_and_declined_blockers(self) -> None:
        cases = {
            "qualified landing heading": (
                lambda s: s.replace("## Landing\n", "## Landing - the one-way doors\n"),
                True,
                "`## Landing` holds a one-way door",
            ),
            "level-3 landing heading": (
                lambda s: s.replace("## Landing\n", "### Landing\n"),
                True,
                "`## Landing` holds a one-way door",
            ),
            "missing landing section": (
                lambda s: s[:s.index("## Landing\n")] + s[s.index("## Criteria\n"):],
                False,
                "`## Landing` is missing or empty",
            ),
            "bullet door in landing": (
                lambda s: s.replace("- Nothing else in this change is hard to reverse", "- Add non-null column `tier`"),
                False,
                "`## Landing` holds a one-way door",
            ),
            "subheading door inside landing": (
                lambda s: s.replace(
                    "- Nothing else in this change is hard to reverse",
                    "- None at API level\n\n### Schema doors\n\n- Add non-null column `tier`",
                ),
                False,
                "`## Landing` holds a one-way door",
            ),
            "declined blocker": (
                lambda s: s.replace("| verifier | applied |", "| verifier | declined - out of scope |"),
                False,
                "a plan-review blocker was `declined`",
            ),
            "user question phrasing": (
                lambda s: s.replace("| verifier | applied |", "| verifier | user question |"),
                False,
                "a plan-review finding is a `question`",
            ),
        }
        for title, (change, doors, fragment) in cases.items():
            with self.subTest(title), tempfile.TemporaryDirectory() as raw:
                result = self._proceed_plan(Path(raw), doors=doors, edit=change)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(fragment, result.stdout)

        # Applied rows whose Changed cell mentions "declined" or "question" must not false-positive.
        with tempfile.TemporaryDirectory() as raw:
            result = self._proceed_plan(
                Path(raw),
                doors=False,
                edit=lambda s: s.replace(
                    "| B-001 replayed delivery has no response code | verifier | applied | Surface, Landing door 4 |",
                    "| B-001 retry on declined card | verifier | applied | Surface (declined card flow, FAQ question copy) |",
                ),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_checks_only_proceed_needs_no_plan_review(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            (feature / "plan.md").unlink()
            checks = feature / "checks.md"
            checks.write_text(checks.read_text(encoding="utf-8") + "\n## Approval\n\n" + self.PROCEED + "\n", encoding="utf-8")
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("proceed", result.stdout)

    def test_checks_accepts_recorded_approval(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("Approval", result.stdout)

    PLAN_REVIEW_ERROR = "plan.md: no `## Plan review` receipt with a non-empty `- Reviewer:` line"

    def test_checks_rejects_plan_without_plan_review(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            plan = scaffold(root) / "plan.md"
            source = plan.read_text(encoding="utf-8")
            plan.write_text(source[:source.index("## Plan review")] + source[source.index("## Approval"):], encoding="utf-8")
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(self.PLAN_REVIEW_ERROR, result.stdout)
            self.assertIn("run `wtk-plan-review` before checks", result.stdout)

    def test_checks_rejects_plan_without_plan_review_despite_reviewer_elsewhere(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            plan = scaffold(root) / "plan.md"
            source = plan.read_text(encoding="utf-8")
            plan.write_text(
                source[:source.index("## Plan review")] + "## Approval\n\n- Reviewer: verifier\n"
                + source[source.index("## Approval") + len("## Approval\n"):], encoding="utf-8",
            )
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(self.PLAN_REVIEW_ERROR, result.stdout)

    def test_checks_rejects_empty_plan_review_reviewer(self) -> None:
        for reviewer in ("- Reviewer:", "- Reviewer:   ", "- Reviewer: -", "- Reviewer: <role>"):
            with self.subTest(reviewer=reviewer), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                plan = scaffold(root) / "plan.md"
                source = plan.read_text(encoding="utf-8")
                line = next(ln for ln in source.splitlines() if ln.startswith("- Reviewer:"))
                plan.write_text(source.replace(line, reviewer), encoding="utf-8")
                result = run_gate(root, "validate_checks")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(self.PLAN_REVIEW_ERROR, result.stdout)
                self.assertIn("run `wtk-plan-review` before checks", result.stdout)

    def test_checks_rejects_self_review_and_incomplete_receipt(self) -> None:
        cases = {
            "self reviewer": (
                lambda s: s.replace("- Reviewer: verifier (fixture-model)", "- Reviewer: self (plan author)"),
                "names a self-review",
            ),
            "missing round": (
                lambda s: s.replace("- Round: 1\n", ""),
                "missing a positive integer `- Round:` line",
            ),
            "missing outcome": (
                lambda s: s.replace("- Outcome: 1 applied, 0 declined, 0 for the user\n", ""),
                "missing a usable `- Outcome:` line",
            ),
        }
        for title, (edit, fragment) in cases.items():
            with self.subTest(title), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                plan = scaffold(root) / "plan.md"
                plan.write_text(edit(plan.read_text(encoding="utf-8")), encoding="utf-8")
                result = run_gate(root, "validate_checks")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(fragment, result.stdout)

    def test_checks_only_needs_no_plan_review(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            baseline_root = Path(raw) / "baseline"
            scaffold(baseline_root)
            baseline = run_gate(baseline_root, "validate_checks").returncode
            root = Path(raw) / "checks-only"
            feature = scaffold(root)
            plan = (feature / "plan.md").read_text(encoding="utf-8")
            receipt = plan[plan.index("## Approval"):plan.index("## Problem")]
            (feature / "plan.md").unlink()
            checks = feature / "checks.md"
            checks.write_text(checks.read_text(encoding="utf-8") + "\n" + receipt, encoding="utf-8")
            self.assertIn("## Intent", checks.read_text(encoding="utf-8"))
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, baseline, result.stdout + result.stderr)
            self.assertNotIn("## Plan review", result.stdout)

    def test_checks_accepts_recorded_plan_review(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            plan = scaffold(root) / "plan.md"
            self.assertIn("## Plan review", plan.read_text(encoding="utf-8"))
            baseline = run_gate(root, "validate_checks")
            self.assertNotIn("## Plan review", baseline.stdout)
            self.assertEqual(baseline.returncode, 0, baseline.stdout + baseline.stderr)

    def test_checks_rejects_missing_request_record(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            (feature / "request.md").unlink()
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("ERROR request.md:", result.stdout)

    def test_checks_rejects_blank_request_record(self) -> None:
        for body in ("", "\n", "  \n\t\n"):
            with self.subTest(body=body), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root)
                (feature / "request.md").write_text(body, encoding="utf-8")
                result = run_gate(root, "validate_checks")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("ERROR request.md:", result.stdout)

    def test_checks_accepts_request_record(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            scaffold(root)
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("request.md", result.stdout)

    def test_checks_rejects_empty_decision(self) -> None:
        for decision in ("- Decision:", "- Decision:   ", "- Decision: <actual user words>", "- Decision: -"):
            with self.subTest(decision=decision), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root)
                plan = feature / "plan.md"
                source = plan.read_text(encoding="utf-8")
                line = next(ln for ln in source.splitlines() if ln.startswith("- Decision:"))
                plan.write_text(source.replace(line, decision), encoding="utf-8")
                result = run_gate(root, "validate_checks")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("non-empty `- Decision:` line", result.stdout)

    def test_proofs_run_each_group_once_and_record_head(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = proof_feature(root)
            head = commit_all(root)
            result = run_script(root, "check_proofs", "fixture")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((root / ".specs/count-g.log").read_text().count("x"), 1)
            self.assertEqual((root / ".specs/count-lone.log").read_text().count("x"), 1)
            report = (feature / "proofs.md").read_text(encoding="utf-8")
            self.assertIn(f"**HEAD**: {head}", report)
            self.assertEqual(report.count("| pass |"), 3, report)

    def test_proofs_match_pass_line_in_order(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = proof_feature(root)
            commit_all(root)
            result = run_script(root, "check_proofs", "fixture")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = (feature / "proofs.md").read_text(encoding="utf-8")
            self.assertIn("| C1: run g / PASS alpha | pass | PASS alpha |", report)  # the ANSI codes are gone

    def test_proofs_unmatched_line_is_no_test_ran(self) -> None:
        for words in ("beta PASS", "PASS gamma", "PASS alphx"):  # out of order, split across lines, renamed
            with self.subTest(words=words), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = proof_feature(root, PROOF_CHECKS.replace("run g | PASS beta", f"run g | {words}"))
                commit_all(root)
                result = run_script(root, "check_proofs", "fixture")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                report = (feature / "proofs.md").read_text(encoding="utf-8")
                self.assertIn(f"| C2: run g / {words} | no test ran |", report)
                self.assertIn("| C1: run g / PASS alpha | pass |", report)

    def test_proofs_failing_lone_proof_fails_and_writes_all_rows(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            checks = PROOF_CHECKS + "\n**C4** - a failing command (AC 4)\nProof: `false`\n\n**C5** - a later command (AC 5)\nProof: `true`\n"
            feature = proof_feature(root, checks)
            commit_all(root)
            result = run_script(root, "check_proofs", "fixture")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = (feature / "proofs.md").read_text(encoding="utf-8")
            self.assertIn("| C4: false | fail | exit 1 |", report)
            self.assertIn("| C5: true | pass | exit 0 |", report)
            self.assertIn("`false` - exit 1", report)  # the output section keeps each run's tail

    def test_proofs_refuse_dirty_tree(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = proof_feature(root)
            commit_all(root)
            (root / "stray.txt").write_text("uncommitted", encoding="utf-8")
            result = run_script(root, "check_proofs", "fixture")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("dirty", result.stderr)
            self.assertFalse((root / ".specs/count-g.log").exists())
            self.assertFalse((feature / "proofs.md").exists())

    def test_proofs_unresolved_feature_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            result = run_script(Path(raw), "check_proofs", "missing")
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_checks_rejects_run_proof_without_group(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            checks = feature / "checks.md"
            source = checks.read_text(encoding="utf-8")
            checks.write_text(source.replace("Proof: run billing | test_failed_charge_suspends = .", "Proof: run ghost | test_failed_charge_suspends = ."), encoding="utf-8")
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("no `Run ghost: <command>` line defines it", result.stdout)
            checks.write_text(source.replace("Proof: run billing | test_failed_charge_suspends = .", "Proof: run billing"), encoding="utf-8")
            result = run_gate(root, "validate_checks")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("names no pass line after `|`", result.stdout)

    def _with_build(self, root: Path, build: str) -> None:
        checks = scaffold(root) / "checks.md"
        source = checks.read_text(encoding="utf-8")
        line = next(ln for ln in source.splitlines() if ln.startswith("Build:"))
        checks.write_text(source.replace(line, build), encoding="utf-8")

    def test_checks_execute_runs_build_once(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._with_build(root, "Build: `printf 'x\\n' >> build.log`")
            result = run_gate(root, "validate_checks", "--execute")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((root / "build.log").read_text().count("x"), 1)
            skipped = run_gate(root, "validate_checks")  # off by default
            self.assertEqual(skipped.returncode, 0, skipped.stdout + skipped.stderr)
            self.assertEqual((root / "build.log").read_text().count("x"), 1)

    def test_checks_execute_red_build_stops(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._with_build(root, "Build: `echo compile error; false`")
            result = run_gate(root, "validate_checks", "--execute")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("the build was red before any change", result.stdout)
            self.assertIn("compile error", result.stdout)

    def test_checks_rejects_missing_build_line(self) -> None:
        for build in ("", "Build: none"):
            with self.subTest(build=build), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                self._with_build(root, build)
                result = run_gate(root, "validate_checks")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("Build", result.stdout)
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._with_build(root, "Build: none - the repo has no build step")
            result = run_gate(root, "validate_checks", "--execute")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_verification_requires_green_proofs_at_head(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            proofs = feature / "proofs.md"
            head = commit_all(root)
            self._stamp_head(feature, head)
            original = proofs.read_text(encoding="utf-8")
            self.assertIn(f"**HEAD**: {head}", original)
            accepted = run_gate(root, "validate_verification")
            self.assertEqual(accepted.returncode, 0, accepted.stdout + accepted.stderr)
            proofs.unlink()
            missing = run_gate(root, "validate_verification")
            self.assertEqual(missing.returncode, 1, missing.stdout + missing.stderr)
            self.assertIn("no proofs.md", missing.stdout)
            for title, (body, fragment) in {
                "non-pass row": (original.replace("| pass | exit 0 |", "| no test ran | |", 1), "proofs.md - C4"),
                "failing row": (original.replace("| pass | exit 0 |", "| fail | exit 1 |", 1), "proofs.md - C4"),
                "other HEAD": (original.replace(f"**HEAD**: {head}", "**HEAD**: deadbee"), "was written at deadbee"),
            }.items():
                with self.subTest(title=title):
                    proofs.write_text(body, encoding="utf-8")
                    result = run_gate(root, "validate_verification")
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn(fragment, result.stdout)

    def _stamp_head(self, feature: Path, head: str) -> None:
        """Write `head` on proofs.md and screens.md, and the full HEAD on the report's verified_sha."""
        for name in ("proofs.md", "screens.md"):
            path = feature / name
            if path.exists():
                path.write_text(path.read_text(encoding="utf-8").replace("e4f5a6b", head), encoding="utf-8")
        self._set_verified_sha(feature, full_head(feature.parents[2]))

    def _set_verified_sha(self, feature: Path, sha: str) -> None:
        report = feature / "verification.md"
        body = re.sub(r"^verified_sha:.*$", f"verified_sha: {sha}", report.read_text(encoding="utf-8"), count=1, flags=re.MULTILINE)
        report.write_text(body, encoding="utf-8")

    def _verified(self, root: Path, *, ui: bool = False) -> tuple[Path, str]:
        """A committed fixture whose proofs, screens and report all name that commit, and that passes."""
        feature = scaffold(root, ui=ui)
        head = commit_all(root)
        self._stamp_head(feature, head)
        accepted = run_gate(root, "validate_verification")
        self.assertEqual(accepted.returncode, 0, accepted.stdout + accepted.stderr)
        return feature, head

    def _stale_after(self, change) -> str:
        """Output of the gate after `change(root, feature)` is committed on top of verified proofs."""
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root)
            change(root, feature)
            commit_all(root)
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"proofs.md was written at {head}", result.stdout)
            self.assertIn("run check_proofs.py fixture again", result.stdout)
            return result.stdout

    def test_proofs_hold_across_specs_only_commits(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root)
            self.assertNotEqual(commit_all(root), head)  # the stamped report and proofs, all under .specs/
            (feature / "notes.md").write_text("closed finding\n", encoding="utf-8")
            (root / ".specs/LESSONS.md").write_text("lesson\n", encoding="utf-8")
            later = commit_all(root)
            self.assertNotEqual(later, head)
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("proofs.md was written", result.stdout)

    def test_proofs_stale_after_a_code_change(self) -> None:
        output = self._stale_after(lambda root, feature: (root / "src.py").write_text("x = 1\n", encoding="utf-8"))
        self.assertIn("and src.py changed since", output)

    def test_proofs_stale_after_code_moves_into_specs(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            scaffold(root)
            (root / "src.py").write_text("".join(f"value_{n} = {n}\n" for n in range(40)), encoding="utf-8")
            head = commit_all(root)
            feature = root / ".specs/features/fixture"
            self._stamp_head(feature, head)
            self.assertEqual(run_gate(root, "validate_verification").returncode, 0)
            subprocess.run(["git", "mv", "src.py", ".specs/src.py"], cwd=root, check=True)
            commit_all(root)
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"proofs.md was written at {head}, and src.py changed since", result.stdout)

    def test_proofs_stale_after_a_plan_change(self) -> None:
        def change(root: Path, feature: Path) -> None:
            with (feature / "plan.md").open("a", encoding="utf-8") as plan:
                plan.write("\n")
        self.assertIn("and .specs/features/fixture/plan.md changed since", self._stale_after(change))

    def test_proofs_stale_after_a_checks_change(self) -> None:
        def change(root: Path, feature: Path) -> None:
            with (feature / "checks.md").open("a", encoding="utf-8") as checks:
                checks.write("\n")
        self.assertIn("and .specs/features/fixture/checks.md changed since", self._stale_after(change))

    def test_proofs_stale_off_ancestry(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root)
            subprocess.run(["git", "checkout", "-q", "--orphan", "other"], cwd=root, check=True)
            commit_all(root)
            self._set_verified_sha(feature, full_head(root))
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"proofs.md was written at {head}, which is not an ancestor of HEAD", result.stdout)
            self.assertNotIn("verified_sha", result.stdout)

    def test_screens_keep_the_exact_head_rule(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root, ui=True)
            later = commit_all(root)  # only .specs/ changed: proofs hold, the judged screens do not
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"screens.md judged {head} and HEAD is {later}", result.stdout)
            self.assertNotIn("proofs.md was written", result.stdout)

    def test_report_requires_a_verified_sha(self) -> None:
        cases = {
            "missing": ("", "does not start with a `verified_sha: <full sha>` line"),
            "empty": ("verified_sha:", "does not start with a `verified_sha: <full sha>` line"),
            "not the first line": (f"# Title\n\nverified_sha: {FIXTURE_SHA}", "does not start with a `verified_sha: <full sha>` line"),
            "short": ("verified_sha: e4f5a6b", "is not a full 40-character sha"),
            "placeholder": ("verified_sha: <full sha>", "is not a full 40-character sha"),
            "uppercase": (f"verified_sha: {FIXTURE_SHA.upper()}", "is not a full 40-character sha"),
            "41 characters": (f"verified_sha: {FIXTURE_SHA}0", "is not a full 40-character sha"),
        }
        for title, (line, fragment) in cases.items():
            with self.subTest(title), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root)
                self.assertEqual(run_gate(root, "validate_verification").returncode, 0)
                report = feature / "verification.md"
                body = report.read_text(encoding="utf-8")
                self.assertIn(f"verified_sha: {FIXTURE_SHA}\n", body)
                report.write_text(body.replace(f"verified_sha: {FIXTURE_SHA}", line), encoding="utf-8")
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(fragment, result.stdout)

    def test_verified_sha_must_be_on_the_ancestry(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, _ = self._verified(root)
            first = full_head(root)
            commit_all(root)
            ancestor = run_gate(root, "validate_verification")  # the report names an ancestor of HEAD
            self.assertEqual(ancestor.returncode, 0, ancestor.stdout + ancestor.stderr)
            self._set_verified_sha(feature, "0" * 40)
            unknown = run_gate(root, "validate_verification")
            self.assertEqual(unknown.returncode, 1, unknown.stdout + unknown.stderr)
            self.assertIn("verified_sha 000000000000 is neither HEAD nor an ancestor of it", unknown.stdout)
            subprocess.run(["git", "checkout", "-q", "--orphan", "other"], cwd=root, check=True)
            self._set_verified_sha(feature, first)
            commit_all(root)
            foreign = run_gate(root, "validate_verification")
            self.assertEqual(foreign.returncode, 1, foreign.stdout + foreign.stderr)
            self.assertIn(f"verified_sha {first[:12]} is neither HEAD nor an ancestor of it", foreign.stdout)

    def test_verified_sha_is_stale_after_post_verify_code_change(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, _ = self._verified(root)
            verified = full_head(root)
            (root / "app.py").write_text("x = 2\n", encoding="utf-8")
            later = commit_all(root)
            # Regenerating proofs.md at the new HEAD without re-verifying must still fail verified_sha.
            proofs = feature / "proofs.md"
            proofs.write_text(
                re.sub(r"(?m)^\*\*HEAD\*\*: .*", f"**HEAD**: {later}", proofs.read_text(encoding="utf-8")),
                encoding="utf-8",
            )
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"verified_sha {verified[:12]} is stale", result.stdout)
            self.assertIn("app.py changed since", result.stdout)

    def test_report_template_starts_with_verified_sha(self) -> None:
        verify = (SCRIPTS.parent / "references/verify.md").read_text(encoding="utf-8")
        template = verify.split("## 6. Report", 1)[1].split("```markdown\n", 1)[1]
        self.assertEqual(template.splitlines()[0], "verified_sha: <full sha>")
        self.assertIn("Start with `verified_sha`", verify)
        fixture = (FIXTURES / "verification.md").read_text(encoding="utf-8")
        self.assertEqual(fixture.splitlines()[0], f"verified_sha: {FIXTURE_SHA}")

    def _proof_run(self, checks: str, env: dict | None = None) -> tuple[subprocess.CompletedProcess, str]:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = proof_feature(root, checks)
            commit_all(root)
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_proofs.py"), "fixture", "--root", str(root)],
                capture_output=True, encoding="utf-8", errors="replace", env=env,
            )
            report = feature / "proofs.md"
            return result, report.read_text(encoding="utf-8") if report.exists() else ""

    def test_proof_failing_before_a_pipe_fails(self) -> None:
        checks = (
            "# Pipe checks\n\nProfile: standard\nRun g: sh -c 'echo PASS alpha; exit 3' | cat\nPlan: n/a\n\n## Checks\n\n"
            "**C1** - a group failing before its pipe (AC 1)\nProof: run g | PASS alpha\n\n"
            "**C2** - a lone command failing before its pipe (AC 2)\nProof: `false | cat`\n\n"
            "**C3** - a pipe whose commands all pass (AC 3)\nProof: `true | cat`\n"
        )
        result, report = self._proof_run(checks)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("| Run g: sh -c 'echo PASS alpha; exit 3' / cat | fail | exit 3 |", report)
        self.assertIn("| C2: false / cat | fail | exit 1 |", report)
        self.assertIn("| C3: true / cat | pass | exit 0 |", report)
        self.assertIn("**Result**: 2 pass, 2 fail", report)

    def test_proofs_record_the_shell(self) -> None:
        result, report = self._proof_run(PROOF_CHECKS)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"**Shell**: {shutil.which('bash')} -o pipefail\n", report)
        self.assertNotIn("**Shell**: /bin/sh", report)

    def test_windows_bash_is_git_for_windows(self) -> None:
        exec_path = subprocess.CompletedProcess([], 0, "C:/Program Files/Git/mingw64/libexec/git-core\n", "")
        launchers = (r"C:\Windows\System32\bash.exe", r"C:\Users\dev\AppData\Local\Microsoft\WindowsApps\bash.exe")
        with unittest.mock.patch.object(check_proofs.subprocess, "run", return_value=exec_path):
            with unittest.mock.patch.object(check_proofs.os.path, "isfile", return_value=True):
                with unittest.mock.patch.object(check_proofs.shutil, "which", return_value=launchers[0]):
                    self.assertEqual(check_proofs.find_bash(), "C:/Program Files/Git/bin/bash.exe")
            with unittest.mock.patch.object(check_proofs.os.path, "isfile", return_value=False):
                for launcher in launchers:
                    with unittest.mock.patch.object(check_proofs.shutil, "which", return_value=launcher):
                        self.assertIsNone(check_proofs.find_bash(), launcher)
                with unittest.mock.patch.object(check_proofs.shutil, "which", return_value=r"C:\msys64\usr\bin\bash.exe"):
                    self.assertEqual(check_proofs.find_bash(), r"C:\msys64\usr\bin\bash.exe")
        with unittest.mock.patch.object(check_proofs, "find_bash", return_value="C:/Git/bin/bash.exe") as found:
            with unittest.mock.patch.object(check_proofs.shutil, "which", return_value=launchers[0]):
                with unittest.mock.patch.object(check_proofs.os, "name", "nt"):
                    shell, label = check_proofs.shell_of()
        found.assert_called_once()
        self.assertEqual(shell, ["C:/Git/bin/bash.exe", "-o", "pipefail", "-c"])
        self.assertEqual(label, "C:/Git/bin/bash.exe -o pipefail")

    def test_pipe_is_refused_without_bash(self) -> None:
        with unittest.mock.patch.object(check_proofs.shutil, "which", return_value=None):
            with contextlib.redirect_stderr(io.StringIO()) as warned:
                shell, label = check_proofs.shell_of()
        self.assertIsNone(shell)
        self.assertEqual(label, "/bin/sh (no bash: pipes refused)")
        self.assertIn("no bash found", warned.getvalue())
        with tempfile.TemporaryDirectory() as raw:
            code, output = check_proofs.run(raw, "echo PASS alpha | cat", shell)
            self.assertEqual(code, 1)
            self.assertIn("refused - this command has a pipe and no bash was found", output)
            self.assertNotIn("PASS alpha\n", output)
            for command in ("echo PASS alpha", "true || echo PASS alpha", "echo 'PASS | alpha'"):
                code, output = check_proofs.run(raw, command, shell)
                self.assertEqual((code, "refused" in output), (0, False), command)
            self.assertEqual(check_proofs.run(raw, "echo 'PASS | alpha'", shell)[1], "PASS | alpha\n")

    SKIP_MARKERS = {
        "pytest SKIPPED": "tests/test_a.py::test_alpha SKIPPED (no database)",
        "SKIP": "SKIP test_alpha",
        "unittest skipped": "test_alpha (suite.Case) ... skipped 'no database'",
        "go --- SKIP": "--- SKIP: test_alpha (0.00s)",
        "rspec (PENDING": "test_alpha (PENDING: no database)",
        "pytest XFAIL": "tests/test_a.py::test_alpha XFAIL",
        "pytest XFAILED": "XFAILED tests/test_a.py::test_alpha",
        "unittest expected failure": "test_alpha (suite.Case) ... expected failure",
        "vitest \u2193": "\u2193 test_alpha",
        "jest \u25cb": "\u25cb skipped test_alpha",
        "jest \u270e": "\u270e todo test_alpha",
    }

    def test_skipped_line_proves_nothing(self) -> None:
        self.assertEqual(len(self.SKIP_MARKERS), 11)
        for title, line in self.SKIP_MARKERS.items():
            with self.subTest(title):
                self.assertIsNone(check_proofs.matching_line(f"collected 1 item\n{line}\n1 skipped\n", "test_alpha"))
        self.assertEqual(check_proofs.matching_line("test_alpha ... ok\n", "test_alpha"), "test_alpha ... ok")
        checks = (
            "# Skip checks\n\nProfile: standard\nRun g: echo 'test_alpha (suite.Case) ... skipped'; echo 'test_beta ... ok'\n"
            "Plan: n/a\n\n## Checks\n\n**C1** - alpha only skipped (AC 1)\nProof: run g | test_alpha\n\n"
            "**C2** - beta ran (AC 2)\nProof: run g | test_beta ok\n"
        )
        result, report = self._proof_run(checks)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("| C1: run g / test_alpha | no test ran |", report)
        self.assertIn("| C2: run g / test_beta ok | pass |", report)

    def test_ran_test_passes_beside_a_skipped_one(self) -> None:
        for title, line in self.SKIP_MARKERS.items():
            with self.subTest(title):
                output = f"{line}\ntest_alpha ... ok\n"
                self.assertEqual(check_proofs.matching_line(output, "test_alpha"), "test_alpha ... ok")
        for name in (
            "test_skipped_line_proves_nothing ... ok",
            "test_skip_list_is_read ... ok",
            "PASS skipping_rope",
            "\u2713 ignores skipped rows",
            "\u2713 handles expected failure on 502",
        ):
            self.assertEqual(check_proofs.matching_line(name + "\n", name.split()[0]), name)

    def test_bun_node_and_standalone_skips_fail(self) -> None:
        extra_markers = (
            "(skip) test_alpha",
            "(todo) test_alpha",
            "\u26a0 test_alpha # TODO",
            "ok 1 - test_alpha # SKIP",
            "(pending) test_alpha",
            "tests/test_a.py::test_alpha XPASS",
            "\u2298 test_alpha",
        )
        for line in extra_markers:
            with self.subTest(line=line):
                self.assertIsNone(check_proofs.matching_line(line + "\n", "test_alpha"))

        checks = (
            "# Standalone skip checks\n\nProfile: standard\nPlan: n/a\n\n## Checks\n\n"
            "**C1** - bun standalone only skipped (AC 1)\n"
            "Proof: `printf ' 0 pass\\n 1 skip\\n 0 fail\\n'`\n\n"
            "**C2** - node standalone only todo (AC 2)\n"
            "Proof: `printf '\u2139 tests 1\\n\u2139 pass 0\\n\u2139 todo 1\\n'`\n\n"
            "**C3** - pytest standalone only skipped (AC 3)\n"
            "Proof: `printf '1 skipped in 0.01s\\n'`\n\n"
            "**C4** - unittest standalone all skipped (AC 4)\n"
            "Proof: `printf 'Ran 2 tests in 0.001s\\n\\nOK (skipped=2)\\n'`\n\n"
            "**C5** - unittest standalone 1 pass + 1 skip (AC 5)\n"
            "Proof: `printf 'Ran 2 tests in 0.001s\\n\\nOK (skipped=1)\\n'`\n\n"
            "**C6** - non-test green command (AC 6)\n"
            "Proof: `true`\n"
        )
        result, report = self._proof_run(checks)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("| C1: ", report)
        self.assertIn("| no test ran | exit 0 (only skipped/todo or 0 tests ran) |", report)
        self.assertIn("| C5: printf 'Ran 2 tests in 0.001s\\n\\nOK (skipped=1)\\n' | pass | exit 0 |", report)
        self.assertIn("| C6: true | pass | exit 0 |", report)
        self.assertIn("**Result**: 2 pass, 4 fail", report)

    def test_git_calls_decode_as_utf8(self) -> None:
        scripts = {
            "check_proofs.py": SCRIPTS / "check_proofs.py",
            "check_commit.py": SCRIPTS / "check_commit.py",
            "validate_verification.py": SCRIPTS / "validate_verification.py",
            "workflow_route.py": SCRIPTS / "workflow_route.py",
            "close_feature.py": SCRIPTS.parents[1] / "wtk-ship/scripts/close_feature.py",
        }
        for name, path in scripts.items():
            with self.subTest(name):
                calls = [
                    node for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "subprocess"
                    and node.func.attr in ("run", "check_output", "Popen")
                ]
                self.assertTrue(calls, name)
                for call in calls:
                    keywords = {
                        keyword.arg: keyword.value.value for keyword in call.keywords
                        if keyword.arg and isinstance(keyword.value, ast.Constant)
                    }
                    self.assertEqual(
                        (keywords.get("encoding"), keywords.get("errors"), "text" in keywords),
                        ("utf-8", "replace", False), f"{name}:{call.lineno}",
                    )

    def test_invalid_byte_in_proof_output_is_replaced(self) -> None:
        checks = (
            "# Byte checks\n\nProfile: standard\nRun g: printf 'PASS alpha \\377\\n'\nPlan: n/a\n\n## Checks\n\n"
            "**C1** - output holding an invalid byte (AC 1)\nProof: run g | PASS alpha\n"
        )
        result, report = self._proof_run(checks, C_LOCALE)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("| C1: run g / PASS alpha | pass | PASS alpha \ufffd |", report)
    def test_verification_ui_requires_matching_screens_at_head(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root, ui=True)
            head = commit_all(root)
            self._stamp_head(feature, head)
            screens = feature / "screens.md"
            original = screens.read_text(encoding="utf-8")
            accepted = run_gate(root, "validate_verification")
            self.assertEqual(accepted.returncode, 0, accepted.stdout + accepted.stderr)
            screens.unlink()
            missing = run_gate(root, "validate_verification")
            self.assertEqual(missing.returncode, 1, missing.stdout + missing.stderr)
            self.assertIn("no screens.md", missing.stdout)
            for title, (body, fragment) in {
                "diverges": (original.replace("| matches |", "| diverges |"), "not matches"),
                "stale HEAD": (original.replace(f"**HEAD**: {head}", "**HEAD**: deadbee"), "screens.md judged deadbee"),
                "no HEAD": (original.replace(f"**HEAD**: {head}\n", ""), "names no `**HEAD**`"),
                "no verdict table": (original.split("| Screen |")[0], "no verdict table"),
            }.items():
                with self.subTest(title=title):
                    screens.write_text(body, encoding="utf-8")
                    result = run_gate(root, "validate_verification")
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn(fragment, result.stdout)

    def test_verification_accepts_later_screens_rounds(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root, ui=True)
            screens = feature / "screens.md"
            original = screens.read_text(encoding="utf-8")
            for round_number in (1, 2, 3, 7):
                with self.subTest(round=round_number):
                    screens.write_text(original.replace("**Round**: 1", f"**Round**: {round_number}"), encoding="utf-8")
                    result = run_gate(root, "validate_verification")
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with self.subTest(round=0):
                screens.write_text(original.replace("**Round**: 1", "**Round**: 0"), encoding="utf-8")
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("`**Round**` must be a whole number from 1", result.stdout)

    def _audit(self, feature: Path, head: str, rows: list[str], **kwargs: str) -> Path:
        """Name `persistence-audit.md` on the report's line and write it with `rows` at `head`."""
        self._edit(feature, "verification.md", next(ln for ln in (feature / "verification.md").read_text(
            encoding="utf-8").splitlines() if ln.startswith("**Persistence audit**:")), AUDIT_LINE)
        path = feature / "persistence-audit.md"
        path.write_text(audit_text(head, rows, **kwargs), encoding="utf-8")
        return path

    def _restamp(self, feature: Path) -> None:
        """Point proofs.md and the report at the current HEAD, so only the audit can be stale."""
        root = feature.parents[2]
        short = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True,
                               check=True).stdout.strip()
        proofs = feature / "proofs.md"
        proofs.write_text(re.sub(r"(?m)^\*\*HEAD\*\*: .*", f"**HEAD**: {short}", proofs.read_text(encoding="utf-8")),
                          encoding="utf-8")
        self._set_verified_sha(feature, full_head(root))

    def test_verification_requires_persistence_audit_line(self) -> None:
        for profile in ("light", "standard", "ui"):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root, ui=profile == "ui")
                if profile == "light":
                    for name in ("checks.md", "verification.md"):
                        path = feature / name
                        path.write_text(path.read_text(encoding="utf-8").replace("standard", "light"), encoding="utf-8")
                accepted = run_gate(root, "validate_verification")
                self.assertEqual(accepted.returncode, 0, accepted.stdout + accepted.stderr)
                report = feature / "verification.md"
                lines = report.read_text(encoding="utf-8").splitlines(keepends=True)
                report.write_text("".join(ln for ln in lines if not ln.startswith("**Persistence audit**:")), encoding="utf-8")
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("no `**Persistence audit**:` line", result.stdout)

    def test_verification_rejects_bad_persistence_audit(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root)
            self._edit(feature, "verification.md", next(ln for ln in (feature / "verification.md").read_text(
                encoding="utf-8").splitlines() if ln.startswith("**Persistence audit**:")), AUDIT_LINE)
            missing = run_gate(root, "validate_verification")
            self.assertEqual(missing.returncode, 1, missing.stdout + missing.stderr)
            self.assertIn("names persistence-audit.md but the feature has none", missing.stdout)
            audit = feature / "persistence-audit.md"
            cases = {
                "no Path column": (audit_text(head, [AUDIT_HOLDS], header="| Where | Concern | Method | Evidence | Verdict | Fix |\n| --- | --- | --- | --- | --- | --- |"),
                                   "has no table with `Path` and `Verdict` columns"),
                "no Verdict column": (audit_text(head, [AUDIT_HOLDS], header="| Path | Concern | Method | Evidence | Result | Fix |\n| --- | --- | --- | --- | --- | --- |"),
                                      "has no table with `Path` and `Verdict` columns"),
                "a fails row": (audit_text(head, [AUDIT_HOLDS, AUDIT_FAILS]), "reads `fails - growth`"),
            }
            for title, (body, fragment) in cases.items():
                with self.subTest(title=title):
                    audit.write_text(body, encoding="utf-8")
                    result = run_gate(root, "validate_verification")
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn(fragment, result.stdout)

    def test_persistence_audit_stale_only_for_audited_files(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root)
            self._audit(feature, head, [AUDIT_HOLDS, AUDIT_RACE])
            (root / "docs.md").write_text("other file\n", encoding="utf-8")
            later = commit_all(root)
            self.assertNotEqual(later, head)
            self._restamp(feature)
            tolerated = run_gate(root, "validate_verification")
            self.assertEqual(tolerated.returncode, 0, tolerated.stdout + tolerated.stderr)
            (root / "src").mkdir()
            (root / "src/orders.py").write_text("x = 1\n", encoding="utf-8")
            commit_all(root)
            self._restamp(feature)
            stale = run_gate(root, "validate_verification")
            self.assertEqual(stale.returncode, 1, stale.stdout + stale.stderr)
            self.assertIn(f"persistence-audit.md audited {head}", stale.stdout)
            self.assertIn("src/orders.py changed since", stale.stdout)
            (feature / "persistence-audit.md").write_text(audit_text("deadbee", [AUDIT_HOLDS]), encoding="utf-8")
            unknown = run_gate(root, "validate_verification")
            self.assertEqual(unknown.returncode, 1, unknown.stdout + unknown.stderr)
            self.assertIn("deadbee does not resolve to a commit", unknown.stdout)

    def test_persistence_audit_rejects_commit_git_cannot_diff(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root)
            self._audit(feature, head, [AUDIT_HOLDS])
            (root / "docs.md").write_text("later\n", encoding="utf-8")
            commit_all(root)
            self._restamp(feature)
            audited = subprocess.run(["git", "rev-parse", head], cwd=root, capture_output=True, text=True, check=True).stdout.strip()
            tree = subprocess.run(["git", "rev-parse", f"{audited}^{{tree}}"], cwd=root, capture_output=True, text=True,
                                  check=True).stdout.strip()
            loose = root / ".git" / "objects" / tree[:2] / tree[2:]
            self.assertTrue(loose.is_file(), "the audited tree must be a loose object")
            loose.chmod(0o644)
            loose.unlink()
            resolves = subprocess.run(["git", "rev-parse", "--verify", f"{audited}^{{commit}}"], cwd=root, capture_output=True)
            self.assertEqual(resolves.returncode, 0)
            diffs = subprocess.run(["git", "diff", "--name-only", f"{audited}..HEAD"], cwd=root, capture_output=True)
            self.assertNotEqual(diffs.returncode, 0)
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("git can diff against HEAD", result.stdout)

    def test_persistence_audit_head_off_ancestry_follows_the_diff(self) -> None:
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false"]
        for touched, accepted in (("docs.md", True), ("src/orders.py", False)):
            with self.subTest(touched=touched), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature, base = self._verified(root)
                subprocess.run(["git", "checkout", "-q", "-b", "sibling"], cwd=root, check=True)
                (root / "docs.md").write_text("sibling\n", encoding="utf-8")
                subprocess.run(["git", "add", "-A"], cwd=root, check=True)
                subprocess.run([*git, "commit", "-q", "-m", "docs: sibling"], cwd=root, check=True)
                sibling = full_head(root)
                subprocess.run(["git", "checkout", "-q", "-"], cwd=root, check=True)
                if touched != "docs.md":
                    (root / "src").mkdir(exist_ok=True)
                    (root / "src/orders.py").write_text("x = 2\n", encoding="utf-8")
                else:
                    (root / "other.md").write_text("other\n", encoding="utf-8")
                subprocess.run(["git", "add", "-A"], cwd=root, check=True)
                subprocess.run([*git, "commit", "-q", "-m", "docs: main"], cwd=root, check=True)
                self.assertNotEqual(subprocess.run(["git", "merge-base", "--is-ancestor", sibling, "HEAD"], cwd=root).returncode, 0)
                self._audit(feature, sibling[:8], [AUDIT_HOLDS])
                self._restamp(feature)
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 0 if accepted else 1, result.stdout + result.stderr)
                if not accepted:
                    self.assertIn("src/orders.py changed since", result.stdout)

    def test_persistence_audit_rejects_malformed_audit(self) -> None:
        cases = {
            "unknown verdict": (lambda head: audit_text(head, [AUDIT_HOLDS.replace("| holds |", "| maybe |")]),
                                "reads 'maybe' - expected holds, fails"),
            "no rows": (lambda head: audit_text(head, []), "has no table with `Path` and `Verdict` columns and a row"),
            "no HEAD line": (lambda head: audit_text(head, [AUDIT_HOLDS]).replace(f"**HEAD**: {head}\n", ""),
                             "names no `**HEAD**`"),
            "no Round line": (lambda head: audit_text(head, [AUDIT_HOLDS]).replace("**Round**: 1\n", ""),
                              "has no `**Round**:` line"),
            "round 0": (lambda head: audit_text(head, [AUDIT_HOLDS], round_value="0"),
                        "`**Round**` must be a whole number from 1"),
        }
        for title, (build, fragment) in cases.items():
            with self.subTest(title=title), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature, head = self._verified(root)
                self._audit(feature, head, [AUDIT_HOLDS])
                (feature / "persistence-audit.md").write_text(build(head), encoding="utf-8")
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(fragment, result.stdout)

    def test_persistence_audit_rejects_head_that_is_not_a_commit(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root)
            tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=root, capture_output=True, text=True,
                                  check=True).stdout.strip()
            self._audit(feature, tree, [AUDIT_HOLDS])
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"{tree} does not resolve to a commit git can diff against HEAD", result.stdout)

    def test_verification_rejects_unrecognised_persistence_audit_value(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            report = feature / "verification.md"
            report.write_text(re.sub(r"(?m)^\*\*Persistence audit\*\*:.*$", "**Persistence audit**: skipped",
                                     report.read_text(encoding="utf-8")), encoding="utf-8")
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("reads 'skipped' - expected `persistence-audit.md` or `n/a - <reason>`", result.stdout)

    def test_verification_rejects_audit_beside_na(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root)
            (feature / "persistence-audit.md").write_text(audit_text(head, [AUDIT_HOLDS]), encoding="utf-8")
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("persistence-audit.md exists but the line reads n/a", result.stdout)

    def test_verification_accepts_clean_audit_with_unproven(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature, head = self._verified(root)
            self._audit(feature, head, [AUDIT_HOLDS, AUDIT_RACE, AUDIT_UNPROVEN])
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_verification_accepts_persistence_na_with_reason(self) -> None:
        for line, accepted in (
            ("**Persistence audit**: n/a - the diff changes no data-access path", True),
            ("**Persistence audit**: n/a", False),
            ("**Persistence audit**: n/a -", False),
            ("**Persistence audit**: n/a - ", False),
        ):
            with self.subTest(line=line), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root)
                report = feature / "verification.md"
                report.write_text(re.sub(r"(?m)^\*\*Persistence audit\*\*:.*$", line, report.read_text(encoding="utf-8")),
                                  encoding="utf-8")
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 0 if accepted else 1, result.stdout + result.stderr)
                if not accepted:
                    self.assertIn("reads n/a with no reason", result.stdout)

    def test_persistence_audit_round_bounds(self) -> None:
        for value, accepted in (("1", True), ("2", True), ("3", True), ("4", True), ("12", True),
                                ("0", False), ("-1", False), ("two", False)):
            with self.subTest(round=value), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature, head = self._verified(root)
                self._audit(feature, head, [AUDIT_HOLDS], round_value=value)
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 0 if accepted else 1, result.stdout + result.stderr)
                if not accepted:
                    self.assertIn("`**Round**` must be a whole number from 1", result.stdout)

    def _edit(self, feature: Path, name: str, old: str, new: str) -> None:
        path = feature / name
        source = path.read_text(encoding="utf-8")
        self.assertIn(old, source)
        path.write_text(source.replace(old, new), encoding="utf-8")

    def test_checks_rejects_missing_risk_line(self) -> None:
        for profile, accepted in (("standard", False), ("ui", False), ("light", True)):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root)
                checks = (feature / "checks.md").read_text(encoding="utf-8")
                risk = next(ln for ln in checks.splitlines() if ln.startswith("Risk:"))
                self._edit(feature, "checks.md", risk + "\n", "")
                self._edit(feature, "checks.md", "Profile: standard", f"Profile: {profile}")
                result = run_gate(root, "validate_checks")
                self.assertEqual(result.returncode, 0 if accepted else 1, result.stdout + result.stderr)
                if not accepted:
                    self.assertIn("no `Risk:` line", result.stdout)

    def test_verification_requires_holds_yes_per_check(self) -> None:
        row5 = next(ln for ln in (FIXTURES / "verification.md").read_text(encoding="utf-8").splitlines() if ln.startswith("| C5 |"))
        c4 = "`suspended_denies_paid_groups` | yes |"
        cases = {
            "no row for a check": (row5 + "\n", "", "has no row for C5"),
            "no without a closing commit": (c4, "`suspended_denies_paid_groups` | no - asserts the status only |", "no closing commit"),
            "unsure without a closing commit": (c4, "`suspended_denies_paid_groups` | unsure - looser than the claim |", "no closing commit"),
            "a Holds outside the three values": (c4, "`suspended_denies_paid_groups` | maybe |", "expected yes, no or unsure"),
            "no test named": ("| C4 | `test/billing/access_test.rb` `suspended_denies_paid_groups` |", "| C4 | - |", "row C4 names no test"),
        }
        for title, (old, new, fragment) in cases.items():
            with self.subTest(title=title), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root)
                self._edit(feature, "verification.md", old, new)
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(fragment, result.stdout)
        with tempfile.TemporaryDirectory() as raw:  # a non-yes row stands once its closing commit is written
            root = Path(raw)
            feature = scaffold(root)
            self._edit(feature, "verification.md", c4, "`suspended_denies_paid_groups` | no - asserted the status only; closed by a1b2c3d4 |")
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_verification_requires_faults_for_risk_and_unsure(self) -> None:
        c9 = "`missing_subscription_id_is_422` | yes |"
        unsure = "`missing_subscription_id_is_422` | unsure - asserts the status only; closed by a1b2c3d4 |"
        c7_row = "| C7 | removed the `409` on a concurrent delivery | `app/webhooks/ingest.rb:44` | killed |"
        with tempfile.TemporaryDirectory() as raw:  # a listed Risk check with no fault row
            root = Path(raw)
            feature = scaffold(root)
            self._edit(feature, "verification.md", c7_row + "\n", "")
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("no fault row names C7", result.stdout)
        with tempfile.TemporaryDirectory() as raw:  # no fault rows at all
            root = Path(raw)
            feature = scaffold(root)
            report = (feature / "verification.md").read_text(encoding="utf-8")
            (feature / "verification.md").write_text(report[:report.index("## Faults injected")] + report[report.index("## Gate"):], encoding="utf-8")
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("no fault row names C7, C8", result.stdout)
        with tempfile.TemporaryDirectory() as raw:  # an unsure row owes a fault even under Risk: none
            root = Path(raw)
            feature = scaffold(root)
            self._edit(feature, "checks.md", "Risk: C7, C8 - the concurrency and idempotency guards would pass silently with a weak test", "Risk: none - covered by the type system")
            self._edit(feature, "verification.md", c9, unsure)
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("no fault row names C9", result.stdout)
            self._edit(feature, "verification.md", "| C11 | bound", "| C9 | bound")
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_verification_accepts_no_faults_without_risk(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            self._edit(feature, "checks.md", "Risk: C7, C8 - the concurrency and idempotency guards would pass silently with a weak test", "Risk: none - covered by the type system")
            report = (feature / "verification.md").read_text(encoding="utf-8")
            (feature / "verification.md").write_text(report[:report.index("## Faults injected")] + report[report.index("## Gate"):], encoding="utf-8")
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_fault_disposition_accepted_only_outside_risk(self) -> None:
        source = (FIXTURES / "verification.md").read_text(encoding="utf-8")
        inside = "| C8 | removed the delivery-id guard | `app/webhooks/ingest.rb:31` | killed |"
        outside = "| C11 | log level `info` -> `debug` on the retry trace | `app/models/billing/dunning.rb:40` | arid - logging only, no decision reads it |"
        self.assertIn(inside, source)
        self.assertIn(outside, source)
        cases = [
            (inside, "| C8 | removed the delivery-id guard | `app/webhooks/ingest.rb:31` | killed |", True),
            (inside, "| C8 | removed the delivery-id guard | `app/webhooks/ingest.rb:31` | equivalent - same result on every input |", True),
            (inside, "| C8 | removed the delivery-id guard | `app/webhooks/ingest.rb:31` | arid - never read |", True),
            (inside, "| C8 | removed the delivery-id guard | `app/webhooks/ingest.rb:31` | accepted - rare path |", False),
            (outside, outside.replace("arid - logging only, no decision reads it", "accepted - logging only"), True),
            (outside, outside.replace("arid - logging only, no decision reads it", "accepted"), False),
            (outside, outside.replace("| C11 |", "| - |").replace("arid - logging only, no decision reads it", "accepted - logging only"), False),
        ]
        for old, new, accepted in cases:
            with self.subTest(row=new), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root)
                self._edit(feature, "verification.md", old, new)
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode == 0, accepted, result.stdout + result.stderr)

    def test_proofs_run_group_nonzero_exit_fails(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            checks = PROOF_CHECKS.replace("echo gamma", "echo gamma; exit 3")
            feature = proof_feature(root, checks)
            commit_all(root)
            result = run_script(root, "check_proofs", "fixture")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = (feature / "proofs.md").read_text(encoding="utf-8")
            self.assertIn("| C1: run g / PASS alpha | pass |", report)  # its pass line printed
            self.assertIn("| Run g: ", report)
            self.assertRegex(report, r"\| Run g: [^\n]*\| fail \| exit 3 \|")

    def test_verification_rejects_proofs_missing_a_check(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            proofs = feature / "proofs.md"
            original = proofs.read_text(encoding="utf-8")
            row = next(ln for ln in original.splitlines() if ln.startswith("| C7:"))
            proofs.write_text(original.replace(row + "\n", "", 1), encoding="utf-8")
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("proofs.md has 0 row(s) for C7 but checks.md names 1 proof(s)", result.stdout)

    def test_approval_checks_only_uses_intent_without_synthetic_plan(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root)
            plan = (feature / "plan.md").read_text(encoding="utf-8")
            receipt = plan[plan.index("## Approval"):plan.index("## Problem")]
            (feature / "plan.md").unlink()
            checks = feature / "checks.md"
            original = checks.read_text(encoding="utf-8")
            checks.write_text(original + "\n" + receipt, encoding="utf-8")
            for gate in ("validate_checks", "validate_verification"):
                result = run_gate(root, gate)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse((feature / "plan.md").exists())
            checks.write_text((original + "\n" + receipt).replace("## Intent", "## Missing"), encoding="utf-8")
            for gate in ("validate_checks", "validate_verification"):
                result = run_gate(root, gate)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("## Intent", result.stdout)

    def test_approval_is_not_required_before_presenting_plan(self) -> None:
        source = (FIXTURES / "plan.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "plan.md"
            path.write_text("# Dunning\n\n## Problem" + source.split("## Problem", 1)[1], encoding="utf-8")
            errors, _warnings = validate_plan.check_file(str(path))
            self.assertEqual(errors, [])

    def test_visual_provenance_and_results_reach_completion_cli(self) -> None:
        fields = ("Source/revision", "Source scale", "Implementation revision", "Screen/state",
                  "Viewport/scroll", "Environment", "Reference capture", "Full-page capture",
                  "Viewport capture", "Comparison", "Result")
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root, ui=True)
            report = feature / "verification.md"
            original = report.read_text(encoding="utf-8")
            accepted = run_gate(root, "validate_verification")
            self.assertEqual(accepted.returncode, 0, accepted.stdout + accepted.stderr)
            for index, field in enumerate(fields):
                with self.subTest(missing=field):
                    lines = original.splitlines()
                    cells = lines[-1].split("|")
                    cells[index + 1] = " - "
                    lines[-1] = "|".join(cells)
                    report.write_text("\n".join(lines), encoding="utf-8")
                    result = run_gate(root, "validate_verification")
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn("visual fidelity", result.stdout)
            for title, body in {
                "missing table": original.split("## Visual fidelity", 1)[0],
                "fenced table": original.replace("## Visual fidelity", "```markdown\n## Visual fidelity") + "\n```\n",
                "invalid second row": original + original.splitlines()[-1].replace("| viewport.png |", "| missing.png |") + "\n",
                "old schema": original.replace("Source/revision", "Source").replace("Viewport/scroll", "Viewport"),
                "no scale": original.replace("scale: 1;", ""),
                "zero scale": original.replace("scale: 1;", "scale: 0;"),
                "empty runtime": original.replace("runtime: Chromium 130 on Linux;", "runtime: -;"),
                "no runtime": original.replace("runtime: Chromium 130 on Linux;", ""),
                "no scroll": original.replace("390x844; scroll: 0,0", "390x844"),
                "bad viewport": original.replace("390x844", "0x844"),
                "bad source scale": original.replace("| 1x |", "| 0x |"),
                "template revision": original.replace("| e4f5a6b |", "| <implementation revision> |"),
                "ellipsis revision": original.replace("| e4f5a6b |", "| ... |"),
                "unicode ellipsis revision": original.replace("| e4f5a6b |", "| … |"),
                "material drift": original.replace("| PASS |", "| FAIL |"),
                "uninspected": original.replace("| PASS |", "| unverified |"),
                "contradiction": original.replace("| none | - |", "| dark theme replaces light source | - |"),
            }.items():
                with self.subTest(title=title):
                    report.write_text(body, encoding="utf-8")
                    result = run_gate(root, "validate_verification")
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report.write_text(original, encoding="utf-8")
            for name in ("reference.png", "full.png", "viewport.png"):
                with self.subTest(missing_file=name):
                    capture = feature / name
                    capture.unlink()
                    result = run_gate(root, "validate_verification")
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn("not an existing local file", result.stdout)
                    capture.write_bytes(PNG)

    def test_visual_mixed_table_schemas_cannot_hide_invalid_evidence(self) -> None:
        fragment = (FIXTURES / "visual.md").read_text(encoding="utf-8")
        valid = fragment.split("## Visual fidelity\n\n", 1)[1]
        legacy = (
            "| Source | Screen/state | Viewport | Captures | Comparison | Result |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| mockup revision 1 | /listings open | 390x844 | missing.png | inspected | PASS |\n"
        )
        invalid_tables = {
            "legacy": legacy,
            "missing column": valid.replace("| Source scale |", "| Scale |"),
            "duplicate column": valid.replace("| Source scale |", "| Implementation revision |"),
            "empty legacy": "\n".join(legacy.splitlines()[:2]) + "\n",
        }
        for title, invalid in invalid_tables.items():
            for first, second in ((valid, invalid), (invalid, valid)):
                with self.subTest(schema=title,invalid_first=first == invalid), tempfile.TemporaryDirectory() as raw:
                    root = Path(raw)
                    feature = scaffold(root, ui=True)
                    report = feature / "verification.md"
                    prefix = report.read_text(encoding="utf-8").split("## Visual fidelity", 1)[0]
                    report.write_text(prefix + "## Visual fidelity\n\n" + first + "\n" + second, encoding="utf-8")
                    result = run_gate(root, "validate_verification")
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn("unsupported or incomplete provenance columns", result.stdout)
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root, ui=True)
            report = feature / "verification.md"
            report.write_text(
                report.read_text(encoding="utf-8") + "\n" + valid.replace("/listings populated", "/listings filters open"),
                encoding="utf-8",
            )
            result = run_gate(root, "validate_verification")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_visual_paths_are_literal_local_data(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = scaffold(root, ui=True)
            report = feature / "verification.md"
            original = report.read_text(encoding="utf-8")
            local = feature / "captures with spaces"
            local.mkdir()
            (local / "reference.png").write_bytes(PNG)
            for path in ("`captures with spaces/reference.png`", str(local / "reference.png")):
                report.write_text(original.replace("| reference.png |", f"| {path} |"), encoding="utf-8")
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for path in ("https://example.test/reference.png", "captures with spaces", "$(touch injected).png"):
                report.write_text(original.replace("| reference.png |", f"| {path} |"), encoding="utf-8")
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("not an existing local file", result.stdout)
            self.assertFalse((root / "injected").exists())
            self.assertFalse((feature / "injected").exists())

    def test_visual_non_ui_profiles_do_not_require_captures(self) -> None:
        for profile in ("light", "standard"):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                feature = scaffold(root)
                for name in ("checks.md", "verification.md"):
                    path = feature / name
                    path.write_text(path.read_text(encoding="utf-8").replace("standard", profile), encoding="utf-8")
                result = run_gate(root, "validate_verification")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class CommitContractTests(unittest.TestCase):
    """The Lean build contract requires Conventional Commits."""

    def _exit_code(self, message: str) -> int:
        with contextlib.redirect_stdout(io.StringIO()):
            return check_commit.main(["--message", message])

    def test_conventional_message_is_accepted(self) -> None:
        self.assertEqual(self._exit_code("feat(wtk): add lean router"), 0)

    def test_invalid_type_is_rejected(self) -> None:
        self.assertEqual(self._exit_code("release(wtk): publish package"), 1)
        self.assertEqual(self._exit_code("chore(wtk): tidy files"), 1)

    def test_breaking_marker_needs_no_footer(self) -> None:
        self.assertEqual(self._exit_code("feat(wtk)!: rename public command"), 0)
        self.assertEqual(
            self._exit_code("feat(wtk)!: rename public command\n\nBREAKING CHANGE: old command removed"),
            0,
        )

    def _commit(self, root: Path, message: str, *flags: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "check_commit.py"), "--message", message, "--root", str(root), *flags],
            capture_output=True, text=True,
        )

    def _repo(self, root: Path) -> None:
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)

    def _untracked_lines(self, result: subprocess.CompletedProcess) -> list[str]:
        return [line for line in result.stdout.splitlines() if "UNTRACKED" in line]

    def _open_feature(self, root: Path) -> Path:
        feature = scaffold(root)
        (feature / "verification.md").unlink()
        return feature

    def test_commit_names_owed_steps_for_open_feature(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._open_feature(root)
            result = self._commit(root, "feat(wtk): add lean router")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            owed = [line for line in result.stdout.splitlines() if "OWED" in line]
            self.assertEqual(len(owed), 1, result.stdout)
            self.assertIn("fixture", owed[0])
            self.assertIn("check_proofs.py", owed[0])
            self.assertIn("Verifier", owed[0])
            self.assertNotIn("screens judge", owed[0])

    def test_commit_owed_names_persistence_auditor(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._open_feature(root)
            result = self._commit(root, "feat(wtk): add lean router")
            owed = [line for line in result.stdout.splitlines() if "OWED" in line]
            self.assertEqual(len(owed), 1, result.stdout)
            self.assertIn("persistence auditor", owed[0])
            self.assertIn("when the diff changes a data-access path", owed[0])

    def test_commit_names_screens_judge_when_capture_cited(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            feature = self._open_feature(root)
            plan = feature / "plan.md"
            source = plan.read_text(encoding="utf-8")
            criterion = next(ln for ln in source.splitlines() if ln.lstrip().startswith("1. WHEN"))
            plan.write_text(source.replace(criterion, criterion + " as drawn in `captures/billing.png`"), encoding="utf-8")
            result = self._commit(root, "feat(wtk): add lean router")
            owed = [line for line in result.stdout.splitlines() if "OWED" in line]
            self.assertEqual(len(owed), 1, result.stdout)
            self.assertIn("screens judge", owed[0])

    def test_commit_prints_nothing_owed_without_open_feature(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            result = self._commit(root, "feat(wtk): add lean router")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("OWED", result.stdout)
            scaffold(root)  # a feature with its verification.md owes nothing
            result = self._commit(root, "feat(wtk): add lean router")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("OWED", result.stdout)

    def test_commit_invalid_message_prints_no_owed_line(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._open_feature(root)
            result = self._commit(root, "Updated stuff.")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertNotIn("OWED", result.stdout)

    def test_commit_rejects_agent_trailer(self) -> None:
        forms = {
            "Co-Authored-By": ("Co-Authored-By: Bot <bot@example.test>", "co-authored-by: Bot <bot@example.test>",
                               "  Co-Authored-By: Bot <bot@example.test>", "Co-Authored-By : Bot <bot@example.test>",
                               "Co-Authored-By: Claude <noreply@anthropic.com>"),
            "Made-with": ("Made-with: Cursor", "made-with: Cursor", "  Made-with: Cursor", "Made-with : Cursor"),
            "Generated-by": ("Generated-by: AI",),
            "Assisted-by": ("Assisted-by: Copilot",),
        }
        for name, lines in forms.items():
            for line in lines:
                with self.subTest(trailer=line), tempfile.TemporaryDirectory() as raw:
                    result = self._commit(Path(raw), f"feat(wtk): add lean router\n\nBody text.\n\n{line}")
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    errors = [ln for ln in result.stdout.splitlines() if "ERROR" in ln]
                    self.assertEqual(len(errors), 1, result.stdout)
                    self.assertIn(name.lower(), errors[0].lower())
                    self.assertNotIn("conventionalcommits.org", result.stdout)

    def test_commit_allows_human_coauthor_trailer(self) -> None:
        for trailer in (
            "Co-Authored-By: Jane Doe <jane@company.com>",
            "Co-Authored-By: Jane Doe <jane@acme.ai>",
            "Co-Authored-By: Devin Smith <devin@company.com>",
        ):
            with self.subTest(trailer=trailer), tempfile.TemporaryDirectory() as raw:
                result = self._commit(Path(raw), f"feat(wtk): add lean router\n\n{trailer}")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_commit_accepts_trailer_words_mid_line(self) -> None:
        body = "Thanks to Ada, see Co-Authored-By: in the notes.\nRenamed from Made-with: tooling."
        result = self._commit(Path(tempfile.gettempdir()), f"feat(wtk): add lean router\n\n{body}")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_commit_allows_trailer_with_flag(self) -> None:
        message = "feat(wtk): add lean router\n\nCo-Authored-By: Bot <bot@example.test>\nMade-with: Cursor"
        with tempfile.TemporaryDirectory() as raw:
            self.assertEqual(self._commit(Path(raw), message).returncode, 1)
            result = self._commit(Path(raw), message, "--allow-trailers")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_commit_lists_untracked_entries(self) -> None:
        cases = {"one entry": 1, "eight entries": 8, "nine entries": 9}
        for title, count in cases.items():
            with self.subTest(title), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                self._repo(root)
                names = [f"u{index}.txt" for index in range(1, count + 1)]
                for name in names:
                    (root / name).write_text("x", encoding="utf-8")
                result = self._commit(root, "feat(wtk): add lean router")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                lines = self._untracked_lines(result)
                self.assertEqual(len(lines), 1, result.stdout)
                self.assertEqual([name for name in names if name in lines[0]], names[:8])
                self.assertEqual("1 more" in lines[0], count == 9, lines[0])
                self.assertNotIn("more", lines[0] if count < 9 else lines[0].replace("1 more", ""))
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._repo(root)
            (root / "out").mkdir()
            for name in ("a.txt", "b.txt", "c.txt"):
                (root / "out" / name).write_text("x", encoding="utf-8")
            lines = self._untracked_lines(self._commit(root, "feat(wtk): add lean router"))
            self.assertEqual(len(lines), 1, lines)
            self.assertIn("out/", lines[0])
            self.assertNotIn("a.txt", lines[0])
            self.assertNotIn("more", lines[0])

    def test_non_ascii_untracked_path_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._repo(root)
            (root / "relat\u00f3rio \u65e5\u672c.txt").write_text("x", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_commit.py"), "--message", "feat(wtk): add lean router", "--root", str(root)],
                capture_output=True, env=C_LOCALE,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            lines = [line for line in result.stdout.decode("utf-8").splitlines() if "UNTRACKED" in line]
            self.assertEqual(len(lines), 1, result.stdout)
            self.assertIn("  UNTRACKED  relat\u00f3rio \u65e5\u672c.txt:", lines[0])
            self.assertNotIn("\\", lines[0])

    def test_commit_skips_untracked_outside_git(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "stray.txt").write_text("x", encoding="utf-8")
            result = self._commit(root, "feat(wtk): add lean router")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(self._untracked_lines(result), [])

    def test_commit_untracked_excludes_specs_and_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._repo(root)
            (root / ".git/info/exclude").write_text("ignored.log\n", encoding="utf-8")
            (root / "ignored.log").write_text("x", encoding="utf-8")
            (root / ".specs/features/demo").mkdir(parents=True)
            (root / ".specs/features/demo/request.md").write_text("x", encoding="utf-8")
            result = self._commit(root, "feat(wtk): add lean router")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(self._untracked_lines(result), [])
            (root / "real.txt").write_text("x", encoding="utf-8")
            lines = self._untracked_lines(self._commit(root, "feat(wtk): add lean router"))
            self.assertEqual(len(lines), 1, lines)
            self.assertIn("real.txt", lines[0])
            self.assertNotIn(".specs", lines[0])
            self.assertNotIn("ignored.log", lines[0])

    def test_commit_untracked_is_scoped_to_root(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            repo = Path(raw)
            root = repo / "app"
            root.mkdir()
            (root / "tracked.txt").write_text("x", encoding="utf-8")
            (repo / "kept.txt").write_text("x", encoding="utf-8")
            commit_all(repo)
            (root / ".specs/features/demo").mkdir(parents=True)
            (root / ".specs/features/demo/request.md").write_text("x", encoding="utf-8")
            (root / "src").mkdir()
            (root / "src/new.txt").write_text("x", encoding="utf-8")
            (repo / "elsewhere.txt").write_text("x", encoding="utf-8")
            (repo / "other").mkdir()
            (repo / "other/stray.txt").write_text("x", encoding="utf-8")
            lines = self._untracked_lines(self._commit(root, "feat(wtk): add lean router"))
            self.assertEqual(len(lines), 1, lines)
            self.assertIn("src/", lines[0])
            for absent in ("app/", ".specs", "elsewhere.txt", "other"):
                self.assertNotIn(absent, lines[0])
            (root / "src/new.txt").unlink()
            (root / "src").rmdir()
            self.assertEqual(self._untracked_lines(self._commit(root, "feat(wtk): add lean router")), [])

    def test_commit_invalid_message_prints_no_untracked_line(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self._repo(root)
            (root / "stray.txt").write_text("x", encoding="utf-8")
            for message in ("Updated stuff.", "feat(wtk): add lean router\n\nCo-Authored-By: Bot <bot@example.test>"):
                result = self._commit(root, message)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertEqual(self._untracked_lines(result), [])

    def test_commit_without_message_exits_2(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "check_commit.py"), "--root", tempfile.gettempdir()],
            capture_output=True, text=True, input="",
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
