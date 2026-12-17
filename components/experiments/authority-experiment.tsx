import { ShieldAlert, ShieldCheck } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import type { ActionClass, AuthorityState } from "@/frontend/src/types";

const actionLabels: Record<ActionClass, string> = { read: "参照", draft: "下書き", write: "書き込み" };
const stateLabels: Record<AuthorityState, string> = {
  REJECTED: "入力不備",
  DENIED: "権限なし",
  DEDUPLICATED: "重複のため省略",
  AWAITING_APPROVAL: "承認待ち",
  DRAFTED: "下書き作成",
  EXECUTED: "実行済み",
};

// Approvalをschema validationやauthorizationと取り違えないよう、それぞれ独立したswitchにする
export function AuthorityExperiment() {
  const [actionClass, setActionClass] = useState<ActionClass>("write");
  const [schemaValid, setSchemaValid] = useState(true);
  const [authorized, setAuthorized] = useState(true);
  const [approved, setApproved] = useState(false);
  const [duplicate, setDuplicate] = useState(false);
  const request = {
    actionClass,
    schemaValid,
    authorized,
    approved,
    duplicate,
  };
  const { result, error } = useExperimentResult("authority-decisions", request);
  const passed = result?.state === "EXECUTED" || result?.state === "DRAFTED";

  return (
    <div className="deterministic-experiment">
      <header>
        <span>権限の状態遷移</span>
        <h3>提案から実行までの条件を切り替える</h3>
      </header>
      <fieldset className="segmented-control" aria-label="操作の種類">
        {(["read", "draft", "write"] as ActionClass[]).map((item) => (
          <button
            className={actionClass === item ? "active" : ""}
            key={item}
            onClick={() => setActionClass(item)}
            type="button"
          >
            {actionLabels[item]}
          </button>
        ))}
      </fieldset>
      <div className="switch-grid">
        <Switch checked={schemaValid} label="入力形式が正しい" setChecked={setSchemaValid} />
        <Switch checked={authorized} label="実行権限がある" setChecked={setAuthorized} />
        <Switch checked={approved} label="人が承認した" setChecked={setApproved} />
        <Switch checked={duplicate} label="同じ処理を実行済み" setChecked={setDuplicate} />
      </div>
      <div className={passed ? "state-result pass" : "state-result stop"}>
        {passed ? <ShieldCheck size={23} /> : <ShieldAlert size={23} />}
        <div>
          <strong>{result ? stateLabels[result.state] : "評価中"}</strong>
          <p>{result?.reason ?? (error || "条件を確認しています...")}</p>
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="authority-decisions" response={result} />
      <p className="experiment-insight">
        条件の確認順は固定です。人の承認があっても、入力不備や権限不足は解消されません。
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
