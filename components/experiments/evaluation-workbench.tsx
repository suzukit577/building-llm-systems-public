import { AlertCircle, FlaskConical, LoaderCircle } from "lucide-react";
import { useState } from "react";
import { EvaluationResults } from "@/components/experiments/evaluation-results";
import { api } from "@/frontend/src/api/client";
import type { LabComparison, LabSpecification } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

// Compare designs on fixed cases with a rule chosen in advance
export function EvaluationWorkbench({ specification }: { specification: LabSpecification }) {
  const t = useText();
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
      setError(reason instanceof Error ? reason.message : t("Could not run the comparison."));
    } finally {
      setRunning(false);
    }
  }

  return (
    <section className="evaluation-workbench" aria-labelledby="evaluation-workbench-title">
      <header>
        <div>
          <span>{t("Fixed cases")}</span>
          <h3 id="evaluation-workbench-title">{t("Compare designs on the same cases")}</h3>
          <p>{specification.title}</p>
        </div>
        <code>POST /api/v1/labs/{specification.chapterSlug}/comparisons</code>
      </header>

      <div className="lab-setup">
        <div className="lab-fixed-conditions">
          <Definition label={t("Fixed baseline")} value={baseline?.label ?? specification.baselineId} />
          <Definition
            label={t("Source of results")}
            value={evidenceKindLabel(candidate?.evidenceKind ?? "simulated")}
          />
          <Definition label={t("Test cases")} value={`${specification.cases.length}`} />
          <Definition label={t("Cost limit")} value={`${specification.costLimit} units`} />
          <Definition label={t("Latency limit")} value={`${specification.latencyLimit} units`} />
        </div>
        <div className="lab-candidate-control">
          <label>
            {t("Candidate")}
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
            {running ? t("Comparing…") : t("Compare fixed cases")}
          </button>
        </div>
      </div>

      <p className="lab-decision-rule">
        <strong>{t("Decision rule set before the comparison")}</strong>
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
