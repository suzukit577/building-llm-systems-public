import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

import { parseSync } from "vite";
import { describe, expect, it } from "vitest";

const roots = ["frontend", "components", "tests"];
const rootFiles = ["vite.config.ts", "playwright.config.ts", "vitest.config.ts"];
const japaneseText = /[ぁ-んァ-ヶ一-龠々ー]/;

function sourceFiles(directory: string): string[] {
  return readdirSync(directory).flatMap((name) => {
    const candidate = path.join(directory, name);
    if (statSync(candidate).isDirectory()) return sourceFiles(candidate);
    return /\.(ts|tsx|js|mjs)$/.test(name) ? [candidate] : [];
  });
}

function sourceComments(file: string, source: string): string[] {
  const { comments, errors } = parseSync(file, source);
  // A syntax error can prevent the parser from collecting all comments
  expect(errors, `Failed to parse ${file}`).toEqual([]);
  return comments.map(({ value }) => value.trim());
}

describe("source policy", () => {
  const files = [...rootFiles, ...roots.flatMap(sourceFiles)];

  it("distinguishes comments from URLs, template literals and JSX text", () => {
    const source = [
      'const url: string = "https://example.com"; // 行末',
      "const label = `/* 文字列 */`;",
      "const view = <div>// 本文{/* 要素内 */}</div>;",
    ].join("\n");
    expect(sourceComments("example.tsx", source)).toEqual(["行末", "要素内"]);
  });

  it.each(files)("%s has English comments", (file) => {
    const comments = sourceComments(file, readFileSync(file, "utf8"));
    expect(comments, `${file} has no code comment`).not.toHaveLength(0);
    for (const comment of comments) {
      // Reviewers assess whether each comment explains the design choice
      expect(comment).toMatch(/[a-z]/i);
      expect(comment).not.toMatch(japaneseText);
      expect(comment).not.toMatch(/。$/);
    }
  });
});
