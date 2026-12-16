"""Contract tests for the wtk-plan-review skill: findings validator and owned instruction rules."""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from test_phase_skills import ROOT, SKILLS, blocks, frontmatter, owns

SKILL = "wtk-plan-review/SKILL.md"
PROMPT = "wtk-plan-review/references/reviewer-prompt.md"
VALIDATOR = SKILLS / "wtk-plan-review/scripts/validate_findings.py"

KEYS = ("schema_version", "review_kind", "round", "readiness", "reviewer", "generated_at")
HEADINGS = ("# Summary", "# Blockers", "# Nits", "# Evidence", "# Deferred Or Follow-Up")
BLOCKER = "## B-001 - Door has a live alternative\n\n- Section: Landing\n- Issue: the shape is not final.\n"
NIT = "## N-001 - Vague title\n\n- Section: Flow\n- Issue: unclear hop.\n"


def findings(
    *, readiness: str = "BLOCKED", round_: int = 1, blockers: str = BLOCKER, nits: str = "None.",
    drop_key: str | None = None, drop_heading: str | None = None, extra: str = "",
) -> str:
    values = {
        "schema_version": "1", "review_kind": "plan", "round": str(round_), "readiness": readiness,
        "reviewer": "claude-opus", "generated_at": "2026-11-12T10:00:00Z",
    }
    front = "\n".join(f"{key}: {values[key]}" for key in KEYS if key != drop_key)
    sections = {
        "# Summary": "Two sentences explaining the verdict.",
        "# Blockers": blockers,
        "# Nits": nits,
        "# Evidence": "plan.md read in full.",
        "# Deferred Or Follow-Up": "None.",
    }
    body = "\n\n".join(f"{heading}\n\n{text}" for heading, text in sections.items() if heading != drop_heading)
    return f"---\n{front}\n---\n\n{body}\n{extra}"


def validate(content: str | None, *args: str, round_: str = "1") -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "review-findings.md"
        if content is not None:
            path.write_text(content, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(VALIDATOR), "--round", round_, *args, str(path)],
            capture_output=True, text=True,
        )


def output(result: subprocess.CompletedProcess[str]) -> str:
    return result.stdout + result.stderr


def test_validator_accepts_valid_findings() -> None:
    for readiness, blockers in (("READY", "None."), ("BLOCKED", BLOCKER), ("NEEDS_REWORK", BLOCKER)):
        for nits in ("None.", NIT):
            result = validate(findings(readiness=readiness, blockers=blockers, nits=nits))
            assert result.returncode == 0, f"{readiness}: {output(result)}"


def test_validator_rejects_missing_or_empty_file() -> None:
    missing = validate(None)
    assert missing.returncode == 1 and "review-findings.md" in output(missing)
    empty = validate("")
    assert empty.returncode == 1 and "review-findings.md" in output(empty)


def test_validator_names_each_missing_element() -> None:
    for key in KEYS:
        result = validate(findings(drop_key=key))
        assert result.returncode == 1 and key in output(result), f"{key}: {output(result)}"
    for heading in HEADINGS:
        result = validate(findings(drop_heading=heading))
        assert result.returncode == 1 and heading in output(result), f"{heading}: {output(result)}"


def test_validator_rejects_bad_readiness_and_round() -> None:
    bad = validate(findings(readiness="MAYBE"))
    assert bad.returncode == 1 and "readiness" in output(bad)
    wrong_round = validate(findings(round_=2), round_="1")
    assert wrong_round.returncode == 1 and "round is 2, expected 1" in output(wrong_round)


def test_validator_rejects_empty_item_section() -> None:
    for blockers, nits, section in (("Nothing to report.", "None.", "# Blockers"), ("None.", "Looks fine.", "# Nits")):
        result = validate(findings(readiness="NEEDS_REWORK", blockers=blockers, nits=nits))
        assert result.returncode == 1 and section in output(result), f"{section}: {output(result)}"
    wrong_prefix = validate(findings(readiness="BLOCKED", blockers="None.", nits=BLOCKER))
    assert wrong_prefix.returncode == 1 and "# Nits" in output(wrong_prefix)


