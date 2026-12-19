---
type: Decision
title: Deep review cadence
description: Deep Review runs on every feature until its verdict is `SHIP`, and `wtk-ship` requires that verdict on the delivered head; a project can opt out with the `deep review` setting.
tags: [deep-review, cadence, cost, delivery-speed, ship-gate]
status: stable
generated: { by: claude/opus-5.5, at: 2026-11-06T12:00:00Z }
sources:
  - id: until-ship
    resource: ../../raw/2026-12-13-deep-review-until-ship.md
    title: Maintainer decision to run Deep Review on every feature until SHIP
    last_modified: 2026-12-14
  - id: delivery-cost
    resource: ../../raw/2026-09-10-deep-review-delivery-cost.md
    title: Maintainer observation and same-day benchmark (morning)
    last_modified: 2026-09-10
  - id: skip-review
    resource: ../../raw/2026-09-10-feature-close-qa-and-skip-review.md
    title: Maintainer decision on delivery speed and PR #98 (evening)
    last_modified: 2026-09-10
  - id: review-rounds
    resource: ../../../.agents/skills/wtk/references/review-rounds.md
    title: Review Rounds — stages, remediation check, finding shape
    last_modified: 2026-12-19
  - id: taxonomy
    resource: ../../../.agents/skills/wtk-deep-review/references/taxonomy.md
    title: Review Taxonomy — severity and volume
    last_modified: 2026-11-06
  - id: generalization
    resource: ../../raw/2026-11-06-skill-pack-generalization.md
    title: Maintainer-approved skill-pack generalization
    last_modified: 2026-11-06
  - id: state-ad-031
    resource: git:8ef07ba74cb1eb3c80e0d1678911d86bad9bd7a7:.specs/STATE.md
    title: STATE.md — AD-031
  - id: state-ad-034
    resource: git:8ef07ba74cb1eb3c80e0d1678911d86bad9bd7a7:.specs/STATE.md
    title: STATE.md — AD-034
    last_modified: 2026-09-23
  - id: state-ad-036
    resource: git:8ef07ba74cb1eb3c80e0d1678911d86bad9bd7a7:.specs/STATE.md
    title: STATE.md — AD-036
    last_modified: 2026-09-23
  - id: state-ad-042
    resource: git:8ef07ba74cb1eb3c80e0d1678911d86bad9bd7a7:.specs/STATE.md
    title: STATE.md — AD-042
    last_modified: 2026-09-23
---

# Deep review cadence

## Three decisions

| When | Question | Decision |
| --- | --- | --- |
| 2026-12-13 | Should Deep Review stay on demand? | No. It runs on every feature and repeats until the verdict is `SHIP`; delivery requires that verdict on the delivered head.[^until-ship] **Current.** |
| 2026-09-10 morning | Should deep review run once every N features to cut its cost? | No. Keep it per feature; cut cost per review (one discovery round, remediation checks, no polish lane).[^delivery-cost][^state-ad-031] Still holds. |
| 2026-09-10 evening | Should deep review gate the merge at all while the product is pre-launch? | No. `cadence = "skip"` resolves no groups; merge does not wait. The human runs the then-current `wreview` later over several features, with autonomous remediation.[^skip-review] **Superseded on 2026-12-13.** |

The two 2026-09-10 decisions are not the same question. The morning kept the **per-review** cost
levers; the evening removed deep review from the **merge path**. The 2026-12-13 decision reverses
only the evening one: the review is back on the merge path, and it still runs as AD-031 shaped it.

## Current Workflow Toolkit effect

After a feature's independent Verifier passes, one discovery round covers the feature range. While
the verdict is `FIX_BEFORE_SHIP`, the builder fixes and one incremental check covers the new range,
until the verdict is `SHIP`. Three attempts without measurable progress, or a `REWORK` verdict, stop
the loop and return to the user.[^until-ship][^review-rounds]

`wtk-ship` reads the last round of the review's own state file. It delivers only when that round is
`SHIP` at the delivered head, or when every later change is inside the feature's `.specs/` directory,
and it writes the verdict, round and reviewed head in the pull request.[^until-ship]

