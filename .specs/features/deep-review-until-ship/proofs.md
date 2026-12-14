# deep-review-until-ship proofs

**HEAD**: ddf07b37
**Shell**: /bin/bash -o pipefail
**Result**: 56 pass, 1 fail

| Proof | Result | Line |
| --- | --- | --- |
| C1: python3 tools/test_phase_skills.py -k test_cadence_rule_runs_after_the_verifier | pass | exit 0 |
| C2: python3 tools/test_phase_skills.py -k test_cadence_rule_repeats_until_ship | pass | exit 0 |
| C3: python3 tools/test_phase_skills.py -k test_cadence_rule_halts_on_stall | pass | exit 0 |
| C4: python3 tools/test_phase_skills.py -k test_cadence_rule_returns_rework_to_the_user | pass | exit 0 |
| C5: python3 tools/test_phase_skills.py -k test_cadence_rule_scopes_to_feature_artifacts | pass | exit 0 |
| C6: python3 tools/test_phase_skills.py -k test_cadence_agent_selection_states_every_feature | pass | exit 0 |
| C7: python3 tools/test_phase_skills.py -k test_cadence_verify_references_link_the_rule | pass | exit 0 |
| C8: python3 tools/test_phase_skills.py -k test_cadence_homes_link_the_rule | pass | exit 0 |
| C8: bun test tools/shared/tests/qa-skills.test.ts -t "uses the canonical hierarchy and approved workflow | pass | exit 0 |
| C8: run dist / ✔ execution selection and current WTK catalog are consistent | pass | ✔ execution selection and current WTK catalog are consistent (15.57425ms) |
| C9: python3 tools/test_phase_skills.py -k test_cadence_old_wording_is_absent | pass | exit 0 |
| C10: python3 tools/test_phase_skills.py -k test_cadence_rule_replaces_the_old_sentences | pass | exit 0 |
| C11: python3 tools/test_phase_skills.py -k test_cadence_ship_requires_ship_on_the_delivered_head | pass | exit 0 |
| C12: python3 tools/test_phase_skills.py -k test_cadence_ship_runs_the_missing_round | pass | exit 0 |
| C13: python3 tools/test_phase_skills.py -k test_cadence_ship_records_the_review_line | pass | exit 0 |
| C14: python3 tools/test_phase_skills.py -k test_cadence_ship_exempts_only_delivered_maintenance | pass | exit 0 |
| C15: python3 tools/test_phase_skills.py -k test_cadence_setting_declares_its_values | pass | exit 0 |
| C15: bun test tools/shared/tests/qa-skills.test.ts -t "declares project settings in one optional AGENTS.m | pass | exit 0 |
| C16: python3 tools/test_phase_skills.py -k test_cadence_on_demand_setting_limits_the_rule | pass | exit 0 |
| C17: python3 tools/test_phase_skills.py -k test_cadence_setup_interview_names_the_setting | pass | exit 0 |
| C18: run review / test_scripts_defer_union_annotations ok | pass | test_scripts_defer_union_annotations (__main__.DeepReviewContractTests) ... ok |
| C18: run review / test_scripts_start_under_python_3_9 ok | pass | test_scripts_start_under_python_3_9 (__main__.DeepReviewContractTests) ... ok |
| C18: run review / test_repository_suites_run_under_python_3_9 ok | pass | test_repository_suites_run_under_python_3_9 (__main__.DeepReviewContractTests) ... ok |
| C18: python3 tools/test_phase_skills.py -k test_readme_names_the_python_floor | pass | exit 0 |
| C19: run review / test_incremental_knowledge_follows_the_current_selection ok | pass | test_incremental_knowledge_follows_the_current_selection (__main__.DeepReviewContractTests) ... ok |
| C20: run review / test_rules_reused_when_no_applied_source_changed ok | pass | test_rules_reused_when_no_applied_source_changed (__main__.DeepReviewContractTests) ... ok |
| C20: run review / test_rules_rebuilt_when_an_applied_source_changed ok | pass | test_rules_rebuilt_when_an_applied_source_changed (__main__.DeepReviewContractTests) ... ok |
| C20: run review / test_rules_rebuilt_when_a_source_becomes_candidate ok | pass | test_rules_rebuilt_when_a_source_becomes_candidate (__main__.DeepReviewContractTests) ... ok |
| C20: run review / test_rules_rebuilt_when_the_source_set_changes ok | pass | test_rules_rebuilt_when_the_source_set_changes (__main__.DeepReviewContractTests) ... ok |
| C21: awk '/^## \[Unreleased\]/{on=1;next} /^## \[/{on=0} on' CHANGELOG.md / grep -c -E 'every feature/rev | pass | exit 0 |
| C22: grep -q 'rodar o deep review até ter o status de ship' knowledge/raw/2026-12-13-deep-review-until-sh | pass | exit 0 |
| C22: grep -q '2026-12-13-deep-review-until-ship.md' knowledge/wiki/decisions/deep-review-cadence.md && gr | pass | exit 0 |
| C22: ! grep -n -i -E 'on[- ]demand' knowledge/wiki/index.md knowledge/wiki/decisions/index.md knowledge/w | pass | exit 0 |
| C22: bun run knowledge | fail | exit 1 |
| C23: ! git diff main -- package.json '.agents/skills/*/SKILL.md' / grep -E '^[+-].*version' | pass | exit 0 |
| C24: bun run test:all | pass | exit 0 |
| C25: run lean / test_proof_failing_before_a_pipe_fails ok | pass | test_proof_failing_before_a_pipe_fails (__main__.WorkflowValidatorTests) ... ok |
| C25: run lean / test_proofs_record_the_shell ok | pass | test_proofs_record_the_shell (__main__.WorkflowValidatorTests) ... ok |
| C25: run lean / test_windows_bash_is_git_for_windows ok | pass | test_windows_bash_is_git_for_windows (__main__.WorkflowValidatorTests) ... ok |
| C26: run lean / test_pipe_is_refused_without_bash ok | pass | test_pipe_is_refused_without_bash (__main__.WorkflowValidatorTests) ... ok |
| C27: run lean / test_skipped_line_proves_nothing ok | pass | test_skipped_line_proves_nothing (__main__.WorkflowValidatorTests) ... ok |
| C27: run lean / test_ran_test_passes_beside_a_skipped_one ok | pass | test_ran_test_passes_beside_a_skipped_one (__main__.WorkflowValidatorTests) ... ok |
| C28: run lean / test_git_calls_decode_as_utf8 ok | pass | test_git_calls_decode_as_utf8 (__main__.WorkflowValidatorTests) ... ok |
| C28: run lean / test_non_ascii_untracked_path_is_reported ok | pass | test_non_ascii_untracked_path_is_reported (__main__.CommitContractTests) ... ok |
| C28: run lean / test_invalid_byte_in_proof_output_is_replaced ok | pass | test_invalid_byte_in_proof_output_is_replaced (__main__.WorkflowValidatorTests) ... ok |
| C29: run lean / test_proofs_hold_across_specs_only_commits ok | pass | test_proofs_hold_across_specs_only_commits (__main__.WorkflowValidatorTests) ... ok |
| C30: run lean / test_proofs_stale_after_a_code_change ok | pass | test_proofs_stale_after_a_code_change (__main__.WorkflowValidatorTests) ... ok |
| C30: run lean / test_proofs_stale_after_a_plan_change ok | pass | test_proofs_stale_after_a_plan_change (__main__.WorkflowValidatorTests) ... ok |
| C30: run lean / test_proofs_stale_after_a_checks_change ok | pass | test_proofs_stale_after_a_checks_change (__main__.WorkflowValidatorTests) ... ok |
| C30: run lean / test_proofs_stale_off_ancestry ok | pass | test_proofs_stale_off_ancestry (__main__.WorkflowValidatorTests) ... ok |
| C30: run lean / test_screens_keep_the_exact_head_rule ok | pass | test_screens_keep_the_exact_head_rule (__main__.WorkflowValidatorTests) ... ok |
| C31: run lean / test_report_requires_a_verified_sha ok | pass | test_report_requires_a_verified_sha (__main__.WorkflowValidatorTests) ... ok |
| C31: run lean / test_verified_sha_must_be_on_the_ancestry ok | pass | test_verified_sha_must_be_on_the_ancestry (__main__.WorkflowValidatorTests) ... ok |
| C31: run lean / test_report_template_starts_with_verified_sha ok | pass | test_report_template_starts_with_verified_sha (__main__.WorkflowValidatorTests) ... ok |
| C31: python3 .agents/skills/wtk-lean/scripts/selftest.py | pass | exit 0 |
| C31: python3 tools/test_phase_skills.py -k test_lean_provenance_pins_upstream | pass | exit 0 |
| C31: grep -q '3.4.0' knowledge/wiki/decisions/upstream-adoption.md && grep -q 'verified_sha' knowledge/wi | pass | exit 0 |

