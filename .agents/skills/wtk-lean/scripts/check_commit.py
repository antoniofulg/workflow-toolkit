#!/usr/bin/env python3
"""
check_commit.py - deterministic Conventional Commits validation.

The per-task atomic-commit rule mandates Conventional Commits 1.0.0. This makes
that rule checkable instead of trusting the model to remember the format. Pure
standard library, zero dependencies, agent-agnostic.

It reads the message from (in priority order): a positional file path, --message,
or stdin. The file-path form matches how git passes the message file to a
`commit-msg` hook, so this doubles as an optional git-level guard WITHOUT
coupling the skill to any AI agent:

    hook="$(git rev-parse --git-path hooks)/commit-msg"
    ln -sf "$(pwd)/<skill-dir>/scripts/check_commit.py" "$hook" && chmod +x "$hook"

What it checks:
  ERROR  - header does not match  type(scope)!: description
  ERROR  - type is not one of the allowed Conventional Commits types (`chore` is not one)
  ERROR  - description is empty, starts uppercase, or ends with a period
  ERROR  - a line after the header is an AI/agent attribution trailer (`Made-with:`, `Generated-by:`,
           `Assisted-by:`, or a `Co-Authored-By:` naming an AI/bot), unless --allow-trailers. Human
           `Co-Authored-By:` trailers are allowed.
  WARN   - header longer than 72 characters

After a passing message it prints, for each feature under `<root>/.specs/features/` that has a
checks.md and no verification.md, what the feature still owes, and one UNTRACKED line naming what
`git status` shows as untracked under --root outside its `.specs/`: a command's output reaches the agent
after a compaction, where a rule it read hours earlier may not.

Usage:
  python3 <skill-dir>/scripts/check_commit.py [msgfile] [--root DIR] [--allow-trailers]
  python3 <skill-dir>/scripts/check_commit.py --message "feat(auth): add email validation"
  echo "fix(cart): prevent negative quantity" | python3 <skill-dir>/scripts/check_commit.py

Exit codes: 0 pass, 1 violation, 2 usage error.
"""

import argparse
import os
import re
import subprocess
import sys

# Keep in step with the Types table in wtk/references/git.md.
TYPES = ["feat", "fix", "refactor", "perf", "docs", "test", "build", "ci"]
HEADER_RE = re.compile(r"^(?P<type>\w+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?: (?P<desc>.+)$")
AGENT_TRAILER_RE = re.compile(r"^\s*(?:Made-with|Generated-by|Assisted-by)\s*:", re.IGNORECASE)
COAUTHOR_RE = re.compile(r"^\s*Co-Authored-By\s*:\s*(.*)$", re.IGNORECASE)
AGENT_IDENTITY_RE = re.compile(
    r"\[bot\]|\bbot\b|"
    r"noreply@(?:anthropic|openai|cursor|google|github)\.|"
    r"\b(?:anthropic|openai|codex|copilot|cursoragent|cursor|antigravity|aider|windsurf|"
    r"tabnine|chatgpt|gpt-\d+|amazon\s*q)\b|"
    r"\bclaude\s+(?:code|ai|opus|sonnet|haiku)\b|"
    r"\bgemini\s+(?:cli|code|pro|flash|ultra|\d)\b|"
    r"\b(?:ai|llm)\s+(?:agent|assistant|coder|bot)\b",
    re.IGNORECASE,
)
UNTRACKED_SHOWN = 8
CAPTURE_RE = re.compile(r"`([^`\s]+\.(?:png|jpe?g|webp|gif))`", re.IGNORECASE)


def read_message(args):
    if args.message is not None:
        return args.message
    if args.msgfile:
        # git passes a path that exists. Anything else is the message itself, which is how a
        # caller invokes this by hand - a traceback there is a worse answer than the check.
        if os.path.isfile(args.msgfile):
            with open(args.msgfile, "r", encoding="utf-8") as f:
                return f.read()
        return args.msgfile
    if not sys.stdin.isatty():
        return sys.stdin.read()
    return ""


def check(message, allow_trailers=False):
    errors, warnings = [], []
    # Ignore comment lines (git puts '#' comments in the message file).
    lines = [ln for ln in message.splitlines() if not ln.lstrip().startswith("#")]
    # Trim leading blank lines.
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return (["empty commit message"], warnings)

    header = lines[0].rstrip()
    if not allow_trailers:
        for ln in lines[1:]:
            coauthor = COAUTHOR_RE.match(ln)
            if AGENT_TRAILER_RE.match(ln) or (coauthor and AGENT_IDENTITY_RE.search(coauthor[1])):
                errors.append(f"agent trailer '{ln.strip()}' - drop it, or pass --allow-trailers when the repo asks for one")
    if len(header) > 72:
        warnings.append(f"header is {len(header)} chars (>72): {header[:60]}...")

    m = HEADER_RE.match(header)
    if not m:
        errors.append(f"header does not match 'type(scope): description': {header!r}")
        return (errors, warnings)

    ctype = m.group("type")
    desc = m.group("desc")

    if ctype not in TYPES:
        errors.append(f"type '{ctype}' is not one of: {', '.join(TYPES)}")
    if not desc.strip():
        errors.append("description is empty")
    else:
        if desc[:1].isupper():
            errors.append(f"description should start lowercase: '{desc[:30]}'")
        if desc.rstrip().endswith("."):
            errors.append("description should not end with a period")

    return (errors, warnings)


