import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

const retiredPaths = [
  "docs/LEARNING_DESIGN.md",
  "docs/VERIFICATION.md",
  "docs/CONTENT_STANDARD.md",
  "docs/DEPENDENCY_POLICY.md",
  "docs/NAMING_CONVENTIONS.md",
  "docs/PROJECT_HANDOFF.md",
];

function markdownFiles(directory: string): string[] {
  return readdirSync(directory).flatMap((name) => {
    const candidate = path.join(directory, name);
    return statSync(candidate).isDirectory() ? markdownFiles(candidate) : candidate.endsWith(".md") ? [candidate] : [];
  });
}

const docs = markdownFiles("docs").sort();
const currentDocuments = ["README.md", ...docs];
const linkedDocuments = [...currentDocuments, "AGENTS.md"];

describe("documentation architecture", () => {
  it("registers every current document in the documentation index", () => {
    const index = readFileSync("docs/README.md", "utf8");

    for (const file of docs.filter((file) => file !== "docs/README.md")) {
      const relativePath = path.relative("docs", file);
      // 本文中のfilenameだけではnavigationにならないため、indexの有用性を保つ明示linkを要求する
      expect(index, `${file} is missing from docs/README.md`).toContain(`(${relativePath})`);
    }
    const overview = readFileSync("README.md", "utf8");
    expect(overview).toContain("(docs/README.md)");
    expect(overview).toContain("(docs/ja/README.md)");
    expect(readFileSync("docs/ja/README.md", "utf8")).toContain("(../../README.md)");
  });

  it("keeps relative Markdown links valid", () => {
    const linkPattern = /\[[^\]]*\]\(([^)]+)\)/g;

    for (const file of linkedDocuments) {
      const source = readFileSync(file, "utf8");
      for (const match of source.matchAll(linkPattern)) {
        const target = match[1].split("#", 1)[0];
        if (!target || /^(https?:|mailto:)/.test(target)) continue;
        const resolved = path.resolve(path.dirname(file), decodeURIComponent(target));
        expect(existsSync(resolved), `${file} links to missing ${target}`).toBe(true);
      }
    }
  });

  it("keeps the repository root focused on entry and agent guidance", () => {
    // Portfolioのnavigationを意図どおりに保つため、運用・compliance文書はdocs配下へ限定する
    const rootMarkdown = readdirSync(".")
      // Git管理外のローカル引き継ぎは公開文書ではないため、隠しファイルを対象から外す
      .filter((name) => name.endsWith(".md") && !name.startsWith("."))
      .sort();
    expect(rootMarkdown).toEqual(["AGENTS.md", "CLAUDE.md", "README.md", "REVIEW.md"]);
  });

  it("uses one H1 and the active filename convention", () => {
    for (const file of currentDocuments) {
      const headings = readFileSync(file, "utf8").match(/^# /gm) ?? [];
      expect(headings, `${file} must contain exactly one H1`).toHaveLength(1);
      if (file === "README.md" || file === "docs/README.md") continue;
      expect(path.basename(file), `${file} must use uppercase snake case`).toMatch(/^[A-Z][A-Z0-9_]*\.md$/);
    }
  });

  it("uses English for the entry page and Japanese for the handbook and detailed guides", () => {
    for (const file of currentDocuments) {
      const headings = [...readFileSync(file, "utf8").matchAll(/^#{1,4} (.+)$/gm)].map((match) => match[1]);
      for (const heading of headings) {
        // 英語の入口と日本語の教材を分け、日本語版でも固有のプロジェクト名を保つ
        if (file === "README.md") {
          expect(heading).toMatch(/[a-z]/i);
          expect(heading).not.toMatch(/[ぁ-んァ-ヶ一-龠々]/u);
          continue;
        }
        if (file === "docs/ja/README.md" && heading === "Building LLM Systems") continue;
        expect(heading, `${file} has an English-only heading: ${heading}`).toMatch(/[ぁ-んァ-ヶ一-龠々]/u);
      }
    }
  });

  it("does not reference retired documentation paths", () => {
    const currentText = linkedDocuments.map((file) => readFileSync(file, "utf8")).join("\n");
    for (const retiredPath of retiredPaths) expect(currentText).not.toContain(retiredPath);
  });

  it("keeps dotenv as the documented local secret boundary", () => {
    const example = readFileSync(".env.example", "utf8");
    const gitignore = readFileSync(".gitignore", "utf8");

    // 実値をtemplateへ複製せず、serverだけがGit管理外のdotenv fileを読む
    expect(example).toMatch(/^OPENAI_API_KEY=$/m);
    expect(gitignore).toContain("!.env.example");
  });
});