## Output

`python3 tools/test_phase_skills.py -k test_cadence_rule_runs_after_the_verifier` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_rule_repeats_until_ship` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_rule_halts_on_stall` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_rule_returns_rework_to_the_user` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_rule_scopes_to_feature_artifacts` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_agent_selection_states_every_feature` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_verify_references_link_the_rule` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_homes_link_the_rule` - exit 0

```
1 passed, 0 failed
```

`bun test tools/shared/tests/qa-skills.test.ts -t "uses the canonical hierarchy and approved workflow` - exit 0

```
bun test v1.4.0 (34cbb9a40)

 1 pass
 41 filtered out
 0 fail
 28 expect() calls
Ran 1 test across 1 file. [10.00ms]
```

`Run dist` - exit 0

```
✔ full WTK set has sixteen skills and no WTK config payload (53.134625ms)
✔ execution selection and current WTK catalog are consistent (15.57425ms)
✔ Skills CLI discovers every WTK skill when the source lock has no self entries (154.266917ms)
✔ skill installation leaves project harness files untouched (18.918875ms)
✔ distribution has no npm install command or adoption manifest (0.3ms)
✔ WTK routes resolve references without optional companions (9.575708ms)
ℹ tests 6
ℹ suites 0
ℹ pass 6
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 288.673209
```

