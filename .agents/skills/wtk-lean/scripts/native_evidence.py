"""Structural helpers shared by the pre-build and completion gates."""

import os
import re


RUN_RE = re.compile(r"^\**\s*Run\s+([\w-]+)\s*\**\s*:\s*(.+)$", re.IGNORECASE)
RUN_PROOF_RE = re.compile(r"^run\s+([\w-]+)\s*\|\s*(.*)$", re.IGNORECASE)
RISK_RE = re.compile(r"^\**\s*Risk\s*\**\s*:\s*(.+)$", re.IGNORECASE)
EMPTY_VALUES = {"", "-", "—", "–", "none", "n/a", "na", "nothing", "pending", "unresolved"}


def unfenced_lines(text):
    """Preserve line positions while excluding backtick and tilde fenced examples."""
    lines, fence = [], None
    for line in text.splitlines():
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence:
            if match and match[1][0] == fence[0] and len(match[1]) >= len(fence):
                fence = None
            lines.append("")
        elif match:
            fence = match[1]
            lines.append("")
        else:
            lines.append(line)
    return lines


def usable_value(value):
    value = value.strip().strip("`*").strip()
    return (
        value.lower() not in EMPTY_VALUES
        and not re.fullmatch(r"[\s.…?_\-–—]+", value)
        and not re.search(r"<[^>]*>|^\[[^\]]*\]$|\b(?:TODO|TBD)\b|^placeholder\b", value, re.I)
        and not re.match(r"(?:template|example|sample)\b", value, re.I)
    )


def intent_errors(checks_path):
    """Checks-only work (no sibling plan) keeps its bounded intent in checks.md."""
    plan_path = os.path.join(os.path.dirname(os.path.abspath(checks_path)), "plan.md")
    if os.path.isfile(plan_path) or not os.path.isfile(checks_path):
        return []
    with open(checks_path, encoding="utf-8") as source:
        lines = unfenced_lines(source.read())
    intent, in_intent = [], False
    for line in lines:
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading and len(heading[1]) <= 2:
            in_intent = heading[2].lower() == "intent"
        elif in_intent:
            intent.append(line)
    if usable_value(" ".join(intent)):
        return []
    return ["checks.md: checks-only work requires usable ## Intent; do not create a synthetic plan"]


APPROVAL_DECISION_RE = re.compile(r"^\s*[-*]\s*\**Decision\**\s*:\s*(.*)$", re.IGNORECASE)
PLAN_REVIEW_REVIEWER_RE = re.compile(r"^\s*[-*]\s*\**Reviewer\**\s*:\s*(.*)$", re.IGNORECASE)


def section_field(path, section, field_re):
    """The last `field_re` value inside the level-1/2 `section` of `path`, outside fences; "" when absent."""
    with open(path, encoding="utf-8") as source:
        lines = unfenced_lines(source.read())
    inside, value = False, ""
    for line in lines:
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading and len(heading[1]) <= 2:
            inside = heading[2].lower() == section
        elif inside:
            match = field_re.match(line)
            if match:
                value = match[1]
    return value


# The agent's own decision is this literal; any other text is read as the user's decision.
PROCEED_RE = re.compile(r"^\W*proceed\s*-\s*no\s+open\s+question\W*$", re.IGNORECASE)
FOR_THE_USER_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s+for the user", re.IGNORECASE)
QUESTION_RE = re.compile(r"^\W*(?:open\s+)?question\b", re.IGNORECASE)
PLAN_REVIEW_OUTCOME_RE = re.compile(r"^\s*[-*]\s*\**Outcome\**\s*:\s*(.*)$", re.IGNORECASE)


def section_lines(path, section):
    """The lines inside the level-1/2 `section` of `path`, outside fences."""
    with open(path, encoding="utf-8") as source:
        lines = unfenced_lines(source.read())
    inside, found = False, []
    for line in lines:
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading and len(heading[1]) <= 2:
            inside = heading[2].lower() == section
        elif inside:
            found.append(line)
    return found


def table_rows(lines):
    """Data rows of the markdown tables in `lines`, as lists of cells; header and rule rows are dropped."""
    rows, in_table = [], False
    for line in lines:
        if not line.strip().startswith("|"):
            in_table = False
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        if not in_table:
            in_table = True  # the header row
            continue
        rows.append(cells)
    return rows


