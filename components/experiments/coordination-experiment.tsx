import { Network, UserRound } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import type { CoordinationPattern } from "@/frontend/src/types";

const patternLabels: Record<CoordinationPattern, string> = { single: "Single", chain: "Chain", manager: "Manager" };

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
        <span>Coordination patterns</span>
        <h3>Measure the effect of adding roles</h3>
      </header>
      <fieldset className="segmented-control" aria-label="Coordination pattern">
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
        Workers have independent evidence
      </label>
      <div className="metric-grid">
        <Metric label="Calls" value={result?.metrics.calls ?? "-"} />
        <Metric label="Relative cost" value={result ? `${result.metrics.relativeCost}×` : "-"} />
        <Metric label="Latency" value={result ? `${result.metrics.latencyMs} ms` : "-"} />
        <Metric label="Critical failures" value={result?.metrics.criticalFailures ?? "-"} />
      </div>
      <div className={result?.adopted ? "state-result pass" : "state-result stop"}>
        {pattern === "single" ? <UserRound size={22} /> : <Network size={22} />}
        <div>
          <strong>{result ? (result.adopted ? "Adopt" : "Reject") : "Evaluating…"}</strong>
          <p>{error || "The decision depends on failures and additional cost compared with a single call."}</p>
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
