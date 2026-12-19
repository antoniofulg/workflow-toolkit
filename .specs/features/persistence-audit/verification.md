verified_sha: 793ca318e22f2a20ffeada198b399abf4720d18a

# Persistence audit verification

**Verdict**: PASS
**Profile**: standard
**Diff range**: 4c47d000..793ca318
**Round**: 8 - scoped
**Verifier**: independent sub-agent (author != verifier)
**Quarantined tests**: none
**Persistence audit**: n/a - the diff changes instruction documents, Python gate scripts and tests of a toolkit with no database; no data-access path

PASS. The one round-7 gap is closed: `[^gate]` of `knowledge/wiki/decisions/persistence-audit.md` (line 98) now reads `_audit_stale`: stale when the diff from the audited commit names an audited file, or when the audited commit does not resolve to a commit git can diff against `HEAD`. That is both rejection conditions of `_audit_stale` (`.agents/skills/wtk-lean/scripts/validate_verification.py:298-304`: no `sha`, `head` failing or `diff.returncode != 0` return the `does not resolve to a commit git can diff against HEAD` error; `:307-310` returns the audited-file error), in the same order and without a third claim. `git diff --stat 28501c97..HEAD` names two files: `knowledge/wiki/decisions/persistence-audit.md` (two lines) and `.specs/features/persistence-audit/proofs.md`. `git diff --stat 28501c97..HEAD -- .agents tools tests` is empty, so every check, coverage row, fault and gate below is `carried from 28501c97` (earlier `8dd94a67`, `f24bb691`): the instruction, script and test files are byte-identical, so a re-run would read the same inputs. Round 8 is in order under the stall rule (`review-rounds.md#escalation`): the round-7 gap closed in one round, nothing stalled.

Challenge of the `n/a` decision `carried from 28501c97`: the coordinator's decision is unchanged and the diff since `28501c97` is one knowledge page and `.specs/` proofs, with no statement, schema or job, so the earlier search (`sqlite|select |insert |psycopg|.execute(|transaction|cursor`, hits only catalog words) holds on an identical input. The decision stands. `unproven` count passed by the coordinator: none (no audit).

Approval and plan review `carried from 28501c97` (earlier `8dd94a67`, `f24bb691`, `bbf45585`): `plan.md` and `checks.md` are untouched since `f7a7dcc1` (`git diff --stat 28501c97..HEAD` names neither), so the receipt hash `06cfab84c45d` and the `## Plan review` result (two fresh non-author sessions, 17 applied / 3 declined / 0 for the user) are the same inputs.

## Binding sources

`carried from f24bb691`: profile is `standard`; step 1 runs under `ui` only. No binding source, no `ui` evidence: nothing to compare.

## Checks

Round 8 scope: `git diff 28501c97..HEAD` is `97357daf` (two lines of the one knowledge page) and `793ca318` and `78d4175c`-era proofs (`.specs/.../proofs.md` only). No file under `.agents/`, `tools/` or `tests/` changed, so every row below is `carried from 28501c97` (earlier `8dd94a67`, `f24bb691`, `6c721784`, `5f69adf5`, `d69bd6bc`, `bbf45585`) with line numbers unchanged: the executable and instruction inputs are byte-identical. The `Holds` column is unchanged for all 44 checks.

