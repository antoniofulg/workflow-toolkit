"""Contract tests for the Workflow Toolkit skill collection and role packets."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
PUBLIC = (
    "wtk", "wtk-deep-review", "wtk-discover", "wtk-implement", "wtk-knowledge-check",
    "wtk-lean", "wtk-plan", "wtk-plan-review", "wtk-qa", "wtk-qa-execute", "wtk-qa-plan",
    "wtk-reuse-review", "wtk-ship", "wtk-test-audit", "wtk-test-review",
)


def frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0] == "---", f"{path} has no frontmatter"
    end = lines.index("---", 1)
    return {key.strip(): value.strip() for key, _, value in (line.partition(":") for line in lines[1:end])}


def blocks(relative: str) -> list[str]:
    """Logical lines of a skill file: a list item or paragraph joined with its continuation lines."""
    out: list[str] = []
    start_new = True
    for line in (SKILLS / relative).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            start_new = True
        elif start_new or line.startswith(("- ", "|", "#", "```")):
            out.append(line.strip())
            start_new = line.startswith(("|", "#", "```"))
        else:
            out[-1] += " " + line.strip()
    return out


def owns(relative: str, *fragments: str) -> bool:
    """True when one logical line of the file carries every fragment: the rule sits where it is owned."""
    return any(all(fragment in block for fragment in fragments) for block in blocks(relative))


def section(relative: str, heading: str) -> list[str]:
    """Logical lines under the `## heading` of a skill file, up to the next `## ` heading."""
    out: list[str] = []
    inside = False
    for block in blocks(relative):
        if block.startswith("## "):
            inside = block == f"## {heading}"
        elif inside:
            out.append(block)
    return out


def owns_in(relative: str, heading: str, *fragments: str) -> bool:
    """True when one logical line under the file's `## heading` carries every fragment."""
    return any(all(fragment in block for fragment in fragments) for block in section(relative, heading))


UIUX = "wtk/references/ui-ux.md"


def test_public_skill_contracts() -> None:
    for name in PUBLIC:
        path = SKILLS / name / "SKILL.md"
        assert path.is_file(), f"missing public skill {name}"
        fields = frontmatter(path)
        assert fields.get("name") == name
        assert fields.get("description", "").strip(), f"{name}: missing description"
        assert len(fields["description"]) <= 1024
    for old in ("workflow-spec-driven", "wspecify", "wdesign", "wtasks", "wimplement", "wverify", "wqa", "wreview"):
        assert not (SKILLS / old).exists(), f"obsolete skill remains: {old}"


def test_router_is_thin_and_on_demand() -> None:
    router = (SKILLS / "wtk/SKILL.md").read_text(encoding="utf-8")
    assert len(router.splitlines()) <= 150
    assert "wtk-lean" in router and "wtk-discover" in router
    assert "wtk-deep-review" in router and "wtk-qa" in router and "wtk-ship" in router
    assert "references/security.md" in router and "references/ui-ux.md" in router
    assert "Do not preload quality, UI, security" in router
    assert "A diagnosis with no unresolved product or architecture choice" in router
    assert "route to discovery merely because the cause is unknown" in router
    assert not re.search(r"workflow-spec-driven|/wspecify|/wtasks|/wimplement|/wverify", router)


def test_artifact_contracts_remain_distinct() -> None:
    discover = (SKILLS / "wtk-discover/SKILL.md").read_text(encoding="utf-8")
    plan = (SKILLS / "wtk-plan/SKILL.md").read_text(encoding="utf-8")
    implement = (SKILLS / "wtk-implement/SKILL.md").read_text(encoding="utf-8")
    lean = (SKILLS / "wtk-lean/SKILL.md").read_text(encoding="utf-8")
    assert ".design/<name>.md" in discover
    assert "organised by **vertical slice**" in discover
    assert ".tasks/<name>.md" in plan
    assert ".checks/<feature>.md" in implement
    assert ".specs/features/<feature>/plan.md" in lean or ".specs/features/<feature>/plan.md" in (SKILLS / "wtk/SKILL.md").read_text(encoding="utf-8")
    assert ".specs/features/<feature>/plan.md" not in plan
    assert ".specs/features/<feature>/plan.md" not in implement
    assert "whole slices" in lean and "fresh Verifier" in lean
    assert "A build agent never spawns another agent at all" in implement


def test_project_owned_route_is_frozen_and_native_files_are_preserved() -> None:
    route = SKILLS / "wtk-lean/scripts/workflow_route.py"
    assert route.is_file()
    text = route.read_text(encoding="utf-8")
    assert "workflow.json" in text
    assert ".wtk.toml" not in text
    guidance = SKILLS / "wtk/references/agent-selection.md"
    assert guidance.is_file()
    for relative in (
        "wtk/SKILL.md", "wtk-lean/SKILL.md", "wtk-lean/references/build.md",
        "wtk-lean/references/verify.md", "wtk-implement/SKILL.md",
        "wtk-implement/references/verify.md", "wtk-deep-review/SKILL.md",
        "wtk-deep-review/references/orchestration.md", "wtk-deep-review/references/subagent-runtimes.md",
        "wtk/references/context-handoff.md", "wtk/references/git.md",
        "wtk/references/review-rounds.md", "wtk-qa/SKILL.md", "wtk-qa-plan/SKILL.md",
        "wtk-qa-execute/SKILL.md", "wtk-qa-execute/references/qa-execution.md", "wtk-ship/SKILL.md",
    ):
        path = SKILLS / relative
        source = path.read_text(encoding="utf-8")
        links = re.findall(r"\[[^\]]+\]\(([^)#]*agent-selection\.md)(?:#[^)]*)?\)", source)
        assert links and all((path.parent / target).resolve() == guidance.resolve() for target in links), relative
        assert "--native-provider" not in source and "agent_file" not in source, relative
    qa = frontmatter(SKILLS / "wtk-qa/SKILL.md")
    assert "agent" not in qa and qa.get("context") != "fork"


