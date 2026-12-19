# Persistence

**Read when:** a change adds or alters a query, schema or migration, transaction boundary, writing job, or read over a collection

Rules for data access and the audit that measures them. Each catalog entry is a symptom and the
proof that settles it. The catalog names no tool: the project's own commands run the proofs.

## Queries

- **N+1:** one statement per item of a loop or collection. Proof: count statements with 10 and 100 items; the count does not rise per item.
- **Same statement repeated:** one request or job execution issues the same statement with the same parameters more than once. Proof: record the statements of one execution; no repeat.
- **Lookup a join replaces:** separate lookups that one join or one batched statement returns. Proof: name the replacing statement; its count is lower.
- **Unbounded read:** a read with no limit over a table that grows. Proof: run it at 10 and 1,000 rows; the rows returned stay bounded.
- **Columns fetched and not used:** a selected column no caller reads. Proof: every projected column has a reading caller.
- **Filter applied in memory:** rows fetched, then filtered in code. Proof: the predicate sits in the statement; rows returned equal rows used.
- **Function over an indexed column:** a predicate that wraps the column hides its index. Proof: the plan reads the index, or an expression index exists.

## Indexes

- **No index for a new filter, sort or join:** the plan reads the whole table. Proof: with 10,000 rows, the plan uses an index for a predicate matching under 10% of rows.
- **Foreign key without index:** parent deletes and child joins scan the child table. Proof: the plan of each reads an index on the key.
- **Composite column order:** equality first, range or sort last. Proof: the plan uses every column of the index.
- **Tenancy or soft-delete filter missing from the index:** the index serves the filter alone, so rows are rechecked. Proof: the plan with the real predicate uses the index.
- **Index nothing reads:** a new index no changed statement uses taxes every write. Proof: a plan uses it, or drop it.

## Pagination

- **Deep offset:** the cost rises with the page number. Proof: the plan of the last page reads no more rows than the first; page by key instead.
- **Keyset over a non-unique key:** ties skip or repeat rows. Proof: page through seeded ties; each row appears once, with a unique tie-breaker.

## Transactions

- **Partial state after a failure between two writes:** one write remains. Proof: inject a failure between the writes; none remains.
- **Lost update:** read, then write the same row. Proof: two connections, both reading before either writes; no write is lost.
- **Write skew across rows:** two executions read overlapping rows and write different ones, breaking an invariant. Proof: the same interleaving keeps the invariant, by lock or constraint.
- **Check-then-act with no constraint:** check for a row, then insert it. Proof: two executions leave one row; a unique constraint holds it.
- **Isolation level assumed, not read:** the code relies on a guarantee nobody read from configuration. Proof: cite the effective isolation level and the guarantee it gives.

## Transaction duration

- **External call inside a transaction:** a network call holds locks and a connection. Proof: no call between begin and commit.
- **Idle in transaction:** a transaction stays open across a wait. Proof: no wait or user input between begin and commit.
- **Connection pool exhaustion:** concurrent executions hold more connections than the pool offers. Proof: run pool size plus one executions; all finish.
- **External effect committed while the local write rolls back:** a message or call goes out, then the write fails. Proof: inject a rollback after the effect; the effect leaves only after commit.

## Locks

- **Inconsistent lock order:** two paths lock the same rows in opposite order (deadlock). Proof: run both paths together; none deadlocks, or both lock in one order.
- **Lock wait holding a connection:** a waiter pins a connection until the holder ends. Proof: a lock timeout exists and the wait fails within it.

## Migrations

- **Lock or rewrite of a populated table:** the statement blocks or rewrites every row. Proof: run it on 10,000 seeded rows and read its lock and rewrite behavior; use the online form.
- **Index built with a blocking lock:** writes wait during the build. Proof: build with the project's non-blocking command.
- **Default or not-null added to a populated table:** legacy rows violate or rewrite. Proof: seeded legacy rows migrate; add in steps (nullable, backfill, constraint).
- **Column removed while the deployed version reads it:** the old version fails mid-rollout. Proof: the previous version runs against the migrated schema; expand, then contract.
- **Backfill inside the schema transaction:** the lock lasts the whole backfill. Proof: the backfill runs in batches, resumable, outside the schema transaction.

## Async jobs

- **Handler that is not idempotent:** a second delivery repeats the effect. Proof: run the handler twice with one input; one effect remains.
- **Retry that repeats an effect:** a failure after the effect retries it. Proof: fail after the effect, then retry; the effect happens once and exhausted retries reach dead-letter.

## While building

- Select explicit projections; fetch no column nobody reads.
- Allow no unbounded read on a table that grows.
- Prove no N+1 query on a collection.
- Check index coverage for new filter, sort and join predicates.
- Run the query-plan or seeded-volume check locally before verification and record its evidence with the proofs, when the project adopts one or the change touches a high-volume path.
- Prove a migration of populated tables against seeded legacy rows, including rollback or N-1 compatibility.
- Verify async effects, idempotency and dead-letter handling without fixed-time `sleep` waits.

## Persistence audit

A fresh non-author persistence auditor measures the changed data-access paths beside the Verifier.
It finds; the builder fixes.

