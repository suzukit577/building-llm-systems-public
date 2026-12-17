import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

import ts from "typescript";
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

function sourceComments(file: string): string[] {
  const source = readFileSync(file, "utf8");
  const scriptKind = file.endsWith(".tsx")
    ? ts.ScriptKind.TSX
    : file.endsWith(".ts")
      ? ts.ScriptKind.TS
      : ts.ScriptKind.JS;
  const tree = ts.createSourceFile(file, source, ts.ScriptTarget.Latest, true, scriptKind);
  const comments = new Map<number, string>();

  function collect(ranges: readonly ts.CommentRange[] | undefined) {
    for (const range of ranges ?? []) {
      comments.set(range.pos, source.slice(range.pos, range.end));
    }
  }

  // URLやtemplate literalを誤検出しないよう、parse済みASTに紐づくcomment rangeだけを集める
  function visit(node: ts.Node) {
    collect(ts.getLeadingCommentRanges(source, node.pos));
    collect(ts.getTrailingCommentRanges(source, node.end));
    for (const child of node.getChildren(tree)) visit(child);
  }

  visit(tree);
  return [...comments.values()];
}

describe("source policy", () => {
  const files = [...rootFiles, ...roots.flatMap(sourceFiles)];

  it("requires a rationale comment in each source module", () => {
    for (const file of files) {
      expect(sourceComments(file), `${file} has no code comment`).not.toHaveLength(0);
    }
  });

  it("requires source comments to be written in Japanese", () => {
    for (const file of files) {
      for (const comment of sourceComments(file)) {
        // 自動検査は表記だけを保証し、理由として有用かどうかはreviewで判断する
        expect(comment, `${file} contains a non-Japanese comment`).toMatch(japaneseText);
        const commentBody = comment.replace(/\*\/\s*$/, "").trimEnd();
        expect(commentBody, `${file} contains terminal punctuation`).not.toMatch(/。$/);
      }
    }
  });
});
