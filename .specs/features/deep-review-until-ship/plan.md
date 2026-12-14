# Deep Review until SHIP

## Plan review

- Reviewer: general-purpose (named by the user; reported model claude-sonnet-5-5)
- Round: 2
- Outcome: 11 applied, 0 declined, 0 for the user
- Criteria review: general-purpose, at Checks, 15 findings (2 blocking), all applied to AC 5, 8, 12, 13, 16, 19, 21, 22, 25, 28, 33, 36, 37, Impact, Surface, Landing door 1 and `checks.md`

| Finding | Reviewer | Disposition | Changed |
| --- | --- | --- | --- |
| B-001 rewriting `selected_paths` defeats the staleness guard | general-purpose | applied | Flow hop 4, Impact scripts row, Surface, AC 17-18, Out of scope |
| B-002 delivery gate reads an unlocated `state.json` | general-purpose | applied | Flow hop 5, Landing door 2, AC 9-10 |
| N-001 merge from main after `SHIP` | general-purpose | applied | AC 10 |
| N-002 closeout carve-out not mechanically checkable | general-purpose | applied | AC 9 |
| N-003 Python 3.9 fix covers annotations only | general-purpose | applied | AC 16 |
| N-004 Impact misses the knowledge grep result | general-purpose | applied | Impact knowledge row |
| Round 2 B-001 `verified_sha` names two different heads | general-purpose | applied | Landing door 2, AC 11, AC 34, Out of scope |
| Round 2 N-001 `verified_sha` has no consistency check | general-purpose | applied | Surface, AC 32 |
| Round 2 N-002 carve-out stated for `proofs.md` only | general-purpose | applied | Surface, AC 31 |
| Round 2 N-003 pin change touches a hash and a test | general-purpose | applied | Impact tests row, AC 33 |
| Round 2 N-004 bash discovery on Windows unspecified | general-purpose | applied | AC 26 |

## Approval

- Decision: "Perfeito"
- Source: user reply in the planning conversation of 2026-12-13, answering the presented round 2 plan and its three questions; earlier in the same conversation "Perfeito, pode usar suas recomendações" settled which upstream changes join
- Date: 2026-12-13
- Reviewed revision: the round 2 reviewed plan as presented (slices S1-S6, criteria 1-35, pull request line with `reviewed_head`)
- Scope: slices S1-S6, local edits and commits on `antoniofulg/deep-review-until-ship`, then one pull request against `main` as the request states; no merge and no release. The reply did not name the reviewer for the Verifier and Deep Review stages; that choice stays open

## Problem

A feature built with the toolkit reaches delivery without an independent implementation review
unless the operator remembers to invoke `wtk-deep-review`: the pack states Deep Review is on demand
in twelve places and `wtk-ship` asks for no verdict. The owner pays: defects the tests and the
Verifier miss reach `main`, and when a review does run nothing ties its verdict to the head that is
delivered. The owner's decision of 2026-12-13, verbatim: "Nós vamos rodar o deep review até ter o
status de ship em todas as features" and "Essa de review deve ocorrer até ter o status de ship". The
source gives no defect figure. Two defects also stop a round on a stock macOS checkout: the manifest
builder crashes at import under the system `python3` 3.9, and an incremental round whose selection
differs from the prior one cannot pass `build_jobs.py` without hand-editing `knowledge.json`.

When this ships, every feature runs Deep Review after its Verifier passes and repeats remediation
rounds until the verdict is `SHIP`; `wtk-ship` refuses a feature without a `SHIP` verdict on the
delivered head and writes the verdict and reviewed head in the pull request; a round runs under
Python 3.9 and an incremental round proceeds without manual edits.

The owner asked on 2026-12-13 to ship the pending upstream changes in the same package. Upstream
`tlc-spec-lean` moved from the pinned 3.2.0 to 3.4.0 and `tlc-spec-driven` to 5.1.0. Four of their
gate changes close gaps the local Lean scripts still have: a proof whose command fails before a pipe
passes, a skipped test line proves a check, git output is decoded with the locale's codec, and a
commit that only writes the Verifier's report makes `proofs.md` stale. Upstream also names the
reviewed commit `verified_sha`; the local report records no full head.

