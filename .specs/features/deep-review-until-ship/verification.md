verified_sha: 5ba0bc875dd1f91db28dcfcae8a07ab923ad9c3e

# Deep Review until SHIP verification

**Verdict**: FAIL
**Profile**: standard
**Diff range**: 545c6e4f..5ba0bc87
**Round**: 1 - full
**Verifier**: independent sub-agent (author != verifier); a general-purpose session stands in for the absent `verifier` role file
**Quarantined tests**: none

`proofs.md` was read at `**HEAD**: 5ba0bc87`, `57 pass, 0 fail`; every row reads `pass`. It is an uncommitted working-tree change at the start of this run (`git status --short` showed ` M .specs/features/deep-review-until-ship/proofs.md`); the committed copy names `5ee9f9c9` with 2 failures, so the builder must commit the rewritten file. I reran the three suites once to examine the fault runs: `python3 tools/test_tlc_validators.py` 80 OK, `python3 tools/test_deep_review_contract.py` 54 OK, `python3 tools/test_phase_skills.py` 49 passed.

Reasons for FAIL: one `Risk:` check (C20) lets a plausible wrong implementation survive, and the matching `Coverage` row has an unproven member. Everything else holds.

Notes on the three items the coordinator asked to be judged:

- The post-approval edit of `checks.md` (commit `5ee9f9c9`, the `Risk:` line only) is legitimate but it is a re-selection, not a pure renumbering. `plan.md` is unchanged. The approved line named C16, C17, C23, C25, C27, C28, C29, of which C16, C17 and C23 are prose or version checks that contradict the line's own reason ("a guard or a staleness rule"); the corrected line names the guards and staleness rules. It drops C28 (UTF-8 decoding), so I injected a fault there too to confirm the coverage is not lost: killed.
- The `tools/test_plan_review.py::test_changelog_records_required_review` change does not weaken the test. The old code read the first `### Changed` above `[6.5.0]`, which is now the new `[Unreleased]` section; the new code reads the `[6.6.0]` section and asserts the same sentence at `tools/test_plan_review.py:376`. `CHANGELOG.md:39` holds that sentence in the 6.6.0 section.
- The owner's constraints hold: no version change (`package.json:3` still 6.6.0, and the C23 proof is green), no release or merge artifact, English artifacts, and no compatibility layer (the old on-demand sentences are replaced, not kept beside the new rule).

## Checks

