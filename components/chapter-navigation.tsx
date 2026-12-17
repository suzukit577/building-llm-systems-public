const sections = [
  ["question", "問い"],
  ["theory", "解説"],
  ["hypothesis", "実験設計"],
  ["experiment", "設計実験"],
  ["implementation", "参照実装"],
  ["evaluate", "評価"],
] as const;

// 完了状態を保存せず、長い章の現在地を移動するための目次だけを提供する
export function ChapterNavigation() {
  return (
    <nav aria-label="章内ナビゲーション" className="chapter-navigation">
      <p className="chapter-navigation-title">この章の構成</p>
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
