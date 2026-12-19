# Persistence audit beside the Verifier, and fix rounds that halt on a stall — maintainer decisions

Date: 2026-12-19. Source: the maintainer's planning and build conversation for the Workflow Toolkit
feature `persistence-audit`. The maintainer consented to recording these decisions in the bundle.

## What the maintainer observed

Features that change database access reached delivery with nobody auditing them. Query, index and
transaction problems appeared in use and were fixed in a follow-up. The maintainer asked for a
step after implementation, run only when applicable, where dispatched agents stress the change,
populate a database, simulate long use, read the resulting queries (repeated queries, queries that
could run once, joins) and test transactions.

## Decisions

1. A fresh non-author persistence auditor runs in the same turn as the Verifier when the feature's
   diff changes a data-access path. It writes its own artifact, `persistence-audit.md`, and gives no
   feature verdict.
2. The auditor only finds problems and proposes the literal fix. The implementer always applies the
   fix, and the auditor measures again. The maintainer's words: the auditor is always there to find
   the problem; whoever always implements and applies the correction is the implementer.
3. A row the auditor could not measure (`unproven`) passes the gate and is reported as a limit in
   the verification report and the delivery notes.
4. Long use is covered by a bounded probe: the changed path runs 50 times while rows accumulate.
   Load and soak testing over hours stays out.
5. Without a project setting the auditor may create a disposable database and throwaway seed
   scripts with the project's existing test-database mechanism. It installs nothing.
6. The audit measures repeated statements, lookups that one join or batch replaces, and partial
   state after a failure between two writes, besides query growth, query plan and concurrent writers.
7. Bug fixes that change a query stay outside the audit for now.
8. The toolkit keeps stack-neutral concepts. `wtk-setup` reads the project's stack and proposes a
   project-owned persistence guideline with the concrete commands; it is written only when adopted.
9. Every Lean verification report carries a required `**Persistence audit**:` line. The maintainer
   approved the plan holding this as a one-way door, and asked to continue through the release.

## The fix-round bound

The independent Verifier failed three scoped rounds in a row, each on a different and smaller gap in
the gate's test coverage. The coordinator stopped and asked for a fourth round, because `verify.md`
bounded re-verification to three rounds. The maintainer asked where that limit lived and asked to
remove it: an idle agent waiting for authorization costs more than further rounds that resolve the
problem. The fixed count was replaced by the existing stall rule: keep fixing and re-verifying while
each round closes gaps, and halt after three attempts on the same gap without measurable progress.
The persistence audit's own `**Round**` 1-3 bound and the screens judge's two rounds were left
unchanged in this change.

## Not measured

No figure exists for how often persistence defects escaped before this change, for the cost of an
audit run, or for how many verification rounds features need.
