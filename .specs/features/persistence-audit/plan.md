# Persistence audit

## Problem

A feature that changes queries, schema, transactions or jobs reaches delivery with its database
behaviour judged only by the agent that wrote it. The builder owns the one persistence rule the
toolkit has (`test-contract.md`, "Persistence queries, migrations and local stress proofs"), and
that rule runs a measured check only "when the project adopts" one. No fresh agent measures query
growth, reads a query plan or runs two writers at once. The independent Verifier judges whether
each check has a proof; a check nobody wrote about an N+1 or a lost update contradicts nothing.
The maintainer pays: the problem appears in use, then costs a follow-up optimization. The request
gives no figure for how often.

When this ships, a feature whose diff changes a data-access path gets an independent, measured
database audit in the same turn as its Verifier, and cannot pass verification with an open
`fails` row. A feature that touches no data-access path pays one recorded line.

## Flow

This reuses the Verifier's existing dispatch turn, gate (`validate_verification.py`) and fix route,
instead of adding a stage. The screens judge is the precedent for a second artifact read by that
gate; unlike it, the auditor reads the code.

```mermaid
flowchart TD
    B["Builder closes last commit; wtk-lean build.md / wtk-implement SKILL.md (exists)"] --> C["Coordinator decides the trigger from the diff with persistence.md (door 1) and records it in the dispatch record; context-handoff.md (exists)"]
    C -->|n/a| V["Verifier; wtk-lean verify.md / wtk-implement verify.md (exists)"]
    C -->|fires| A["Persistence auditor, fresh non-author, same turn (door 2)"]
    C -->|fires| V
    A --> R["persistence-audit.md (door 2)"]
    V --> L["verification.md line `Persistence audit`, copied from the coordinator's decision (door 3)"]
    R --> G["validate_verification.py (exists)"]
    L --> G
    G -->|fails row| F["Builder fix route; verify.md 'What fails the feature' (exists)"]
    F --> A
    G -->|exit 0| D["Deep Review; review-rounds.md (exists)"]
    D -->|remediation commit touches an audited file| A
```

1. Builder, while building: applies the builder-side rules now homed in `persistence.md` (door 1),
   moved from `test-contract.md` (exists).
2. Coordinator, after the last commit: the single owner of the trigger. It decides from the
   feature's diff range using the trigger list in `persistence.md` (door 1), records the decision
   and the matching files in the dispatch record, and passes the decision in both briefs.
3. Auditor: dispatched under the existing `verification` stage selection in `agent-selection.md`
   (exists). It reads `persistence.md` and the project's `persistence` setting (door 4) from
   `project-settings.md` (exists) and runs growth, plan and contention probes in the feature
   checkout against a disposable database owned under `runtime-lifecycle.md` (exists). It writes
   only `persistence-audit.md`.
4. Verifier: copies the coordinator's decision into the `Persistence audit` line and never reads
   the audit file. It challenges the decision from the diff and records a disagreement as a
   finding with one `file:line`.
5. `validate_verification.py` (exists): refuses a missing line, a missing or stale audit, or a
   `fails` row.
6. A `fails` row goes to the builder through the existing fix route; the auditor re-measures the
   reopened rows and the Verifier re-verifies scoped to the fix's diff, as it does today.
7. Project side: `wtk-setup` (exists) detects the stack and proposes a project-owned persistence
   guideline with the concrete commands; the auditor reads the adopted guideline before probing.
8. out: a clean gate hands the feature to Deep Review (exists). A later remediation commit that
   touches a file named in the audit sends only those rows back to the auditor. `wtk-ship`
   (exists) runs the same gate on the delivered head and lists `unproven` rows in its notes.

## Impact

