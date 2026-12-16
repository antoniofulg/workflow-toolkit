import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { afterEach, describe, expect, it } from "bun:test";

const repositoryRoot = process.cwd();
const createdRoots: string[] = [];

function makeBundle(files: Record<string, string>): string {
  const root = mkdtempSync(join(tmpdir(), "okf-knowledge-cli-"));
  createdRoots.push(root);
  for (const [path, content] of Object.entries(files)) {
    const target = join(root, path);
    mkdirSync(dirname(target), { recursive: true });
    writeFileSync(target, content, "utf8");
  }
  return root;
}

function runKnowledgeScript(...args: string[]) {
  return spawnSync("bun", ["run", "knowledge", "--", ...args], {
    cwd: repositoryRoot,
    encoding: "utf8",
  });
}

afterEach(() => {
  for (const root of createdRoots.splice(0)) {
    rmSync(root, { recursive: true, force: true });
  }
});

// Each dedicated knowledge case shells out to `bun run knowledge`, so it pays Bun startup on top
// of the check itself. The timeout is generous on purpose: a regression here should
// read as a failed assertion, never as a flaky clock.
describe("bun run knowledge", () => {
  it("keeps repository-bundle validation out of the full structural gate", () => {
    const manifest = JSON.parse(
      readFileSync(join(repositoryRoot, "package.json"), "utf8"),
    ) as { scripts?: { test?: string; knowledge?: string } };

    expect(manifest.scripts?.test).toContain("bun test");
    expect(manifest.scripts?.test).not.toContain("knowledge");
    expect(manifest.scripts?.knowledge).toBe("bun .agents/skills/wtk-knowledge-check/scripts/cli.ts");
  });

  it("exits non-zero and names the offending concept when frontmatter is missing", () => {
    const root = makeBundle({
      "knowledge/wiki/index.md": '---\nokf_version: "0.2"\n---\n\n# Bundle\n',
      "knowledge/wiki/domain/sample-term.md": "# Sample Term\n",
    });

    const result = runKnowledgeScript(root);

    expect(result.status).not.toBe(0);
    expect(result.stderr).toContain("knowledge/wiki/domain/sample-term.md");
  }, 30_000);

  it("exits 0 when only gaps remain, since a gap is work to do rather than a defect", () => {
    const root = makeBundle({
      "knowledge/wiki/index.md": '---\nokf_version: "0.2"\n---\n\n# Bundle\n',
      ".specs/STATE.md": "| ID | Decision | Status |\n| --- | --- | --- |\n| AD-001 | decision | active |\n",
    });

    const result = runKnowledgeScript(root);

    expect(result.status).toBe(0);
    expect(`${result.stdout}${result.stderr}`).toContain("AD-001");
  }, 30_000);

  it("exits non-zero for nonexistent root directories and unknown flags instead of passing", () => {
    const missing = runKnowledgeScript("/nonexistent/wtk-knowledge-bundle-path");
    expect(missing.status).toBe(2);
    expect(missing.stderr).toContain("does not exist");
    expect(missing.stdout).not.toContain("conformant");

    const badFlag = runKnowledgeScript("--unknown-flag");
    expect(badFlag.status).toBe(2);
    expect(badFlag.stderr).toContain("unknown option");
    expect(badFlag.stdout).not.toContain("conformant");

    const trailingFlag = runKnowledgeScript(".", "--unknown-flag");
    expect(trailingFlag.status).toBe(2);
    expect(trailingFlag.stderr).toContain("unexpected extra arguments");
    expect(trailingFlag.stdout).not.toContain("conformant");

    const help = runKnowledgeScript("--help");
    expect(help.status).toBe(0);
    expect(help.stdout).toContain("Usage:");
    expect(help.stdout).not.toContain("conformant");
  }, 30_000);
});
