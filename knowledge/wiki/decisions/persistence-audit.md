---
type: Decision
title: Persistence audit beside the Verifier
description: A feature that changes a data-access path gets a fresh persistence auditor in the Verifier's turn; the auditor only finds and measures, the implementer fixes, and Verifier fix rounds halt on a stall instead of a count.
tags: [persistence, verification, audit, fix-rounds]
status: stable
generated: { by: claude/fable-5.2, at: 2026-12-19T18:00:00Z }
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
  - id: settings
    resource: ../../../.agents/skills/wtk/references/project-settings.md
    title: Project settings — the `persistence` key
    last_modified: 2026-12-19
---

# Persistence audit beside the Verifier

## What was wrong

Database behaviour was judged only by the agent that wrote the code. The persistence rules sat with
the builder, and their measured check ran only when the project had adopted one or the change
touched a high-volume path.[^plan] Defects showed up in use and cost a follow-up.[^maintainer] The Verifier could not close this: it judges whether
each check has a proof, and a check nobody wrote about an N+1 contradicts nothing.

## The decision

The alternatives come from the approved plan's `Landing` table and its review.[^plan]

| Question | Decision | Alternative it killed |
| --- | --- | --- |
| Who measures? | A fresh non-author auditor, dispatched by the coordinator in the Verifier's turn when the diff changes a data-access path.[^persistence] | A Verifier step: the Verifier runs read-only and does not dispatch, and the probes need a database runtime. A Deep Review sweep: sweep reviewers cannot execute a probe and do not run on small diffs. |
| Who fixes? | The implementer, always. The auditor proposes the literal fix and measures again.[^maintainer] | An auditor that creates indexes itself, which the first request described. It would make one agent both author and judge. |
| Who decides it applies? | The coordinator alone, from the diff. The Verifier copies the decision into the report and challenges it with one `file:line`.[^lean-verify] | Two independent decisions in the same turn, which can contradict each other with no rule for who wins. |
| What if nothing can be measured? | The row is `unproven`; it passes the gate and is listed in the report and the delivery notes.[^maintainer] | Failing the gate, which would fail every data feature in a project with no local database. |
| Where do stack details live? | In the project: `wtk-setup` proposes a guideline with concrete commands and records the `persistence` setting only when adopted.[^settings] | Vendor or framework names inside the toolkit reference. |

The auditor is a second judge, as the screens judge is; the
[workflow contract](/decisions/workflow-toolkit-contract.md) still has one full-feature Verifier,
and the auditor gives no feature verdict. Unlike the screens judge it reads the code.

## What it constrains

- Every Lean verification report owes a `**Persistence audit**:` line. A report written before this
  change fails the gate until it gains the line; no compatibility path exists.[^lean-verify]
- The audit stays fresh across later commits unless one changes a file it names. The gate compares
  the audited commit with `HEAD` by diff and does not require ancestry, so a rebased or
  squash-merged branch keeps its audit.[^gate][^plan]
- Bounded fixes run no audit. [Fix verification](/decisions/fix-verification.md) still covers
  migrations as a risk area, and a query defect added by a bug fix goes unmeasured.[^maintainer]

## Fix rounds halt on a stall

The feature's own verification failed three scoped rounds, each on a different and smaller gap, and
the coordinator stopped to ask for a fourth because the Verifier's rounds were bounded to three.
The maintainer removed that count: waiting for authorization costs more than a round that closes
a gap.[^maintainer] Verifier fix rounds now follow the stall rule Deep Review already used: continue
while each round closes gaps, halt after three attempts on the same gap without measurable
progress.[^review-rounds] This applies
[workflow optimization priorities](/decisions/workflow-optimization-priorities.md): a required
check is kept, an avoidable interruption is removed.

Two counts remain and are a known inconsistency: the audit's `**Round**` stops at 3 and the screens
judge at 2.[^maintainer]

## Open

No measurement exists of escaped persistence defects, of the cost of an audit run, or of how many
rounds features need.[^maintainer]

[^maintainer]: The observation, decisions 1 to 9, the fix-round section and the "not measured" list.
[^persistence]: The trigger, isolation, probes, verdict vocabulary, fix route and rounds.
[^lean-verify]: The header line, the Verifier's challenge rule and "What fails the feature".
[^review-rounds]: The `## Escalation` section.
[^gate]: `_audit_stale`: stale only when the diff from the audited commit names an audited file.
[^plan]: Problem, `Landing` doors 1 to 4 with rejected alternatives, and criterion 29.
[^settings]: The `persistence` key and its default.