## Flow

Reuses the existing `wtk-deep-review` pipeline, its `state.json` round record (`head`, `verdict`)
and the remediation loop and stall bound of `review-rounds.md` instead of adding a review procedure,
a receipt file or a gate script.

1. feature Verifier passes -> `wtk-lean/references/verify.md` (exists) and
   `wtk-implement/references/verify.md` (exists) - hand the coordinator to the Deep Review rule
2. `wtk/references/review-rounds.md` (exists) - the one home of the rule: one discovery round over
   `<feature base>..HEAD`, then remediation batch plus incremental remediation check until `SHIP`;
   stall bound and `REWORK` return to the user
3. `wtk-deep-review/SKILL.md` (exists) - runs each round; `scripts/render_review.py` (exists) appends
   the round's `head` and `verdict` to `<out>/state.json`
4. incremental round: `scripts/build_manifest.py` (exists) scopes to `reviewed_head..HEAD`;
   `scripts/build_knowledge.py` (exists) always builds `knowledge.json` for the current selection
   and carries the prior `rules.json` forward only when its source decisions still cover it;
   `scripts/build_jobs.py` (exists) keeps its staleness guard unchanged
5. `wtk-ship/SKILL.md` (exists) - active feature closeout reads the last round in
   `.wtk-deep-review/<target>/state.json` of the delivering checkout, requires `SHIP` on the
   delivered head, runs a round when that file is absent, and writes verdict, round and reviewed
   head in the pull request description
6. `wtk-lean/scripts/check_proofs.py` (exists) - runs proofs in bash with pipefail and ignores
   skipped lines; `wtk-lean/scripts/validate_verification.py` (exists) - keeps `proofs.md` current
   across `.specs/`-only commits and requires the report's `verified_sha`
7. `wtk/references/project-settings.md` (exists) - the `deep review` key lets a project declare
   `on demand`; absent means every feature

## Impact

| Front | What changes |
| --- | --- |
| domain | existing term: `deep_review` stage meant "on demand, no group blocks delivery", now means "every feature, rounds until `SHIP`, required by delivery" - `wtk/references/agent-selection.md`, `wtk/references/review-rounds.md`, `wtk-lean/SKILL.md`, `README.md`, `AGENTS.md` and `knowledge/wiki/decisions/` state the old meaning today |
| domain | existing term: "feature" bounds the rule - work with Lean artifacts (`plan.md` or checks-only `checks.md`) or modular `.tasks`/`.checks` artifacts; bounded maintenance, documentation-only and instruction-only changes, filed-issue fixes and Minor-only batches stay outside it and keep fix verification |
| stored data | nothing to migrate; `state.json` keeps its shape; an in-flight verified feature runs its first Deep Review before `wtk-ship` |
| consumers | installed projects get one Deep Review discovery round plus remediation checks per feature on update, a cost the 2026-09-10 decision removed; a project keeps the old behaviour by declaring `deep review: on demand` under `## wtk-settings`; `CHANGELOG.md` records it under `[Unreleased]` |
| this repository | its `AGENTS.md` states the new default, so this feature itself runs Deep Review until `SHIP` before its pull request |
| tests | `tools/test_phase_skills.py` asserts the Lean pin and its hash and changes with them; `tools/shared/tests/qa-skills.test.ts` ("Deep Review is on demand by default", the final-QA sentence, the settings key list) and `tests/skills/distribution.test.js` (README and review-rounds "on demand" matches) assert the contract this replaces; each assert is replaced by one for the new criterion, a contract update and not test pruning |
| Deep Review scripts | `build_manifest.py` defers annotation evaluation; `build_knowledge.py` stops copying the prior `knowledge.json` and regenerates it for the current selection, reusing only `rules.json`; `tools/test_wtk_lifecycle.py` gets the same Python 3.9 fix so the repository gate runs under the system interpreter |
| knowledge bundle | a grep of "on demand" across `knowledge/wiki/` finds `deep-review-cadence.md`, both indexes, `qa-at-feature-close.md` and `workflow-toolkit-contract.md`, all updated; `fix-verification.md` line 71 speaks of the earlier on-demand plan review and stays; `raw/` files are immutable history |
| Lean proofs | a proof command that failed before a pipe and passed until now fails; a `Run` proof whose only matching line reports a skipped, pending or expected-failure test reads `no test ran`; a machine without bash refuses a proof holding a pipe; `proofs.md` records the shell used |
| Lean verification report | `verification.md` starts with `verified_sha: <full sha>`; an in-flight feature whose report lacks it fails `validate_verification.py` until its Verifier adds the line; the `wtk-lean` fixtures and `selftest.py` gain it |
| upstream pin | `wtk-lean/.skill-meta.json` moves to upstream 3.4.0 (`32147a0`); `NOTICE.md` and `knowledge/wiki/decisions/upstream-adoption.md` name what came from 3.4.0 and from `tlc-spec-driven` 5.1.0, and what was refused |
| `workflow_route.py` | the request names it for "keeps Deep Review on demand", but that sentence lives in `wtk-lean/SKILL.md`; the script holds no cadence wording and changes only for UTF-8 decoding |
| security surface | none new: proofs were already project-written commands run through a shell found on `PATH`; bash replaces `sh` with the same trust; no credential, permission or network path changes |
| runtime requirement | `README.md` states the bundled scripts run on Python 3.9 or later |
| distribution | no new packaged file; no version change, the release stays the owner's decision |