| Check | Test | Holds | Evidence |
| --- | --- | --- | --- |
| C1 | `tools/test_phase_skills.py` `test_persistence_reference_shape` | yes | `tools/test_phase_skills.py:560` - `assert first.startswith(PERSISTENCE_TRIGGER), first` and `assert heading in headings, heading` over all ten |
| C2 | `test_persistence_catalog_entries` | yes | `tools/test_phase_skills.py:569` - `assert sum(len(entries) ...) == 32`, `assert any(all(term.lower() in bullet.lower() ...) for bullet in bullets), (heading, terms)` scoped by `section()`, `assert vendor not in text, vendor`; mutant (vendor word appended) killed |
| C3 | `test_persistence_reference_under_160_lines` | yes | `tools/test_phase_skills.py:583` - `assert len(...splitlines()) < 160`; file is 113 lines |
| C4 | `test_persistence_rules_moved_from_test_contract` | yes | `tools/test_phase_skills.py:587` - `assert "Persistence queries, migrations and local stress proofs" not in contract` and seven `owns_in(PERSISTENCE, "While building", ...)`; the removed text in `git diff` matches the seven rules |
| C5 | `test_persistence_routing_rows` | yes | `tools/test_phase_skills.py:601` - `assert len(rows) == 1, (relative, rows)` for `AGENTS.md` and `wtk/SKILL.md` |
| C6 | `test_migrations_sweep_names_persistence_rubric` | yes | `tools/test_phase_skills.py:609` - `owns(orchestration, "\| \`migrations\` \|", "\`wtk/references/persistence.md\`", "\`Migrations\`")` and the `build_jobs.py` lens slice assertion |
| C7 | `test_persistence_links_replace_restatements` | yes | `tools/test_phase_skills.py:617` - `owns("wtk-lean/references/plan.md", "\| Performance budget \|", "persistence.md")` and the interview row |
| C8 | `test_persistence_trigger_owned_by_coordinator` | yes | `tools/test_phase_skills.py:627` - `owns_in(PERSISTENCE, AUDIT, "**Trigger:**", "coordinator decides", "\`<feature base>..HEAD\`")`, plus the `fires`/dispatch-record and link assertions; `persistence.md:79-80` |
| C9 | `test_persistence_auditor_dispatch` | yes | `tools/test_phase_skills.py:636` - `owns_in(..., "one fresh non-author auditor", "same turn as the Verifier", "\`verification\` stage")` and `"\`n/a\`", "dispatches none"` |
| C10 | `test_persistence_auditor_isolation` | yes | `tools/test_phase_skills.py:642` - five `owns_in` assertions, one per rule (`writes only`, scripts outside, `git status --porcelain`, disposable database, ownership/cleanup/residue) |
| C11 | `test_persistence_audit_row_schema` | yes | `tools/test_phase_skills.py:651` - table header literal, `for category in FAIL_CATEGORIES: assert owns_in(... "**\`fails\` categories:**", f"\`{category}\`")` over 11; methods over 3 |
| C12 | `test_persistence_growth_probe` | yes | `tools/test_phase_skills.py:663` - `"**Growth probe:**", "10 and with 100 driving items", "within any page or batch cap"`, `"\`fails - growth\`", "query per added item"`, `"only per batch", "\`holds\`", "batch size recorded"`; a mutant moving the line out of the `Persistence audit` section was killed |
| C13 | `test_persistence_plan_probe` | yes | `tools/test_phase_skills.py:669` - `"10,000 rows per touched table", "refreshed statistics"`, `"under 10% of rows", "\`fails - plan\`"`, `"10% or more", "\`holds\`", "measured selectivity"` |
| C14 | `test_persistence_race_probe` | yes | `tools/test_phase_skills.py:676` - `"two executions on separate connections", "both reads forced before either write"`, `"\`fails - race\`"`, `"20 times", "\`holds - no loss in 20 runs\`"` |
| C15 | `test_persistence_unproven_rule` | yes | `tools/test_phase_skills.py:684` - `"**Unproven:**", "\`unproven - <missing capability>\`"`, `"\`static\` read of every catalog heading"`, `"install nothing"` |
| C16 | `test_persistence_fails_row_names_fix` | yes | `tools/test_phase_skills.py:690` - `"each \`fails\` row", "proposed fix", "literal index definition", "query shape", "lock or constraint"` |
| C17 | `test_verifier_copies_persistence_decision` | yes | `tools/test_phase_skills.py:699` - loops both `verify.md`: `"never read \`persistence-audit.md\`"` (mutant on the Lean file killed), `"finds a data-access path", "FAIL finding", "one \`file:line\`"`, `"finds none", "note", "the audit stands"`, `"only failure", "dispatches the auditor", "re-verifies scoped"`, link |
| C18 | `tools/test_tlc_validators.py` `test_verification_requires_persistence_audit_line` | yes | `tools/test_tlc_validators.py:1077` - 0 on the scaffold, then line removed: `assertEqual(result.returncode, 1, ...)` and `assertIn("no \`**Persistence audit**:\` line", result.stdout)` over `light`, `standard`, `ui`; fault killed in all three subtests |
| C19 | `test_verification_rejects_bad_persistence_audit` | yes | `tools/test_tlc_validators.py:1095` - missing file: `assertIn("names persistence-audit.md but the feature has none", ...)`; no Path / no Verdict column: `assertIn("has no table with \`Path\` and \`Verdict\` columns", ...)`; fails row: `assertIn("reads \`fails - growth\`", ...)`, each with its own message and `returncode == 1`; faults on `fails` match and on the missing-file branch killed |
| C20 | `test_persistence_audit_stale_only_for_audited_files` | yes | `tools/test_tlc_validators.py:1119` (unchanged) - docs-only later commit `returncode == 0`; later `src/orders.py` commit `returncode == 1` with `assertIn("src/orders.py changed since", ...)` (`:1137`); `deadbee` `assertIn("deadbee does not resolve to a commit", ...)` (`:1141`, still matches the reworded message). Also `test_persistence_audit_head_off_ancestry_follows_the_diff` at `:1166` (sibling `docs.md` -> 0; `src/orders.py` -> 1, `:1191`), `test_persistence_audit_rejects_malformed_audit` at `:1193`, `test_persistence_audit_rejects_commit_git_cannot_diff` at `:1143` (new in `156c8326`: the audited commit's tree object deleted, `git rev-parse --verify <sha>^{commit}` asserted to resolve and `git diff --name-only <sha>..HEAD` asserted to fail, then `assertEqual(result.returncode, 1, ...)` and `assertIn("git can diff against HEAD", ...)` at `:1164`), and `test_persistence_audit_rejects_head_that_is_not_a_commit` at `:1215`: `**HEAD**` set to the tree sha of HEAD, `assertEqual(result.returncode, 1, ...)` and `assertIn(f"{tree} does not resolve to a commit git can diff against HEAD", ...)` (`:1224`); `test_verification_rejects_unrecognised_persistence_audit_value` at `:1226` (see Coverage) |
| C21 | `test_verification_rejects_audit_beside_na` | yes | `tools/test_tlc_validators.py:1237` - `assertIn("persistence-audit.md exists but the line reads n/a", result.stdout)` with `returncode == 1`; fault on the `if exists:` branch killed |
| C22 | `test_verification_accepts_clean_audit_with_unproven` | yes | `tools/test_tlc_validators.py:1246` - rows `holds`, `holds - no loss in 20 runs`, `unproven - no plan command`: `assertEqual(result.returncode, 0, ...)` |
| C23 | `test_persistence_fix_route` | yes | `tools/test_phase_skills.py:710` - `"**Fix route:**", "\`fails\` row", "builder", "Verifier's fix route", "\`checks.md\` unchanged"`, `"regression test", "where a test can hold the fix", "query-count assertion", "constraint or concurrency test"`, `"cites that test or the re-measured values"` |
| C24 | `test_persistence_rounds` | yes | `tools/test_phase_skills.py:717` - four `owns_in(... "**Rounds:**", ...)`: `"reopens only the \`fails\` rows and the paths the fix touched", "raises \`**Round**\` by one"`, `"Deep Review, QA or ship remediation"`, `"keeps \`**Round**\` unless a row fails"`, `"\`fails\` row at round 3", "returns to the user"` |
| C25 | `test_persistence_unproven_is_reported` | yes | `tools/test_phase_skills.py:726` - both `verify.md`: `"\`unproven\` count", "limit"`; `wtk-ship/SKILL.md` `"Delivery authority", "each \`unproven\` row of \`persistence-audit.md\`", "delivery notes"` |
| C26 | `test_commit_owed_names_persistence_auditor` | yes | `tools/test_tlc_validators.py:1619` - `assertIn("persistence auditor", owed[0])` and `assertIn("when the diff changes a data-access path", owed[0])` on the real script output |
| C27 | `test_persistence_auditor_named_beside_verifier` | yes | `tools/test_phase_skills.py:732` - `"persistence auditor", "same turn as the Verifier", "persistence.md"` asserted per file: `wtk-lean/SKILL.md` core contract, `build.md`, `agent-selection.md` `verification` row, `wtk-implement/SKILL.md` Verify, both `verify.md` |
| C28 | `test_ship_rechecks_persistence_audit` | yes | `tools/test_phase_skills.py:742` - `owns_in("wtk-ship/SKILL.md", "Active feature closeout", "\`persistence-audit.md\`", "promotion commits", "file its \`Path\` column names", "adds a data-access path")` |
| C29 | `.agents/skills/wtk-lean/scripts/selftest.py` | yes | `.agents/skills/wtk-lean/scripts/selftest.py:291` - case "report with no Persistence audit line" expects exit 1 and `no \`**Persistence audit**:\` line`; fixture `fixtures/verification.md:11` carries the line; run: `97 killed, 0 survived` |
| C30 | `test_changelog_names_persistence_audit_line` | yes | `tools/test_phase_skills.py:747` - `assert "\`**Persistence audit**:\`" in unreleased and "every Lean verification report" in unreleased`; `CHANGELOG.md:12` |
| C31 | `test_persistence_setting_declared` | yes | `tools/test_phase_skills.py:753` - example-block literal, `assert "the stack's own test database, fixtures and query log" in default`, `"10,000 rows per touched table"`, `"a probe with no available capability yields \`unproven\` rows"`, `assert '"persistence"' in declared` (qa-skills.test.ts key list); `tools/test_wtk_lifecycle.py` 8 tests pass |
| C32 | `test_setup_lists_persistence_setting` | yes | `tools/test_phase_skills.py:766` - `owns("wtk-setup/references/interview.md", "\| WTK settings \|", "\`persistence\`")` |
| C33 | `test_persistence_duplicate_probe` | yes | `tools/test_phase_skills.py:770` - `"**Duplicate probe:**", "records the statements", "one request or job execution"` and `"same statement with the same parameters", "more than once", "\`fails - duplicate\`"` |
| C34 | `test_persistence_overfetch_probe` | yes | `tools/test_phase_skills.py:776` - `"separate lookups", "one join or one batched statement", "\`fails - overfetch\`"`, `"fetched column no caller reads"`, `"names the replacing statement"` |
| C35 | `test_persistence_atomicity_probe` | yes | `tools/test_phase_skills.py:783` - `"two or more writes", "single outcome"`, `"injects a failure between the writes"`, `"any of those writes remains", "\`fails - atomicity\`"`; killed by the out-of-section mutant |
| C36 | `test_persistence_repeated_use_probe` | yes | `tools/test_phase_skills.py:789` - `"50 times", "rows accumulate"`, `"call 50 issues more queries than call 1", "\`fails - growth\`"`, `"call 50 returns more rows than call 1", "no limit in the statement", "\`fails - unbounded\`"` |
| C37 | `test_persistence_database_without_setting` | yes | `tools/test_phase_skills.py:797` - `"**No setting:**", "no \`persistence\` setting", "creates the disposable database", "existing test-database mechanism and migrations"`, `"seed scripts outside the repository"`, `"starts no kind of service the project does not already start"` |
| C38 | `test_setup_proposes_persistence_guideline` | yes | `tools/test_phase_skills.py:810` - `owns_in(INTERVIEW, BASELINE, "database engine, data-access library and test runner", "from the repository")` and a loop over the five commands (`create a disposable test database` ... `build an index without blocking writes`) |
| C39 | `test_setup_writes_persistence_guideline_only_when_adopted` | yes | `tools/test_phase_skills.py:817` - `"no guideline and no \`persistence\` setting", "unless the user adopts the proposal"`, `"on adoption", "guideline in the project's owning guidance location"`, `"its commands under the \`persistence\` key"` |
| C40 | `test_persistence_auditor_reads_project_guideline` | yes | `tools/test_phase_skills.py:823` - `"**Project guideline:**", "read the project's adopted persistence guideline", "before probing"` and `"none exists", "use the defaults of the \`persistence\` setting"` |
| C41 | `test_verification_accepts_persistence_na_with_reason` | yes | `tools/test_tlc_validators.py:1254` - four lines: reasoned `n/a` -> `0`; bare `n/a`, `n/a -`, `n/a - ` -> `1` with `assertIn("reads n/a with no reason", ...)` |
| C42 | `test_persistence_audit_round_bounds` | yes | `tools/test_tlc_validators.py:1272` - rounds `1`,`2`,`3` -> 0; `0`,`4`,`two` -> 1 with `assertIn("\`**Round**\` must be 1, 2 or 3", ...)` |
| C43 | `tests/skills/distribution.test.js` | yes | `node --test tests/skills/distribution.test.js` - 6 pass, 0 fail; link resolution runs over every shipped skill file, including `persistence.md` and its inbound links (distribution test not read line by line; the two relative-link rows were additionally resolved by the existing test passing at HEAD) |
| C44 | `test_persistence_auditor_uses_declared_setting` | yes | `tools/test_phase_skills.py:829` - `"**Setting:**", "\`persistence\` key is present", "declared"`, a loop over `seed`, `query log`, `plan`, `volume`, and `"each absent part takes its default", "[project settings](project-settings.md)"` |

## Coverage

Recomputed from the plan and from `persistence.md`, `carried from bbf45585` for every row except the gate-outcomes row, recomputed in round 4 and `carried from 6c721784` (`validate_verification.py` and `tools/test_tlc_validators.py` are unchanged since then).

| Set (size) | Recomputed from | Member -> proof | Unproven |
| --- | --- | --- | --- |
| Landing doors (4) | plan `## Landing` | door 1 C1 · door 2 C11 · door 3 C18 · door 4 C31 | - |
| `persistence.md` headings (10) | plan door 1 vs `persistence.md` `##` lines | C1 loops all 10 | - |
| catalog entries (32) | plan criterion 2 table vs `persistence.md:8-62` | C2 asserts count 32 and each tuple inside its heading | - |
| rules moved from `test-contract.md` (7) | `git diff 4c47d000..HEAD -- test-contract.md` | C4 | - |
| `fails` categories (11) | plan door 2 vs `persistence.md:89` | C11 loops all 11; probes C12-C14, C33-C36 | - |
| audit `Method` values (3) | plan door 2 | C11 | - |
| row verdicts (3) | plan door 2 | `holds` and `unproven` C22 · `fails` C19 | - |
| gate outcomes of the line (16), recomputed in round 4 from `_persistence_errors` (`validate_verification.py:352-371`), `_audit_errors` (`:314-348`) and `_audit_stale` (`:293-311`) at HEAD | every `errors.append` / `return` of those three functions | missing line C18 · unrecognised value (`skipped`) `:1226` · bare `n/a` and `n/a -` C41 · `n/a - reason` C41 · missing file C19 · no `**Round**` `:1193` · round outside 1-3 C42 and `:1193` `round 4` · `fails` row C19 · unknown verdict token `:1193` · no Path/Verdict table or no row C19 and `:1193` · no `**HEAD**` `:1193` · audited HEAD does not resolve to a commit: `deadbee` C20 `:1141` and the HEAD tree sha `:1215-1224`, both asserting the message `does not resolve to a commit git can diff against HEAD` · audited commit resolves but `git diff` fails (`diff.returncode != 0`, `:302`) `:1143-1164` (new) · stale (audited file changed) C20 `:1137`, `:1191` · off-ancestry HEAD, no audited file changed, accepted `:1166` (AC 29) · audit beside `n/a` C21 · clean C22. Pass-through returns: no git HEAD (`:296-297`), audited HEAD equals HEAD (`:305-306`), no changed file named (`:311`) | - |
| `**Round**` edges (6) | plan AC 28 | C42 | - |
| `persistence` key outcomes (3) | plan Surface | declared C44 · absent C31, C37 · missing capability C15 | - |
| routes (2) | Lean, modular | C27 | - |
| profiles for the line (3) | `light`, `standard`, `ui` | C18 subtests | - |
| text naming the auditor (7) | plan Impact consumers | six texts C27 · `check_commit.py` C26 | - |
| consumers that build or gate a `verification.md` (6) | `grep -rl verification.md` | `validate_verification.py` C18-C22 · fixture + `selftest.py` C29 · `check_commit.py` C26 · `close_feature.py` via `test_wtk_lifecycle.py` (8 pass) · `wtk-implement/references/verify.md` template line C17 · `CHANGELOG.md` C30 | - |

Each rejection branch in the `**Persistence audit**:` line handling, enumerated from the code (not from the earlier report): `_persistence_errors` has five rejections (no line, `persistence-audit.md` named but absent, unrecognised value, `n/a` with no reason, file present beside `n/a`), each with a test asserting its own message (`:1077`, `:1095`, `:1226`, `:1254`, `:1237`). `_audit_errors` has seven (no `**Round**`, round outside 1-3, `fails` row, unknown verdict token, no row, no `**HEAD**`, stale/unresolvable via `_audit_stale`), each asserted at `:1095`, `:1193`, `:1272`. `_audit_stale` has one rejection message, reached by two sub-conditions on one line: the audited ref does not resolve to a commit (tested twice, `:1141`, `:1224`), and the ref resolves but the diff cannot run (tested since `156c8326`, `:1143`; fault F2 now killed). Every sub-condition is covered; the `head.returncode` half remains arid (see Faults injected).

No git HEAD (`_audit_stale` `:296-297`): judged a pass-through, not a fail-open gap. The same script returns no error outside a git repository (or outside the `.specs/features/<name>` layout) for `verified_sha` (`:250`), `proofs.md` staleness (`_stale`, `:212-215`) and the `screens.md` `**HEAD**` check (`:277`); all four read `_git_head`. AC 27-30 condition the audit's staleness on a current `HEAD` that git can name, and AC 27, 28 and 30 do not depend on git and still fire there. Own example: `_audit_stale` outside a git repository with `**HEAD**` `deadbee` returned `None`; the other audit rejections in `_audit_errors` do not read git. No test pins the no-git return; it follows the existing convention, so it is an observation, not a member.

Modular file name, resolved in `156c8326`: `persistence.md:82`, `wtk-implement/references/verify.md:62` and the report template line `wtk-implement/references/verify.md:224` all read `.checks/<feature>.persistence-audit.md`; the gate keeps `AUDIT_FILE = persistence-audit.md` for the Lean route, which is the only route with a gate.

Request sentence-by-sentence `carried from bbf45585`: unchanged since; the narrowing (sustained load and soak, index creation) is an accepted plan decision.

## Test policy rows

`carried from bbf45585`: `checks.md` carries no `Test policy` section; the repository convention (ownership assertions in `tools/test_phase_skills.py`, gate tests in `tools/test_tlc_validators.py`) decided the level. The new test asserts at the script boundary (real script, exit code, own message).
## Faults injected

Round 8: no fault injection owed. The diff since `28501c97` changes no executable or instruction surface (two lines of one knowledge page and `.specs/` proofs), so no mutation has a new target and no earlier fault's input moved. Faults below are `carried from 28501c97` (input-equivalent since `f24bb691`); each `Risk:` check C18-C21 has a killed fault.

| Check | Mutation | Location | Disposition |
| --- | --- | --- | --- |
| C18 | remove the `no persistence audit line` branch of `_persistence_errors` | `validate_verification.py:355-357` | killed - `test_verification_requires_persistence_audit_line` fails in all three profile subtests (`tools/test_tlc_validators.py:1077`) |
| C19 | match on `fails` removed; missing-file branch removed | `validate_verification.py:357-366`, `_persistence_errors` | killed - `test_verification_rejects_bad_persistence_audit` (`tools/test_tlc_validators.py:1095`) |
| C20 | `diff.returncode != 0` condition removed from `_audit_stale` | `validate_verification.py:302` | killed - `test_persistence_audit_rejects_commit_git_cannot_diff` (`tools/test_tlc_validators.py:1143`) |
| C21 | `if exists:` branch of the `n/a` handling removed | `validate_verification.py:368-369` | killed - `test_verification_rejects_audit_beside_na` (`tools/test_tlc_validators.py:1237`) |

Other faults, all `carried`: round 5 F1 and F2 (the reintroduced three-round sentence in both `verify.md` files) killed by `test_verifier_rounds_halt_on_stall_not_on_a_count`; its F3 and F4 are paraphrases that the test does not pin, recorded as the non-blocking finding 6 below, not a gap. Round 4 F2, F2b killed by `test_persistence_audit_rejects_commit_git_cannot_diff`; F3, F4, F5 killed by the halt test. Round 3 F1, F4, F5 killed, F3 arid (`rev-parse HEAD` cannot fail after `_git_head` succeeded). Rounds 1 and 2: all killed. The code under them is unchanged.

## Mutation run

`carried from d69bd6bc`: unchanged. No mutation command is declared for the project (`checks.md` and `AGENTS.md` name none); the manual faults above stand in.

## Maintenance commit `8a4199f6`

Outside the feature's approved criteria (requested by the maintainer mid-feature); judged as a fix-verification of its diff under `.agents/skills/wtk/references/validation.md#fix-verification` (an instruction-only diff may skip a Verifier; it is read here because it sits in this range).

- One home: yes. The rule is stated in `review-rounds.md#escalation` (`Halt after three attempts (stall_attempts) on the same fingerprint or Verifier gap`, line 130). `wtk-lean/references/verify.md:332-334` and `wtk-implement/references/verify.md:283-285` each carry one clause (`re-verify without asking, for as long as each round closes gaps; halt under escalation only when the same gap stalls`) and link the anchor, with no second count or fingerprint definition. `CHANGELOG.md` records it once under `### Changed`.
- Fixed three-round Verifier bound still stated: closed. `grep -rniE "three[- ]round|3[- ]round|three rounds|three fix rounds"` over the repository (outside `.specs/`, `.wtk-plan-review/` and `knowledge/raw/`) hits only the assertion `tools/test_phase_skills.py:844`. The separate approved rules are unchanged: the audit's `**Round**` 1-3 (`persistence.md:113`, `validate_verification.py:324`), the UI judge's `There is no round 3` (`ui-ux.md:199`) and the Deep Review stall bound.
- Tests weakened: no. `git show 8a4199f6 -- tools/`: `qa-skills.test.ts` replaces one `toContain` string with the new, longer sentence (the unchanged prefix is still pinned in `tests/skills/distribution.test.js:71` and `tools/test_phase_skills.py:378`); `test_phase_skills.py` is +9 lines, nothing removed. No test was deleted, skipped or loosened.
- Contradiction with accepted decisions: none. `knowledge/wiki/decisions/` states no Verifier round count (`deep-review-cadence.md` and `fix-verification.md` hold the Deep Review stall rule and the Verifier-per-batch rule, both unchanged). The feature's `plan.md` states no Verifier round bound; only AC 35, the audit's `**Round**` bound, stays, as instructed.
- Gap: none left in `8a4199f6`'s diff; the round-4 gap is closed (`efb7815f`).
## Findings

PASS. No blocking gap; the feature's own criteria are met and every check carries.

Round 7 gap, closed: `[^gate]` (`knowledge/wiki/decisions/persistence-audit.md:98`) states both stale conditions, matching `_audit_stale` (`validate_verification.py:298-310`). The bullet it annotates (`:69-71`: `keeps its audit as long as the audited commit still resolves`) agrees with it and says nothing more.

Round 7 non-blocking note, closed: the cell at `knowledge/wiki/decisions/persistence-audit.md:58` now reads `None recorded.` with no footnote. It asserts only that no source lists an alternative, which is true: the plan lists none for the `unproven` outcome and the maintainer's decision 3 (`unproven passes`) records no option offered. The two changed lines introduce no unsupported claim.

Re-read of the page outside the two changed lines: not reopened; round 7 judged every other sentence and cell supported and `git diff 28501c97..HEAD -- knowledge` shows no other change. No factual mismatch seen. Frontmatter: seven `sources[]` ids match the seven footnotes; `bun run knowledge` at HEAD `793ca318`: 0 errors, 1 warning (the expected gap: this feature's verification is not yet harvested).

6. Non-blocking: `test_verifier_rounds_halt_on_stall_not_on_a_count` bans two literal phrases; a paraphrase of the removed rule passes. Carried from f24bb691.
7. Non-blocking: `persistence.md:113` and `validate_verification.py:324` keep `a fails row at round 3 returns to the user`; the maintainer named the audit bound separate and approved. The no-git pass-through of `_audit_stale` is consistent with `verified_sha`, `proofs.md` and `screens.md`; no test pins it. Carried from f24bb691.
8. Carried from d69bd6bc: the `**Round**` value is read from the first match only; prose proofs record `exit 0` in `proofs.md`.

## Gate

`carried from 28501c97` (no executable or instruction input changed): `python3 tools/test_phase_skills.py` - 88 passed, 0 failed · `python3 tools/test_tlc_validators.py` - 105 passed, 0 failed · `python3 tools/test_wtk_lifecycle.py` - OK · `python3 .agents/skills/wtk-lean/scripts/selftest.py` - 97 killed, 0 survived · `node --test tests/skills/distribution.test.js` - 6 passed, 0 failed · `bun test tools/shared/tests/qa-skills.test.ts` - 42 passed, 0 failed. Run at HEAD `793ca318`: `bun run knowledge` - 0 errors, 1 warning (the expected gap). Step 5 (walk the flow with the user) skipped: no user-facing UI flow. Step 7 (distill lessons): the grounded failure of rounds 5 to 7 (a knowledge page written from memory of the change, then a footnote not updated with the bullet it annotates) is left to the coordinator via `lessons.py`.