- **Trigger:** the coordinator decides it from `<feature base>..HEAD`, on the Lean and modular routes and under every profile. It `fires` when the diff holds a data-access path: a changed query, schema or migration, transaction boundary, writing job, read over a collection, or a new caller of existing data access inside a loop. Otherwise the decision is `n/a - <reason>`.
- **Record:** the coordinator writes `fires` with the matching files, or `n/a - <reason>`, in the dispatch record ([context recovery](context-handoff.md#record-dispatch-and-reconcile-ownership)) and passes it in both briefs.
- **Dispatch:** on `fires`, the coordinator sends one fresh non-author auditor in the same turn as the Verifier, under the `verification` stage ([agent selection](agent-selection.md)). On `n/a`, it dispatches none.
- **Isolation:** the auditor writes only `persistence-audit.md` in the feature directory, or `.checks/<feature>.persistence-audit.md` on the modular route, beside the route's verification report, and keeps throwaway scripts outside the repository. It shows the same `git status --porcelain` output before and after its run.
- **Database:** every probe runs against a disposable database that the running app and the Verifier do not use. The auditor records its ownership, arms cleanup before startup and reports residue ([runtime lifecycle](runtime-lifecycle.md)).
- **Project guideline:** read the project's adopted persistence guideline before probing; where none exists, use the defaults of the `persistence` setting.
- **Setting:** where the `persistence` key is present, use its declared `seed`, `query log`, `plan` and `volume` parts; each absent part takes its default ([project settings](project-settings.md)).
- **Rows:** one row per changed data-access path and applicable catalog concern, the path as `file:line`.
- **Method:** `measured` (a probe ran), `plan` (a query plan was read), `static` (code read only).
- **Verdict:** `holds`, `fails - <category>` or `unproven - <missing capability>`. Every `holds` row with `measured` or `plan` gives the command and the observed values: both query counts, the plan line, or the number of concurrent runs.
- **`fails` categories:** `growth`, `plan`, `race`, `duplicate`, `overfetch`, `atomicity`, `unbounded`, `duration`, `lock`, `migration`, `idempotency`.
- **Proposed fix:** each `fails` row names a proposed fix as a literal index definition, query shape, lock or constraint.

```markdown
# <Feature> persistence audit

**HEAD**: <short sha the probes ran at>
**Round**: 1

| Path | Concern | Method | Evidence | Verdict | Proposed fix |
| --- | --- | --- | --- | --- | --- |
| `app/orders.rb:42` | N+1 | measured | `<command>`: 3 queries at 10 items, 3 at 100 | holds | - |
```

- **Growth probe:** where a changed path returns or iterates a collection, count its queries with 10 and with 100 driving items, both within any page or batch cap. One query per added item is `fails - growth`; a count that rises only per batch `holds`, with the batch size recorded.
- **Plan probe:** where a changed path adds or alters a filter, sort or join predicate, read the query plan with 10,000 rows per touched table and refreshed statistics. A whole-table read or a sort with no index for a predicate matching under 10% of rows is `fails - plan`; at 10% or more it `holds`, with the measured selectivity recorded.
- **Contention probe:** where a changed path reads a record then writes it, or checks for a row then inserts it, run two executions on separate connections with both reads forced before either write. A lost write or a duplicate row is `fails - race`. Where the interleaving cannot be forced, run the pair 20 times and record a clean result as `holds - no loss in 20 runs`.
- **Duplicate probe:** within one request or job execution, the auditor records the statements issued; the same statement with the same parameters more than once is `fails - duplicate`.
- **Overfetch probe:** separate lookups that one join or one batched statement returns, or a fetched column no caller reads, is `fails - overfetch`; the row names the replacing statement.
- **Atomicity probe:** where a path performs two or more writes that one criterion treats as a single outcome, the auditor injects a failure between the writes. The row is `fails - atomicity` when any of those writes remains.
- **Repeated-use probe:** where a path writes rows, or reads a table its own use grows, execute it 50 times while rows accumulate. The row is `fails - growth` when call 50 issues more queries than call 1, and `fails - unbounded` when call 50 returns more rows than call 1 with no limit in the statement.
- **No setting:** with no `persistence` setting the auditor creates the disposable database with the project's existing test-database mechanism and migrations, writes seed scripts outside the repository and starts no kind of service the project does not already start.
- **Unproven:** with no way to run a probe (no query log, plan command or second connection, or a store with no query plan), mark the rows `unproven - <missing capability>`, still complete the `static` read of every catalog heading and install nothing.
- **Fix route:** the coordinator routes a `fails` row to the builder through the Verifier's fix route ([verify](../../wtk-lean/references/verify.md#what-fails-the-feature)), `checks.md` unchanged. The builder adds a regression test to the project suite where a test can hold the fix (a query-count assertion, a constraint or concurrency test); the next round's evidence cites that test or the re-measured values.
- **Rounds:** a round after a fix reopens only the `fails` rows and the paths the fix touched, raises `**Round**` by one and writes the new `**HEAD**`. Rounds continue without asking while each closes rows; a `fails` row that stalls returns to the user under [escalation](review-rounds.md#escalation). A commit after a passing gate (Deep Review, QA or ship remediation) that touches a file named in the audit, or adds a data-access path, re-dispatches the auditor for those rows only; it keeps `**Round**` unless a row fails.
