import { CheckCircle2, XCircle } from "lucide-react";
import type { LabComparison, LabRun } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

// Display individual observations next to the verdict so aggregate scores cannot hide failures
export function EvaluationResults({ comparison }: { comparison: LabComparison }) {
  const t = useText();
  const baselineByCase = new Map(comparison.baseline.observations.map((item) => [item.caseId, item]));
  const candidateByCase = new Map(comparison.candidate.observations.map((item) => [item.caseId, item]));

  return (
    <div className="evaluation-results" aria-live="polite">
      <div className="lab-metric-comparison">
        <MetricGroup label={t("Baseline")} run={comparison.baseline} />
        <MetricGroup label={t("Candidate")} run={comparison.candidate} />
      </div>

      <div className="lab-case-table-wrap">
        <table className="lab-case-table">
          <thead>
            <tr>
              <th scope="col">{t("Test case")}</th>
              <th scope="col">{t("Baseline")}</th>
              <th scope="col">{t("Candidate")}</th>
              <th scope="col">{t("Candidate observations")}</th>
            </tr>
          </thead>
          <tbody>
            {comparison.specification.cases.map((testCase) => {
              const baseline = baselineByCase.get(testCase.id);
              const candidate = candidateByCase.get(testCase.id);
              return (
                <tr key={testCase.id}>
                  <th scope="row">
                    {testCase.label}
                    <small>{testCase.target}</small>
                  </th>
                  <Status passed={baseline?.passed ?? false} />
                  <Status passed={candidate?.passed ?? false} />
                  <td>{candidate?.observation}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className={`lab-decision ${comparison.decision.toLowerCase()}`}>
        {comparison.decision === "ADOPT" ? <CheckCircle2 size={22} /> : <XCircle size={22} />}
        <div>
          <strong>{comparison.decision === "ADOPT" ? t("Meets adoption criteria") : t("Revision required")}</strong>
          {comparison.reasons.map((reason) => (
            <p key={reason}>{reason}</p>
          ))}
        </div>
      </div>
    </div>
  );
}

function MetricGroup({ label, run }: { label: string; run: LabRun }) {
  const t = useText();
  return (
    <section>
      <header>
        <span>{label}</span>
        <strong>{run.variant.label}</strong>
        <small>
          {run.variant.evidenceKind === "declared" ? t("Assumed outcomes (declared)") : t("Python simulation")}
        </small>
      </header>
      <dl>
        <Metric label={t("Observed pass rate")} value={`${Math.round(run.metrics.observedPassRate * 100)}%`} />
        <Metric label={t("Critical failures")} value={`${run.metrics.criticalFailures}`} />
        <Metric label={t("Cost")} value={`${run.metrics.costUnits} units`} />
        <Metric label={t("Latency")} value={`${run.metrics.latencyUnits} units`} />
      </dl>
    </section>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt>{label}</dt>
      <dd>{value}</dd>
    </div>
  );
}

function Status({ passed }: { passed: boolean }) {
  const t = useText();
  return (
    <td className={passed ? "case-pass" : "case-fail"}>
      {passed ? <CheckCircle2 aria-label={t("Passed")} size={17} /> : <XCircle aria-label={t("Failed")} size={17} />}
    </td>
  );
}
