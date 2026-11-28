# Mandatory plan review

## Plan review

- Reviewer: verifier (claude-opus-5-5)
- Round: 1
- Outcome: 9 applied, 0 declined, 0 for the user

| Finding | Reviewer | Disposition | Changed |
| --- | --- | --- | --- |
| B-001 gate fires after approval, no path back | verifier | applied | Flow hop 8, Impact stored data, AC 19 |
| B-002 no outcome when the default reviewer cannot run | verifier | applied | Surface, Impact consumers, AC 7 |
| B-003 S4 proof cannot detect the surviving old rule | verifier | applied | AC 21-25, S4 independent test |
| N-001 relation to the existing criteria review | verifier | applied | Flow note, Assumptions (user chose two separate reviews) |
| N-002 receipt points only at a git-ignored file | verifier | applied | Landing door 1, AC 11, AC 16 (user accepted) |
| N-003 documents listing validate_checks.py refusals | verifier | applied | Impact, AC 22, AC 24 |
| N-004 receipt goes stale when a question is answered | verifier | applied | AC 14 |
| N-005 verifier role contract conflicts with the brief | verifier | applied | AC 8 |
| N-006 tests encoding the old rule need a replacement | verifier | applied | Impact tests row |

## Approval

- Decision: "Duas, e sim, pode colocar a tabela aí. Vamos prosseguir com as duas recomendações suas"
- Source: user reply in the planning conversation, answering the presented plan and its two `question` findings
- Date: 2026-11-28
- Reviewed revision: the round 1 reviewed plan as presented, plus the two answers written in (N-001 two separate reviews, N-002 disposition table inside the receipt)
- Scope: slices S1-S4 except AC 26, local edits and commits on `feat/mandatory-plan-review`; the reply did not name the `knowledge/` write, so AC 26 waits for an explicit yes; no remote delivery

## Problem

A Lean feature plan reaches the human approval without any session other than its author having
tried to break it. `wtk-lean` only offers `wtk-plan-review`, in one line, and only when a risk trigger
holds; the offer can be declined in the same answer that approves, and when accepted it costs two
extra stops (pick reviewers, select findings). The maintainer pays: a gap in `Flow`, `Impact` or a
`Landing` door is found during Build or Verify, when fixing it is a diff instead of an edited
paragraph. The source gives no figure; the maintainer reports having noticed it on earlier features.

When this ships, every Lean feature plan the human is asked to approve has already been attacked by
a fresh non-author reviewer, already carries the valid fixes, and shows what was applied and declined.
`validate_checks.py` refuses to start checks for a plan with no review on record.

## Flow

Reuses `wtk-plan-review` (reviewer prompt, findings validator, disposition table) and the approval
receipt pattern in `native_evidence.py` instead of adding a second review procedure or validator.

1. planner finishes `plan.md` -> `wtk-lean/scripts/validate_plan.py` (exists) - structural gate, exit 0
2. `wtk-lean/references/plan.md` confirm step (exists) - requires `wtk-plan-review` before presenting,
   replacing the trigger-based offer
3. `wtk-plan-review/SKILL.md` (exists) - staffs the default reviewer from the routing table, dispatches
   a fresh non-author session with `references/reviewer-prompt.md` (exists)
4. reviewer writes `.wtk-plan-review/<feature>/round<N>-<reviewer>.md` -> `scripts/validate_findings.py` (exists)
5. planner applies valid findings to `plan.md`, writes the `## Plan review` receipt with its
   disposition table in `plan.md` (door 1), reruns `validate_plan.py`
6. planner presents the revised plan with the disposition table; human approval writes `## Approval` (exists)
7. `wtk-lean/scripts/validate_checks.py` (exists) -> `native_evidence.py` (exists) refuses a `plan.md`
   with no `## Plan review` receipt
8. refused plan that already holds `## Approval` (exists) -> back to hop 3; the revised plan is presented again
   and that receipt is replaced only by a new human decision

The plan review judges shape only. The fresh non-author criteria review of
`wtk/references/project-requirements.md` (exists) stays a separate review at Checks, unchanged.

## Impact

