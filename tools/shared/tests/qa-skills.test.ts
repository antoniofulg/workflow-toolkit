import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { describe, expect, it } from "bun:test";

const repositoryRoot = process.cwd();

function readRepositoryFile(relativePath: string): string {
  return readFileSync(join(repositoryRoot, relativePath), "utf8");
}

function isIgnored(relativePath: string): boolean {
  try {
    execFileSync("git", ["check-ignore", "--no-index", "--quiet", "--", relativePath], {
      cwd: repositoryRoot,
      stdio: "ignore",
    });
    return true;
  } catch {
    return false;
  }
}

function parseSkillMetadata(source: string, relativePath: string): { name: string; description: string } {
  const frontmatter = source.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)?.[1];
  const name = frontmatter?.match(/^name:\s*(.+)$/m)?.[1]?.trim();
  const description = frontmatter?.match(/^description:\s*(.+)$/m)?.[1]?.trim();

  if (!name || !description) {
    throw new Error(`Missing valid initial frontmatter in ${relativePath}`);
  }

  return { name, description };
}

function skillMetadata(relativePath: string): { name: string; description: string } {
  return parseSkillMetadata(readRepositoryFile(relativePath), relativePath);
}

function normalizePacket(source: string): string {
  return source.replaceAll("`", "").replace(/\s+/g, " ").trim();
}