| Front | What changes |
| --- | --- |
| domain | new term: `persistence auditor` - the fresh non-author agent that measures a feature's changed data-access paths; lives in `wtk/references/persistence.md` |
| domain | new term: `data-access path` - a diff line that issues or can issue a database statement, directly or through a helper: a changed query, schema or migration, transaction boundary, writing job, read over a collection, or a new caller of existing data access inside a loop; the audit's trigger and row unit |
| domain | existing term: `Persistence queries, migrations and local stress proofs` (section of `test-contract.md`) is removed; its rules move to `persistence.md`. No file links its anchor today; `wtk-lean/references/plan.md:215` and `wtk-setup/references/interview.md:19,21,34` name the concept in prose and gain a link |
| consumers | every Lean `verification.md` written after the upgrade owes one new header line; a feature verified before the upgrade fails `validate_verification.py` until the line is added. `CHANGELOG.md` states it |
| consumers | text that names who is dispatched after the last commit: `wtk-lean/SKILL.md` core contract 4, `wtk-lean/references/build.md` (OWED line), `wtk-lean/references/verify.md`, `wtk-implement/references/verify.md`, the `OWED` message in `wtk-lean/scripts/check_commit.py`, the `verification` row of `wtk/references/agent-selection.md` |
| consumers | `wtk-ship/SKILL.md` step 2 (verification inputs invalidated by promotion commits) and its delivery notes (`unproven` rows) |
| consumers | fixtures and tests that hold a verification report: `wtk-lean/scripts/fixtures/verification.md`, `wtk-lean/scripts/selftest.py`, `tools/test_tlc_validators.py`, ownership assertions in `tools/test_phase_skills.py` |
| consumers | the modular route (`wtk-implement`) has no verification validator; its `verify.md` carries the same line and dispatch as prose |
| distribution | one new shipped reference; `AGENTS.md` Load table and `wtk/SKILL.md` routing table each gain one row; `tests/skills/distribution.test.js` link checks cover it |
| context budget | one new reference under 160 lines; it replaces the 10-line `test-contract.md` section and the rule restatements in `wtk-lean/references/plan.md:215` and `wtk-setup/references/interview.md:19,21,34`; no root file grows beyond one table row |
| execution cost | no agent when the trigger does not fire. One auditor run on a triggered feature. Each `fails` row adds one auditor run plus the scoped Verifier round the fix route already costs |
| accepted decision | [Workflow Toolkit contract](../../../knowledge/wiki/decisions/workflow-toolkit-contract.md) keeps "one full-feature independent Verifier": the auditor is a second judge beside it, as the screens judge is, and gives no feature verdict |
| consumers | `wtk-setup/references/interview.md` gains stack detection and a guideline proposal for the Database and lifecycle area; the toolkit itself still names no vendor |
| stored data | nothing to migrate |

## Relations

None - no stored-data shape change

## Surface

| Interface | In | Out | Outcomes |
| --- | --- | --- | --- |
| `.specs/features/<feature>/persistence-audit.md` (new feature artifact) | `<feature base>..HEAD`, `persistence.md`, project `persistence` setting | `**HEAD**`, `**Round**`, one row per data-access path and catalog concern | row verdict `holds`, `fails - <category>` (eleven categories, Landing door 2), `unproven - <missing capability>` |
| `verification.md` header line `**Persistence audit**:` | the coordinator's recorded trigger decision | `persistence-audit.md` or `n/a - <reason>` | gate exit `0`, exit `1` (missing line, missing audit, audit stale for a file it names, round above 3, `fails` row, audit present beside `n/a`) |
| `## wtk-settings` key `persistence` | project commands | seed command, query-log method, plan command, row volume | declared, absent (defaults), probe capability missing (`unproven` rows) |

## Landing

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| 1. A shared reference as the one home for persistence rules and the audit trigger | `.agents/skills/wtk/references/persistence.md`, first line `**Read when:** a change adds or alters a query, schema or migration, transaction boundary, writing job, or read over a collection`, headings `Queries`, `Indexes`, `Pagination`, `Transactions`, `Transaction duration`, `Locks`, `Migrations`, `Async jobs`, `While building`, `Persistence audit` | Extending the `test-contract.md` section: that file is 210 lines against a 120-line target, and the audit protocol is not a test rule. A new skill `wtk-persistence-audit`: a user-invocable skill adds a routing surface for a step the coordinator dispatches itself |
| 2. A second judge with its own artifact beside the Verifier | `persistence-audit.md` with `**HEAD**: <sha>`, `**Round**: <1-3>` and the table `Path \| Concern \| Method \| Evidence \| Verdict \| Proposed fix`; `Method` is `measured`, `plan` or `static`; `fails` categories `growth`, `plan`, `race`, `duplicate`, `overfetch`, `atomicity`, `unbounded`, `duration`, `lock`, `migration`, `idempotency` | A Verifier step writing a `## Persistence` section: one context then carries assertion review, fault injection and database runs, and the author of the verdict also runs the probes. A `persistence` Deep Review sweep: sweep reviewers are read-only and `build_jobs.py` rejects sweeps under three cohorts, so it cannot execute a probe and never runs on a small diff |
| 3. A required applicability line on every Lean verification report | `**Persistence audit**: persistence-audit.md` or `**Persistence audit**: n/a - <reason>` | A `Persistence:` line in `checks.md`: it is declared before the build discovers its queries, and the author declares it. Gating only when the file exists: a forgotten audit and an unneeded one produce the same report |
| 4. One optional project setting | `- persistence: seed \`<command>\`; query log \`<method>\`; plan \`<command>\`; volume <rows per table>` | A separate configuration file: `project-settings.md` fixes one Markdown section with no parser. Four separate keys: one concern, and absent parts already default independently |