## Relations

`None - no stored-data shape change`

## Surface

| Interface | In | Out | Outcomes |
| --- | --- | --- | --- |
| `## wtk-settings` key `deep review` | `every feature` or `on demand` in the project's `AGENTS.md` | the cadence agents follow | absent or `every feature`: Deep Review on every feature until `SHIP`; `on demand`: Deep Review only when invoked; any other value: the agent asks the user and treats the feature as `every feature` until answered |
| `check_proofs.py <feature>` | `checks.md` proofs | `proofs.md` with a `**Shell**:` line naming the shell used | `exit 0` every proof passes; `exit 1` a proof fails, a command before a pipe fails, a matched line is a skipped test (`no test ran`), or a proof holds a pipe and no bash exists; `exit 2` no `checks.md` |
| `validate_verification.py <feature>` | `verification.md`, `proofs.md` | existing report plus ERROR lines | `exit 1` when `verified_sha:` is missing, not a full sha, or not `HEAD` or an ancestor of it, or when `proofs.md` was written at a commit that is not an ancestor of `HEAD` or is followed by a change outside `.specs/` or to the feature's `plan.md` or `checks.md`; `screens.md` keeps its exact-`HEAD` rule; other outcomes unchanged |
| `build_knowledge.py --out <out>` | manifest of an incremental round with reusable prior rules | `rules.json` and `knowledge.json` under `<out>` | `exit 0` with a `knowledge.json` built for the manifest selection and `rules reused from round <n>` printed when no applied source changed, the source set is unchanged and no source became a candidate; `exit 0` with a fresh registry and `rules.template.json` otherwise; `exit 1` on unreadable input |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. Settings key consumers will copy into `AGENTS.md` | `- deep review: on demand` under `## wtk-settings`; default when absent `every feature` | No opt-out: the pack is public and the 2026-09-10 record shows a pre-launch product can prefer delivery speed, so a hard rule would force forks; the key is a project policy choice like `merge`, not a compatibility layer for the old default. A route-snapshot field: `workflow.json` dropped its constant cadence field on 2026-11-06 and settings are Markdown with no parser |
| 2. Delivery record of the review | In the pull request description: `Deep Review: SHIP, round <n>, reviewed_head <full sha>`; `reviewed_head` is the term `review-rounds.md` already uses for the round's head, and `verified_sha` stays the Verifier's commit only | A committed receipt file or a `close_feature.py` gate: the opt-out lives in unparsed Markdown and `--out` can be overridden, so a script gate needs a new flag surface; the feature directory is deleted at closeout, so a receipt there cannot outlive delivery. The gate is checkout-local by design: it reads the default `.wtk-deep-review/<target>/state.json`, and a checkout without it runs a round instead of trusting a written line |

- Nothing else in this change is hard to reverse

## Criteria

### S1: Every feature runs Deep Review until SHIP (P1)

