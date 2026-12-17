import { TexEquation, TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";

type FrameListProps = {
  title: string;
  items: string[];
};

function FrameList({ title, items }: FrameListProps) {
  return (
    <section>
      <h4>{title}</h4>
      <ul>
        {items.map((item) => (
          <li key={item}>
            <TexText text={item} />
          </li>
        ))}
      </ul>
    </section>
  );
}

// 前提と限界を式の近くに置き、形式化だけが無条件の保証として読まれることを防ぐ
export function AnalyticalFrame({ frame }: { frame: Chapter["analyticalFrame"] }) {
  return (
    <div className="analytical-frame">
      <div className="analytical-frame-intro">
        <div className="analytical-frame-heading">
          <p className="eyebrow">分析の枠組み</p>
          <h3>前提、不変条件、形式化、適用限界</h3>
        </div>
        <div className="analytical-frame-grid">
          <FrameList items={frame.assumptions} title="前提" />
          <FrameList items={frame.invariants} title="守るべき不変条件" />
        </div>
      </div>
      <div className="formalization">
        <h4>形式化</h4>
        {frame.formalization.map((statement) => (
          <article key={statement.label}>
            <h5>{statement.label}</h5>
            <TexEquation label={statement.label} tex={statement.tex} />
            <p>
              <TexText text={statement.interpretation} />
            </p>
            <p className="formalization-use">
              <strong>設計での使い方:</strong> <TexText text={statement.designUse} />
            </p>
          </article>
        ))}
      </div>
      <FrameList items={frame.limits} title="適用限界" />
    </div>
  );
}
