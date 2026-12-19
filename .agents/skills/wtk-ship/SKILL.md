---
name: wtk-ship
description: Ship a proven feature through verification, local gates, lifecycle closeout, and authorized branch delivery. Use when asked to ship a proven feature; not unverified work, deploys or releases.
argument-hint: "[the work, in your own words]"
metadata:
  version: '8.0.0'
---

# Workflow Toolkit Ship

Deliver the requested branch using the scope rules in `.agents/skills/wtk/references/validation.md`.

Before delivery closeout or worktree removal, apply
[runtime lifecycle](../wtk/references/runtime-lifecycle.md) and include cleanup/retention evidence
in the normal handoff.

## Previously verified work

Identify the recorded verified base and the subsequent diff. If that diff is bounded maintenance,
use the existing receipt plus its scoped evidence and proceed to delivery; a fix in that diff also
needs its own [fix verification](../wtk/references/validation.md#fix-verification). A merge request does not
trigger a new full-branch Verifier or QA cycle, and needs no extra local full gate; T2 still gates
merge. Closed artifacts may remain in Git; do not
recreate them merely to satisfy this entrypoint. Apply active feature closeout only to unverified
feature work or a substantive change whose named risk requires that scope.

Bounded maintenance on work already delivered, with no feature directory or modular feature
artifact in the checkout, needs no Deep Review. While those artifacts exist, the
[Deep Review gate](#deep-review-gate) applies to every change.

## Active feature closeout

Apply these steps to `.specs/features/<feature>/checks.md` and independent `verification.md`,
with `plan.md` unless the feature is checks-only. Preparation alone authorizes neither deletion
nor remote actions. Preserve the artifacts when a required closeout check is missing. A check
available only after push gates merge, not local verification; never report it as passed while unavailable.

Resolve or resume the selection through `.agents/skills/wtk-lean/scripts/workflow_route.py`
when a feature snapshot is required. Delegation follows
[agent selection](../wtk/references/agent-selection.md) in the current checkout.

1. Confirm the feature's verification report passes the profile recorded in `checks.md` by running
   `.agents/skills/wtk-lean/scripts/validate_verification.py <feature>`.
2. Promote durable decisions, lessons, product promises, architecture rules, and QA evidence to
   their owning stores, and commit the promotions. Promotion is semantic work; do not invent an
   automatic knowledge merger. Recheck any verification inputs invalidated by those commits before
   proceeding (under the `ui` profile, `screens.md` must match the committed `HEAD`;
   promotion commits invalidate `persistence-audit.md` when one changes a file its `Path` column
   names or adds a data-access path, and the auditor runs again for those rows).
3. Apply incremental impact selection from `.agents/skills/wtk/references/validation.md`, including merges from main.
   Run invalidated proofs and reuse valid evidence; a full gate needs that reference's trigger or an
   explicit human request. Run selected `wtk-deep-review`, security, UI and QA procedures only for
   their affected scope, then pass the [Deep Review gate](#deep-review-gate) on the committed revision
   carrying any promotions.
4. Confirm a clean working tree outside `.specs/features/<feature>/`, then run
   `python3 .agents/skills/wtk-ship/scripts/close_feature.py <feature> --promoted --review-state .wtk-deep-review/<target>/state.json`
   with the actual feature review output. Pass `--no-review-on-demand` instead of `--review-state`
   only when `AGENTS.md` declares `deep review: on demand` and no Deep Review state exists. The
   helper fails closed without one of those flags, checks the supplied last round against Git and
   working-tree cleanliness, validates verification and requires promotion confirmation.

**Modular closeout.** Modular work carries `.tasks/<name>.md`, `.checks/<feature>.md` and the
Verifier's `.checks/<feature>.verified.md`. Confirm that report's verdict passes with every check
proven, promote and commit durable facts, then apply step 3, the Deep Review gate included, to
its scope on that committed revision before removing any working files under the project's tracking
convention; `close_feature.py` applies only to Lean feature directories.

## Deep Review gate

Under `deep review: on demand` in the project's [settings](../wtk/references/project-settings.md), this gate applies only to a review that ran. Otherwise require [review on every feature](../wtk/references/review-rounds.md#deep-review-on-every-feature). A missing record is not evidence that review never ran.

Before deletion and again before push, read the last round of `.wtk-deep-review/<target>/state.json` for the feature range in this checkout: its verdict is `SHIP`, and its `head` is the delivered head or `git diff --name-only <head>..HEAD` lists only paths under `.specs/features/<feature>/`. Require a full commit ID, not a tree or tag. Check both sides of renames with `--no-renames`. The directory exception is Lean-only. If comparison fails, keep the artifacts and resolve the gap.

When that file is absent, the verdict differs, or any other path changed after `head`, a merge from main included, run the missing round first: incremental when prior state exists and its head is an ancestor, full otherwise. Promotions outside the feature directory count like any other change. Write the record below only from that file, never from memory or a report.

When the gate applies, put `Deep Review: SHIP, round <n>, reviewed_head <full sha>` in the pull request description.

## Delivery authority

Invoke this skill only when a human asks in this session to ship the work; finishing work never
invokes it. By default, that invocation (or a plain human "ship it" on proven-ready work) authorizes
the feature branch push, one pull request, and merge after readiness is rechecked immediately before
the merge. Do not pause between those scoped delivery steps. Stop at the pull request when told so up
front. The project's declared merge authority, required reviews, branch protection and required
checks win over this default; see [project settings](../wtk/references/project-settings.md). Deploy,
release, production mutations, force-push, direct push to `main`, and unrelated remote actions remain
separately authorized.

**Merge-readiness recheck.** Immediately before the merge, confirm on the merge head:
[T2](../wtk/references/validation.md#test-tiers) (full e2e) green wherever the project runs it (CI
or local), plus the project's required checks. Report the quarantined tests named in the
verification report alongside the result. List each `unproven` row of `persistence-audit.md` in
the delivery notes.

If required readiness evidence is missing, name the affected scope and required check. A builder
never certifies its own work; feature verification uses a fresh agent over the complete feature
range, and a fix gets fix verification over its diff. Confirmed Critical, Major,
and realistically triggered Minor Deep Review findings are fixed in the feature run before delivery.