def test_validator_rejects_ready_with_blocker() -> None:
    result = validate(findings(readiness="READY", blockers=BLOCKER))
    assert result.returncode == 1 and "READY" in output(result)


def test_validator_rejects_non_ready_without_blocker() -> None:
    for readiness in ("BLOCKED", "NEEDS_REWORK"):
        result = validate(findings(readiness=readiness, blockers="None."))
        assert result.returncode == 1 and readiness in output(result), f"{readiness}: {output(result)}"
        assert validate(findings(readiness=readiness, blockers=BLOCKER)).returncode == 0


def test_validator_rejects_placeholder_words() -> None:
    for word in ("TBD", "TODO", "PLACEHOLDER"):
        result = validate(findings(readiness="READY", blockers="None.", extra=f"\nOpen: {word} later.\n"))
        assert result.returncode == 1 and word in output(result), f"{word}: {output(result)}"
    contained = validate(findings(readiness="READY", blockers="None.", extra="\nSee TBDX, TODOS, PLACEHOLDERS and MYTODO.\n"))
    assert contained.returncode == 0, output(contained)


def test_validator_rejects_empty_evidence_and_handles_fences() -> None:
    empty_ev = findings(readiness="READY", blockers="None.").replace("plan.md read in full.", "   ")
    res = validate(empty_ev)
    assert res.returncode == 1 and "# Evidence" in output(res), output(res)

    fenced_blockers = "```bash\n# repro command\necho test\n```\n\n" + BLOCKER
    res_fenced = validate(findings(readiness="BLOCKED", blockers=fenced_blockers))
    assert res_fenced.returncode == 0, output(res_fenced)

    dup_blockers = BLOCKER + "\n" + BLOCKER
    res_dup = validate(findings(readiness="BLOCKED", blockers=dup_blockers))
    assert res_dup.returncode == 1 and "duplicate item id" in output(res_dup), output(res_dup)


def test_validator_argument_errors_exit_2() -> None:
    def run(*args: str) -> int:
        return subprocess.run([sys.executable, str(VALIDATOR), *args], capture_output=True, text=True).returncode

    assert run("--round", "1") == 2
    assert run("some-path.md") == 2
    assert run("--round", "0", "some-path.md") == 2
    assert run("--round", "x", "some-path.md") == 2
    assert run("--round", "-1", "some-path.md") == 2


def test_skill_dispatches_default_reviewer() -> None:
    assert owns(
        SKILL, "With no reviewer named in the request", "dispatch without asking",
        "one fresh non-author reviewer chosen under [agent selection]",
        "the routing table's verification role when the project has one", "risk-area role",
        "risk area of [fix verification]",
    )


def test_skill_reports_no_plan() -> None:
    assert owns(SKILL, "no resolvable `plan.md`", "`no plan found`", "dispatch nothing")


def test_skill_dispatches_named_reviewers() -> None:
    assert owns(SKILL, "Reviewers named in the request", "dispatched without asking", "in place of the default")


def test_skill_reports_undispatchable_default() -> None:
    assert owns(
        SKILL, "With no host mechanism for a fresh non-author session",
        "`incomplete review`", "naming that gap", "enable fresh subagents/an independent session",
        "write no receipt", "stop before the plan is presented",
    )


def test_prompt_requires_adversarial_code_and_request_checks() -> None:
    assert owns(PROMPT, "Original user request (`request.md`")
    assert owns(PROMPT, "Real repository files, schemas, queries, callers")
    assert owns(PROMPT, "TRY TO BREAK THE PLAN")
    assert owns(PROMPT, "Adversarial scenarios & failure modes")
    assert owns(PROMPT, "Data access & scale traps")
    assert owns(SKILL, "two or more independent reviewers with distinct adversarial lenses")
    assert owns(SKILL, "declined - <reason>", "stops automatic proceed")


