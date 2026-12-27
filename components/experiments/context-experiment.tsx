import { AlertTriangle, CheckCircle2 } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import type { ContextPolicy } from "@/frontend/src/types";

const policies: Array<{ value: ContextPolicy; label: string }> = [
  { value: "full", label: "Full history" },
  { value: "recent", label: "Last two" },
  { value: "summary", label: "Summary" },
  { value: "summary_safe", label: "Summary with constraints" },
];

// Compaction lossとmodel behaviorが交絡しないよう、policy切替ではcontext選択だけを変える
export function ContextExperiment() {
  const [policy, setPolicy] = useState<ContextPolicy>("full");
  const request = { policy };
  const { result, error } = useExperimentResult("context-assemblies", request);

  return (
    <div className="deterministic-experiment">
      <header>
        <span>Context comparison</span>
        <h3>Compare stored state with what the model sees</h3>
      </header>
      <fieldset className="segmented-control context-policies" aria-label="Context policy">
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
          <p className="eyebrow">Model input</p>
          {(result?.records ?? []).map((record) => (
            <p className="context-record" key={record.id}>
              <span>T{record.turn}</span>
              {record.text}
            </p>
          ))}
        </div>
        <div>
          <p className="eyebrow">Constraint check</p>
          {!result ? (
            <p className="experiment-insight" role="status">
              {error || "Evaluating…"}
            </p>
          ) : result.lost.length === 0 ? (
            <p className="audit-good">
              <CheckCircle2 size={17} />
              All required constraints are present.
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
      <p className="experiment-insight">
        Compare the length of each version and check whether it preserves the constraints needed in later steps.
      </p>
    </div>
  );
}