def cites_capture(plan_path):
    """True when a numbered criterion under plan.md's `## Criteria` cites a binding capture image."""
    if not os.path.isfile(plan_path):
        return False
    inside = False
    with open(plan_path, "r", encoding="utf-8", errors="replace") as f:
        for ln in f:
            if re.match(r"^#{1,2}\s+\S", ln):
                inside = re.match(r"^#{1,2}\s+Criteria\b", ln, re.IGNORECASE) is not None
            elif inside and re.match(r"^\s*\d+\.\s", ln):
                if any(not c.endswith(".running.png") for c in CAPTURE_RE.findall(ln)):
                    return True
    return False


def owed(root):
    """One line per feature that has checks.md and no verification.md: what it still owes."""
    base = os.path.join(root, ".specs", "features")
    if not os.path.isdir(base):
        return []
    lines = []
    for name in sorted(os.listdir(base)):
        fdir = os.path.join(base, name)
        if not os.path.isfile(os.path.join(fdir, "checks.md")) or os.path.exists(os.path.join(fdir, "verification.md")):
            continue
        judge = " and the screens judge" if cites_capture(os.path.join(fdir, "plan.md")) else ""
        lines.append(
            f"  OWED  {name}: run check_proofs.py {name}, then dispatch the fresh Verifier{judge} and, "
            f"when the diff changes a data-access path, the persistence auditor; "
            f"done when validate_verification.py {name} exits 0"
        )
    return lines


def untracked(root):
    """One line naming the untracked entries under --root outside `.specs/`; nothing when git cannot say."""
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}
    try:
        # Porcelain paths are relative to the repository top, so a --root below it needs its prefix removed.
        git = ["git", "-c", "core.quotePath=false"]
        prefix = subprocess.run([*git, "rev-parse", "--show-prefix"], cwd=root, capture_output=True,
                                encoding="utf-8", errors="replace", env=env)
        proc = subprocess.run(
            [*git, "status", "--porcelain", "--untracked-files=normal", "--", "."],
            cwd=root, capture_output=True, encoding="utf-8", errors="replace", env=env,
        )
    except OSError:
        return []
    if proc.returncode != 0 or prefix.returncode != 0:
        return []
    prefix = prefix.stdout.strip()
    entries = [ln[3:].strip('"') for ln in proc.stdout.splitlines() if ln.startswith("?? ")]
    entries = [(e[len(prefix):] if e.startswith(prefix) else e) or "." for e in entries]
    entries = [e for e in entries if not e.startswith(".specs/")]
    if not entries:
        return []
    shown = ", ".join(entries[:UNTRACKED_SHOWN])
    more = f", {len(entries) - UNTRACKED_SHOWN} more" if len(entries) > UNTRACKED_SHOWN else ""
    return [f"  UNTRACKED  {shown}{more}: commit what belongs to the work, delete or git-ignore what a tool left behind"]


def main(argv=None):
    p = argparse.ArgumentParser(prog="check_commit.py", description="Validate a Conventional Commits message.")
    p.add_argument("msgfile", nargs="?", default=None,
                   help="a commit message file (as git passes to commit-msg), or the message itself")
    p.add_argument("--message", default=None, help="the commit message as a string")
    p.add_argument("--root", default=".", help="project root that contains .specs/ (default: current dir)")
    p.add_argument("--allow-trailers", action="store_true",
                   help="accept AI/agent trailers (Co-Authored-By, Made-with, Generated-by, Assisted-by), for a repository that asks for them")
    args = p.parse_args(argv)

    message = read_message(args)
    if not message.strip():
        print("check_commit: no message provided (pass a file, --message, or pipe via stdin).", file=sys.stderr)
        return 2

    errors, warnings = check(message, args.allow_trailers)
    for w in warnings:
        print(f"  WARN  {w}")
    for e in errors:
        print(f"  ERROR {e}")
    if errors:
        non_trailer = any(not e.startswith("agent trailer ") for e in errors)
        suffix = " - see https://www.conventionalcommits.org/en/v1.0.0/" if non_trailer else ""
        print(f"\ncheck_commit: FAIL{suffix}")
        return 1
    print("check_commit: OK")
    for line in owed(args.root) + untracked(args.root):
        print(line)
    return 0


if __name__ == "__main__":
    # A path git reports may hold text the locale cannot encode; the report still names it.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