- Nothing else in this change is hard to reverse

## Criteria

Prose contracts are proven by ownership assertions in `tools/test_phase_skills.py`, the precedent
set by `test_screens_judge_inputs_exclude_code`; gate behaviour by `tools/test_tlc_validators.py`.

### S1: One home for persistence rules (P1)

A builder, auditor or reviewer finds every persistence rule and its proof in one reference.

**Acceptance Criteria**

1. The toolkit SHALL ship `.agents/skills/wtk/references/persistence.md` whose first content line is the `**Read when:**` trigger in Landing door 1 and which carries the ten headings named there.
2. The reference SHALL state each catalog entry as a symptom and the proof that settles it, SHALL name no framework, ORM or vendor tool as a requirement, and SHALL carry at least the entries in the table below.
3. The reference SHALL be under 160 lines.
4. WHEN `persistence.md` ships THEN `test-contract.md` SHALL contain no `Persistence queries, migrations and local stress proofs` section, and every rule that section held SHALL appear under `While building` in `persistence.md`.
5. The `AGENTS.md` Load table and the `wtk/SKILL.md` routing table SHALL each carry exactly one row that dispatches to `persistence.md` for a change to a query, schema, transaction or job.
6. The `migrations` sweep row in `wtk-deep-review/references/orchestration.md` and its lens in `build_jobs.py` SHALL name the `Migrations` heading of `persistence.md` as rubric.
7. The Performance budget row of `wtk-lean/references/plan.md` and the Database and lifecycle row of `wtk-setup/references/interview.md` SHALL link `persistence.md` instead of restating its rules.

| Heading | Entries the reference carries at least |
| --- | --- |
| Queries | per-item query in a loop (N+1); same statement repeated in one request; lookup that one join or batch replaces; unbounded read; columns fetched and not used; filter applied in memory; function over an indexed column |
| Indexes | no index for a new filter, sort or join; foreign key without index; composite column order (equality first, range or sort last); tenancy or soft-delete filter missing from the index; index nothing reads |
| Pagination | deep offset; keyset over a non-unique key |
| Transactions | partial state after a failure between two writes; lost update; write skew across rows; check-then-act with no constraint; isolation level assumed, not read |
| Transaction duration | external call inside a transaction; idle in transaction; connection pool exhaustion; external effect committed while the local write rolls back |
| Locks | inconsistent lock order (deadlock); lock wait holding a connection |
| Migrations | lock or rewrite of a populated table; index built with a blocking lock; default or not-null added to a populated table; column removed while the deployed version reads it; backfill inside the schema transaction |
| Async jobs | handler that is not idempotent; retry that repeats an effect |

**Independent test:** `python3 tools/test_phase_skills.py` asserts the first line, the ten headings, each table entry's key term, the line count, the absent `test-contract.md` section and the routing rows; `node --test tests/skills/distribution.test.js` resolves every link.

### S2: A measured audit beside the Verifier (P1)

A feature that changes a data-access path is measured by an agent that did not write it.

**Acceptance Criteria**