A coordinator following the pack runs Deep Review after the Verifier passes and repeats rounds until `SHIP`.

**Acceptance Criteria**

1. WHEN a feature's independent Verifier passes THEN `wtk/references/review-rounds.md` SHALL require one `wtk-deep-review` discovery round over `<feature base>..HEAD` before final QA and delivery.
2. WHILE the latest Deep Review verdict is `FIX_BEFORE_SHIP` `wtk/references/review-rounds.md` SHALL require a remediation batch followed by one incremental remediation check over `reviewed_head..HEAD`, repeated until the verdict is `SHIP`.
3. IF a remediation reaches three consecutive attempts on one fingerprint without measurable progress THEN `wtk/references/review-rounds.md` SHALL require halting, reporting the attempts and returning to the user without delivery.
4. IF a Deep Review verdict is `REWORK` THEN `wtk/references/review-rounds.md` SHALL require stopping remediation and returning the structural rationale to the user.
5. The rule in `wtk/references/review-rounds.md` SHALL decide a feature by its artifacts, Lean or modular, whatever kind of file it changes, and SHALL state that work run without them (bounded maintenance, documentation-only and instruction-only changes, filed-issue fixes) and Minor-only batches start no Deep Review.
6. The `deep_review` row and the snapshot sentence of `wtk/references/agent-selection.md` SHALL state "every feature, until `SHIP`" and SHALL contain no "on demand" or "on-demand".
7. WHEN the Verifier's report passes THEN `wtk-lean/references/verify.md` and `wtk-implement/references/verify.md` SHALL each direct the coordinator to the Deep Review rule in `review-rounds.md` with one link and no restated procedure.
8. The files `wtk-lean/SKILL.md`, `wtk-deep-review/SKILL.md`, `wtk/references/validation.md` (Feature close row), `README.md` and `AGENTS.md` SHALL each name the rule in one clause (every feature, until `SHIP`) with a link to `review-rounds.md` and no restated procedure, and no file under `.agents/skills/`, `README.md` or `AGENTS.md`, read with wrapped lines joined, SHALL describe Deep Review as on demand outside the `deep review: on demand` setting.
36. The file `wtk/references/review-rounds.md` SHALL replace its on-demand sentences and the Deep Review cap row instead of appending to them, and SHALL stay under 160 lines.

**Independent test:** read `review-rounds.md` alone and derive when Deep Review starts, when it repeats and when it stops; the contract tests pin each sentence and the absence of the old wording.

### S2: Delivery requires SHIP on the delivered head (P1)

`wtk-ship` cannot deliver a feature whose last Deep Review is missing, not `SHIP`, or older than the delivered code.

**Acceptance Criteria**

9. WHEN active feature closeout or modular closeout runs THEN `wtk-ship/SKILL.md` SHALL require that the last round in the review's `state.json` under the default `.wtk-deep-review/<target>/` of the delivering checkout has verdict `SHIP` and a `head` equal to the delivered head, or a `head` after which `git diff --name-only <head>..HEAD` lists only paths under `.specs/features/<feature>/`.
10. IF that `state.json` is absent, its last round has another verdict, or any other path changed after its `head`, a merge from main included, THEN `wtk-ship/SKILL.md` SHALL require running the missing Deep Review round before the push, an incremental one when prior state exists, and SHALL forbid writing the record line from anything but that file.
11. WHEN `wtk-ship` opens the pull request for a feature THEN `wtk-ship/SKILL.md` SHALL require the line `Deep Review: SHIP, round <n>, reviewed_head <full sha>` in its description.
12. WHEN the delivered diff is bounded maintenance on work already delivered, with no feature directory or modular feature artifact in the checkout, THEN `wtk-ship/SKILL.md` SHALL require no Deep Review for it; WHILE those artifacts exist criteria 9 and 10 SHALL apply to every change.

**Independent test:** read `wtk-ship/SKILL.md` and derive the three refusals and the recorded line; the contract tests pin them.

### S3: A project can declare on-demand review (P2)

A project that prefers the old cadence states it once in its settings.

**Acceptance Criteria**

