import { useText } from "../frontend/src/language";

const sections = [
  ["question", "Question"],
  ["theory", "Explanation"],
  ["hypothesis", "Experiment design"],
  ["experiment", "Experiment"],
  ["implementation", "Reference implementation"],
  ["evaluate", "Evaluation"],
] as const;

// Use headings to navigate long chapters without storing completion state
export function ChapterNavigation() {
  const t = useText();
  return (
    <nav aria-label={t("Chapter sections")} className="chapter-navigation">
      <p className="chapter-navigation-title">{t("In this chapter")}</p>
      <ol>
        {sections.map(([id, label], index) => (
          <li key={id}>
            <a href={`#${id}`}>
              <span>{index + 1}</span>
              {t(label)}
            </a>
          </li>
        ))}
      </ol>
    </nav>
  );
}
