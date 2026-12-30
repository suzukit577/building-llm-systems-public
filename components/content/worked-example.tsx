import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

// Follow one scenario in order to show how each concept informs a check or decision
export function WorkedExample({ example }: { example: Chapter["workedExample"] }) {
  const t = useText();
  return (
    <section className="worked-example">
      <p className="eyebrow">{t("Worked example")}</p>
      <h3>{example.title}</h3>
      <p>
        <TexText text={example.situation} />
      </p>
      <ol>
        {example.trace.map((step) => (
          <li key={step}>
            <TexText text={step} />
          </li>
        ))}
      </ol>
      <p className="worked-example-conclusion">
        <strong>{t("Decision")}</strong>
        <br />
        <TexText text={example.conclusion} />
      </p>
    </section>
  );
}
