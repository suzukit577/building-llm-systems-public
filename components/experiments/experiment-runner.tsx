import { AlertCircle, CheckCircle2, Clock3, LoaderCircle, Play, RotateCcw, Sigma, XCircle } from "lucide-react";
import { useId, useState } from "react";

import { RunExecutionTrace } from "@/components/experiments/run-execution-trace";
import { api } from "@/frontend/src/api/client";
import type { ContractCheck, ExperimentRun, ResponseFormat, RunBatchAssessment, RunPolicy } from "@/frontend/src/types";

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

// Callを再現可能と見せかけず、request controlと変更不能な観測結果をrunnerから公開する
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
      // 部分失敗でも保存済みrunを見失わないよう、安全なerror表示とは別に履歴を再取得する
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
        // 元の失敗理由を上書きせず、次回の再読込で履歴を復元する
      }
      setError(reason instanceof Error ? reason.message : "実験を実行できませんでした");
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
            モデル
            <select onChange={(event) => setModel(event.target.value)} value={model}>
              {allowedModels.map((allowedModel) => (
                <option key={allowedModel}>{allowedModel}</option>
              ))}
            </select>
          </label>
          <label>
            実行回数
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
            <legend>応答形式</legend>
            <div className="segmented-control">
              <FormatOption
                current={responseFormat}
                label="Text（Schemaなし）"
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
          開発者指示
          <textarea
            maxLength={runPolicy.maxDeveloperInstructionChars}
            onChange={(event) => setInstruction(event.target.value)}
            rows={4}
            value={instruction}
          />
        </label>
        <label>
          入力
          <textarea
            maxLength={runPolicy.maxInputChars}
            onChange={(event) => setInput(event.target.value)}
            rows={5}
            value={input}
          />
        </label>
        <p className="inline-alert" id={noticeId}>
          入力と開発者指示をOpenAI APIへ送信します。実行回数は{repetitions}
          回で、API利用料が発生します。入力と応答はこのPCのSQLiteに保存します。個人情報や機密情報を含まない架空の例だけを使ってください。
        </p>
        <div className="runner-actions">
          <button className="icon-action" onClick={resetInputs} title="入力を初期値へ戻す" type="button">
            <RotateCcw aria-hidden="true" size={17} />
            <span className="sr-only">入力を初期値へ戻す</span>
          </button>
          <button
            className="primary-action"
            disabled={!apiAvailable || running || !instruction.trim() || !input.trim()}
            aria-describedby={noticeId}
            onClick={runExperiment}
            type="button"
          >
            {running ? <LoaderCircle className="spin" size={17} /> : <Play size={17} />}
            {running ? "実行中" : `${repetitions}回実行`}
          </button>
        </div>
        {!apiAvailable && (
          <p className="inline-alert">
            <AlertCircle size={16} />
            OpenAI APIを使う場合は、serverへ`OPENAI_API_KEY`を設定してください。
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
          <h3>実行結果</h3>
          <span>{runs.length}件</span>
        </div>
        {batches.length === 0 ? (
          <div className="empty-state">
            <Sigma aria-hidden="true" size={22} />
            <p>条件を固定して実行し、表現ではなく主張の差を比較します。</p>
          </div>
        ) : (
          <div className="run-list">
            {batches.map(({ assessment, batchRuns }, batchIndex) => (
              <section className="run-batch" key={assessment.batchId}>
                <header>
                  <strong>バッチ {batches.length - batchIndex}</strong>
                  <span>
                    完了{assessment.completedRuns}件 / 不完全{assessment.incompleteRuns}件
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
  return (
    <article className="run-result">
      <div className="run-meta">
        <strong>試行 {index}</strong>
        <span className={`run-status ${run.status}`}>{run.status === "completed" ? "完了" : "不完全"}</span>
        <span>
          <Clock3 size={14} />
          {run.latencyMs} ms
        </span>
        <span>{run.inputTokens + run.outputTokens}トークン</span>
      </div>
      <p>{run.output || "表示できる出力はありません"}</p>
      {run.incompleteReason && <p className="incomplete-reason">中断理由: {run.incompleteReason}</p>}
      {checks.length > 0 && <ContractAssessment checks={checks} />}
      <small>
        {new Date(run.createdAt).toLocaleString("ja-JP")} · {run.model} · {formatLabel(run.responseFormat)}
        {run.reasoningTokens !== null ? ` · reasoning ${run.reasoningTokens} token` : ""}
        {run.requestId ? ` · ${run.requestId}` : ""}
      </small>
    </article>
  );
}

function ContractAssessment({ checks }: { checks: ContractCheck[] }) {
  return (
    <ul className="contract-assessment" aria-label="契約検査">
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
  return format === "json_schema" ? "JSON Schema" : "Text（Schemaなし）";
}
