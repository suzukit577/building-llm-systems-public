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
          <p className="eyebrow">Analysis</p>
          <h3>Assumptions, invariants, formalization and limits</h3>
        </div>
        <div className="analytical-frame-grid">
          <FrameList items={frame.assumptions} title="Assumptions" />
          <FrameList items={frame.invariants} title="Invariants" />
        </div>
      </div>
      <div className="formalization">
        <h4>Formalization</h4>
        {frame.formalization.map((statement) => (
          <article key={statement.label}>
            <h5>{statement.label}</h5>
            <TexEquation label={statement.label} tex={statement.tex} />
            <p>
              <TexText text={statement.interpretation} />
            </p>
            <p className="formalization-use">
              <strong>How to use this in a design</strong>
              <br />
              <TexText text={statement.designUse} />
            </p>
          </article>
        ))}
      </div>
      <FrameList items={frame.limits} title="Limits of applicability" />
    </div>
  );
}
