import katex from "katex";
import { describe, expect, it } from "vitest";

import { getExperimentResource } from "@/components/experiments/chapter-experiment";
import { chapters, experimentPrompts } from "@/frontend/src/content";

function collectStrings(value: unknown): string[] {
  if (typeof value === "string") return [value];
  if (Array.isArray(value)) return value.flatMap(collectStrings);
  if (value && typeof value === "object") return Object.values(value).flatMap(collectStrings);
  return [];
}

describe("chapter catalog", () => {
  it("contains eight ordered and uniquely addressable chapters", () => {
    expect(chapters).toHaveLength(8);
    expect(chapters.map((chapter) => chapter.number)).toEqual([1, 2, 3, 4, 5, 6, 7, 8]);
    expect(new Set(chapters.map((chapter) => chapter.slug)).size).toBe(chapters.length);
  });

  it("uses English lens names and prompts for each chapter", () => {
    for (const chapter of chapters) {
      expect(chapter.philosophicalFrame.map(({ lens }) => lens)).toEqual([
        "Ontology",
        "Epistemology",
        "Normative ethics",
      ]);
      const prompt = experimentPrompts[chapter.slug];
      expect(prompt.input).toContain("Employee A");
      expect(prompt.developerInstruction).toMatch(/[A-Za-z]/);
      expect(collectStrings(prompt).join("\n")).not.toMatch(/[ぁ-んァ-ヶ一-龠々]/u);
    }
  });

  it("maps each control chapter to one experiment resource", () => {
    const resources = chapters.map((chapter) => getExperimentResource(chapter.slug));
    expect(resources).toEqual([
      null,
      "contract-evaluations",
      "context-assemblies",
      "retrievals",
      "authority-decisions",
      "agent-loop-simulations",
      "coordination-evaluations",
      "release-decisions",
    ]);
    expect(new Set(resources.slice(1)).size).toBe(7);
  });

  it("maps a citation key to only one source URL", () => {
    const sourceByKey = new Map<string, string>();

    for (const reference of chapters.flatMap((chapter) => chapter.references)) {
      const registered = sourceByKey.get(reference.citationKey);
      if (registered) expect(reference.href).toBe(registered);
      sourceByKey.set(reference.citationKey, reference.href);
    }
  });

  it("keeps every formalization as valid TeX", () => {
    for (const chapter of chapters) {
      for (const statement of chapter.analyticalFrame.formalization) {
        // Check that every chapter uses ASCII TeX that renders in strict KaTeX mode
        expect([...statement.tex].every((character) => character.charCodeAt(0) <= 127)).toBe(true);
        expect(() =>
          katex.renderToString(statement.tex, {
            displayMode: true,
            strict: "error",
            throwOnError: true,
            trust: false,
          }),
        ).not.toThrow();
      }
    }
  });

  it("keeps inline mathematical notation as valid TeX", () => {
    const inlinePattern = /\\\((.+?)\\\)/g;
    const expressions = collectStrings(chapters).flatMap((text) =>
      [...text.matchAll(inlinePattern)].map((match) => match[1]),
    );

    expect(expressions.length).toBeGreaterThan(40);
    for (const expression of expressions) {
      // Render inline symbols through the same path as display math to avoid relying on Unicode glyphs
      expect([...expression].every((character) => character.charCodeAt(0) <= 127)).toBe(true);
      expect(() =>
        katex.renderToString(expression, {
          displayMode: false,
          strict: "error",
          throwOnError: true,
          trust: false,
        }),
      ).not.toThrow();
    }
  });
});
