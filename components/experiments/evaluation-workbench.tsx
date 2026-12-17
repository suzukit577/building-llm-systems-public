import { AlertCircle, FlaskConical, LoaderCircle } from "lucide-react";
import { useState } from "react";

import { EvaluationResults } from "@/components/experiments/evaluation-results";
import { api } from "@/frontend/src/api/client";
import type { LabComparison, LabSpecification } from "@/frontend/src/types";

// 単一の成功例ではなく、固定したケース集合と判断規則で設計変更を評価する
export function EvaluationWorkbench({ specification }: { specification: LabSpecification }) {
  const candidates = specification.variants.filter((variant) => variant.id !== specification.baselineId);
  const baseline = specification.variants.find((variant) => variant.id === specification.baselineId);
  const [candidateId, setCandidateId] = useState(candidates[0]?.id ?? "");
  const [comparison, setComparison] = useState<LabComparison | null>(null);
  const [error, setError] = useState("");
  const [running, setRunning] = useState(false);
  const candidate = candidates.find((variant) => variant.id === candidateId);

  async function runComparison() {
    setRunning(true);
    setError("");
    try {
      setComparison(await api.labs.compare(specification.chapterSlug, candidateId));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "比較を実行できませんでした");
    } finally {
      setRunning(false);
    }
  }

  return (
    <section className="evaluation-workbench" aria-labelledby="evaluation-workbench-title">
      <header>
        <div>
          <span>固定ケース比較</span>
          <h3 id="evaluation-workbench-title">ケース集合で設計案を比較する</h3>
          <p>{specification.title}</p>
        </div>
        <code>POST /api/v1/labs/{specification.chapterSlug}/comparisons</code>
      </header>

      <div className="lab-setup">
        <div className="lab-fixed-conditions">
          <Definition label="固定した基準案" value={baseline?.label ?? specification.baselineId} />
          <Definition label="結果の由来" value={evidenceKindLabel(candidate?.evidenceKind ?? "simulated")} />
          <Definition label="評価ケース" value={`${specification.cases.length}件`} />
          <Definition label="費用上限" value={`${specification.costLimit}単位`} />
          <Definition label="待ち時間上限" value={`${specification.latencyLimit}単位`} />
        </div>
        <div className="lab-candidate-control">
          <label>
            比較する候補案
            <select
              onChange={(event) => {
                setCandidateId(event.target.value);
                setComparison(null);
              }}
              value={candidateId}
            >
              {candidates.map((variant) => (
                <option key={variant.id} value={variant.id}>
                  {variant.label}
                </option>
              ))}
            </select>
          </label>
          <p>{candidate?.description}</p>
          <button className="primary-action" disabled={running || !candidateId} onClick={runComparison} type="button">
            {running ? <LoaderCircle className="spin" size={17} /> : <FlaskConical size={17} />}
            {running ? "比較中" : "固定ケースで比較"}
          </button>
        </div>
      </div>

      <p className="lab-decision-rule">
        <strong>事前に固定した判断規則</strong>
        {specification.decisionRule}
      </p>
      {error && (
        <p className="inline-alert error" role="alert">
          <AlertCircle size={16} />
          {error}
        </p>
      )}
      {comparison && <EvaluationResults comparison={comparison} />}
    </section>
  );
}

function evidenceKindLabel(kind: "simulated" | "declared") {
  return kind === "declared" ? "宣言した比較モデル" : "Python規則によるsimulation";
}

function Definition({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}
