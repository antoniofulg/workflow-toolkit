# Verify

**Goal:** an independent answer to "is every check actually proven?", written as evidence rather
than as an opinion.

**When:** [core contract 4](../SKILL.md#core-contract) owns dispatch timing. The work is done when
this report accounts for every check; "verify work" is recovery for a feature that already landed
without a report.

## Author is not verifier

The agent that wrote the code is the author. The Verifier is a **fresh sub-agent** with no
inherited context, mental model or assumptions - an author re-checking their own work reapplies
the thinking that produced the gap, and a self-check can only test what the author still
remembers.

**Dispatched by whoever holds the whole feature, never by a builder.** A fresh context is not
independence on its own: the parent writes the brief, so a Verifier spawned by the agent that
just closed the last batch inherits that agent's *scope*. It gets pointed at the last batch, and
a pass over four checks reads exactly like a pass over forty. The range is
`<feature base>..HEAD` and the set is **every** check in `checks.md`, whoever wrote them.

The verdict goes back to the orchestrator and the user, never to a builder. A FAIL returned to
the author is the author deciding what to do about the author's own work.

**It receives:** `request.md`, authoritative project routing, `plan.md`, `checks.md`, every
source the plan marks binding, the diff range, and this file. It runs read-only over the real tree
and fixes nothing. The plan is an input because
half the enumerations it sweeps for - a route's statuses, an entity's constraints - are named
there and only *owe* a row in the checks.

**How to dispatch.** Use the selected `verification` stage from the frozen project-owned route at
`../scripts/workflow_route.py`, following [agent selection](../../wtk/references/agent-selection.md).
Launch a fresh skill-directed checking session in the current checkout, with no inherited
conversation. Hand it this file,
`request.md`, authoritative project routing, `plan.md`, `checks.md`, every source the plan
marks binding, and the diff range
`<feature base>..HEAD`. It writes `verification.md` and fixes nothing. You run
`validate_verification.py`. You do not write the report yourself.
Record pending dispatch before send and the real host identity/status after send through
[live recovery](../../wtk/references/context-handoff.md#record-dispatch-and-reconcile-ownership);
reconcile host reports before waiting or replacing a Verifier on resume.

**No supported independent dispatch?** Stop that dispatch and name the missing host capability.
Choose a supported checking option or independent session through agent
selection; the author never supplies the feature verdict.

## Read the profile first

Under every profile, apply [independent requirement and counterexample verification](../../wtk/references/project-requirements.md#verify-independently).
Derive concerns and sources from `request.md`, actual change and authoritative routing: read the
request sentence by sentence against what was built, not only against the plan; the planner's list is not the discovery boundary. Record omitted requirements and unproven outcomes
in this verification report even when listed proofs pass. This precedes the `ui`-specific comparison.

For code changes under every profile, apply [reuse review](../../wtk-reuse-review/SKILL.md)
within this verification pass and include its findings and coverage limits in the existing report.

Under every profile, apply the shared [verify core](../../wtk/references/verify-core.md): approval, evidence or zero,
visual evidence, the swept re-read and fault injection. For plans carrying `## Plan review`, confirm
the receipt records a fresh non-author review, that applied/declined dispositions match the built
plan, and that any `Decision: proceed` hid no `question`, declined blocker, or `Landing` door. The
steps below link each where it runs.

`checks.md` carries a `Profile:` line, and `standard` is the default. Step 1 runs under `ui`. The
`Coverage` recompute and the `Test policy` verdicts run under `standard` and `ui`; fault
injection runs under them only for the `Risk:` checks and `unsure` rows. Everything else runs
always: `proofs.md` read at `HEAD`, one `## Checks` judgment per check, one located assertion per
check, the level and sampling judgment, and the `Swept existing` re-read.

**The report's profile must be the one `checks.md` was approved under, and the gate compares
them.** A report declaring a cheaper profile than the feature was approved under makes a whole
step disappear with nothing to see, which is worse than a FAIL: a mismatch is an error, not a
preference. Under `standard` the report owes a `## Coverage` section, and a `## Faults injected` section when
`Risk:` lists checks or a row reads `unsure`; under `ui` it also owes `## Binding sources`; where `checks.md` carries `Test policy`
rows, it owes a verdict on them. A step that produced no section did not run, and requiring the
section is what makes "skipped" distinguishable from "forgotten".

A step whose input is absent is a line, not an investigation: no binding source, no set row, no
`Test policy` section - say so in the section and move on.

## Persistence audit

The coordinator records the persistence trigger and, on `fires`, dispatches the persistence auditor
beside you in the same turn as the Verifier; the protocol and schema live in
[persistence](../../wtk/references/persistence.md#persistence-audit).

- Copy the coordinator's decision into the report's `**Persistence audit**:` line: `persistence-audit.md` or `n/a - <reason>`, and never read `persistence-audit.md`: the gate reads it.
- Under `n/a`, a Verifier that finds a data-access path in the diff records a FAIL finding citing one `file:line`. When that is the only failure, the coordinator dispatches the auditor and re-verifies scoped to that finding.
- Under `fires`, a Verifier that finds none records a note, and the audit stands.
- List the `unproven` count the coordinator passes from the audit as a limit.

## 1. Check the checks against their binding sources (`ui`)

Every other step measures the code against the checks, so a check that is wrong validates cleanly
and each later step confirms it. No rigour further down catches this, because both ends of every
later comparison were derived from the same mistaken artifact.

Open every source the plan marks **binding** and compare it against the checks and against the
plan's `Surface`, `Relations` and `Landing`. A URL sitting in `Sources` is not the same as having
opened it. The plan gives this step something concrete to compare - a route with its statuses, an
entity with its constraints - instead of only the claims derived from it.

**This is a narrow comparison, not a review of the product.** You are looking for a check that
contradicts a binding source on something that source decides concretely: a state the design
draws as a band on an existing screen that a check turned into a screen of its own, a label the
design fixes that a check spells differently, a status a contract names that a check maps
elsewhere. You are never asking whether the work is worth doing. A contradiction is a finding; a
preference is not.

A check that contradicts a binding source is a finding even with a green proof, and it outranks a
failing one: a red test says the code disagrees with the checks, this says the checks disagree
with the decision, and the build ships the second faithfully.

**A check nobody wrote contradicts nothing, so comparing cannot find it.** Enumerate instead: per
screen, list what the design decides - which controls and indicators are present, which absent,
their order, their count, what they read, and **how they are arranged**: how many regions the
screen has and what sits inside what. Confirm each is covered under
[visual acceptance evidence](../../wtk/references/test-contract.md#visual-acceptance-evidence): arrangement, order, count and copy by a PASS paired capture;
behaviour, contracted copy and the screen's one structural guard by a check. A decided element
neither covers is a coverage gap; an element the code renders that the design does not draw is the
same finding facing the other way.

**Arrangement is the one this step keeps missing.** A screen can pass every label, count and
order check and still be a different composition - a ring where the design draws a bar, one column
where there are two. The [screens judge](../../wtk/references/ui-ux.md#screens-judge-ui) compares the pictures with their
captures for composition, not only for labels; a screen whose pictures are missing or diverge fails
even when every check is green. Apply the binding-source contract and individual token adaptations in
[UI/UX](../../wtk/references/ui-ux.md#verifying-the-built-screen), then the core's
[visual evidence](../../wtk/references/verify-core.md#visual-evidence-ui).

**An exemption that does not enumerate is a gap, not a limitation.** The checks may put spacing,
colour and type weight out of reach, named against the screen they belong to. They may not say
"visual fidelity is unproven" and stop - that sentence also covers everything a selector could
have reached. Treat a blanket clause as a finding, then enumerate what it was covering.

**The coordinator dispatches the screens judge beside you, in the same turn.** It is a fresh
sub-agent that sees the captures and pictures and never the code, and it writes `screens.md`; its
protocol and schema live in [UI/UX](../../wtk/references/ui-ux.md#screens-judge-ui). Do not judge
the pictures yourself: a `diverges` row fails the feature, and `validate_verification.py` reads
`screens.md` at `HEAD` under `ui`.

## 2. Read `proofs.md`

`check_proofs.py` already ran every proof once at a clean `HEAD` and wrote `proofs.md`; do not rerun
them. Confirm its `**HEAD**` is the commit you are verifying, or an ancestor followed only by
changes under `.specs/` other than this feature's `plan.md` and `checks.md`, and every row reads
`pass` (the gate refuses otherwise), and read the `Line` column: it is the output line that showed each test ran.
A `no test ran` row is the builder's to fix. Rerun a proof yourself only to examine a doubt about
its result, and say so in the report.

## 3. Check the assertion, not its presence

For each check, open the test its proof selects and write one `## Checks` row: the test, and
`Holds` - `yes` when it would fail if the claim were false, `no` when it passes without holding the
value, `unsure` when you cannot tell. A `no` or `unsure` is a finding; the row stands as `yes` only
once the fix lands, otherwise write the closing commit in the `Holds` cell. Confirm the assertion targets the **check-defined** value, not merely that an
assertion exists. Cite `file:line` and reproduce the assertion expression.

Inspect the assertion and the relevant setup, fixtures and dependencies needed to establish its
expected value and causal coverage. Trace indirect expected values within that scope; missing
context is an evidence gap, not automatic proof that a test is wrong. Avoid unrelated fixture or
repository exploration.

Cite the one or two assertions that **settle** the claim, not every assertion in the test. Setup
lines earn a citation only when the claim names the precondition.

Apply [evidence or zero](../../wtk/references/verify-core.md#evidence-or-zero) to every check.

**Recompute the `Coverage` join rather than reading it** (`standard`, `ui`). A join you only read
is the author's self-report with a table around it, which is precisely what `light` gives up. For each row, take the members from the code itself and confirm
each has a proof that asserts it; then sweep both artifacts for sets they never gave a row at all -
every enumeration named in the plan's `Landing`, `Relations` or `Surface`, in the level evidence,
or inside a claim. A route in `Surface` whose statuses got no row is the common one. A member with no
proof is a coverage gap, and a member named in the artifact's own prose with no proof anywhere is a
worse one, because the author saw it and the table hid it.

**Take the members from whatever holds authority over that set, which is not always the code.** A
provider's statuses come from the provider and a framework's routes from the framework - there the
code is where the set is discovered. But a set the code is meant to *satisfy* has its authority
outside it: the screens a design draws, the fields a contract declares. Recomputing those from the
code asks the author's own output whether the author's own output is complete, and it answers yes
every time.

For a startup-configuration row, read each assembly directly - open the file that constructs it and
show the line. A suite that boots its own assembly structurally cannot fail on another one, so a
green proof there is evidence about the test's assembly and nothing else.

Two more, mechanically: a claim about nine cases proven on two is a coverage gap; and a claim naming
an outcome, interface or response shape whose proofs all sit below that boundary is a **level gap**,
no matter how many assertions it carries.

**Judge the level against the `Test policy` rows whenever the artifact carries them** (`standard`,
`ui`). Those rows are the bar the author built under, and that section exists precisely because the
repo's conventions were found not to answer - deferring to the conventions instead measures the
build against the weaker ruler. Give each row a verdict: for every file it classifies, is the
required proof there, and does it assert what the coverage expectation demands? A row nobody met is
a finding even when every check is green. Only where the artifact carries no such section does the
repo's own convention decide.

Where the checks left a value imprecise, record a **precision gap** rather than passing a vague
assertion - that is a finding about the checks, and the most useful thing this step produces.

Apply the [swept re-read](../../wtk/references/verify-core.md#swept-re-read).

## 4. Inject faults (`standard`, `ui`)

Run [fault injection](../../wtk/references/verify-core.md#fault-injection-standard-ui) in a scratch
worktree for each check on `checks.md`'s `Risk:` line and each `unsure` row, five faults at most,
and name the check in each `Faults injected` row. With `Risk: none` and no `unsure` row there is
nothing to inject and no section to write. Under `light` it never runs.

## 5. Walk the flow with the user (user-facing only)

Only where human judgment decides the outcome - a UI flow, an interaction pattern. Backend and
infrastructure work is settled by the checks. Present one test at a time, expected outcome stated,
and log anything that is not a clear pass verbatim. Infer severity from the words, never ask for it, using the
[taxonomy](../../wtk-deep-review/references/taxonomy.md#severity): crash / error / exception →
Critical; doesn't work / wrong / missing → Major; slow / weird / off → Minor; colour / font /
spacing → assess against the binding visual contract (material drift is Major); unclear → Major.

## 6. Report

Write `.specs/features/<feature>/verification.md`. Start with `verified_sha`, the output of
`git rev-parse HEAD` when you began, then lead with the verdict.

```markdown
verified_sha: <full sha>

# <Feature> verification

**Verdict**: PASS
**Profile**: standard
**Diff range**: <base>..<head>
**Round**: 1 - full
**Verifier**: independent sub-agent (author != verifier)
**Quarantined tests**: none (or each test with its owner, cap and expiry)
**Persistence audit**: persistence-audit.md (or `n/a - <reason>`)

## Binding sources

| Source | Opened | Contradiction | Uncovered |
| --- | --- | --- | --- |
| design `03` overview | yes - artifact URL | none | - |

## Visual fidelity

| Source/revision | Source scale | Implementation revision | Screen/state | Viewport/scroll | Environment | Reference capture | Full-page capture | Viewport capture | Comparison | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frozen source revision / UI contract row | 1x | tested revision | screen and selected state | 390x844; scroll: 0,0 | runtime: Chromium 130 on Linux; scale: 1; fixtures: seeded; fonts/assets: loaded; theme: light | reference.png | full.png | viewport.png | independently inspected requirements, differences and interactions; explicit input-equivalence reason if reused | PASS |

## Checks

| Check | Test | Holds | Evidence |
| --- | --- | --- | --- |
| C1 | `tests/billing/dunning_test.<ext>` `failed_charge_suspends` | yes | `tests/billing/dunning_test.<ext>:118` - `<assertion: status == suspended>` |
| C2 | `tests/billing/status_map_test.<ext>` `every_provider_status` | unsure - asserts two of nine; closed by `a1b2c3d` | `tests/billing/status_map_test.<ext>:30` - `<assertion>` |

## Coverage

| Set (size) | Recomputed from | Member -> proof | Unproven |
| --- | --- | --- | --- |
| provider status -> local (9) | provider docs | C2, table-driven over all 9 | - |

## Test policy rows

| Row | Files it classifies | Required proof | Expectation met |
| --- | --- | --- | --- |
| Decides, reached across a boundary | `subscription.<ext>` | boundary C1 · own layer C2 | yes |

## Faults injected

| Check | Mutation | Location | Disposition |
| --- | --- | --- | --- |
| C1 | returned status `suspended` -> `cancelled` | `subscription.<ext>:88` | killed |
| C2 | log level `info` -> `debug` | `subscription.<ext>:97` | arid - logging only, no decision reads it |

## Mutation run

| Command | Scope | Killed | Survived |
| --- | --- | --- | --- |
| the project's declared mutation command | files or line ranges of `<base>..<head>` | 41 | 1 |

## Gate

`<command>` - <N> passed, 0 failed
```

A non-empty `Contradiction` or `Uncovered` cell, a `Disposition` other than `killed`,
`equivalent - <reason>`, `arid - <reason>` or (outside `Risk:` checks) `accepted - <reason>`, more run
survivors than recorded survivor rows, a non-empty
`Unproven` cell, a check whose `Holds` is not `yes` without a closing commit, a `proofs.md` row that is not `pass` or
was written at another `HEAD`, or an unmet `Test policy` row all mean the
verdict is FAIL. The gate script reads those columns and refuses a PASS its own rows contradict,
so do not soften a row to fit a verdict - change the verdict.

Then run the completion gate and return a compact verdict in chat:

```bash
python3 <skill-dir>/scripts/validate_verification.py <feature>
```

`0` is a report that was read and held up. `1` is a report its own rows contradict. `2` is
**gated nothing** - the feature or the report could not be resolved - and it is not a pass:
name the feature explicitly rather than letting it search.

```markdown
## Verification: <feature> - PASS

**Checks**: 12/12 proven with located evidence
**Coverage**: 5 sets recomputed, 0 members unproven
**Faults**: 2 injected on `Risk:` checks, 2 killed
**Gate**: 138 passed, 0 failed
**Report**: `.specs/features/<feature>/verification.md`

**Ranked gaps** (if FAIL):
1. <gap> - <check id> - <file:line or "no evidence">
```

## What fails the feature

A FAIL, a surviving mutant on a `Risk:` check, an unmet `Test policy` row, a check contradicting a binding
source, an element or an **arrangement** a binding source decides that neither a check nor a PASS
paired capture covers, a blanket exemption in
place of an enumerated one, a binding source recorded as opened that nobody actually saw, an
unproven coverage member, or any check without a located `file:line`.

**A composition finding fails at the same weight as a wrong label**, and that has to be said because
it does not feel that way: a missing substring in a CTA reads as a defect while "this screen is a
different composition" reads as feedback. The second is the larger failure and the one that survives
to production, so it carries a FAIL to the last round rather than softening into a note.

Route gaps back to an implementer as fix work and re-verify without asking, for as long as each round
closes gaps; halt under [escalation](../../wtk/references/review-rounds.md#escalation) only when the
same gap stalls. A `fails` row in `persistence-audit.md` routes back the same way.

After a passing report, the coordinator runs the feature's
[Deep Review](../../wtk/references/review-rounds.md#deep-review-on-every-feature) before QA and delivery.

## Re-verifying after a fix

A later round is scoped by two things: **the fix's diff, and every verdict that was not PASS.**
Anything else carries forward. Re-running the whole review to reconfirm what a fix could not have
touched is the cost the three-round bound multiplies by three.

Rerun only evidence invalidated by the fix's causal delta. Reuse other proofs after independently
checking their tested code, transitive dependencies, fixtures, configuration and relevant runtime.
A failed full run is retained as such; focused retests can prove its corrections without claiming
that a new full run passed. Full-gate escalation follows `.agents/skills/wtk/references/validation.md`.

Everything carried forward identifies its source: mark sections `verified at <sha>` or
`carried from <sha>` with the input-equivalence reason and retain `Round: 2 - scoped` in the header.

Then scope by the diff, not by the fix's intent - a fix to a shared helper, a fixture or a config
has a wider blast radius than its description:

- **Faults** (`standard`, `ui`)**:** re-inject on the surfaces the fix touched, and on any it
  created. A fix that *adds* an assertion is the common case, and its new surface has never been
  made to fail once.
- **Coverage** (`standard`, `ui`)**:** recompute the rows whose authority the fix touched. A fix
  that adds a branch adds a member.
- **Citations:** refresh the files the fix touched; line numbers move.
- **`Test policy` rows:** re-judge the unmet ones, plus any row classifying a touched file.
- **Step 1:** only where the fix touched the interface, and only for those screens.

## 7. Distill lessons

The closing action, immediately after the report is written. Turn each grounded failure - a
surviving mutant, a precision gap, a failed check, an unproven member - into one reusable
project-local lesson via `scripts/lessons.py`. A clean PASS records nothing, and that is correct
rather than a miss. Commands and phrasing rules: [memory.md](memory.md).
