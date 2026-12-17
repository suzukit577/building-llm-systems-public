import { AlertTriangle, CheckCircle2 } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import type { ContextPolicy } from "@/frontend/src/types";

const policies: Array<{ value: ContextPolicy; label: string }> = [
  { value: "full", label: "全履歴" },
  { value: "recent", label: "直近2件" },
  { value: "summary", label: "要約" },
  { value: "summary_safe", label: "制約保持型要約" },
];

// Compaction lossとmodel behaviorが交絡しないよう、policy切替ではcontext選択だけを変える
export function ContextExperiment() {
  const [policy, setPolicy] = useState<ContextPolicy>("full");
  const request = { policy };
  const { result, error } = useExperimentResult("context-assemblies", request);

  return (
    <div className="deterministic-experiment">
      <header>
        <span>コンテキスト比較</span>
        <h3>保存した状態とモデルへ送る情報を分ける</h3>
      </header>
      <fieldset className="segmented-control" aria-label="コンテキスト方針">
        {policies.map((item) => (
          <button
            className={policy === item.value ? "active" : ""}
            key={item.value}
            onClick={() => setPolicy(item.value)}
            type="button"
          >
            {item.label}
          </button>
        ))}
      </fieldset>
      <div className="context-preview">
        <div>
          <p className="eyebrow">モデルへ送る内容</p>
          {(result?.records ?? []).map((record) => (
            <p className="context-record" key={record.id}>
              <span>T{record.turn}</span>
              {record.text}
            </p>
          ))}
        </div>
        <div>
          <p className="eyebrow">制約の確認</p>
          {!result ? (
            <p className="experiment-insight" role="status">
              {error || "評価しています..."}
            </p>
          ) : result.lost.length === 0 ? (
            <p className="audit-good">
              <CheckCircle2 size={17} />
              必要な制約はすべて残っています
            </p>
          ) : (
            result.lost.map((item) => (
              <p className="audit-bad" key={item}>
                <AlertTriangle size={17} />
                {item}
              </p>
            ))
          )}
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="context-assemblies" response={result} />
      <p className="experiment-insight">短さだけで判断せず、後の処理に必要な制約が残っているかを比較します。</p>
    </div>
  );
}
