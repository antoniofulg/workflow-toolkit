# persistence-audit proofs

**HEAD**: 4a2fb706
**Shell**: /bin/bash -o pipefail
**Result**: 44 pass, 0 fail

| Proof | Result | Line |
| --- | --- | --- |
| C1: python3 tools/test_phase_skills.py -k test_persistence_reference_shape | pass | exit 0 |
| C2: python3 tools/test_phase_skills.py -k test_persistence_catalog_entries | pass | exit 0 |
| C3: python3 tools/test_phase_skills.py -k test_persistence_reference_under_160_lines | pass | exit 0 |
| C4: python3 tools/test_phase_skills.py -k test_persistence_rules_moved_from_test_contract | pass | exit 0 |
| C5: python3 tools/test_phase_skills.py -k test_persistence_routing_rows | pass | exit 0 |
| C6: python3 tools/test_phase_skills.py -k test_migrations_sweep_names_persistence_rubric | pass | exit 0 |
| C7: python3 tools/test_phase_skills.py -k test_persistence_links_replace_restatements | pass | exit 0 |
| C8: python3 tools/test_phase_skills.py -k test_persistence_trigger_owned_by_coordinator | pass | exit 0 |
| C9: python3 tools/test_phase_skills.py -k test_persistence_auditor_dispatch | pass | exit 0 |
| C10: python3 tools/test_phase_skills.py -k test_persistence_auditor_isolation | pass | exit 0 |
| C11: python3 tools/test_phase_skills.py -k test_persistence_audit_row_schema | pass | exit 0 |
| C12: python3 tools/test_phase_skills.py -k test_persistence_growth_probe | pass | exit 0 |
| C13: python3 tools/test_phase_skills.py -k test_persistence_plan_probe | pass | exit 0 |
| C14: python3 tools/test_phase_skills.py -k test_persistence_race_probe | pass | exit 0 |
| C15: python3 tools/test_phase_skills.py -k test_persistence_unproven_rule | pass | exit 0 |
| C16: python3 tools/test_phase_skills.py -k test_persistence_fails_row_names_fix | pass | exit 0 |
| C17: python3 tools/test_phase_skills.py -k test_verifier_copies_persistence_decision | pass | exit 0 |
| C18: run gate / test_verification_requires_persistence_audit_line ok | pass | test_verification_requires_persistence_audit_line (__main__.WorkflowValidatorTests) ... ok |
| C19: run gate / test_verification_rejects_bad_persistence_audit ok | pass | test_verification_rejects_bad_persistence_audit (__main__.WorkflowValidatorTests) ... ok |
| C20: run gate / test_persistence_audit_stale_only_for_audited_files ok | pass | test_persistence_audit_stale_only_for_audited_files (__main__.WorkflowValidatorTests) ... ok |
| C21: run gate / test_verification_rejects_audit_beside_na ok | pass | test_verification_rejects_audit_beside_na (__main__.WorkflowValidatorTests) ... ok |
| C22: run gate / test_verification_accepts_clean_audit_with_unproven ok | pass | test_verification_accepts_clean_audit_with_unproven (__main__.WorkflowValidatorTests) ... ok |
| C23: python3 tools/test_phase_skills.py -k test_persistence_fix_route | pass | exit 0 |
| C24: python3 tools/test_phase_skills.py -k test_persistence_rounds | pass | exit 0 |
| C25: python3 tools/test_phase_skills.py -k test_persistence_unproven_is_reported | pass | exit 0 |
| C26: run gate / test_commit_owed_names_persistence_auditor ok | pass | test_commit_owed_names_persistence_auditor (__main__.CommitContractTests) ... ok |
| C27: python3 tools/test_phase_skills.py -k test_persistence_auditor_named_beside_verifier | pass | exit 0 |
| C28: python3 tools/test_phase_skills.py -k test_ship_rechecks_persistence_audit | pass | exit 0 |
| C29: python3 .agents/skills/wtk-lean/scripts/selftest.py | pass | exit 0 |
| C30: python3 tools/test_phase_skills.py -k test_changelog_names_persistence_audit_line | pass | exit 0 |
| C41: run gate / test_verification_accepts_persistence_na_with_reason ok | pass | test_verification_accepts_persistence_na_with_reason (__main__.WorkflowValidatorTests) ... ok |
| C42: run gate / test_persistence_audit_round_bounds ok | pass | test_persistence_audit_round_bounds (__main__.WorkflowValidatorTests) ... ok |
| C43: node --test tests/skills/distribution.test.js | pass | exit 0 |
| C31: python3 tools/test_phase_skills.py -k test_persistence_setting_declared | pass | exit 0 |
| C32: python3 tools/test_phase_skills.py -k test_setup_lists_persistence_setting | pass | exit 0 |
| C33: python3 tools/test_phase_skills.py -k test_persistence_duplicate_probe | pass | exit 0 |
| C34: python3 tools/test_phase_skills.py -k test_persistence_overfetch_probe | pass | exit 0 |
| C35: python3 tools/test_phase_skills.py -k test_persistence_atomicity_probe | pass | exit 0 |
| C36: python3 tools/test_phase_skills.py -k test_persistence_repeated_use_probe | pass | exit 0 |
| C37: python3 tools/test_phase_skills.py -k test_persistence_database_without_setting | pass | exit 0 |
| C38: python3 tools/test_phase_skills.py -k test_setup_proposes_persistence_guideline | pass | exit 0 |
| C39: python3 tools/test_phase_skills.py -k test_setup_writes_persistence_guideline_only_when_adopted | pass | exit 0 |
| C40: python3 tools/test_phase_skills.py -k test_persistence_auditor_reads_project_guideline | pass | exit 0 |
| C44: python3 tools/test_phase_skills.py -k test_persistence_auditor_uses_declared_setting | pass | exit 0 |

