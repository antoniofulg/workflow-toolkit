# Agent selection

**Read when:** selecting agents for delegated WTK work, dispatching a stage, or resuming its selection.

## Select only the needed stages

First resolve the task and its proof obligations through `wtk`. Bounded maintenance may stay in the
current session. Before delegating, assess complexity, risk, affected surfaces, required
verification profile and the agents the host offers. Bounded discovery in the current
session may establish these inputs.

A routing table in the user's or project's agent instructions owns the choice: use the role it names
for the stage, with the model and effort of that role's agent file, and do not override them per
task. WTK keeps no copy of the table or of model names, and requires no role.

With no routing table, or when the host lacks the role it names, choose per task: an agent the host
offers, at the session's own model and effort by default, higher for ambiguous or hard-to-reverse
work and for the risk areas of [fix verification](validation.md#fix-verification), lower for
mechanical or read-only work. When unsure, choose the higher setting. Record a role you could not use as a limitation.

One requirement holds on every host: whoever verifies, reviews or reviews a plan is a fresh session
that did not write what it judges, at the builder's model and effort or higher.

Use the host's available settings and resource limits. The checking floor takes precedence over
read-only savings. Do not infer model rank from a name or claim an unexposed setting. Prefer the
same inherited configuration for independent checks when settings cannot be compared.

State the selected stages once: role or agent, provider, model, effort, rationale and limitations.
Reuse these fields in the [dispatch record](context-handoff.md#record-dispatch-and-reconcile-ownership)
or snapshot; do not create a separate report. On retry report only changes, but still reconcile
ownership and record each actual dispatch.

Selection never reduces the approved profile, checks, QA scope or independence. The stage keys
below are not a checklist: select only applicable work.

| Stage key | Responsibility supplied by the selected skill |
| --- | --- |
| `planning` | `wtk-discover`, `wtk-plan` or the Plan/Checks phase of `wtk-lean`, including fresh non-author feature criteria review under [project requirements](project-requirements.md#review-criteria-before-dependent-feature-build) |
| `plan_review` | `wtk-plan-review`, for every Lean feature plan, with the default reviewer; named reviewers replace it |
| `exploration` | A bounded read-only trace supporting the selected phase |
| `design` | The relevant design/UI guidance when a design is needed |
| `implementation` | `wtk-lean` Build or `wtk-implement`; one sequential builder |
| `verification` | A fresh non-author session; the complete feature range and every check, or a fix's diff under [fix verification](validation.md#fix-verification); on a `fires` trigger, one fresh non-author persistence auditor in the same turn as the Verifier ([persistence](persistence.md#persistence-audit)) |
| `qa` | One `wtk-qa-plan` or `wtk-qa-execute` phase per packet |
| `deep_review` | `wtk-deep-review`, every feature, until `SHIP` ([review rounds](review-rounds.md#deep-review-on-every-feature)), with its existing job bounds |
| `remediation` | Authorized fixes under the active workflow and review policy |
| `delivery` | `wtk-ship` within the user's delivery authority |

Record the model and effort each stage resolved to, read from the agent file or the host's badge.
When the host exposes neither, record `inherited` and name the unknown field.

## Dispatch without asking

Do not ask the human to choose or approve an agent, model or effort, and do not wait for an answer about them. State the selection and dispatch. An agent the human names
wins. `plan_review` runs for every Lean feature plan with the default reviewer of `wtk-plan-review`;
named reviewers replace it.

Reuse a selection for unchanged retries, resume and handoff. A missing advisory preset is not a
missing capability. For automatic selection, apply the fallback above. Stop a dispatch only when the host has
no way to run a fresh non-author session for a stage that needs one; name that gap.
An explicitly required reviewer is not an advisory preset. Keep the review incomplete if unavailable;
follow the [named reviewer rules](../../wtk-plan-review/SKILL.md#staff) for plan review.

## Freeze a feature selection

Only for a feature needing a persisted selection, write a local selection JSON. Use the actual
host values, not the example's labels:

```json
{
  "version": 4,
  "feature": "feature-slug",
  "checkout": "/absolute/path/to/current/checkout",
  "stages": {
    "implementation": {
      "role": "implementer",
      "provider": "host-provider",
      "model": "inherited",
      "effort": "inherited",
      "rationale": "This task needs one sequential coding worker.",
      "limitations": ["model: host inherits the session model", "effort: host inherits session effort"],
      "scope": "The approved feature checks"
    }
  }
}
```

Replace the example values with the role or agent used and the settings it resolved to.
`checkout` is the resolved current checkout path. Include only selected stage keys from the table.
Each stage requires nonempty role, provider, model, effort and rationale plus a list of nonempty named
limitations; `scope` is an optional nonempty string. The provider names the actual project-selected
host mechanism; the snapshot does not impose a vendor list. For `model: inherited` or
`effort: inherited`, include a limitation starting with `model:` or `effort:` respectively,
stating what is inherited and unknown.

```sh
python3 .agents/skills/wtk-lean/scripts/workflow_route.py \
  --root . --feature feature-slug --selection-file /path/to/selection.json
```

Exit 0 returns a version 4 `workflow.json` with the exact stages, feature/checkout scope, Git
revision, approved verification profile and sequential builder; Deep Review runs on every feature until `SHIP`.
Exit 2 rejects malformed, stale, foreign or unsafe input without replacing prior state.
Resume with the same command or omit `--selection-file` to validate and reuse the frozen snapshot.
`--slices` and `--verification-profile` are assertions; `--refresh` recomputes snapshot metadata
from checks using a selection file. Stale schemas require an explicitly replaced selection;
there is no migration or native-file routing mode. Existing native files stay untouched.

## Dispatch and report

Before each dispatch, revalidate feature/checkout scope and current support for its selected row.
Pass the selected stage's skill, approved artifacts, bounded responsibility and current checkout to
the selected agent.

A fresh session supplies independent context in the current checkout. Keep that checkout for
handoffs and checking; a separate checkout needs a concrete approved exception. Controlled
fault-injection scratch follows the existing verification proof and is discarded after use.
Freeze author edits while independent checking evaluates the complete approved revision/range.

When the project opts into metrics, return the [execution receipt](execution-metrics.md) with
actual provider/model/effort when exposed, identity, interval, source/scope, counters and missing
coverage. Record inherited or unknown settings explicitly. No receipt field, proof obligation or review cadence changes here.