A feature is work that carries Lean or modular feature artifacts. Bounded maintenance,
documentation-only and instruction-only changes carry none and start no review. A project that wants
the earlier behaviour declares `deep review: on demand` in its settings.[^until-ship]

AD-036 named the capability `wtk-deep-review` and removed the task-granular, parallel slice pipeline.
AD-034 and AD-042 kept Deep Review on demand; that default is superseded, and their other effects
stand.[^state-ad-034][^state-ad-036][^state-ad-042] Route snapshots record no `deep_review` cadence
field: the cadence is a fixed rule with one project setting, not a per-feature choice.[^generalization]

Cadence governs *whether* Deep Review runs, not what it may block. When it runs, a violation of
an architecture invariant or module boundary the project declares is a Major defect, so the
verdict is `FIX_BEFORE_SHIP`; an undeclared structural preference stays an advisory. Severity
and volume have one owner, the taxonomy, with no numeric finding cap.[^taxonomy][^generalization]

Resolved review groups organize review scope; they do not make the sequential builder parallel.
The name `wreview` below belongs to the 2026-09-10 record, while `wtk-deep-review` is the current
entrypoint.[^state-ad-036]

## The lever table

| Lever | Owner | Status |
| --- | --- | --- |
| One discovery review, then one-job remediation checks until clean | `review-rounds.md` rule 2; AD-031 | decided[^review-rounds][^state-ad-031] |
| Every feature, until `SHIP`; `deep review: on demand` opts a project out | `review-rounds.md`; `wtk-ship` gate | current default[^until-ship][^review-rounds] |
| No automatic groups; invoke `wtk-deep-review` when needed | WTK route; AD-034 and AD-042 | superseded on 2026-12-13; kept as the opt-out[^state-ad-034][^state-ad-042] |
| Declared invariants and module boundaries block as Major; optional `boundaries` sweep | taxonomy; `build_jobs.py` lens | current[^taxonomy][^generalization] |
| Skip deep review for `Small` features by tier | `.agents/skills/wtk/references/validation.md` classifier | open again: every feature now pays for at least one round |

## What the earlier arguments still say

Batching raises cost per finding, returns findings out of context, and lets defects tests miss ship
for a cycle.[^delivery-cost] The evening decision accepted all three for a pre-launch product with few
users, where a bug in `main` had no measurable cost and constancy of delivery did.[^skip-review]
That rationale is kept as the record of why on demand was chosen, and it is the case for the opt-out.

The 2026-12-13 decision came without a measurement of review cost or of defects found.[^until-ship]
The cost side of the trade-off is therefore open: each feature pays for a discovery round and for one
check per fix batch, and the 2026-09-10 benchmark is the only cost figure on record.[^delivery-cost]

## Related

[QA at feature close](/decisions/qa-at-feature-close.md) was decided in the same session and removed
per-slice QA. Workflow Toolkit later replaced per-slice Technical Verification with one independent
full-feature Verifier, reducing the mandatory proof topology again without making qualifying QA
optional.[^skip-review][^state-ad-036]

[^until-ship]: The two verbatim sentences, decisions 1 to 5, and the absence of a measurement.
[^delivery-cost]: Maintainer statement and the three-build benchmark table in the morning observation.
[^skip-review]: Session count, the maintainer's risk statement, and the two merged commits in the evening observation.
[^review-rounds]: Stage table, rule 2 (remediation check), and the section "Deep Review on every feature".
[^taxonomy]: Severity table, the declared-invariant rule, and volume discipline.
[^generalization]: Decisions 1-3: constant route fields removed, declared invariants block, single severity owner.
[^state-ad-031]: One discovery round plus remediation checks; polish lane removed; round cap deleted.
[^state-ad-034]: Deep Review defaulted to on demand.
[^state-ad-036]: Workflow Toolkit names the current capability `wtk-deep-review` and uses sequential whole-slice builders.
[^state-ad-042]: Project-owned agent settings; Deep Review remained on demand without WTK TOML.
