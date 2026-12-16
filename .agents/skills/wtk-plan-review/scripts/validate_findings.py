#!/usr/bin/env python3
"""
validate_findings.py - deterministic gate for one plan peer-review findings file.

A review that is missing, malformed or self-contradictory must read as an incomplete review,
never as READY. Standard library only; reads the file and never writes.

Usage:
  python3 <skill-dir>/scripts/validate_findings.py --round N <findings-file>

Exit 0 valid; 1 the file is missing or has defects (each printed, naming its element);
2 bad arguments.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

READINESS = ("READY", "BLOCKED", "NEEDS_REWORK")
KEYS = ("schema_version", "review_kind", "round", "readiness", "reviewer", "generated_at")
HEADINGS = ("# Summary", "# Blockers", "# Nits", "# Evidence", "# Deferred Or Follow-Up")
ITEM_SECTIONS = (("# Blockers", "B"), ("# Nits", "N"))
TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})")
PLACEHOLDER = re.compile(r"(?<![A-Za-z0-9_])(TBD|TODO|PLACEHOLDER)(?![A-Za-z0-9_])")


def positive_int(text: str) -> int:
    if not re.fullmatch(r"[0-9]+", text) or int(text) < 1:
        raise argparse.ArgumentTypeError(f"must be a positive integer: {text!r}")
    return int(text)


def split_frontmatter(lines: list[str]) -> tuple[dict[str, str], list[str]] | None:
    if not lines or lines[0].rstrip() != "---":
        return None
    for end in range(1, len(lines)):
        if lines[end].rstrip() == "---":
            pairs = (line.partition(":") for line in lines[1:end])
            return {key.strip(): value.strip() for key, _, value in pairs}, lines[end + 1:]
    return None


def _unfenced_lines(lines: list[str]) -> list[str]:
    """Return lines with fenced code block interiors blanked so `# comments` inside code do not split sections."""
    out: list[str] = []
    fence: str | None = None
    for line in lines:
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence:
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence):
                fence = None
            out.append("")
        elif match:
            fence = match.group(1)
            out.append("")
        else:
            out.append(line)
    return out


def section(body: list[str], heading: str) -> list[str] | None:
    """Lines under a level-1 heading, up to the next unfenced one; None when the heading is absent."""
    masked = _unfenced_lines(body)
    for start, line in enumerate(masked):
        if line.rstrip() == heading:
            rest_masked = masked[start + 1:]
            end = next((i for i, text in enumerate(rest_masked) if text.startswith("# ")), len(rest_masked))
            return body[start + 1:start + 1 + end]
    return None


def defects(text: str, round_number: int) -> list[str]:
    parsed = split_frontmatter(text.splitlines())
    if parsed is None:
        return ["missing or unclosed frontmatter"]
    front, body = parsed
    found: list[str] = [f"missing frontmatter key: {key}" for key in KEYS if not front.get(key)]
    if front.get("schema_version") and front["schema_version"] != "1":
        found.append(f"schema_version must be 1, got {front['schema_version']}")
    if front.get("review_kind") and front["review_kind"] != "plan":
        found.append(f"review_kind must be plan, got {front['review_kind']}")
    if front.get("round") and front["round"] != str(round_number):
        found.append(f"round is {front['round']}, expected {round_number}")
    if front.get("readiness") and front["readiness"] not in READINESS:
        found.append(f"readiness must be one of {', '.join(READINESS)}, got {front['readiness']}")
    if front.get("generated_at") and not TIMESTAMP.fullmatch(front["generated_at"]):
        found.append(f"generated_at is not an ISO-8601 timestamp: {front['generated_at']}")
    for heading in HEADINGS:
        if section(body, heading) is None:
            found.append(f"missing heading: {heading}")
    evidence_lines = section(body, "# Evidence")
    if evidence_lines is not None:
        evidence_text = " ".join(ln.strip() for ln in evidence_lines if ln.strip()).strip("-–—` ")
        if not evidence_text:
            found.append("section # Evidence must not be empty")
    blockers = False
    for heading, prefix in ITEM_SECTIONS:
        lines = section(body, heading)
        if lines is None:
            continue
        masked_lines = _unfenced_lines(lines)
        item_matches = [re.match(rf"## ({prefix}-\d{{3}}) - \S", line) for line in masked_lines]
        item_ids = [m.group(1) for m in item_matches if m]
        if heading == "# Blockers":
            blockers = bool(item_ids)
        seen_ids: set[str] = set()
        for item_id in item_ids:
            if item_id in seen_ids:
                found.append(f"duplicate item id in {heading}: {item_id}")
            seen_ids.add(item_id)
        if not item_ids and not any(line.strip() == "None." for line in masked_lines):
            found.append(f"section {heading} must hold None. or at least one {prefix}-NNN item")
    readiness = front.get("readiness")
    if readiness == "READY" and blockers:
        found.append("readiness is READY but # Blockers holds an item")
    if readiness in ("BLOCKED", "NEEDS_REWORK") and not blockers:
        found.append(f"readiness is {readiness} but # Blockers holds no item")
    found.extend(f"placeholder word: {word}" for word in sorted(set(PLACEHOLDER.findall(text))))
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round", dest="round_number", type=positive_int, required=True)
    parser.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    try:
        text = args.path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        text = ""
    if not text.strip():
        print(f"findings file missing or empty: {args.path}", file=sys.stderr)
        return 1
    problems = defects(text, args.round_number)
    for problem in problems:
        print(f"{args.path}: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(f"findings valid: {args.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
