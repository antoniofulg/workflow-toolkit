# Decisions

The historical `.specs/STATE.md` ledger remains available at the cited Git revision. These pages
hold what its append-only ledger structurally cannot: which requirements a decision constrains,
which invariant it follows from, which alternative it killed.

* [Workflow optimization priorities](workflow-optimization-priorities.md) - Judge Toolkit changes by correct, independent completion before comparing time and token use.
* [Workflow Toolkit contract](workflow-toolkit-contract.md) - Workflow Toolkit replaces the task pipeline with upstream-shaped Lean and modular routes, sequential whole-slice builds, one full-feature Verifier over a shared verify core, and transient feature artifacts.
* [Fix verification](fix-verification.md) - Refactors, fix batches and risk-area changes get a fresh diff-scoped Verifier while a small covered local fix relies on hosted CI, and the coordinator chooses the Verifier's model per task unless a project routing table names it.
* [Deep review cadence](deep-review-cadence.md) - Deep Review runs on every feature until its verdict is `SHIP`, and `wtk-ship` requires that verdict on the delivered head; a project can opt out with the `deep review` setting.
* [QA at feature close](qa-at-feature-close.md) - Qualifying public changes receive one QA cycle over the integrated feature; no slice runs QA, and one independent Verifier proves the complete feature first.
* [Upstream adoption](upstream-adoption.md) - WTK takes from each upstream only what fits its proof contract — Lean keeps the checks and proofs upstream 3.x removed, Discover adapts the 0.10.0 validator locally with behavioral regression tests, and Deep Review ports single pieces of a diverged fork.
* [Persistence audit beside the Verifier](persistence-audit.md) - A feature that changes a data-access path gets a fresh persistence auditor in the Verifier's turn; the auditor only finds and measures, the implementer fixes, and fix rounds of the Verifier, the auditor and the screens judge halt on a stall instead of a count.
