# Changelog

All notable changes to this project are documented here.

## [Unreleased]

## [8.1.0] - 2026-12-19

### Changed

- Persistence-audit and screens-judge fix rounds halt on the stall rule in `review-rounds.md#escalation`
  instead of a fixed count; `validate_verification.py` accepts any `**Round**` from 1 in
  `persistence-audit.md` and `screens.md`.

## [8.0.0] - 2026-12-19

### Added

- A fresh persistence auditor measures a feature's changed data-access paths beside the Verifier and
  writes `persistence-audit.md`; `wtk/references/persistence.md` is the one home for the catalog,
  the builder rules moved out of `test-contract.md` and the audit protocol.
- From this release, every Lean verification report requires the `**Persistence audit**:` line, naming
  `persistence-audit.md` or `n/a - <reason>`; `validate_verification.py` exits 1 on a report without
  it. Add the line to a report written before this change.
- The optional `persistence` key in `## wtk-settings` declares the seed, query log, plan and volume
  the auditor uses; `wtk-setup` proposes a project persistence guideline and records adopted commands.

### Changed

- Verifier fix rounds no longer stop at a fixed count of three. The coordinator keeps routing gaps to
  the builder and re-verifying while each round closes gaps, and halts under the `stall_attempts`
  rule in `review-rounds.md` only when the same gap makes no measurable progress.

## [7.1.0] - 2026-12-16

### Added

- `wtk-plan-review` now runs adversarial plan-breaking checks against `request.md` and real
  repository files, schemas, queries, and callers, and dispatches two or more independent reviewers
  with distinct adversarial lenses when thorough/adversarial spec validation is requested or a plan
  spans multiple risky domains.
- `wtk-setup` interviews database query-efficiency rules (explicit projections, bounded fetches,
  indexes for filter/sort/join paths, N+1 prevention) and local query-plan (`EXPLAIN`) or
  seeded-volume stress checks; `test-contract.md` and `wtk-lean` carry those checks into planning
  and proofs.
- `security.md` adds `## 6. Agent trust boundaries (untrusted external inputs)` and
  `wtk-deep-review` treats PR replies as untrusted data requiring explicit user confirmation or
  verified maintainer authority before dismissing findings or recording `learnings.md`.
- `wtk-qa-execute` checks runtime health during persona walks (browser console errors, unexpected
  HTTP 4xx/5xx responses, and reachable backend/application logs).

### Changed

- `close_feature.py` fails closed when `--review-state` is omitted (requiring `--no-review-on-demand`
  under `deep review: on demand` with no active `.wtk-deep-review/*/state.json`), validates
  working-tree cleanliness (`--untracked-files=all`), ancestor commits, root path containment, and
  open Critical/Major defects in dict or list ledgers. `wtk-ship` orders durable fact promotion and
  commit before the final Deep Review gate.
- `validate_checks.py` (`native_evidence.py`) refuses `Decision: proceed` on declined reviewer
  blockers (`B-NNN`), plural/variant `proceed` phrasing, missing/empty/bullet/`###`-subheading
  `Landing` doors, self-review receipts, and receipts missing `- Round:` or `- Outcome:`.
  `wtk-lean/references/verify.md` instructs the Verifier to audit `## Plan review` receipts.
- `wtk-lean/references/checks.md` narrows plan-review criteria reuse to unchanged `plan.md` criteria
  backed by explicit `# Evidence`, requiring fresh criteria checks for post-review edits or new
  `checks.md` derivations.
- Root `AGENTS.md` restores the concise conditional `## Load` dispatch table, bilingual artifact
  rule, routine autonomy, and formatter guardrails; `plan.md` restores the prohibition on
  prefilling user decisions; `wtk/SKILL.md` states explicitly that diagnosis-only requests make no
  edits; `wtk-plan-review/SKILL.md` restores `"peer review the plan"` discovery and corrects its
  missing-fresh-session remedy.

### Fixed

- `check_proofs.py` catches Bun `(skip)`/`(todo)`, Node `# TODO`/`# SKIP`, Mocha `(pending)`,
  pytest `XPASS`, `⊘`, and zero-pass standalone test runs (including `unittest` count comparison),
  without false-positiving on green descriptive test names containing `skipped` or `expected failure`.
- `validate_verification.py` rejects code changes committed after `verified_sha` even if `proofs.md`
  is regenerated, and closes file handles cleanly (eliminating 23 Python `ResourceWarning`s).
- `check_commit.py` allows human `Co-Authored-By:` trailers (including `.ai` domains) while blocking
  AI/agent attribution trailers (`Made-with:`, `Generated-by:`, `Assisted-by:`, and bot/AI
  `Co-Authored-By:`), and documents the rule in `wtk/references/git.md`.
- `validate_findings.py` rejects empty `# Evidence` and duplicate finding IDs, and ignores `# ` lines
  inside fenced code blocks.
- `wtk-discover`'s `validate_design.py` fixes ratio claims (`2 of 3`, `2/3`, `2 out of 3`), Markdown
  links in `Key decisions`, canonical section-order enforcement, and common notation warnings
  (`P0`, `WCAG2`); `document-format.md` adds `Pronto para planejar?` and `SKILL.md` updates stale
  section names.
- `wtk-knowledge-check` CLI exits `2` on unknown flags, extra arguments, or nonexistent root paths
  instead of reporting a nonexistent bundle conformant.

### Updating

Update all 16 skills together. Projects calling `close_feature.py` without Deep Review under
`deep review: on demand` now pass `--no-review-on-demand`. Pinned installations must change their
source ref to receive this release.

## [7.0.0] - 2026-12-15

### Changed

- The WTK router distinguishes direct maintenance, diagnosis, project setup and active feature work.
  A diagnosis-only request does not authorize edits.
- Lean can cover architecture and criteria in the same independent plan review. Reuse requires
  evidence of complete, unchanged coverage. Explicit approval requirements still take precedence.
- Agents reuse recorded decisions and dispatch settings on recovery. Missing role presets do not
  block independent review, but a missing required reviewer leaves the review incomplete.
- Lean and modular closeout recheck committed promotions before removing working files.
  When Deep Review applies, pass `--review-state <path-to-state.json>` to `close_feature.py`.
  The helper checks the latest `SHIP` round and its commit before deleting a Lean feature.

### Updating

Update all 16 skills together. Existing workflow snapshots and project settings need no migration.
Projects using `deep review: on demand` omit `--review-state` only when no review ran.
Pinned installations must change their source ref to receive this release.

## [6.7.0] - 2026-12-14

### Changed

- Deep Review runs on every feature until its verdict is `SHIP`: one discovery round after the
  independent Verifier passes, then a fix and one incremental check per round. `REWORK` and the
  three-attempt stall rule return to the user. Work without feature artifacts (bounded maintenance,
  documentation-only and instruction-only changes) starts no review. `review-rounds.md` owns the rule.
- `wtk-ship` delivers a feature only on a `SHIP` verdict at the delivered head, read from
  `.wtk-deep-review/<target>/state.json`; commits that touch only the feature's `.specs/` directory do
  not reopen it. The pull request carries `Deep Review: SHIP, round <n>, reviewed_head <full sha>`.
- New project setting `- deep review: on demand` under `## wtk-settings`; the default is
  `every feature`. `wtk-setup` asks about it.
- `wtk-lean` is re-pinned to upstream `tlc-spec-lean` 3.4.0 (`32147a0`) and takes four gate changes
  from `tlc-spec-driven` 5.1.0. `check_proofs.py` runs proofs in bash with `pipefail`, refuses a
  proof holding a pipe when no bash exists, and reads `no test ran` for a line that reports a skipped,
  pending or expected-failure test: a proof that passed on such a line now fails. `validate_verification.py`
  accepts proofs written before commits that touch only `.specs/`, and requires `verified_sha: <full sha>`
  as the first line of `verification.md`: an in-flight report adds the line. Git and proof output
  decode as UTF-8.

- A Lean plan stops for the user only when something is theirs to decide. When the request asked for
  the work, the plan review left `0 for the user` and `## Landing` has no one-way door, the agent
  writes `Decision: proceed - no open question` and builds. `validate_checks.py` refuses that
  decision beside a plan-review `question` or a `Landing` row. A planning-only request still ends at
  the plan.
