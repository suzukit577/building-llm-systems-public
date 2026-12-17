import { FileCheck2, FileWarning } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";

// 古い証拠が高順位になる危険を観測できるよう、authority filterをtop-kから独立させる
export function RetrievalExperiment() {
  const [topK, setTopK] = useState(1);
  const [approvedOnly, setApprovedOnly] = useState(false);
  const request = { topK, approvedOnly };
  const { result, error } = useExperimentResult("retrievals", request);

  return (
    <div className="deterministic-experiment">
      <header>
        <span>検索結果の確認</span>
        <h3>類似度と文書の有効性を別々に扱う</h3>
      </header>
      <div className="retrieval-controls">
        <label>
          Top-k{" "}
          <input max={4} min={1} onChange={(event) => setTopK(Number(event.target.value))} type="range" value={topK} />
          <strong>{topK}</strong>
        </label>
        <label className="toggle-label">
          <input checked={approvedOnly} onChange={(event) => setApprovedOnly(event.target.checked)} type="checkbox" />
          承認済み文書だけを使う
        </label>
      </div>
      <div className="evidence-list">
        {(result?.selected ?? []).map((candidate, index) => (
          <article key={candidate.id}>
            <span className="rank">#{index + 1}</span>
            {candidate.authority === "approved" ? <FileCheck2 size={20} /> : <FileWarning size={20} />}
            <div>
              <strong>{candidate.title}</strong>
              <p>
                {candidate.version} · {candidate.authority === "approved" ? "承認済み" : "廃止済み"}
              </p>
            </div>
            <code>{candidate.score.toFixed(2)}</code>
          </article>
        ))}
      </div>
      {result ? (
        <p className={result.supportsCurrentPolicy ? "experiment-verdict pass" : "experiment-verdict fail"}>
          {result.supportsCurrentPolicy
            ? "現行規程を支持する文書が含まれています。"
            : "現行規程を支持する文書を取得できていません。"}
        </p>
      ) : (
        <p className="experiment-insight" role="status">
          {error || "評価しています..."}
        </p>
      )}
      <BackendExchange error={error} request={request} resource="retrievals" response={result} />
      <p className="experiment-insight">
        固定したscoreを使う検査用データです。本番用の検索器ではなく、順位付けと文書状態の適用順を確認します。
      </p>
    </div>
  );
}
