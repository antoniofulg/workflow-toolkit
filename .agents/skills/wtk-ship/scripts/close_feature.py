#!/usr/bin/env python3
"""Close a verified Workflow Toolkit feature after explicit fact promotion.

The coordinator owns promotion and selects the applicable review state. This helper
checks the receipts and removes the transient feature directory. It never writes
knowledge, decisions, product promises, or architecture documentation.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SLUG = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")


def feature_dir(root: Path, feature: str) -> Path:
    if not SLUG.fullmatch(feature):
        raise ValueError("feature must be a lowercase slug")
    root = root.resolve()
    specs = root / ".specs"
    features = specs / "features"
    target = features / feature
    for parent in (specs, features):
        if parent.is_symlink():
            raise ValueError(f"cleanup path must not be a symlink: {parent.relative_to(root)}")
        if not parent.is_dir():
            raise ValueError(f"feature directory is missing: {features.relative_to(root)}")
    if target.is_symlink():
        raise ValueError(f"cleanup path must not be a symlink: {target.relative_to(root)}")
    if target.parent != features or target == features or target.resolve().parent != features:
        raise ValueError("feature path must remain under .specs/features")
    return target


def _review_policy_on_demand(root: Path) -> bool:
    agents = root / "AGENTS.md"
    if not agents.is_file():
        return False
    text = agents.read_text(encoding="utf-8", errors="replace")
    return re.search(r"(?im)^\s*[-*]?\s*deep review\s*:\s*on demand\b", text) is not None


def _existing_review_states(root: Path) -> list[Path]:
    review_dir = root / ".wtk-deep-review"
    if not review_dir.is_dir():
        return []
    return sorted(p for p in review_dir.glob("*/state.json") if p.is_file())


def _resolve_state_path(root: Path, state: Path) -> Path:
    candidate = (root / state).resolve() if not state.is_absolute() else state.resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError("review state path must remain inside --root") from exc
    return candidate


def _check_clean_worktree(root: Path, target: Path, state_path: Path | None = None) -> None:
    feature_rel = target.relative_to(root).as_posix()
    status = subprocess.run(
        ["git", "-c", "core.quotePath=false", "status", "--porcelain", "--untracked-files=all"],
        cwd=root, encoding="utf-8", errors="replace", capture_output=True, check=False,
    )
    if status.returncode != 0:
        raise ValueError(status.stderr.strip() or "git status failed while checking working tree")
    state_rel = state_path.relative_to(root).as_posix() if state_path is not None else None
    dirty = []
    for line in status.stdout.splitlines():
        if len(line) < 4:
            continue
        path_part = line[3:].strip().strip('"')
        if " -> " in path_part:
            paths = [p.strip().strip('"') for p in path_part.split(" -> ", 1)]
        else:
            paths = [path_part]
        for rel in paths:
            if (
                (state_rel is not None and rel == state_rel)
                or rel == feature_rel
                or rel.startswith(f"{feature_rel}/")
                or rel.startswith(".wtk-deep-review/")
            ):
                continue
            dirty.append(rel)
    if dirty:
        raise ValueError(
            f"uncommitted changes outside {feature_rel}/ must be committed before cleanup: {', '.join(dirty[:5])}"
        )


def _is_git_repo(root: Path) -> bool:
    probe = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=root, encoding="utf-8", errors="replace", capture_output=True, check=False,
    )
    return probe.returncode == 0 and probe.stdout.strip() == "true"


def _check_review(root: Path, target: Path, state: Path) -> None:
    state_path = _resolve_state_path(root, state)
    record = json.loads(state_path.read_text(encoding="utf-8"))
    rounds = record.get("rounds") if isinstance(record, dict) else None
    if not isinstance(rounds, list) or not rounds or not isinstance(rounds[-1], dict):
        raise ValueError("missing Deep Review round")
    last = rounds[-1]
    head = last.get("head")
    if last.get("verdict") != "SHIP" or type(last.get("n")) is not int or last["n"] < 1:
        raise ValueError("latest Deep Review round must be SHIP")
    ledger = record.get("ledger")
    entries = list(ledger.values()) if isinstance(ledger, dict) else (ledger if isinstance(ledger, list) else [])
    blocking = [
        entry for entry in entries
        if isinstance(entry, dict)
        and str(entry.get("result_kind", "defect")).lower() != "advisory"
        and str(entry.get("status", "")).lower() == "open"
        and str(entry.get("severity", "")).lower() in ("critical", "major")
    ]
    if blocking:
        raise ValueError("Deep Review ledger still holds open Critical or Major findings")
    if not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", head):
        raise ValueError("Deep Review requires a full reviewed commit hash")
    commit = subprocess.run(
        ["git", "rev-parse", "--verify", f"{head}^{{commit}}"],
        cwd=root, encoding="utf-8", errors="replace", capture_output=True, check=False,
    )
    if commit.returncode or commit.stdout.strip() != head:
        raise ValueError("Deep Review head is not a commit in this checkout")
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", head, "HEAD"],
        cwd=root, encoding="utf-8", errors="replace", capture_output=True, check=False,
    )
    if ancestor.returncode:
        raise ValueError("Deep Review head is not an ancestor of HEAD")
    feature_rel = target.relative_to(root).as_posix()
    # Compare both sides of moves, including files renamed into the transient directory.
    result = subprocess.run(
        ["git", "diff", "--quiet", "--no-renames", "--ignore-submodules=none",
         f"{head}..HEAD", "--", ".", f":(exclude,top){feature_rel}/"],
        cwd=root, encoding="utf-8", errors="replace", capture_output=True, check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Deep Review does not cover the current revision")
    _check_clean_worktree(root, target, state_path)


def close_feature(
    root: Path,
    feature: str,
    *,
    promoted: bool = False,
    review_state: Path | None = None,
    no_review_on_demand: bool = False,
) -> Path:
    """Delete one verified feature directory after a recorded promotion."""
    if not promoted:
        raise ValueError("promotion receipt is required before cleanup")
    root = root.resolve()
    target = feature_dir(root, feature)
    verification = target / "verification.md"
    if not verification.is_file():
        raise ValueError("verification.md is required before cleanup")
    checks = target / "checks.md"
    if not checks.is_file():
        raise ValueError("checks.md is required before cleanup")
    validator = root / ".agents" / "skills" / "wtk-lean" / "scripts" / "validate_verification.py"
    result = subprocess.run(
        [sys.executable, str(validator), str(target.resolve()), "--root", str(root)],
        cwd=root,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise ValueError(result.stderr.strip() or result.stdout.strip() or "verification gate failed")
    if review_state is not None:
        _check_review(root, target, review_state)
    elif no_review_on_demand:
        existing = _existing_review_states(root)
        if existing:
            rel = existing[0].relative_to(root).as_posix()
            raise ValueError(f"Deep Review state exists ({rel}); pass --review-state instead of --no-review-on-demand")
        if not _review_policy_on_demand(root):
            raise ValueError("--no-review-on-demand requires `deep review: on demand` in AGENTS.md")
        if _is_git_repo(root):
            _check_clean_worktree(root, target)
    else:
        raise ValueError(
            "--review-state is required before cleanup (pass --no-review-on-demand only under `deep review: on demand` when no review ran)"
        )
    shutil.rmtree(target)
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--promoted", action="store_true", help="confirm durable facts were promoted")
    parser.add_argument("--review-state", type=Path, help="feature Deep Review state.json relative to --root; required when review applies")
    parser.add_argument(
        "--no-review-on-demand",
        action="store_true",
        help="allow cleanup without --review-state only when AGENTS.md declares `deep review: on demand` and no review state exists",
    )
    args = parser.parse_args(argv)
    try:
        removed = close_feature(
            args.root,
            args.feature,
            promoted=args.promoted,
            review_state=args.review_state,
            no_review_on_demand=args.no_review_on_demand,
        )
    except (OSError, ValueError) as exc:
        print(f"close_feature: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"feature": args.feature, "removed": str(removed.relative_to(args.root.resolve()))}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