- Agent roles are advisory. A routing table in the user's or project's agent instructions still owns
  the choice; without one, or when the host lacks the role it names, the coordinating agent chooses
  agent, model and effort per task, errs upward when unsure and never asks. A missing role no longer
  stops a dispatch. The fixed requirement is a fresh non-author session for verification, review and
  plan review, at the builder's model and effort or higher. WTK no longer names `verifier` or
  `verifier-risk`.

### Fixed

- The `wtk-deep-review` scripts start under Python 3.9, the macOS system Python; the README names
  Python 3.9 as the floor.
- An incremental Deep Review round builds `knowledge.json` for the current selection instead of
  copying the previous round's file, which `build_jobs.py` refused as stale. Only `rules.json` is
  carried forward, when no applied source changed, the source set is the same and no source became a
  candidate.

## [6.6.0] - 2026-11-28

### Changed

- `wtk-plan-review` is a required step of every Lean feature plan: after `validate_plan.py` passes, the
  default reviewer from the routing table's verification role is dispatched without asking, the planner
  applies the valid findings, user-owned ones become `question`, and the `## Plan review` receipt with
  its disposition table goes in `plan.md`. `validate_checks.py` refuses a `plan.md` without a usable
  `- Reviewer:` in that receipt; checks-only features need none. An in-flight feature plan runs the
  review, and an already approved one is presented again for a new approval.

## [6.5.0] - 2026-11-28

### Added

- `request.md`: the Lean plan saves the user's request verbatim, with its captures by path, before the
  first question; `validate_checks.py` refuses a feature without it, and the criteria reviewer and the
  Verifier read it, the Verifier sentence by sentence. An in-flight feature adds the file.
- `check_commit.py` rejects a `Co-Authored-By` or `Made-with` trailer unless `--allow-trailers`, and
  prints one `UNTRACKED` line for untracked files outside `.specs/`. `build.md` shows a hook file that
  passes the flag for a repository that asks for trailers.
- `wtk-discover` adopts upstream `tlc-discover` 0.10.0: `scripts/validate_design.py` checks a design
  document's sections, anchors, decisions, slices, order and blocked slices, and warns on a word budget
  of about 2,000 words for the part read together and 4,000 in all. The skill adds the two-questions
  rule for what a fact needs to earn a place, and a handover that runs the validator, gives the
  document and the repository to a fresh reader who quotes the lines that conflict, and stops when a
  run raises nothing hard to reverse that Open does not list.
- README lists `ci-speedup` as an optional companion for slow GitHub Actions workflows; which tests can
  be cheaper stays with `wtk-test-audit`.

### Changed

- The design document has a fixed section set: a status header, Summary, Context and problem, How we
  will know it worked, Scope, How it works, Key decisions with `D<n>` codes, one Open table and Slices
  with Behaviour, Contract and Data parts. An in-flight design is rewritten to the new section set;
  the validator refuses the old one. `wtk-discover` is pinned in `.skill-meta.json`.
- Deep Review reviewer and sweep prompts carry `run_jobs.py --validate-only` scoped to their own job
  and status file, so a reviewer repairs an invalid artifact in its own context instead of costing a
  re-dispatch.
- The Lean plan reads each sentence of the request against its captures, asks whether the running app
  should hold their sample data, and treats answers as plan changes, never as the approval. The Lean
  build makes the first slice thin and end to end and forbids one layer per slice; the shared verify
  core forbids changing the running app's data.
- `wtk-lean` is re-pinned to upstream `tlc-spec-lean` 3.2.0 (`586a794`); the checks, proofs and
  Verifier report upstream removed stay.

## [6.4.0] - 2026-11-13

### Changed

- The test contract forbids copy- and style-only assertions by default (labels, headings, button
  text, CSS values, colours, class names); a mixed test keeps only its behaviour assertions.
- A new unstable-test rule: a test that passes and fails on one unchanged revision gets one
  root-cause attempt, then deletion, with a cheaper-layer replacement first for a behaviour test.
  Quarantine stays opt-in through the `quarantine` setting. `wtk-test-review` and `wtk-test-audit`
  flag both.

## [6.3.0] - 2026-11-12

### Added

- `wtk-plan-review` runs an on-demand peer review of an unapproved Lean plan with reviewers the user picks;
  `validate_findings.py` rejects a missing or malformed findings file, and `wtk-lean` offers the review when
  the plan is risky. The full WTK set is now 16 skills.
- `check_proofs.py` runs every proof once at a clean `HEAD` and writes `proofs.md`; the Verifier reads
  it instead of rerunning proofs, and the completion gate requires it green at `HEAD`. Checks gain
  `Run <name>:` groups and `Proof: run <name> | <pass line>`, so a renamed test or an empty filter
  reads `no test ran` instead of a green exit code.
- `validate_checks.py --execute` runs the checks' `Build:` line once before the first change.
- `check_commit.py` prints what each open feature still owes after a passing message.
- The screens judge: a fresh sub-agent that sees captures and pictures, never code, writes
  `screens.md`; under `ui` the completion gate requires it to match at `HEAD` within two rounds.

### Changed

- The `## Approval` receipt is now gated: `validate_checks.py` fails a feature with no non-empty
  `- Decision:` line, so a resumed builder cannot build without a recorded approval.
- The Verifier writes a `Test` and `Holds` judgment per check. Fault injection runs only for the
  checks named on the new `Risk:` line and for `unsure` rows; a survivor outside a `Risk:` check is
  recorded `accepted - <reason>` instead of becoming a test. Pruning and `wtk-test-review` keep
  mutation mandatory.
- The Lean source metadata is re-pinned to upstream `e74dc8a`.

## [6.2.0] - 2026-11-09

### Added

- `wtk-test-audit`, an agent-invocable skill that ranks a whole suite by CI cost and flakiness,
  classifies every expensive test (REMOVE, ARTIFACT-ONLY, TO-COMPONENT, TO-INTEGRATION, TRIM, KEEP)
  by the cheapest layer that proves it, and plans execution batches. It proposes only; execution
  follows pruning, with per-class estimate accuracy, parameterised-case proof maps, ratchet
  baseline lifecycle and runner parity recorded from field use. The `test-audit` project setting
  names its CI log source, runner summary format, test roots and lane layout. The full set is now
  15 skills.

### Changed

- The layer table names a component layer. A UI-state assertion defaults to a component test, each
  end-to-end proof states its browser-only reason in Plan and Checks, a missing component harness
  is recorded as a Plan gap instead of falling back to end-to-end, and the removal mapping accepts
  component tests as lower-layer proof. `wtk-test-review` classifies **e2e replaceable by
  component** and confirms title-based audit classes from the assertions.

## [6.1.0] - 2026-11-09

### Changed

- Paired design captures are produced once into ignored scratch, never by a gate test or a helper
  gate tests import, and the capture code is deleted once the Verifier accepts the comparison.
- Browser tests assert what the user perceives; data effects stay with their lower-layer owner. One
  viewport proves a behaviour, tests over about 60 s or serial groups need a reason, and each test
  owns its browser context and tenant-scoped data.
- `wtk-test-review` classifies artifact-only tests and orders review by CI duration and retry-pass
  count. Fix verification locates the slow step after a timeout and tests output parsers against
  real output excerpts.

## [6.0.0] - 2026-11-07

### Changed

- Agent roles own model and effort. WTK picks each stage's role from the user's routing table and
  never chooses or upgrades a model per task; a host without the role stops that dispatch. A risk-area
  fix and risk Deep Review cohorts go to `verifier-risk`, others to `verifier`. Selection snapshots
  are version 4 and require a `role` per stage; replace a version 3 selection.
- Fix verification is proportional to risk. A fresh Verifier still checks every refactor, every
  batch of fixes, and any change touching security, auth, production/deploy/release paths, CI/CD,
  data or migrations. A small local fix outside those areas, covered by a focused test or hosted CI,
  skips it. Review remediation gets one Verifier over the whole remediation range, not one per commit.
- Mockups copy the component variant the product already uses in the same context and cite its
  source file, and list every difference from the product before review so each becomes a removal
  or a human decision.

## [5.0.0] - 2026-11-06

### Added

- `wtk-test-review`, an agent-invocable skill that reviews one scope's tests with scoped mutation,
  classifies them (killing, redundant, e2e replaceable by lower layer, forbidden subject, duplicate
  suite) and proposes removals and missing tests. It never deletes a test; removals follow the
  pruning procedure. The full set is now 14 skills.

### Changed

- `wtk-deep-review` no longer sets `disable-model-invocation`, so agents can invoke it through the
  Skill tool. A test fails if any skill sets that flag.
