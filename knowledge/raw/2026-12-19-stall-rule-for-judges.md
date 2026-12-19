# The stall rule also bounds the persistence auditor and the screens judge — maintainer decision

Date: 2026-12-19. Source: the maintainer's conversation after the Workflow Toolkit 8.0.0 release.
The maintainer consented to recording decisions about the persistence audit in the bundle.

## What was left

Release 8.0.0 replaced the Verifier's fixed three-round bound with the stall rule and left two
counts unchanged: a `fails` row at round 3 of the persistence audit returned to the user, and the
screens judge had no round 3.

## Decision

The maintainer asked what the two counts were and asked to remove both. The maintainer runs
long-running agent work and wants the agent to finish the task rather than stop on a count when
continuing adds no relevant cost. Both judges now follow the same stall rule as the Verifier:
rounds continue without asking while each closes rows, and a row that stalls for three attempts
without measurable progress returns to the user. The verification gate accepts any `**Round**`
from 1 in `persistence-audit.md` and `screens.md`.

## Not measured

No figure exists for how many rounds either judge needs on real features.
