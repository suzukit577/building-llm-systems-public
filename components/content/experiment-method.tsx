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
          <dt>1件の定義</dt>
          <dd>
            <TexText text={experiment.unitOfAnalysis} />
          </dd>
        </div>
        <div>
          <dt>試行数と内訳</dt>
          <dd>
            <TexText text={experiment.samplePlan} />
          </dd>
        </div>
        <div>
          <dt>アプリ内の範囲</dt>
          <dd>
            <TexText text={experiment.inAppScope} />
          </dd>
        </div>
        <div>
          <dt>判断規則</dt>
          <dd>
            <TexText text={experiment.decisionRule} />
          </dd>
        </div>
      </dl>
      <div className="method-interpretation">
        <section>
          <h3>結果をゆがめる要因（妥当性への脅威）</h3>
          <ul>
            {experiment.validityThreats.map((threat) => (
              <li key={threat}>
                <TexText text={threat} />
              </li>
            ))}
          </ul>
        </section>
        <section>
          <h3>この実験からは結論できないこと</h3>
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
