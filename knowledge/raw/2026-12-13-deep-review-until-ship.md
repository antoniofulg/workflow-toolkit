# Deep Review on every feature until SHIP — maintainer decision

Date: 2026-12-13. Source: the maintainer's written request for branch
`antoniofulg/deep-review-until-ship` and the approval of its plan ("Perfeito"). The request asked for
the knowledge records to be updated.

The maintainer's words, verbatim (Portuguese):

> Nós vamos rodar o deep review até ter o status de ship em todas as features.

> Essa de review deve ocorrer até ter o status de ship.

In English: "We will run the deep review until every feature has the ship status." and "This review
must go on until it has the ship status."

Context stated in the request: the toolkit documented Deep Review as on demand in several places,
and a consuming project had already changed its own agent guidelines to the new rule. No measurement
of review cost or of defects found came with the decision.

Decisions:

1. Deep Review runs on every feature: one discovery round after the independent Verifier passes,
   then a fix and an incremental remediation check per round, until the verdict is `SHIP`. This
   reverses the on-demand default decided on 2026-09-10 (evening) and kept by AD-034 and AD-042.
2. The stall rule is unchanged: three attempts without measurable progress stop the loop and return
   to the user. `REWORK` also returns to the user.
3. `wtk-ship` requires a `SHIP` verdict on the delivered head, read from the review's own
   `state.json`, and records `Deep Review: SHIP, round <n>, reviewed_head <full sha>` in the pull
   request. Commits after the reviewed head that touch only the feature's `.specs/` directory do not
   reopen the review.
4. A feature is work that carries Lean or modular feature artifacts, whatever kind of file it
   changes. Bounded maintenance, documentation-only and instruction-only changes run without those
   artifacts and start no Deep Review.
5. A project can opt out with `- deep review: on demand` under `## wtk-settings`; the default is
   `every feature`.

Two defects found while the rule was first used were fixed in the same change: the Deep Review
scripts failed at import under Python 3.9, and an incremental round copied the previous round's
`knowledge.json`, which the job builder then refused as stale.