def test_router_references_resolve() -> None:
    router = SKILLS / "wtk"
    text = (router / "SKILL.md").read_text(encoding="utf-8")
    links = re.findall(r"\[[^\]]+\]\((references/[^)#]+)(?:#[^)]*)?\)", text)
    assert links, "router must expose its shared references"
    for target in links:
        assert (router / target).is_file(), f"missing router reference: {target}"
    for token in re.findall(r"(?:\.agents/skills/)?[\w./-]+/scripts/[\w-]+\.py", text):
        assert (ROOT / token.lstrip("./")).is_file(), f"{router}: missing {token}"


def test_screens_judge_inputs_exclude_code() -> None:
    assert owns(UIUX, "**Dispatch:**", "fresh screens judge", "same turn as the Verifier")
    assert owns(UIUX, "**Inputs:**", "binding captures", "<capture>.running.png", "listed departures",
                "never source, diff or handoff")
    for relative in ("wtk-lean/references/verify.md", "wtk-implement/references/screens.md"):
        path = SKILLS / relative
        links = re.findall(r"\]\(([^)#]*ui-ux\.md)#screens-judge-ui\)", path.read_text(encoding="utf-8"))
        assert links and all((path.parent / target).resolve() == (SKILLS / UIUX).resolve() for target in links), relative


def test_screens_report_schema_is_defined() -> None:
    assert owns(UIUX, "**Round**: 1")
    assert owns(UIUX, "**HEAD**: <short sha")
    assert owns(UIUX, "| Screen | Compared with | Verdict | Finding |")
    assert owns(UIUX, "| Element | Result | Picture draws |")
    assert owns(UIUX, "a `differs` row names its category as `differs - <category>`")
    assert owns(UIUX, "| differs - arrangement | expiry and CVC on a second row |")
    assert owns(UIUX, "`differs` categories", "`controls`", "`arrangement`", "`copy`", "`drawing`", "`render`")
    assert owns(UIUX, "**Verdict:**", "`diverges`", "`matches`")


def test_screens_resized_tell_is_defined() -> None:
    assert owns(UIUX, "**Resized:**", "reads smaller in the picture", "`differs - resized`")


def test_screens_later_rounds_halt_on_stall() -> None:
    assert owns(UIUX, "**Later rounds:**", "reopens only the `differs` rows", "`differs - regression`",
                "raises `**Round**` by one", "Rounds continue without asking",
                "a `differs` row that stalls goes to the user", "review-rounds.md#escalation")
    for banned in ("There is no round 3", "`**Round**` above 2"):
        assert not owns(UIUX, banned), banned


def test_verifier_judges_each_check_test() -> None:
    verify = "wtk-lean/references/verify.md"
    assert owns(verify, "write one `## Checks` row", "the test", "`Holds`", "`yes`", "`no`", "`unsure`")
    assert owns(verify, "read `proofs.md`") or owns(verify, "## 2. Read `proofs.md`")
    assert owns(verify, "| Check | Test | Holds | Evidence |")
    assert owns(verify, "for each check on `checks.md`'s `Risk:` line and each `unsure` row", "five faults at most")
    assert owns("wtk/references/verify-core.md", "`Risk:` line", "`unsure`", "does not run")


def test_pruning_keeps_mandatory_mutation() -> None:
    contract = "wtk/references/test-contract.md"
    assert owns(contract, "Pruning and test review", "keep a mutation or manual-fault run over their whole scope mandatory")
    assert owns(contract, "Re-run mutation over the scope")
    assert owns(contract, "Outside the `Risk:` checks a survivor is recorded `accepted - <reason>`")
    review = (SKILLS / "wtk-test-review/SKILL.md").read_text(encoding="utf-8")
    assert "**Mutate.**" in review and "test-contract.md#mutation" in review


def test_lean_request_record_is_written_at_plan() -> None:
    assert owns("wtk-lean/references/plan.md", "Before the first question", "verbatim",
                "`.specs/features/<feature>/request.md`", "`Captures:` line", "by path")
    assert owns("wtk-lean/SKILL.md", "request.md", "the user's request, verbatim")


def test_lean_verifier_reads_request_record() -> None:
    verify = "wtk-lean/references/verify.md"
    assert owns(verify, "**It receives:**", "`request.md`")
    assert owns(verify, "Hand it this file", "`request.md`")
    assert owns(verify, "Derive concerns and sources from", "`request.md`", "sentence by sentence",
                "not only against the plan")
    assert "original request" not in (SKILLS / verify).read_text(encoding="utf-8")


def test_lean_criteria_reviewer_gets_request_record() -> None:
    assert owns("wtk-lean/references/checks.md", "fresh criteria review", "handing the reviewer", "`request.md`")


def test_lean_hook_can_allow_trailers() -> None:
    build = (SKILLS / "wtk-lean/references/build.md").read_text(encoding="utf-8")
    hook = next(block for block in re.findall(r"```bash\n(.*?)```", build, re.S) if "#!/bin/sh" in block)
    command = next(line for line in hook.splitlines() if "check_commit.py" in line)
    flags = re.findall(r"\s(--[a-z-]+)", command.split("check_commit.py", 1)[1])
    assert "--allow-trailers" in flags and '"$@"' in command, command
    script = str(SKILLS / "wtk-lean/scripts/check_commit.py")
    message = "feat(wtk): add lean router\n\nCo-Authored-By: Bot <bot@example.test>"
    refused = subprocess.run([sys.executable, script, "--message", message], capture_output=True, text=True)
    allowed = subprocess.run([sys.executable, script, "--message", message, *flags], capture_output=True, text=True)
    assert refused.returncode == 1, refused.stdout
    assert allowed.returncode == 0, allowed.stdout


def test_lean_answers_are_not_the_approval() -> None:
    assert owns("wtk-lean/references/plan.md", "Answers", "not the approval", "presented again",
                "never recorded as the receipt's `Decision`")


def test_lean_capture_is_not_the_whole_request() -> None:
    assert owns("wtk-lean/references/plan.md", "shows part of the request", "each sentence",
                "no capture draws", "criterion or a question", "what the user sees")


