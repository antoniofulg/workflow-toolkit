# Advisory agent roles — maintainer decision

Date: 2026-12-14. Source: the maintainer's request for a research-based review of the toolkit against
current vendor guidance, and the maintainer's answers during it. The maintainer accepted the
recommendations and added one rule, paraphrased from Portuguese: the agent must not stall waiting
for an answer about which model or effort to use; it chooses automatically, errs upward when unsure,
or runs the verifier at the implementation's model and effort in a different session.

## What was observed

- The toolkit shipped no role file, yet stopped a dispatch when the host lacked a named role
  (decision 5 of 2026-11-07). A host with no `verifier` role could not run a plan review, a
  Verifier or a Deep Review without a human naming an agent.
- `AGENTS.md` told the coordinator to choose task-specific settings while the agent-selection
  reference forbade it.
- The upstream skills the toolkit adapts define no roles (recorded on 2026-12-13).
- Vendor documentation read on 2026-12-14, for the current top coding models of three vendors:
  per-agent model and effort fields exist on all three hosts and default to inheriting the parent's;
  none recommends fixed named roles with pinned models as the default; all three advise shorter
  instructions, rules stated once, and deterministic gates over prose. They differ on a separate
  verifier session: one builds independent review into its team workflow, one has pages for and
  against it, one does not require it.

## Decisions

1. A routing table in the user's or project's agent instructions still owns the choice and is not
   overridden per task. This keeps decisions 1 and 6 of 2026-11-07.
2. Without a routing table, or when the host lacks the role it names, the coordinating agent chooses
   agent, model and effort per task: the session's own by default, higher for ambiguous,
   hard-to-reverse or risk-area work, lower for mechanical or read-only work, and the higher setting
   when unsure. This reverses decision 5 of 2026-11-07.
3. The agent never asks the human to choose or approve agent, model or effort.
4. The one requirement on every host: a verifier, reviewer or plan reviewer is a fresh session that
   did not write what it judges, at the builder's model and effort or higher. A dispatch stops only
   when the host cannot run such a session.
5. `verifier` and `verifier-risk` are no longer named by the toolkit (decisions 2 and 3 of
   2026-11-07 now belong to a project's own routing table).

Not decided on this date: whether to relax independent verification, reduce mandatory stops, or
shorten the long planning and verification references.
