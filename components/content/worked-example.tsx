import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";

// 一つの状況を時系列で追い、概念がどの検査と判断へ変換されるかを具体化する
export function WorkedExample({ example }: { example: Chapter["workedExample"] }) {
  return (
    <section className="worked-example">
      <p className="eyebrow">Worked example</p>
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
        <strong>Decision</strong>
        <br />
        <TexText text={example.conclusion} />
      </p>
    </section>
  );
}