def test_lean_asks_about_sample_data() -> None:
    assert owns("wtk-lean/references/plan.md", "Ask", "running app", "sample data", "handover")


def test_lean_first_slice_is_end_to_end() -> None:
    build = "wtk-lean/references/build.md"
    assert owns(build, "first slice", "thin", "end to end", "before any other")
    assert owns(build, "Never build one layer for every slice first")
    assert owns(build, "slice that turns out to be a layer", "cut again by outcome", "before it is built")
    text = (SKILLS / build).read_text(encoding="utf-8")
    assert "order, decomposition" not in text


def test_verifier_leaves_app_data_alone() -> None:
    assert owns("wtk/references/verify-core.md", "changes no data the running app holds",
                "outside the repository", "stubbed response", "throwaway copy", "names which in the report")


def test_lean_provenance_pins_upstream() -> None:
    meta = json.loads((SKILLS / "wtk-lean/.skill-meta.json").read_text(encoding="utf-8"))
    assert meta["sourceCommit"] == "32147a035b53393046d572b31bcf9dc2a7e5b5c9"
    # the registry hash of the upstream skill directory at that commit
    assert meta["contentHash"] == "af3fac3f1741d891dcd0f68f490d9610ff683024ce879a49598c983ba0b17b07"
    notice = (SKILLS / "wtk-lean/NOTICE.md").read_text(encoding="utf-8")
    for adapted in ("proof runner", "build preflight", "compaction gates", "screens judge"):
        assert adapted in notice, adapted
    assert owns("wtk-lean/NOTICE.md", "3.2.0", "`586a794`")
    for adapted in ("request record", "commit trailer and untracked check", "capture rule", "tracer-bullet slice order"):
        assert owns("wtk-lean/NOTICE.md", "3.2.0", adapted), adapted
    assert owns("wtk-lean/NOTICE.md", "keeps the checks, proofs and Verifier report", "3.x removed")
    assert owns("wtk-lean/NOTICE.md", "upstream 3.4.0", "`32147a0`", "`verified_sha` line")
    for adapted in ("bash with `pipefail`", "skipped-line guard", "UTF-8 decoding", "commits touching only `.specs/`"):
        assert owns("wtk-lean/NOTICE.md", "`tlc-spec-driven` 5.1.0", adapted), adapted
    for refused in ("plan-break line", "removal of `request.md`", "3.4.0 `review.md` format", "`tlc-spec-driven` 5.0.0 slice format"):
        assert owns("wtk-lean/NOTICE.md", "Refused from those releases", refused), refused


def test_discover_format_stays_interface_neutral() -> None:
    fmt = "wtk-discover/references/document-format.md"
    assert owns(fmt, "contract line may be a command", "an exported symbol", "an event topic")
    assert owns(fmt, "data part may describe a store that is not a SQL table")


DISCOVER_SKILL = "wtk-discover/SKILL.md"


def test_discover_two_questions_rule() -> None:
    assert owns(DISCOVER_SKILL, "earns its place by passing one of two questions",
                "two people on the team disagree about it, or be surprised by it",
                "somebody outside the team have to be told, or data migrated")


def test_discover_handover_runs_the_validator() -> None:
    assert owns(DISCOVER_SKILL, "Run the validator", "<skill-dir>/scripts/validate_design.py", "Fix every error")
    assert (SKILLS / "wtk-discover/scripts/validate_design.py").is_file()


def test_discover_fresh_reader_review() -> None:
    assert owns(DISCOVER_SKILL, "hand it only the document and the repository",
                "quote the two lines that conflict")
    assert owns(DISCOVER_SKILL, "Where no fresh reader is available, say so in the handover")
    assert owns(DISCOVER_SKILL, "Know when to stop",
                "Stop when a run raises no question about something hard to reverse that Open does not already list")


def test_discover_judgment_questions() -> None:
    text = (SKILLS / DISCOVER_SKILL).read_text(encoding="utf-8")
    steps = [text.index(marker) for marker in ("**1. Run the validator.**", "**2. Give it to a reader", "**3. Answer what only judgment can.**")]
    assert steps == sorted(steps)
    assert owns(DISCOVER_SKILL, "Can a person stop after the Summary")
    assert owns(DISCOVER_SKILL, "every behaviour row, data field and contract line pass one of the two questions")
    assert text.index("Can a person stop after the Summary") > steps[2]


def test_discover_keeps_project_additions() -> None:
    additions = {
        "artifact handoff": ("artifact handoff", "artifacts.md#product-and-decision-artifacts"),
        "Evidence section": ("### Evidence",),
        "signal table": ("| Signal | Focused evidence | What it can settle |",),
        "decision store": ("project decision store", "artifacts.md#decision-store"),
        "wtk-plan handoff": ("Planning starts from the document in `wtk-plan`",),
        "product-signal example heading": ("### Example 4: Discovery from a product signal",),
        "product-signal example": ("Analytics shows checkout abandonment", "error tracking has payment errors"),
        "identifier ceiling": ("Identifier ceiling: route, command, event, exported symbol, table, column, class, glossary term",),
        "artifact path": (".design/<name>.md",),
        "vertical slice": ("organised by **vertical slice**",),
    }
    for name, fragments in additions.items():
        assert owns(DISCOVER_SKILL, *fragments), name


def test_discover_frontmatter_stays_the_packs() -> None:
    fields = frontmatter(SKILLS / DISCOVER_SKILL)
    assert fields["name"] == "wtk-discover"
    assert fields["version"].strip("'\"") == json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]


def test_discover_provenance_pins_upstream() -> None:
    meta = json.loads((SKILLS / "wtk-discover/.skill-meta.json").read_text(encoding="utf-8"))
    assert meta["sourceCommit"] == "d4ab26545b16ed7cfec01bd7fdee0f5305b89d86"
    # the registry hash of the upstream skill directory at that commit
    assert meta["contentHash"] == "e76c2dc3b32297bb54aaf511266f96273fecd94dbdc9f18d2fcc93be5c250748"
    assert meta["license"] == "CC-BY-4.0"