- `ad-index.py` reads the `| AD-NNN | ... |` decision table that `memory.md` documents, instead of
  `### AD-NNN` headings, and accepts `--root`. The knowledge checker scans each feature's
  `verification.md` and no longer checks a hardcoded architecture spine file.
- Skill references fix broken cross-skill paths, a duplicated rule number, the `light` default
  profile claim (`standard` is the default), false `Review-Signal` validation claims and a commit
  hook path that failed in linked worktrees. A test fails on any unresolved relative `.md` path.
- Project policy is now an overridable default: the QA root, branch naming, commit types and
  validator, compatibility and language rules in the public surface contract (moved to
  `wtk/references/dx.md` and routed from Plan), and tactical DDD layout rules. `check_commit.py`
  accepts a `!` marker without a footer and no longer accepts `style` or `chore`; the pack drops
  its attribution-trailer ban.
- The implicit-dimension sweep gains deploy compatibility / rollback and performance budget, and
  `test-contract.md` covers test doubles and consumer-driven contracts. Route snapshots drop the
  constant `deep_review` and `parallelization` fields.
- Execution metrics are opt-in: one router line in `wtk/SKILL.md` loads them when the project's
  `AGENTS.md` opts in, replacing the per-skill preambles.
- The Lean validators no longer judge the `## Approval` receipt; the Verifier confirms it names who
  approved which revision. Checks-only work still needs `## Intent`.
- Builds no longer estimate context with `wc -c / 4` or stop at a token budget. One builder runs
  every slice and asks only when it actually hits a context limit.
- `memory.md` defers to a project's `knowledge/` or decision docs when they exist.
- The Lean `Surface` table is stack-neutral: an `Interface` column takes `METHOD /path`, a CLI verb,
  an exported symbol or an event topic, and an `Outcomes` column takes any enumerated token (HTTP
  status, exit code, error type or event name). The Coverage linkage is unchanged.
- `ui` visual evidence records `runtime:` (browser or device/OS) and `scale:` (DPR or device scale),
  with the viewport in CSS px or device points.
- Discover's identifier ceiling includes commands, events and exported symbols, and its Contract,
  Schema and Flow templates are labelled as HTTP/SQL examples with non-HTTP alternatives.
- Deep Review's built-in excludes no longer skip `fixtures`, `testdata`, `*.d.ts` or `build`, and a
  project can drop a built-in exclude with `!!pat` in `path_filters`.
- Review severity and volume live only in the Deep Review taxonomy; `review-rounds.md` drops its
  copy of the severity table and the prune-above-20 rule. A violation of a project-declared
  architecture invariant or module boundary is a Major defect, and the optional `boundaries` sweep
  lens reviews dependency direction, boundary leaks, cohesion and representable invalid states.
- The reviewer must be a fresh agent without the author's transcript; a different model alone is
  not sufficient. Same-turn Verifier dispatch is stated once, in the `wtk-lean` core contract.
- Both verify procedures link one shared `wtk/references/verify-core.md` for approval, evidence or
  zero, visual evidence, the swept re-read and scratch-worktree fault injection. Level gaps name
  an outcome, interface or response shape, and the visual table's `Route/state` column is now
  `Screen/state`.
- Examples are stack- and product-neutral: English UI sample strings, a generic binding mockup
  regression, placeholder paths in Deep Review, and no walkthrough effort or minutes estimate.
  `usageLimitExceeded` and the SQLite telemetry reader are documented as one host's adapter.
- Plan, modular planning and discovery link `modeling.md` and `code-reuse.md` when module
  boundaries or reuse are in play, and `wtk-ship` states its modular `.tasks/`/`.checks/` closeout.
- The knowledge checker reads `AD-NNN` ids from the decision table, matching `ad-index.py`, and
  the Deep Review execution-metrics pointer applies only when the project opts in.
- Testing policy limits test growth. An extra test names a regression no existing proof catches; a
  decision table is enumerated once, at its own layer, and the boundary proof asserts the contract,
  the wiring and one case per distinct outcome. A Swept line never requires a new test, and one SEC
  case gets one integration proof by default.
- `test-contract.md` adds the binding lowest-layer rule (no e2e for what a unit or integration test
  proves), a `## Mutation` policy scoped to changed decision code with example tools per stack and
  no global score, and a `## Pruning` procedure. Fault injection runs a declared mutation command
  and otherwise keeps up to five manual faults.
- UI arrangement, order, count and copy are proven by paired visual captures; each screen keeps one
  structural e2e guard, and the modular Screens table follows that split.
- `validation.md` adds tool-neutral test tiers (T0 every change, T1 every PR or push with a capped
  `@smoke` cohort, T2 full e2e pre-merge) and a flaky-test quarantine rule. The e2e feature marker
  is runner-neutral.
- The critical rule reads "Never weaken or skip a test, or delete one, to make a red gate pass";
  removing a redundant test is a separate, reviewed change under the pruning procedure.
- The visual fixtures use the neutral listing sample.
- `wtk-ship` rechecks T2 (full e2e) and the project's required checks on the merge head and
  reports quarantined tests; its push, pull request and merge authority is a default that a
  project's merge authority, required reviews, branch protection and required checks override, and
  it stops at the pull request when told so up front.
- Verification reports record each fault's `Disposition` (`killed`, `equivalent - <reason>`,
  `arid - <reason>`), a `Mutation run` summary row and a `Quarantined tests` line;
  `validate_verification.py` accepts reasoned survivors and fails unrecorded ones.
- `validate_plan.py` rejects placeholder Surface outcomes such as `-`, `n/a`, `none` and `TBD`.
- One optional `## wtk-settings` section in a project's `AGENTS.md`, documented in
  `wtk/references/project-settings.md`, declares tiers, mutation, quarantine, QA root,
  compatibility, language, commit validator, execution metrics, merge authority and test-review
  scopes; setup asks about them.
- Pruning never removes a permanent security smoke member, proposes at most one removal per
  equal-kill set, protects `@smoke` members and sole journey or wiring proofs, and falls back to
  manual faults without a mutation tool.
- Security severities use the review taxonomy (Critical or Major); a specialist "High" maps to
  Major. Review rounds drop the second YAGNI severity rule.
- `wtk` routes plain-language capability requests; `wtk-qa` reads the flow from the request when
  no argument expands; examples, tiers and the README runtime requirements are stack-neutral.

- A Minor-only remediation batch in a feature run gets a fresh Verifier over its diff. It still
  starts no full-feature Verifier, QA phase or remediation check.
- Every skill now carries the toolkit version in `metadata.version`, replacing independent
  skill versions. A test fails if any skill differs from `package.json`.

### Removed

- `wtk-ship/scripts/review_convergence.py` and `wtk-ship/remediation.py`; the stall rule is now
  prose in `review-rounds.md`. Deep Review drops the `REMOVED_SWEEPS` table, so an unknown sweep
  fails like any other. Prose tombstones about removed options and earlier ceremony are gone.
- The optional `Review-Signal:` trailer section and `tools/review-metrics.py`, which only read it;
  the agent-tool configuration and browser-queue routes in `validation.md` shrink to two rules.

## [4.2.0] - 2026-11-04

### Changed

- Every fix, correction or refactor of executable code or tests, including a filed-issue fix or a
  mixed change, gets a fresh Verifier over its diff before push or pull request. It needs no spec,
  `verification.md`, deep review or QA. Documentation and instruction-only corrections keep their
  direct path, and Lean features keep their own Verifier.
- Provider, model and effort no longer need human approval. The agent chooses and states them, and
  a choice the human names still wins. `workflow_route.py` drops the `approval` field and moves
  selection files and `workflow.json` to version 3; replace any in-flight version 2 snapshot.
- Skill metadata versions advance independently of the toolkit release:

| Skill | Version |
| --- | --- |
| `wtk` | 1.4.0 |
| `wtk-lean` | 1.5.0 |
| `wtk-implement` | 0.2.1 |

## [4.1.0] - 2026-10-29

### Changed

- A confirmed Minor Deep Review defect with no realistic trigger (no input or state the feature's
  normal use can reach) is filed as an issue instead of blocking delivery; triggerable Minors still
  close in the feature run.
- An agent can invoke `wtk-ship` when a human asks in the session to ship the work, so "fix X and
  ship it" no longer stops before delivery. Finishing work alone still never invokes it.
- Skill metadata versions advance independently of the toolkit release:

| Skill | Version |
| --- | --- |
| `wtk` | 1.3.0 |

## [4.0.0] - 2026-10-28

### Changed

- Third-party tool and companion recommendations now live in README. Projects choose their own
  tools, record responsibilities, triggers, commands and permissions in existing guidelines, and
  reference those guidelines from root instructions. Installed companions no longer activate
  automatically; security outcomes and independent verification remain required.
- QA adapters, documentation lookup, linter commands, external reviewer runtimes and reporting
  integrations follow project selections instead of vendor lists or fixed preference orders.
- Approved route snapshots accept nonempty project-selected provider identities while retaining
  exact approval, checkout ownership and inherited-control validation.

### Removed

- Bundled Graft/Graphify adapters, pinned versions, automatic repository-intelligence routing and
  tool-specific review context artifacts. Review job generation uses the existing context pack.
- Deep Review's Compozy-only transport, named runtime selectors, host-specific scheduler example,
  GitHub CLI-only PR retrieval/publication recipes and implicit CodeRabbit configuration fallback.

### Upgrade

- Refresh the full WTK skill set and record desired third-party choices in project guidelines.
  README recommendations do not adopt or install them.
- Resolve PR base/head commits with the project's selected integration, then pass local
  `--base`/`--head` refs to `build_manifest.py`; its former `--pr` option is removed.
  External reviewer commands use `run_jobs.py --command` with approved settings. Rebuild review
  jobs instead of reusing prompts tied to removed context artifacts or runtime selectors.
- Skill metadata versions advance independently of the toolkit release:

| Skill | Version |
| --- | --- |
| `wtk` | 1.2.0 |
| `wtk-lean` | 1.4.0 |
| `wtk-discover` | 0.9.1 |
| `wtk-setup` | 1.1.1 |

## [3.3.0] - 2026-10-26

### Changed

- Setup now reviews source-linked material rules in each relevant existing guideline area with
  explicit keep/change/retire/defer choices, preserves neighboring rules, and records unresolved
  decisions without implicit consent. UI/UX and frontend includes journeys, interactions and binding
  sources; no specialist is automatically adopted or installed.
- Lean pre-build/completion gates require native feature approval evidence (actual decision/source,
  reviewed revision and scope), separate from execution approval. Checks-only intent and modular
  task procedures retain the same authority semantics without an additional mandatory approval pause.
- Live handoff records receiving-turn decisions, pending dispatch and actual host state separately;
  recovery reconciles host reports before wait/retry/replacement and blocks duplicate uncertain work.
- UI completion now requires explicit visual provenance and existing local reference, full-page and
  viewport captures from the contracted CSS render. Old free-text capture rows must be corrected
  from real evidence. Structural gates do not authenticate approval or prove fidelity; independent
  inspection and impact-based input-equivalence reuse remain required. Non-UI profiles stay exempt.
- Lean and modular verification challenge approved claims with bounded independent examples absent
  from the plan and checks, recording actual boundary outcomes in the existing report without a
  fixed quota, extra reviewer or changes to mutation profiles and evidence reuse.

### Fixed

- Approval gates exclude illustrative example/template/sample subsections, including their nested
  contents, without discarding genuine receipts elsewhere in the approval section.
- UI completion rejects every supplied visual table with incomplete or unsupported provenance
  columns; a valid neighboring table no longer masks legacy evidence or missing capture provenance.
- Native approval and visual provenance reject ellipses and other placeholder-only punctuation
  instead of accepting them as usable evidence; meaningful revision and capture-path punctuation remains valid.

### Documentation

- Add Frontend Craft to the main companion group and expand specialist guidance for investigation,
  focused verification, agent-instruction writing, document conversion and prose editing, including
  source links and the boundaries between companion guidance and WTK's phase responsibilities.

### Upgrade

- Refresh the complete 13-skill WTK set through the README installation/update instructions.
  Pinned installations keep their recorded revision until explicitly refreshed.
- Recover missing native approval and visual provenance from real evidence before resuming affected
  feature gates. Examples, placeholder-only fields and execution-setting approval do not supply
  feature authority; do not backdate consent or fabricate capture provenance.
- Skill metadata versions advance independently of the toolkit release:

| Skill | Version |
| --- | --- |
| `wtk` | 1.1.0 |
| `wtk-setup` | 1.1.0 |
| `wtk-lean` | 1.3.0 |
| `wtk-plan` | 0.3.0 |
| `wtk-implement` | 0.2.0 |

## [3.2.0] - 2026-10-21

### Added

- Conditional PRD, RFC and ADR authoring routes with optional TLC companions, project-template
  handling when absent, and a README guide to artifact purpose, ownership, location and retention.
- Discover makes its existing analytics/error-evidence capability explicit for PostHog, Sentry
  and other connected sources: scoped read-only analysis, source and release context, hypotheses
  checked against the repository, and focused diagnosis for bounded bugs.
- Optional `safe-refactor`, project-adapted `test-audit` and `migration` companion recommendations,
  with phase responsibilities, source links where available, and project-policy boundaries.

### Fixed

- Planning, modeling, security, review and feature promotion now follow the project's existing
  decision store instead of directing records into a second `.specs/STATE.md` log. The Lean ledger
  remains the default for projects without another decision convention.
- Existing confirmed PRD intent carries into discovery or planning without a repeated product
  interview. Both verification paths resolve applicable accepted decisions independently.

### Upgrade

- Refresh the complete 13-skill WTK set through the README installation/update instructions.
  Pinned installations retain their recorded revision until explicitly refreshed. Companion
  selection remains project-owned; this release installs no companion, connector or runtime dependency.

## [3.1.0] - 2026-10-20

### Added

- `wtk-setup` discovers project guidance and available specialist skills, proposes a small baseline,
  and interviews users about unresolved policy and planning-driver responsibilities across relevant
  areas, including security, architecture, frontend, backend, database and quality.
- Setup reuses project-owned guideline locations, proposes `docs/guidelines/` only when no convention
  exists, and keeps root instructions small through role, phase and concern-based routing.
  Assessment-only requests remain read-only; installation does not run setup.

### Changed

- Both planning paths inherit applicable adopted project requirements and selected driver guidance.
  One fresh non-author criteria reviewer checks the feature contract before dependent build;
  bounded maintenance retains its direct proportional route.
- Both Verifiers independently determine which project requirements apply, exposing omitted sources
  or criteria even when listed proofs pass. Missing evidence remains unproven.
- Lean incorporates upstream `tlc-spec-lean` 1.2.0 completion bookkeeping: mark a slice's checks
  complete together after its proofs pass and commit those marks with the slice. A check spanning
  several slices remains pending until the last relevant slice lands. Artifact names stay unchanged.

### Upgrade

