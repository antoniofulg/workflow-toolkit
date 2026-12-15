# Workflow Toolkit

Workflow Toolkit is a stack-agnostic set of Agent Skills for turning an idea into a reviewed,
verified change. The `wtk` router selects the smallest phase skill and loads its references on
demand. Projects own their instructions, execution choices, tools, and QA content; WTK supplies a
default QA layout that a project can relocate.

## Install the skills

Use the skill installer supported by your agent host. Install the complete WTK skill set as one
unit; phase skills are listed for discoverability and are not a supported subset installation:

| Skill | Use |
| --- | --- |
| `wtk` | Route a request to the smallest WTK procedure. |
| `wtk-setup` | Set up, assess or update project guidance and driver-skill responsibilities. |
| `wtk-discover` | Shape an undecided idea or stop it. |
| `wtk-lean` | Run a decided feature through Plan, Checks, Build, and Verify. |
| `wtk-plan` | Write a modular task contract from a decided source. |
| `wtk-implement` | Implement an approved modular task. |
| `wtk-reuse-review` | Check implementation ownership and reuse. |
| `wtk-test-review` | Review a scope's tests with scoped mutation and propose removals and missing tests. |
| `wtk-test-audit` | Rank a suite by CI cost and flakiness and classify each test by its cheapest proving layer. |
| `wtk-knowledge-check` | Check a project's optional `knowledge/` bundle. |
| `wtk-qa`, `wtk-qa-plan`, `wtk-qa-execute` | Plan and execute user-visible QA. |
| `wtk-deep-review` | Run an independent implementation review. |
| `wtk-plan-review` | Review every Lean feature plan before approval, a required step of the Lean plan. |
| `wtk-ship` | Close and deliver proven work when the project authorizes it. |

