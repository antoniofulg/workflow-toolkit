# Persistence audit checks

Profile: standard
Risk: C18, C19, C20, C21 - the gate guards; a weak test lets a missing, stale or failing audit pass verification
Build: `bun run test:all`
Run gate: `python3 tools/test_tlc_validators.py -v 2>&1`
Plan: `.specs/features/persistence-audit/plan.md`

44 checks in 6 slices · 4 one-way doors · 0 open

Prose contracts are proven by ownership assertions in `tools/test_phase_skills.py`; each is a lone
proof selected with `-k`, which exits non-zero when the name matches no test. A claim scoped to a
heading is asserted inside that `##` section of the owning file, through a heading-scoped helper
added beside `owns()`, never anywhere in the file. A check with several fragments uses several
assertions, one per rule, so no rule has to share a line with another. The gate's rejections are
owned by `tools/test_tlc_validators.py`; `selftest.py` only has to stay green.

## Checks

### S1 - One home for persistence rules

**C1** - `wtk/references/persistence.md` opens with the `**Read when:**` trigger of Landing door 1 and carries the ten headings `Queries`, `Indexes`, `Pagination`, `Transactions`, `Transaction duration`, `Locks`, `Migrations`, `Async jobs`, `While building`, `Persistence audit` (PERSIST-01, AC 1)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_reference_shape`

**C2** - Each of the 32 entries of the plan's criterion 2 table sits under its own catalog heading (7, 5, 2, 5, 4, 2, 5, 2), and the reference names none of a fixed list of vendor tools (PERSIST-01, AC 2)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_catalog_entries`

**C3** - `persistence.md` is under 160 lines (PERSIST-01, AC 3)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_reference_under_160_lines`

**C4** - `test-contract.md` has no `Persistence queries, migrations and local stress proofs` heading, and `While building` in `persistence.md` owns all seven rules that section held: explicit projections; no unbounded reads; N+1; index coverage for filter, sort and join predicates; the query-plan or seeded-volume check run locally before verification with its evidence recorded, when the project adopts one or the change touches a high-volume path; migrations proven against seeded legacy rows including rollback or N-1 compatibility; async effects, idempotency and dead-letter handling verified without fixed-time `sleep` (PERSIST-01, AC 4)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_rules_moved_from_test_contract`

**C5** - `AGENTS.md` and `wtk/SKILL.md` each carry exactly one table row linking `persistence.md` (PERSIST-01, AC 5)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_routing_rows`

**C6** - The `migrations` sweep row of `orchestration.md` and the `migrations` lens of `build_jobs.py` name `references/persistence.md` and its `Migrations` heading as rubric (PERSIST-01, AC 6)
Proof: `python3 tools/test_phase_skills.py -k test_migrations_sweep_names_persistence_rubric`

**C7** - The Performance budget row of `wtk-lean/references/plan.md` and the Database and lifecycle row of `wtk-setup/references/interview.md` link `persistence.md` (PERSIST-01, AC 7)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_links_replace_restatements`

### S2 - A measured audit beside the Verifier

**C8** - `persistence.md` gives the coordinator the trigger decision from `<feature base>..HEAD`, recorded by the coordinator as `fires` with the matching files or `n/a - <reason>` in the dispatch record (`persistence.md` owns the recording rule and links `context-handoff.md`), on both routes and under every profile (PERSIST-02, AC 8)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_trigger_owned_by_coordinator`

**C9** - On `fires` the coordinator dispatches one fresh non-author auditor in the same turn as the Verifier under the `verification` stage; on `n/a` it dispatches none (PERSIST-02, AC 9, AC 10)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_auditor_dispatch`

**C10** - The auditor writes only `persistence-audit.md`, keeps throwaway scripts outside the repository, shows the same `git status --porcelain` before and after, and probes a disposable database the running app and the Verifier do not use, with ownership recorded, cleanup armed before startup and residue reported (PERSIST-02, AC 11, AC 12)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_auditor_isolation`

**C11** - The audit schema is `**HEAD**`, `**Round**` and the table `Path | Concern | Method | Evidence | Verdict | Proposed fix`, with methods `measured`, `plan`, `static`, verdicts `holds`, `fails - <category>`, `unproven - <missing capability>`, the eleven `fails` categories, and observed values on every measured `holds` row (PERSIST-02, AC 13, AC 14)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_audit_row_schema`