## Output

`python3 tools/test_phase_skills.py -k test_persistence_reference_shape` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_catalog_entries` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_reference_under_160_lines` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_rules_moved_from_test_contract` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_routing_rows` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_migrations_sweep_names_persistence_rubric` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_links_replace_restatements` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_trigger_owned_by_coordinator` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_auditor_dispatch` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_auditor_isolation` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_audit_row_schema` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_growth_probe` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_plan_probe` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_race_probe` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_unproven_rule` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_fails_row_names_fix` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_verifier_copies_persistence_decision` - exit 0

```
1 passed, 0 failed
```

`Run gate` - exit 0

```
test_verification_requires_holds_yes_per_check (__main__.WorkflowValidatorTests) ... ok
test_verification_requires_persistence_audit_line (__main__.WorkflowValidatorTests) ... ok
test_verification_ui_requires_matching_screens_at_head (__main__.WorkflowValidatorTests) ... ok
test_verified_sha_is_stale_after_post_verify_code_change (__main__.WorkflowValidatorTests) ... ok
test_verified_sha_must_be_on_the_ancestry (__main__.WorkflowValidatorTests) ... ok
test_visual_mixed_table_schemas_cannot_hide_invalid_evidence (__main__.WorkflowValidatorTests) ... ok
test_visual_non_ui_profiles_do_not_require_captures (__main__.WorkflowValidatorTests) ... ok
test_visual_paths_are_literal_local_data (__main__.WorkflowValidatorTests) ... ok
test_visual_provenance_and_results_reach_completion_cli (__main__.WorkflowValidatorTests) ... ok
test_windows_bash_is_git_for_windows (__main__.WorkflowValidatorTests) ... ok

----------------------------------------------------------------------
Ran 103 tests in 52.794s

OK
```

`python3 tools/test_phase_skills.py -k test_persistence_fix_route` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_rounds` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_unproven_is_reported` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_auditor_named_beside_verifier` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_ship_rechecks_persistence_audit` - exit 0

```
1 passed, 0 failed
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

selftest: 97 killed, 0 survived, controls ok, tooling ok, baseline clean
```

`python3 tools/test_phase_skills.py -k test_changelog_names_persistence_audit_line` - exit 0

```
1 passed, 0 failed
```

`node --test tests/skills/distribution.test.js` - exit 0

```
✔ full WTK set has sixteen skills and no WTK config payload (112.594042ms)
✔ execution selection and current WTK catalog are consistent (31.014542ms)
✔ Skills CLI discovers every WTK skill when the source lock has no self entries (277.44725ms)
✔ skill installation leaves project harness files untouched (29.664542ms)
✔ distribution has no npm install command or adoption manifest (0.475708ms)
✔ WTK routes resolve references without optional companions (16.175917ms)
ℹ tests 6
ℹ suites 0
ℹ pass 6
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 568.376208
```

`python3 tools/test_phase_skills.py -k test_persistence_setting_declared` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_setup_lists_persistence_setting` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_duplicate_probe` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_overfetch_probe` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_atomicity_probe` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_repeated_use_probe` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_database_without_setting` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_setup_proposes_persistence_guideline` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_setup_writes_persistence_guideline_only_when_adopted` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_auditor_reads_project_guideline` - exit 0

```
1 passed, 0 failed
```

`python3 tools/test_phase_skills.py -k test_persistence_auditor_uses_declared_setting` - exit 0

```
1 passed, 0 failed
```
