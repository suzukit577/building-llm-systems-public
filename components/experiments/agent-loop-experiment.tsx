import { CircleStop, Flag, Save } from "lucide-react";
import { useState } from "react";
import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import type { AgentState } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

const stateLabels: Record<AgentState, string> = {
  READY: "Ready",
  RUNNING: "Running",
  BLOCKED: "Blocked",
  CHECKPOINTED: "Checkpoint saved",
  COMPLETED: "Completed",
  BUDGET_EXHAUSTED: "Budget exhausted",
};

// Inject failures before commit so the displayed resume point is safe for external effects
export function AgentLoopExperiment() {
  const t = useText();
  const [budget, setBudget] = useState(3);
  const [failureAt, setFailureAt] = useState(0);
  const request = {
    stepBudget: budget,
    failureAt: failureAt || null,
  };
  const { result, error } = useExperimentResult("agent-loop-simulations", request);

  return (
    <div className="deterministic-experiment">
      <header>
        <span>{t("Agent loop")}</span>
        <h3>{t("Test step limits, failures and recovery")}</h3>
      </header>
      <div className="control-row compact">
        <label>
          {t("Step limit")}
          <input
            max={4}
            min={1}
            onChange={(event) => setBudget(Number(event.target.value))}
            type="number"
            value={budget}
          />
        </label>
        <label>
          {t("Fail at")}
          <select onChange={(event) => setFailureAt(Number(event.target.value))} value={failureAt}>
            <option value={0}>{t("No failure")}</option>
            <option value={1}>{t("Step 1")}</option>
            <option value={2}>{t("Step 2")}</option>
            <option value={3}>{t("Step 3")}</option>
          </select>
        </label>
      </div>
      <div className="timeline">
        {(result?.events ?? []).map((event) => (
          <div className={event.state.toLowerCase()} key={`${event.step}-${event.state}-${event.event}`}>
            <span>{event.state === "CHECKPOINTED" ? <Save size={15} /> : <Flag size={15} />}</span>
            <strong>{stateLabels[event.state] ?? event.state}</strong>
            <p>{event.event}</p>
          </div>
        ))}
      </div>
      <div className="state-result stop">
        <CircleStop size={22} />
        <div>
          <strong>{result ? (stateLabels[result.terminal] ?? result.terminal) : t("Evaluating…")}</strong>
          <p>
            {result
              ? `Resume from the checkpoint at step ${result.resumeFrom}.`
              : error || t("Running the loop with a step limit…")}
          </p>
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="agent-loop-simulations" response={result} />
      <p className="experiment-insight">{t("Resume from the last checkpoint that matches the external state.")}</p>
    </div>
  );
}