The canonical source paths are the `.agents/skills/<name>/` directories in this repository.
Choose an installer supported by your agent host. For example, the
[Vercel Skills CLI](https://github.com/vercel-labs/skills#readme) installs the full WTK set with:

```bash
npx skills@latest add antoniofulg/workflow-toolkit \
  --skill wtk wtk-deep-review wtk-discover wtk-implement \
  wtk-knowledge-check wtk-lean wtk-plan wtk-plan-review wtk-qa wtk-qa-execute \
  wtk-qa-plan wtk-reuse-review wtk-setup wtk-ship wtk-test-audit \
  wtk-test-review \
  --agent '*' --copy --yes
```

Use `npx skills@latest list` to inspect the project installation. The full WTK set carries the
shared phase dependencies. WTK does not provide a package installer executable.

The full 16-skill WTK set is self-contained: its scripts, assets, and conditional references live
below the distributed skill directories.

**Runtime requirements.** The bundled validators and scripts need Python 3.9 or later, and `wtk-knowledge-check` needs Bun.
When one is absent, run the procedure manually and record that the validator was unavailable.

Retired package installer: see the [cleanup guide](CLEANUP.md).

## Updating an existing installation

Run from the project root:

```bash
npx skills@latest update --project
```

Updates follow each skill's recorded source and `ref`; they do not select the newest WTK GitHub
release or read this repository's `package.json` version. A tag such as `v2.0.1` or a commit SHA
in `skills-lock.json` pins that installation: updating it keeps the same revision. A branch ref
follows that branch; an absent ref follows the source repository's default branch. Committing the
lockfile alone does not pin a revision; the `ref` value does. Older Skills CLI versions may also
fail to clone a commit SHA with a "Remote branch ... not found" error; use `skills@latest`, then
reinstall from the unpinned source to advance beyond that revision.

If WTK remains on 2.0.x, inspect the `wtk*` entries in the project's `skills-lock.json`. To leave
a pinned revision, rerun the [complete install command above](#install-the-skills) with the bare
`antoniofulg/workflow-toolkit` source, without a tag, commit or `/tree/<ref>` suffix. This replaces
the recorded WTK source/ref and refreshes all 16 skills. Review the installed files and lockfile
diff, then commit them in the consuming project. Future updates follow the default branch.

For a global installation, use `npx skills@latest update --global`; its tracking file is
`~/.agents/.skill-lock.json` (or `$XDG_STATE_HOME/skills/.skill-lock.json` when configured).
A missing `skillPath` requires reinstalling through the current skill installer. Updating skills does not rewrite project
instructions, native agent files or old feature workflow snapshots; follow the release's breaking
change notes separately.

See the [Skills CLI documentation](https://github.com/vercel-labs/skills#readme) for installation
sources and update scope. Every WTK skill's frontmatter version is the toolkit release number, so an
installed skill names the release it came from.

## Optional project instructions

Installing a skill does not edit `AGENTS.md`, `CLAUDE.md`, `.gitignore`, project configuration, or
generated agent files. If a project wants automatic routing, it can add and own a short instruction
such as:

```markdown
Use the installed `wtk` skill as the entrypoint for workflow requests. Read the project's own
product context before product-specific work, then load only the references selected by the active
WTK phase. The project owns its instructions, configuration, tests, and delivery permissions.
The project owns this text; installing or updating WTK skills does not change it.
```

Invoke `wtk-setup` to assess an existing harness or set up project guidance. It groups source-linked
material rules by relevant area and asks **keep, change selected rules, retire selected rules, or
defer**, including existing guidelines rather than only gaps. Answers cover the named rule set;
unanswered rules stay unchanged and unresolved, neighboring rules/owners are preserved, and settled
questions are not repeated in the active interview. UI/UX and frontend includes journeys,
interactions and binding sources; specialists such as Frontend Craft remain optional selections.
Assessment is read-only; authorized setup applies settled guidance/local commits. Reuse existing
owners and locations (`docs/guidelines/` is only a proposal when none exists). Setup keeps root
routing small and does not install tools or run as an installation side effect.

Both feature paths read applicable project guidance and required driver instructions before
deriving criteria. [Project requirements](.agents/skills/wtk/references/project-requirements.md)
owns inheritance, one fresh non-author criteria review before dependent feature build, and
independent source/applicability discovery during final verification under every profile.
Additional specialists require a concrete coverage gap; bounded maintenance keeps its direct route, and a code fix follows fix verification.

Before delegated work, WTK states each stage's agent without asking. A routing table in your agent
instructions owns the choice; without one, the coordinating agent chooses agent, model and effort
per task. An agent you name overrides the choice. WTK requires no role, only that a verifier or
reviewer is a fresh session that did not write the work.
[Agent selection](.agents/skills/wtk/references/agent-selection.md) owns the rule. Skills supply
responsibilities; WTK never edits role files. Fresh checking sessions and handoffs use the current checkout.

Feature workflow state follows the [artifact lifecycle](.agents/skills/wtk/references/artifacts.md)
and remains project-owned. The Lean builder runs sequentially. By default, every feature runs Deep Review until `SHIP`
([review rounds](.agents/skills/wtk/references/review-rounds.md#deep-review-on-every-feature)). QA uses the project's selected adapter or a capable
available interface when none is selected. Remediation uses the fixed default `stall_attempts = 3`. When a route
snapshot is needed, `.specs/features/<feature>/workflow.json` stores each stage's role and resolved model/effort,
rationale and host limitations scoped to the feature and checkout.
Unchanged retries and resume reuse those choices.

Hosts differ in what they load. Some read instruction files only from the workspace root and its
parents and turn a large rule file into a pointer (Antigravity documents 24,000 bytes per file), so
a nested `AGENTS.md` is not always-on context there. Keep rules that must always apply in the root
file and treat nested instruction files as on-demand references.

## Recommended companion skills and tools

These are recommendations, not workflow dependencies or an exclusive list. Choose any tool or
companion that fits your project, including alternatives not listed here. WTK does not bundle,
install, configure or activate third-party tools merely because they are available.

Record adopted choices in the project's existing guidelines and route to those guidelines from
its root instructions. For each choice, name the responsibility, trigger/phase, tool or skill,
supported invocation, required access/data permissions and behavior when unavailable. A selected
tool must preserve WTK's proof, independence and delivery boundaries. `wtk-setup` can help record
these choices; it does not make the selection for you.

| Companion | Source | Use it when |
| --- | --- | --- |
| Ponytail | [dietrichgebert/ponytail](https://github.com/dietrichgebert/ponytail) | You want a deliberately minimal-code implementation style. |
| Frontend Craft | [antoniofulg/frontend-craft](https://github.com/antoniofulg/frontend-craft) | Discovery needs product, sales or growth strategy, or interface work needs grounded component reuse, interaction, accessibility, performance and technical SEO guidance. |
| Security lifecycle | [antoniofulg/security-lifecycle](https://github.com/antoniofulg/security-lifecycle) | The project needs dedicated threat modeling, secure implementation, review, or authorized pentesting skills. |
| Adaptive Guidelines | [antoniofulg/adaptive-guidelines](https://github.com/antoniofulg/adaptive-guidelines) | You want to turn recurring agent corrections into reviewable project guidelines. |
| Graft | [trailhq/Graft](https://github.com/trailhq/Graft) | You need checkout-local symbols, callers, or blast-radius pointers during exploration. |
| Graphify | [graphifyy on PyPI](https://pypi.org/project/graphifyy/) | You need an architecture map before tracing implementation details. |

Frontend Craft can supply commercial hypotheses during discovery, implementation precedents during
interface design/build, and reuse or rendered-review guidance during verification. Existing design
contracts remain authoritative, and a working interface does not prove a sales or conversion gain.
Its technical and commercial material have [different source terms](https://github.com/antoniofulg/frontend-craft#license-and-sources).

If you choose the security-lifecycle companions, this example installs its four phase skills.
Then reference the selected skills and their responsibilities in your project's security guidelines:

```sh
npx skills add antoniofulg/security-lifecycle \
  --skill security-spec security-threat-model security-implementation security-review \
  --agent '*' --copy --yes
```

`security-audit-coordinator` and `security-pentest` are separate opt-in skills for whole-codebase
audits and authorized runtime testing; see the [security-lifecycle README](https://github.com/antoniofulg/security-lifecycle#usage)
for their install options.

Repository inspection works without a graph product. Choose native search/symbol capabilities,
Graft, Graphify or another tool according to the evidence needed; no automatic build, version pin
or tool-specific context artifact is required by WTK.

Other optional tooling choices belong in the same project guidelines:

| Capability | Examples to consider | Project-owned choice |
| --- | --- | --- |
| Library documentation | [Context7](https://github.com/upstash/context7), official docs or another lookup service | Sources, version matching and permitted network access |
| Browser QA | [Playwright MCP](https://github.com/microsoft/playwright-mcp), host-native browser controls such as Orca or Maestri, or manual walks | Adapter, fixtures, evidence capture and unavailable-adapter handling; no fixed preference order |
| External review execution | An existing host runtime or a selected command runner such as Compozy | Supported provider/model/effort controls and the materialized job/output contract |
| PR access and publication | [GitHub CLI](https://cli.github.com/), a connected hosting integration or the provider's API | Repository access, review identity, publication permissions and batching limits |
| Analytics and errors | [PostHog](https://posthog.com/), [Sentry](https://sentry.io/) or the project's existing observability | Relevant queries, environment/release scope and sensitive-data access |
| Linting and type checks | Existing project scripts, configured linters and CI | Exact commands and selectors; a language manifest alone does not choose a tool |

Specialist workflow companions can supply deeper procedures when a project selects them:

| Companion | Source | Use it when |
| --- | --- | --- |
| `investigate-first` | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman/tree/main/skills/investigate-first) | An unclear failure or performance regression needs evidence-ranked hypotheses and a credible cause before editing. |
| `safe-refactor` | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman/tree/main/skills/safe-refactor) | Build or verification needs behavior-preserving extraction, consolidation or ownership changes, with the same proof before and after edits. |
| `test-audit` | Project-owned or portable adaptation of the selected skill | Checks, test authoring or review needs a value gate for distinct regressions, canonical test ownership, duplication or test-only seams beyond the `wtk-test-review` baseline. Broad suite audits remain separately scoped. |
| `migration` | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman/tree/main/skills/migration) | A project requires staged schema, data, API, configuration or dependency transitions with preservation, rollback and partial-failure evidence. |
| `verify-and-stop` | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman/tree/main/skills/verify-and-stop) | A validation-only request needs the smallest sufficient proof set and a clear stopping point. Required independent feature verification still applies. |
| `ci-speedup` | [pedronauck/skills](https://github.com/pedronauck/skills/tree/main/skills/mine/ci-speedup) | A project's GitHub Actions CI, deploy or release workflows are slow and need a per-job baseline, change scoping, parallel jobs, caching or sharding that verify the same things. Which tests can be cheaper stays with `wtk-test-audit`. |
| `writing-for-agents` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents) | Skills or agent instructions need clear triggers, progressive disclosure and one owner per rule. |
| `convert-documents-to-markdown` | [firecrawl/anydoc](https://github.com/firecrawl/anydoc/tree/main/skills/convert-documents-to-markdown) | Discovery or planning inputs arrive as Office documents, spreadsheets, presentations or PDFs. Check conversion fidelity against the original; hosted OCR requires permission to send the document. |
| `humanizer` | [blader/humanizer](https://github.com/blader/humanizer) | Product documentation, proposals or release prose needs natural wording while preserving facts, technical terms and source attribution. |

Use `wtk-setup` to bind selected companions to planning, build and verification responsibilities.
WTK's shared reuse, test and validation rules remain the baseline when no companion is selected.
Discover identifies a refactor, test-quality or migration need and carries its constraints into the
plan; the specialist supplies the relevant execution procedure.

Before adopting `test-audit`, replace its OpenClaw-specific runner, review and PR instructions with
the consuming project's commands. Project rules govern compatibility, test removal and delivery:
a companion cannot authorize deleting tests to pass a gate, preserving obsolete interfaces against
project policy, or performing an unapproved destructive migration stage.

For product and decision documents, TLC's
[`tlc-prd`](https://github.com/tech-leads-club/agent-skills/tree/main/packages/skills-catalog/skills/%28development%29/tlc-prd),
[`create-rfc`](https://github.com/tech-leads-club/agent-skills/tree/main/packages/skills-catalog/skills/%28creation%29/create-rfc), and
[`create-adr`](https://github.com/tech-leads-club/agent-skills/tree/main/packages/skills-catalog/skills/%28creation%29/create-adr)
are optional authoring companions. Adopt one in project guidelines if useful, choose another, or
use the project's own templates and conventions. Project language, location and approval rules
take precedence. No additional WTK skill or companion installation is required.

## The workflow

The public hierarchy is `Feature -> Slice -> Check`:

1. `wtk-discover` shapes an idea or investigates a product signal when the problem or boundary is unclear.
2. `wtk-lean` records the reviewed plan and proof-backed checks.
3. One builder implements whole slices sequentially and commits each coherent slice.
4. One fresh Verifier checks the complete feature range independently.
5. Deep Review runs on every feature until its verdict is `SHIP`.
6. QA and delivery run only when their changed surface and project policy require them.

The feature artifacts are `.specs/features/<feature>/request.md`, `plan.md`, `checks.md`, and `verification.md`.
The project decides its validation command, provider route, QA adapter, and delivery authority.

Feature approval is separate from execution settings: record who approved which revision and scope
in the native plan/task `## Approval`, in the receiving turn, as
[construction constraints](.agents/skills/wtk/references/construction-constraints.md#native-feature-approval)
describes. Lean's `validate_checks.py` refuses a feature with no `request.md`, whose receipt has no non-empty
`Decision`, or whose `plan.md` has no `## Plan review` receipt. A plan with no open question and no
one-way door is built without a stop only when implementation was requested and no explicit approval
is outstanding. The Verifier checks `Decision: proceed - no open question` against those conditions
or verifies the user's actual decision. Local edits/commits do not authorize remote delivery.

Live recovery records decisions immediately, dispatch intent before send, and actual host identity
after send. Coordinators reconcile host status/reports before waiting, retrying or replacing work;
uncertain ownership blocks duplicate dispatch. Builders report and stop; the coordinator dispatches
the independent Verifier.

For `ui` verification, visual-fidelity rows explicitly name source/revision and scale, implementation
revision, screen/state, viewport/scroll, environment including runtime and scale, separate local
reference, full-page and viewport paths, comparison and result. Relative capture paths resolve beside the report.
The completion gate rejects missing provenance/files; non-UI profiles need no captures. Render at
the contracted viewport: resizing/cropping another viewport's image is not proof. Structural
acceptance still requires independent image inspection, fidelity judgment and interaction reproduction.
Refresh affected evidence when source/render inputs change; reuse unaffected evidence only with an
explicit input-equivalence reason, not blanket invalidation for every HEAD change.

Discover can use available PostHog analytics, Sentry issues, logs and support reports to establish
impact and compare remedies. It resolves connected tools and relevant analysis skills, reads only
the evidence needed for the question, and checks hypotheses against the repository. Missing tools
or tracking remain explicit gaps. A bounded bug uses focused diagnosis; an unresolved product or
architecture choice uses discovery. No provider connection or separate PRD is required. See
[discovery evidence](.agents/skills/wtk-discover/SKILL.md#evidence).

## Choose the artifact

Use documents for the questions the work still needs answered. A feature does not need a PRD, RFC,
ADR and separate technical design in sequence. An existing approved PRD feeds discovery only for
unresolved shape, or planning directly when the shape is settled; confirmed product questions and
build decisions are carried forward. An artifact-only request stops at that document.

| Artifact | Use it when | Owner and location | Retention |
| --- | --- | --- | --- |
| PRD | Product problem, success measures, boundary or journey needs agreement | Project product owner; existing product-document location, or `.prd/<slug>.md` with TLC's default | Keep useful product intent in maintained product docs; preserve business measures for outcome review |
| RFC | A consequential proposal needs alternatives compared and stakeholder agreement | Project decision owner and approvers; existing proposal location, or proposed `docs/rfcs/` for a new convention | Preserve the outcome and links under the project's documentation policy |
| ADR | A significant architectural choice needs lasting rationale | Project decision owners; existing ADR directory or log, or proposed `docs/adr/` for a new convention | Preserve history; supersede with linked records |
| Technical design | A separate system design review is needed | Project engineering owners; existing design-document location | Maintain current design facts when they outlive the feature |
| Lean plan, checks and verification | A decided feature needs reviewed shape and proof | Planner, builder and independent Verifier; `.specs/features/<feature>/` | Keep through verification and required promotion, then remove the exact feature directory |

WTK resolves the decision store from project instructions and existing records. Lean uses
`.specs/STATE.md` only when no other decision convention exists; with another decision store,
`STATE.md` keeps handoff only. Planning, checks, implementation and verification follow applicable
accepted decisions from that store. Feature cleanup preserves lasting decisions and useful source
documents. See [artifact ownership and lifecycle](.agents/skills/wtk/references/artifacts.md).

## Development

This repository is the source pack and maintainer checkout. Run the focused skill proofs with:

```bash
bun run test          # Bun contracts and Node distribution tests
bun run test:python   # Python workflow and validator suites
```

The source checkout keeps skill tests and local development helpers; an installation carries only
the skill directories.

## Provenance and license

Project-owned WTK skills are MIT or CC BY 4.0 as declared in their frontmatter. `wtk-lean` retains
its Tech Leads Club attribution in [its notice](.agents/skills/wtk-lean/NOTICE.md). The project-owned
adaptations are maintained by Antonio Fulgêncio; `wtk-deep-review` and the QA skills were inspired by
[Pedro Nauck's skills](https://github.com/pedronauck/skills/tree/main/skills/mine), and `wtk-plan-review`
by his `spec-peer-review`; the integrated Lean route by [Tech Leads Club](https://github.com/tech-leads-club/agent-skills/tree/main/skills).
Optional companion projects retain their own licenses and provenance.