def test_notice_names_the_discover_adaptation() -> None:
    assert owns("../../NOTICE.md", "`wtk-discover`", "adaptation", "`tlc-discover`",
                "(.agents/skills/wtk-discover/.skill-meta.json)")
    assert (ROOT / ".agents/skills/wtk-discover/.skill-meta.json").is_file()


def test_ui_and_delivery_boundaries_stay_local() -> None:
    uiux = (ROOT / ".agents/skills/wtk/references/ui-ux.md").read_text(encoding="utf-8")
    ship = (SKILLS / "wtk-ship/SKILL.md").read_text(encoding="utf-8")
    assert "uiux.md" in uiux and "written in Specify" in uiux
    assert "close_feature.py" in ship
    assert "feature branch push, one pull request, and merge" in ship
    assert re.search(r"deploy", ship, re.IGNORECASE)
    assert "force-push" in ship and "direct push to `main`" in ship


ROUNDS = "wtk/references/review-rounds.md"
SHIP = "wtk-ship/SKILL.md"
SETTINGS = "wtk/references/project-settings.md"
RULE_LINK = "review-rounds.md#deep-review-on-every-feature"
REPO_README = "../../README.md"
REPO_AGENTS = "../../AGENTS.md"


def test_cadence_rule_runs_after_the_verifier() -> None:
    assert owns(ROUNDS, "When its independent Verifier passes", "one `wtk-deep-review` discovery round",
                "`<feature base>..HEAD`", "before final QA and delivery")
    assert owns(ROUNDS, "Before final QA, the feature's Deep Review reaches `SHIP`")


def test_cadence_rule_repeats_until_ship() -> None:
    assert owns(ROUNDS, "While the verdict is `FIX_BEFORE_SHIP`", "one incremental remediation check",
                "`reviewed_head..HEAD`", "repeat until the verdict is `SHIP`")
    assert owns(ROUNDS, "**wtk-deep-review**", "Every feature", "until the verdict is `SHIP` or `stall_attempts` halts")


def test_cadence_rule_halts_on_stall() -> None:
    assert owns(ROUNDS, "Halt after three attempts (`stall_attempts`)", "without measurable progress",
                "return to the user without delivery")
    assert owns(ROUNDS, "[Escalation](#escalation) still halts a stalled loop")


def test_cadence_rule_returns_rework_to_the_user() -> None:
    assert owns(ROUNDS, "On `REWORK`, stop remediation", "return the structural rationale to the user")


def test_cadence_rule_scopes_to_feature_artifacts() -> None:
    assert owns(ROUNDS, "A feature is work carrying Lean artifacts", "checks-only `checks.md`",
                "modular `.tasks`/`.checks` artifacts", "whatever kind of file it changes")
    for excluded in ("bounded maintenance", "documentation-only", "instruction-only", "filed-issue fixes"):
        assert owns(ROUNDS, "Work run without those artifacts starts no Deep Review", excluded), excluded
    assert owns(ROUNDS, "A Minor-only batch starts none either")


def test_cadence_agent_selection_states_every_feature() -> None:
    selection = "wtk/references/agent-selection.md"
    assert owns(selection, "| `deep_review` |", "every feature, until `SHIP`", RULE_LINK)
    assert owns(selection, "version 4 `workflow.json`", "Deep Review runs on every feature until `SHIP`")


def test_cadence_verify_references_link_the_rule() -> None:
    for verify in ("wtk-lean/references/verify.md", "wtk-implement/references/verify.md"):
        text = (SKILLS / verify).read_text(encoding="utf-8")
        assert owns(verify, "After a passing report", "Deep Review", RULE_LINK, "before QA and delivery"), verify
        assert text.count(RULE_LINK) == 1, verify
        assert "FIX_BEFORE_SHIP" not in text, f"{verify} restates the procedure"


def test_cadence_homes_link_the_rule() -> None:
    assert owns("wtk-lean/SKILL.md", "every feature runs Deep Review until `SHIP`", RULE_LINK)
    assert owns("wtk-deep-review/SKILL.md", "Every feature runs this review", "until `SHIP`", RULE_LINK)
    assert owns("wtk/references/validation.md", "| Feature close |", "Deep Review on every feature until `SHIP`", RULE_LINK)
    assert owns(REPO_README, "every feature runs Deep Review until `SHIP`", RULE_LINK)
    assert owns(REPO_AGENTS, "Deep Review on every feature until `SHIP`", RULE_LINK)
    for home in ("wtk-lean/SKILL.md", "wtk-deep-review/SKILL.md", "wtk/references/validation.md", REPO_README, REPO_AGENTS):
        text = " ".join((SKILLS / home).read_text(encoding="utf-8").split())
        assert "incremental remediation check over" not in text, f"{home} restates the procedure"


def test_cadence_old_wording_is_absent() -> None:
    sources = [path.relative_to(SKILLS).as_posix() for path in sorted(SKILLS.rglob("*.md"))]
    for relative in [*sources, REPO_README, REPO_AGENTS]:
        for block in blocks(relative):
            if not re.search(r"on[- ]demand", block, re.IGNORECASE):
                continue
            if not re.search(r"deep[- _]review", block, re.IGNORECASE):
                continue
            allowed = "deep review: on demand" in block or block.startswith("| `deep review` |")
            assert allowed, f"{relative}: {block[:120]}"


def test_cadence_rule_replaces_the_old_sentences() -> None:
    text = (SKILLS / ROUNDS).read_text(encoding="utf-8")
    assert len(text.splitlines()) < 160
    for old in ("on demand by default", "nothing waits for it unless one was requested",
                "until no Critical/Major is open or `stall_attempts` halts |"):
        assert old not in text, old


