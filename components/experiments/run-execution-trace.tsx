import { ArrowRight, Circle, CircleDashed, Database, ServerCog } from "lucide-react";
import type { ExperimentRun, RunBatchAssessment, RunPolicy } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

type RunExecutionTraceProps = {
  instructionLength: number;
  inputLength: number;
  latestRuns: ExperimentRun[];
  latestAssessment: RunBatchAssessment | null;
  model: string;
  policy: RunPolicy;
  repetitions: number;
  running: boolean;
};

// Show provider variability and deterministic application behavior in the same diagram
export function RunExecutionTrace({
  instructionLength,
  inputLength,
  latestRuns,
  latestAssessment,
  model,
  policy,
  repetitions,
  running,
}: RunExecutionTraceProps) {
  const t = useText();
  const local = policy.localModels.includes(model);
  return (
    <section className="execution-trace" aria-labelledby="execution-trace-title">
      <header>
        <div>
          <p className="eyebrow">{t("Backend execution path")}</p>
          <h3 id="execution-trace-title">{t("How the backend applies fixed rules to variable outputs")}</h3>
        </div>
        <code>POST /api/v1/runs</code>
      </header>

      <ol className="execution-path">
        <TraceStep label={t("Browser")} detail={`${model} / ${repetitions} ${repetitions === 1 ? "call" : "calls"}`} />
        <ArrowRight aria-hidden="true" size={16} />
        <TraceStep label="FastAPI" detail="Pydantic validation" />
        <ArrowRight aria-hidden="true" size={16} />
        <TraceStep
          active={running}
          label={local ? "Ollama" : "OpenAI"}
          detail={local ? t("Local chat API") : "Responses API"}
        />
        <ArrowRight aria-hidden="true" size={16} />
        <TraceStep label={t("Normalize")} detail="Tokens, time, IDs" />
        <ArrowRight aria-hidden="true" size={16} />
        <TraceStep label="SQLite" detail="Save with status" />
      </ol>

      <div className="execution-details">
        <section>
          <h4>
            <ServerCog aria-hidden="true" size={17} />
            {t("Server controls")}
          </h4>
          <table>
            <tbody>
              <PolicyRow
                label={t("Input length")}
                value={`${inputLength.toLocaleString()} / ${policy.maxInputChars.toLocaleString()} characters`}
              />
              <PolicyRow
                label={t("Developer instructions")}
                value={`${instructionLength.toLocaleString()} / ${policy.maxDeveloperInstructionChars.toLocaleString()} characters`}
              />
              <PolicyRow
                label={t("Provider response storage")}
                value={
                  local
                    ? t("Check local Ollama settings")
                    : policy.providerStore
                      ? t("Enabled")
                      : t("Disabled (store=false)")
                }
              />
              <PolicyRow
                label={t("Call limits")}
                value={`${local ? policy.localTimeoutSeconds : policy.timeoutSeconds} s timeout / ${policy.maxRetries} ${policy.maxRetries === 1 ? "retry" : "retries"} / up to ${policy.maxOutputTokens} output tokens`}
              />
            </tbody>
          </table>
        </section>

        <section>
          <h4>
            <Database aria-hidden="true" size={17} />
            {t("Latest batch")}
          </h4>
          {latestRuns.length === 0 || !latestAssessment ? (
            <p className="trace-empty">
              {t("After a run, compare distinct outputs and latency here. Each run also shows token usage.")}
            </p>
          ) : (
            <dl className="run-observations">
              <Metric label={t("Runs")} value={`${latestRuns.length}`} />
              <Metric
                label={t("Completed / incomplete")}
                value={`${latestAssessment.completedRuns} / ${latestAssessment.incompleteRuns}`}
              />
              <Metric label={t("Distinct completed outputs")} value={`${latestAssessment.uniqueOutputs}`} />
              <Metric
                label={t("Latency")}
                value={
                  latestAssessment.latencyMs
                    ? `${latestAssessment.latencyMs.minimum}–${latestAssessment.latencyMs.maximum} ms`
                    : "–"
                }
              />
            </dl>
          )}
        </section>
      </div>

      <p className="persistence-note">
        {t("SQLite stores")} {policy.localPersistedFields.join(", ")}
        {t(". It excludes")} {policy.localExcludedFields.join(", ")}.{" "}
        {local ? (
          "The server contacts Ollama on 127.0.0.1. Local logging depends on your Ollama settings."
        ) : (
          <>
            {t("The")} <code>store=false</code>{" "}
            {t(
              "setting prevents the provider from creating a stored response. It does not control abuse monitoring logs or local SQLite storage.",
            )}
          </>
        )}
      </p>
    </section>
  );
}

function TraceStep({ active = false, label, detail }: { active?: boolean; label: string; detail: string }) {
  return (
    <li className={active ? "active" : ""}>
      {active ? <CircleDashed className="spin" size={16} /> : <Circle size={16} />}
      <div>
        <strong>{label}</strong>
        <span>{detail}</span>
      </div>
    </li>
  );
}

function PolicyRow({ label, value }: { label: string; value: string }) {
  return (
    <tr>
      <th scope="row">{label}</th>
      <td>{value}</td>
    </tr>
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
