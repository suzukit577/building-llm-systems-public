import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

type ExperimentMethodProps = {
  experiment: Chapter["experiment"];
};

// Show the decision rule and limits of inference alongside the measurements
export function ExperimentMethod({ experiment }: ExperimentMethodProps) {
  const t = useText();
  return (
    <div className="experiment-method">
      <dl className="method-definition">
        <div>
          <dt>{t("Unit of analysis")}</dt>
          <dd>
            <TexText text={experiment.unitOfAnalysis} />
          </dd>
        </div>
        <div>
          <dt>{t("Sample size and composition")}</dt>
          <dd>
            <TexText text={experiment.samplePlan} />
          </dd>
        </div>
        <div>
          <dt>{t("What the app covers")}</dt>
          <dd>
            <TexText text={experiment.inAppScope} />
          </dd>
        </div>
        <div>
          <dt>{t("Decision rule")}</dt>
          <dd>
            <TexText text={experiment.decisionRule} />
          </dd>
        </div>
      </dl>
      <div className="method-interpretation">
        <section>
          <h3>{t("Threats to validity")}</h3>
          <ul>
            {experiment.validityThreats.map((threat) => (
              <li key={threat}>
                <TexText text={threat} />
              </li>
            ))}
          </ul>
        </section>
        <section>
          <h3>{t("What this experiment cannot establish")}</h3>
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
