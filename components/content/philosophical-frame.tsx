import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";

const lensLabels = {
  Ontology: "What are we modeling? (Ontology)",
  Epistemology: "What can we infer from observations? (Epistemology)",
  "Normative ethics": "Which failures are unacceptable? (Normative ethics)",
} satisfies Record<Chapter["philosophicalFrame"][number]["lens"], string>;

// 概念上の論点が実装から離れないよう、各論点に検査可能な設計判断を対応させる
export function PhilosophicalFrame({ perspectives }: { perspectives: Chapter["philosophicalFrame"] }) {
  return (
    <section className="philosophical-frame">
      <div className="philosophical-frame-heading">
        <p className="eyebrow">Design questions</p>
        <h3>Objects, observations and decision criteria</h3>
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
              <strong>Design consequence</strong>
              <br />
              <TexText text={perspective.designConsequence} />
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}
