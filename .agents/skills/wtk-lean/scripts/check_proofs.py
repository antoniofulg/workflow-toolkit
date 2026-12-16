#!/usr/bin/env python3
"""
check_proofs.py - run every proof checks.md names once, as the project runs it, and write proofs.md.

The mechanical half of verification: did each named test run, and pass, at HEAD. A model doing this
by hand spends most of the Verifier's time on it and gets it less right than a script, so the
Verifier reads proofs.md and spends its time judging what each test asserts.

It knows no test runner. A proof is the project's own command, run as written:

  Run unit: `python3 -m pytest tests/billing -v`   one command, run once
  Proof: run unit | test_failed_charge_suspends PASSED                 the line the run must print
  Proof: `bin/rails test test/billing/dunning_test.rb`         run alone, judged by its exit code

A `run` proof passes when every word after `|` appears, in that order, on one ANSI-stripped line of
the run's output. The words carry the runner's pass marker, so a filter that selects nothing, or a
test that was renamed, reads `no test ran` instead of a green exit code. Commands run one at a time,
each once, with no timeout: a run's own parallelism is whatever the project configured for it.

Commands run in bash with `pipefail`, so a command that fails before a pipe fails the proof; on
Windows the bash is Git for Windows'. With no bash they run in the system shell and a command holding
a pipe is refused. proofs.md names the shell on `**Shell**:`. A line reporting a test as skipped,
pending or expected to fail never satisfies a `run` proof. Output is decoded as UTF-8.

A dirty working tree (outside `.specs/`) exits 1 before any command runs: the proofs would describe
the working tree, not HEAD.

Usage:
  python3 <skill-dir>/scripts/check_proofs.py <feature> [--root DIR]

Writes .specs/features/<feature>/proofs.md. Exit 0 every proof passed on a clean tree, 1 a proof
failed, no test ran, or the tree is dirty, 2 the feature could not be resolved.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys

from native_evidence import RUN_PROOF_RE, read_runs, unquote, unfenced_lines
from validate_checks import parse_checks

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
# A line that reports a test as skipped, pending, todo or expected to fail proves nothing, even in a
# green run: pytest SKIPPED/XFAIL/XPASS, unittest "... skipped" / "... expected failure", go "--- SKIP",
# rspec "(PENDING", mocha "(pending)", bun "(skip)" / "(todo)", node "# SKIP" / "# TODO", jest ○/✎,
# vitest ↓/⊘. Avoid bare mid-sentence "skipped" so green names like "ignores skipped rows" still pass.
SKIPPED_LINE_RE = re.compile(
    r"\bSKIP(?:PED)?\b|--- SKIP|\bXFAIL(?:ED)?\b|\bXPASS(?:ED)?\b|"
    r"(?i:\(\s*(?:skip(?:ped)?|todo|pending)\b)|"
    r"(?i:#\s*(?:skip|todo)\b)|"
    r"(?i:\.\.\.\s*(?:skipped|expected failure)\b)|"
    r"[\u2193\u25cb\u270e\u2298]"
)
STANDALONE_ZERO_PASS_RE = (
    # Bun test summary: "0 pass" alongside skipped/todo or "Ran 0 tests"
    (re.compile(r"(?m)^\s*0\s+pass\b"), re.compile(r"(?m)^\s*[1-9]\d*\s+(?:skip|todo)\b|\bRan\s+0\s+tests\b")),
    # Node --test summary: "pass 0" alongside skipped/todo or "tests 0"
    (re.compile(r"(?mi)^\s*[\u2139i#]?\s*pass\s+0\b"), re.compile(r"(?mi)^\s*[\u2139i#]?\s*(?:skipped|todo)\s+[1-9]\d*\b|^\s*[\u2139i#]?\s*tests\s+0\b")),
    # Python unittest: "Ran 0 tests" (OK with skipped/expected failures is checked with counts below)
    (re.compile(r"\bRan\s+0\s+tests\b"), re.compile(r".")),
    # Pytest: "no tests ran" / "collected 0 items"
    (re.compile(r"(?i)\bno\s+tests\s+ran\b|\bcollected\s+0\s+items\b"), re.compile(r".")),
)
UNITTEST_RAN_RE = re.compile(r"\bRan\s+(\d+)\s+tests?\b")
UNITTEST_OK_META_RE = re.compile(r"\bOK\s*\(([^)]*)\)")
UNITTEST_NONPASS_RE = re.compile(r"\b(?:skipped|expected failures)\s*=\s*(\d+)")
PYTEST_SKIP_ONLY_RE = re.compile(r"(?i)\b[1-9]\d*\s+(?:skipped|xfailed|deselected)\b")
PYTEST_PASSED_RE = re.compile(r"(?i)\b[1-9]\d*\s+passed\b")
PIPE_RE = re.compile(r"(?<!\|)\|(?!\|)")
QUOTED_RE = re.compile(r"'[^']*'|\"(?:\\.|[^\"\\])*\"")
TAIL = 15
WIDTH = 100


def git(root, *args):
    """A git call whose output is decoded as UTF-8, with paths left unescaped."""
    return subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=root, capture_output=True,
                          encoding="utf-8", errors="replace")


def find_bash():
    """Git for Windows' bash.exe, or None. The `bash` on PATH may be WSL's launcher, which runs the
    proof inside Linux against other paths, so the one beside git comes first."""
    try:
        proc = subprocess.run(["git", "--exec-path"], capture_output=True, encoding="utf-8", errors="replace")
        if proc.returncode == 0:
            # <git>/mingw64/libexec/git-core -> <git>/bin/bash.exe
            beside_git = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(proc.stdout.strip()))), "bin", "bash.exe"
            )
            if os.path.isfile(beside_git):
                return beside_git
    except OSError:
        pass
    bash = shutil.which("bash")
    if bash and "\\system32\\" not in bash.lower() and "windowsapps" not in bash.lower():
        return bash
    return None


def shell_of():
    """(argv prefix or None, label for proofs.md). Proofs run in bash with pipefail; on Windows the
    bash is Git for Windows'. With no bash they run in the system shell and a pipe is refused."""
    bash = find_bash() if os.name == "nt" else shutil.which("bash")
    if bash:
        return [bash, "-o", "pipefail", "-c"], f"{bash} -o pipefail"
    fallback = "cmd.exe" if os.name == "nt" else "/bin/sh"
    print(f"check_proofs: WARN - no bash found; proofs run in {fallback}, and a proof with a pipe is "
          "refused: without pipefail its exit code is only the last command's", file=sys.stderr)
    return None, f"{fallback} (no bash: pipes refused)"