13. The settings example and the key table of `wtk/references/project-settings.md` SHALL list `deep review` with values `every feature` and `on demand`, used by `review-rounds.md` and `wtk-ship`, default when absent `every feature`, and SHALL state that any other value is asked about and read as `every feature` until answered.
14. WHERE a project declares `deep review: on demand` `wtk/references/review-rounds.md` SHALL require Deep Review only when it is invoked, and `wtk-ship/SKILL.md` SHALL apply criteria 9 to 11 only to a review that ran.
15. The WTK settings row of `wtk-setup/references/interview.md` SHALL name the Deep Review cadence among the keys it records.

**Independent test:** read `project-settings.md`, find the key and its default; follow its two consumer links.

### S4: A Deep Review round runs on Python 3.9 and resumes incrementally (P1)

The bundled scripts import under the macOS system interpreter and an incremental round passes the plan gate without hand edits.

**Acceptance Criteria**

16. The scripts under `wtk-deep-review/scripts/` SHALL import and run under Python 3.9: `tools/test_deep_review_contract.py` and `tools/test_deep_review_symlink_manifest.py` SHALL exit 0 with a 3.9 interpreter, and every script holding a PEP 604 union in an annotation SHALL defer annotation evaluation, proven by a static test on any interpreter and by a run under a 3.9 interpreter that reads unproven when none is installed.
17. WHEN `build_knowledge.py` runs in an incremental round whose selection differs from the prior round THEN the written `knowledge.json` SHALL be built for the current manifest selection (`selected_paths`, `applies_to` and `candidate` included), and `build_jobs.py` SHALL report no "selected paths are stale" error for it.
18. WHEN no applied source changed, the source set equals the prior round's and no source became a candidate THEN `build_knowledge.py` SHALL carry the prior `rules.json` forward byte-identical and write no `rules.template.json`; otherwise it SHALL write a fresh `rules.template.json` and reuse nothing.
19. The test file `tools/test_wtk_lifecycle.py` SHALL run under Python 3.9 and exit 0, and the runtime line of `README.md` SHALL name Python 3.9 as the floor.

**Independent test:** run `bun run test:python` with `python3` resolving to 3.9; the new reuse test fails before the fix and passes after.

### S5: The change is on record (P2)

A reader of the changelog and the knowledge bundle finds the new rule and the superseded one.

**Acceptance Criteria**

20. The `[Unreleased]` section of `CHANGELOG.md` SHALL hold one `Changed` entry for the cadence, the delivery gate and the `deep review` setting, and one `Fixed` entry for each of the two script defects.
21. The directory `knowledge/raw/` SHALL hold `2026-12-13-deep-review-until-ship.md` with the maintainer's two sentences verbatim, the decisions of this plan, and no personal name or other project's name.
22. The concept `knowledge/wiki/decisions/deep-review-cadence.md` SHALL record the 2026-12-13 decision as superseding the on-demand default, cite the new raw source, mark the 2026-09-10 evening decision and the on-demand default as superseded by it with the reason each side gave, keep the 2026-09-10 rationale, and describe the current effect; its description in both indexes SHALL match. This follows the bundle's precedent for a reversal (log 2026-11-11): one concept holds the question's history.
23. The concepts `qa-at-feature-close.md` and `workflow-toolkit-contract.md` SHALL no longer state that Deep Review runs on demand by default, and `knowledge/wiki/log.md` SHALL hold a 2026-12-13 entry.
24. WHEN `bun run knowledge` runs THEN it SHALL report the bundle conformant and in sync.
25. The `version` fields of `package.json` and every `SKILL.md` SHALL stay unchanged from `main`.
37. WHEN `bun run test:all` runs at the feature's last commit THEN it SHALL exit 0.

**Independent test:** read the changelog entry and the concept; run `bun run knowledge`.

### S6: Lean gates take the upstream fixes (P1)

A proof that did not run, or ran on other code, no longer reads green, and the report names the commit it judged.

**Acceptance Criteria**

