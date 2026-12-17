import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";

const lensLabels = {
  存在論: "何を対象として扱うか（存在論）",
  認識論: "観測から何が言えるか（認識論）",
  規範論: "どの失敗を許容しないか（規範論）",
} satisfies Record<Chapter["philosophicalFrame"][number]["lens"], string>;

// 概念上の論点が実装から離れないよう、各論点に検査可能な設計判断を対応させる
export function PhilosophicalFrame({ perspectives }: { perspectives: Chapter["philosophicalFrame"] }) {
  return (
    <section className="philosophical-frame">
      <div className="philosophical-frame-heading">
        <p className="eyebrow">設計上の論点</p>
        <h3>対象、観測、判断基準</h3>
      </div>
      <div className="philosophical-perspectives">
        {perspectives.map((perspective) => (
          <article key={perspective.lens}>
            <p className="perspective-lens">{lensLabels[perspective.lens]}</p>
            <h4>
              <TexText text={perspective.question} />
            </h4>
            <p>
              <TexText text={perspective.position} />
            </p>
            <p className="perspective-consequence">
              <strong>設計への帰結:</strong> <TexText text={perspective.designConsequence} />
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}
