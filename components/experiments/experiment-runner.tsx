import { AlertCircle, CheckCircle2, Clock3, LoaderCircle, Play, RotateCcw, Sigma, XCircle } from "lucide-react";
import { useId, useState } from "react";
import { RunExecutionTrace } from "@/components/experiments/run-execution-trace";
import { api } from "@/frontend/src/api/client";
import type { ContractCheck, ExperimentRun, ResponseFormat, RunBatchAssessment, RunPolicy } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

type ExperimentRunnerProps = {
  chapterSlug: string;
  defaultInstruction: string;
  defaultInput: string;
  initialRuns: ExperimentRun[];
  initialAssessments: RunBatchAssessment[];
  apiAvailable: boolean;
  allowedModels: string[];
  runPolicy: RunPolicy;
};

// Expose request settings and immutable observations without promising repeatable model output
export function ExperimentRunner({
  chapterSlug,
  defaultInstruction,
  defaultInput,
  initialRuns,
  initialAssessments,
  apiAvailable,
  allowedModels,
  runPolicy,
}: ExperimentRunnerProps) {
  const t = useText();
  const noticeId = useId();
  const [model, setModel] = useState(allowedModels[0]);
  const [instruction, setInstruction] = useState(defaultInstruction);
  const [input, setInput] = useState(defaultInput);
  const [repetitions, setRepetitions] = useState(3);
  const [responseFormat, setResponseFormat] = useState<ResponseFormat>("text");
  const [runs, setRuns] = useState(initialRuns);
  const [assessments, setAssessments] = useState(initialAssessments);
  const [error, setError] = useState("");
  const [running, setRunning] = useState(false);
  const [latestRuns, setLatestRuns] = useState<ExperimentRun[]>([]);
  const [latestAssessment, setLatestAssessment] = useState<RunBatchAssessment | null>(null);
  const local = runPolicy.localModels.includes(model);
  const supportsStructuredOutput = chapterSlug === "contracts-evaluation";

  async function runExperiment() {
    setRunning(true);
    setError("");
    try {
      const result = await api.runs.create({
        chapterSlug,
        model,
        developerInstruction: instruction,
        input,
        repetitions,
        responseFormat,
      });
      setLatestRuns(result.runs);
      setLatestAssessment(result.assessments[0] ?? null);
      setRuns((current) => [...result.runs, ...current]);
      setAssessments((current) => [...result.assessments, ...current]);
    } catch (reason) {
      // Refresh history separately from the safe error message to recover runs saved before a failure
      try {
        const refreshed = await api.runs.list(chapterSlug);
        setRuns(refreshed.runs);
        setAssessments(refreshed.assessments);
        const knownRunIds = new Set(runs.map((run) => run.id));
        const newlySavedRun = refreshed.runs.find((run) => !knownRunIds.has(run.id));
        const failedBatchAssessment = newlySavedRun
          ? (refreshed.assessments.find((assessment) => assessment.batchId === newlySavedRun.batchId) ?? null)
          : null;
        setLatestAssessment(failedBatchAssessment);
        setLatestRuns(
          failedBatchAssessment ? refreshed.runs.filter((run) => run.batchId === failedBatchAssessment.batchId) : [],
        );
      } catch {
        // Keep the original failure visible and let the next refresh recover history
      }
      setError(reason instanceof Error ? reason.message : t("Could not run the experiment."));
    } finally {
      setRunning(false);
    }
  }

  function resetInputs() {
    setInstruction(defaultInstruction);
    setInput(defaultInput);
    setRepetitions(3);
    setResponseFormat("text");
  }

  const batches = groupRunsByBatch(runs, assessments);
  return (
    <div className="experiment-runner">
      <RunExecutionTrace
        inputLength={input.length}
        instructionLength={instruction.length}
        latestAssessment={latestAssessment}
        latestRuns={latestRuns}
        model={model}
        policy={runPolicy}
        repetitions={repetitions}
        running={running}
      />
      <div className="runner-controls">
        <div className="control-row">
          <label>
            {t("Model")}
            <select disabled={running} onChange={(event) => setModel(event.target.value)} value={model}>
              {allowedModels.map((allowedModel) => (
                <option key={allowedModel} value={allowedModel}>
                  {allowedModel} · {runPolicy.localModels.includes(allowedModel) ? "Ollama" : "OpenAI"}
                </option>
              ))}
            </select>
          </label>
          <label>
            {t("Repetitions")}
            <input
              max={runPolicy.maxRepetitions}
              min={1}
              onChange={(event) => setRepetitions(Number(event.target.value))}
              type="number"
              value={repetitions}
            />
          </label>
        </div>
        {supportsStructuredOutput && (
          <fieldset className="response-format-control">
            <legend>{t("Response format")}</legend>
            <div className="segmented-control">
              <FormatOption
                current={responseFormat}
                label={t("Text (no schema)")}
                onChange={setResponseFormat}
                value="text"
              />
              <FormatOption
                current={responseFormat}
                label="JSON Schema"
                onChange={setResponseFormat}
                value="json_schema"
              />
            </div>
          </fieldset>
        )}
        <label>
          {t("Developer instructions")}
          <textarea
            maxLength={runPolicy.maxDeveloperInstructionChars}
            onChange={(event) => setInstruction(event.target.value)}
            rows={4}
            value={instruction}
          />
        </label>
        <label>
          {t("Input")}
          <textarea
            maxLength={runPolicy.maxInputChars}
            onChange={(event) => setInput(event.target.value)}
            rows={5}
            value={input}
          />
        </label>
        <p className="inline-alert" id={noticeId}>
          {t("The app sends your input and developer instructions to")}{" "}
          {local ? t("Ollama on this computer") : t("the OpenAI API")} {t("for")} {repetitions}{" "}
          {repetitions === 1 ? "call" : "calls"}.{" "}
          {local ? t("Start Ollama and install the selected model before running.") : t("API charges apply.")}{" "}
          {t(
            "It saves inputs and responses in SQLite on this computer. Use fictional examples only. Do not include personal or confidential information.",
          )}
        </p>
        <div className="runner-actions">
          <button className="icon-action" onClick={resetInputs} title={t("Reset inputs to defaults")} type="button">
            <RotateCcw aria-hidden="true" size={17} />
            <span className="sr-only">{t("Reset inputs to defaults")}</span>
          </button>
          <button
            className="primary-action"
            disabled={(!local && !apiAvailable) || running || !instruction.trim() || !input.trim()}
            aria-describedby={noticeId}
            onClick={runExperiment}
            type="button"
          >
            {running ? <LoaderCircle className="spin" size={17} /> : <Play size={17} />}
            {running ? t("Running…") : repetitions === 1 ? t("Run once") : `Run ${repetitions} times`}
          </button>
        </div>
        {!local && !apiAvailable && (
          <p className="inline-alert">
            <AlertCircle size={16} />
            <span>
              {t("Set")} <code>OPENAI_API_KEY</code> {t("on the server to use the OpenAI API.")}
            </span>
          </p>
        )}
        {error && (
          <p className="inline-alert error" role="alert">
            <AlertCircle size={16} />
            {error}
          </p>
        )}
      </div>

      <div className="run-results" aria-live="polite">
        <div className="results-heading">
          <h3>{t("Run results")}</h3>
          <span>
            {runs.length} {runs.length === 1 ? "run" : "runs"}
          </span>
        </div>
        {batches.length === 0 ? (
          <div className="empty-state">
            <Sigma aria-hidden="true" size={22} />
            <p>
              {t(
                "Repeat the call under the same conditions and check whether the claims change along with the wording.",
              )}
            </p>
          </div>
        ) : (
          <div className="run-list">
            {batches.map(({ assessment, batchRuns }, batchIndex) => (
              <section className="run-batch" key={assessment.batchId}>
                <header>
                  <strong>
                    {t("Batch")} {batches.length - batchIndex}
                  </strong>
                  <span>
                    {assessment.completedRuns} {t("completed /")} {assessment.incompleteRuns} {t("incomplete")}
                  </span>
                </header>
                {batchRuns.map((run, index) => (
                  <RunResult
                    checks={assessment.contractAssessments.find((item) => item.runId === run.id)?.checks ?? []}
                    index={batchRuns.length - index}
                    key={run.id}
                    run={run}
                  />
                ))}
              </section>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function FormatOption({
  current,
  label,
  onChange,
  value,
}: {
  current: ResponseFormat;
  label: string;
  onChange: (value: ResponseFormat) => void;
  value: ResponseFormat;
}) {
  return (
    <label className={current === value ? "selected" : ""}>
      <input checked={current === value} onChange={() => onChange(value)} type="radio" value={value} />
      {label}
    </label>
  );
}

function RunResult({ run, index, checks }: { run: ExperimentRun; index: number; checks: ContractCheck[] }) {
  const t = useText();
  return (
    <article className="run-result">
      <div className="run-meta">
        <strong>
          {t("Run")} {index}
        </strong>
        <span className={`run-status ${run.status}`}>
          {run.status === "completed" ? t("Completed") : t("Incomplete")}
        </span>
        <span>
          <Clock3 size={14} />
          {run.latencyMs} ms
        </span>
        <span>
          {run.inputTokens + run.outputTokens} {t("tokens")}
        </span>
      </div>
      <p>{run.output || t("No output to display.")}</p>
      {run.incompleteReason && (
        <p className="incomplete-reason">
          {t("Reason for interruption ·")} {run.incompleteReason}
        </p>
      )}
      {checks.length > 0 && <ContractAssessment checks={checks} />}
      <small>
        {new Date(run.createdAt).toLocaleString("en")} · {run.model} · {formatLabel(run.responseFormat)}
        {run.reasoningTokens !== null
          ? ` · ${run.reasoningTokens} reasoning ${run.reasoningTokens === 1 ? "token" : t("tokens")}`
          : ""}
        {run.requestId ? ` · ${run.requestId}` : ""}
      </small>
    </article>
  );
}

function ContractAssessment({ checks }: { checks: ContractCheck[] }) {
  const t = useText();
  return (
    <ul className="contract-assessment" aria-label={t("Contract checks")}>
      {checks.map((check) => (
        <li className={check.passed ? "passed" : "failed"} key={`${check.layer}-${check.name}`}>
          {check.passed ? <CheckCircle2 aria-hidden="true" size={14} /> : <XCircle aria-hidden="true" size={14} />}
          <span>
            <strong>
              {check.layer}: {check.name}
            </strong>
            {check.detail}
          </span>
        </li>
      ))}
    </ul>
  );
}

function groupRunsByBatch(runs: ExperimentRun[], assessments: RunBatchAssessment[]) {
  return assessments.map((assessment) => ({
    assessment,
    batchRuns: runs.filter((run) => run.batchId === assessment.batchId),
  }));
}

function formatLabel(format: ResponseFormat) {
  return format === "json_schema" ? "JSON Schema" : "Text (no schema)";
}