**C12** - The growth probe counts queries with 10 and 100 driving items within any page or batch cap, fails on one query per added item, and holds with the batch size recorded when the count rises only per batch (PERSIST-02, AC 15, AC 16)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_growth_probe`

**C13** - The plan probe reads the query plan with 10,000 rows per touched table and refreshed statistics, fails on a whole-table read or unindexed sort for a predicate matching under 10% of rows, and holds with the measured selectivity at 10% or more (PERSIST-02, AC 17, AC 18)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_plan_probe`

**C14** - The contention probe runs two executions on separate connections with both reads forced before either write, fails on a lost write or duplicate row, and records `holds - no loss in 20 runs` when the interleaving cannot be forced (PERSIST-02, AC 19, AC 20)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_race_probe`

**C15** - With no way to run a probe the auditor marks rows `unproven - <missing capability>`, still completes the `static` read of every catalog heading, and installs nothing (PERSIST-02, AC 21)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_unproven_rule`

**C16** - Each `fails` row names a proposed fix as a literal index definition, query shape, lock or constraint (PERSIST-02, AC 22)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_fails_row_names_fix`

### S3 - The gate and the fix route

**C17** - Both `verify.md` files tell the Verifier to copy the coordinator's decision into `**Persistence audit**:`, never to read `persistence-audit.md`, to record a FAIL citing one `file:line` when it finds a data-access path under `n/a`, and a note when it finds none under `fires`; a lone trigger FAIL is repaired by dispatching the auditor and a scoped re-verification (PERSIST-03, AC 23, AC 24, AC 25, AC 26)
Proof: `python3 tools/test_phase_skills.py -k test_verifier_copies_persistence_decision`

**C18** - `validate_verification.py` exits 1 with a message naming the missing `**Persistence audit**:` line, table-driven over `light`, `standard` and `ui` (PERSIST-03, AC 27)
Proof: run gate | test_verification_requires_persistence_audit_line ok

**C19** - When the line names `persistence-audit.md`, the gate exits 1 with that rejection's own message on a missing file, a table without `Path` and `Verdict` columns, and a `fails` row (PERSIST-03, AC 28)
Proof: run gate | test_verification_rejects_bad_persistence_audit ok

**C20** - With an audit `**HEAD**` behind `HEAD`, the gate exits 1 when a later commit changes a file named in the audit's `Path` column (the `file` of `file:line`), exits 0 when later commits change only other files, and exits 1 when the audit's `**HEAD**` does not resolve to a commit (PERSIST-03, AC 29)
Proof: run gate | test_persistence_audit_stale_only_for_audited_files ok

**C21** - The gate exits 1 when `persistence-audit.md` exists and the line reads `n/a` (PERSIST-03, AC 30)
Proof: run gate | test_verification_rejects_audit_beside_na ok

**C22** - The gate exits 0 on an audit at `HEAD`, round 1, whose rows are `holds`, `holds - no loss in 20 runs` and `unproven - <missing capability>` (PERSIST-03, AC 36)
Proof: run gate | test_verification_accepts_clean_audit_with_unproven ok

**C23** - `persistence.md` routes a `fails` row to the builder through the Verifier's fix route with `checks.md` unchanged, and asks a regression test where a test can hold the fix, cited in the next round's evidence (PERSIST-03, AC 31, AC 32)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_fix_route`

**C24** - A round after a fix reopens only the `fails` rows and the paths the fix touched, raises `**Round**` by one and writes the new `**HEAD**`; a commit after a passing gate from Deep Review, QA or ship remediation that touches a file named in the audit or adds a data-access path re-dispatches the auditor for those rows only and keeps `**Round**` unless a row fails; a `fails` row at round 3 returns to the user (PERSIST-03, AC 33, AC 34, AC 35)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_rounds`

**C25** - The Verifier lists the `unproven` count as a limit and `wtk-ship` lists each `unproven` row in its delivery notes (PERSIST-03, AC 36)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_unproven_is_reported`