- Refresh the complete WTK set using the [README installation command](README.md#install-the-skills),
  which now includes 13 skills. Pinned installations retain their recorded revision until explicitly
  refreshed; project instructions and specialist skills remain project-owned.
- Invoke `wtk-setup` explicitly to assess or update a consuming project's harness. No new CLI,
  policy registry, runtime dependency or mandatory native role file is introduced.

## [3.0.1] - 2026-10-08

### Fixed

- Installation guidance now explains why `skills update` retains a pinned tag or commit instead
  of selecting the latest WTK release, and how to refresh the complete set from an unpinned source.
- Update instructions explicitly select project or global scope and use the latest Skills CLI.
  Legacy installer cleanup is distinguished from refreshing an existing Skills CLI installation.

### Upgrade

- If a 2.0.x installation has a tag or commit `ref` in its skill lockfile, rerun the complete
  [README install command](README.md#install-the-skills) without a pinned source. Publishing this
  patch cannot move an installation that intentionally tracks an older immutable revision.
- WTK skill behavior is unchanged from 3.0.0; its breaking workflow snapshot changes still apply.

## [3.0.0] - 2026-10-08

### Changed

- WTK recommends task-specific provider/model/effort choices for needed stages and waits for explicit
  human acceptance or overrides before delegation; unchanged retries reuse approved choices.
- Feature routing now freezes confirmed stage selections in version 2 workflow snapshots without
  requiring native role files. Obsolete native-provider flags and role-file bindings are removed.
- Fresh checking sessions and handoffs use the current checkout; QA and Deep Review honor accepted
  settings instead of automatic forks or fixed model presets. Unsupported controls remain explicit.

### Fixed

- Final execution reports include an overall measured total or known subtotal and a stage table
  with durations, token counts and coverage. Combined scopes and missing baselines remain explicit.

### Upgrade

- Replace the removed `--native-provider` and role-provider overrides with a human-confirmed
  `--selection-file`. Obsolete version 1 workflow snapshots are rejected; create a new confirmed
  selection rather than expecting automatic migration. Existing native agent files stay untouched.

## [2.0.4] - 2026-10-07

### Fixed

- Application/test environments reuse compatible same-worktree runtimes across agents, verification,
  QA and retries, with stable identities and concrete reasons for additional resources or rebuilds.
- Runtime lifecycle guidance records ownership before creation, cleans task-owned temporary resources,
  preserves intentional persistent environments and accounts for residue before worktree removal.

## [2.0.3] - 2026-10-07

### Fixed

- Execution receipts now select documented Claude Code and Cursor harness sources, preserving
  session/run identity, cache buckets, per-turn versus cumulative scope and subagent inclusion.
- Context-window occupancy, placeholder output counts and account-wide usage cannot substitute
  for measured session consumption; missing or version-dependent usage retains explicit coverage gaps.

## [2.0.2] - 2026-10-07

### Fixed

- Execution receipts check environment counters, current-session telemetry and participating
  subagent receipts before declaring token usage unavailable, with concrete reasons for missing data.
- Codex collection resolves only the assigned session under the configured home or an explicit
  session-file path. The existing content-safe reader now verifies session identity and emits
  cumulative usage, event timestamps and last-read times without conversation content.
- Stage deltas require comparable baseline/snapshot counters and detect resets. Missing baselines
  retain explicitly labeled session cumulative usage; cache and reasoning subsets are not double-counted.
- Receipt aggregation requires disjoint scopes, identifies absent agents and marks partial coverage.
  Measured tokens, official-rate cost estimates and actually billed amounts remain separate results.

### Validation

- Added minimal cumulative-counter, cache, missing-baseline, reset and content-safety examples,
  plus a regression preventing last-turn usage from being substituted for cumulative usage.

## [2.0.1] - 2026-09-26

### Fixed

- Selected images and designs bind visible composition by default. UI contracts now record concrete
  requirements and individual adaptations instead of blanket project-token exceptions.
- Builders render, compare and correct mobile and desktop captures before handoff. Independent
  verification rejects material visual drift even when behavior tests and QA pass, including sticky
  controls obscuring choices, dark-theme leakage and misleading venue placeholder media.
- The completion validator rejects missing or incomplete visual evidence, non-PASS visual results
  and recorded binding-source contradictions. A venue-page regression documents the failure pattern.

### Documentation

- Clarified the optional security lifecycle companion skills and when to use them.

## [2.0.0] - 2026-09-23

### Changed

- Workflow Toolkit now ships as one complete set of 12 `wtk*` skills through a skill installer.
  Use the [README installation command](README.md#install-the-skills); WTK no longer publishes an
  npm installer.
- Projects own their instructions, native agent model and effort settings, tests, and QA records.
  WTK no longer manages provider packets or a `.wtk.toml` configuration.
- Ponytail, security lifecycle, and other companion skills are recommended independently rather
  than bundled with WTK.
- Deep Review runs on demand, QA `auto` starts with Playwright MCP, and remediation stops after
  three consecutive stalls by default.

### Removed

- Retired the package installer, `wtk-config`, Jev integrations, legacy migration helper, source
  documentation and feature archives, and the source-only gate cache.

### Upgrade

- Projects installed through the old package can follow [CLEANUP.md](CLEANUP.md) to remove only
  verified installer-owned files while preserving project documentation, QA records, and `.specs/`.

## [1.4.5] - 2026-09-23

### Fixed

- The guided install CLI now treats readline close as cancellation even when a pending question
  does not resolve, preserving the no-write cancellation promise on Linux and macOS.

### Migration

- Run `npx workflow-toolkit@1.4.5 install` to update an adopted project. No new skill selection is
  required for this release.

## [1.4.4] - 2026-09-23

### Fixed

- The packed installer cancellation probe sends PTY control signals without an extra carriage
  return, so its unchanged cancellation and residue assertions work on macOS and Linux.

### Migration

- Run `npx workflow-toolkit@1.4.4 install` to update an adopted project. No new skill selection is
  required for this release.

## [1.4.3] - 2026-09-22

### Fixed

- The GitHub Actions publishing runner installs `expect` before the existing installer test gate,
  allowing trusted publishing to proceed when all tests pass.

### Migration

- Run `npx workflow-toolkit@1.4.3 install` to update an adopted project. No new skill selection is
  required for this release.

## [1.4.2] - 2026-09-22

### Changed

- Stable GitHub releases publish the tested package through npm trusted publishing, with test
  execution separated from npm publishing authority.
- The npm package now has a clear description and links to its GitHub source page.

### Migration

- Run `npx workflow-toolkit@1.4.2 install` to update an adopted project. No new skill selection is
  required for this release.

## [1.4.1] - 2026-09-22

### Changed

- Ponytail skill descriptions state their scope and invocation phrases more explicitly.
- Core now includes the original `security-pentest` skill for authorized runtime testing of web
  apps and APIs, with a Claude skill alias. Ponytail Help names npm and Homebrew update routes.
- `wtk-deep-review` is recorded as a bundled local skill in `skills-lock.json`.
- Removed redundant installation tests for Deep Review and security skills; the canonical installer
  suite continues to cover package contents and installation behavior.

### Migration

- Run `npx workflow-toolkit@1.4.1 install` to update the managed skill descriptions and install
  `security-pentest` in core.

## [1.4.0] - 2026-09-22

### Added

- A shared code-reuse policy for frontend, backend, scripts, and infrastructure: find the
  canonical owner before adding an implementation and justify required differences.
- The core `wtk-reuse-review` skill checks implementation ownership and UI consistency in a
  diff or named scope, with whole-codebase audits available when explicitly requested.

### Changed

- Lean and modular Verifiers apply reuse review within their existing pass. Findings trace
  actual consumers, preserve domain and trust boundaries, and disclose unverified visual checks.
- Test additions require a distinct regression justification; consolidation preserves unique
  assertions, and recurring test execution must avoid redundant coverage and unnecessary cost.

### Migration

- Run `npx workflow-toolkit@1.4.0 install` and review the managed core additions and verifier updates.
- Existing applications can request `wtk-reuse-review` over the whole codebase to inventory
  accumulated duplication; routine verification reviews only the affected responsibilities.

## [1.3.1] - 2026-09-20

### Fixed

- Confirmed `jev-gateway` coverage takes precedence wherever the integrations overlap: gateway
  A/B/C plus adviser C/D/E becomes gateway A/B/C and adviser D/E. The explicit adviser handles
  only uncovered decisions; higher-level labels alone do not justify duplicate consultations.
- Standalone, disabled and unknown gateway sessions retain explicit consultation. A gateway
  installation or key alone does not establish active routing; hint and passthrough results
  remain the gateway's responsibility.

### Migration

- Run `npx workflow-toolkit@1.3.1 install` and review the shared adviser reference update.
- Launch gateway-managed sessions through your configured gateway and identify that session's
  routing state. This hotfix does not install or configure the gateway, bypass its transport,
  change workflow authority, or claim measured savings.

## [1.3.0] - 2026-09-20

### Added

- A core Jev adviser command for typed semantic decisions across planning, build, verification,
  review, QA, and shipping, with local previews, bounded API calls, and usage reporting.

### Changed

- Lifecycle phase instructions now consult Jev first whenever available, including direct phase
  invocation and decisions where the agent already has a preferred answer. Deterministic checks
  remain code-owned; agents retain action, approval, and verification authority.
- Consultations precede expensive context loading or investigation. Net token savings require
  comparing total Jev and main-agent usage; no measured savings are claimed by this release.

### Migration

- Run `npx workflow-toolkit@1.3.0 install` and review the managed core and phase-instruction changes.
- Reuse `TYPESAFE_API_KEY` from the caller environment or the trusted existing
  `~/.config/workflow-toolkit/qa.env`. No new key, browser runtime, or Vercel credential is required
  for the lifecycle adviser. Existing browser QA configuration retains its separate meaning.

## [1.2.0] - 2026-09-20

### Added

- Every Workflow Toolkit installation now includes the reviewed `security-audit-coordinator`,
  `security-spec`, `security-threat-model`, `security-implementation`, and `security-review` skills.
- Browser QA configuration defaults to `auto`: Jev first, Playwright MCP next, then one declared
  Orca or Maestri adapter, then manual.

### Changed

- Security skills are package-owned core capabilities installed offline through the normal preview,
  conflict, backup, rollback, alias, and adoption-manifest flow.
- Jev construction timeouts may fall back to Playwright MCP; timeouts after the action loop starts
  remain fail-closed until the fixture is inspected or reset.

### Removed

- The separate networked `install_security_skills.py` path and uncovered-security-gate warning.

### Migration

- Run `npx workflow-toolkit@1.2.0 install` and review the managed security-skill additions.
- Remove automation that invokes `scripts/install_security_skills.py`; no replacement step is needed.

## [1.1.0] - 2026-09-19

### Added

- Optional Jev-assisted QA journeys can classify bounded, non-consequential fixture observations
  through typed TypeSafe judgments while an independent oracle retains the pass/fail verdict.
- The Jev adapter defaults to a dedicated headless Playwright CDP endpoint, supports explicit headed
  runs, records allowlisted evidence, and falls back through Playwright MCP, Orca, Maestri, or manual QA.

### Changed

- Discovery and Lean planning skills use the current upstream slice-oriented contracts and clearer
  verifier routing and fixture defaults.
- Shared user configuration lives under `~/.config/workflow-toolkit/`.

### Fixed

- Jev preflight, trace validation, browser fallback, and evidence handling fail closed without
  exposing provider secrets or allowing the classifier to own the QA verdict.

### Migration

- Run `npx workflow-toolkit@1.1.0 install` and review the managed diff.
- Move any user-owned QA environment file to `~/.config/workflow-toolkit/qa.env`; credentials remain
  local and are not copied into consumers or package archives.

## [1.0.5] - 2026-09-16

### Fixed

- Explicit reuse, construction-order and approval requirements remain binding through planning,
  delegation, implementation and verification in Lean and modular workflows.
- Verification checks actual shared implementation and recorded prerequisite/approval evidence
  under every profile, instead of treating appearance or behavioral tests as sufficient proof.

### Added

- Shared context recovery reconciles contracts, Git, evidence, blocked work and authorization after
  compaction or resume. Phase boundaries checkpoint existing artifacts without mandatory session replacement.
- Host-neutral ownership transfers preserve frozen feature routes and require successor acknowledgement.
- Packaged references and generated instruction pointers include construction constraints and context recovery.

### Migration

- Run `npx workflow-toolkit@1.0.5 install` and review the managed diff.
- These changes add instruction-level safeguards, not automatic context telemetry or approval enforcement.

## [1.0.4] - 2026-09-14

### Changed

- Deep Review screens context candidates for applicability before reading bodies, while preserving
  applicable repository instructions, required references and complete source accounting.
- Small reviews prefer one cohort within existing engine limits; extra fan-out needs an explicit
  coverage or risk justification, without adding mandatory polish jobs or sweeps.
- Projects with browser queues avoid duplicate queued executions and replace only identified,
  stale, checkout-owned queued runs; running or foreign executions remain protected.
- Applicable human UAT narrows duplicate exploration without replacing required independent,
  automated or scenario evidence.

## [1.0.3] - 2026-09-13

### Added

- Delivery summaries include a stage-level execution metrics footer: measured elapsed time,
  available token usage, review rounds, remediation batches, validation overhead and reused evidence.
- Implementation and delivery entrypoints collect lightweight in-session receipts and request them
  from delegated workers; no tracked benchmark artifacts, additional gates or telemetry service.
- Verification–fix loop counts separate returns, completed rechecks and pending fixes, with model
  attribution and new, unresolved or regressed findings for each loop.
- Optional token-cost estimates use available billable usage and cited official provider rates;
  hidden usage remains unavailable, and subscription estimates are not reported as actual spend.

### Changed

- Metrics distinguish overlapping actor time, included gate time, provider counter coverage and
  unavailable usage. Missing telemetry does not block delivery or imply zero consumption.
- Optimization suggestions use observed causes; potential savings remain estimates, not benchmarks.

### Migration

- Run `npx workflow-toolkit@1.0.3 install` after publication and review the managed diff.
- Token availability depends on the active harness; this release adds an agent reporting protocol,
  not new provider collectors or automatic instrumentation of every model session.

## [1.0.2] - 2026-09-13

### Changed

- QA finishes safe independent paths on a frozen snapshot and batches findings; remediation pauses
  walks, and retests cover affected paths after snapshot identification and environment reset.
- The same non-author QA observer may plan and execute authorized bounded work and resume retests.
  Applicable charters are reused; probes follow named risks rather than mandatory quotas.
- Modular implementation reuses approved Swept dispositions and revisits only missing or changed inputs.
- Single-builder work no longer requires speculative handoff splits or token-budget arithmetic.
- Targeted instruction tests validate routing, metadata, safety boundaries and release consistency
  without freezing line wrapping or unrelated historical changelog prose.

### Migration

- Run `npx workflow-toolkit install` and review the managed diff. No dependency or cache changes.
- Independent technical verification, author/QA separation and impact-based validation remain required.

## [1.0.1] - 2026-09-13

### Changed

- Incremental validation selects regressions, owning suites and affected consumers from each
  proof's last green input baseline. Independent feature verification still accounts for every check.
- Review fixes and merges reuse unaffected evidence; full gates require a named unbounded impact
  or explicit human request, rather than a new commit or feature-close event alone.
- Isolated passes are diagnostic evidence, not automatic proof of a harness flake or a green full run.
- The proportional validation record names causal paths, selected commands and reused evidence without
  mandatory extra reports. Existing consumer-owned configuration remains preserved.

### Migration

- Run `npx workflow-toolkit install` to update the instruction references and review the managed diff.
- The existing gate cache retains whole-tree invalidation; this release does not add an automatic
  dependency graph or change cache algorithms.

## [1.0.0] - 2026-09-13

### Added

- Workflow Toolkit replaces the retired workflow identity with the `wtk` router, Lean artifacts,
  modular TLC entries, and namespaced quality and delivery skills.
- Optional `prompt-review` audits instruction bundles with read-only defaults, scoped findings,
  hidden-file discovery, and source-line citations.
- Four pinned security lifecycle skills cover specification, threat modeling, implementation,
  and review. Reviewed copies are versioned for local agents; consumer installation remains separate.

### Changed

- Consumer-owned guidance, proportional validation, and provider packet routing remain intact;
  completed Lean feature directories are transient and removed after promotion.
- Shared validation, evidence, test, Git, and artifact rules now live in
  `.agents/skills/wtk/references/`, loaded only when needed.
- Bounded skill and documentation changes use direct, scoped validation and reuse verified-base
  evidence instead of reopening complete feature verification or QA.
- Project artifacts, including code, filenames, specs, commits, and PRs, use English regardless
  of the conversation language.

### Fixed

- Claude aliases resolve to current skill names; obsolete aliases are removed.
- Successful and no-change adoption outputs explain the separate security installation and
  conditionally warn about uncovered security guidance.
- Installer updates retire unchanged managed guideline copies while protecting consumer edits.

### Migration

- Run `npx workflow-toolkit install` on a clean feature branch and review the complete replacement plan.
- Review local settings under the canonical `.wtk.toml` name; do not rely on retired configuration
  filenames or command aliases.
- Update custom references to the five moved workflow documents under `.agents/skills/wtk/references/`.

## [0.11.0] - 2026-09-11

### Added

- Graphify `0.9.14` is the standard architectural-intelligence tool for cross-cutting planning and
  conditional architectural review; Graft `0.10.1` is the standard code-discovery tool for
  exploration, implementation, and selected Deep Review.
- Checkout-local repository-intelligence state validates versions, freshness, worktree identity,
  bounded context, safe subprocess arguments, and controlled benchmark evidence.
- Guided adoption ships the repository-intelligence router and reports exact development-tool setup
  commands without changing application runtime dependencies.

### Changed

- Deep Review now defaults to on demand: absent cadence and fresh adoption resolve to `skip`; an
  operator explicitly selects `slice`, `feature`, or `grouped.N` to schedule review groups.
- Canonical Planner, Designer, Explorer, Implementer, and Deep Reviewer packets route architectural
  questions to Graphify and code questions to Graft before broad native repository search.
- Consumer-owned configuration remains preserved, and workflow/configuration changes retain
  proportional validation.

### Fixed

- Repository-intelligence execution handles tracked directory symlinks, rejects foreign worktree
  tools and stale state, preserves degraded status, and passes the required Graphify source paths.
- Graphify code-only setup no longer sends the invalid `--backend code-only` argument.

### Migration

- Re-run `npx workflow-spec-driven install`. Existing `.my-workflow.toml` remains consumer-owned;
  set `[deep_review] cadence = "skip"` explicitly to adopt the on-demand default in an existing
  checkout.
- Install the pinned development tools using the commands printed by adoption, then build each
  checkout's local graphs. Neither tool is an application runtime dependency.

## [0.10.1] - 2026-09-08

### Fixed

- The guided Node-only installer now closes its acceptance contract across packed execution,
  recoverable transactions, knowledge handoff, parity fixtures, path safety, and terminal transcript
  layouts at 80x24 and 120x40.
- The consumer-owned knowledge path remains subject to proportional validation, with explicit packet sync
  still validating its config.

## [0.10.0] - 2026-09-04

### Added

- Shared workflow instructions now route through a small consumer-owned
  `docs/product/AGENT-CONTEXT.md` index. Fresh adoption initializes a neutral profile and
  re-adoption preserves existing product context, legacy prose, and `--skip-agents` behavior.
- Designer guidance now starts with constraints, reuses existing components read-only, scales
  alternatives to genuinely new screens or redesigns, and bounds exploration to one refinement.

### Changed

- The npm package identity is now `@antoniofulg/workflow-spec-driven`; the installed executable remains
  `my-workflow`.
- Provider packets and slice packets expose the selected product-context entry point without
  changing packet schema or budgets.
- Documentation, instruction, and mixed executable changes now use proportional validation and
  owning scoped checks. Deep-review, QA, and full-gate steps are selected by concrete risk or
  changed public promise rather than file count or feature wording.

### Migration

- Before updating, record installed layers with `adopt.py status` on a clean dedicated branch.
- Apply the same layer selection. A missing product index is initialized; an existing index is
  consumer-owned and preserved. Move legacy product rules out of `AGENTS.md` deliberately before
  replacing that file; adoption never wipes product data or infers the move.
- Templates install only when missing. Carefully merge changed templates into existing customized
  templates, retaining local rules, before an explicit packet sync.
- `--skip-agents` preserves `AGENTS.md` and `CLAUDE.md` and skips local-config initialization and
  packet sync. Without it, apply performs normal sync; run `workflow_config.py --sync-agents`
  explicitly after any manual merge. Config schema is v3.

## [0.9.2] - 2026-09-04

### Changed

- Every confirmed deep-review defect now closes inside its originating feature run. Blocker and
  Major findings retain capped review rounds; Minor findings close in one remediation batch with a
  scoped gate and commit but no fresh proof cycle. Cosmetics and advisories remain follow-ups.

## [0.9.1] - 2026-09-04

### Changed

- Planner routing now recognizes `direct correction`, `UI-only correction`, `feature`, and
  `cross-feature change` as intent signals. Behavior-preserving, bounded UI substitutions and
  reference-driven refactors use one targeted integration validation; named behavior, data,
  security, dependency, shared-token, build, architecture, and unresolved-choice evidence keeps
  the applicable feature workflow. `issue` remains neutral.

### Fixed

- `adopt.py apply --layers full --skip-agents` no longer runs packet synchronization, so a 0.8.0
  adopted consumer without designer tables can install the seven phase skills before completing
  the documented configuration and sync steps. Explicit packet sync still validates its config.

## [0.9.0] - 2026-09-04

### Added

- Phase skills `wspecify`, `wdesign`, `wtasks`, `wimplement`, `wverify`: each phase procedure is one
  skill an agent preloads alone; `workflow-spec-driven` is now the router (sizing, phase map,
  `.specs` layout, resume) and keeps the validators. Claude agent packets preload their phase
  skill through `skills:` and narrow roles carry `disallowedTools: Skill`; `--sync-agents` rejects a
  packet that preloads a missing or hollow skill.
- `/w` entry points: `/wspecify`, `/wdesign`, `/wtasks`, `/wimplement`, `/wverify` fork the phase
  into a fresh agent of its role and return only its summary; `/wreview` wraps `deep-review`;
  `/wqa [plan] <flow>` runs one QA phase over journeys tagged with the flow (`**Tags:**` line).
- Specify writes an `## Impact` section from two explorer traces with one no-regression acceptance
  criterion per affected feature, writes `uiux.md` for screen-bearing features, and offers a gap
  hunt at plan approval sized by scope; `validate_spec.py` requires `## Impact` for Large and
  Complex specs; `wverify` reruns the impacted QA scenarios.
- `designer` matrix role for Claude, Codex, and Cursor (AD-029): preloads `wdesign`, owns mockups
  under `docs/design/` and `uiux-review.md`; `wdesign` dispatches it before internal design.
- `Review-Signal` trailer on each delivery's merge commit (AD-025, AD-026) and
  `tools/review-metrics.py` reporting the reviewed fraction from git history.
- `tools/gate_cache.py` runs a gate once per tree and caches the passing result by tree hash.

### Changed

- `autonomous` merges by default once readiness is proven; a human go-ahead on ready work carries
  the same authorization, and the opt-out is stated up front (`stop when the PR is ready`).
- The QA history gate freezes evidence, reports, charters, and bugs only; scenario files are living
  status records and reset to `untested` when behaviour changes.
- `VERIFICATION-EVIDENCE.md` names the gate remediation loop and its cost; the raw knowledge note
  `2026-09-03-e2e-gate-remediation-cost.md` records the observation behind it.
- `workflow-spec-driven` drops prompt text written for earlier model generations: the 200K-window
  context arithmetic and its rendered token countdown, a model-tier rubric that contradicted
  `.my-workflow.toml` owning model and effort, the blocking per-task MCP question, and a
  keyword-to-severity lookup table now deferred to `docs/guidelines/REVIEW-ROUNDS.md`. Test
  integrity, planning, and progress rules are stated once instead of three times; the retired
  `context-limits.md` reference is removed. No validator, gate, or script behavior changes.
- Agent packet templates no longer restate the model and effort that `.my-workflow.toml` owns, so a
  reroute propagates through `--sync-agents` alone.
- Live Orca transport stays `blocked-verify`; Cursor headless dispatch uses full Cursor model ids
  (`BUG-20260903-cursor-route-bracket-effort-rejected`).
- `docs/workflow/roadmap.md` records the modular workflow programme (Linear intake, qualifier,
  global config, mockup fidelity, telemetry intake, deterministic installer).
- Workflow resolution derives its slice count from the validated `## Vertical Slice Closure`
  contract in `tasks.md` instead of a manually supplied number. A feature without `tasks.md`
  resolves to one slice, `--slices` is now an optional exact assertion on initial resolution and
  refresh only, and normal resume still returns the frozen snapshot without reading current tasks.
- Local `main` is reconciled onto the published 0.8.0 base. The local assisted-Orca executor and
  Bun test-runner variants are superseded by the released hybrid slice execution and Bun tooling;
  merge-alone slice derivation is scheduled for a re-port onto `workflow-spec-driven`.
### Fixed

- Claude Code resolves `workflow-spec-driven`, `workflow-config`, `deep-review`, `qa-plan`, and
  `qa-execute` by name again. The tracked `.claude/skills/tlc-spec-driven` link had dangled since
  the rename, so those skills silently fell through to whatever the host had installed globally.

### Removed

- Removed the optional ai-memory integration, including its repository scripts, guide,
  feature-specific test, and active QA promise. Session continuation is now a host responsibility.
- my-workflow keeps versioned repository artifacts and explicit prompts as the durable semantic
  context; adoption never removes external operator state.

### Migration

- Upgrading an adopted project from 0.8.0, in order:
  1. `adopt.py apply . --layers <installed layers> --skip-agents` installs the seven `w*` skills, the
     router, and the `.claude/skills/` links. Apply never removes files: delete nothing by hand.
  2. Templates are installed only when missing, so an adopted project keeps its 0.8.0
     `templates/agents/`. Copy the 0.9.0 `templates/agents/` over it (Claude packets gain `skills:`
     and `disallowedTools:`; every provider gains `designer`), then re-apply any product-specific
     lines you had added to a template.
  3. Add `[models.<provider>.designer]` tables for claude, codex, and cursor to the local
     `.my-workflow.toml`, copying from `.my-workflow.toml.example`. Sync fails naming a missing
     table.
  4. Run `workflow_config.py --root . --sync-agents` and confirm the three `designer` packets and
     the `skills:` lines in `.claude/agents/`.
  5. `--skip-agents` leaves `AGENTS.md` untouched; merge the 0.9.0 managed-block changes by hand:
     the remote-delivery bullet (merge by default, opt-out up front) and the designer in the roles
     line.
  6. Specs sized Large or Complex now need an `## Impact` section; add one to any in-flight spec
     before its next `validate_spec.py` run.
- Phase skills must not set `disable-model-invocation: true`; it blocks `skills:` preload.
- Cursor headless dispatch takes full model ids (`gpt-5.6-luna-high`); the `[effort=]` form the Orca
  route builds is rejected (`BUG-20260903-cursor-route-bracket-effort-rejected`).

- Operators who previously enabled ai-memory must follow the exact lifecycle commands in the
  [v0.5.0 tagged guide](https://github.com/antoniofulg/my-workflow/blob/v0.5.0/docs/workflow/ai-memory.md).
  This release does not execute or invent cleanup commands, and adoption never removes external
  operator state.

## [0.8.0] - 2026-08-31

### Added

- Bun 1.4 is the supported runtime, with modular `workflow-spec-driven` layers for incremental adoption.
- Assisted slice execution is the default: independent slices can run concurrently in isolated worktrees, while a single ready slice integrates serially in the checkout.
- Configurable project-scoped and machine-scoped test locks coordinate concurrent test runs.
- Legacy consumers can use `adopt.py resolve` with an exact, reviewable list of files to take over.

### Changed

- Remediation now reports real progress through the convergence ledger and preserves bounded stall decisions.

### Fixed

- First-use lock creation is serialized safely under concurrent adoption.
- Adoption resolution rejects target-controlled code and unsafe `.claude` parent symlinks at the trust boundary.
- Live Orca transport remains `blocked-verify` because the upstream `orca terminal send --text` limitation is not verified in this release.

## [0.7.0] - 2026-08-29

### Added

- PR #70's QA evidence and PR #73's hybrid slice execution establish the release's assisted-by-default workflow contract.
- Assisted slice execution is the default: independent slices can run concurrently in isolated worktrees, while a single ready slice integrates serially in the checkout.
- `workflow-spec-driven` replaces the legacy TLC path, with bounded slice context, independent proof, adaptive machine health, and exclusive-resource leases.

### Changed

- Tasks within each slice remain sequential; the coordinator owns dependency release, parking, continuation, integration, and cleanup. Adoption installs the pointer-only assisted probe with exactly-once mutations and read-only failure reconciliation.

### Fixed

- Safe cleanup and bounded ownership/effect checks prevent cross-slice residue and duplicate mutations. Live Orca remains `blocked-verify` because host terminal transport validation was not performed.

## [0.6.0] - 2026-08-25

### Added

- An opt-in parallel slice executor with `disabled`, `safe`, and `full` modes, deterministic worktree/worker follow-ups, checkpoint rebase/integration, and resource preflight.

### Changed

- Slice execution now preserves TLC task order while coordinating provider-neutral worker lifecycle, checkpoint evidence, and serial fallback for unproven capabilities.

### Fixed

- Lifecycle cleanup, recovery, and blocker convergence fail closed on uncorrelated ownership or external receipts; the real Orca/Codex two-lane journey remains `BLOCKED-VERIFY` and is not reported as a completed pilot.

## [0.5.0] - 2026-08-25

### Added

- Bounded parallel Deep Review with a default concurrency of 3, configurable from 1 through 6, frozen source inputs, resumable runs, bounded retries, provider-block state, deterministic reporting, and cumulative content-safe metrics.
- A configurable remediation stall bound of 3 consecutive stalls by default, with `0` selecting unbounded remediation.
- A direct-correction workflow for exact human-defined changes, centralized local provider runtime configuration, and model/effort routing across Claude, Codex, and Cursor.
- A refreshed adoption guide, autonomous scoped branch push, one pull request, and merge after readiness, and cleanup of merged feature worktrees.

### Changed

- Adoption now generates ignored provider runtime packets from the centralized local configuration while tracked templates remain the source of truth.
- Deep Review replaces the legacy `--workers` option with bounded `--concurrency` selection and preserves manifest-order status when refilling reviewer slots.

### Fixed

- Provider fallback and block state now survive interrupted or resumed review runs without refilling work after a provider block.
- Remediation edge cases now preserve deterministic progress and stall decisions across reordered or equal-size failing-test sets.

## [0.4.0] - 2026-08-24

### Added

- Opt-in ai-memory handoff across Claude Code, Codex, and Cursor with loopback-only, single-use continuity; adoption does not install it.
- Explicit reviewer isolation for internal Verifier and Deep Reviewer packets, with subagent capture dropping documented only as storage/noise control.
- Enable, reversible disable, re-enable, and separately destructive purge procedures for the operator-managed ai-memory lifecycle.

### Changed

- Codex handoff wrapper now finalizes only interactive launch modes and preserves the original child argv and exit status.

### Fixed

- Noninteractive and informational Codex commands no longer finalize an unrelated open session.
- QA runtime walks cover handoff delivery, single-use/no replay, the Codex wrapper/fallback/noninteractive fix, and the adoption canary. Lifecycle controls are documented and command-checked/dry-run only; reviewer isolation remains technical validation unless a later release QA session covers its documentation contract.

## [0.3.6] - 2026-08-23

### Added

- Optional Graft and OpenDesign integrations with repository-approved handoffs, source precedence, and safe writer boundaries.
- Versioned feature workflow state with safe migration of legacy ignore rules.
- Trackable Deep Review learnings and immutable QA charters with acceptance-criteria-mapped test cases.

### Changed

- Remote actions now require explicit authorization separate from local autonomous readiness.
- TLC validation honors the explicit `Verdict`; Deep Review uses the effective base and freezes source inputs before acceptance.
- Knowledge checks reject duplicate decision identities, record author dates, and run outside the repository bundle's full gate.

### Fixed

- Walkthrough comment publishing is idempotent, using PATCH for an existing comment and POST for a missing one.
- The full test gate now runs only canonical tests under `tools` via Vitest's scoped directory, so copied QA evidence cannot be discovered.

## [0.3.5] - 2026-08-22

### Added

- Authorized installation and onboarding for pinned external security skills.
- Scoped browser gate tags for feature-specific checks.
- Consumer-owned ad-index preservation during adoption.
- Source-only pack guide and versioned feature-spec guidance for worktree and gate consumers.
- TLC validator compatibility with generated feature layouts.
- Ponytail `full` activation across the complete workflow cycle.
- Deep Review manifests now handle symlink entries safely.
- Adoption supports opt-in preservation of existing `AGENTS.md` and `CLAUDE.md` files.

## [0.3.4] - 2026-08-22

### Changed

- Onboarding now relies on the bundled TLC, Ponytail, and Deep Review skills instead of external installers.
- Documentation now states that the consuming project must have a Git HEAD before resolving workflow configuration.

### Fixed

- Adoption installs the bundled Deep Review skill and excludes Python cache files.
- Adoption rejects HOME-relative Claude TLC paths before writing and directs consumers to the project-local vendored TLC path.
- Configuration follow-ups strengthen schema validation and make cadence authority explicit.

## [0.3.3] - 2026-08-22

### Added

- Configurable deep-review cadence (`slice`, `feature`, or `grouped.N`), provider profiles and overrides, frozen workflow snapshots, and a default config example.
- Optional pinned Graft 0.10.1 context with plain-inspection fallback.
- Serialized reviewers and retries, plus observational content-safe token metrics with no usage cap.

### Fixed

- Adoption now installs the Graft ignores needed to keep generated artifacts out of Git.

## [0.3.2] - 2026-08-21

### Added

- Dedicated `deep-reviewer` agents for Claude, Codex, and Cursor.
- Dedicated deep-review pins: Claude Sonnet/high; Codex Luna/high; Cursor Luna/high.
- Agent matrix pins: Claude Opus/high planner, Opus/medium implementer and verifier, Sonnet/medium explorer; Codex Sol/high planner, Luna/high implementer, Sol/medium verifier, Luna/medium explorer; Cursor Grok/high planner, Luna/high implementer, Grok/medium verifier, Luna/medium explorer.
- Native-first deep-review dispatch with role-free Workflow fallback.
- Automatic remediation of blocking findings from round 2 without opening round 3.

### Changed

- Luna implementers use high effort across the agent matrix.