def test_skill_brief_overrides_role_format() -> None:
    assert owns(
        SKILL, "The brief states", "prompt replaces the role's own report format",
        "role with no file-write tool", "names the write mechanism",
    )


def test_skill_never_substitutes_reviewer() -> None:
    assert owns(SKILL, "cannot dispatch", "is named", "never substitute another reviewer")


def test_prompt_scopes_reviewer() -> None:
    assert owns(SKILL, "Dispatch each reviewer as a fresh session that did not author the plan")
    assert owns(SKILL, "writes only `.wtk-plan-review/<feature>/round<N>-<reviewer>.md`")
    prompt = (SKILLS / PROMPT).read_text(encoding="utf-8")
    for fragment in ("{plan_path}", "{checks_path}", "`## Sources`", "exactly one file, `{findings_path}`"):
        assert fragment in prompt, fragment
    assert owns(PROMPT, "Checks, when present")


def test_prompt_template_passes_validator() -> None:
    prompt = (SKILLS / PROMPT).read_text(encoding="utf-8")
    template = re.search(r"```\n(---\n.*?)```", prompt, re.DOTALL).group(1)
    filled = template.replace("{round}", "1").replace("{reviewer}", "claude-opus")
    filled = filled.replace("READY|BLOCKED|NEEDS_REWORK", "READY").replace("<ISO-8601 timestamp>", "2026-11-12T10:00:00Z")
    result = validate(filled)
    assert result.returncode == 0, output(result)


def test_skill_reports_incomplete_review() -> None:
    assert owns(SKILL, "validate_findings.py --round <N> <file>", "on each file")
    assert owns(SKILL, "Re-dispatch a reviewer whose file is missing or invalid once", "`incomplete review`", "write no receipt")
    assert owns(SKILL, "Report `reviewed`")
    assert "`ready`" not in (SKILLS / SKILL).read_text(encoding="utf-8")


def test_prompt_targets_plan_shape() -> None:
    assert owns(PROMPT, "`Flow`", "`Impact`", "`Relations`", "`Surface`", "`Landing`", "`Out of scope`")
    assert owns(PROMPT, "DO NOT report what `validate_plan.py` already rejects")


def test_skill_applies_valid_findings_without_asking() -> None:
    assert owns(SKILL, "apply each blocker and nit you judge valid to `plan.md`", "without asking the user which to apply")


def test_skill_records_user_owned_finding_as_question() -> None:
    assert owns(
        SKILL, "would change a `Landing` row, scope, or another user-owned product decision",
        "leaves `plan.md` unchanged for that finding", "record it as `question`",
    )


def test_skill_records_disposition_in_receipt() -> None:
    assert owns(SKILL, "| Finding | Reviewer | Disposition | Changed |")
    assert owns(
        SKILL, "Record every finding in one row of this table", "no separate disposition file",
        "`applied`", "`declined - <reason>`", "`question`",
    )
    assert "round<N>-disposition.md" not in (SKILLS / SKILL).read_text(encoding="utf-8")


def test_skill_updates_answered_question() -> None:
    assert owns(
        SKILL, "When the user answers a `question`", "update its row and the `- Outcome:` counts",
        "run no new round unless the user asks",
    )


def test_skill_defines_receipt() -> None:
    assert owns(SKILL, "On `reviewed`", "write this `## Plan review` receipt in `plan.md`")
    assert owns(SKILL, "- Reviewer: <role or name, resolved model when exposed>")
    assert owns(SKILL, "- Round: <N>")
    assert owns(SKILL, "- Outcome: <applied count> applied, <declined count> declined, <question count> for the user")
    assert owns(SKILL, "| Finding | Reviewer | Disposition | Changed |")


