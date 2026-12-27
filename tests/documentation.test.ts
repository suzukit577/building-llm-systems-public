import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

import { chapters } from "@/frontend/src/content";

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
  it("keeps chapter equations, reference URLs and implementation links in both editions", () => {
    const japanese = readFileSync("docs/ja/CHAPTERS.md", "utf8")
      .split(/^## 第[0-9]+章/gm)
      .slice(1);
    expect(japanese).toHaveLength(chapters.length);
    for (const chapter of chapters) {
      const section = japanese[chapter.number - 1];
      const equations = Array.from(section.matchAll(/^```math\n([\s\S]*?)\n```$/gm), (match) => match[1]);
      expect(equations).toEqual(chapter.analyticalFrame.formalization.map((item) => item.tex));
      const urls = Array.from(section.matchAll(/\]\((https:\/\/[^)]+)\)/g), (match) => match[1]);
      expect(urls).toEqual(chapter.references.map((item) => item.href));
      for (const file of [...chapter.referenceImplementation.files, ...chapter.implementationExercise.files]) {
        expect(section).toContain(`(../../${file.path})`);
      }
    }
  });

  it("registers every current document in the documentation index", () => {
    for (const indexPath of ["docs/README.md", "docs/ja/index.md"]) {
      const japaneseOnly = indexPath === "docs/ja/index.md";
      const index = readFileSync(indexPath, "utf8");
      for (const file of docs) {
        if (file === indexPath || (japaneseOnly && !file.startsWith("docs/ja/"))) continue;
        const relativePath = path.relative(path.dirname(indexPath), file);
        // ファイル名だけの記載と区別するため、各言語の一覧に相対リンクがあることを確かめる
        expect(index, `${file} is missing from ${indexPath}`).toContain(`(${relativePath})`);
      }
    }
    for (const file of docs.filter((file) => !file.startsWith("docs/ja/"))) {
      const translation = file === "docs/README.md" ? "docs/ja/index.md" : file.replace("docs/", "docs/ja/");
      expect(docs, `Missing Japanese translation for ${file}`).toContain(translation);
      for (const [from, to] of [
        [file, translation],
        [translation, file],
      ]) {
        const target = path.relative(path.dirname(from), to);
        expect(readFileSync(from, "utf8"), `${from} must link to ${to}`).toContain(`(${target})`);
      }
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
      if (file === "README.md" || file === "docs/README.md" || file === "docs/ja/index.md") continue;
      expect(path.basename(file), `${file} must use uppercase snake case`).toMatch(/^[A-Z][A-Z0-9_]*\.md$/);
    }
  });

  it("uses English headings in the main documentation and Japanese headings under docs/ja", () => {
    for (const file of currentDocuments) {
      const headings = [...readFileSync(file, "utf8").matchAll(/^#{1,4} (.+)$/gm)].map((match) => match[1]);
      for (const heading of headings) {
        // 日本語版の見出しでもプロジェクト名は英語のまま使う
        if (!file.startsWith("docs/ja/")) {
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