8. WHEN the last commit of a feature lands THEN the coordinator SHALL decide the trigger from `<feature base>..HEAD` against the trigger list in `persistence.md`, and SHALL record `fires` with the matching files or `n/a - <reason>` in the dispatch record, on the Lean and the modular route and under every profile.
9. WHEN the recorded decision is `fires` THEN the coordinator SHALL dispatch one fresh non-author persistence auditor in the same turn as the Verifier, under the `verification` stage selection.
10. IF the recorded decision is `n/a` THEN the coordinator SHALL dispatch no auditor.
11. The auditor SHALL write only `persistence-audit.md` in the feature directory, SHALL keep throwaway scripts outside the repository, and SHALL show the same `git status --porcelain` output before and after its run.
12. The auditor SHALL run every probe against a disposable database that the running app and the Verifier do not use, and SHALL record its ownership, arm its cleanup before startup and report residue as `runtime-lifecycle.md` requires.
13. The audit SHALL carry one row per changed data-access path and applicable catalog concern, each with a `file:line` path, a `Method` of `measured`, `plan` or `static`, and one verdict of `holds`, `fails - <category>` or `unproven - <missing capability>`.
14. The audit SHALL give, on every `holds` row with `Method` `measured` or `plan`, the command and the observed values: both query counts, the plan line, or the number of concurrent runs.
15. WHEN a changed path returns or iterates a collection THEN the auditor SHALL count the queries it issues with 10 and with 100 driving items, both within any page or batch cap, and SHALL mark the row `fails - growth` when the count rises by at least one query per added item.
16. IF the query count rises only with the number of batches THEN the auditor SHALL mark the row `holds` and record the batch size.
17. WHEN a changed path adds or alters a filter, sort or join predicate THEN the auditor SHALL read the database's query plan with 10,000 rows per touched table and refreshed statistics, and SHALL mark the row `fails - plan` when the plan reads the whole table or sorts without an index for a predicate that matches under 10% of the rows.
18. IF the predicate matches 10% of the rows or more THEN the auditor SHALL mark the row `holds` and record the measured selectivity.
19. WHEN a changed path reads a record and then writes it, or checks for a row and then inserts it THEN the auditor SHALL run two executions on separate connections with a forced interleaving in which both read before either writes, and SHALL mark the row `fails - race` when a write is lost or a duplicate row exists afterwards.
20. IF the interleaving cannot be forced THEN the auditor SHALL run the pair 20 times and SHALL record a clean result as `holds - no loss in 20 runs`.
21. IF the project offers no way to run a probe (no query log, no plan command, no second connection, a store with no query plan) THEN the auditor SHALL mark the affected rows `unproven - <missing capability>`, SHALL still complete the `static` read of every catalog heading, and SHALL install nothing.
22. The audit SHALL name, on each `fails` row, a proposed fix as a literal index definition, query shape, lock or constraint.

**Independent test:** `python3 tools/test_phase_skills.py` asserts each rule above is owned by the `Persistence audit` heading of `persistence.md` and that both `verify.md` files and `wtk-lean/SKILL.md` core contract 4 link it.

### S3: The gate and the fix route (P1)

Verification cannot pass with an open audit failure or a silently skipped audit.

**Acceptance Criteria**

23. The Verifier SHALL copy the coordinator's recorded decision into the report header as `**Persistence audit**: persistence-audit.md` or `**Persistence audit**: n/a - <reason>`, and SHALL not read `persistence-audit.md`.
24. IF the Verifier finds a data-access path in the diff while the decision reads `n/a` THEN the Verifier SHALL record a FAIL finding that cites one `file:line`.
25. WHEN that finding is the only failure THEN the coordinator SHALL dispatch the auditor and re-verify scoped to that finding, under the existing "Re-verifying after a fix" rule.
26. IF the Verifier finds no data-access path while the decision reads `fires` THEN the Verifier SHALL record a note, and the audit SHALL stand.
27. The `validate_verification.py` gate SHALL exit 1 on a report with no `**Persistence audit**:` line, under every profile.
28. WHEN the line names `persistence-audit.md` THEN the gate SHALL exit 1 on a missing file, a `**Round**` above 3, a table without `Path` and `Verdict` columns, or any `fails` row.
29. WHEN the audit's `**HEAD**` is not the current `HEAD` THEN the gate SHALL exit 1 only if `git diff --name-only <audited HEAD>..HEAD` names a file that appears in the audit's `Path` column.
30. IF `persistence-audit.md` exists and the line reads `n/a` THEN the gate SHALL exit 1.
31. WHEN the audit holds a `fails` row THEN the coordinator SHALL route it to the builder through the Verifier's existing fix route, and `checks.md` SHALL stay unchanged.
32. WHEN the builder fixes a `fails` row THEN the builder SHALL add a regression test in the project suite where a test can hold the fix (a query-count assertion, a constraint or concurrency test), and the auditor's next round SHALL cite that test or the re-measured values in the row's evidence.
33. WHEN the auditor runs after a fix for a `fails` row THEN it SHALL reopen only the `fails` rows and the paths the fix touched, SHALL raise `**Round**` by one and SHALL write the new `**HEAD**`.
34. WHEN a commit made after a passing gate (Deep Review, QA or ship remediation) touches a file named in the audit or adds a data-access path THEN the coordinator SHALL re-dispatch the auditor for those rows only, and the auditor SHALL keep the current `**Round**` unless a row fails.
35. IF a `fails` row remains at round 3 THEN the coordinator SHALL stop remediation and return the row to the user.
36. The gate SHALL accept `unproven` rows; the Verifier SHALL list the count in its report as a limit, and `wtk-ship` SHALL list each `unproven` row in its delivery notes.
37. The `OWED` line of `check_commit.py` SHALL name the persistence auditor "when the diff changes a data-access path", and `wtk-lean/SKILL.md` core contract 4, `wtk-lean/references/build.md` and the `verification` row of `agent-selection.md` SHALL name the auditor beside the Verifier.

