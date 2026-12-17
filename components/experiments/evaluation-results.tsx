import { CheckCircle2, XCircle } from "lucide-react";

import type { LabComparison, LabRun } from "@/frontend/src/types";

// 集計値だけで失敗を隠さないよう、採否とケース単位の観測を同時に表示する
export function EvaluationResults({ comparison }: { comparison: LabComparison }) {
  const baselineByCase = new Map(comparison.baseline.observations.map((item) => [item.caseId, item]));
  const candidateByCase = new Map(comparison.candidate.observations.map((item) => [item.caseId, item]));

  return (
    <div className="evaluation-results" aria-live="polite">
      <div className="lab-metric-comparison">
        <MetricGroup label="基準案" run={comparison.baseline} />
        <MetricGroup label="候補案" run={comparison.candidate} />
      </div>

      <div className="lab-case-table-wrap">
        <table className="lab-case-table">
          <thead>
            <tr>
              <th scope="col">評価ケース</th>
              <th scope="col">基準案</th>
              <th scope="col">候補案</th>
              <th scope="col">候補案の観測</th>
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
          <strong>{comparison.decision === "ADOPT" ? "採用条件を満たす" : "要修正"}</strong>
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
        <small>{run.variant.evidenceKind === "declared" ? "宣言モデル" : "実行したsimulation"}</small>
      </header>
      <dl>
        <Metric label="観測通過率" value={`${Math.round(run.metrics.observedPassRate * 100)}%`} />
        <Metric label="重大失敗" value={`${run.metrics.criticalFailures}件`} />
        <Metric label="費用" value={`${run.metrics.costUnits}単位`} />
        <Metric label="待ち時間" value={`${run.metrics.latencyUnits}単位`} />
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
      {passed ? <CheckCircle2 aria-label="通過" size={17} /> : <XCircle aria-label="未通過" size={17} />}
    </td>
  );
}
