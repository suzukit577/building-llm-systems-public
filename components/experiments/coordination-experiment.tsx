import { Network, UserRound } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import type { CoordinationPattern } from "@/frontend/src/types";

const patternLabels: Record<CoordinationPattern, string> = { single: "単体", chain: "直列", manager: "管理役あり" };

// 追加roleに測定可能な改善を要求するため、比較時もsingle-call baselineの指標を保持する
export function CoordinationExperiment() {
  const [pattern, setPattern] = useState<CoordinationPattern>("single");
  const [independentEvidence, setIndependentEvidence] = useState(false);
  const request = {
    pattern,
    independentEvidence,
  };
  const { result, error } = useExperimentResult("coordination-evaluations", request);

  return (
    <div className="deterministic-experiment">
      <header>
        <span>構成の比較</span>
        <h3>役割の数ではなく、追加した効果を測る</h3>
      </header>
      <fieldset className="segmented-control" aria-label="処理構成">
        {(["single", "chain", "manager"] as CoordinationPattern[]).map((item) => (
          <button
            className={pattern === item ? "active" : ""}
            key={item}
            onClick={() => setPattern(item)}
            type="button"
          >
            {patternLabels[item]}
          </button>
        ))}
      </fieldset>
      <label className="toggle-label">
        <input
          checked={independentEvidence}
          disabled={pattern !== "manager"}
          onChange={(event) => setIndependentEvidence(event.target.checked)}
          type="checkbox"
        />
        担当処理が独立した証拠を持つ
      </label>
      <div className="metric-grid">
        <Metric label="呼び出し回数" value={result?.metrics.calls ?? "-"} />
        <Metric label="相対コスト" value={result ? `${result.metrics.relativeCost}×` : "-"} />
        <Metric label="待ち時間" value={result ? `${result.metrics.latencyMs}ms` : "-"} />
        <Metric label="重大な失敗" value={result?.metrics.criticalFailures ?? "-"} />
      </div>
      <div className={result?.adopted ? "state-result pass" : "state-result stop"}>
        {pattern === "single" ? <UserRound size={22} /> : <Network size={22} />}
        <div>
          <strong>{result ? (result.adopted ? "採用" : "不採用") : "評価中"}</strong>
          <p>{error || "単体構成と比べた失敗件数と追加コストで判定します"}</p>
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="coordination-evaluations" response={result} />
    </div>
  );
}

function Metric({ label, value }: { label: string; value: number | string }) {
  return (
    <div>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}
