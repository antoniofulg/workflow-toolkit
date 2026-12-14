# Deep Review until SHIP - checks

Profile: standard
Risk: C16, C17, C23, C25, C27, C28, C29 - each is a guard or a staleness rule that a weak test would let pass silently
Build: none - the repository has no build, type-check or lint script; `bun run test:all` is its gate
Run review: `python3 tools/test_deep_review_contract.py -v`
Run lean: `python3 tools/test_tlc_validators.py -v`
Run dist: `node --test tests/skills/distribution.test.js`
Plan: `.specs/features/deep-review-until-ship/plan.md`

31 checks in 6 slices · 2 one-way doors · 0 open

Instruction rules are proven in `tools/test_phase_skills.py`, the canonical suite for owned
instruction text (`owns()` matches one logical line of the owning file); no new test file is added.
The record checks of S5 are one-off commands, not permanent tests: release prose and version
numbers change by design.

## Checks

### S1 - Every feature runs Deep Review until SHIP

**C1** - `review-rounds.md` requires one `wtk-deep-review` discovery round over `<feature base>..HEAD` after the feature's Verifier passes and before final QA and delivery (CADENCE-01, AC 1)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_rule_runs_after_the_verifier`

**C2** - `review-rounds.md` requires a remediation batch plus one incremental check over `reviewed_head..HEAD`, repeated until the verdict is `SHIP` (CADENCE-01, AC 2)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_rule_repeats_until_ship`

**C3** - `review-rounds.md` halts after three attempts without progress and returns to the user without delivery (CADENCE-01, AC 3)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_rule_halts_on_stall`

**C4** - `review-rounds.md` stops remediation on `REWORK` and returns the structural rationale to the user (CADENCE-01, AC 4)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_rule_returns_rework_to_the_user`

**C5** - The rule decides a feature by its Lean or modular artifacts whatever files it changes, and names each excluded kind: bounded maintenance, documentation-only and instruction-only changes, filed-issue fixes, Minor-only batches (CADENCE-01, AC 5)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_rule_scopes_to_feature_artifacts`

**C6** - The `deep_review` row and the snapshot sentence of `agent-selection.md` say every feature until `SHIP` (CADENCE-01, AC 6)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_agent_selection_states_every_feature`

**C7** - Both `verify.md` files send the coordinator to the rule with one link to `review-rounds.md` after a passing report (CADENCE-01, AC 7)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_verify_references_link_the_rule`

**C8** - `wtk-lean/SKILL.md`, `wtk-deep-review/SKILL.md`, the Feature close row of `validation.md`, `README.md` and `AGENTS.md` each name the rule in one clause with a link to `review-rounds.md` (CADENCE-01, AC 8)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_homes_link_the_rule`
Proof: `bun test tools/shared/tests/qa-skills.test.ts -t "uses the canonical hierarchy and approved workflow defaults"`
Proof: run dist | ✔ execution selection and current WTK catalog are consistent

**C9** - No file under `.agents/skills/`, `README.md` or `AGENTS.md`, read with wrapped lines joined, calls Deep Review on demand outside the `deep review: on demand` setting (CADENCE-01, AC 8)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_old_wording_is_absent`

**C10** - `review-rounds.md` stays under 160 lines and no longer holds its two on-demand sentences or the old cap row (CADENCE-01, AC 36)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_rule_replaces_the_old_sentences`

### S2 - Delivery requires SHIP on the delivered head

**C11** - `wtk-ship/SKILL.md` requires the last round of `.wtk-deep-review/<target>/state.json` to be `SHIP` with `head` equal to the delivered head, or followed only by paths under `.specs/features/<feature>/`, for Lean and modular closeout (SHIP-01, AC 9)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_ship_requires_ship_on_the_delivered_head`

**C12** - `wtk-ship/SKILL.md` requires the missing round before the push when `state.json` is absent, the verdict differs or another path changed, a merge from main included, and forbids writing the record from anything but that file (SHIP-01, AC 10)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_ship_runs_the_missing_round`

**C13** - `wtk-ship/SKILL.md` requires the line `Deep Review: SHIP, round <n>, reviewed_head <full sha>` in the pull request description (SHIP-01, AC 11)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_ship_records_the_review_line`

