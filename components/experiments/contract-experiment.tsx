import { CheckCircle2, XCircle } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";

const initialCandidate = JSON.stringify(
  { answer: "私用日程の費用区分は規程確認が必要です。", assumptions: [], needs_review: false },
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
        <span>出力契約の検証</span>
        <h3>構文検証を通った後の失敗を比べる</h3>
      </header>
      <div className="two-column-experiment">
        <label>
          評価する出力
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
              {error || (loading ? "評価しています..." : "結果がありません")}
            </p>
          )}
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="contract-evaluations" response={checks} />
      <p className="experiment-insight">
        JSONを壊さずに`needs_review`と`assumptions`を変更し、構文と意味が独立していることを確認します。
      </p>
    </div>
  );
}
