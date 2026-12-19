---
name: wtk
description: Choose a Workflow Toolkit route for a goal, fix, or workflow question. Handle bounded corrections directly; skip routing when a specific phase is requested.
license: CC-BY-4.0
metadata:
  author: Antonio Fulgêncio
  version: '7.1.0'
---

# Workflow Toolkit

Choose by requested outcome, then by the active artifacts for **that work**. A named capability
or its plain-language equivalent goes directly to that skill, not through planning. Do not start
execution for a question, assessment or artifact-only request.

## Route

| Request or existing state | Next action |
| --- | --- |
| PRD, RFC or ADR only | Follow [artifact ownership](references/artifacts.md#product-and-decision-artifacts); stop at that document. |
| Adopt or reassess project policies or driver responsibilities | `wtk-setup`; assessment is read-only. Installation alone never runs setup. |
| Bounded docs, skill instructions, catalog registration or direct correction | Apply [validation](references/validation.md) directly through scoped checks and local commit, including fix verification for executable changes. Escalate changed authority, contracts or unresolved choices, not labels or pending delivery. |
| Active `.specs/features/<feature>/` | Resume `wtk-lean` from the last supported phase (`request.md` alone: Plan). Never convert to modular artifacts. |
| Approved modular `.tasks/<name>.md` or `.checks/<feature>.md` | `wtk-implement`. For a decided design needing a modular task contract, use `wtk-plan`. |
| Unresolved product or architecture choice, including one raised by analytics or errors | `wtk-discover`. Respect stop verdicts. On a build decision here continue to `wtk-lean`; direct discovery retains its `wtk-plan` handoff. |
| Decided feature | `wtk-lean` for Plan, Checks, Build and Verify. |

A diagnosis with no unresolved product or architecture choice stays direct; do not
route to discovery merely because the cause is unknown. A diagnosis-only request reports findings
without editing files.

Route "peer review the plan" to `wtk-plan-review`, not implementation review. Route "review in depth"
to `wtk-deep-review`, "check reuse" to `wtk-reuse-review`, "walk QA" to `wtk-qa`, "ship it" to
`wtk-ship` and "check knowledge" to `wtk-knowledge-check`. For tests, `wtk-test-review` examines
one scope with mutation; `wtk-test-audit` ranks suite cost or flakiness from CI. Both propose only.

## Shared references

Use only rows matching the current operation. Reuse unchanged guidance already in context;
a new session resolves its own applicable sources.

| Operation | Reference |
| --- | --- |
| Propose, dispatch or resume delegated work | [Agent selection](references/agent-selection.md) |
| Plan, implement, refactor, or review code | [Code reuse and ownership](references/code-reuse.md) |
| Security surface, abuse case, or untrusted external input | [Security boundary](references/security.md) |
| Screen, interaction, or visual reference | [UI/UX surface map](references/ui-ux.md) and [front-end organization](references/frontend.md) |
| Change to a query, schema, transaction or job | [Persistence](references/persistence.md) |
| Domain boundary or dependency direction | [Modeling](references/modeling.md) |
| Add or change a public surface — route, CLI verb, config key, export | [Public surface contract](references/dx.md) |
| Choose checks or reuse evidence | [Validation](references/validation.md) |
| Start, reuse or close an application/test environment | [Runtime lifecycle](references/runtime-lifecycle.md) |
| Report completion or commit evidence | [Evidence](references/evidence.md) |
| Plan specs or tasks, derive or review tests, choose their layer, or handle an unstable test | [Test contract](references/test-contract.md) |
| Change user-visible behavior | [QA scenarios](../wtk-qa/references/qa-scenarios.md) |
| Review code or act on findings | [Review rounds](references/review-rounds.md) |
| Create a branch or isolate a checkout | [Git](references/git.md) |
| PRD/RFC/ADR work, decision-store ownership, or artifact retention | [Artifacts](references/artifacts.md) |
| Preserve explicit reuse, construction order or approval requirements | [Construction constraints](references/construction-constraints.md) |
| Phase checkpoint, resume, compaction, context pressure or session transfer | [Context recovery](references/context-handoff.md) |
| Edit agent instructions or skill references | [Context budget](references/context-budget.md) |
| Implementation through delivery, when the project's `AGENTS.md` opts into execution metrics ([settings](references/project-settings.md)) | [Execution metrics](references/execution-metrics.md) |
| Derive criteria/checks, build, verify, or apply adopted project guidance | [Project requirements](references/project-requirements.md) |
| Read or record a project-declared WTK command, path or policy | [Project settings](references/project-settings.md) |

Ask only the smallest question needed to distinguish routes. Do not preload quality, UI, security,
QA, review, or delivery procedures; load them only when the selected route or changed surface
requires them. For Plan or Specify work touching runtime, configuration, dependency, public behaviour,
authentication, or authorization, read `references/security.md` before coding, using `## 2. At
Specify — declare the surfaces` and `## 3. At the test contract — abuse cases get IDs` at their
named phases; use `## 5. At review — the residual only` during review. Do not run a broad security
audit without a matching trigger or explicit request. Before Design or Build work that adds or changes
a screen or interaction, read `references/ui-ux.md` and any feature `uiux.md`; a feature with no
changed screen skips it. `wtk-lean` defaults its approved verification profile to `standard`; use `ui`
when binding interface sources are part of the feature.

For feature close, follow [review rounds](references/review-rounds.md) and the
[artifact lifecycle](references/artifacts.md). A passing Verifier alone does not authorize cleanup.
