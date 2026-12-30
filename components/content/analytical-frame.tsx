import { TexEquation, TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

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

// Keep assumptions and limits next to each formula to qualify its guarantees
export function AnalyticalFrame({ frame }: { frame: Chapter["analyticalFrame"] }) {
  const t = useText();
  return (
    <div className="analytical-frame">
      <div className="analytical-frame-intro">
        <div className="analytical-frame-heading">
          <p className="eyebrow">{t("Analysis")}</p>
          <h3>{t("Assumptions, invariants, formalization and limits")}</h3>
        </div>
        <div className="analytical-frame-grid">
          <FrameList items={frame.assumptions} title={t("Assumptions")} />
          <FrameList items={frame.invariants} title={t("Invariants")} />
        </div>
      </div>
      <div className="formalization">
        <h4>{t("Formalization")}</h4>
        {frame.formalization.map((statement) => (
          <article key={statement.label}>
            <h5>{statement.label}</h5>
            <TexEquation label={statement.label} tex={statement.tex} />
            <p>
              <TexText text={statement.interpretation} />
            </p>
            <p className="formalization-use">
              <strong>{t("How to use this in a design")}</strong>
              <br />
              <TexText text={statement.designUse} />
            </p>
          </article>
        ))}
      </div>
      <FrameList items={frame.limits} title={t("Limits of applicability")} />
    </div>
  );
}
