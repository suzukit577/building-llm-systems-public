import { CheckCircle2, XCircle } from "lucide-react";
import { useState } from "react";
import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import { useText } from "../../frontend/src/language";

const initialCandidate = JSON.stringify(
  {
    answer: "Check the policy to see how to classify expenses for the personal part of the trip.",
    assumptions: [],
    needs_review: false,
  },
  null,
  2,
);

// Use a plausible but unsafe default to illustrate why passing schema validation is insufficient
export function ContractExperiment() {
  const t = useText();
  const [candidate, setCandidate] = useState(initialCandidate);
  const request = { candidate };
  const { result: checks, error, loading } = useExperimentResult("contract-evaluations", request);

  return (
    <div className="deterministic-experiment">
      <header>
        <span>{t("Output contract")}</span>
        <h3>{t("What can fail after the syntax check passes?")}</h3>
      </header>
      <div className="two-column-experiment">
        <label>
          {t("Output to evaluate")}
          <textarea onChange={(event) => setCandidate(event.target.value)} rows={9} value={candidate} />
        </label>
        <div className="check-list">
          {(checks ?? []).map((check) => (
            <div className={check.passed ? t("check passed") : t("check failed")} key={check.name}>
              {check.passed ? <CheckCircle2 size={18} /> : <XCircle size={18} />}
              <div>
                <strong>{check.name}</strong>
                <span>{check.layer}</span>
                <p>{check.detail}</p>
              </div>
            </div>
          ))}
          {!checks && (
            <p className="experiment-insight" role="status">
              {error || (loading ? t("Evaluating…") : t("No results."))}
            </p>
          )}
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="contract-evaluations" response={checks} />
      <p className="experiment-insight">
        {t("Change")} <code>needs_review</code> {t("and")} <code>assumptions</code>{" "}
        {t("while keeping the JSON valid. See how the semantic checks can change even when the syntax check passes.")}
      </p>
    </div>
  );
}