def run(root, command, shell):
    """(exit code, output with ANSI codes stripped), stderr interleaved with stdout. `shell` comes from shell_of()."""
    if shell is None and PIPE_RE.search(QUOTED_RE.sub("", command)):
        return 1, ("check_proofs: refused - this command has a pipe and no bash was found to run it with "
                   "pipefail, so its exit code would be only the last command's. Drop the pipe or install bash.")
    proc = subprocess.run(
        shell + [command] if shell else command, shell=shell is None, cwd=root,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
    )
    return proc.returncode, ANSI_RE.sub("", proc.stdout)


def matching_line(output, expected):
    """The first output line holding every word of `expected`, in order, that does not report the test
    as skipped; None when no line does."""
    words = expected.split()
    if not words:
        return None
    pattern = re.compile(".*?".join(re.escape(word) for word in words))
    return next(
        (line for line in output.splitlines() if pattern.search(line) and not SKIPPED_LINE_RE.search(line)), None
    )


def standalone_skipped(output):
    """True when a standalone command exited 0 but its test-runner summary shows zero passing tests
    (only skipped/todo/xfail/deselected or 0 tests collected)."""
    for primary, secondary in STANDALONE_ZERO_PASS_RE:
        if primary.search(output) and secondary.search(output):
            return True
    ran_match = UNITTEST_RAN_RE.search(output)
    ok_meta = UNITTEST_OK_META_RE.search(output)
    if ran_match and ok_meta:
        total = int(ran_match.group(1))
        non_pass = sum(int(n) for n in UNITTEST_NONPASS_RE.findall(ok_meta.group(1)))
        if non_pass >= total:
            return True
    if PYTEST_SKIP_ONLY_RE.search(output) and not PYTEST_PASSED_RE.search(output):
        return True
    return False