| Check | Test | Holds | Evidence |
| --- | --- | --- | --- |
| C1 | `tools/test_phase_skills.py` `test_cadence_rule_runs_after_the_verifier` | yes | `tools/test_phase_skills.py:348` - `owns(ROUNDS, "When its independent Verifier passes", "one `wtk-deep-review` discovery round", "`<feature base>..HEAD`", "before final QA and delivery")` |
| C2 | `tools/test_phase_skills.py` `test_cadence_rule_repeats_until_ship` | yes | `tools/test_phase_skills.py:354` - `owns(ROUNDS, "While the verdict is `FIX_BEFORE_SHIP`", "one incremental remediation check", "`reviewed_head..HEAD`", "repeat until the verdict is `SHIP`")` |
| C3 | `tools/test_phase_skills.py` `test_cadence_rule_halts_on_stall` | yes | `tools/test_phase_skills.py:360` - `owns(ROUNDS, "Halt after three attempts (`stall_attempts`)", "without measurable progress", "return to the user without delivery")` |
| C4 | `tools/test_phase_skills.py` `test_cadence_rule_returns_rework_to_the_user` | yes | `tools/test_phase_skills.py:366` - `owns(ROUNDS, "On `REWORK`, stop remediation", "return the structural rationale to the user")` |
| C5 | `tools/test_phase_skills.py` `test_cadence_rule_scopes_to_feature_artifacts` | yes | `tools/test_phase_skills.py:373` - `owns(ROUNDS, "Work run without those artifacts starts no Deep Review", excluded)` for the four named kinds, plus `A Minor-only batch starts none either` |
| C6 | `tools/test_phase_skills.py` `test_cadence_agent_selection_states_every_feature` | yes | `tools/test_phase_skills.py:378` - `owns(selection, "\| `deep_review` \|", "every feature, until `SHIP`", RULE_LINK)` and the snapshot sentence at line 379 |
| C7 | `tools/test_phase_skills.py` `test_cadence_verify_references_link_the_rule` | yes | `tools/test_phase_skills.py:387` - `text.count(RULE_LINK) == 1` and `"FIX_BEFORE_SHIP" not in text` for both verify files |
| C8 | `tools/test_phase_skills.py` `test_cadence_homes_link_the_rule` | yes | `tools/test_phase_skills.py:392` - `owns("wtk-lean/SKILL.md", "every feature runs Deep Review until `SHIP`", RULE_LINK)` for the five homes, and line 399 `"incremental remediation check over" not in text` |
| C9 | `tools/test_phase_skills.py` `test_cadence_old_wording_is_absent` | yes | `tools/test_phase_skills.py:410` - `allowed = "deep review: on demand" in block or block.startswith("\| `deep review` \|")`; it scans every `.md` under `.agents/skills/`, the README and `AGENTS.md`, wrapped lines joined. I grepped the tree independently for `on demand`, `when invoked`, `only when asked`, `opt-in` beside review wording and found no stale sentence |
| C10 | `tools/test_phase_skills.py` `test_cadence_rule_replaces_the_old_sentences` | yes | `tools/test_phase_skills.py:416` - `len(text.splitlines()) < 160`; the file is 140 lines; `old not in text` for the three removed sentences |
| C11 | `tools/test_phase_skills.py` `test_cadence_ship_requires_ship_on_the_delivered_head` | yes | `tools/test_phase_skills.py:423` - `owns(SHIP, "read the last round of `.wtk-deep-review/<target>/state.json`", "its verdict is `SHIP`", "its `head` is the delivered head", "`git diff --name-only <head>..HEAD`", ...)`; the modular closeout is asserted at line 427 |
| C12 | `tools/test_phase_skills.py` `test_cadence_ship_runs_the_missing_round` | yes | `tools/test_phase_skills.py:432` - four triggers each owned with `"run the missing round first", "incremental when prior state exists"`; line 434 `"Write the record below only from that file", "never from memory or a report"` |
| C13 | `tools/test_phase_skills.py` `test_cadence_ship_records_the_review_line` | yes | `tools/test_phase_skills.py:438` - `owns(SHIP, "`Deep Review: SHIP, round <n>, reviewed_head <full sha>`", "in the pull request description")` |
| C14 | `tools/test_phase_skills.py` `test_cadence_ship_exempts_only_delivered_maintenance` | yes | `tools/test_phase_skills.py:442` - `owns(SHIP, "Bounded maintenance on work already delivered", "no feature directory or modular feature artifact", "needs no Deep Review")` and `"While those artifacts exist"` at line 444 |
| C15 | `tools/test_phase_skills.py` `test_cadence_setting_declares_its_values` | yes | `tools/test_phase_skills.py:452` - `row.split("\|")[3].strip().startswith("`every feature`")` plus the example literal at line 448 and the any-other-value sentence at line 449 |
| C16 | `tools/test_phase_skills.py` `test_cadence_on_demand_setting_limits_the_rule` | yes | `tools/test_phase_skills.py:456` - `owns(ROUNDS, "Under `deep review: on demand`", "[settings](project-settings.md)", "Deep Review runs only when it is invoked")`; line 458 owns the `wtk-ship` half |
| C17 | `tools/test_phase_skills.py` `test_cadence_setup_interview_names_the_setting` | yes | `tools/test_phase_skills.py:462` - `owns("wtk-setup/references/interview.md", "\| WTK settings \|", "Deep Review cadence (`deep review`)")` |
| C18 | `tools/test_deep_review_contract.py` `test_scripts_defer_union_annotations`, `test_scripts_start_under_python_3_9`, `test_repository_suites_run_under_python_3_9` | yes | `tools/test_deep_review_contract.py:1255` - `self.assertTrue(deferred or not has_union, ...)` over an AST walk of every script; `:1264` - `self.assertEqual(result.returncode, 0, ...)` importing each script under a real 3.9 (`python3` here is 3.9.6, so the run is not skipped); `:1279` - the same for both repository suites; `tools/test_phase_skills.py:466` - `owns(REPO_README, "**Runtime requirements.**", "Python 3.9 or later")` |
| C19 | `tools/test_deep_review_contract.py` `test_incremental_knowledge_follows_the_current_selection` | yes | `tools/test_deep_review_contract.py:1177` - `self.assertEqual(knowledge["selected_paths"], ["other.txt"])`; `:1184` - `self.assertEqual(errors, [])` from `validate_registry`, after `applies_to` and `candidate` asserts at lines 1179-1180 |
| C20 | `tools/test_deep_review_contract.py` `test_rules_reused_when_no_applied_source_changed`, `test_rules_rebuilt_when_an_applied_source_changed`, `test_rules_rebuilt_when_a_source_becomes_candidate`, `test_rules_rebuilt_when_the_source_set_changes` | no - the source-set-equality guard is not proven; fault F-C20b survived; no closing commit yet | `tools/test_deep_review_contract.py:1224` - `self.assertNotIn("rules reused", result.stdout)`; that test only adds a source, and the new source also trips the `prior[path]` lookup (a `KeyError` caught by the broad `except`), so the explicit `set(prior) != set(current)` guard is never the thing that fails. A removed source is untested |
| C21 | one-off `awk ... CHANGELOG.md \| grep -c ...` | yes | `CHANGELOG.md:7` and `CHANGELOG.md:23` - the Changed entries (cadence, `wtk-ship` gate, setting, Lean pin) and the two Fixed entries; the count regex only asserts at least seven matching lines, so the entry shape is checked by my read, not by the proof |
| C22 | one-off `grep` and `bun run knowledge` | yes | `knowledge/wiki/decisions/deep-review-cadence.md:56` - the 2026-12-13 row marked `**Current.**`; `:108` keeps the 2026-09-10 rationale; `knowledge/wiki/log.md:5` holds the 2026-12-13 entry; the raw source holds both sentences verbatim and no personal or project name |
| C23 | one-off `! git diff main -- package.json '.agents/skills/*/SKILL.md' \| grep -E '^[+-].*version'` | yes | `package.json:3` - `"version": "6.6.0"` unchanged; three `SKILL.md` files changed against `main` but no `version` line moved |
| C24 | `bun run test:all` | yes | `.specs/features/deep-review-until-ship/proofs.md:44` - `C24: bun run test:all \| pass \| exit 0` (not rerun; the suites it contains that I reran are green) |
| C25 | `tools/test_tlc_validators.py` `test_proof_failing_before_a_pipe_fails`, `test_proofs_record_the_shell`, `test_windows_bash_is_git_for_windows` | yes | `tools/test_tlc_validators.py:632` - `self.assertIn("\| C2: false / cat \| fail \| exit 1 \|", report)`; `:639` - `self.assertIn(f"**Shell**: {shutil.which('bash')} -o pipefail\n", report)`; `:648` - `self.assertEqual(check_proofs.find_bash(), "C:/Program Files/Git/bin/bash.exe")` |
| C26 | `tools/test_tlc_validators.py` `test_pipe_is_refused_without_bash` | yes | `tools/test_tlc_validators.py:672` - `self.assertEqual(code, 1)` with `"refused - this command has a pipe and no bash was found"`; `:677` - `(code, "refused" in output) == (0, False)` for the no-pipe and quoted-pipe commands |
| C27 | `tools/test_tlc_validators.py` `test_skipped_line_proves_nothing`, `test_ran_test_passes_beside_a_skipped_one` | yes | `tools/test_tlc_validators.py:698` - `self.assertIsNone(check_proofs.matching_line(f"collected 1 item\n{line}\n1 skipped\n", "test_alpha"))` for all 11 markers; `:714` - `matching_line(output, "test_alpha") == "test_alpha ... ok"` beside each marker |
| C28 | `tools/test_tlc_validators.py` `test_git_calls_decode_as_utf8`, `test_non_ascii_untracked_path_is_reported`, `test_invalid_byte_in_proof_output_is_replaced` | yes | `tools/test_tlc_validators.py:742` - `(keywords.get("encoding"), keywords.get("errors"), "text" in keywords) == ("utf-8", "replace", False)` over every `subprocess` call in the five scripts; `:1228` - `self.assertIn("  UNTRACKED  relat\u00f3rio \u65e5\u672c.txt:", lines[0])` under a C locale; `:752` - the replacement character in the proof row |
| C29 | `tools/test_tlc_validators.py` `test_proofs_hold_across_specs_only_commits` | yes | `tools/test_tlc_validators.py:520` - `self.assertEqual(result.returncode, 0, ...)` after a `.specs/` note and `.specs/LESSONS.md` commit, with `assertNotIn("proofs.md was written", ...)` |
| C30 | `tools/test_tlc_validators.py` `test_proofs_stale_after_a_code_change`, `..._plan_change`, `..._checks_change`, `test_proofs_stale_off_ancestry`, `test_screens_keep_the_exact_head_rule` | yes | `tools/test_tlc_validators.py:525` - `self.assertIn("and src.py changed since", output)`; `:531` and `:537` - the plan and checks paths named; `:548` - `which is not an ancestor of HEAD`; `:558` - `screens.md judged {head} and HEAD is {later}` with `assertNotIn("proofs.md was written", ...)` |
| C31 | `tools/test_tlc_validators.py` `test_report_requires_a_verified_sha`, `test_verified_sha_must_be_on_the_ancestry`, `test_report_template_starts_with_verified_sha`; `selftest.py`; `tools/test_phase_skills.py` `test_lean_provenance_pins_upstream` | yes | `tools/test_tlc_validators.py:581` - six malformed forms each `returncode == 1` with their fragment; `:594` - `verified_sha 000000000000 is neither HEAD nor an ancestor of it`; `:605` - `template.splitlines()[0] == "verified_sha: <full sha>"`; `tools/test_phase_skills.py:239` - `meta["sourceCommit"] == "32147a035b53393046d572b31bcf9dc2a7e5b5c9"` |

