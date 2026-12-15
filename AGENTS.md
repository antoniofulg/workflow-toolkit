# Workflow Toolkit source pack

Edit `.agents/skills/` directly. `.claude/skills/` contains aliases; `CLAUDE.md` imports this file.
`README.md` owns installation and companion guidance. Only the skill directories ship to consuming
projects. Keep their product policies, runtime choices and QA records out of this checkout.

## Route the work

Start with [wtk](.agents/skills/wtk/SKILL.md). Its operation table routes shared references;
load only those matching the current work. Editing the toolkit itself is not a `wtk-setup` interview.
Read [context budget](.agents/skills/wtk/references/context-budget.md) before editing instructions.

- For bounded maintenance, edit directly and follow [validation](.agents/skills/wtk/references/validation.md),
  including fix verification where required. Continue authorized work through local commit.
- For features, coordinate `Feature -> Slice -> Check` unless assigned a narrower role. Follow
  `wtk-lean` for approval and dispatch one sequential Lean builder. Stay to coordinate a fresh
  full-range Verifier, Deep Review on every feature until `SHIP`
  ([review rounds](.agents/skills/wtk/references/review-rounds.md#deep-review-on-every-feature),
  `stall_attempts = 3`), applicable QA and cleanup. Planning-only requests end at the plan.
- Before delegation, follow [agent selection](.agents/skills/wtk/references/agent-selection.md).
  A fresh session uses the same checkout. Never share a test server between checkouts.
- Remote delivery follows `wtk-ship`. Its invocation or a human go-ahead on proven work authorizes
  push, one PR and merge after readiness checks, unless told to stop at the PR. Never infer deploy,
  release, production mutations, force-push, direct push to `main` or unrelated remote authority.

## Optimization priorities

Optimize WTK for correct, reliable completion of the user's requirements with minimal unnecessary
intervention. Prefer extra reasoning or verification when it improves outcomes. Compare representative
tasks at equal proof coverage before optimizing time or tokens. Shorter instructions alone prove nothing.

## Source-pack constraints

- Write project artifacts in English. Remove obsolete paths; migrate all consumers, schemas,
  tests and documentation together. No compatibility layers.
- Never weaken or skip a test, or delete one, to make a red gate pass. Removing a redundant test
  is a separate, reviewed change under the [test-pruning procedure](.agents/skills/wtk/references/test-contract.md#pruning).
- For a rule spanning documents or a past decision, start at [the knowledge index](knowledge/wiki/index.md)
  and follow the concept to its sources. Do not invent invariant IDs. Offer to record missing durable
  decisions at a named destination; `knowledge/` writes require consent and the
  [wiki procedure](.agents/skills/wtk-knowledge-check/references/knowledge-wiki.md).

## Local proof and commit

Use the existing formatter when configured. Select by impact: `node --test tests/skills/distribution.test.js`
for packaging, discovery and links; `bun test tools/shared/tests/qa-skills.test.ts` for cross-skill
contracts; `python3 tools/test_<area>.py` for the owning workflow. `bun run test:all` includes
Python; `bun run test` does not. Report [evidence](.agents/skills/wtk/references/evidence.md) before commit.

Use Conventional Commits `<type>(<scope>): <description>` with `feat|fix|refactor|perf|docs|test|build|ci`.
One commit per task or review-remediation batch. After a failed hook, fix and commit anew; never amend.

## wtk-lean

profile: standard