def test_cadence_ship_requires_ship_on_the_delivered_head() -> None:
    assert owns(SHIP, "read the last round of `.wtk-deep-review/<target>/state.json`", "its verdict is `SHIP`",
                "its `head` is the delivered head", "`git diff --name-only <head>..HEAD`",
                "only paths under `.specs/features/<feature>/`")
    assert owns(SHIP, "then pass the [Deep Review gate](#deep-review-gate)")
    assert owns(SHIP, "Modular closeout", "the Deep Review gate included")


def test_cadence_ship_runs_the_missing_round() -> None:
    for trigger in ("When that file is absent", "the verdict differs", "any other path changed after `head`",
                    "a merge from main included"):
        assert owns(SHIP, trigger, "run the missing round first", "incremental when prior state exists"), trigger
    assert owns(SHIP, "Write the record below only from that file", "never from memory or a report")


def test_cadence_ship_records_the_review_line() -> None:
    assert owns(SHIP, "`Deep Review: SHIP, round <n>, reviewed_head <full sha>`", "in the pull request description")


def test_cadence_ship_exempts_only_delivered_maintenance() -> None:
    assert owns(SHIP, "Bounded maintenance on work already delivered", "no feature directory or modular feature artifact",
                "needs no Deep Review")
    assert owns(SHIP, "While those artifacts exist", "[Deep Review gate](#deep-review-gate) applies to every change")


def test_cadence_setting_declares_its_values() -> None:
    assert owns(SETTINGS, "- deep review: on demand")
    assert owns(SETTINGS, "| `deep review` |", RULE_LINK, "`wtk-ship`", "`every feature`", "`on demand` runs it only when invoked",
                "Ask about any other value and read it as `every feature` until answered")
    row = next(block for block in blocks(SETTINGS) if block.startswith("| `deep review` |"))
    assert row.split("|")[3].strip().startswith("`every feature`"), "the default column leads with the default"


def test_cadence_on_demand_setting_limits_the_rule() -> None:
    assert owns(ROUNDS, "Under `deep review: on demand`", "[settings](project-settings.md)",
                "Deep Review runs only when it is invoked")
    assert owns(SHIP, "Under `deep review: on demand`", "this gate applies only to a review that ran")


def test_cadence_setup_interview_names_the_setting() -> None:
    assert owns("wtk-setup/references/interview.md", "| WTK settings |", "Deep Review cadence (`deep review`)")


def test_readme_names_the_python_floor() -> None:
    assert owns(REPO_README, "**Runtime requirements.**", "Python 3.9 or later")


SELECTION = "wtk/references/agent-selection.md"


def test_selection_follows_a_routing_table_without_requiring_one() -> None:
    assert owns(SELECTION, "A routing table in the user's or project's agent instructions owns the choice",
                "do not override them per task")
    assert owns(SELECTION, "WTK keeps no copy of the table or of model names", "requires no role")


def test_selection_falls_back_to_a_per_task_choice() -> None:
    assert owns(SELECTION, "With no routing table, or when the host lacks the role it names, choose per task",
                "at the session's own model and effort by default", "higher for ambiguous or hard-to-reverse",
                "lower for mechanical or read-only work", "When unsure, choose the higher setting")
    assert owns(SELECTION, "Record a role you could not use as a limitation")
    assert owns(SELECTION, "Do not ask the human to choose or approve an agent, model or effort",
                "do not wait for an answer about them", "State the selection and dispatch")
    text = " ".join((SKILLS / SELECTION).read_text(encoding="utf-8").split())
    assert "Never substitute" not in text and "name the missing role" not in text


def test_selection_keeps_independence_on_every_host() -> None:
    assert owns(SELECTION, "One requirement holds on every host", "a fresh session that did not write what it judges",
                "at the builder's model and effort or higher")
    assert owns(SELECTION, "Stop a dispatch only when the host has no way to run a fresh non-author session")
    assert owns("wtk-deep-review/SKILL.md", "`deep_review` stage", "fresh sessions that did not write the change")
    for relative in ("wtk-deep-review/SKILL.md", "wtk-deep-review/references/orchestration.md",
                     "wtk-deep-review/references/subagent-runtimes.md", "wtk-plan-review/SKILL.md", "../../README.md"):
        assert "verifier-risk" not in (SKILLS / relative).read_text(encoding="utf-8"), relative
    named = [path.relative_to(SKILLS).as_posix() for path in sorted(SKILLS.rglob("*.md"))
             if "verifier-risk" in path.read_text(encoding="utf-8")]
    assert named == [], named
    assert owns("wtk/references/validation.md", "[Agent selection](agent-selection.md) chooses the Verifier",
                "higher setting for a risk-area fix")


def test_plan_stops_only_for_a_user_decision() -> None:
    constraints = "wtk/references/construction-constraints.md"
    assert owns(constraints, "Stop for the user only when the plan holds something that is theirs to decide",
                "asked for the work and not only for a plan", "`0 for the user`", "no one-way door",
                "`- Decision: proceed - no open question`", "build without waiting")
    assert owns(constraints, "A `question`, a `Landing` row or a planning-only request still stops")
    assert owns("wtk-lean/references/plan.md", "nothing for the user to decide is built without a stop", "proceed rule")
    assert owns("../../README.md", "no open question and no one-way door", "built without a stop")


PERSISTENCE = "wtk/references/persistence.md"
PERSISTENCE_HEADINGS = (
    "Queries", "Indexes", "Pagination", "Transactions", "Transaction duration", "Locks", "Migrations",
    "Async jobs", "While building", "Persistence audit",
)
PERSISTENCE_TRIGGER = ("**Read when:** a change adds or alters a query, schema or migration, transaction boundary, "
                       "writing job, or read over a collection")
