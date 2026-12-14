# TLC spec-lean 3.4 and spec-driven 5.1 adoption — maintainer-approved changes

Date: 2026-12-13. Source: the maintainer's acceptance of the recommendation list ("Perfeito, pode
usar suas recomendações") and the approval of the plan for branch
`antoniofulg/deep-review-until-ship`, which carried the list as slice S6.

Upstream: Tech Leads Club `agent-skills` at commit `32147a035b53393046d572b31bcf9dc2a7e5b5c9`, where
`tlc-spec-lean` is 3.4.0 (registry content hash
`af3fac3f1741d891dcd0f68f490d9610ff683024ce879a49598c983ba0b17b07`) and `tlc-spec-driven` is 5.1.0.
`tlc-discover` did not change. The adoption mode recorded on 2026-11-27, additions only, still holds.

Adopted, in Workflow Toolkit's own scripts:

1. `check_proofs.py` runs proofs in bash with `pipefail`, so a command that fails before a pipe
   fails the proof; on Windows it uses Git for Windows' bash; with no bash it refuses a proof that
   holds a pipe. `proofs.md` records the shell.
2. A `run` proof whose only matching line reports the test as skipped, pending or expected to fail
   reads `no test ran`.
3. The Lean and ship scripts decode git and proof output as UTF-8 with replacement and ask git for
   unescaped paths.
4. `validate_verification.py` accepts `proofs.md` written at an ancestor of `HEAD` when every later
   change is under `.specs/` and is neither the feature's `plan.md` nor its `checks.md`. `screens.md`
   keeps the exact-`HEAD` rule.
5. The Verifier report starts with `verified_sha`, the full commit the Verifier began on; the gate
   refuses a report without it or with a commit off the ancestry of `HEAD`.
6. The Lean pin moves to the commit above.

Refused:

- upstream's conditional plan-break line: `wtk-plan-review` already reviews every plan;
- the removal of `request.md`;
- the 3.4.0 `review.md` report format, which replaces the checks and proofs WTK keeps;
- the `tlc-spec-driven` 5.0.0 slice format.

Left out by the maintainer on the same day: a `check_commit.py` gate that refuses a deleted, skipped
or weakened test. The rule stays in prose.

Observed in upstream, not adopted here: neither upstream skill defines agent roles. `tlc-spec-lean`
asks only for a fresh sub-agent that is not the author; `tlc-spec-driven` 5.1.0 offers an advisory
model tier per kind of work that no gate depends on.