`python3 tools/test_phase_skills.py -k test_cadence_old_wording_is_absent` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_rule_replaces_the_old_sentences` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_ship_requires_ship_on_the_delivered_head` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_ship_runs_the_missing_round` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_ship_records_the_review_line` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_ship_exempts_only_delivered_maintenance` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_setting_declares_its_values` - exit 0

```
1 passed, 0 failed
```

`bun test tools/shared/tests/qa-skills.test.ts -t "declares project settings in one optional AGENTS.m` - exit 0

```
bun test v1.4.0 (34cbb9a40)

 1 pass
 41 filtered out
 0 fail
 22 expect() calls
Ran 1 test across 1 file. [7.00ms]
```

`python3 tools/test_phase_skills.py -k test_cadence_on_demand_setting_limits_the_rule` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_cadence_setup_interview_names_the_setting` - exit 0

```
1 passed, 0 failed
```

`Run review` - exit 0

```
test_scripts_defer_union_annotations (__main__.DeepReviewContractTests) ... ok
test_scripts_start_under_python_3_9 (__main__.DeepReviewContractTests) ... ok
test_skill_candidacy_requires_explicit_dispatch (__main__.DeepReviewContractTests) ... ok
test_small_selection_split_into_two_cohorts_is_rejected (__main__.DeepReviewContractTests) ... ok
test_spec_contract_without_spec_parity_job_ships_with_no_conformance_section (__main__.DeepReviewContractTests) ... ok
test_sweep_may_not_re_report_a_single_cohort_result (__main__.DeepReviewContractTests) ... ok
test_sweeps_require_three_or_more_cohorts (__main__.DeepReviewContractTests) ... ok
test_undispositioned_prior_open_finding_stays_open (__main__.DeepReviewContractTests) ... ok
test_unknown_sweeps_are_rejected (__main__.DeepReviewContractTests) ... ok
test_validate_only_rejects_source_drift_before_accepting_valid_output (__main__.DeepReviewContractTests) ... ok

----------------------------------------------------------------------
Ran 55 tests in 23.040s

OK
```

`python3 tools/test_phase_skills.py -k test_readme_names_the_python_floor` - exit 0

```
1 passed, 0 failed
```

`awk '/^## \[Unreleased\]/{on=1;next} /^## \[/{on=0} on' CHANGELOG.md / grep -c -E 'every feature/rev` - exit 0

```
(no output)
```

`grep -q 'rodar o deep review até ter o status de ship' knowledge/raw/2026-12-13-deep-review-until-sh` - exit 0

```
(no output)
```

`grep -q '2026-12-13-deep-review-until-ship.md' knowledge/wiki/decisions/deep-review-cadence.md && gr` - exit 0

```
(no output)
```

`! grep -n -i -E 'on[- ]demand' knowledge/wiki/index.md knowledge/wiki/decisions/index.md knowledge/w` - exit 0

```
(no output)
```

`bun run knowledge` - exit 1