# heading -> one tuple of key terms per catalog entry of the plan's criterion 2 table
PERSISTENCE_CATALOG = {
    "Queries": (("N+1",), ("same statement",), ("one join", "batched"), ("unbounded read",), ("not used",),
                ("in memory",), ("indexed column",)),
    "Indexes": (("no index", "filter, sort or join"), ("foreign key",), ("composite", "equality first", "range or sort last"),
                ("tenancy", "soft-delete"), ("index nothing reads",)),
    "Pagination": (("deep offset",), ("keyset", "non-unique")),
    "Transactions": (("partial state",), ("lost update",), ("write skew",), ("check-then-act",), ("isolation level",)),
    "Transaction duration": (("external call",), ("idle in transaction",), ("connection pool",), ("external effect",)),
    "Locks": (("lock order", "deadlock"), ("lock wait", "connection")),
    "Migrations": (("lock or rewrite", "populated table"), ("blocking lock",), ("default or not-null",),
                   ("removed while", "deployed version"), ("backfill", "schema transaction")),
    "Async jobs": (("idempotent",), ("retry", "repeats an effect")),
}
PERSISTENCE_VENDORS = (
    "postgres", "mysql", "mariadb", "sqlite", "oracle", "mongodb", "redis", "dynamodb", "cassandra", "rails",
    "activerecord", "django", "prisma", "hibernate", "sqlalchemy", "sequelize", "typeorm", "laravel", "eloquent",
    "knex", "drizzle", "strong_migrations", "queryrecorder", "flyway", "liquibase", "alembic",
)


def test_persistence_reference_shape() -> None:
    lines = (SKILLS / PERSISTENCE).read_text(encoding="utf-8").splitlines()
    first = next(line for line in lines if line.strip() and not line.startswith("#"))
    assert first.startswith(PERSISTENCE_TRIGGER), first
    headings = [line[3:] for line in lines if line.startswith("## ")]
    for heading in PERSISTENCE_HEADINGS:
        assert heading in headings, heading


def test_persistence_catalog_entries() -> None:
    text = (SKILLS / PERSISTENCE).read_text(encoding="utf-8").lower()
    for vendor in PERSISTENCE_VENDORS:
        assert vendor not in text, vendor
    assert sum(len(entries) for entries in PERSISTENCE_CATALOG.values()) == 32
    for heading, entries in PERSISTENCE_CATALOG.items():
        bullets = [block for block in section(PERSISTENCE, heading) if block.startswith("- ")]
        assert len(bullets) >= len(entries), heading
        for terms in entries:
            assert any(all(term.lower() in bullet.lower() for term in terms) for bullet in bullets), (heading, terms)
        for bullet in bullets:
            assert "Proof:" in bullet, (heading, bullet[:40])


def test_persistence_reference_under_160_lines() -> None:
    assert len((SKILLS / PERSISTENCE).read_text(encoding="utf-8").splitlines()) < 160


def test_persistence_rules_moved_from_test_contract() -> None:
    contract = (SKILLS / "wtk/references/test-contract.md").read_text(encoding="utf-8")
    assert "Persistence queries, migrations and local stress proofs" not in contract
    building = "While building"
    assert owns_in(PERSISTENCE, building, "explicit projection")
    assert owns_in(PERSISTENCE, building, "no unbounded read")
    assert owns_in(PERSISTENCE, building, "N+1")
    assert owns_in(PERSISTENCE, building, "index coverage", "filter, sort and join predicates")
    assert owns_in(PERSISTENCE, building, "query-plan or seeded-volume check", "locally before verification",
                   "record its evidence", "adopts one", "high-volume path")
    assert owns_in(PERSISTENCE, building, "seeded legacy rows", "rollback or N-1 compatibility")
    assert owns_in(PERSISTENCE, building, "async effects", "idempotency", "dead-letter", "without fixed-time `sleep`")


def test_persistence_routing_rows() -> None:
    for relative in ("../../AGENTS.md", "wtk/SKILL.md"):
        text = (SKILLS / relative).read_text(encoding="utf-8")
        rows = [line for line in text.splitlines() if line.startswith("|") and "persistence.md" in line]
        assert len(rows) == 1, (relative, rows)
        assert "query" in rows[0] and "transaction" in rows[0] and "job" in rows[0], rows[0]


def test_migrations_sweep_names_persistence_rubric() -> None:
    orchestration = "wtk-deep-review/references/orchestration.md"
    assert owns(orchestration, "| `migrations` |", "`wtk/references/persistence.md`", "`Migrations`")
    jobs = (SKILLS / "wtk-deep-review/scripts/build_jobs.py").read_text(encoding="utf-8")
    lens = jobs[jobs.index('"migrations": ('):jobs.index('"consistency": (')]
    assert "references/persistence.md" in lens and "`Migrations`" in lens


def test_persistence_links_replace_restatements() -> None:
    assert owns("wtk-lean/references/plan.md", "| Performance budget |", "persistence.md")
    assert owns("wtk-setup/references/interview.md", "| Database and lifecycle |", "persistence.md")


AUDIT = "Persistence audit"
FAIL_CATEGORIES = ("growth", "plan", "race", "duplicate", "overfetch", "atomicity", "unbounded", "duration", "lock",
                   "migration", "idempotency")


def test_persistence_trigger_owned_by_coordinator() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Trigger:**", "coordinator decides", "`<feature base>..HEAD`")
    assert owns_in(PERSISTENCE, AUDIT, "data-access path", "changed query, schema or migration",
                   "transaction boundary", "writing job", "read over a collection", "new caller of existing data access inside a loop")
    assert owns_in(PERSISTENCE, AUDIT, "`fires`", "matching files", "`n/a - <reason>`", "dispatch record")
    assert owns_in(PERSISTENCE, AUDIT, "[context recovery](context-handoff.md#record-dispatch-and-reconcile-ownership)")
    assert owns_in(PERSISTENCE, AUDIT, "Lean and modular routes", "every profile")


def test_persistence_auditor_dispatch() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "`fires`", "one fresh non-author auditor", "same turn as the Verifier",
                   "`verification` stage")
    assert owns_in(PERSISTENCE, AUDIT, "`n/a`", "dispatches none")


def test_persistence_auditor_isolation() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "writes only `persistence-audit.md`")
    assert owns_in(PERSISTENCE, AUDIT, "throwaway scripts outside the repository")
    assert owns_in(PERSISTENCE, AUDIT, "same `git status --porcelain`", "before and after")
    assert owns_in(PERSISTENCE, AUDIT, "disposable database", "the running app and the Verifier do not use")
    assert owns_in(PERSISTENCE, AUDIT, "records its ownership", "arms cleanup before startup", "reports residue",
                   "[runtime lifecycle](runtime-lifecycle.md)")