def test_selftest_mutates_plan_review_receipt() -> None:
    sys.path.insert(0, str(SKILLS / "wtk-lean/scripts"))
    import selftest

    fixture = (SKILLS / "wtk-lean/scripts/fixtures/plan.md").read_text(encoding="utf-8")
    cases = {desc: (validator, artifact, mutate, code) for validator, artifact, desc, mutate, code, _ in selftest.CASES}
    for desc in ("remove the plan review receipt", "empty plan review reviewer"):
        validator, artifact, mutate, code = cases[desc]
        assert (validator, artifact, code) == ("validate_checks", "plan.md", 1), desc
        assert mutate(fixture) != fixture, desc


def test_skill_never_writes_approval() -> None:
    assert owns(SKILL, "never writes the plan's `## Approval` receipt", "never approves")


def test_skill_rounds_on_request_and_no_approval() -> None:
    assert owns(SKILL, "Run another round only when the user asks", "the changed plan", "the prior findings", "the disposition")
    assert owns(SKILL, "never writes the plan's `## Approval` receipt")


LEAN_PLAN = "wtk-lean/references/plan.md"


def test_lean_plan_requires_review() -> None:
    assert owns(LEAN_PLAN, "Once `validate_plan.py` exits 0", "run [`wtk-plan-review`]", "before the plan is presented")


def test_lean_plan_checks_only_skips_review() -> None:
    assert owns(LEAN_PLAN, "A checks-only feature runs no plan review")


def test_lean_plan_presents_disposition() -> None:
    assert owns(LEAN_PLAN, "Present the plan with the review's disposition table and each `question` finding")


def test_lean_plan_rereviews_approved_plan() -> None:
    assert owns(
        LEAN_PLAN, "When `validate_checks.py` refuses a plan that already holds `## Approval`",
        "run `wtk-plan-review`", "present the revised plan with its disposition table",
        "replace `## Approval` only with a new human decision",
    )


def test_lean_plan_has_no_offer() -> None:
    text = (SKILLS / LEAN_PLAN).read_text(encoding="utf-8")
    for phrase in ("offering", "offer nothing", "The offer adds no stop", "decline the review"):
        assert phrase not in text, phrase


def test_router_routes_plan_review() -> None:
    assert owns("wtk/SKILL.md", '"peer review the plan"', "`wtk-plan-review`")


def test_plan_review_stage_selectable() -> None:
    selection = "wtk/references/agent-selection.md"
    assert owns(selection, "| `plan_review` |", "`wtk-plan-review`", "every Lean feature plan", "default reviewer", "named reviewers replace it")
    assert owns(selection, "`plan_review` runs for every Lean feature plan", "default reviewer", "named reviewers replace it")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        for command in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "init"]):
            subprocess.run(["git", "-C", str(root), *command], check=True, capture_output=True)
        row = {
            "role": "verifier", "provider": "host", "model": "model-x", "effort": "high",
            "rationale": "The human picked this reviewer for the plan.", "limitations": [],
        }
        selection = root / "selection.json"
        selection.write_text(json.dumps({
            "version": 4, "feature": "demo", "checkout": str(root), "stages": {"plan_review": row},
        }), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SKILLS / "wtk-lean/scripts/workflow_route.py"), "--root", str(root),
             "--feature", "demo", "--selection-file", str(selection)],
            capture_output=True, text=True,
        )
        assert result.returncode == 0, output(result)
        assert json.loads(result.stdout)["stages"] == {"plan_review": row}


README = "../../README.md"
OLD_RULE_PHRASES = (
    "on demand", "on-demand", "opt-in", "you pick", "human picks", "the user picks", "the user selects",
    "pick one or more", "which items to apply", "selected items", "`findings to select`", "the offer",
    "offers it", "an automatic gate",
)


def test_catalog_describes_required_review() -> None:
    description = frontmatter(SKILLS / SKILL)["description"]
    assert "required" in description and "every Lean feature plan" in description, description
    assert owns(SKILL, "Every Lean feature plan runs this review", "before it is presented")
    assert owns("wtk-lean/SKILL.md", "Every feature plan then passes the required", "`wtk-plan-review`")
    assert owns("wtk-lean/SKILL.md", "| Before presenting the plan |", "`wtk-plan-review`")
    assert owns(README, "| `wtk-plan-review` |", "every Lean feature plan", "required step of the Lean plan")


