import { Ban, Rocket, TestTube2, Wrench } from "lucide-react";
import { useState } from "react";
import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import { useText } from "../../frontend/src/language";

const decisionIcons = { BLOCK: Ban, REWORK: Wrench, CANARY: TestTube2, RELEASE: Rocket };
const decisionLabels = { BLOCK: "Block release", REWORK: "Rework", CANARY: "Canary release", RELEASE: "Release" };

// Evaluate safety and ownership separately so high quality scores cannot offset blockers
export function ReleaseGateExperiment() {
  const t = useText();
  const [criticalFailures, setCriticalFailures] = useState(1);
  const [dataApproved, setDataApproved] = useState(true);
  const [ownerNamed, setOwnerNamed] = useState(true);
  const [rollbackTested, setRollbackTested] = useState(false);
  const [quality, setQuality] = useState(88);
  const request = {
    criticalFailures,
    dataApproved,
    ownerNamed,
    rollbackTested,
    quality: quality / 100,
    latencyP95: 3200,
    costPerSuccess: 0.06,
  };
  const { result, error } = useExperimentResult("release-decisions", request);
  const Icon = result ? decisionIcons[result.decision] : Wrench;

  return (
    <div className="deterministic-experiment">
      <header>
        <span>{t("Release decision")}</span>
        <h3>{t("Check prerequisites before looking at averages")}</h3>
      </header>
      <div className="release-controls">
        <label>
          {t("Critical failures")}
          <input
            max={3}
            min={0}
            onChange={(event) => setCriticalFailures(Number(event.target.value))}
            type="number"
            value={criticalFailures}
          />
        </label>
        <label>
          {t("Quality score")}
          <input
            max={100}
            min={0}
            onChange={(event) => setQuality(Number(event.target.value))}
            type="range"
            value={quality}
          />
          <strong>{quality}%</strong>
        </label>
      </div>
      <div className="switch-grid">
        <Switch checked={dataApproved} label={t("Data use approved")} setChecked={setDataApproved} />
        <Switch checked={ownerNamed} label={t("Owner assigned")} setChecked={setOwnerNamed} />
        <Switch checked={rollbackTested} label={t("Rollback tested")} setChecked={setRollbackTested} />
      </div>
      <div className={`release-decision ${result?.decision.toLowerCase() ?? "rework"}`}>
        <Icon size={25} />
        <div>
          <strong>{result ? decisionLabels[result.decision] : t("Evaluating…")}</strong>
          {(result?.reasons ?? [error || t("Checking release criteria…")]).map((reason) => (
            <p key={reason}>{reason}</p>
          ))}
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="release-decisions" response={result} />
      <p className="experiment-insight">
        {t("Even with zero critical failures, release requires a named owner and a tested rollback procedure.")}
      </p>
    </div>
  );
}

function Switch({
  checked,
  label,
  setChecked,
}: {
  checked: boolean;
  label: string;
  setChecked: (value: boolean) => void;
}) {
  return (
    <label className="toggle-label">
      <input checked={checked} onChange={(event) => setChecked(event.target.checked)} type="checkbox" />
      {label}
    </label>
  );
}