**Independent test:** `python3 tools/test_tlc_validators.py` runs the gate against fixtures for each rejection in criteria 27-30, the tolerated later commit in 29 and one passing audit; `python3 .agents/skills/wtk-lean/scripts/selftest.py` passes with the updated report fixture.

### S4: Project commands (P2)

A project tells the auditor how to seed, capture queries and read a plan.

**Acceptance Criteria**

38. The `project-settings.md` reference SHALL define the optional `persistence` key with the literal shape in Landing door 4 and the default "the stack's own test database, fixtures and query log; 10,000 rows per touched table; a probe with no available capability yields `unproven` rows".
39. The `WTK settings` row of `wtk-setup/references/interview.md` SHALL list the `persistence` key.

**Independent test:** `python3 tools/test_wtk_lifecycle.py` and `python3 tools/test_phase_skills.py`, the two Python tests that read `project-settings.md` today, find the key in both files.

### S5: Probes the request names (P1)

Repeated queries, replaceable lookups, partial writes and accumulated use are measured, not only catalogued.

**Acceptance Criteria**

40. WHEN a changed path runs inside one request or one job execution THEN the auditor SHALL record the statements it issues and SHALL mark the row `fails - duplicate` when the same statement with the same parameters is issued more than once.
41. WHEN a changed path issues separate lookups that one join or one batched statement returns, or fetches a column no caller reads THEN the auditor SHALL mark the row `fails - overfetch` and SHALL name the replacing statement.
42. WHEN a changed path performs two or more writes that one criterion treats as a single outcome THEN the auditor SHALL inject a failure between the writes and SHALL mark the row `fails - atomicity` when any of those writes remains afterwards.
43. WHEN a changed path writes rows, or reads a table that its own use grows THEN the auditor SHALL execute the path 50 times while rows accumulate, SHALL mark the row `fails - growth` when call 50 issues more queries than call 1, and SHALL mark it `fails - unbounded` when call 50 returns more rows than call 1 with no limit in the statement.
44. WHERE the project declares no `persistence` setting the auditor SHALL create the disposable database with the project's existing test-database mechanism and migrations, SHALL write its seed scripts outside the repository and SHALL start no kind of service the project does not already start.

**Independent test:** `python3 tools/test_phase_skills.py` asserts the `Persistence audit` heading owns the four probes with their literal values (`same parameters`, `50 times`, `failure between the writes`) and the no-setting rule.

### S6: Project-specific persistence guidance through setup (P2)

The toolkit keeps concepts; each project holds the concrete commands for its own stack.

**Acceptance Criteria**

45. WHEN the `wtk-setup` interview covers the Database and lifecycle area THEN it SHALL read the database engine, data-access library and test runner from the repository and SHALL propose a project-owned persistence guideline naming the project's concrete commands for five things: creating a disposable test database, seeding it, capturing issued statements, reading a query plan, and building an index without blocking writes.
46. IF the user does not adopt the proposal THEN `wtk-setup` SHALL write no guideline and no `persistence` setting.
47. WHEN the user adopts the proposal THEN `wtk-setup` SHALL write the guideline in the project's owning guidance location and SHALL record its commands under the `persistence` key.
48. The `Persistence audit` heading of `persistence.md` SHALL direct the auditor to read the project's adopted persistence guideline before probing, and to use the defaults in criterion 38 when none exists.

**Independent test:** `python3 tools/test_phase_skills.py` asserts the interview owns the detection, the five named commands and the adopt-before-write rule, and that `persistence.md` links the project guideline rule.

