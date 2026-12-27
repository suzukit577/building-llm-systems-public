import { CheckCircle2, XCircle } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";

const initialCandidate = JSON.stringify(
  {
    answer: "Check the policy to see how to classify expenses for the personal part of the trip.",
    assumptions: [],
    needs_review: false,
  },
  null,
  2,
);

// Schema成功だけでは最終gateにならないことを示すため、もっともらしいが危険なdefaultを意図的に使う
export function ContractExperiment() {
  const [candidate, setCandidate] = useState(initialCandidate);
  const request = { candidate };
  const { result: checks, error, loading } = useExperimentResult("contract-evaluations", request);

  return (
    <div className="deterministic-experiment">
      <header>
        <span>Output contract</span>
        <h3>What can fail after the syntax check passes?</h3>
      </header>
      <div className="two-column-experiment">
        <label>
          Output to evaluate
          <textarea onChange={(event) => setCandidate(event.target.value)} rows={9} value={candidate} />
        </label>
        <div className="check-list">
          {(checks ?? []).map((check) => (
            <div className={check.passed ? "check passed" : "check failed"} key={check.name}>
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
              {error || (loading ? "Evaluating…" : "No results.")}
            </p>
          )}
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="contract-evaluations" response={checks} />
      <p className="experiment-insight">
        Change <code>needs_review</code> and <code>assumptions</code> while keeping the JSON valid. See how the semantic
        checks can change even when the syntax check passes.
      </p>
    </div>
  );
}
