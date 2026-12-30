import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

const lensLabels = {
  Ontology: "What are we modeling? (Ontology)",
  Epistemology: "What can we infer from observations? (Epistemology)",
  "Normative ethics": "Which failures are unacceptable? (Normative ethics)",
} satisfies Record<Chapter["philosophicalFrame"][number]["lens"], string>;

// Pair each concept with a design choice that readers can test
export function PhilosophicalFrame({ perspectives }: { perspectives: Chapter["philosophicalFrame"] }) {
  const t = useText();
  return (
    <section className="philosophical-frame">
      <div className="philosophical-frame-heading">
        <p className="eyebrow">{t("Design questions")}</p>
        <h3>{t("Objects, observations and decision criteria")}</h3>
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
              <strong>{t("Design consequence")}</strong>
              <br />
              <TexText text={perspective.designConsequence} />
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}