def test_persistence_audit_row_schema() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**HEAD**: <short sha", "**Round**: 1")
    assert owns_in(PERSISTENCE, AUDIT, "| Path | Concern | Method | Evidence | Verdict | Proposed fix |")
    for method in ("measured", "plan", "static"):
        assert owns_in(PERSISTENCE, AUDIT, "**Method:**", f"`{method}`"), method
    assert owns_in(PERSISTENCE, AUDIT, "**Verdict:**", "`holds`", "`fails - <category>`", "`unproven - <missing capability>`")
    for category in FAIL_CATEGORIES:
        assert owns_in(PERSISTENCE, AUDIT, "**`fails` categories:**", f"`{category}`"), category
    assert owns_in(PERSISTENCE, AUDIT, "`holds` row with `measured` or `plan`", "the command and the observed values",
                   "both query counts", "the plan line", "number of concurrent runs")


def test_persistence_growth_probe() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Growth probe:**", "10 and with 100 driving items", "within any page or batch cap")
    assert owns_in(PERSISTENCE, AUDIT, "**Growth probe:**", "`fails - growth`", "query per added item")
    assert owns_in(PERSISTENCE, AUDIT, "**Growth probe:**", "only per batch", "`holds`", "batch size recorded")


def test_persistence_plan_probe() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Plan probe:**", "10,000 rows per touched table", "refreshed statistics")
    assert owns_in(PERSISTENCE, AUDIT, "**Plan probe:**", "whole-table read", "sort with no index", "under 10% of rows",
                   "`fails - plan`")
    assert owns_in(PERSISTENCE, AUDIT, "**Plan probe:**", "10% or more", "`holds`", "measured selectivity")


def test_persistence_race_probe() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Contention probe:**", "two executions on separate connections",
                   "both reads forced before either write")
    assert owns_in(PERSISTENCE, AUDIT, "**Contention probe:**", "lost write", "duplicate row", "`fails - race`")
    assert owns_in(PERSISTENCE, AUDIT, "**Contention probe:**", "cannot be forced", "20 times",
                   "`holds - no loss in 20 runs`")


def test_persistence_unproven_rule() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Unproven:**", "`unproven - <missing capability>`")
    assert owns_in(PERSISTENCE, AUDIT, "**Unproven:**", "`static` read of every catalog heading")
    assert owns_in(PERSISTENCE, AUDIT, "**Unproven:**", "install nothing")


def test_persistence_fails_row_names_fix() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "each `fails` row", "proposed fix", "literal index definition", "query shape",
                   "lock or constraint")


LEAN_VERIFY = "wtk-lean/references/verify.md"
IMPLEMENT_VERIFY = "wtk-implement/references/verify.md"


def test_verifier_copies_persistence_decision() -> None:
    for relative in (LEAN_VERIFY, IMPLEMENT_VERIFY):
        assert owns_in(relative, AUDIT, "Copy the coordinator's decision", "`**Persistence audit**:`",
                       "`persistence-audit.md`", "`n/a - <reason>`"), relative
        assert owns_in(relative, AUDIT, "never read `persistence-audit.md`"), relative
        assert owns_in(relative, AUDIT, "`n/a`", "finds a data-access path", "FAIL finding", "one `file:line`"), relative
        assert owns_in(relative, AUDIT, "`fires`", "finds none", "note", "the audit stands"), relative
        assert owns_in(relative, AUDIT, "only failure", "dispatches the auditor", "re-verifies scoped"), relative
        assert owns_in(relative, AUDIT, "[persistence](../../wtk/references/persistence.md#persistence-audit)"), relative


def test_persistence_fix_route() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Fix route:**", "`fails` row", "builder", "Verifier's fix route", "`checks.md` unchanged")
    assert owns_in(PERSISTENCE, AUDIT, "**Fix route:**", "regression test", "where a test can hold the fix",
                   "query-count assertion", "constraint or concurrency test")
    assert owns_in(PERSISTENCE, AUDIT, "**Fix route:**", "next round's evidence", "cites that test or the re-measured values")


def test_persistence_rounds() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Rounds:**", "reopens only the `fails` rows and the paths the fix touched",
                   "raises `**Round**` by one", "writes the new `**HEAD**`")
    assert owns_in(PERSISTENCE, AUDIT, "**Rounds:**", "Deep Review, QA or ship remediation", "touches a file named in the audit",
                   "adds a data-access path", "re-dispatches the auditor for those rows only")
    assert owns_in(PERSISTENCE, AUDIT, "**Rounds:**", "keeps `**Round**` unless a row fails")
    assert owns_in(PERSISTENCE, AUDIT, "**Rounds:**", "Rounds continue without asking",
                   "a `fails` row that stalls returns to the user", "review-rounds.md#escalation")
    assert not owns(PERSISTENCE, "`fails` row at round 3")


def test_persistence_unproven_is_reported() -> None:
    for relative in (LEAN_VERIFY, IMPLEMENT_VERIFY):
        assert owns_in(relative, AUDIT, "`unproven` count", "limit"), relative
    assert owns_in("wtk-ship/SKILL.md", "Delivery authority", "each `unproven` row of `persistence-audit.md`", "delivery notes")


def test_persistence_auditor_named_beside_verifier() -> None:
    link = "persistence.md"
    assert owns_in("wtk-lean/SKILL.md", "Core contract", "persistence auditor", "same turn as the Verifier", link)
    assert owns("wtk-lean/references/build.md", "persistence auditor", "same turn as the Verifier", link)
    assert owns("wtk/references/agent-selection.md", "| `verification` |", "persistence auditor", "same turn as the Verifier", link)
    assert owns_in("wtk-implement/SKILL.md", "Verify", "persistence auditor", "same turn as the Verifier", link)
    for relative in (LEAN_VERIFY, IMPLEMENT_VERIFY):
        assert owns_in(relative, AUDIT, "persistence auditor", "same turn as the Verifier", link), relative