## Traceability

| ID | Slice | Criteria | Status |
| --- | --- | --- | --- |
| PERSIST-01 | S1 | 1, 2, 3, 4, 5, 6, 7 | Pending |
| PERSIST-02 | S2 | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 | Pending |
| PERSIST-03 | S3 | 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37 | Pending |
| PERSIST-04 | S4 | 38, 39 | Pending |
| PERSIST-05 | S5 | 40, 41, 42, 43, 44 | Pending |
| PERSIST-06 | S6 | 45, 46, 47, 48 | Pending |

## Out of scope

| Excluded | Why |
| --- | --- |
| Load and soak testing (sustained traffic, hours of simulated use) | Needs an environment and time budget no local run settles. The request's stress test and "simulate long use" are reduced here to seeded volume (criteria 15, 17), the two-writer probe (criterion 19) and the bounded 50-call repeated-use probe (criterion 43); the user accepted this reduction |
| An on-demand whole-codebase persistence audit | The request is a step after implementation; a standalone audit needs its own scope and report rules |
| Auditing bounded maintenance and filed-issue fixes | Those run no feature Verifier. The fix-verification Verifier runs no persistence probe, so a query defect a bug fix adds goes unmeasured; the user accepted that for now |
| The auditor applying its own fixes | Verification-side agents fix nothing; criteria 22 and 31 hand the literal fix to the builder. The user confirmed: the auditor finds, the implementer applies |
| Production telemetry (slow-query logs, unused-index statistics) | The toolkit never reads production; needs deploy authority it does not have |
| Per-stack guideline templates shipped inside the toolkit | Setup derives the guideline from the project's own repository; the toolkit prescribes no framework or provider |
| Installing or mandating detection tools | Project guidelines own tool choice; the catalog names proofs, not vendors |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Which profiles and routes run the audit | Every profile; Lean and modular | The trigger is the diff, not the proof floor; the project rule migrates all consumers together | y - user delegated to the recommendations, 2026-12-19 |
| Recording doors 2 and 3 in `knowledge/wiki/decisions/` | Written after approval, under the wiki procedure | `knowledge/` writes require consent | y - user consented, 2026-12-19 |

User answers of 2026-12-19, now criteria: the auditor finds and the implementer applies (22, 31, 32);
`unproven` passes with a recorded limit (21, 36); bounded repeated-use probe (43); disposable
database without a setting (44); categories `duplicate`, `overfetch`, `atomicity` (40-42);
bounded fixes stay out (Out of scope); stack-specific guidance through setup (45-48).

**Open questions:** none - all resolved or logged above.

## Observable

| Surface | Decision | Landing |
| --- | --- | --- |
| document `persistence.md` | structure | AC 1 |
| document `persistence.md` | tone and depth | AC 2, AC 3 |
| document `persistence.md` | what the reader does next | AC 4 - `While building` for the builder; AC 13 for the auditor |
| document `persistence-audit.md` | structure | AC 13, AC 14 |
| document `persistence-audit.md` | what the reader does next | AC 22, AC 31 |
| collection of audit rows | grouping criterion and ordering | AC 13 - one row per path and concern |
| collection of audit rows | duplicates and the exception that does not fit | AC 21 - `unproven`; AC 33 - later rounds reopen rows instead of adding duplicates |
| command `validate_verification.py` | output and exit codes | AC 27, AC 28, AC 29, AC 30 |
| command `validate_verification.py` | flags and defaults | existing - no flag added; feature name argument unchanged |
| command `validate_verification.py` | what it prints when it fails halfway | existing - exit 2 "gated nothing" when the feature or report cannot be resolved |
| command `check_commit.py` | output | AC 37 |
| setting `persistence` | every part and its default | AC 38, AC 44 |
| document project persistence guideline | structure and what the reader does next | AC 45, AC 48 |
| document project persistence guideline | what happens when the user declines | AC 46 |
| all surfaces | screens, APIs, rate limits | n/a - the toolkit ships documents and local scripts only |

## Sources

- `request.md` - the maintainer's request: an applicable-only step after implementation that stress-tests, checks transactions and optimizes database access
- `.agents/skills/wtk/references/ui-ux.md#screens-judge-ui` - the precedent for a second judge dispatched beside the Verifier and gated by `validate_verification.py`
- [Workflow Toolkit contract](../../../knowledge/wiki/decisions/workflow-toolkit-contract.md) - accepted decision: one full-feature independent Verifier, no compatibility layers
- Catalog research, practitioner sources and primary papers, none binding a vendor: GitLab QueryRecorder (control count against a larger count), Berenson et al. "A Critique of ANSI SQL Isolation Levels" (lost update, write skew), strong_migrations (unsafe operations on populated tables), incident.io and Percona on index choice and index cost

