## Attribution

This skill is an adapted version of Tech Lead's Club's `tlc-spec-lean` skill,
created by Felipe Rodrigues and published at:

https://github.com/tech-leads-club/agent-skills/tree/main/packages/skills-catalog/skills/(development)/tlc-spec-lean

The original work is licensed under CC BY 4.0. This workflow-owned adaptation
retains the original planning and validation foundations and materially changes
execution to preserve requirement traceability, Workflow Toolkit routing and metrics,
configured sequential handoffs, one fresh verifier over the complete feature, and
transient feature-artifact cleanup.

Adapted from upstream 2.2.0 (commit `e74dc8a`), in Workflow Toolkit's own schema and voice:
the proof runner (`check_proofs.py` and `proofs.md`), the build preflight (`Build:` and `--execute`),
the compaction gates (the approval receipt gate and the owed-steps line after a commit), and the
screens judge (`screens.md`). The `Risk:` line, the `Holds` judgment and the risk-scoped faults are
Workflow Toolkit's own.

Also adapted from upstream 3.2.0 (commit `586a794`): the request record (`request.md`), the commit
trailer and untracked check, the capture rule, and the tracer-bullet slice order. Workflow Toolkit
keeps the checks, proofs and Verifier report that upstream 3.x removed.

Also adapted from upstream 3.4.0 (commit `32147a0`): the `verified_sha` line that opens the Verifier
report. Adapted from `tlc-spec-driven` 5.1.0 at the same commit, by the same author and under the
same license: proofs run in bash with `pipefail`, the skipped-line guard, UTF-8 decoding of git and
proof output, and proofs that hold across commits touching only `.specs/`.

Refused from those releases: the conditional plan-break line, the removal of `request.md`, the 3.4.0
`review.md` format, and the `tlc-spec-driven` 5.0.0 slice format. Workflow Toolkit reviews every plan
through `wtk-plan-review` and keeps its own checks and report.

## License

Creative Commons Attribution 4.0 International (CC BY 4.0).

Attribution is required. This notice identifies the original author, source,
license, and material modifications.
