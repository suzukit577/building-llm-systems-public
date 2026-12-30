import { Network, UserRound } from "lucide-react";
import { useState } from "react";
import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import type { CoordinationPattern } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

const patternLabels: Record<CoordinationPattern, string> = { single: "Single", chain: "Chain", manager: "Manager" };

// Keep the single-call metrics visible so readers can measure the benefit of an extra role
export function CoordinationExperiment() {
  const t = useText();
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
        <span>{t("Coordination patterns")}</span>
        <h3>{t("Measure the effect of adding roles")}</h3>
      </header>
      <fieldset className="segmented-control" aria-label={t("Coordination pattern")}>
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
        {t("Workers have independent evidence")}
      </label>
      <div className="metric-grid">
        <Metric label={t("Calls")} value={result?.metrics.calls ?? "-"} />
        <Metric label={t("Relative cost")} value={result ? `${result.metrics.relativeCost}×` : "-"} />
        <Metric label={t("Latency")} value={result ? `${result.metrics.latencyMs} ms` : "-"} />
        <Metric label={t("Critical failures")} value={result?.metrics.criticalFailures ?? "-"} />
      </div>
      <div className={result?.adopted ? "state-result pass" : "state-result stop"}>
        {pattern === "single" ? <UserRound size={22} /> : <Network size={22} />}
        <div>
          <strong>{result ? (result.adopted ? t("Adopt") : t("Reject")) : t("Evaluating…")}</strong>
          <p>{error || t("The decision depends on failures and additional cost compared with a single call.")}</p>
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