```
$ bun .agents/skills/wtk-knowledge-check/scripts/cli.ts

knowledge: drift — the source moved on after the concept recorded it; re-read it and bump last_modified.
  This compares author dates, which a rebase preserves; an uncommitted edit does not show here,
  so a green run is not final. A source and the concept citing it are exempt while their last
  change is the same commit; set last_modified to the day you commit rather than leaning on that.
  knowledge/wiki/decisions/deep-review-cadence.md: source "../../../.agents/skills/wtk/references/review-rounds.md" changed on 2026-12-14, concept records 2026-12-13
  knowledge/wiki/decisions/fix-verification.md: source "../../../.agents/skills/wtk/references/review-rounds.md" changed on 2026-12-14, concept records 2026-12-13

knowledge: gap — durable knowledge in .specs/ that no concept has harvested yet
  .specs/features/deep-review-until-ship/verification.md: feature "deep-review-until-ship" is verified but no concept cites its verification

knowledge: 2 error(s), 1 warning(s)
error: script "knowledge" exited with code 1
```

`! git diff main -- package.json '.agents/skills/*/SKILL.md' / grep -E '^[+-].*version'` - exit 0

```
(no output)
```

`bun run test:all` - exit 0

```
  text = open(vpath, encoding="utf-8", errors="replace").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
/Users/antoniofulgencio/orca/workspaces/workflow-toolkit/deep-review-until-ship/.agents/skills/wtk-lean/scripts/validate_verification.py:142: ResourceWarning: unclosed file <_io.TextIOWrapper name='/Users/antoniofulgencio/orca/workspaces/workflow-toolkit/deep-review-until-ship/.agents/skills/wtk-lean/scripts/fixtures/checks.md' mode='r' encoding='utf-8'>
  body = open(path, encoding="utf-8", errors="replace").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
.............
----------------------------------------------------------------------
Ran 81 tests in 16.893s

OK
.....
----------------------------------------------------------------------
Ran 5 tests in 0.382s

OK
```

`Run lean` - exit 0

```
test_verification_requires_faults_for_risk_and_unsure (__main__.WorkflowValidatorTests) ... ok
test_verification_requires_green_proofs_at_head (__main__.WorkflowValidatorTests) ... ok
test_verification_requires_holds_yes_per_check (__main__.WorkflowValidatorTests) ... ok
test_verification_ui_requires_matching_screens_at_head (__main__.WorkflowValidatorTests) ... ok
test_verified_sha_must_be_on_the_ancestry (__main__.WorkflowValidatorTests) ... ok
test_visual_mixed_table_schemas_cannot_hide_invalid_evidence (__main__.WorkflowValidatorTests) ... ok
test_visual_non_ui_profiles_do_not_require_captures (__main__.WorkflowValidatorTests) ... ok
test_visual_paths_are_literal_local_data (__main__.WorkflowValidatorTests) ... ok
test_visual_provenance_and_results_reach_completion_cli (__main__.WorkflowValidatorTests) ... ok
test_windows_bash_is_git_for_windows (__main__.WorkflowValidatorTests) ... ok

----------------------------------------------------------------------
Ran 81 tests in 17.308s

OK
```

`python3 .agents/skills/wtk-lean/scripts/selftest.py` - exit 0

```
  ok      check_commit.py: a conventional message passes
  ok      check_commit.py: a non-conventional message fails
  ok      check_commit.py: a capitalized description fails
  ok      check_commit.py: an unknown type fails
  ok      check_commit.py: an agent trailer fails
  ok      check_commit.py: an agent trailer passes with --allow-trailers
  ok      check_proofs.py: an unresolved feature exits 2
  ok      lessons.py: normalization regressions pass
  ok      lessons.py: --root before the subcommand is the documented form
  ok      validate_verification.py: gating nothing exits 2, not 0
  ok      validate_verification.py: an explicit empty sweep is allowed
  ok      validate_verification.py: an unresolvable feature exits 2
  ok      lessons.py: init - add - status round-trip writes both artifacts

selftest: 94 killed, 0 survived, controls ok, tooling ok, baseline clean
```

`python3 tools/test_phase_skills.py -k test_lean_provenance_pins_upstream` - exit 0

```
1 passed, 0 failed
```

`grep -q '3.4.0' knowledge/wiki/decisions/upstream-adoption.md && grep -q 'verified_sha' knowledge/wi` - exit 0

```
knowledge/raw/2026-12-13-tlc-lean-3-4-adoption.md
```