## Coverage

| Set (size) | Recomputed from | Member -> proof | Unproven |
| --- | --- | --- | --- |
| `build_knowledge.py` reuse conditions (4: applied source changed, source added, source removed, source became candidate) | `reusable_prior_round` in `.agents/skills/wtk-deep-review/scripts/build_knowledge.py`, and plan AC 18 ("source set equals the prior round's") | applied source changed -> C20 `test_rules_rebuilt_when_an_applied_source_changed`; source became candidate -> C20 `test_rules_rebuilt_when_a_source_becomes_candidate`; source added -> C20 `test_rules_rebuilt_when_the_source_set_changes`; source removed -> none | source removed: the `set(prior) != set(current)` guard has no test that fails without it (fault F-C20b) |
| `deep review` setting values (4) | plan Surface, `project-settings.md` | absent, `every feature` and any other value -> C15; `on demand` -> C16 | - |
| delivery gate refusals and passes (7) | plan AC 9-12 | C11, C12, C14 | - |
| `check_proofs.py` changed outcomes (4) and skip markers (11) | plan AC 26-28 | C25, C26, C27 (table-driven over the 11 markers) | - |
| `validate_verification.py` added refusals (8) | plan AC 30-32 | C30, C31 | - |
| scripts decoding git output (5) | plan AC 29 | C28 (AST walk over all five) | - |
| Python 3.9 run (3) | plan AC 16, 19 | C18 | - |
| homes of the rule (9) | plan AC 7, 8 | C6, C7, C8 | - |

