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