**C14** - `wtk-ship/SKILL.md` requires no Deep Review for bounded maintenance on delivered work with no feature artifact in the checkout, and applies the gate to every change while those artifacts exist (SHIP-01, AC 12)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_ship_exempts_only_delivered_maintenance`

### S3 - A project can declare on-demand review

**C15** - `project-settings.md` lists `deep review` in its example and key table with values `every feature` and `on demand`, default `every feature`, any other value asked about and read as `every feature`, linked to `review-rounds.md` and `wtk-ship` (SETTING-01, AC 13)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_setting_declares_its_values`
Proof: `bun test tools/shared/tests/qa-skills.test.ts -t "declares project settings in one optional AGENTS.md section linked from its consumers"`

**C16** - Under `deep review: on demand`, `review-rounds.md` requires Deep Review only when invoked and `wtk-ship/SKILL.md` applies its gate only to a review that ran (SETTING-01, AC 14)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_on_demand_setting_limits_the_rule`

**C17** - The WTK settings row of `wtk-setup/references/interview.md` names the Deep Review cadence (SETTING-01, AC 15)
Proof: `python3 tools/test_phase_skills.py -k test_cadence_setup_interview_names_the_setting`

### S4 - A Deep Review round runs on Python 3.9 and resumes incrementally

**C18** - Every script under `wtk-deep-review/scripts/` with a PEP 604 union in an annotation defers annotation evaluation, every script and both Deep Review suites run under a Python 3.9 interpreter, and `tools/test_wtk_lifecycle.py` does too; `README.md` names 3.9 as the floor (SCRIPT-01, AC 16, AC 19)
Proof: run review | test_scripts_defer_union_annotations ok
Proof: run review | test_scripts_start_under_python_3_9 ok
Proof: run review | test_repository_suites_run_under_python_3_9 ok
Proof: `python3 tools/test_phase_skills.py -k test_readme_names_the_python_floor`

**C19** - In an incremental round whose selection differs from the prior round, `build_knowledge.py` writes `knowledge.json` with `selected_paths`, `applies_to` and `candidate` for the current selection, and `build_jobs.py` reports no stale selected paths (SCRIPT-01, AC 17)
Proof: run review | test_incremental_knowledge_follows_the_current_selection ok

**C20** - `build_knowledge.py` carries `rules.json` forward byte-identical, prints `rules reused from round <n>` and writes no `rules.template.json` only when no applied source changed, the source set is unchanged and no source became a candidate; otherwise it writes a fresh template (SCRIPT-01, AC 18)
Proof: run review | test_rules_reused_when_no_applied_source_changed ok
Proof: run review | test_rules_rebuilt_when_an_applied_source_changed ok
Proof: run review | test_rules_rebuilt_when_a_source_becomes_candidate ok
Proof: run review | test_rules_rebuilt_when_the_source_set_changes ok

### S5 - The change is on record

**C21** - `[Unreleased]` in `CHANGELOG.md` holds the cadence, delivery gate and setting under Changed, both script defects under Fixed, and the Lean gate changes (RECORD-01, AC 20; UPSTREAM-01, AC 35)
Proof: `awk '/^## \[Unreleased\]/{on=1;next} /^## \[/{on=0} on' CHANGELOG.md | grep -c -E 'every feature|reviewed_head|deep review: on demand|Python 3.9|selected paths|pipefail|skipped|UTF-8|verified_sha|\.specs/' | grep -qx -E '[0-9]{2,}|[7-9]'`

**C22** - `knowledge/raw/2026-12-13-deep-review-until-ship.md` holds the maintainer's two sentences with no personal or other-project name; `deep-review-cadence.md` cites it, marks the on-demand default superseded and keeps the 2026-09-10 rationale; both indexes carry its new description; `log.md` has a 2026-12-13 entry; no decision concept states on demand as the default; the bundle is conformant and in sync (RECORD-01, AC 21, AC 22, AC 23, AC 24)
Proof: `grep -q 'rodar o deep review até ter o status de ship' knowledge/raw/2026-12-13-deep-review-until-ship.md && grep -q 'Essa de review deve ocorrer' knowledge/raw/2026-12-13-deep-review-until-ship.md && ! grep -q -i -E 'antonio|plaaay' knowledge/raw/2026-12-13-deep-review-until-ship.md`
Proof: `grep -q '2026-12-13-deep-review-until-ship.md' knowledge/wiki/decisions/deep-review-cadence.md && grep -q -i 'superseded' knowledge/wiki/decisions/deep-review-cadence.md && grep -q '2026-09-10' knowledge/wiki/decisions/deep-review-cadence.md && grep -q '^## 2026-12-13' knowledge/wiki/log.md`
Proof: `! grep -n -i -E 'on[- ]demand' knowledge/wiki/index.md knowledge/wiki/decisions/index.md knowledge/wiki/decisions/qa-at-feature-close.md knowledge/wiki/decisions/workflow-toolkit-contract.md | grep -v -i 'plan'`
Proof: `bun run knowledge`

**C23** - `package.json` and every `SKILL.md` keep the version they have on `main` (RECORD-01, AC 25)
Proof: `! git diff main -- package.json '.agents/skills/*/SKILL.md' | grep -E '^[+-].*version'`

**C24** - `bun run test:all` exits 0 at the feature's last commit (RECORD-01, AC 37)
Proof: `bun run test:all`

### S6 - Lean gates take the upstream fixes

**C25** - `check_proofs.py` runs proofs in bash with `pipefail`: a command exiting non-zero before a pipe is `fail`, `proofs.md` names the shell on `**Shell**:`, and on Windows the bash is Git for Windows' and never the WSL launcher (UPSTREAM-01, AC 26)
Proof: run lean | test_proof_failing_before_a_pipe_fails ok
Proof: run lean | test_proofs_record_the_shell ok
Proof: run lean | test_windows_bash_is_git_for_windows ok

**C26** - With no bash, `check_proofs.py` refuses a proof holding a pipe as `fail` and names the missing bash, and still runs a proof without a pipe (UPSTREAM-01, AC 27)
Proof: run lean | test_pipe_is_refused_without_bash ok

**C27** - A `Run` proof whose only matching line carries any of the eleven skip, pending or expected-failure markers reads `no test ran`, and a line of a test that ran still passes beside a skipped one (UPSTREAM-01, AC 28)
Proof: run lean | test_skipped_line_proves_nothing ok
Proof: run lean | test_ran_test_passes_beside_a_skipped_one ok

**C28** - The five Lean and ship scripts decode git and proof output as UTF-8 with replacement; under a C locale `check_commit.py` reports a non-ASCII untracked path unescaped and `check_proofs.py` survives an invalid byte in proof output (UPSTREAM-01, AC 29)
Proof: run lean | test_git_calls_decode_as_utf8 ok
Proof: run lean | test_non_ascii_untracked_path_is_reported ok
Proof: run lean | test_invalid_byte_in_proof_output_is_replaced ok

**C29** - `validate_verification.py` accepts `proofs.md` written at an ancestor of `HEAD` when every later change is under `.specs/` and is neither the feature's `plan.md` nor `checks.md` (UPSTREAM-01, AC 30)
Proof: run lean | test_proofs_hold_across_specs_only_commits ok

**C30** - `validate_verification.py` reports `proofs.md` stale after a code change, after a change to the feature's `plan.md`, after one to its `checks.md`, and when written off the ancestry of `HEAD`; `screens.md` keeps the exact-`HEAD` rule (UPSTREAM-01, AC 31)
Proof: run lean | test_proofs_stale_after_a_code_change ok
Proof: run lean | test_proofs_stale_after_a_plan_change ok
Proof: run lean | test_proofs_stale_after_a_checks_change ok
Proof: run lean | test_proofs_stale_off_ancestry ok
Proof: run lean | test_screens_keep_the_exact_head_rule ok

**C31** - `validate_verification.py` refuses a report whose `verified_sha` is missing, not 40 hexadecimal characters, or neither `HEAD` nor an ancestor of it; the `verify.md` report template starts with that line; `.skill-meta.json` pins `32147a035b53393046d572b31bcf9dc2a7e5b5c9` with hash `af3fac3f1741d891dcd0f68f490d9610ff683024ce879a49598c983ba0b17b07`; `NOTICE.md` names the 3.4.0 and `tlc-spec-driven` 5.1.0 adoptions and the four refused items; the knowledge bundle records the adoption (UPSTREAM-01, AC 32, AC 33, AC 34)
Proof: run lean | test_report_requires_a_verified_sha ok
Proof: run lean | test_verified_sha_must_be_on_the_ancestry ok
Proof: run lean | test_report_template_starts_with_verified_sha ok
Proof: `python3 .agents/skills/wtk-lean/scripts/selftest.py`
Proof: `python3 tools/test_phase_skills.py -k test_lean_provenance_pins_upstream`
Proof: `grep -q '3.4.0' knowledge/wiki/decisions/upstream-adoption.md && grep -q 'verified_sha' knowledge/wiki/decisions/upstream-adoption.md && ls knowledge/raw/2026-12-13-tlc-lean-3-4-adoption.md`

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| `## wtk-settings` key `deep review` values (4) | absent C15 · `every feature` C15 · `on demand` C16 · any other value C15 | - |
| door 1: settings literal (1) | `- deep review: on demand` C15 | - |
| door 2: pull request record line (1) | `Deep Review: SHIP, round <n>, reviewed_head <full sha>` C13 | - |
| delivery gate refusals (4) | `state.json` absent C12 · verdict not `SHIP` C12 · other path changed after `head` C12 · merge from main C12 | - |
| delivery gate passes (3) | `head` equals delivered head C11 · only `.specs/features/<feature>/` paths after `head` C11 · delivered maintenance with no feature artifact C14 | - |
| rule stops (3) | `SHIP` C2 · stall C3 · `REWORK` C4 | - |
| rule exclusions (5) | bounded maintenance C5 · documentation-only C5 · instruction-only C5 · filed-issue fix C5 · Minor-only batch C5 | - |
| homes of the rule (9) | `review-rounds.md` C1 · `agent-selection.md` C6 · `wtk-lean/references/verify.md` C7 · `wtk-implement/references/verify.md` C7 · `wtk-lean/SKILL.md` C8 · `wtk-deep-review/SKILL.md` C8 · `validation.md` C8 · `README.md` C8 · `AGENTS.md` C8 | - |
| fields of the incremental `knowledge.json` (3) | `selected_paths` C19 · `applies_to` C19 · `candidate` C19 | - |
| `build_knowledge.py --out <out>` changed outcomes (4) | reuse C20 · fresh on applied-source change C20 · fresh on new candidate C20 · fresh on source-set change C20 | - |
| `check_proofs.py <feature>` changed outcomes (4) | every proof passes C25 · command fails before a pipe C25 · skipped line C27 · pipe with no bash C26 | - |
| skip markers (11) | C27, table-driven over all 11 | - |
| `validate_verification.py <feature>` added refusals (8) | `verified_sha` missing C31 · not 40 hex C31 · off ancestry C31 · proofs off ancestry C30 · code change after proofs C30 · `plan.md` change C30 · `checks.md` change C30 · `screens.md` not at `HEAD` C30 | - |
| scripts decoding git output (5) | `check_proofs.py` C28 · `check_commit.py` C28 · `validate_verification.py` C28 · `workflow_route.py` C28 · `close_feature.py` C28 | - |
| Python 3.9 run (3) | each Deep Review script C18 · both Deep Review suites C18 · `tools/test_wtk_lifecycle.py` C18 | - |

- Claims naming an outcome, interface or response shape: C19, C20, C25, C26, C27, C29, C30, C31 - each has a proof that runs the script
- Unchanged outcomes keep their existing proofs: `build_knowledge.py` `exit 1` on unreadable input and `check_proofs.py` `exit 2` with no `checks.md`
- The Python 3.9 run proofs of C18 skip, and so read `no test ran`, on a machine with no 3.9 interpreter
- No other check claims more than the single case its proof exercises

## Swept

- validation: C31
- failure modes: C26
- idempotency: C20
- authorization: n/a - no caller identity or permission changes; delivery authority stays with `wtk-ship` as written
- concurrency: n/a - the scripts run one at a time in one checkout and the rule adds no shared state
- data lifecycle: n/a - `state.json` stays git-ignored scratch and the feature directory is still deleted at closeout
- dependency failure: C26
- state transitions: C2, C3, C4
- observability: C13
- deploy compatibility: existing - the pack forbids compatibility layers; C25 and C31 change in-flight features, recorded in the changelog (C21)
- performance budget: n/a - one more `git diff --name-only` per validation; the review cost is the approved product change