**C26** - The `OWED` line of `check_commit.py` names the persistence auditor "when the diff changes a data-access path" (PERSIST-03, AC 37)
Proof: run gate | test_commit_owed_names_persistence_auditor ok

**C27** - `wtk-lean/SKILL.md` core contract 4, `wtk-lean/references/build.md`, the `verification` row of `agent-selection.md`, both `verify.md` files and `wtk-implement/SKILL.md` name the persistence auditor dispatched in the same turn as the Verifier and link `persistence.md` (PERSIST-03, AC 37)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_auditor_named_beside_verifier`

**C28** - `wtk-ship/SKILL.md` step 2 names `persistence-audit.md` among the verification inputs a promotion commit can invalidate (PERSIST-03, AC 29, AC 34)
Proof: `python3 tools/test_phase_skills.py -k test_ship_rechecks_persistence_audit`

**C29** - `selftest.py` passes with a report fixture that carries the `**Persistence audit**:` line (PERSIST-03, AC 27)
Proof: `python3 .agents/skills/wtk-lean/scripts/selftest.py`

**C30** - `CHANGELOG.md` states that every Lean verification report now requires the `**Persistence audit**:` line (PERSIST-03, AC 27)
Proof: `python3 tools/test_phase_skills.py -k test_changelog_names_persistence_audit_line`

**C41** - The gate exits 0 on a report whose line reads `n/a - <reason>` with no `persistence-audit.md`, and exits 1 on a bare `n/a` with no reason (PERSIST-03, AC 23, AC 27)
Proof: run gate | test_verification_accepts_persistence_na_with_reason ok

**C42** - The gate accepts `**Round**` 1, 2 and 3 and exits 1 on 0, 4 and a non-integer (PERSIST-03, AC 28)
Proof: run gate | test_persistence_audit_round_bounds ok

**C43** - Every link to `persistence.md` and every link inside it resolves (PERSIST-01, AC 5, AC 7)
Proof: `node --test tests/skills/distribution.test.js`

### S4 - Project commands

**C31** - `project-settings.md` and every existing test that lists the declared settings keys carry `persistence`; `project-settings.md` shows the `persistence` key as `seed`, `query log`, `plan` and `volume` in the example block and a table row whose default is the stack's own test database, fixtures and query log, 10,000 rows per touched table, and `unproven` rows for a missing capability (PERSIST-04, AC 38)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_setting_declared`

**C32** - The `WTK settings` row of `wtk-setup/references/interview.md` lists the `persistence` key (PERSIST-04, AC 39)
Proof: `python3 tools/test_phase_skills.py -k test_setup_lists_persistence_setting`

### S5 - Probes the request names

**C33** - The duplicate probe records the statements of one request or job execution and fails when the same statement with the same parameters is issued more than once (PERSIST-05, AC 40)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_duplicate_probe`

**C34** - The overfetch probe fails separate lookups that one join or one batched statement returns, or a fetched column no caller reads, and names the replacing statement (PERSIST-05, AC 41)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_overfetch_probe`

**C35** - The atomicity probe injects a failure between two writes one criterion treats as a single outcome and fails when any of those writes remains (PERSIST-05, AC 42)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_atomicity_probe`

**C36** - The repeated-use probe executes the path 50 times while rows accumulate, fails `growth` when call 50 issues more queries than call 1 and `unbounded` when call 50 returns more rows with no limit (PERSIST-05, AC 43)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_repeated_use_probe`

**C37** - With no `persistence` setting the auditor creates the disposable database with the project's existing test-database mechanism and migrations, writes seed scripts outside the repository and starts no kind of service the project does not already start (PERSIST-05, AC 44)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_database_without_setting`

### S6 - Project-specific persistence guidance through setup

**C38** - The setup interview reads the database engine, data-access library and test runner from the repository and proposes a project-owned persistence guideline naming five commands: create a disposable test database, seed it, capture issued statements, read a query plan, build an index without blocking writes (PERSIST-06, AC 45)
Proof: `python3 tools/test_phase_skills.py -k test_setup_proposes_persistence_guideline`

