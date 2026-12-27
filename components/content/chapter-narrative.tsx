import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";

type ChapterNarrativeProps = {
  narrative: Chapter["narrative"];
};

// 各章を単独で読めるよう、現在の状態から設計判断までを章内で閉じる
export function ChapterNarrative({ narrative }: ChapterNarrativeProps) {
  return (
    <div className="chapter-narrative">
      <h3>The design problem</h3>
      <ol>
        <li>
          <span>1</span>
          <div>
            <strong>Starting point</strong>
            <TexText text={narrative.inheritedState} />
          </div>
        </li>
        <li>
          <span>2</span>
          <div>
            <strong>What goes wrong</strong>
            <TexText text={narrative.newPressure} />
          </div>
        </li>
        <li>
          <span>3</span>
          <div>
            <strong>Design decision</strong>
            <TexText text={narrative.decision} />
          </div>
        </li>
      </ol>
    </div>
  );
}
