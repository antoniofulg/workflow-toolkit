# Plan approval stops only on a user decision — maintainer decision

Date: 2026-12-14. Source: the maintainer's answers during the research-based review of the toolkit.
The maintainer asked, paraphrased from Portuguese, whether it is right to stop only when there is a
doubt and otherwise go on to the implementation, unless only the plan was requested; then accepted
the recommendation with its three safeguards and told the agent to proceed.

## What was observed

- Every Lean feature plan stopped for the user's approval, and `validate_checks.py` refused a
  feature whose `## Approval` receipt had no `Decision` (decision 1 of 2026-11-11).
- Vendor documentation read on 2026-12-14 advises pausing only for a destructive or irreversible
  action, a real scope change, or input only the user can give; one vendor warns that a required
  stop for review pulls the model toward an earlier stopping point.

## Decisions

1. A plan is built without a stop when the request asked for the work and not only for a plan, the
   plan review left nothing for the user, and the plan has no one-way door in `Landing`. The agent
   writes `Decision: proceed - no open question`, citing the plan review.
2. A plan-review `question`, a `Landing` door or a planning-only request still stops at the
   presented plan and needs the user's own decision.
3. The independent plan review stays mandatory and runs first; it is what raises the questions.
4. `validate_checks.py` refuses a `proceed` decision beside an open question or a `Landing` door.
   The presence gate of 2026-11-11 is kept; what changes is who may write the decision.

Kept on the same day: the independent Verifier and Deep Review on every feature both stay. The
maintainer read that they do different work and that Deep Review still finds defects that would
have reached production.

Accepted cost: without the stop, a misunderstanding in a plan with no question and no door is found
after the build is paid for. No measurement came with the decision.
