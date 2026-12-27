import { CheckCircle2, XCircle } from "lucide-react";

import type { LabComparison, LabRun } from "@/frontend/src/types";

// 集計値だけで失敗を隠さないよう、採否とケース単位の観測を同時に表示する
export function EvaluationResults({ comparison }: { comparison: LabComparison }) {
  const baselineByCase = new Map(comparison.baseline.observations.map((item) => [item.caseId, item]));
  const candidateByCase = new Map(comparison.candidate.observations.map((item) => [item.caseId, item]));

  return (
    <div className="evaluation-results" aria-live="polite">
      <div className="lab-metric-comparison">
        <MetricGroup label="Baseline" run={comparison.baseline} />
        <MetricGroup label="Candidate" run={comparison.candidate} />
      </div>

      <div className="lab-case-table-wrap">
        <table className="lab-case-table">
          <thead>
            <tr>
              <th scope="col">Test case</th>
              <th scope="col">Baseline</th>
              <th scope="col">Candidate</th>
              <th scope="col">Candidate observations</th>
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
          <strong>{comparison.decision === "ADOPT" ? "Meets adoption criteria" : "Revision required"}</strong>
          {comparison.reasons.map((reason) => (
            <p key={reason}>{reason}</p>
          ))}
        </div>
      </div>
    </div>
  );
}

function MetricGroup({ label, run }: { label: string; run: LabRun }) {
  return (
    <section>
      <header>
        <span>{label}</span>
        <strong>{run.variant.label}</strong>
        <small>{run.variant.evidenceKind === "declared" ? "Assumed outcomes (declared)" : "Python simulation"}</small>
      </header>
      <dl>
        <Metric label="Observed pass rate" value={`${Math.round(run.metrics.observedPassRate * 100)}%`} />
        <Metric label="Critical failures" value={`${run.metrics.criticalFailures}`} />
        <Metric label="Cost" value={`${run.metrics.costUnits} units`} />
        <Metric label="Latency" value={`${run.metrics.latencyUnits} units`} />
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
  return (
    <td className={passed ? "case-pass" : "case-fail"}>
      {passed ? <CheckCircle2 aria-label="Passed" size={17} /> : <XCircle aria-label="Failed" size={17} />}
    </td>
  );
}