26. WHEN `check_proofs.py` runs a proof on a machine with bash THEN it SHALL run the command through bash with `pipefail` (on Windows the bash of Git for Windows, never the WSL launcher on `PATH`, as upstream's `find_bash` resolves it), report `fail` for a command that exits non-zero before a pipe, and write the shell used on the `**Shell**:` line of `proofs.md`.
27. IF no bash is found and a proof command holds a pipe THEN `check_proofs.py` SHALL refuse that proof as `fail` with a message naming the missing bash.
28. WHEN the only output line matching a `Run` proof reports a skipped, pending or expected-failure test (`SKIP`, `SKIPPED`, `skipped`, `--- SKIP`, `(PENDING`, `XFAIL`, `XFAILED`, `expected failure`, or the marks `↓`, `○`, `✎`) THEN `check_proofs.py` SHALL report `no test ran` for that proof, and a matching line of a test that ran SHALL still pass when another line reports a skip.
29. The scripts `check_proofs.py`, `check_commit.py`, `validate_verification.py`, `workflow_route.py` and `wtk-ship/scripts/close_feature.py` SHALL decode git and proof output as UTF-8 with replacement, and `check_commit.py` and `check_proofs.py` SHALL read git path output with `core.quotePath=false`.
30. WHEN `proofs.md` was written at an ancestor of `HEAD` and every path changed since is under `.specs/` and is neither the feature's `plan.md` nor its `checks.md` THEN `validate_verification.py` SHALL accept `proofs.md` as current.
31. IF `proofs.md` was written at a commit that is not an ancestor of `HEAD`, or a later commit changed any other path, THEN `validate_verification.py` SHALL report `proofs.md` stale, and it SHALL keep the exact-`HEAD` rule for `screens.md`.
32. The report template of `wtk-lean/references/verify.md` SHALL start with `verified_sha: <full sha>`, the output of `git rev-parse HEAD` when the Verifier began, and `validate_verification.py` SHALL refuse a `verification.md` whose `verified_sha` is missing, is not 40 hexadecimal characters, or names a commit that is neither `HEAD` nor an ancestor of it.
33. The file `wtk-lean/.skill-meta.json` SHALL pin `sourceCommit` `32147a035b53393046d572b31bcf9dc2a7e5b5c9` with the upstream registry `contentHash` of `tlc-spec-lean` at that commit, `tools/test_phase_skills.py` SHALL assert both values, and `wtk-lean/NOTICE.md` SHALL name what was adapted from `tlc-spec-lean` 3.4.0 and `tlc-spec-driven` 5.1.0 and the four refused items: the plan-break line, the removal of `request.md`, the 3.4.0 `review.md` format and the 5.0.0 slice format.
34. The directory `knowledge/raw/` SHALL hold a 2026-12-13 source for this adoption, and `knowledge/wiki/decisions/upstream-adoption.md` SHALL state the new Lean pin, the four adopted gate changes, `verified_sha` as the Verifier's commit and the refused items.
35. The `[Unreleased]` section of `CHANGELOG.md` SHALL hold entries for criteria 26 to 32.

**Independent test:** run `selftest.py` and `tools/test_tlc_validators.py`; a fixture proof `false | cat` fails and a skipped-line fixture reads `no test ran`.

## Traceability

| ID | Slice | Criteria | Status |
| --- | --- | --- | --- |
| CADENCE-01 | S1 | 1, 2, 3, 4, 5, 6, 7, 8, 36 | Pending |
| SHIP-01 | S2 | 9, 10, 11, 12 | Pending |
| SETTING-01 | S3 | 13, 14, 15 | Pending |
| SCRIPT-01 | S4 | 16, 17, 18, 19 | Pending |
| RECORD-01 | S5 | 20, 21, 22, 23, 24, 25, 37 | Pending |
| UPSTREAM-01 | S6 | 26, 27, 28, 29, 30, 31, 32, 33, 34, 35 | Pending |

## Out of scope

| Excluded | Why |
| --- | --- |
| A script gate that parses `state.json` at closeout | Landing door 2: needs a flag surface for `--out` and the opt-out; the request asks for the smallest change the rule allows |
| Deep Review for bounded maintenance, documentation-only or instruction-only changes | The owner said "all features"; non-feature maintenance keeps fix verification |
| Upstream plan sections `## Must never`, `## External behavior`, the `shared code` row and the reviewer's "where plans go wrong" list | The owner left them out of this package on 2026-12-13: about 250 lines that change the plan format |
| A `check_commit.py` gate that refuses a deleted, skipped or weakened test | The owner left it out on 2026-12-13; the rule stays in prose |
| Upstream `## Answers` quoting on top of `request.md` | The owner left it out on 2026-12-13 |
| Upstream's conditional `**Break the plan:**` line, the removal of `request.md`, the 3.4.0 `review.md` format and the `tlc-spec-driven` 5.0.0 slice format | Refused under the recorded "additions only" mode; `wtk-plan-review` already reviews every plan |
| `verified_sha` in the modular `wtk-implement` report | No validator reads that report's header; only the Lean report carries the name |
| Merging the pull request | The request stops delivery at the pull request; the owner merges |
| Releasing or version bumps | The request reserves the release for the owner |
| Python 3.9 compatibility of scripts outside `wtk-deep-review` | They already run under 3.9 in the repository gate; only the one test file above fails |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Whether checks-only Lean features count as features | They do | The owner said all features; a small diff makes a one-cohort round | y - user delegated ("Decide and state") |
| Whether a project can opt out | Yes, `deep review: on demand` in `## wtk-settings` | Landing door 1 | y - user delegated ("Decide and state ... whether a project can still opt out") |
| Treatment of bounded maintenance and documentation-only changes | No Deep Review; existing validation and fix verification | The request forbids extending the rule silently | y - user delegated |
| Python 3.9 defect: state a requirement or make compatible | Make compatible | One deferred-annotation import fixes it; a version guard would still block the macOS default interpreter | y - user delegated ("either ... or") |
| Which upstream changes join this package | UTF-8 decoding, pipefail, the skipped-line guard, the `.specs/`-only proof carve-out and the `verified_sha` name; the rest is in Out of scope | Recommendation list of 2026-12-13 | y - "Perfeito, pode usar suas recomendações" |
| Where the knowledge supersession is recorded | A new immutable `raw/` source plus an amended `deep-review-cadence.md`, old rationale kept | The bundle's own precedent for a reversal (log 2026-11-11) and `raw/` immutability | y - the request names the knowledge wiki and the approval covered S5 |

**Open questions:** none - all resolved or logged above.

## Observable

| Surface | Decision | Landing |
| --- | --- | --- |
| document `review-rounds.md` | structure and what the reader does next | AC 1, AC 2, AC 5 |
| document `review-rounds.md` | the exception that does not fit (maintenance, `REWORK`, stall) | AC 3, AC 4, AC 5 |
| document `wtk-ship/SKILL.md` | what the reader does when the verdict is missing | AC 10 |
| document `wtk-ship/SKILL.md` | the recorded line's format | AC 11 |
| settings key `deep review` | every value and its default | AC 13, AC 14 |
| command `build_knowledge.py` | exit codes and output on reuse | AC 17, AC 18 |
| command `build_knowledge.py` | what it prints when it fails halfway | existing - stderr message and `exit 1`, unchanged |
| command `build_manifest.py` | flags, output format, exit codes | existing - unchanged; AC 16 only restores import under 3.9 |
| command `check_proofs.py` | exit codes and what it prints when a proof is refused | AC 26, AC 27, AC 28 |
| command `validate_verification.py` | every refusal it adds | AC 30, AC 31, AC 32 |
| document `CHANGELOG.md` | structure and depth | AC 20, AC 35 |
| knowledge concept and indexes | structure, citations | AC 21, AC 22, AC 23 |

## Sources

- `.specs/features/deep-review-until-ship/request.md` - the owner's decision and the target behaviour
- `knowledge/wiki/decisions/deep-review-cadence.md` - the accepted on-demand decision this supersedes, with its 2026-09-10 rationale
- `knowledge/wiki/decisions/upstream-adoption.md` - the accepted "additions only" mode for `tlc-spec-lean`
- upstream `tech-leads-club/agent-skills` at `32147a0` - `tlc-spec-lean` 3.4.0 `references/review.md` and `tlc-spec-driven` 5.1.0 `scripts/check_proofs.py`, `scripts/validate_verification.py`
- `.agents/skills/wtk/references/artifacts.md#decision-store` - how an accepted decision is superseded
