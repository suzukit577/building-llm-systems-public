const sections = [
  ["question", "Question"],
  ["theory", "Explanation"],
  ["hypothesis", "Experiment design"],
  ["experiment", "Experiment"],
  ["implementation", "Reference implementation"],
  ["evaluate", "Evaluation"],
] as const;

// 完了状態を保存せず、長い章の現在地を移動するための目次だけを提供する
export function ChapterNavigation() {
  return (
    <nav aria-label="Chapter sections" className="chapter-navigation">
      <p className="chapter-navigation-title">In this chapter</p>
      <ol>
        {sections.map(([id, label], index) => (
          <li key={id}>
            <a href={`#${id}`}>
              <span>{index + 1}</span>
              {label}
            </a>
          </li>
        ))}
      </ol>
    </nav>
  );
}