function runBunVersionSensor(versionSource: string, replacement: string): void {
  const root = mkdtempSync(join(tmpdir(), "bun-version-sensor-"));
  const preload = join(root, "preload.ts");
  const marker = join(root, "marker.txt");
  const suite = join(root, "marker.test.ts");

  try {
    writeFileSync(preload, versionSource.replace("Bun.version", replacement), "utf8");
    writeFileSync(
      suite,
      `import { writeFileSync } from "node:fs";\nwriteFileSync(${JSON.stringify(marker)}, "ran");\n`,
      "utf8",
    );

    const result = spawnSync(process.execPath, ["test", "--preload", preload, suite], {
      cwd: root,
      encoding: "utf8",
    });

    expect(result.status).not.toBe(0);
    expect(existsSync(marker)).toBe(false);
    expect(`${result.stdout}${result.stderr}`).toContain("Bun 1.4.x is required");
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

const activeAuthorityRoots = [
  "AGENTS.md",
  "README.md",
  "knowledge",
  "package.json",
  "bunfig.toml",
  "scripts",
  "tools",
  ".agents/skills",
] as const;

const historicalAuthorityAllowlist = [
  /^CHANGELOG\.md$/,
  /^\.specs\//,
  /^knowledge\/raw\//,
] as const;

function trackedRepositoryPaths(): string[] {
  return execFileSync("git", ["ls-files"], {
    cwd: repositoryRoot,
    encoding: "utf8",
  })
    .trim()
    .split("\n")
    .filter(Boolean);
}

function isUnderRoot(relativePath: string, root: string): boolean {
  return relativePath === root || relativePath.startsWith(`${root}/`);
}

function isHistoricalAuthority(relativePath: string): boolean {
  return historicalAuthorityAllowlist.some((pattern) => pattern.test(relativePath));
}

function isTestSource(relativePath: string): boolean {
  return /(?:^|\/)(?:test_[^/]*\.py|[^/]*\.test\.ts)$/.test(relativePath);
}

type RepositoryReader = (relativePath: string) => string;

function activeAuthorityPaths(paths: string[]): string[] {
  return paths.filter(
    (relativePath) =>
      existsSync(join(repositoryRoot, relativePath)) &&
      activeAuthorityRoots.some((root) => isUnderRoot(relativePath, root)) &&
      !isHistoricalAuthority(relativePath) &&
      !isTestSource(relativePath),
  );
}

function forbiddenAuthorityViolations(
  paths: string[],
  read: RepositoryReader = readRepositoryFile,
): string[] {
  const scannedPaths = activeAuthorityPaths(paths);
  const forbiddenCommands = [
    /(?:^|[`$>#;&|]\s*)npm\s+(?!(?:pack\s+--pack-destination\s+\S+(?:\s*#.*)?$|exec\s+--yes\s+--package\s+\S+\s+--\s+my-workflow\s+(?:plan|apply|resolve|status)\b))\S+/i,
    /(?:^|[`$>#;&|]\s*)npx\s+(?!(?:skills(?:@latest)?\s+(?:add|list|update)\b|workflow-toolkit\s+install|wtk\s+install|scripts\s+install|--yes\s+<approved-package>@<exact-version>(?:\s+(?:plan|apply|resolve|status)\b|(?=\s*`|$))))\S+/i,
    /\bvitest\s+(?:run|--|[A-Za-z])/i,
    /\btsx\s+(?:--|[A-Za-z])/i,
    /(?:from|require)\s*[(]?['"]yaml['"]/i,
  ];
  return scannedPaths.flatMap((relativePath) => {
    const lines = read(relativePath).replace(/\\\r?\n\s*/g, " ").split(/\r?\n/);
    return lines.flatMap((line, index) =>
      forbiddenCommands.some((pattern) => pattern.test(line))
        ? [`${relativePath}:${index + 1}: ${line.trim()}`]
        : [],
    );
  });
}

function documentedBunScripts(
  paths: string[],
  read: RepositoryReader = readRepositoryFile,
): string[] {
  const scripts = new Set<string>();
  for (const relativePath of activeAuthorityPaths(paths)) {
    for (const match of read(relativePath).matchAll(/\bbun run ([A-Za-z0-9][A-Za-z0-9:_-]*)\b/g)) {
      scripts.add(match[1]!);
    }
  }
  return [...scripts].sort();
}

describe("QA workflow artifact policy", () => {
  it("IT-025 routes behavior-preserving UI corrections by intent and evidence", () => {
    const gates = readRepositoryFile(".agents/skills/wtk/references/validation.md");
    const qaExecution = readRepositoryFile(".agents/skills/wtk-qa-execute/references/qa-execution.md");
    const scenarios = readRepositoryFile(".agents/skills/wtk-qa/references/qa-scenarios.md");
    const review = readRepositoryFile(".agents/skills/wtk/references/review-rounds.md");
    const implement = readRepositoryFile(".agents/skills/wtk-implement/SKILL.md");
    const tasks = readRepositoryFile(".agents/skills/wtk-plan/SKILL.md");
    const checklist = readRepositoryFile(".agents/skills/wtk-implement/references/checklist-format.md");
    expect(gates).toContain("not promoted to full e2e");
    expect(qaExecution).toContain("receives no QA Plan/Execute cycle");
    expect(scenarios).toContain("does not create/reset a scenario or start a QA");
    expect(review).toContain("issue` is neutral");
    expect(implement).toContain("Every check names its **proof**");
    expect(implement).not.toContain("Build + lint + all tests");
    expect(tasks).toContain("observable criteria with concrete values");
    expect(checklist).toContain("one** observable claim");
    expect(checklist).toContain("Proof:");
    expect(checklist).not.toContain("[full gate command");
  });

  it("IT-007 ignores generated Deep Review output but keeps learnings eligible", () => {
    const gitignore = readRepositoryFile(".gitignore");

    expect(gitignore).toContain(".wtk-deep-review/*");
    expect(gitignore).toContain("!.wtk-deep-review/learnings.md");
    expect(isIgnored(".wtk-deep-review/findings.md")).toBe(true);
    expect(isIgnored(".wtk-deep-review/qa-skills-t1/agents/cohort-c01.json")).toBe(true);
    expect(isIgnored(".wtk-deep-review/learnings.md")).toBe(false);
  });

  it("IT-014 leaves feature workflow state to consuming projects", () => {
    const readme = readRepositoryFile("README.md");
    const artifactLifecycle = readRepositoryFile(".agents/skills/wtk/references/artifacts.md");

    expect(isIgnored(".specs/features/qa-skills/spec.md")).toBe(false);
    expect(isIgnored(".specs/STATE.md")).toBe(false);
    expect(isIgnored(".specs/AD-INDEX.md")).toBe(false);
    const packaged = JSON.parse(readRepositoryFile("package.json")) as { files: string[] };
    expect(packaged.files.some((entry) => entry.startsWith(".specs"))).toBe(false);
    expect(readme.replace(/\s+/g, " ")).toContain(
      "Feature workflow state follows the [artifact lifecycle]",
    );
    const lifecycle = artifactLifecycle.replace(/\s+/g, " ");
    expect(lifecycle).toContain("`.specs/features/` is transient Lean workflow state");
  });

  it("IT-015 treats Lean proof state as the commit precondition", () => {
    const agents = readRepositoryFile("AGENTS.md");
    const lean = readRepositoryFile(".agents/skills/wtk-lean/SKILL.md");
    const implementer = readRepositoryFile(".agents/skills/wtk-implement/SKILL.md");
    const memory = readRepositoryFile(".agents/skills/wtk-lean/references/memory.md");

    expect(agents).toContain("Feature -> Slice -> Check");
    expect(lean).toContain("checks.md");
    expect(lean).toContain("verification.md");
    expect(memory).toContain("checks.md");
    expect(implementer).toContain("Every check names its **proof**");
    expect(lean).toContain("checks.md");
    expect(lean).toContain("same turn after the feature's last commit");
    expect(lean).toContain("one fresh Verifier");
  });

});

describe("canonical QA skills", () => {
  const qaPlanPath = ".agents/skills/wtk-qa-plan/SKILL.md";
  const qaExecutePath = ".agents/skills/wtk-qa-execute/SKILL.md";

  it("UT-001 installs one attributed slice-native workflow authority", () => {
    const skill = readRepositoryFile(".agents/skills/wtk/SKILL.md");
    const notice = readRepositoryFile(".agents/skills/wtk-lean/NOTICE.md");
    const validator = readRepositoryFile(".agents/skills/wtk-lean/SKILL.md");
    const tasksReference = [
      readRepositoryFile(".agents/skills/wtk-plan/SKILL.md"),
      readRepositoryFile(".agents/skills/wtk-plan/references/document-format.md"),
    ].join("\n");
    const activeContract = [
      skill,
      notice,
      readRepositoryFile(".agents/skills/wtk-lean/references/build.md"),
      tasksReference,
      readRepositoryFile(".agents/skills/wtk-implement/SKILL.md"),
    ].join("\n");

    expect(skillMetadata(".agents/skills/wtk/SKILL.md").name).toBe("wtk");
    expect(existsSync(join(repositoryRoot, ".agents/skills/tlc-spec-driven"))).toBe(false);
    expect(notice).toContain("Felipe Rodrigues");
    expect(notice).toContain("CC BY 4.0");
    expect(notice).toContain(
      "https://github.com/tech-leads-club/agent-skills/tree/main/packages/skills-catalog/skills/(development)/tlc-spec-lean",
    );
    expect(activeContract).not.toMatch(/phase[- ]batch|Batch complete|opt[- ]in/i);
    expect(activeContract).not.toMatch(/after the last task of the feature/i);
    expect(tasksReference).toContain("one task for the whole source");
    expect(tasksReference).not.toMatch(
      /task-budgeted dispatch|whole phases|phases? (?:run|are ordered|complete) in sequence|phase boundaries/i,
    );
    expect(activeContract).toContain("whole slices");
    expect(activeContract).toContain("fresh Verifier");
    expect(validator).toContain("one fresh Verifier over `<feature base>..HEAD`");
    expect(validator).toContain("whole slices");
    expect(validator).not.toContain("After all tasks for a feature (or priority group) are done");
  });

  it("IT-001 exposes model-invoked skills with matching names", () => {
    for (const [relativePath, expectedName, inspirationUrl] of [
      [qaPlanPath, "wtk-qa-plan", "https://github.com/pedronauck/skills/tree/main/skills/mine/qa-report"],
      [qaExecutePath, "wtk-qa-execute", "https://github.com/pedronauck/skills/tree/main/skills/mine/qa-execution"],
    ] as const) {
      const source = readRepositoryFile(relativePath);
      const metadata = skillMetadata(relativePath);

      expect(metadata.name).toBe(expectedName);
      expect(source).toContain("metadata:");
      expect(source).toContain("author: Antonio Fulgêncio");
      expect(source).toContain("## Provenance");
      expect(source).toContain("Pedro Nauck");
      expect(source).toContain("original project-owned adaptation");
      expect(source).toContain(inspirationUrl);
      expect(source).not.toMatch(/\b(?:copied verbatim|literal copy|copied literally)\b/i);
      expect(source).not.toContain("disable-model-invocation");
      expect(source).toContain("Use when");
      expect(source).toContain("Don't use for");
    }
  });

  it("IT-022 keeps companion skills optional", () => {
    for (const name of ["ponytail", "prompt-review", "security-review"] as const) {
      expect(existsSync(join(repositoryRoot, ".agents/skills", name))).toBe(false);
    }
    const readme = readRepositoryFile("README.md");
    expect(readme).toContain("dietrichgebert/ponytail");
    expect(readme).toContain("antoniofulg/security-lifecycle");
  });

  it("IT-002 keeps QA routes, references, and non-author boundaries intact", () => {
    const qaPlan = normalizePacket(readRepositoryFile(qaPlanPath));
    const qaExecute = normalizePacket(readRepositoryFile(qaExecutePath));

    for (const [source, references] of [
      [qaPlan, ["docs/qa/journeys/", "docs/qa/scenarios/", "docs/qa/charters/", "wtk-qa-execute"]],
      [qaExecute, ["docs/qa/reports/", "docs/qa/bugs/", "references/fix-loop.md", "references/session-protocol.md"]],
    ] as const) {
      for (const reference of references) expect(source).toContain(reference);
      expect(source).toContain("qa-scenarios.md");
    }
    for (const reference of ["fix-loop.md", "session-protocol.md"]) {
      expect(existsSync(join(repositoryRoot, ".agents/skills/wtk-qa-execute/references", reference))).toBe(true);
    }
    // Semantic boundaries tolerate wrapping; prose style and probe counts are not contracts.
    expect(qaPlan).toMatch(/standalone planning request stops/i);
    expect(qaPlan).toMatch(/Neither phase changes product code/);
    expect(qaExecute).toMatch(/does not write product code, install a framework, invent a command, or replace the automated gate/);
    expect(qaExecute).toMatch(/Stop unsafe or dependent paths/);
    expect(qaExecute).toMatch(/independent paths on the same frozen snapshot/);
    expect(qaExecute).toMatch(/same non-author Verifier may resume/);
    expect(qaExecute).toMatch(/identifying the new snapshot and resetting the environment/);
  });


  it("loads execution metrics only from one opt-in router line", () => {
    const reference = ".agents/skills/wtk/references/execution-metrics.md";
    expect(existsSync(join(repositoryRoot, reference))).toBe(true);
    const linksTo = (owner: string) =>
      [...readRepositoryFile(owner).matchAll(/\[[^\]]+\]\(([^)]+)\)/g)]
        .map((match) => resolve(repositoryRoot, dirname(owner), match[1]!))
        .includes(resolve(repositoryRoot, reference));
    const routerLine = readRepositoryFile(".agents/skills/wtk/SKILL.md")
      .split("\n")
      .filter((line) => line.includes("references/execution-metrics.md"));
    expect(routerLine).toHaveLength(1);
    expect(routerLine[0]).toMatch(/opts into execution metrics/);
    expect(readRepositoryFile(reference)).toMatch(/Without that declaration, collect nothing/);
    expect(normalizePacket(readRepositoryFile(".agents/skills/wtk-deep-review/SKILL.md"))).toContain(
      "When the project's AGENTS.md opts into execution metrics, follow [execution metrics]",
    );
    for (const skill of ["wtk-lean", "wtk-implement", "wtk-ship", "wtk-reuse-review", "wtk-qa-execute"]) {
      expect(linksTo(`.agents/skills/${skill}/SKILL.md`)).toBe(false);
    }
  });

  it("IT-008 keeps both descriptions within the authoring contract", () => {
    for (const relativePath of [qaPlanPath, qaExecutePath]) {
      const { name, description } = skillMetadata(relativePath);

      expect(name).toMatch(/^[a-z0-9]+(?:-[a-z0-9]+)*$/);
      expect(name.length).toBeLessThanOrEqual(64);
      expect(description.length).toBeLessThan(1024);
      expect(description.trim().length).toBeGreaterThan(0);
    }

    expect(() => parseSkillMetadata("name: wtk-qa-plan\ndescription: misplaced", "fixture")).toThrow(
      "Missing valid initial frontmatter",
    );

    const reviewRounds = readRepositoryFile(".agents/skills/wtk/references/review-rounds.md");
    expect(reviewRounds).toContain("fingerprint = requirement + root cause + failure path");
    expect(reviewRounds).toContain("Rewording or reopening a finding preserves its fingerprint and its attempt count");
    expect(reviewRounds).toContain("a distinct finding starts at zero");
    expect(reviewRounds).not.toMatch(/one global (?:remediation|blocker) counter/i);
    expect(reviewRounds).not.toMatch(/review_convergence|remediation\.py/);

    expect(readRepositoryFile(".agents/skills/wtk-ship/SKILL.md")).toContain("Confirmed Critical, Major,");
    // The router no longer restates the loop; it routes to the phase skills that own it.
    const router = readRepositoryFile(".agents/skills/wtk/SKILL.md");
    expect(router).toContain("wtk-implement");
    expect(router).toContain("wtk-lean");
    expect(readRepositoryFile(".agents/skills/wtk-lean/SKILL.md")).toContain(
      "validate_verification.py",
    );
  });

  it("IT-003 dispatches all QA phases through each existing Verifier", () => {
    const lean = readRepositoryFile(".agents/skills/wtk-lean/SKILL.md");
    const qaPlan = readRepositoryFile(".agents/skills/wtk-qa-plan/SKILL.md");
    const qaExecute = readRepositoryFile(".agents/skills/wtk-qa-execute/SKILL.md");
    const reviewRounds = readRepositoryFile(".agents/skills/wtk/references/review-rounds.md");
    const wtkShip = readRepositoryFile(".agents/skills/wtk-ship/SKILL.md");

    expect(lean).toContain("one fresh Verifier over `<feature base>..HEAD` with every check");
    expect(qaPlan).toContain("wtk-qa-execute");
    expect(qaExecute).toContain("same non-author Verifier");
    expect(qaExecute).toContain("Do not walk a tree while it is being changed");
    expect(reviewRounds).toContain("The selected `verification` or `qa` stage executes exactly one phase per packet");
    expect(reviewRounds).toContain("Deep-review is a separate orchestrator stage, not a Verifier phase");
    expect(reviewRounds).not.toContain("The existing provider `verifier` performs all stages");
    expect(reviewRounds).not.toMatch(/provider `verifier`[^.]*wtk-deep-review/i);
    const remediation = reviewRounds.slice(
      reviewRounds.indexOf("## Escalation"),
      reviewRounds.indexOf("## Requirement and contract parity"),
    );
    expect(remediation).toContain("While a remediation check leaves a Critical/Major open");
    expect(remediation).toContain("run its scoped gate after every attempt");
    expect(remediation).toContain(
      "Halt after three attempts (`stall_attempts`) on the same fingerprint or Verifier gap without measurable progress",
    );
    expect(remediation).toContain("If the gate is unavailable, halt immediately");
    expect(remediation.indexOf("While a remediation check leaves a Critical/Major open")).toBeLessThan(
      remediation.indexOf("run its scoped gate after every attempt"),
    );
    expect(wtkShip).toContain("close_feature.py");
    expect(wtkShip).toContain("feature branch push, one pull request, and merge");
  });

  it("IT-004 keeps QA scenario fields and statuses in one authoritative guideline", () => {
    const scenarioGuideline = readRepositoryFile(".agents/skills/wtk-qa/references/qa-scenarios.md");
    const executionGuideline = readRepositoryFile(".agents/skills/wtk-qa-execute/references/qa-execution.md");
    const reviewGuideline = readRepositoryFile(".agents/skills/wtk/references/review-rounds.md");

    expect(scenarioGuideline).toContain("Field rules");
    expect(scenarioGuideline).toContain("Status enums");
    expect(executionGuideline).toContain("qa-scenarios.md");
    expect(executionGuideline).toContain("wtk-qa-plan");
    expect(executionGuideline).toContain("wtk-qa-execute");
    expect(executionGuideline).not.toMatch(/(?:^|\n)(?:id|qa_status|fix_status|retest_status):/);
    expect(executionGuideline).not.toContain("docs/qa/protocol.md");
    expect(executionGuideline).not.toContain("docs/qa/tours.md");
    expect(executionGuideline).not.toContain("docs/qa/edge-cases.md");
    expect(executionGuideline.split(/\r?\n/).length).toBeLessThanOrEqual(60);
    expect(reviewGuideline).toContain("qa-scenarios.md");
    expect(reviewGuideline.trimEnd().split(/\r?\n/).length).toBeLessThanOrEqual(160);

    const approvedLoopRule =
      normalizePacket(reviewGuideline).match(/2\. \*\*Nitpicks never trigger a review\.\*.*?(?=3\. \*\*)/)?.[0] ?? "";
    for (const anchor of [
      "active, already-approved review loop",
      "fix blocking findings",
      "without new human approval",
      "one remediation batch, then one remediation check",
      "scoped gate",
      "after each correction",
      "a one-job incremental wtk-deep-review over reviewed_head..HEAD",
      "Repeat batch + check until no Critical/Major is open",
      "default three-attempt stall bound halts",
      "escalate only",
      "post-fix gate fails",
      "stall threshold is reached for the same fingerprint",
      "remote actions retain separate approval requirements",
    ]) {
      expect(approvedLoopRule).toContain(anchor);
    }
    expect(approvedLoopRule.indexOf("one remediation batch, then one remediation check")).toBeLessThan(
      approvedLoopRule.indexOf("Repeat batch + check until no Critical/Major is open"),
    );
    expect(approvedLoopRule.indexOf("Repeat batch + check until no Critical/Major is open")).toBeLessThan(
      approvedLoopRule.indexOf("without new human approval"),
    );
    expect(approvedLoopRule.indexOf("without new human approval")).toBeLessThan(
      approvedLoopRule.indexOf("scoped gate after each correction"),
    );
    expect(approvedLoopRule.indexOf("scoped gate after each correction")).toBeLessThan(
      approvedLoopRule.indexOf("escalate only"),
    );
    expect(approvedLoopRule.indexOf("escalate only")).toBeLessThan(
      approvedLoopRule.indexOf("stall threshold is reached for the same fingerprint"),
    );
    expect(approvedLoopRule).not.toMatch(/ask(?: the human)? whether to fix/i);
    expect(readRepositoryFile(".agents/skills/wtk-deep-review/SKILL.md")).toContain(
      "FIX_BEFORE_SHIP` is actionable, not a prompt for approval",
    );

    expect(executionGuideline).toContain("docs/qa/README.md");
    expect(executionGuideline).not.toMatch(
      /(?:^|\n)\s*(?:id|area|title|persona|journey|expected|entry_points|qa_status|bug_ids|fix_status|retest_status|fix_commits|evidence|last_report|overlaps):/m,
    );
    expect(executionGuideline).not.toMatch(/(?:Field rules|Status enums|qa_status:\s*(?:untested|pass|fail))/i);
  });

  it("IT-022 reconciles reusable QA charters, spec-anchored cases, and filed-issue QA", () => {
    const execution = readRepositoryFile(".agents/skills/wtk-qa-execute/references/qa-execution.md");
    const qaPlan = readRepositoryFile(".agents/skills/wtk-qa-plan/SKILL.md");
    const testContract = readRepositoryFile(".agents/skills/wtk/references/test-contract.md");
    const reviewRounds = readRepositoryFile(".agents/skills/wtk/references/review-rounds.md");

    expect(normalizePacket(qaPlan)).toMatch(/Reuse an existing charter/);
    expect(normalizePacket(qaPlan)).toMatch(/preserve historical charters/);
    expect(normalizePacket(qaPlan)).toMatch(/only for a new or changed mission/);
    expect(execution).toContain(".agents/skills/wtk-qa-execute/references/fix-loop.md");

    expect(testContract).toContain("Every case maps to a spec acceptance criterion");
    expect(testContract).toContain("clarify the acceptance criterion before adding a case");
    expect(testContract).toContain("Never create a case solely because a");
    expect(testContract).toContain("[Lean checks reference](../../wtk-lean/references/checks.md)");
    expect(testContract).toContain("only schema and");
    expect(testContract).toContain("standard` and `ui` inject faults only for the checks the");
    expect(testContract).toContain("`light` injects none");
    expect(testContract).toContain("owning check or slice");
    expect(testContract).not.toContain("## Unit");
    expect(testContract).not.toContain("Every ID is assigned to exactly one check");
    expect(testContract).not.toContain("Every check has one proof");
    expect(testContract).not.toContain("Test Coverage Matrix");
    expect(testContract).not.toContain("implementing task");
    expect(testContract).not.toContain("Unit cases come from every component");
    expect(testContract).not.toContain("integration cases from every component boundary");

    const filedIssueRule = reviewRounds.slice(
      reviewRounds.indexOf("## Fixing a filed issue"),
      reviewRounds.indexOf("## Escalation"),
    );
    expect(filedIssueRule).toContain("If the fix changes user-visible behaviour");
    expect(filedIssueRule).toContain("flag its scenario");
    expect(filedIssueRule).toContain("walk it");
    expect(filedIssueRule).toContain("fresh Verifier");
    expect(filedIssueRule).not.toMatch(/no verifier/i);
  });

  it("scales fix verification by risk and batches remediation", () => {
    const gates = readRepositoryFile(".agents/skills/wtk/references/validation.md");
    const rule = gates
      .slice(gates.indexOf("## Fix verification"), gates.indexOf("## Run and reuse evidence"))
      .replace(/\s+/g, " ");
    expect(rule).toContain("every batch of fixes");
    expect(rule).toContain("CI/CD workflows, data or migrations, regardless of size");
    expect(rule).toContain("A small local fix skips the Verifier when all hold");
    expect(rule).toContain("hosted CI is the independent check");
    expect(rule).toContain("when the class is unclear, verify");
    expect(rule).toContain("one fresh Verifier checks the whole remediation range, not each commit");
    expect(rule).not.toContain("Every fix, correction or refactor");
  });

  it("IT-013 records the selected QA adapter and checkout-local evidence", () => {
    const qaExecute = readRepositoryFile(".agents/skills/wtk-qa-execute/SKILL.md");

    expect(qaExecute).toContain("docs/qa/README.md");
    expect(qaExecute).toMatch(/Report the exact adapter, path, evidence, and\s+limitation/);
    expect(qaExecute).toMatch(/does not write product code, install a framework, invent a\s+command/);

    expect(qaExecute).toContain("existing browser, API, CLI, mobile, or manual adapter");
    expect(qaExecute).toMatch(/Report the exact adapter, path, evidence, and\s+limitation/);
    expect(qaExecute).toContain("raw evidence");
  });
});

describe("configurable review policy", () => {
  it("uses the canonical hierarchy and approved workflow defaults", () => {
    const agents = readRepositoryFile("AGENTS.md");
    const reviewRounds = readRepositoryFile(".agents/skills/wtk/references/review-rounds.md");
    const wtkShip = readRepositoryFile(".agents/skills/wtk-ship/SKILL.md");
    const readme = readRepositoryFile("README.md");

    expect(agents).toContain("Feature -> Slice -> Check");
    expect(agents).toMatch(/agent selection.*agent-selection\.md/);
    expect(reviewRounds).toContain("wtk-lean/scripts/workflow_route.py");
    expect(reviewRounds).toContain("repeat until the verdict is `SHIP`");
    expect(reviewRounds).not.toMatch(/on demand by default/);
    expect(wtkShip).not.toContain("wtk-config");

    expect(readme).toMatch(/Agent selection.*agent-selection\.md/);
    expect(readme).toContain("fixed default `stall_attempts = 3`");
    expect(readme).toContain(".specs/features/<feature>/workflow.json");
    expect(readme).toMatch(/stage's role and resolved model\/effort/);
    expect(reviewRounds).toContain("wtk-deep-review** (resolved implementation groups)");
    expect(reviewRounds).not.toContain("wtk-deep-review** (every slice)");
    const finalGroupInstruction =
      "Before final QA, the feature's Deep Review reaches `SHIP`.";
    const qaHeading = "## The feature closing step";
    const remediationInstruction =
      "For QA code remediation, review only `reviewed_head..HEAD`, then re-walk affected scenario rows.";
    expect(reviewRounds).toContain(finalGroupInstruction);
    expect(reviewRounds.indexOf(finalGroupInstruction)).toBeLessThan(reviewRounds.indexOf(qaHeading));
    expect(reviewRounds).toContain(remediationInstruction);
    const deltaIndex = reviewRounds.indexOf("review only `reviewed_head..HEAD`");
    const rerunIndex = reviewRounds.indexOf("then re-walk affected scenario rows");
    expect(deltaIndex).toBeGreaterThan(-1);
    expect(deltaIndex).toBeLessThan(rerunIndex);
    expect(wtkShip).toContain("selected `wtk-deep-review`");
    expect(wtkShip).not.toContain("disable-model-invocation");
    expect(wtkShip).toContain("only when a human asks in this session to ship the work");
    for (const source of [agents, reviewRounds, wtkShip, readme]) {
      expect(source).not.toContain("wtk-config");
      expect(source).not.toContain("workflow_config.py");
    }
  });

  it("fixes wtk-deep-review defects in the feature run and files trigger-less Minors", () => {
    const reviewRounds = readRepositoryFile(".agents/skills/wtk/references/review-rounds.md");
    const wtkShip = readRepositoryFile(".agents/skills/wtk-ship/SKILL.md");
    const implement = readRepositoryFile(".agents/skills/wtk-implement/SKILL.md");
    const reviewOutput = readRepositoryFile(
      ".agents/skills/wtk-deep-review/references/output-contracts.md",
    );
    expect(reviewRounds).toContain("Fix every confirmed wtk-deep-review defect");
    expect(reviewRounds).toContain("except a Minor with no realistic trigger, which is filed as an issue");
    expect(reviewOutput).toContain("Minor defects without one, Trivials and advisories become follow-ups");
    expect(wtkShip).toContain("realistically triggered Minor");
    expect(reviewRounds).toContain("a Minor-only batch starts no full-feature Technical Verifier, QA phase, or remediation check, and gets [fix verification]");
    expect(reviewRounds).toContain("Trivials and advisories go to the pull request follow-up list");
    expect(reviewOutput).toContain("mandatory current-feature closeout batch");
    expect(wtkShip).toContain("Confirmed Critical, Major,");
    expect(implement).toContain("coherent pieces");
    expect(implement).toContain("fresh sub-agent");
  });

  it("keeps severity and volume in the taxonomy and blocks on declared invariants", () => {
    const reviewRounds = readRepositoryFile(".agents/skills/wtk/references/review-rounds.md");
    const taxonomy = normalizePacket(readRepositoryFile(".agents/skills/wtk-deep-review/references/taxonomy.md"));
    const verdict = normalizePacket(readRepositoryFile(".agents/skills/wtk-deep-review/references/output-contracts.md"));
    expect(reviewRounds).toContain("taxonomy.md#severity");
    expect(reviewRounds).not.toContain("| Severity | Meaning |");
    expect(reviewRounds).not.toMatch(/Above 20 findings/);
    expect(taxonomy).toContain("There is no numeric cap");
    expect(taxonomy).toContain(
      "A violation of an architecture invariant or module boundary that the project declares is a 🟠 Major defect, never an advisory",
    );
    expect(verdict).toContain("including a violated project-declared architecture invariant or module boundary");
    expect(normalizePacket(reviewRounds)).toContain(
      "The reviewer is a fresh agent without the author's transcript; a different model is preferred, not sufficient.",
    );
  });

  it("bridges workflow resolution and feature-closing QA ordering", () => {
    const specDriven = readRepositoryFile(".agents/skills/wtk/SKILL.md");
    const qaScenarios = readRepositoryFile(".agents/skills/wtk-qa/references/qa-scenarios.md");
    const gates = readRepositoryFile(".agents/skills/wtk/references/validation.md");
    const testContract = readRepositoryFile(".agents/skills/wtk/references/test-contract.md");
    const normalizedTestContract = testContract.replace(/\s+/g, " ");
    expect(specDriven).toContain("wtk-lean");
    expect(readRepositoryFile(".agents/skills/wtk-lean/scripts/workflow_route.py")).toContain("workflow.json");
    expect(specDriven).not.toContain("wtk-config");

    const closingQa =
      "The feature-closing QA session runs after the final implementation wtk-deep-review group";
    expect(qaScenarios).toContain(closingQa);
    expect(qaScenarios).not.toContain("The feature's last slice runs");
    expect(qaScenarios).not.toContain("A slice walks what it flags");
    for (const source of [
      readRepositoryFile(".agents/skills/wtk-qa-execute/references/qa-execution.md"),
      readRepositoryFile(".agents/skills/wtk/references/review-rounds.md"),
    ]) {
      expect(source).toContain("no slice runs QA");
      expect(source).not.toMatch(/public slices?|per-slice QA/i);
    }
    expect(gates).toContain(
      "| Closing a task with an e2e surface | The consuming project's scoped e2e gate, filtered by the feature marker |",
    );
    expect(normalizedTestContract).toContain(
      "The feature marker is the selector the consuming project's scoped e2e gate uses",
    );
  });
});

describe("repository intelligence policy", () => {
  it("IT-023 keeps routed tools standard, source-authoritative, and OpenDesign optional", () => {
    const uiux = readRepositoryFile(".agents/skills/wtk/references/ui-ux.md");
    const security = readRepositoryFile(".agents/skills/wtk/references/security.md");
    const normalizedUiux = uiux.replace(/\s+/g, " ");
    const normalizedSecurity = security.replace(/\s+/g, " ");

    expect(normalizedUiux).toContain("repository stores only the approved handoff");
    expect(normalizedUiux).toContain("`spec.md` → `uiux.md` → approved design");
    expect(normalizedUiux).toContain("tool or plugin output, then legacy mockup");
    expect(normalizedUiux).toContain("tool absence or failure falls back to the normal repository artifacts");
    expect(normalizedSecurity).toContain("isolated environment or with explicitly allowed directories");
    expect(normalizedSecurity).toContain("Validate destination paths and symlinks before the first write");
    expect(normalizedSecurity).toContain("never delete them automatically");
    expect(normalizedSecurity).toContain("SEC IDs trace to native `C<n>` checks, not tasks");
    expect(normalizedSecurity).toContain("Examples only — not a `checks.md` schema");
    expect(normalizedSecurity).not.toContain("assigned to exactly one task");
  });
});

describe("agent configuration", () => {
  it("IT-018 keeps optional native metadata and approved Deep Review dispatch aligned", () => {
    const route = readRepositoryFile(".agents/skills/wtk-lean/scripts/workflow_route.py");
    const lean = readRepositoryFile(".agents/skills/wtk-lean/SKILL.md");
    const packageJson = JSON.parse(readRepositoryFile("package.json")) as { files: string[] };

    expect(route).not.toContain("native_provider");
    expect(lean).toMatch(/agent selection.*agent-selection\.md/);
    expect(lean).toContain("--selection-file");
    expect(packageJson.files).not.toContain(".agents/skills/wtk-config");
    expect(existsSync(join(repositoryRoot, ".wtk.toml.example"))).toBe(false);

    for (const provider of ["claude", "codex", "cursor"] as const) {
      for (const role of ["planner", "implementer", "verifier", "explorer", "deep-reviewer", "designer"] as const) {
        const extension = provider === "codex" ? "toml" : "md";
        const relativePath = `.${provider}/agents/${role}.${extension}`;
        if (!existsSync(join(repositoryRoot, relativePath))) continue;
        const source = readRepositoryFile(relativePath);
        expect(source).toMatch(provider === "codex" ? /^model = ".+"$/m : /^model: .+$/m);
        if (provider === "codex") expect(source).toMatch(/^model_reasoning_effort = ".+"$/m);
        if (provider === "claude") expect(source).toMatch(/^effort: .+$/m);
        if (provider === "cursor") expect(source).toMatch(/^model: .+\[effort=.+\]$/m);
      }
    }

    const orchestration = readRepositoryFile(".agents/skills/wtk-deep-review/references/orchestration.md");
    const deepReviewSkill = readRepositoryFile(".agents/skills/wtk-deep-review/SKILL.md");

    expect(deepReviewSkill).toMatch(/agent selection.*agent-selection\.md/);
    expect(orchestration).toContain("**Skill-directed dispatch.**");
    const qaWrapper = readRepositoryFile(".agents/skills/wtk-qa/SKILL.md");
    expect(qaWrapper).not.toMatch(/^(?:context:\s*fork|agent:)/m);
    expect(qaWrapper).toMatch(/agent selection.*agent-selection\.md/);
  });
});

describe("adoption and public setup", () => {
  it("IT-005 publishes provenance for TLC, Deep Review, and QA inspirations", () => {
    const readme = readRepositoryFile("README.md");

    expect(readme).toContain("Antonio Fulgêncio");
    expect(readme).toContain("Tech Leads Club");
    expect(readme).toContain("https://github.com/tech-leads-club/agent-skills/tree/main/skills");
    expect(readme).toContain("Pedro Nauck");
    expect(readme).toContain("https://github.com/pedronauck/skills/tree/main/skills/mine");
  });

  it("IT-006 keeps the public README product-neutral", () => {
    const readme = readRepositoryFile("README.md");

    expect(readme).toContain("stack-agnostic");
    expect(readme).not.toMatch(/Creatista|antclips|hono|drizzle|tanstack|shadcn|better-auth|graphile/);
  });

  it("IT-010 makes adoption reviewable and routes QA by observability", () => {
    const readme = readRepositoryFile("README.md");
    const route = readRepositoryFile(".agents/skills/wtk-lean/scripts/workflow_route.py");

    expect(readme).toContain("skill installer");
    expect(readme).toContain("Optional project instructions");
    const qaPolicyPath = ".agents/skills/wtk-qa-execute/references/qa-execution.md";
    const qaPolicy = readRepositoryFile(qaPolicyPath);
    for (const phase of ["wtk-qa-plan", "wtk-qa-execute"]) expect(qaPolicy).toContain(phase);
    expect(readme).toContain("Recommended companion skills and tools");
    expect(readme).toMatch(/Agent selection.*agent-selection\.md/);
    expect(route).not.toContain("native_provider");
    expect(route).not.toContain(".wtk.toml");
  });

  it("IT-009 exposes the fixed layered adoption boundary", () => {
    const readme = readRepositoryFile("README.md");

    expect(readme).toContain("`wtk`");
    expect(readme).toContain("`wtk-lean`");
    expect(readme).toContain("`wtk-qa`");
    expect(readme).toContain("skill installer");
  });

  it("IT-019 keeps README installation prerequisites and bundled skills authoritative", () => {
    const readme = readRepositoryFile("README.md");

    expect(readme).toContain("self-contained");
    expect(readme).toContain("does not edit");
    expect(readme).toContain("Ponytail");
    expect(readme).toContain("Security lifecycle");
    expect(readme).toContain("Graphify");
    expect(readme).toContain("Graft");
  });

  it("IT-020 keeps the source pack free of project documentation", () => {
    expect(existsSync(join(repositoryRoot, "docs"))).toBe(false);
    expect(readRepositoryFile("README.md").replace(/\s+/g, " ")).toContain(
      "an installation carries only the skill directories",
    );
  });

  it("IT-011 keeps stack-specific QA capabilities in the operational profile", () => {
    const profile = readRepositoryFile(".agents/skills/wtk-qa-plan/references/profile.md");

    for (const capability of [
      "Public interfaces and area codes",
      "Runner or adapter",
      "Build/start path and health signal",
      "Authentication and session setup",
      "Limitations and unavailable surfaces",
    ]) expect(profile).toContain(capability);
    expect(profile).toContain("manifests or CI");
    expect(profile.toLowerCase()).toContain("fixtures or seed");
    expect(profile.toLowerCase()).toContain("cleanup");
    expect(profile.toLowerCase()).toContain("residue");
    expect(profile).toContain("Framework installation is");
  });

  it("IT-012 leaves adapter choice with the consuming project", () => {
    const profile = readRepositoryFile(".agents/skills/wtk-qa-execute/SKILL.md");
    const qaExecute = readRepositoryFile(".agents/skills/wtk-qa-execute/SKILL.md");

    for (const adapter of ["browser", "API", "CLI", "mobile", "manual"]) {
      expect(profile.toLowerCase()).toContain(adapter.toLowerCase());
      expect(qaExecute.toLowerCase()).toContain(adapter.toLowerCase());
    }
    expect(qaExecute).toContain("existing browser, API, CLI, mobile, or manual adapter");
    expect(qaExecute).toContain("does not write product code, install a framework, invent a");
  });

  it("IT-005 / AIM-11 reports release version and Bun lock identity consistently", () => {
    const manifest = JSON.parse(readRepositoryFile("package.json")) as {
      name?: string;
      version?: string;
      private?: boolean;
      packageManager?: string;
      scripts?: { test?: string };
    };
    const changelog = readRepositoryFile("CHANGELOG.md");
    const latestHeading = changelog.match(/^## \[(\d+\.\d+\.\d+)\]/m)?.[1];
    expect(manifest.version).toMatch(/^\d+\.\d+\.\d+$/);
    expect(manifest.name).toBe("workflow-toolkit");
    expect(manifest.private).toBe(true);
    expect(manifest.packageManager).toBe("bun@1.4.0");
    expect(manifest.scripts?.test).toBe("bun test && node --test tests/skills/*.test.js");
    expect(readRepositoryFile("bun.lock")).toContain('"name": "workflow-toolkit"');
    expect(existsSync(join(repositoryRoot, "package-lock.json"))).toBe(false);
    expect(latestHeading).toBe(manifest.version);
    const skillsRoot = join(repositoryRoot, ".agents/skills");
    const skillVersions = readdirSync(skillsRoot).map((skill) => [
      skill,
      readFileSync(join(skillsRoot, skill, "SKILL.md"), "utf8").match(/^  version: '(.+)'$/m)?.[1],
    ]);
    expect(skillVersions.length).toBe(16);
    expect(skillVersions).toEqual(skillVersions.map(([skill]) => [skill, manifest.version]));
    const agentBlockedSkills = readdirSync(skillsRoot).filter((skill) =>
      readFileSync(join(skillsRoot, skill, "SKILL.md"), "utf8").includes("disable-model-invocation"),
    );
    expect(agentBlockedSkills).toEqual([]);
    const pack = spawnSync(process.execPath, ["pm", "pack", "--dry-run", "--ignore-scripts"], {
      cwd: repositoryRoot,
      encoding: "utf8",
    });
    expect(pack.status).toBe(0);
    const packOutput = `${pack.stdout}${pack.stderr}`;
    for (const requiredPath of [
      ".agents/skills/wtk-lean/scripts/validate_verification.py",
      ".agents/skills/wtk-ship/scripts/close_feature.py",
      ".agents/skills/wtk-deep-review/SKILL.md",
      ".agents/skills/wtk/references/execution-metrics.md",
    ]) {
      expect(packOutput).toContain(requiredPath);
    }
    expect(readdirSync(repositoryRoot).filter((entry) => entry.endsWith(".tgz"))).toEqual([]);
  });
});

describe("Bun tooling runtime contract", () => {
  it("pins the Bun engine, discovery boundary, and exact Bun-to-Python gate", () => {
    const manifest = JSON.parse(readRepositoryFile("package.json")) as {
      engines?: { bun?: string };
      scripts?: { test?: string; [name: string]: string | undefined };
    };
    const bunfig = readRepositoryFile("bunfig.toml");
    const pythonSuites = trackedRepositoryPaths()
      .filter((relativePath) => /^(?:scripts|tools)\/test_[^/]+\.py$/.test(relativePath))
      .sort();
    const expectedPythonSuites = [
      "tools/test_ad_index.py",
      "tools/test_deep_review_contract.py",
      "tools/test_deep_review_symlink_manifest.py",
      "tools/test_deep_review_token_metrics.py",
      "tools/test_discover_design.py",
      "tools/test_native_agent_routing.py",
      "tools/test_phase_skills.py",
      "tools/test_plan_review.py",
      "tools/test_tlc_validators.py",
      "tools/test_wtk_lifecycle.py",
    ];
    const pythonLoop = "git ls-files -- 'scripts/test_*.py' 'tools/test_*.py' | sort | while read test; do python3 \"$test\" || exit $?; done";

    expect(manifest.engines?.bun).toBe(">=1.4.0 <1.5.0");
    expect(bunfig).toContain("[test]");
    expect(bunfig).toContain('root = "./tools"');
    expect(bunfig).toContain('preload = ["./tools/shared/src/bun-version.ts"]');
    expect(manifest.scripts?.test).toBe("bun test && node --test tests/skills/*.test.js");
    expect(manifest.scripts?.["test:all"]).toBe("bun run test && bun run test:python");
    expect(pythonSuites).toEqual(expectedPythonSuites);
    expect(manifest.scripts?.["test:python"]).toBe(pythonLoop);
  });

  it("keeps every tools test on bun:test and removes forbidden active runner authority", () => {
    const suites = execFileSync("find", ["tools", "-type", "f", "-name", "*.test.ts"], {
      cwd: repositoryRoot,
      encoding: "utf8",
    })
      .trim()
      .split("\n")
      .filter(Boolean);
    const manifest = readRepositoryFile("package.json");

    expect(suites.length).toBeGreaterThan(0);
    for (const suite of suites) {
      expect(readRepositoryFile(suite)).toMatch(/from ["']bun:test["']/);
    }
    expect(manifest).not.toMatch(/"(?:vitest|tsx|yaml)"\s*:/);
    expect(readRepositoryFile(".agents/skills/wtk-knowledge-check/scripts/frontmatter.ts")).not.toMatch(/from ["']yaml["']/);
    expect(readRepositoryFile(".agents/skills/wtk-knowledge-check/scripts/frontmatter.ts")).toContain("Bun.YAML.parse");
  });

  it("IT-006 keeps Bun as the active command authority while allowing historical evidence", () => {
    const trackedPaths = trackedRepositoryPaths();
    const scannedPaths = activeAuthorityPaths(trackedPaths);
    const violations = forbiddenAuthorityViolations(trackedPaths);

    expect(scannedPaths).toContain("README.md");
    expect(scannedPaths).toContain(".agents/skills/wtk-qa-execute/SKILL.md");
    expect(scannedPaths).toContain("knowledge/AGENTS.md");
    expect(scannedPaths).toContain(".agents/skills/wtk-lean/scripts/workflow_route.py");
    expect(violations).toEqual([]);

    const historicalPaths = trackedPaths.filter(isHistoricalAuthority);
    expect(historicalPaths.length).toBeGreaterThan(0);
    expect(
      historicalPaths.some((relativePath) =>
        /\b(?:npm|npx|vitest|tsx)\b|package-lock\.json/i.test(readRepositoryFile(relativePath)),
      ),
    ).toBe(true);

    for (const relativePath of [
      ".agents/skills/wtk-lean/scripts/workflow_route.py",
    ]) {
      for (const command of [
        "npm run forbidden",
        "npm start",
        "npx foo",
        "npx --yes eslint",
        "npm exec eslint",
        "npm pack foo",
        "npm pack --pack-destination /tmp/release unrelated-package",
        "npm exec --yes --package ./antoniofulg-scripts-0.10.0.tgz -- \\\neslint",
      ]) {
        const mutated = new Map([[relativePath, `${readRepositoryFile(relativePath)}\n${command}\n`]]);
        const mutationViolations = forbiddenAuthorityViolations(
          [relativePath],
          (path) => mutated.get(path) ?? readRepositoryFile(path),
        );
        expect(mutationViolations).toHaveLength(1);
        expect(mutationViolations[0]).toContain(relativePath);
      }

      const descriptive = new Map([
        [relativePath, `${readRepositoryFile(relativePath)}\nThe npm and npx commands are historical mentions.\n`],
      ]);
      expect(
        forbiddenAuthorityViolations(
          [relativePath],
          (path) => descriptive.get(path) ?? readRepositoryFile(path),
        ),
      ).toEqual([]);

      const allowed = new Map([
        [
          relativePath,
          `${readRepositoryFile(relativePath)}\nnpm pack --pack-destination /tmp/release\nnpm exec --yes --package ./antoniofulg-scripts-0.10.0.tgz -- my-workflow apply /tmp/target\nnpm exec --yes --package ./antoniofulg-scripts-0.10.0.tgz -- \\\n  my-workflow status /tmp/target\nnpx --yes <approved-package>@<exact-version> apply /tmp/target\n`,
        ],
      ]);
      expect(
        forbiddenAuthorityViolations(
          [relativePath],
          (path) => allowed.get(path) ?? readRepositoryFile(path),
        ),
      ).toEqual([]);
    }

    const manifest = JSON.parse(readRepositoryFile("package.json")) as {
      scripts?: Record<string, string>;
    };
    const documentedScripts = documentedBunScripts(trackedPaths);
    expect(documentedScripts.length).toBeGreaterThan(0);
    expect(Object.keys(manifest.scripts ?? {})).toEqual(
      expect.arrayContaining(documentedScripts),
    );
  });

  it("fails closed for unsupported and malformed Bun versions before a suite marker runs", () => {
    const versionSource = readRepositoryFile("tools/shared/src/bun-version.ts");

    runBunVersionSensor(versionSource.replace('"1.4.x"', '"9.x"'), "Bun.version");
    runBunVersionSensor(versionSource, JSON.stringify("not-a-version"));
  });
});


describe("selected-design fidelity routing", () => {
  it("routes builders and independent verifiers to the shared visual acceptance contract", () => {
    for (const path of [
      ".agents/skills/wtk-lean/references/build.md",
      ".agents/skills/wtk-implement/SKILL.md",
      ".agents/skills/wtk-lean/references/verify.md",
      ".agents/skills/wtk-implement/references/verify.md",
    ]) {
      const source = readRepositoryFile(path);
      expect(source).toContain("wtk/references/ui-ux.md");
      expect(source).not.toContain("a colour that differs from the mock is correct if it");
    }
    const contract = readRepositoryFile(".agents/skills/wtk/references/ui-ux.md");
    expect(contract).toContain("ui-fidelity-example.md");
    expect(existsSync(join(repositoryRoot, ".agents/skills/wtk/references/ui-fidelity-example.md"))).toBe(true);
  });
});

describe("testing policy", () => {
  it("allows redundant-test removal only through the pruning procedure", () => {
    const deletionRule = "Never weaken or skip a test, or delete one, to make a red gate pass.";
    const pruningRule = "Removing a redundant test is a separate, reviewed change under the test-pruning procedure";
    for (const path of ["AGENTS.md", ".agents/skills/wtk/references/validation.md"]) {
      const source = readRepositoryFile(path)
        .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
        .replace(/\s+/g, " ")
        .replace(/\*\*/g, "");
      expect(source).toContain(deletionRule);
      expect(source).toContain(pruningRule);
    }
  });

  it("owns pruning, the lowest-layer rule and mutation scope in the test contract", () => {
    const testContract = readRepositoryFile(".agents/skills/wtk/references/test-contract.md");
    const normalized = testContract.replace(/\s+/g, " ");
    expect(testContract).toMatch(/^## Pruning$/m);
    expect(testContract).toMatch(/^## Mutation$/m);
    expect(normalized).toContain("Do not write an end-to-end test for a behaviour a unit, component or integration test can prove.");
    expect(normalized).toContain("A UI-state assertion defaults to a component test.");
    expect(testContract).toMatch(/^\| Component \| UI states in a simulated DOM/m);
    expect(normalized).toContain("Never remove the only proof of cross-component wiring.");
    expect(normalized).toContain(
      "Never prune a member of the permanent security smoke suite; any other SEC proof needs a named lower-layer replacement.",
    );
    expect(readRepositoryFile(".agents/skills/wtk/references/validation.md")).toMatch(/^## Test tiers$/m);
  });

  it("keeps one member of an equal-kill set and protects smoke and sole journey proofs", () => {
    const testContract = readRepositoryFile(".agents/skills/wtk/references/test-contract.md").replace(/\s+/g, " ");
    const testReview = readRepositoryFile(".agents/skills/wtk-test-review/SKILL.md").replace(/\s+/g, " ");
    for (const source of [testContract, testReview]) {
      expect(source).toContain("at most one removal per equal-kill set, keeping its lowest-layer member");
      expect(source).toContain("never a `@smoke` cohort member or the sole proof of a journey or of wiring");
    }
    expect(testContract).toContain("Without a mutation tool, class (b) is not proposed");
    expect(testContract).toContain("the manual faults the removed test used to kill");
    expect(testReview).toContain("A member of the permanent security smoke suite is never proposed for removal");
  });

  it("declares project settings in one optional AGENTS.md section linked from its consumers", () => {
    const owner = ".agents/skills/wtk/references/project-settings.md";
    const settings = readRepositoryFile(owner);
    expect(settings).toMatch(/^## wtk-settings$/m);
    for (const key of ["tiers", "mutation", "quarantine", "qa root", "compatibility", "language",
      "commit validator", "execution metrics", "merge", "deep review", "test-review scopes", "test-audit", "persistence"]) {
      expect(settings).toContain(`\`${key}\``);
    }
    const linksTo = (path: string) =>
      [...readRepositoryFile(path).matchAll(/\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)/g)]
        .some((match) => resolve(repositoryRoot, dirname(path), match[1]!) === resolve(repositoryRoot, owner));
    for (const path of [
      ".agents/skills/wtk/SKILL.md",
      ".agents/skills/wtk/references/validation.md",
      ".agents/skills/wtk/references/dx.md",
      ".agents/skills/wtk-qa/references/qa-scenarios.md",
      ".agents/skills/wtk-lean/references/build.md",
      ".agents/skills/wtk-ship/SKILL.md",
      ".agents/skills/wtk-test-review/SKILL.md",
      ".agents/skills/wtk-test-audit/SKILL.md",
      ".agents/skills/wtk-setup/references/interview.md",
    ]) {
      expect([path, linksTo(path)]).toEqual([path, true]);
    }
  });

  it("rechecks T2 and required checks on the merge head before ship merges", () => {
    const ship = readRepositoryFile(".agents/skills/wtk-ship/SKILL.md").replace(/\s+/g, " ");
    const gates = readRepositoryFile(".agents/skills/wtk/references/validation.md").replace(/\s+/g, " ");
    expect(ship).toContain("needs no extra local full gate; T2 still gates merge");
    expect(gates).toContain("need no extra local full gate; T2 still gates merge");
    expect(ship).toContain("(full e2e) green wherever the project runs it (CI or local), plus the project's required checks");
    expect(ship).toContain("Report the quarantined tests");
    expect(ship).toContain("Stop at the pull request when told so up front");
    expect(ship).toContain("declared merge authority, required reviews, branch protection and required checks win");
  });
});

describe("test review skill", () => {
  it("is an agent-invocable, proposal-only skill routed from wtk", () => {
    const path = ".agents/skills/wtk-test-review/SKILL.md";
    const source = readRepositoryFile(path);
    const { name, description } = skillMetadata(path);
    expect(name).toBe("wtk-test-review");
    expect(description).toContain("Use when");
    expect(description).toContain("not deleting tests");
    expect(source).not.toContain("disable-model-invocation");
    expect(source).toContain("../wtk/references/test-contract.md#pruning");
    expect(source).toContain("../wtk/references/validation.md#test-tiers");
    expect(source).toContain("e2e replaceable by component");
    expect(source).toContain("e2e replaceable by lower layer");
    expect(readRepositoryFile(".agents/skills/wtk/SKILL.md")).toContain("`wtk-test-review`");
    expect(readRepositoryFile("README.md")).toContain("`wtk-test-review`");
  });
});

describe("test audit skill", () => {
  it("is a suite-wide, proposal-only audit routed from wtk that feeds the scoped review", () => {
    const path = ".agents/skills/wtk-test-audit/SKILL.md";
    const source = readRepositoryFile(path);
    const { name, description } = skillMetadata(path);
    expect(name).toBe("wtk-test-audit");
    expect(description).toContain("Use when");
    expect(description).toContain("not reviewing one scope with mutation");
    expect(source).not.toContain("disable-model-invocation");
    expect(source).toContain("**Propose only.**");
    expect(source).toContain("../wtk/references/test-contract.md#choosing-the-layer");
    expect(source).toContain("../wtk/references/test-contract.md#pruning");
    expect(source).toContain("references/cost-ranking.md");
    for (const cls of ["REMOVE", "ARTIFACT-ONLY", "TO-COMPONENT", "TO-INTEGRATION", "TRIM", "KEEP"]) {
      expect(source).toContain(`**${cls}**`);
    }
    expect(source.split("\n").length).toBeLessThanOrEqual(160);
    expect(existsSync(join(repositoryRoot, ".agents/skills/wtk-test-audit/references/cost-ranking.md"))).toBe(true);
    expect(readRepositoryFile(".agents/skills/wtk/SKILL.md")).toContain("`wtk-test-audit`");
    expect(readRepositoryFile("README.md")).toContain("`wtk-test-audit`");
    expect(readRepositoryFile(".agents/skills/wtk-test-review/SKILL.md")).toContain("../wtk-test-audit/SKILL.md");
  });
});