def dirty_paths(root):
    """Uncommitted paths outside .specs/: the proofs would run on the working tree, not on HEAD."""
    proc = git(root, "status", "--porcelain")
    if proc.returncode != 0:
        return []
    return [ln[3:] for ln in proc.stdout.splitlines() if ln[3:] and not ln[3:].startswith(".specs/")]


def git_head(root):
    proc = git(root, "rev-parse", "--short", "HEAD")
    return proc.stdout.strip() if proc.returncode == 0 else "unknown"


def cell(text, width=WIDTH):
    return text.replace("|", "/").replace("`", "").strip()[:width]


def tail(output):
    # a fence inside the output would close the block proofs.md puts it in
    return [ln.replace("```", "'''") for ln in output.strip().splitlines()[-TAIL:]] or ["(no output)"]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="check_proofs.py", description="Run every proof checks.md names once.")
    ap.add_argument("feature")
    ap.add_argument("--root", default=".")
    args = ap.parse_args(argv)
    root = os.path.abspath(args.root)
    fdir = os.path.join(root, ".specs", "features", args.feature)
    checks_path = os.path.join(fdir, "checks.md")
    if not os.path.isfile(checks_path):
        print(f"check_proofs: no checks.md under {fdir}", file=sys.stderr)
        return 2
    with open(checks_path, encoding="utf-8") as source:
        lines = unfenced_lines(source.read())
    checks, _duplicates = parse_checks(lines)
    runs = read_runs(lines)

    dirty = dirty_paths(root)
    if dirty:
        print("check_proofs: the working tree is dirty, so no proof ran - commit or stash first: "
              + ", ".join(dirty[:5]), file=sys.stderr)
        return 1

    # Each command runs once, in the order a check first names it.
    commands = []  # (label, command, is a Run group)
    for check in checks.values():
        for proof in check["proofs"]:
            text = unquote(proof)
            match = RUN_PROOF_RE.match(text)
            command = runs.get(match[1]) if match else text
            label = f"Run {match[1]}" if match else None
            if command and command not in (c for _, c, _ in commands):
                commands.append((label or cell(command), command, bool(match)))
    shell, shell_label = shell_of()
    results = {command: run(root, command, shell) for _, command, _ in commands}

    rows = []  # (check id, proof text, result, line)
    for cid, check in checks.items():
        for proof in check["proofs"]:
            text = unquote(proof)
            match = RUN_PROOF_RE.match(text)
            if match and match[1] not in runs:
                rows.append((cid, text, "fail", f"no `Run {match[1]}:` line"))
            elif match:
                code, output = results[runs[match[1]]]
                line = matching_line(output, match[2])
                rows.append((cid, text, "pass" if line else "no test ran", (line or "").strip()))
            else:
                code, output = results[text]
                if code != 0:
                    rows.append((cid, text, "fail", f"exit {code}"))
                elif standalone_skipped(output):
                    rows.append((cid, text, "no test ran", "exit 0 (only skipped/todo or 0 tests ran)"))
                else:
                    rows.append((cid, text, "pass", "exit 0"))
    for label, command, is_run in commands:
        code, _ = results[command]
        if is_run and code:
            rows.append((label, command, "fail", f"exit {code}"))
    failed = sum(1 for _, _, result, _ in rows if result != "pass")

    out = [f"# {args.feature} proofs", "",
           f"**HEAD**: {git_head(root)}",
           f"**Shell**: {shell_label}",
           f"**Result**: {len(rows) - failed} pass, {failed} fail", "",
           "| Proof | Result | Line |", "| --- | --- | --- |"]
    out += [f"| {cid}: {cell(text)} | {result} | {cell(line)} |" for cid, text, result, line in rows]
    out += ["", "## Output", ""]
    for label, command, _ in commands:
        code, output = results[command]
        out += [f"`{cell(label)}` - exit {code}", "", "```", *tail(output), "```", ""]
    with open(os.path.join(fdir, "proofs.md"), "w", encoding="utf-8") as target:
        target.write("\n".join(out).rstrip() + "\n")
    print("\n".join(out[2:5]))
    for cid, text, result, line in rows:
        if result != "pass":
            print(f"  {cid}: {result} - {cell(text, 80)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
