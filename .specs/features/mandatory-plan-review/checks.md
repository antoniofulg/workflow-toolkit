# Mandatory plan review checks

Profile: standard
Risk: C18, C19, C20 - the gate is the only mechanism; a weak test lets an unreviewed plan into Checks or blocks a checks-only feature
Build: none - skills-only pack; `package.json` has no build, type check or lint command
Plan: `.specs/features/mandatory-plan-review/plan.md`

29 checks in 4 slices · 1 one-way door · 1 open, of which 0 block

Open: AC 26 (`knowledge/wiki/decisions/fix-verification.md`) is outside the approved scope until the
user gives an explicit yes for the `knowledge/` write; it has no check and the builder does not touch it.

Every proof is a lone command judged by its exit code. `tools/test_plan_review.py -k <name>` exits
non-zero with `no tests matched` when the name selects nothing. Prose rules are asserted with `owns`
from `tools/test_phase_skills.py`: every fragment on one logical line of the owning file.

## Checks

### S1 - Lean requires the review before presenting a plan

**C1** - `wtk-lean/references/plan.md` requires running `wtk-plan-review` after `validate_plan.py` exits 0 and before the plan is presented (PREV-01, AC 1)
Proof: `python3 tools/test_plan_review.py -k test_lean_plan_requires_review`

**C2** - `wtk-lean/references/plan.md` states a checks-only feature runs no plan review (PREV-01, AC 2)
Proof: `python3 tools/test_plan_review.py -k test_lean_plan_checks_only_skips_review`

**C3** - `wtk-lean/references/plan.md` holds no offer of the review and no sentence allowing it to be declined: the strings "offering", "offer nothing", "The offer adds no stop" and "decline the review" are absent (PREV-01, AC 3)
Proof: `python3 tools/test_plan_review.py -k test_lean_plan_has_no_offer`

### S2 - The review runs without extra stops

**C4** - With no reviewer named, `wtk-plan-review/SKILL.md` dispatches without asking one reviewer in the routing table's verification role, its risk-area role when the plan touches a fix-verification risk area (PREV-02, AC 4)
Proof: `python3 tools/test_plan_review.py -k test_skill_dispatches_default_reviewer`

**C5** - Reviewers named in the request are dispatched "in place of the default", asserted on the same logical line as "Reviewers named in the request" (PREV-02, AC 5)
Proof: `python3 tools/test_plan_review.py -k test_skill_dispatches_named_reviewers`

**C6** - A named reviewer that cannot be dispatched is named and never substituted (PREV-02, AC 6)
Proof: `python3 tools/test_plan_review.py -k test_skill_never_substitutes_reviewer`

**C7** - With no verification role in the routing table or no fresh non-author dispatch, the skill reports `incomplete review` naming the missing role and the `--reviewers` remedy, writes no receipt and stops before the plan is presented (PREV-02, AC 7)
Proof: `python3 tools/test_plan_review.py -k test_skill_reports_undispatchable_default`

**C8** - The dispatch brief states that the reviewer prompt replaces the role's own report format and names the write mechanism when the role has no file-write tool (PREV-02, AC 8)
Proof: `python3 tools/test_plan_review.py -k test_skill_brief_overrides_role_format`

**C9** - The planner applies each blocker and nit it judges valid to `plan.md` without asking the user which to apply (PREV-02, AC 9)
Proof: `python3 tools/test_plan_review.py -k test_skill_applies_valid_findings_without_asking`

**C10** - A finding that would change a `Landing` row, scope or another user-owned product decision leaves `plan.md` unchanged and is recorded as `question` (PREV-02, AC 10)
Proof: `python3 tools/test_plan_review.py -k test_skill_records_user_owned_finding_as_question`

**C11** - Every finding gets one row in the receipt's disposition table `| Finding | Reviewer | Disposition | Changed |` with `applied`, `declined - <reason>` or `question`, and the skill names no `round<N>-disposition.md` file (PREV-02, AC 11)
Proof: `python3 tools/test_plan_review.py -k test_skill_records_disposition_in_receipt`

**C12** - A findings file missing or invalid after one re-dispatch of that reviewer yields `incomplete review` and no receipt; the skill names the outcome `reviewed` and never the outcome `ready` (PREV-02, AC 12)
Proof: `python3 tools/test_plan_review.py -k test_skill_reports_incomplete_review`

