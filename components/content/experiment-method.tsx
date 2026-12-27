import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";

type ExperimentMethodProps = {
  experiment: Chapter["experiment"];
};

// 測定値だけで過剰な結論を出さないよう、判断規則と非主張を同じ実験仕様に含める
export function ExperimentMethod({ experiment }: ExperimentMethodProps) {
  return (
    <div className="experiment-method">
      <dl className="method-definition">
        <div>
          <dt>Unit of analysis</dt>
          <dd>
            <TexText text={experiment.unitOfAnalysis} />
          </dd>
        </div>
        <div>
          <dt>Sample size and composition</dt>
          <dd>
            <TexText text={experiment.samplePlan} />
          </dd>
        </div>
        <div>
          <dt>What the app covers</dt>
          <dd>
            <TexText text={experiment.inAppScope} />
          </dd>
        </div>
        <div>
          <dt>Decision rule</dt>
          <dd>
            <TexText text={experiment.decisionRule} />
          </dd>
        </div>
      </dl>
      <div className="method-interpretation">
        <section>
          <h3>Threats to validity</h3>
          <ul>
            {experiment.validityThreats.map((threat) => (
              <li key={threat}>
                <TexText text={threat} />
              </li>
            ))}
          </ul>
        </section>
        <section>
          <h3>What this experiment cannot establish</h3>
          <ul>
            {experiment.doesNotEstablish.map((limit) => (
              <li key={limit}>
                <TexText text={limit} />
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}
