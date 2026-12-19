---
type: Decision
title: Persistence audit beside the Verifier
description: A feature that changes a data-access path gets a fresh persistence auditor in the Verifier's turn; the auditor only finds and measures, the implementer fixes, and fix rounds of the Verifier, the auditor and the screens judge halt on a stall instead of a count.
tags: [persistence, verification, audit, fix-rounds]
status: stable
generated: { by: claude/fable-5.2, at: 2026-12-19T23:00:00Z }
sources:
  - id: maintainer
    resource: ../../raw/2026-12-19-persistence-audit-and-stall-bound.md
    title: Maintainer decisions on the persistence audit and the fix-round bound
    last_modified: 2026-12-19
  - id: persistence
    resource: ../../../.agents/skills/wtk/references/persistence.md
    title: Persistence — catalog, builder rules and audit protocol
    last_modified: 2026-12-19
  - id: lean-verify
    resource: ../../../.agents/skills/wtk-lean/references/verify.md
    title: Lean verify — report line and fix route
    last_modified: 2026-12-19
  - id: review-rounds
    resource: ../../../.agents/skills/wtk/references/review-rounds.md
    title: Review Rounds — escalation
    last_modified: 2026-12-19
  - id: gate
    resource: ../../../.agents/skills/wtk-lean/scripts/validate_verification.py
    title: Verification gate — audit freshness (`_audit_stale`)
    last_modified: 2026-12-19
  - id: plan
    resource: git:f24bb6917b871305969603c958b709350a1b06df:.specs/features/persistence-audit/plan.md
    title: Approved plan — Landing alternatives and criterion 29
    last_modified: 2026-12-19
  - id: judges
    resource: ../../raw/2026-12-19-stall-rule-for-judges.md
    title: Maintainer decision to bound the auditor and the screens judge by the stall rule
    last_modified: 2026-12-19
  - id: ui-ux
    resource: ../../../.agents/skills/wtk/references/ui-ux.md
    title: UI/UX — screens judge, later rounds
    last_modified: 2026-12-19
  - id: settings
    resource: ../../../.agents/skills/wtk/references/project-settings.md
    title: Project settings — the `persistence` key
    last_modified: 2026-12-19
---

# Persistence audit beside the Verifier

## What was wrong

Database behaviour was judged only by the agent that wrote the code. The one persistence rule sat
with the builder and ran a measured check only when the project had adopted one.[^plan] Defects
showed up in use and cost a follow-up.[^maintainer] The Verifier could not close this: it judges
whether each check has a proof, and a check nobody wrote about an N+1 contradicts nothing.[^plan]

## The decision

The alternatives come from the approved plan's `Landing` and `Out of scope` tables and its review
receipt.[^plan]

| Question | Decision | Alternative it killed |
| --- | --- | --- |
| Who measures? | A fresh non-author auditor, dispatched by the coordinator in the Verifier's turn when the diff changes a data-access path.[^persistence] | A Verifier step: the Verifier runs read-only, the coordinator owns dispatch, and the probes need a database runtime. A Deep Review sweep: sweep reviewers are read-only and sweeps are rejected under three cohorts.[^plan] |
| Who fixes? | The implementer, always. The auditor proposes the literal fix and measures again.[^maintainer] | An auditor that applies its own fixes: verification-side agents fix nothing.[^plan] |
| Who decides it applies? | The coordinator alone, from the diff. The Verifier copies the decision into the report and challenges it with one `file:line`.[^lean-verify] | Two decisions made in the same turn, with no resolution when the coordinator and the Verifier disagree.[^plan] |
| What if nothing can be measured? | The row is `unproven`; it passes the gate and is listed in the report and the delivery notes.[^maintainer] | None recorded. |
| Where do stack details live? | In the project: `wtk-setup` proposes a guideline with concrete commands, written only when adopted;[^maintainer] the `persistence` setting holds the commands.[^settings] | Per-stack guideline templates shipped inside the toolkit.[^plan] |

The auditor is a second judge, as the screens judge is; the
[workflow contract](/decisions/workflow-toolkit-contract.md) still has one full-feature Verifier,
and the auditor gives no feature verdict. Unlike the screens judge it reads the code.[^plan]

## What it constrains

- Every Lean verification report owes a `**Persistence audit**:` line.[^lean-verify] A feature
  verified before the upgrade fails the gate until the line is added.[^plan]
- The audit stays fresh across later commits unless one changes a file it names. The gate compares
  the audited commit with `HEAD` by diff and does not require ancestry, so a rebased or
  squash-merged branch keeps its audit as long as the audited commit still resolves.[^gate]
- Bounded fixes run no audit.[^maintainer] The fix-verification Verifier runs no persistence probe,
  so a query defect a bug fix adds goes unmeasured;[^plan] see
  [fix verification](/decisions/fix-verification.md) for what that Verifier does cover.

## Fix rounds halt on a stall

The feature's own verification failed three scoped rounds, each on a different and smaller gap, and
the coordinator stopped to ask for a fourth because the Verifier's rounds were bounded to three.
The maintainer removed that count: waiting for authorization costs more than a round that closes
a gap.[^maintainer] Verifier fix rounds now follow the stall rule Deep Review already used: continue
while each round closes gaps, halt after three attempts on the same gap without measurable
progress.[^review-rounds] It is consistent with
[workflow optimization priorities](/decisions/workflow-optimization-priorities.md), which counts
avoidable interruptions as cost and keeps required checks.

Release 8.0.0 left two counts: the audit stopped at round 3 and the screens judge at round 2.[^maintainer]
The maintainer then removed both, so the auditor and the screens judge follow the same stall
rule,[^judges] stated in each judge's rounds rule.[^persistence][^ui-ux]

## Open

No measurement exists of escaped persistence defects, of the cost of an audit run, or of how many
rounds features need.[^maintainer]

[^maintainer]: The observation, decisions 1 to 9, the fix-round section and the "not measured" list.
[^persistence]: The trigger, isolation, probes, verdict vocabulary, fix route and rounds.
[^lean-verify]: The header line, the Verifier's challenge rule and "What fails the feature".
[^review-rounds]: The `## Escalation` section.
[^gate]: `_audit_stale`: stale when the diff from the audited commit names an audited file, or when the audited commit does not resolve to a commit git can diff against `HEAD`.
[^plan]: Problem, Flow, Impact, `Landing` doors 1 to 4 with rejected alternatives, `Out of scope`, criterion 29 and the plan review receipt (B-002, N-001).
[^judges]: The decision to remove both counts and its reason.
[^ui-ux]: The screens judge's `Later rounds` rule.
[^settings]: The `persistence` key and its default.