**C13** - `wtk-lean/references/plan.md` requires the presentation to include the disposition table and each `question` finding (PREV-02, AC 13)
Proof: `python3 tools/test_plan_review.py -k test_lean_plan_presents_disposition`

**C14** - An answered `question` updates its disposition row and the `- Outcome:` counts, and no new round runs unless the user asks (PREV-02, AC 14)
Proof: `python3 tools/test_plan_review.py -k test_skill_updates_answered_question`

**C15** - `wtk-plan-review/SKILL.md` states it never writes the plan's `## Approval` receipt (PREV-02, AC 15)
Proof: `python3 tools/test_plan_review.py -k test_skill_never_writes_approval`

**C16** - `wtk-plan-review/SKILL.md` keeps the `no plan found` outcome: no resolvable `plan.md` dispatches nothing (PREV-02, Surface)
Proof: `python3 tools/test_plan_review.py -k test_skill_reports_no_plan`

### S3 - A plan with no review on record cannot enter Checks

**C17** - On `reviewed`, the skill has the planner write the `## Plan review` receipt in `plan.md` with `- Reviewer:`, `- Round:`, `- Outcome:` and the disposition table (PREV-03, AC 16, door 1)
Proof: `python3 tools/test_plan_review.py -k test_skill_defines_receipt`

**C18** - `validate_checks.py` exits 1 and prints "plan.md: no `## Plan review` receipt with a non-empty `- Reviewer:` line" and "run `wtk-plan-review` before checks" for a feature whose `plan.md` has no `## Plan review` section (PREV-03, AC 17)
Proof: `python3 tools/test_tlc_validators.py -k test_checks_rejects_plan_without_plan_review`

**C19** - `validate_checks.py` exits 1 with the same error when `## Plan review` exists and its `- Reviewer:` value is each of: empty, spaces, `-`, `<role>` (PREV-03, AC 17)
Proof: `python3 tools/test_tlc_validators.py -k test_checks_rejects_empty_plan_review_reviewer`

**C20** - `validate_checks.py` prints no `## Plan review` error for a checks-only feature (no `plan.md`, `## Intent` and `## Approval` in `checks.md`), with the same return code as the unchanged fixture (PREV-03, AC 18)
Proof: `python3 tools/test_tlc_validators.py -k test_checks_only_needs_no_plan_review`

**C21** - `validate_checks.py` prints no `## Plan review` error and returns the fixture's baseline code for the fixture plan holding the receipt (PREV-03, Surface)
Proof: `python3 tools/test_tlc_validators.py -k test_checks_accepts_recorded_plan_review`

**C22** - When `validate_checks.py` refuses a plan that already holds `## Approval`, `wtk-lean/references/plan.md` has the planner run `wtk-plan-review`, present the revised plan with its disposition table and replace `## Approval` only with a new human decision (PREV-03, AC 19)
Proof: `python3 tools/test_plan_review.py -k test_lean_plan_rereviews_approved_plan`

**C23** - `selftest.py` exits 0 and its case table holds the mutations "remove the plan review receipt" and "empty plan review reviewer", each expecting exit 1 (PREV-03, AC 20)
Proof: `python3 .agents/skills/wtk-lean/scripts/selftest.py`
Proof: `python3 tools/test_plan_review.py -k test_selftest_mutates_plan_review_receipt`

### S4 - Every statement of the old rule is replaced

**C24** - The `plan_review` row and the reviewer-picking sentence of `wtk/references/agent-selection.md` state that the review runs for every Lean feature plan with the default reviewer and that named reviewers replace it; `workflow_route.py` still accepts a `plan_review` stage (PREV-04, AC 21)
Proof: `python3 tools/test_plan_review.py -k test_plan_review_stage_selectable`

**C25** - The `wtk-plan-review` description and body, `wtk-lean/SKILL.md` and the `README.md` skill row describe the review as required for every Lean feature plan, and `wtk-lean/SKILL.md` lists `wtk-plan-review` in a "Before presenting the plan" command row (PREV-04, AC 22)
Proof: `python3 tools/test_plan_review.py -k test_catalog_describes_required_review`