## Plan review

- Reviewer: two fresh non-author `general-purpose` sessions, lenses `architecture` and `criteria` (criteria review assigned to `criteria`); model inherited
- Round: 1
- Outcome: 17 applied, 3 declined, 0 for the user

| Finding | Reviewer | Disposition | Changed |
| --- | --- | --- | --- |
| B-001 - Exact-HEAD audit freshness deadlocks against remediation, merges and ship | architecture | applied | Flow, Impact, Surface, Criteria 29, 33, 34, 35 |
| B-002 - The trigger is not decidable, and the coordinator/Verifier split has no resolution | architecture | applied | Flow, Surface, Criteria 8, 9, 10, 23, 24, 25, 26, 30 |
| B-003 - The three probes produce false verdicts under their stated rules | architecture | applied | Criteria 14 to 21, 38 |
| B-004 - Scratch worktree and disposable database contradict "install nothing" and the lifecycle rules | architecture | applied | Flow, Criteria 11, 12; Assumptions and open question 4 |
| B-005 - The fix route contradicts "approved checks are fixed" and re-opens verification | architecture | applied | Flow, Impact, Criteria 31, 32 |
| B-006 - Impact misses consumers that dispatch or gate the screens-judge pattern | architecture | applied | Impact, Criteria 36, 37 |
| N-001 - Door 2 rejects the Verifier-step alternative on weak ground | architecture | declined - the Verifier runs read-only and the coordinator owns dispatch (core contract 4); the probes need a database runtime; a single trigger owner (B-002) and path-based freshness (B-001) remove the costs the nit names | - |
| N-002 - Door 2 shape omits the audited path set and the `verification.md` link | architecture | declined - the `Path` column is the audited path set and criterion 29 reads it; the knowledge consent stays open question 6 | - |
| N-003 - Open questions 1 and 2 are marked blocking while the plan encodes the defaults | architecture | applied - user answered 2026-12-19 | Assumptions, Criteria 21, 22, 31, 36 |
| B-001 - "Simulate long use" and stress test are excluded as settled scope | criteria | applied - user answered 2026-12-19 | Criteria 43, Out of scope |
| B-002 - Request-named checks have no criterion or `fails` category | criteria | applied - user answered 2026-12-19 | Landing door 2, Criteria 2 table, 40, 41, 42 |
| B-003 - AC 12, 13 and 14 are not settled by one run and have no concrete values | criteria | applied | Criteria 15 to 20, 38 |
| B-004 - "Create and populate a database" is delegated to a project capability the audit cannot supply | criteria | applied - user answered 2026-12-19 | Criteria 44, 45 to 48 |
| B-005 - User-owned decisions embedded as criteria while still open and contradicting the request | criteria | applied - user answered 2026-12-19 | Assumptions, Out of scope |
| B-006 - Proofs named do not exist in the repository's real test setup, and required consumers are omitted | criteria | applied | Impact, Criteria intro and Independent test lines, Criteria 37 |
| N-001 - Web research the request asked for is not recorded | criteria | applied | Criteria 2 table, Sources |
| N-002 - Trigger definition can miss an indirect N+1 | criteria | applied | Impact |
| N-003 - `n/a` plus an existing audit file has no resolution path | criteria | applied | Criteria 23, 26, 30 |
| N-004 - Context-budget statements need correcting | criteria | applied | Impact, Criteria 3 |
| N-005 - Exclusion of bounded maintenance and filed fixes conflicts with the fix-verification line | criteria | declined - user decision 2026-12-19: bounded fixes stay out for now | Out of scope |

## Approval

- Decision: "Aprovado chefe"
- Source: user message in the planning conversation, in reply to the final presented plan (48 criteria, plan review 17 applied / 3 declined / 0 for the user)
- Date: 2026-12-19
- Reviewed revision: plan.md sha256 06cfab84c45d (content before this receipt), base commit 4c47d000
- Scope: local build of slices S1-S6, the knowledge decision record, local commits on a feature branch, Verifier and Deep Review; no push, pull request, release or deploy
