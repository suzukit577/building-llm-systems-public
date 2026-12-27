import { AlertTriangle, BookMarked } from "lucide-react";

import { AnalyticalFrame } from "@/components/content/analytical-frame";
import { ChapterNarrative } from "@/components/content/chapter-narrative";
import { PhilosophicalFrame } from "@/components/content/philosophical-frame";
import { ProcessFlow } from "@/components/content/process-flow";
import { TexText } from "@/components/content/tex-equation";
import { WorkedExample } from "@/components/content/worked-example";
import type { Chapter } from "@/frontend/src/types";

// 章がsystemから切り離された説明文にならないよう、理論を観測可能な結果と隣接させる
export function TheoryContent({ chapter }: { chapter: Chapter }) {
  return (
    <>
      <section className="chapter-block" id="question">
        <BlockLabel number="1" title="Question" />
        <h2>
          <TexText text={chapter.question} />
        </h2>
        <p className="thesis">
          <TexText text={chapter.thesis} />
        </p>
        <ChapterNarrative narrative={chapter.narrative} />
        <h3>Learning objectives</h3>
        <ul className="outcome-list">
          {chapter.outcomes.map((outcome) => (
            <li key={outcome}>
              <TexText text={outcome} />
            </li>
          ))}
        </ul>
      </section>

      <section className="chapter-block" id="theory">
        <BlockLabel number="2" title="Explanation" />
        <h2>Which steps can you observe, and how do you decide?</h2>
        <ProcessFlow steps={chapter.mentalModel} title="Processing steps and where to check them" />

        <div className="theory-sections">
          {chapter.theory.map((section) => (
            <article key={section.title}>
              <h3>{section.title}</h3>
              <div>
                {section.paragraphs.map((paragraph) => (
                  <p key={paragraph}>
                    <TexText text={paragraph} />
                  </p>
                ))}
              </div>
            </article>
          ))}
        </div>

        <details className="chapter-deep-dive">
          <summary>Assumptions, equations and terminology</summary>
          <div className="chapter-deep-dive-content">
            <PhilosophicalFrame perspectives={chapter.philosophicalFrame} />
            <AnalyticalFrame frame={chapter.analyticalFrame} />

            <div className="concept-section">
              <div className="concept-section-heading">
                <p className="eyebrow">Key terms</p>
                <h3>What the terms mean in code</h3>
              </div>
              <div className="concept-grid">
                {chapter.concepts.map((concept) => (
                  <article className="concept-item" key={concept.term}>
                    <h3>{concept.term}</h3>
                    <p>
                      <TexText text={concept.definition} />
                    </p>
                    <p className="implication">
                      <strong>Design implication</strong>
                      <br />
                      <TexText text={concept.implication} />
                    </p>
                  </article>
                ))}
              </div>
            </div>
          </div>
        </details>

        <WorkedExample example={chapter.workedExample} />

        <aside className="counterexample">
          <AlertTriangle size={22} aria-hidden="true" />
          <div>
            <p className="eyebrow">Common failure</p>
            <h3>{chapter.counterexample.title}</h3>
            <p>
              <TexText text={chapter.counterexample.situation} />
            </p>
            <dl>
              <div>
                <dt>Problem</dt>
                <dd>
                  <TexText text={chapter.counterexample.failure} />
                </dd>
              </div>
              <div>
                <dt>What to check</dt>
                <dd>
                  <TexText text={chapter.counterexample.lesson} />
                </dd>
              </div>
            </dl>
          </div>
        </aside>
      </section>
    </>
  );
}

export function BlockLabel({ number, title }: { number: string; title: string }) {
  return (
    <div className="block-label">
      <span>{number}</span>
      <BookMarked size={16} aria-hidden="true" />
      <strong>{title}</strong>
    </div>
  );
}