**C26** - None of the fourteen old-rule phrases appears in the whole of `wtk-plan-review/SKILL.md`, in the confirm section of `wtk-lean/references/plan.md`, or in any line of `wtk/references/agent-selection.md` or `README.md` that mentions `plan_review`, `wtk-plan-review` or "plan review" (PREV-04, AC 23)
Proof: `python3 tools/test_plan_review.py -k test_old_rule_phrases_absent`

**C27** - `wtk/references/construction-constraints.md`, `README.md`, `wtk-lean/SKILL.md`, `wtk-lean/references/checks.md`, `wtk-lean/references/build.md` and the `validate_checks.py` docstring each name the `## Plan review` receipt among the refusals, and the `wtk-lean/references/checks.md` gate text links the re-review step in `plan.md` (PREV-04, AC 24)
Proof: `python3 tools/test_plan_review.py -k test_refusal_lists_name_plan_review_receipt`

**C28** - Only `wtk-plan-review/SKILL.md` defines the receipt format: the literal `- Outcome: <applied count> applied` appears in that file and in no other file under `.agents/skills/` outside `wtk-lean/scripts/fixtures/` (PREV-04, AC 24)
Proof: `python3 tools/test_plan_review.py -k test_receipt_format_has_one_home`

**C29** - `CHANGELOG.md` records the required plan review under `### Changed` in the section above 6.5.0 (`[Unreleased]` until a release names it), and the released 6.3.0 section still holds its `wtk-plan-review` "on-demand peer review" entry (PREV-04, AC 25; corrected from "6.5.0": the entry was released in 6.3.0, found at build)
Proof: `python3 tools/test_plan_review.py -k test_changelog_records_required_review`

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| `validate_checks.py <feature>` outcomes (3) | no plan-review error, receipt present C21 · no plan-review error, no `plan.md` C20 · `exit 1` no usable receipt C18, C19 | - |
| `wtk-plan-review [feature] [--reviewers r1,r2] [--round N]` outcomes (4) | `no plan found` C16 · `incomplete review` no dispatchable reviewer C7 · `incomplete review` invalid findings C12 · `reviewed` C17 | - |
| door 1 receipt members (4) | `- Reviewer:` C17 · `- Round:` C17 · `- Outcome:` C17 · disposition table C11 | - |
| dispositions (3) | `applied` C9, C11 · `declined - <reason>` C11 · `question` C10, C11 | - |
| gate inputs (7) | no section C18 · empty C19 · spaces C19 · `-` C19 · `<role>` C19 · no `plan.md` C20 · receipt present C21 | - |
| old-rule phrases (14) | C26, table-driven over all 14: "on demand" · "on-demand" · "opt-in" · "you pick" · "human picks" · "the user picks" · "the user selects" · "pick one or more" · "which items to apply" · "selected items" · "`findings to select`" · "the offer" · "offers it" · "an automatic gate" | - |
| refusal lists (6) | C27, table-driven over all 6: `construction-constraints.md` · `README.md` · `wtk-lean/SKILL.md` · `wtk-lean/references/checks.md` · `wtk-lean/references/build.md` · `validate_checks.py` docstring | - |
| replaced tests (8) | `test_skill_asks_for_reviewers` C4, C16 · `test_lean_plan_offers_review_on_triggers` C1 · `test_lean_plan_no_offer_without_trigger` C2, C3 · `test_lean_plan_offer_adds_no_stop` C3 · `test_skill_merges_and_applies_selected_only` C9 · old asserts of `test_plan_review_stage_selectable` C24 · `test_skill_writes_disposition` C11 · old `ready` asserts of `test_skill_reports_incomplete_review` C12 | - |

- Claims naming an outcome, interface or response shape: C18, C19, C20, C21 - each proof runs
  `validate_checks.py` as a subprocess and asserts its exit code and output
- C1-C17, C22, C24-C29 claim owned instruction text; their proofs assert that text where it is owned
- No other check claims more than the single case its proof exercises

## Swept

- validation: C19
- failure modes: C7, C12
- idempotency: n/a - the gate is a pure read; rerunning the review adds a round only on request (C14)
- authorization: C15
- concurrency: n/a - one planner edits one `plan.md` in one checkout
- data lifecycle: existing - feature directories and `.wtk-plan-review/` are transient under `wtk/references/artifacts.md`
- dependency failure: C7
- state transitions: C22
- observability: C18
- deploy compatibility: C29
- performance budget: n/a - one extra regex pass over `plan.md`; the cost is one reviewer session, recorded in the plan's Impact
