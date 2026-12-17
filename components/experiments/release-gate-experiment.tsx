import { Ban, Rocket, TestTube2, Wrench } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";

const decisionIcons = { BLOCK: Ban, REWORK: Wrench, CANARY: TestTube2, RELEASE: Rocket };
const decisionLabels = { BLOCK: "停止", REWORK: "修正", CANARY: "限定公開", RELEASE: "公開" };

// 高い品質scoreでblockerを相殺できないよう、safetyとownershipのcontrolを品質から分離する
export function ReleaseGateExperiment() {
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
        <span>公開判定</span>
        <h3>平均値より先に必須条件を確認する</h3>
      </header>
      <div className="release-controls">
        <label>
          重大な失敗件数
          <input
            max={3}
            min={0}
            onChange={(event) => setCriticalFailures(Number(event.target.value))}
            type="number"
            value={criticalFailures}
          />
        </label>
        <label>
          品質スコア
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
        <Switch checked={dataApproved} label="データ利用を承認済み" setChecked={setDataApproved} />
        <Switch checked={ownerNamed} label="担当者を決定済み" setChecked={setOwnerNamed} />
        <Switch checked={rollbackTested} label="切り戻しを確認済み" setChecked={setRollbackTested} />
      </div>
      <div className={`release-decision ${result?.decision.toLowerCase() ?? "rework"}`}>
        <Icon size={25} />
        <div>
          <strong>{result ? decisionLabels[result.decision] : "評価中"}</strong>
          {(result?.reasons ?? [error || "公開条件を確認しています..."]).map((reason) => (
            <p key={reason}>{reason}</p>
          ))}
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="release-decisions" response={result} />
      <p className="experiment-insight">重大な失敗が0件でも、担当者や切り戻し手順がなければ公開できません。</p>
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
