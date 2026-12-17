import type { Chapter } from "@/frontend/src/types";
import chapterData from "@/src/building_llm_systems/content/chapters.json";
import promptData from "@/src/building_llm_systems/content/experiment_prompts.json";

type ExperimentPrompt = { developerInstruction: string; input: string };

// Pythonと二つのWeb表示が同じ教材を読むことで、説明とAPI検証の内容差分を防ぐ
export const chapters = chapterData as Chapter[];
export const experimentPrompts = promptData as Record<string, ExperimentPrompt>;

export function getChapter(slug: string | undefined): Chapter | undefined {
  return chapters.find((chapter) => chapter.slug === slug);
}