| Front | What changes |
| --- | --- |
| domain | existing term: `plan_review` stage meant "on demand, reviewers the human picks", now means "every Lean feature plan, default reviewer from the routing table" - `wtk/references/agent-selection.md`, `tools/test_plan_review.py`, `README.md` and `knowledge/wiki/decisions/fix-verification.md` state the old meaning today |
| domain | new term: `## Plan review` receipt - the record in `plan.md` that a non-author review ran, lives beside `## Approval` |
| stored data | an in-flight feature with `plan.md` and no receipt fails `validate_checks.py`; an already approved one goes back through review and a new approval (AC 16); nothing to migrate, feature directories are transient |
| consumers | installed projects get the new gate and one plan-review session per feature plan on update, beside the existing criteria review at Checks; a project whose routing table has no verification role, or a host with no fresh-session dispatch, gets `incomplete review` until the user names a reviewer (AC 7); `CHANGELOG.md` records it under `[Unreleased]` Changed |
| documents listing `validate_checks.py` refusals | `wtk/references/construction-constraints.md`, `README.md`, `wtk-lean/SKILL.md`, `wtk-lean/references/checks.md`, `wtk-lean/references/build.md` and the `validate_checks.py` docstring each list its refusals and gain the receipt; `wtk-plan-review/SKILL.md` is the one home of the receipt format |
| tests | `test_skill_asks_for_reviewers`, `test_lean_plan_offers_review_on_triggers`, `test_lean_plan_no_offer_without_trigger`, `test_lean_plan_offer_adds_no_stop`, `test_skill_merges_and_applies_selected_only`, `test_skill_writes_disposition`, `test_skill_reports_incomplete_review` and the "on demand" / "human picks" asserts of `test_plan_review_stage_selectable` in `tools/test_plan_review.py` assert the contract this replaces; each is replaced by a test of the new criterion, a contract update and not test pruning |
| distribution | `wtk-lean` fixture `plan.md` and `selftest.py` gain the receipt; no new packaged file |

## Relations

`None - no stored-data shape change`

## Surface

| Interface | In | Out | Outcomes |
| --- | --- | --- | --- |
| `validate_checks.py <feature>` | feature directory with `plan.md` or checks-only `checks.md` | existing report plus one ERROR line for a missing receipt | `exit 0` receipt present or no `plan.md`, `exit 1` `plan.md` without a usable `## Plan review` receipt |
| `wtk-plan-review [feature] [--reviewers r1,r2] [--round N]` | feature, optional reviewers, optional round | findings files, edited `plan.md` with receipt and disposition table | `no plan found`, `incomplete review` (invalid findings, or no dispatchable reviewer: names the missing role and the `--reviewers` remedy), `reviewed` |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Review receipt format in `plan.md`, parsed by `validate_checks.py` | `## Plan review` then `- Reviewer: <role or name, resolved model when exposed>`, `- Round: <N>`, `- Outcome: <applied count> applied, <declined count> declined, <question count> for the user`, then the disposition table `| Finding | Reviewer | Disposition | Changed |` with one row per finding; the gate requires a non-empty `- Reviewer:` | Prose-only mandate with no gate: it is the mechanism that failed today, an instruction an agent can skip unnoticed. Gating on, or pointing the receipt at, `.wtk-plan-review/` files: they are git-ignored, so a fresh checkout or the Verifier cannot see them |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Lean requires the review before presenting a plan (P1)

A planner following `wtk-lean` cannot reach the approval stop with an unreviewed feature plan.

**Acceptance Criteria**

1. WHEN `validate_plan.py` exits 0 for a feature plan THEN `wtk-lean/references/plan.md` SHALL require running `wtk-plan-review` before the plan is presented for approval.
2. The `wtk-lean/references/plan.md` procedure SHALL state that a checks-only feature runs no plan review.
3. The `wtk-lean/references/plan.md` procedure SHALL contain no trigger-based offer of `wtk-plan-review` and no sentence allowing the review to be declined.

**Independent test:** read the confirm step of `wtk-lean/references/plan.md`; `python3 tools/test_plan_review.py -k lean_plan` exits 0.

### S2: The review runs without extra stops (P1)

`wtk-plan-review` staffs itself, applies what is valid and leaves one human stop: the approval.

**Acceptance Criteria**

