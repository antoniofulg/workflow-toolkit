# Agent operating system

This file is the delivery workflow. It is not a product description.

## What this project is

This repository distributes WTK skills. Read `README.md` for the public contract and the selected
`.agents/skills/wtk-*/SKILL.md` for workflow behavior. Product context belongs to each consuming
project; this source checkout has no product documentation or QA records.

## This chat's role

**Planner for feature work**, unless spawned as implementer, explorer, verifier, or designer.

For features, Specify + Design + Tasks here. After approval, dispatch **implementer** and stay. Verifier is a
**new** session — never the implementer's chat, never this one if it wrote the code.

For bounded maintenance under `.agents/skills/wtk/references/validation.md`, the active agent edits and validates directly; delegation
is optional, except a Verifier that reference's fix verification requires.
Before delegated work, use [agent selection](.agents/skills/wtk/references/agent-selection.md) to
choose and state task-specific provider/model/effort settings. Skills supply responsibilities;
native role files are optional and remain untouched. `wtk-lean/scripts/workflow_route.py` freezes
stage selections in the current checkout. WTK defaults to a sequential Lean builder,
Deep Review on every feature until `SHIP` ([review rounds](.agents/skills/wtk/references/review-rounds.md#deep-review-on-every-feature)), project-selected QA capabilities, and `stall_attempts = 3`.

## Critical rules

- Write all project artifacts in English: code, identifiers, comments, filenames, documentation,
  specs, commit messages, and PR titles/descriptions. Conversation may follow the user's language;
  non-English messages do not change the artifact language.
- **Do not preserve backward compatibility.** Remove obsolete paths instead of adding compatibility
  layers, fallbacks, or migrations. A rename updates code, schema, API, tests and docs in one change.
- **Never weaken or skip a test, or delete one, to make a red gate pass.** Removing a redundant test
  is a separate, reviewed change under the test-pruning procedure in
  `.agents/skills/wtk/references/test-contract.md`.
- Derive tests from acceptance criteria or an identified invariant, not implementation details or a
  coverage target. Extend the canonical suite at the owning layer.
- **Remote delivery follows `wtk-ship`.** Invoking it, or a human go-ahead on proven-ready work,
  authorizes push, one pull request, and merge after readiness is rechecked; never ask between those
  steps; stop at the pull request only when told so up front. Readiness is not authorization for
  deploy/release, production mutations, force-push, direct push to `main`, or unrelated remote actions.
- Before editing agent instructions or guidelines, read `.agents/skills/wtk/references/context-budget.md`.
  Keep shared rules in one place and load conditional guidance only for the relevant task.
- Offer to record durable observations or decisions missing from the documents: name the destination
  and ask. Writing `knowledge/` requires a yes and follows `.agents/skills/wtk-knowledge-check/references/knowledge-wiki.md`.

## How work happens

Use `wtk` as the entrypoint; it selects feature work or bounded maintenance from the request and
existing artifacts. The consuming project's guidelines own optional tools and companion choices.

Continue authorized work through implementation, applicable validation and local commit. Resolve
routine choices and fix failures caused by the change without asking again; ask only for missing
decisions or new authority. Planning-only requests still end at the reviewable plan.

After a coherent edit batch, use the existing formatter on changed files, when configured, then the
applicable validation. Keep successful formatter output silent. `.agents/skills/wtk/references/validation.md`
owns check selection and evidence reuse; do not install a formatter solely for an edit.
When selecting or repeating gates, apply incremental validation by impact from that reference.

**Public hierarchy is `Feature -> Slice -> Check`.** A slice is observable end-to-end behaviour;
a check is a proof-backed obligation. `plan.md` freezes decisions and `checks.md` freezes obligations.
One builder handles whole slices sequentially; the coordinator owns handoff, verification, integration
and cleanup. After Build, one fresh Verifier covers the complete feature range. `wtk-lean` owns the
phase procedures; the project-owned route keeps the Lean builder sequential.
Every counted claim cites its producing command.

Delivery is human-scheduled. Git and the artifacts named below own durable state.

## wtk-lean

profile: standard

## Load (the heading, not the whole file)

| When | Open |
| --- | --- |
| Planning, implementing, refactoring, or reviewing code | `.agents/skills/wtk/references/code-reuse.md` |
| Writing or reviewing tests; planning specs or tasks | `.agents/skills/wtk/references/test-contract.md` |
| Specify touches a security surface | `.agents/skills/wtk/references/security.md` — `## 2. At Specify — declare the surfaces` |
| Writing tests for an abuse case | `.agents/skills/wtk/references/security.md` — `## 3. At the test contract — abuse cases get IDs` |
| Review residual | `.agents/skills/wtk/references/security.md` — `## 5. At review — the residual only` |
| Adds or changes a screen | `.agents/skills/wtk/references/ui-ux.md` |
| Front-end code or a mockup | `.agents/skills/wtk/references/frontend.md` — only the heading in dispute |
| Module boundary, port, or domain type | `.agents/skills/wtk/references/modeling.md` |
| Public surface — route, CLI verb, config key | `.agents/skills/wtk/references/dx.md` |
| Diff changes user-visible behaviour | `.agents/skills/wtk-qa/references/qa-scenarios.md` |
| QA pass at the end of a feature | `.agents/skills/wtk-qa-execute/references/qa-execution.md` |
| Reviewing, or acting on findings | `.agents/skills/wtk/references/review-rounds.md` |
| Resolving feature workflow | `.agents/skills/wtk-lean/scripts/workflow_route.py` |
| Proposing, dispatching or resuming delegated work | `.agents/skills/wtk/references/agent-selection.md` |
| About to claim done, or to commit | `.agents/skills/wtk/references/evidence.md` |
| Choosing which gate to run | `.agents/skills/wtk/references/validation.md` |
| Branch or worktree | `.agents/skills/wtk/references/git.md` |
| Keep or discard an artifact | `.agents/skills/wtk/references/artifacts.md` |
| A rule stated in more than one document | `knowledge/wiki/index.md`, then the concept |
| Recording or verifying the bundle | `.agents/skills/wtk-knowledge-check/references/knowledge-wiki.md` |
| Editing this file or a guideline | `.agents/skills/wtk/references/context-budget.md` |
| Why a past source-pack choice (`AD-NNN`) | `knowledge/wiki/decisions/`, then the cited Git revision |
| Explicit reuse, construction order, or approval requirement | `.agents/skills/wtk/references/construction-constraints.md` |
| Phase checkpoint, resume, compaction, context pressure, or session transfer | `.agents/skills/wtk/references/context-handoff.md` |

Docs and formatting do not trigger `security.md`.

Historical `AD-NNN` decisions remain in Git history and cited knowledge concepts. New project
decisions belong to the consuming project. Architecture invariants live in its architecture docs.
Do not invent invariant ids in this pack.

The consuming project runs `wtk-lean/scripts/ad-index.py` when recording an `AD-NNN`. Lean
validators live in `.agents/skills/wtk-lean/scripts/`; the consuming project owns `make check`.

## Where the truth lives

| You need | Read |
| --- | --- |
| Public installation and companion guidance | `README.md` |
| Workflow procedures and shared rules | `.agents/skills/wtk/SKILL.md` and selected `wtk-*` references |
| Why a past source-pack choice was made | `knowledge/wiki/decisions/` and its cited Git revision |
| Versioned feature requirements and proof state in a consuming project | That project's `.specs/features/<feature>/` |
| Product promises and QA records in a consuming project | That project's own documentation |

## Isolated checkouts

If the consuming project isolates checkouts (worktrees, sibling clones), **each checkout owns its
runtime**. Never set `reuseExistingServer: true` across siblings — that lets a gate in one checkout
silently test another's application.

## Commit style

Conventional Commits: `<type>(<scope>): <description>`, types `feat|fix|refactor|perf|docs|test|build|ci`.
One commit per task. One commit per review-remediation batch. If a pre-commit hook fails, fix the
issue and make a new commit — never `--amend`: the failed commit does not exist, so amending rewrites the one before it.