def proceed_errors(plan_path):
    """What stops a plan from being built without the user's decision: a question the review left
    for the user, or a one-way door in `Landing`. Either one is the user's to decide."""
    review = section_lines(plan_path, "plan review")
    outcome = section_field(plan_path, "plan review", PLAN_REVIEW_OUTCOME_RE)
    reasons = []
    counts = FOR_THE_USER_RE.findall(outcome)
    if not counts or any(count != "0" for count in counts):
        reasons.append("the `## Plan review` outcome does not read `0 for the user`")
    # The finding's own title sits in the first column and may hold the word.
    if any(QUESTION_RE.match(cell) for row in table_rows(review) for cell in row[1:]):
        reasons.append("a plan-review finding is a `question`")
    if table_rows(section_lines(plan_path, "landing")):
        reasons.append("`## Landing` holds a one-way door")
    if not reasons:
        return []
    return [
        f"plan.md: `Decision: proceed` is refused because {'; '.join(reasons)} - present the plan and "
        "record the user's actual decision"
    ]


def plan_review_errors(checks_path):
    """A feature plan is gated on its review receipt: `## Plan review` with a usable `- Reviewer:`.

    Checks-only work has no plan.md and runs no plan review. Whether the review was adequate stays
    the Verifier's judgment.
    """
    plan_path = os.path.join(os.path.dirname(os.path.abspath(checks_path)), "plan.md")
    if not os.path.isfile(plan_path) or usable_value(section_field(plan_path, "plan review", PLAN_REVIEW_REVIEWER_RE)):
        return []
    return [
        "plan.md: no `## Plan review` receipt with a non-empty `- Reviewer:` line - "
        "run `wtk-plan-review` before checks"
    ]


def approval_errors(checks_path):
    """The native approval receipt is gated on presence: `## Approval` with a usable `- Decision:`.

    The literal `proceed - no open question` is the agent's own decision and is refused when the
    plan holds something the user must decide (see proceed_errors). Any other text is the user's.

    It lives in plan.md, or beside `## Intent` in checks.md when there is no plan. The chat that
    held the approval does not survive a compaction, so a resumed builder finds it here or stops.
    Whether the decision names who approved which revision stays the Verifier's judgment.
    """
    folder = os.path.dirname(os.path.abspath(checks_path))
    plan_path = os.path.join(folder, "plan.md")
    owner = plan_path if os.path.isfile(plan_path) else checks_path
    if not os.path.isfile(owner):
        return []
    decision = section_field(owner, "approval", APPROVAL_DECISION_RE)
    if usable_value(decision):
        # A plan built without a stop: only when nothing in it is the user's to decide.
        return proceed_errors(owner) if owner == plan_path and PROCEED_RE.match(decision) else []
    return [
        f"{os.path.basename(owner)}: no `## Approval` receipt with a non-empty `- Decision:` line - "
        "record the user's actual decision before checks or code, or `proceed - no open question` "
        "when the plan review left nothing for the user and `## Landing` has no door"
    ]


def request_errors(checks_path):
    """The request record is gated on presence: `request.md` beside checks.md with a non-blank line.

    The chat that held the request does not survive a compaction, so the Verifier and a resumed
    builder read it from here. Whether it is verbatim and lists its captures stays the Verifier's judgment.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(checks_path)), "request.md")
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as source:
            if source.read().strip():
                return []
    return [
        "request.md: missing or empty - save the user's request verbatim beside plan.md "
        "before the plan; never rebuild it from memory"
    ]


def unquote(text):
    return text.strip().strip("`").strip()


def read_runs(lines):
    """{name: command} for every `Run <name>: <command>` line outside fenced blocks."""
    runs = {}
    for line in lines:
        match = RUN_RE.match(line.strip())
        if match:
            runs[match[1]] = unquote(match[2])
    return runs


def read_risk(lines):
    """The first `Risk:` line outside fences as (check ids, reason, well formed); None when absent.

    `Risk: none - <reason>` gives no ids. The line names the checks where a weak test costs most:
    faults are injected there, and a surviving fault there is never merely accepted.
    """
    for line in lines:
        match = RISK_RE.match(line.strip())
        if match:
            head, _, reason = unquote(match[1]).partition(" - ")
            none = head.strip().lower() == "none"
            ids = [] if none else re.findall(r"\bC\d+\b", head)
            return ids, reason.strip(), (none or bool(ids)) and usable_value(reason)
    return None
