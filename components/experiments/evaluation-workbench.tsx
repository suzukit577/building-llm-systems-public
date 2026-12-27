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
      setError(reason instanceof Error ? reason.message : "Could not run the comparison.");
    } finally {
      setRunning(false);
    }
  }

  return (
    <section className="evaluation-workbench" aria-labelledby="evaluation-workbench-title">
      <header>
        <div>
          <span>Fixed cases</span>
          <h3 id="evaluation-workbench-title">Compare designs on the same cases</h3>
          <p>{specification.title}</p>
        </div>
        <code>POST /api/v1/labs/{specification.chapterSlug}/comparisons</code>
      </header>

      <div className="lab-setup">
        <div className="lab-fixed-conditions">
          <Definition label="Fixed baseline" value={baseline?.label ?? specification.baselineId} />
          <Definition label="Source of results" value={evidenceKindLabel(candidate?.evidenceKind ?? "simulated")} />
          <Definition label="Test cases" value={`${specification.cases.length}`} />
          <Definition label="Cost limit" value={`${specification.costLimit} units`} />
          <Definition label="Latency limit" value={`${specification.latencyLimit} units`} />
        </div>
        <div className="lab-candidate-control">
          <label>
            Candidate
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
            {running ? "Comparing…" : "Compare fixed cases"}
          </button>
        </div>
      </div>

      <p className="lab-decision-rule">
        <strong>Decision rule set before the comparison</strong>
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
  return kind === "declared" ? "Assumed outcomes (declared)" : "Python simulation";
}

function Definition({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}
