# Update log

## 2026-12-19

* **Ingestion**: Added [Persistence audit beside the Verifier](/decisions/persistence-audit.md) from the maintainer's decisions on the audit, on who fixes, and on Verifier fix rounds halting on a stall.
* **Lint**: Re-read the sources the persistence audit changed and refreshed `last_modified` in [Artifact ownership](/design/artifact-ownership.md), [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md), [QA at feature close](/decisions/qa-at-feature-close.md), [Deep review cadence](/decisions/deep-review-cadence.md), [Upstream adoption](/decisions/upstream-adoption.md) and [Fix verification](/decisions/fix-verification.md); no claim changed.
* **Lint**: Tightened [Persistence audit beside the Verifier](/decisions/persistence-audit.md) so each claim cites the source that states it: the approved plan, the gate script and the maintainer record.
* **Update**: Recorded in [Persistence audit beside the Verifier](/decisions/persistence-audit.md) that the persistence auditor and the screens judge now halt on the stall rule instead of a count, from the maintainer's decision.
* **Lint**: Re-read `ui-ux.md` for [Design reference fidelity](/design/design-reference-fidelity.md) and the `wtk-discover` skill for [Artifact ownership](/design/artifact-ownership.md) and refreshed `last_modified`; no claim changed.

## 2026-12-16

* **Lint**: Updated [Upstream adoption](/decisions/upstream-adoption.md) after replacing the byte-for-byte `validate_design.py` hash pin with behavioral regression tests to fix verified edge-case bugs; refreshed `last_modified` dates and approval-stop details in [Artifact ownership](/design/artifact-ownership.md) and [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md).

## 2026-12-15

* **Ingestion**: Recorded [Workflow optimization priorities](/decisions/workflow-optimization-priorities.md) and the limits of the 6.7.0 and 7.0.0 comparison.
* **Lint**: Rechecked the 7.0.0 sources for [Artifact ownership](/design/artifact-ownership.md), [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md) and [Fix verification](/decisions/fix-verification.md). Clarified that promotion alone does not authorize cleanup.

## 2026-12-14

* **Ingestion**: Added the maintainer's decision to make agent roles advisory to `raw/` and updated [Fix verification](/decisions/fix-verification.md) and [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md): a routing table still owns the choice, the coordinator chooses per task without one and never asks, and a missing role no longer stops a dispatch.
* **Ingestion**: Added the maintainer's decision that plan approval stops only on a user decision to `raw/` and updated the Approval row of [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md): the presence gate stays, and an agent-written `proceed` is refused beside an open question or a `Landing` door.
* **Lint**: Re-read the changed README and Deep Review orchestration sources and bumped `last_modified` in [Artifact ownership](/design/artifact-ownership.md) and [Upstream adoption](/decisions/upstream-adoption.md); their claims still hold.

## 2026-12-13

* **Ingestion**: Added the maintainer's decision to run Deep Review on every feature until `SHIP` to `raw/` and amended [Deep review cadence](/decisions/deep-review-cadence.md): the 2026-09-10 evening decision is marked superseded, its rationale is kept as the case for the `deep review: on demand` opt-out, and the missing cost measurement is recorded as open.
* **Ingestion**: Added the maintainer-approved Lean 3.4 and spec-driven 5.1 adoption to `raw/` and updated [Upstream adoption](/decisions/upstream-adoption.md): the new pin, four proof-gate changes, `verified_sha` as the Verifier's commit, the refused items, and the observation that upstream defines no agent roles.
* **Lint**: Updated the cadence lines of [QA at feature close](/decisions/qa-at-feature-close.md) and [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md) and both index descriptions. Re-read the changed README, Lean pin, review-rounds, validation and agent-selection sources and bumped `last_modified` in [Artifact ownership](/design/artifact-ownership.md) and [Fix verification](/decisions/fix-verification.md); the latter no longer says Deep Review is not a default stage.

## 2026-11-28

* **Ingestion**: Added the maintainer-approved Lean 3.2, Discover 0.10 and Deep Review adoptions to `raw/` and added [Upstream adoption](/decisions/upstream-adoption.md): Lean keeps the checks and proofs upstream 3.x removed, Discover copies the upstream validator unchanged, and Deep Review ports single pieces.
* **Ingestion**: Updated [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md): `request.md` joins the Lean artifacts, the verify core leaves the running app's data unchanged, answers are never the approval, and AD-035 narrows to the artifacts WTK still uses.
* **Lint**: Re-read the changed README, Lean planning, artifact lifecycle, discovery, validation and agent-selection sources and bumped `last_modified` in [Artifact ownership](/design/artifact-ownership.md) and [Fix verification](/decisions/fix-verification.md); the latter now names the plan-review exception to role-owned models.

## 2026-11-11

* **Ingestion**: Added the maintainer-approved TLC spec-lean 2.2 adoption to `raw/` and updated [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md): the approval receipt is now gated on presence (reversing the 2026-11-06 convention-only decision), fault injection is scoped to `Risk:` checks, and the Lean upstream pin moved to `e74dc8a`.
* **Lint**: Re-read the changed UI/UX contract and README lines and bumped `last_modified` in [Design reference fidelity](/design/design-reference-fidelity.md) and [Artifact ownership](/design/artifact-ownership.md); their claims still hold.

## 2026-11-07

