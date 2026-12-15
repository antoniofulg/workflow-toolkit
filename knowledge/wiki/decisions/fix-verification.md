---
type: Decision
title: Fix verification
description: Refactors, fix batches and risk-area changes get a fresh diff-scoped Verifier while a small covered local fix relies on hosted CI, and the coordinator chooses the Verifier's model per task unless a project routing table names it.
tags: [verification, independence, remediation, execution-settings]
status: stable
generated: { by: claude/opus-5.5, at: 2026-11-07T18:00:00Z }
sources:
  - id: advisory-roles
    resource: ../../raw/2026-12-14-advisory-agent-roles.md
    title: Maintainer decision to make agent roles advisory
    last_modified: 2026-12-14
  - id: proportional-evidence
    resource: ../../raw/2026-11-07-proportional-fix-verification.md
    title: Consuming-project evidence for proportional fix verification
    last_modified: 2026-11-07
  - id: role-models
    resource: ../../raw/2026-11-07-role-owned-models.md
    title: Maintainer decision moving model and effort to agent roles
    last_modified: 2026-11-07
  - id: maintainer-decisions
    resource: ../../raw/2026-11-04-fix-verification-and-execution-settings.md
    title: Maintainer decisions on fix verification and execution settings
    last_modified: 2026-11-04
  - id: validation
    resource: ../../../.agents/skills/wtk/references/validation.md
    title: Gates — Fix verification
    last_modified: 2026-12-14
  - id: review-rounds
    resource: ../../../.agents/skills/wtk/references/review-rounds.md
    title: Review Rounds — filed issues and Minor batches
    last_modified: 2026-12-14
  - id: agent-selection
    resource: ../../../.agents/skills/wtk/references/agent-selection.md
    title: Agent selection — dispatch without asking
    last_modified: 2026-12-15
---

# Fix verification

## What it reversed

The filed-issue path skipped a Verifier because the defect had already been reviewed. That reasoning
conflated two subjects: the review examined the defect, and nobody had examined the fix.[^review-rounds]
Reported failures from a consuming project supplied the evidence, including a fix whose own test
passed 18 focused repeats and then failed in a wider lane.[^maintainer-decisions]

## Where the line sits

| Change | Independent check | Why |
| --- | --- | --- |
| Refactor, batch of fixes, or any change touching security, auth, production/deploy/release, CI/CD, data or migrations | Fresh Verifier over the diff | Verifiers on these changes caught real defects the builder's checks missed[^proportional-evidence][^validation] |
| Small local fix outside those areas, covered by a focused test or hosted CI | Author's focused checks plus hosted CI | Verifiers on such fixes found nothing that CI did not already cover[^proportional-evidence][^validation] |
| Documentation or instruction-only correction | None | There is no behaviour to rerun[^maintainer-decisions] |
| Remediation of a Verifier's findings | One fresh Verifier over the whole remediation range | One Verifier per commit repeated the cost without new findings[^proportional-evidence][^validation] |
| Minor-only batch in a feature run | Fresh Verifier over the batch diff | Without it only the builder's scoped gate closes the batch[^review-rounds] |
| Critical or Major batch in a feature run | Remediation check | That incremental Deep Review already examines the fix[^review-rounds] |

## Trade-offs accepted

- **The 2026-11-04 rule gave every code fix a Verifier.** It answered a fix that passed 18 focused
  repeats and then failed in a wider lane.[^maintainer-decisions] The small-fix exception relies on
  hosted CI for that wider lane; a fix CI does not cover still gets a Verifier.
- **Refactors keep a Verifier regardless of size.** The maintainer chose that wider rule without a
  refactor defect, and the 2026-11-07 proposal kept it.[^maintainer-decisions][^proportional-evidence]
- **Size is the author's call.** A builder classifies its own fix as small; the rule sends an
  unclear class to a Verifier.[^validation]

## Execution settings

A rule that adds a Verifier to many fixes would also add a model question to each. The maintainer
removed the human approval of provider, model and effort instead of adding a timeout or a standing
approval.[^maintainer-decisions] A later decision moved model and effort into agent roles: a
risk-area Verifier was `verifier-risk`, any other `verifier`, and no WTK run picked a model per
task.[^role-models] On 2026-12-14 that became a project's option: a routing table still owns the
choice when a project has one, and without it the coordinator chooses per task, never asks, and
errs upward when unsure. The fixed requirement is a fresh non-author session at the builder's model
and effort or higher.[^advisory-roles][^agent-selection]

This does not touch feature approval: `## Approval` receipts still record the user's decision on
feature shape. [Workflow Toolkit contract](/decisions/workflow-toolkit-contract.md) records the
current settings boundary, and [Deep review cadence](/decisions/deep-review-cadence.md) stays separate
because a Verifier here checks one diff, while Deep Review is a feature stage with its own cadence.

[^proportional-evidence]: Reported Verifier cost and yield, and the proportional rule the maintainer approved.
[^maintainer-decisions]: The original every-fix rule, its reach, and the removal of model approval.
[^role-models]: The 2026-11-07 rule: model and effort from the role's agent file; risk Verifiers used `verifier-risk`.
[^advisory-roles]: Observations, decisions 1 to 5, and what was left undecided.
[^validation]: `## Fix verification` owns the Verifier's scope and exceptions.
[^review-rounds]: Owns the filed-issue flow, Minor-only batches and remediation checks.
[^agent-selection]: `## Dispatch without asking` owns role selection, human overrides and missing roles.