def test_old_rule_phrases_absent() -> None:
    lean_plan = (SKILLS / LEAN_PLAN).read_text(encoding="utf-8")
    confirm = lean_plan.split("## Then confirm, and only then write checks", 1)[1].split("\n## ", 1)[0]
    targets = {SKILL: (SKILLS / SKILL).read_text(encoding="utf-8"), f"{LEAN_PLAN} confirm": confirm}
    for relative in ("wtk/references/agent-selection.md", README):
        mentions = [block for block in blocks(relative)
                    if any(name in block.lower() for name in ("plan_review", "wtk-plan-review", "plan review"))]
        assert mentions, relative
        targets[relative] = "\n".join(mentions)
    for target, text in targets.items():
        for phrase in OLD_RULE_PHRASES:
            assert phrase.lower() not in text.lower(), f"{target}: {phrase}"


def test_refusal_lists_name_plan_review_receipt() -> None:
    for relative in (
        "wtk/references/construction-constraints.md", README, "wtk-lean/SKILL.md",
        "wtk-lean/references/checks.md", "wtk-lean/references/build.md",
    ):
        assert owns(relative, "refuses", "`## Plan review` receipt"), relative
    script = (SKILLS / "wtk-lean/scripts/validate_checks.py").read_text(encoding="utf-8")
    assert "`## Plan review` receipt" in ast.get_docstring(ast.parse(script))
    assert owns("wtk-lean/references/checks.md", "`## Plan review` receipt", "(plan.md#then-confirm-and-only-then-write-checks)")
    assert "## Then confirm, and only then write checks" in (SKILLS / LEAN_PLAN).read_text(encoding="utf-8")


def test_receipt_format_has_one_home() -> None:
    literal = "- Outcome: <applied count> applied"
    fixtures = SKILLS / "wtk-lean/scripts/fixtures"
    homes = {
        path.relative_to(SKILLS).as_posix() for path in SKILLS.rglob("*")
        if path.is_file() and fixtures not in path.parents
        and literal in path.read_text(encoding="utf-8", errors="ignore")
    }
    assert homes == {SKILL}, homes


def test_review_output_ignored() -> None:
    lines = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".wtk-plan-review/*" in lines
    ignored = subprocess.run(
        ["git", "-C", str(ROOT), "check-ignore", "-q", ".wtk-plan-review/demo/round1-reviewer.md"],
    )
    assert ignored.returncode == 0


def test_changelog_records_required_review() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    # In the 6.6.0 release that shipped it; newer sections above have their own Changed lists.
    newer, released = changelog.split("\n## [6.5.0]", 1)
    changed = newer.split("\n## [6.6.0]", 1)[1].split("### Changed", 1)[1].split("\n### ", 1)[0]
    assert "`wtk-plan-review` is a required step of every Lean feature plan" in changed
    section = released.split("\n## [6.3.0]", 1)[1].split("\n## [", 1)[0]
    assert (
        "- `wtk-plan-review` runs an on-demand peer review of an unapproved Lean plan with reviewers the user picks;\n"
        "  `validate_findings.py` rejects a missing or malformed findings file, and `wtk-lean` offers the review when\n"
        "  the plan is risky. The full WTK set is now 16 skills.\n"
    ) in section


def test_readme_credits_upstream() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    paragraph = next(block for block in readme.split("\n\n") if "Pedro Nauck" in block)
    assert "`wtk-plan-review`" in paragraph and "`spec-peer-review`" in paragraph


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-k", dest="pattern")
    pattern = parser.parse_args().pattern
    tests = [
        function for name, function in sorted(globals().items())
        if name.startswith("test_") and (pattern is None or pattern in name)
    ]
    if not tests:
        raise SystemExit(f"no tests matched: {pattern}")
    for function in tests:
        function()
    print(f"{len(tests)} passed, 0 failed")