* **Ingestion**: Added the maintainer's role-owned model decision to `raw/` and updated [Fix verification](/decisions/fix-verification.md) and [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md): WTK dispatches by role, risk Verifiers use `verifier-risk`, and model and effort come from the role's agent file.
* **Ingestion**: Added consuming-project Verifier cost and yield evidence to `raw/` and updated [Fix verification](/decisions/fix-verification.md) for the proportional rule: small covered local fixes rely on hosted CI, and remediation gets one Verifier per range.
* **Lint**: Re-read the reworded README and `wtk` SKILL lines and bumped `last_modified` in [Artifact ownership](/design/artifact-ownership.md) and [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md); their claims still hold.

## 2026-11-06

* **Ingestion**: Added the maintainer-approved skill-pack generalization to `raw/`. Updated [Deep review cadence](/decisions/deep-review-cadence.md) for the removed constant route fields and blocking on project-declared invariants, and [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md) for the shared verify core, the Verifier-judged approval convention and the `dx.md` location.
* **Lint**: Re-read sources changed on this branch and bumped `last_modified` in [QA at feature close](/decisions/qa-at-feature-close.md), [Fix verification](/decisions/fix-verification.md), [Design reference fidelity](/design/design-reference-fidelity.md) and [Artifact ownership](/design/artifact-ownership.md); their claims still hold.

## 2026-11-04

* **Ingestion**: Added [Fix verification](/decisions/fix-verification.md) from the maintainer's decisions, and corrected the agent-settings row in [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md).

## 2026-10-21

* **Maintenance**: Updated [Artifact ownership](/design/artifact-ownership.md) after implementing conditional artifact routing and a shared project decision-store rule; the original assessment remains in the immutable conversation source.

* **Ingestion**: Added [Artifact ownership](/design/artifact-ownership.md) from the approved assessment, connecting TLC's artifact creators to WTK's decision-store inconsistency, transient-feature lifecycle, and conditional PRD/RFC/ADR routing. Integration remains proposed.

## 2026-09-23

* **Maintenance**: Removed the retired installer migration and source-only gate cache; updated the [Workflow runtime ownership](/architecture/workflow-runtime-ownership.md) source boundary.

* **Maintenance**: Removed the source checkout's `.specs/` tree and pinned historical decision citations to the last committed ledger revision. Consuming projects still own Lean feature state.

* **Maintenance**: Removed the source checkout's `docs/` tree and repointed [Workflow runtime ownership](/architecture/workflow-runtime-ownership.md) to the public README; consumer projects still own their own QA records.

* **Lint**: Repointed guideline sources to installed skill references and corrected [Deep review cadence](/decisions/deep-review-cadence.md), [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md), [Workflow runtime ownership](/architecture/workflow-runtime-ownership.md), and [Security skill integration](/architecture/security-skill-integration.md) for skills-only, on-demand routing.

## 2026-09-16

* **Ingestion**: Added [Construction constraints](/architecture/construction-constraints.md) from a maintainer-supplied incident, connecting explicit construction requirements to fixed checks, delegation boundaries, scoped evidence and context recovery. The incident remains reported rather than independently verified.

## 2026-09-13

* **Maintenance**: Repointed existing concept sources to the five shared contracts now owned by `wtk/references`; source claims and raw records are unchanged.

* **Ingestion**: Added [Security skill integration](/architecture/security-skill-integration.md) from the maintainer's observation of missing local security skills, connecting phase routing to reproducible consumer delivery and preserving comparative quality as unvalidated.

## 2026-09-12

* **Ingestion**: Added [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md), connecting the replacement identity and upstream pin to its Lean/modular shapes, sequential proof topology, conditional capabilities, configuration names, and transient-artifact boundary.
* **Lint**: Updated [Deep review cadence](/decisions/deep-review-cadence.md) and [QA at feature close](/decisions/qa-at-feature-close.md) to distinguish their 2026-09-10 decisions from Workflow Toolkit's current capability names and full-feature Verifier.
* **Lint**: Repointed [Workflow runtime ownership](/architecture/workflow-runtime-ownership.md) at the current installer engine and corrected the knowledge schema's adopted-workflow pointer.

## 2026-09-10

* **Ingestion**: Added [QA at feature close](/decisions/qa-at-feature-close.md) from the maintainer's delivery-speed decision and PR #98; per-slice QA traced to the initial extraction, never requested.
* **Lint**: Corrected [Deep review cadence](/decisions/deep-review-cadence.md): the evening decision (`cadence = "skip"`, manual `wreview` over several features) reverses the morning's "never batch"; both records kept and distinguished.
* **Ingestion**: Added [Deep review cadence](/decisions/deep-review-cadence.md) from the maintainer's delivery-cost observation and the same-day three-build benchmark.

## 2026-09-09

* **Ingestion**: Added [Interaction efficiency](/design/interaction-efficiency.md), connecting the UI contract's completion-path rule to acceptance-derived tests and QA evidence.
* **Lint**: Updated [Design reference fidelity](/design/design-reference-fidelity.md) after its UI/UX contract source changed.

## 2026-09-08

* **Ingestion**: Added [Workflow runtime ownership](/architecture/workflow-runtime-ownership.md) from the approved consumer-footprint observation, connecting internal packaging, safe retirement and product-owned references.

## 2026-09-07

* **Ingestion**: Added [Design reference fidelity](/design/design-reference-fidelity.md) from the maintainer's approved HTML-export observation, connecting visual authority, component reuse, and scoped validation.
