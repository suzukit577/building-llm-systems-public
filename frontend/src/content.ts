import type { Chapter } from "@/frontend/src/types";
import chapterData from "@/src/building_llm_systems/content/chapters.json";
import promptData from "@/src/building_llm_systems/content/experiment_prompts.json";
import japanese from "./chapters.ja.json";
import { useLanguage } from "./language";

type ExperimentPrompt = { developerInstruction: string; input: string };

// Use the shared curriculum for Python and both English views so the API and examples agree
export const chapters = chapterData as Chapter[];
export const experimentPrompts = promptData as Record<string, ExperimentPrompt>;

export function getChapter(slug: string | undefined): Chapter | undefined {
  return chapters.find((chapter) => chapter.slug === slug);
}

// Keep the chapter slug stable so changing languages never starts another experiment.
export function useChapters(): Chapter[] {
  return useLanguage().language === "ja" ? (japanese as Chapter[]) : chapters;
}
