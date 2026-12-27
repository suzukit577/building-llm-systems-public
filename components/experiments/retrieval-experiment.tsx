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
        <span>Retrieval results</span>
        <h3>Check similarity and document status separately</h3>
      </header>
      <div className="retrieval-controls">
        <label>
          Top-k{" "}
          <input max={4} min={1} onChange={(event) => setTopK(Number(event.target.value))} type="range" value={topK} />
          <strong>{topK}</strong>
        </label>
        <label className="toggle-label">
          <input checked={approvedOnly} onChange={(event) => setApprovedOnly(event.target.checked)} type="checkbox" />
          Use approved documents only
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
                {candidate.version === candidate.authority
                  ? candidate.authority
                  : `${candidate.version} · ${candidate.authority}`}
              </p>
            </div>
            <code>{candidate.score.toFixed(2)}</code>
          </article>
        ))}
      </div>
      {result ? (
        <p className={result.supportsCurrentPolicy ? "experiment-verdict pass" : "experiment-verdict fail"}>
          {result.supportsCurrentPolicy
            ? "The results include a document that supports the current policy."
            : "None of the retrieved documents support the current policy."}
        </p>
      ) : (
        <p className="experiment-insight" role="status">
          {error || "Evaluating…"}
        </p>
      )}
      <BackendExchange error={error} request={request} resource="retrievals" response={result} />
      <p className="experiment-insight">
        These test documents have fixed scores. Use them to check the order of ranking and filtering by document status.
        The experiment does not run a production retriever.
      </p>
    </div>
  );
}