4. WHEN no reviewer is named in the request THEN `wtk-plan-review` SHALL dispatch, without asking, one reviewer in the verification role of the routing table, using its risk-area role when the plan touches a risk area of fix verification.
5. WHEN the request names reviewers THEN `wtk-plan-review` SHALL dispatch exactly those reviewers in place of the default.
6. IF a named reviewer cannot be dispatched THEN `wtk-plan-review` SHALL name it and substitute no other reviewer.
7. IF the routing table has no verification role or the host cannot dispatch a fresh non-author session THEN `wtk-plan-review` SHALL report `incomplete review` naming the missing role and the `--reviewers` remedy, write no receipt, and stop before the plan is presented.
8. WHEN `wtk-plan-review` dispatches a reviewer THEN the brief SHALL state that the reviewer prompt replaces the role's own report format and SHALL name the write mechanism when the role has no file-write tool.
9. WHEN every findings file is valid THEN the planner SHALL apply each blocker and nit it judges valid to `plan.md` without asking the user which to apply.
10. IF a finding would change a `Landing` row, scope, or another user-owned product decision THEN the planner SHALL leave `plan.md` unchanged for that finding and record it as `question` for the user.
11. The planner SHALL record every finding in the disposition table of the `## Plan review` receipt in `plan.md`, and in no separate disposition file, with one disposition of `applied`, `declined - <reason>` or `question`.
12. IF a findings file is missing or invalid after one re-dispatch of that reviewer THEN `wtk-plan-review` SHALL report `incomplete review` and write no receipt.
13. WHEN the plan is presented for approval THEN the presentation SHALL include the disposition table and each `question` finding.
14. WHEN the user answers a `question` finding THEN the planner SHALL update its disposition row and the receipt's `- Outcome:` counts and SHALL run no new round unless the user asks for one.
15. The `wtk-plan-review` skill SHALL never write the `## Approval` receipt.

**Independent test:** `python3 tools/test_plan_review.py -k skill` exits 0; run `wtk-plan-review` on a feature with no reviewer named and observe one dispatch and no reviewer or selection question.

### S3: A plan with no review on record cannot enter Checks (P1)

The gate is a validator exit code, not a sentence.

**Acceptance Criteria**

16. WHEN the review reports `reviewed` THEN the planner SHALL write the `## Plan review` receipt of door 1 in `plan.md`.
17. IF a feature has `plan.md` without a `## Plan review` section holding a usable `- Reviewer:` value (not empty, blank, `-` or a `<placeholder>`) THEN `validate_checks.py` SHALL exit 1 with an error naming the missing `## Plan review` receipt and the remedy "run `wtk-plan-review` before checks".
18. WHEN a feature has no `plan.md` THEN `validate_checks.py` SHALL report no plan-review error.
19. IF `validate_checks.py` refuses a plan that already holds `## Approval` THEN the planner SHALL run `wtk-plan-review`, present the revised plan with its disposition table, and replace `## Approval` only with a new human decision.
20. WHEN `selftest.py` runs THEN it SHALL exit 0 with mutation cases that remove the receipt and empty its `- Reviewer:` line.

**Independent test:** `python3 .agents/skills/wtk-lean/scripts/selftest.py` exits 0 and lists the two receipt mutations.

### S4: Every statement of the old rule is replaced (P2)

No document still says the review is on demand, opt-in, or that the human picks reviewers or findings by default.

**Acceptance Criteria**

21. The `plan_review` row and the reviewer-picking exception sentence of `wtk/references/agent-selection.md` SHALL state that the review runs for every Lean feature plan with the default reviewer and that named reviewers replace it.
22. The `wtk-plan-review` frontmatter description and body, `wtk-lean/SKILL.md`, and the `README.md` skill row SHALL describe the review as a required step of the Lean plan, and `wtk-lean/SKILL.md` SHALL list `wtk-plan-review` in its "Before presenting the plan" commands.
23. The whole of `wtk-plan-review/SKILL.md`, the confirm section of `wtk-lean/references/plan.md`, and each line of `wtk/references/agent-selection.md` and `README.md` that mentions `plan_review`, `wtk-plan-review` or "plan review" SHALL contain none of these old-rule phrases: "on demand", "on-demand", "opt-in", "you pick", "human picks", "the user picks", "the user selects", "pick one or more", "which items to apply", "selected items", "`findings to select`", "the offer", "offers it", "an automatic gate"; `wtk-plan-review/SKILL.md` SHALL not name the outcome `ready`.
24. The `wtk/references/construction-constraints.md`, `README.md`, `wtk-lean/SKILL.md`, `wtk-lean/references/checks.md` and `wtk-lean/references/build.md` lists of `validate_checks.py` refusals and the `validate_checks.py` docstring SHALL name the missing `## Plan review` receipt, the `wtk-lean/references/checks.md` gate text SHALL link the re-review step of AC 19, and `wtk-plan-review/SKILL.md` SHALL be the only file that defines the receipt format.
25. The `CHANGELOG.md` SHALL record the change under `[Unreleased]` Changed and SHALL leave the released `wtk-plan-review` entry of 6.3.0 unchanged.
26. WHEN `knowledge/wiki/decisions/fix-verification.md` describes plan review THEN it SHALL state the default-reviewer rule in place of "on-demand plan review, whose reviewers the human picks".

