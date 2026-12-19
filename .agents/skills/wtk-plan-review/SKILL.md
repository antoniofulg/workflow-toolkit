---
name: wtk-plan-review
description: Run the required non-author review of every Lean feature plan after validate_plan.py passes, or when asked to peer review the plan. Not approval, checks-only work or implementation review.
license: CC-BY-4.0
metadata:
  version: '8.1.0'
---

# Plan review

Find an architecture mistake in `plan.md` while fixing it is still an edit to a paragraph. Every
Lean feature plan runs this review after `validate_plan.py` exits 0 and before it is presented; a
checks-only feature runs none. It never writes the plan's `## Approval` receipt and never approves;
approval stays where `wtk-lean` puts it.

`<skill-dir>` is the directory containing this SKILL.md. Invocation:
`wtk-plan-review [feature] [--reviewers r1,r2] [--round N]`; the round defaults to 1.

## Resolve

Resolve `.specs/features/<feature>/plan.md` from the request or the active feature; ask only when
ambiguous. With no resolvable `plan.md`, report `no plan found` and dispatch nothing.

## Staff

- With no reviewer named in the request, dispatch without asking one fresh non-author reviewer chosen under [agent selection](../wtk/references/agent-selection.md): the routing table's verification role when the project has one, its risk-area role when the plan touches a risk area of [fix verification](../wtk/references/validation.md#fix-verification). When the user asks for thorough or adversarial spec validation, or the plan spans multiple risky domains, dispatch two or more independent reviewers with distinct adversarial lenses (for example architecture/data/failure-modes and product/criteria/user-flows) rather than overloading one pass.
- Reviewers named in the request or in `--reviewers` are dispatched without asking, in place of the default.
- A named reviewer the host cannot dispatch is named and its dispatch stops; never substitute
  another reviewer. Retain valid findings from available reviewers, but if **any** required reviewer
  is missing, report `incomplete review` and write no receipt. Resume only the missing assignments
  for the same plan revision unless the user changes the required set.
- With no host mechanism for a fresh non-author session, report `incomplete review` naming that gap and the remedy (enable fresh subagents/an independent session or obtain an external human review); write no receipt and stop before the plan is presented.

## Review

1. Dispatch each reviewer as a fresh session that did not author the plan, through the host's
   mechanism, with [the reviewer prompt](references/reviewer-prompt.md) filled in. Each reviewer
   writes only `.wtk-plan-review/<feature>/round<N>-<reviewer>.md`. The brief states that the
   prompt replaces the role's own report format and, for a role with no file-write tool, names the
   write mechanism it uses instead, such as its shell.
   Give one reviewer the [criteria review](../wtk/references/project-requirements.md#review-criteria-before-dependent-feature-build)
   alongside the architecture review. Fill `{criteria_assignment}` with the resolved procedure
   path and proposed delta for that reviewer, `none` for the others.
2. When every reviewer has returned, run
   `python3 <skill-dir>/scripts/validate_findings.py --round <N> <file>` on each file. Re-dispatch a
   reviewer whose file is missing or invalid once; still missing or invalid, report
   `incomplete review` with its defects and write no receipt.
3. With every file valid, apply each blocker and nit you judge valid to `plan.md` without asking the
   user which to apply, then rerun `validate_plan.py` from `wtk-lean` if the plan changed.
4. A finding that would change a `Landing` row, scope, or another user-owned product decision
   leaves `plan.md` unchanged for that finding; record it as `question` for the user. Any blocker
   (`B-NNN`) you mark `declined - <reason>` stops automatic proceed so the user sees the unresolved
   disagreement before build.
5. Report `reviewed`.

## Receipt

On `reviewed`, write this `## Plan review` receipt in `plan.md`, above `## Approval`:

```markdown
## Plan review

- Reviewer: <role or name, resolved model when exposed>
- Round: <N>
- Outcome: <applied count> applied, <declined count> declined, <question count> for the user

| Finding | Reviewer | Disposition | Changed |
| --- | --- | --- | --- |
| <reviewer's id and title> | <reviewer> | <disposition> | <`plan.md` section edited, or `-`> |
```

Record every finding in one row of this table and in no separate disposition file, with one
disposition of `applied`, `declined - <reason>` or `question`. `validate_checks.py` refuses a
`plan.md` whose receipt has no usable `- Reviewer:`. When the user answers a `question`, update its
row and the `- Outcome:` counts; run no new round unless the user asks for one.

## Further rounds

Run another round only when the user asks. Send the reviewer the changed plan, the prior findings
and the disposition table (the prompt's prior-round slot) and a new `round<N+1>` findings path;
unchanged context is not resent. Preserve earlier round files. The new round updates the receipt's
`- Round:`, `- Outcome:` and rows.

The revised plan returns to the approval step in `wtk-lean`, which stops for the user on any `question`, declined blocker, or `Landing` door. A real constraint can stop
approval; a stylistic preference cannot.