**C39** - Setup writes no guideline and no `persistence` setting unless the user adopts the proposal, and on adoption writes the guideline in the project's owning guidance location and its commands under the `persistence` key (PERSIST-06, AC 46, AC 47)
Proof: `python3 tools/test_phase_skills.py -k test_setup_writes_persistence_guideline_only_when_adopted`

**C40** - The `Persistence audit` heading of `persistence.md` directs the auditor to read the project's adopted persistence guideline before probing and to use the setting defaults when none exists (PERSIST-06, AC 48)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_auditor_reads_project_guideline`

**C44** - The `Persistence audit` heading directs the auditor to use the declared `seed`, `query log`, `plan` and `volume` parts of the `persistence` setting when the key is present, each absent part taking its default (PERSIST-04, AC 38)
Proof: `python3 tools/test_phase_skills.py -k test_persistence_auditor_uses_declared_setting`

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| Landing doors (4) | door 1 reference C1 · door 2 audit artifact C11 · door 3 report line C18 · door 4 setting C31 | - |
| `persistence.md` headings (10) | C1, table-driven over all 10 | - |
| catalog entries (32) | C2, table-driven over all 32, each inside its heading | - |
| rules moved from `test-contract.md` (7) | C4, table-driven over all 7 inside `While building` | - |
| `.specs/features/<feature>/persistence-audit.md` row verdicts (3) | `holds` C22 · `fails` C19 · `unproven` C22 | - |
| `fails` categories (11) | names: C11, table-driven over all 11 · probes: `growth` C12, C36 · `plan` C13 · `race` C14 · `duplicate` C33 · `overfetch` C34 · `atomicity` C35 · `unbounded` C36 · named only, no measured probe in the plan, catalog entries by C2: `duration`, `lock`, `migration`, `idempotency` | - |
| audit `Method` values (3) | C11, table-driven over all 3 | - |
| `verification.md` header line `**Persistence audit**:` gate outcomes (11) | exit 0 with audit C22 · exit 0 with `n/a - <reason>` C41 · bare `n/a` C41 · missing line C18 · missing audit C19 · table without `Path` and `Verdict` C19 · `fails` row C19 · stale for a named file C20 · unresolvable audit `HEAD` C20 · round out of 1-3 C42 · audit beside `n/a` C21 | - |
| `**Round**` edges (6) | 1 C42 · 2 C42 · 3 C42 · 0 C42 · 4 C42 · non-integer C42 | - |
| `## wtk-settings` key `persistence` outcomes (3) | declared C44 · absent, defaults C31, C37 · capability missing C15 | - |
| routes, dispatch and trigger recording (2) | Lean C27 · modular C27 | - |
| routes, Verifier line (2) | Lean C17 · modular C17 | - |
| profiles for the required line (3) | C18, table-driven over all 3 | - |
| text naming the auditor (7) | `wtk-lean/SKILL.md` C27 · `build.md` C27 · Lean `verify.md` C27 · modular `verify.md` C27 · `wtk-implement/SKILL.md` C27 · `check_commit.py` OWED C26 · `agent-selection.md` C27 | - |
| Verifier and coordinator trigger agreement (4) | both `fires` C9 · both `n/a` C9 · `n/a` and Verifier finds a path C17 · `fires` and Verifier finds none C17 | - |
| setup guideline commands (5) | C38, table-driven over all 5 | - |
| setup adoption outcomes (2) | adopted C39 · declined C39 | - |

- Claims naming an outcome of an interface: C18 to C22, C26, C41 and C42 run the real scripts and assert their exit codes and messages
- C1 to C17, C23 to C25, C27, C28, C30 to C40 and C44 claim instruction text, proven where the text is owned

## Swept

- validation: C19
- failure modes: C15, C19, C10
- idempotency: n/a - the feature adds documents and a read-only gate; running the gate twice changes nothing
- authorization: C10, C37
- concurrency: C10
- data lifecycle: C10
- dependency failure: C15
- state transitions: C24
- observability: C25
- deploy compatibility: C30
- performance budget: C3, C9, C12, C13, C36

## Out of scope

- The knowledge decision record for Landing doors 2 and 3 - the user consented on 2026-12-19; the coordinator writes it under the wiki procedure at `wtk-ship` promotion, after the Verifier, and it is not a builder obligation
- Everything in the plan's `Out of scope` table