**Independent test:** `python3 tools/test_plan_review.py -k old_rule` exits 0; it asserts the absence of each phrase of AC 23 in the owning files.

## Traceability

| ID | Slice | Criteria | Status |
| --- | --- | --- | --- |
| PREV-01 | S1 | 1, 2, 3 | Pending |
| PREV-02 | S2 | 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 | Pending |
| PREV-03 | S3 | 16, 17, 18, 19, 20 | Pending |
| PREV-04 | S4 | 21, 22, 23, 24, 25, 26 | Pending |

## Out of scope

| Excluded | Why |
| --- | --- |
| Review of modular `wtk-plan` contracts and bounded maintenance | The maintainer chose Lean feature plans only; smaller changes would pay a reviewer session for little risk |
| Automatic further rounds | A second round stays on request; one round already precedes the human review, which is the second reader |
| Two default reviewers in parallel | The maintainer chose one default reviewer; doubling cost is a later choice with evidence |
| Verifier judging the receipt's truthfulness | The gate is presence, as for `## Approval`; a judgment rule in `verify.md` is separate work |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Whether writing `knowledge/wiki/decisions/fix-verification.md` is authorized | Approving this plan authorizes criterion 26 under the knowledge-wiki procedure | The concept would otherwise state a rule the pack no longer follows | n |
| Whether the plan review also fulfills the criteria review of `project-requirements.md` | No: two separate reviews, shape before approval and criteria at Checks | The reviewer prompt gets no `request.md` and repeats no Discover applicability; merging them would thin the criteria review. Costs a second reviewer session per feature (finding N-001); the user chose two | y |
| Release version | No version bump; the entry goes under `[Unreleased]` | Releases are a separate `build(release)` change | y |

**Open questions:** none - all resolved or logged above.

## Observable

| Surface | Decision | Landing |
| --- | --- | --- |
| command `validate_checks.py` | output format and verbosity | existing - one `ERROR` line per defect, as the `## Approval` receipt |
| command `validate_checks.py` | flags and defaults | n/a - no new flag |
| command `validate_checks.py` | exit codes | AC 17 |
| command `validate_checks.py` | failure halfway | n/a - the check is a pure read before any proof runs |
| command `wtk-plan-review` | output format and outcomes | AC 7 |
| command `wtk-plan-review` | flags and defaults | AC 4 |
| document `## Plan review` receipt | structure and what the reader does next | AC 16 |
| document `wtk-lean/references/plan.md` confirm step | structure, tone, depth | existing - the imperative style of the surrounding section |
| collection of findings | grouping, ordering, duplicates, exception | AC 11 |

## Sources

- `.specs/features/mandatory-plan-review/request.md` - the request and the three decisions the maintainer made
- `.agents/skills/wtk-plan-review/SKILL.md` - the existing opt-in review this makes required
- `.agents/skills/wtk/references/context-budget.md` - replace rules in their one home instead of adding copies
- `.agents/skills/wtk/references/agent-selection.md` - the `plan_review` stage and the reviewer-picking exception this replaces
- `.agents/skills/wtk/references/construction-constraints.md` - the `## Approval` receipt and "not an extra mandatory stop", which the review must respect
- `.agents/skills/wtk/references/project-requirements.md` - the criteria review that stays separate
- `.agents/skills/wtk/references/dx.md` - an error names its remedy
- `knowledge/wiki/decisions/fix-verification.md` - the decision record stating the old rule (AC 26)