## Faults injected

Each fault was applied in the working tree and reverted with `git checkout -- <path>`; `git status --short` was checked after every run.

| Check | Mutation | Location | Disposition |
| --- | --- | --- | --- |
| C19 | after reusing rules, also copy the prior `knowledge.json` over the fresh one (the old defect) | `.agents/skills/wtk-deep-review/scripts/build_knowledge.py:339` | killed - `test_incremental_knowledge_follows_the_current_selection` |
| C20 | the source-set guard `if set(prior) != set(current): return None` replaced by `if False:` | `.agents/skills/wtk-deep-review/scripts/build_knowledge.py:188` | survived - all 54 tests pass; a source removed between rounds then reuses the prior `rules.json` (reproduced with a scratch script: `rules reused from round 1`, no template, where the clean code writes `rules.template.json`) |
| C20 | the candidate guard replaced by `if False:` | `.agents/skills/wtk-deep-review/scripts/build_knowledge.py:190` | killed - `test_rules_rebuilt_when_a_source_becomes_candidate` |
| C20 | the applied-source guard `if applied & set(changed)` replaced by `if False:` | `.agents/skills/wtk-deep-review/scripts/build_knowledge.py:184` | killed - `test_rules_rebuilt_when_an_applied_source_changed` |
| C25 | `["-o", "pipefail"]` removed from the shell argv | `.agents/skills/wtk-lean/scripts/check_proofs.py:87` | killed - `test_proof_failing_before_a_pipe_fails`, `test_windows_bash_is_git_for_windows` |
| C27 | `XFAIL(ED)` dropped from `SKIPPED_LINE_RE` | `.agents/skills/wtk-lean/scripts/check_proofs.py:48` | killed - `test_skipped_line_proves_nothing` (pytest XFAIL and XFAILED subtests) |
| C27 | the `not SKIPPED_LINE_RE.search(line)` filter removed from `matching_line` | `.agents/skills/wtk-lean/scripts/check_proofs.py:114` | killed - `test_skipped_line_proves_nothing` (23 failures) |
| C29 | `rerun = list(changed)`, so a `.specs/`-only commit reads stale | `.agents/skills/wtk-lean/scripts/validate_verification.py:222` | killed - `test_proofs_hold_across_specs_only_commits` |
| C30 | `owed = set()`, so `plan.md` and `checks.md` no longer count | `.agents/skills/wtk-lean/scripts/validate_verification.py:221` | killed - `test_proofs_stale_after_a_plan_change`, `test_proofs_stale_after_a_checks_change` |
| C31 | `FULL_SHA_RE` widened to `{7,40}` | `.agents/skills/wtk-lean/scripts/validate_verification.py:73` | killed - `test_report_requires_a_verified_sha` `[short]` |
| C31 | the ancestry check `if not ancestor or ancestor.returncode != 0` replaced by `if False:` | `.agents/skills/wtk-lean/scripts/validate_verification.py:237` | killed - `test_verified_sha_must_be_on_the_ancestry` |
| C28 | `errors="replace"` removed from the `close_feature.py` git call (the check dropped from `Risk:` by the post-approval edit) | `.agents/skills/wtk-ship/scripts/close_feature.py:58` | killed - `test_git_calls_decode_as_utf8` `[close_feature.py]` |

## Gate

`python3 tools/test_tlc_validators.py` - 80 passed, 0 failed; `python3 tools/test_deep_review_contract.py` - 54 passed, 0 failed; `python3 tools/test_phase_skills.py` - 49 passed, 0 failed; `python3 .agents/skills/wtk-lean/scripts/check_proofs.py deep-review-until-ship` (read, not rerun, `proofs.md:5`) - 57 passed, 0 failed; `bun run test:all` read from `proofs.md` row C24, not rerun.