def test_ship_rechecks_persistence_audit() -> None:
    assert owns_in("wtk-ship/SKILL.md", "Active feature closeout", "`persistence-audit.md`", "promotion commits",
                   "file its `Path` column names", "adds a data-access path")


def test_changelog_names_persistence_audit_line() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    release = changelog.split("## [8.0.0]", 1)[1].split("\n## [", 1)[0]
    assert "`**Persistence audit**:`" in release and "every Lean verification report" in release


def test_persistence_setting_declared() -> None:
    assert owns(SETTINGS, "- persistence: seed `<command>`; query log `<method>`; plan `<command>`; volume <rows per table>")
    row = next(block for block in blocks(SETTINGS) if block.startswith("| `persistence` |"))
    default = row.split("|")[3].lower()
    assert "the stack's own test database, fixtures and query log" in default, default
    assert "10,000 rows per touched table" in default, default
    assert "a probe with no available capability yields `unproven` rows" in default, default
    listing = (ROOT / "tools/shared/tests/qa-skills.test.ts").read_text(encoding="utf-8")
    keys = next(line for line in listing.splitlines() if '"commit validator"' in line or '"test-audit"' in line)
    declared = listing[listing.index("for (const key of ["):listing.index("]) {", listing.index("for (const key of ["))]
    assert '"persistence"' in declared, keys


def test_setup_lists_persistence_setting() -> None:
    assert owns("wtk-setup/references/interview.md", "| WTK settings |", "`persistence`")


def test_persistence_duplicate_probe() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Duplicate probe:**", "records the statements", "one request or job execution")
    assert owns_in(PERSISTENCE, AUDIT, "**Duplicate probe:**", "same statement with the same parameters",
                   "more than once", "`fails - duplicate`")


def test_persistence_overfetch_probe() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Overfetch probe:**", "separate lookups", "one join or one batched statement",
                   "`fails - overfetch`")
    assert owns_in(PERSISTENCE, AUDIT, "**Overfetch probe:**", "fetched column no caller reads", "`fails - overfetch`")
    assert owns_in(PERSISTENCE, AUDIT, "**Overfetch probe:**", "names the replacing statement")


def test_persistence_atomicity_probe() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Atomicity probe:**", "two or more writes", "single outcome")
    assert owns_in(PERSISTENCE, AUDIT, "**Atomicity probe:**", "injects a failure between the writes")
    assert owns_in(PERSISTENCE, AUDIT, "**Atomicity probe:**", "any of those writes remains", "`fails - atomicity`")


def test_persistence_repeated_use_probe() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Repeated-use probe:**", "writes rows", "reads a table its own use grows",
                   "50 times", "rows accumulate")
    assert owns_in(PERSISTENCE, AUDIT, "**Repeated-use probe:**", "call 50 issues more queries than call 1", "`fails - growth`")
    assert owns_in(PERSISTENCE, AUDIT, "**Repeated-use probe:**", "call 50 returns more rows than call 1",
                   "no limit in the statement", "`fails - unbounded`")


def test_persistence_database_without_setting() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**No setting:**", "no `persistence` setting", "creates the disposable database",
                   "existing test-database mechanism and migrations")
    assert owns_in(PERSISTENCE, AUDIT, "**No setting:**", "seed scripts outside the repository")
    assert owns_in(PERSISTENCE, AUDIT, "**No setting:**", "starts no kind of service the project does not already start")


INTERVIEW = "wtk-setup/references/interview.md"
BASELINE = "Small baseline to propose"
PERSISTENCE_COMMANDS = ("create a disposable test database", "seed it", "capture issued statements",
                        "read a query plan", "build an index without blocking writes")


def test_setup_proposes_persistence_guideline() -> None:
    assert owns_in(INTERVIEW, BASELINE, "database engine, data-access library and test runner", "from the repository")
    assert owns_in(INTERVIEW, BASELINE, "project-owned persistence guideline", "project's concrete commands")
    for command in PERSISTENCE_COMMANDS:
        assert owns_in(INTERVIEW, BASELINE, "project-owned persistence guideline", command), command


def test_setup_writes_persistence_guideline_only_when_adopted() -> None:
    assert owns_in(INTERVIEW, BASELINE, "no guideline and no `persistence` setting", "unless the user adopts the proposal")
    assert owns_in(INTERVIEW, BASELINE, "on adoption", "guideline in the project's owning guidance location")
    assert owns_in(INTERVIEW, BASELINE, "on adoption", "its commands under the `persistence` key")


def test_persistence_auditor_reads_project_guideline() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Project guideline:**", "read the project's adopted persistence guideline",
                   "before probing")
    assert owns_in(PERSISTENCE, AUDIT, "**Project guideline:**", "none exists", "use the defaults of the `persistence` setting")


def test_persistence_auditor_uses_declared_setting() -> None:
    assert owns_in(PERSISTENCE, AUDIT, "**Setting:**", "`persistence` key is present", "declared")
    for part in ("seed", "query log", "plan", "volume"):
        assert owns_in(PERSISTENCE, AUDIT, "**Setting:**", f"`{part}`"), part
    assert owns_in(PERSISTENCE, AUDIT, "**Setting:**", "each absent part takes its default",
                   "[project settings](project-settings.md)")


def test_verifier_rounds_halt_on_stall_not_on_a_count() -> None:
    assert owns(ROUNDS, "or a Verifier, persistence-auditor or screens-judge round leaves a gap", "Halt after three attempts (`stall_attempts`)",
                "on the same fingerprint or gap without measurable progress")
    for relative in ("wtk-lean/references/verify.md", "wtk-implement/references/verify.md"):
        text = (SKILLS / relative).read_text(encoding="utf-8")
        assert owns(relative, "re-verify without asking", "closes gaps", "review-rounds.md#escalation"), relative
        assert "bounded to **three** rounds" not in text, relative
        assert "three-round bound" not in text, relative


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
