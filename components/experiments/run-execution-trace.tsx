import { ArrowRight, Circle, CircleDashed, Database, ServerCog } from "lucide-react";

import type { ExperimentRun, RunBatchAssessment, RunPolicy } from "@/frontend/src/types";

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

// Providerの変動とapplicationの固定処理を同じ図に置き、保証主体の混同を防ぐ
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
  return (
    <section className="execution-trace" aria-labelledby="execution-trace-title">
      <header>
        <div>
          <p className="eyebrow">バックエンド実行経路</p>
          <h3 id="execution-trace-title">変動する出力を、固定した境界で処理する</h3>
        </div>
        <code>POST /api/v1/runs</code>
      </header>

      <ol className="execution-path">
        <TraceStep label="Browser" detail={`${model} / ${repetitions}回`} />
        <ArrowRight aria-hidden="true" size={16} />
        <TraceStep label="FastAPI" detail="Pydanticで検証" />
        <ArrowRight aria-hidden="true" size={16} />
        <TraceStep active={running} label="OpenAI" detail="Responses API" />
        <ArrowRight aria-hidden="true" size={16} />
        <TraceStep label="正規化" detail="token・時間・ID" />
        <ArrowRight aria-hidden="true" size={16} />
        <TraceStep label="SQLite" detail="status付きで保存" />
      </ol>

      <div className="execution-details">
        <section>
          <h4>
            <ServerCog aria-hidden="true" size={17} />
            サーバーが強制する条件
          </h4>
          <table>
            <tbody>
              <PolicyRow
                label="入力長"
                value={`${inputLength.toLocaleString()} / ${policy.maxInputChars.toLocaleString()}文字`}
              />
              <PolicyRow
                label="開発者指示"
                value={`${instructionLength.toLocaleString()} / ${policy.maxDeveloperInstructionChars.toLocaleString()}文字`}
              />
              <PolicyRow label="保存済みResponse" value={policy.providerStore ? "有効" : "無効（store=false）"} />
              <PolicyRow
                label="呼び出し制御"
                value={`${policy.timeoutSeconds}秒 / 再試行${policy.maxRetries}回 / 最大${policy.maxOutputTokens} token`}
              />
            </tbody>
          </table>
        </section>

        <section>
          <h4>
            <Database aria-hidden="true" size={17} />
            直近バッチの観測
          </h4>
          {latestRuns.length === 0 || !latestAssessment ? (
            <p className="trace-empty">実行すると、出力の重複数、待ち時間、token使用量をここで比較できます。</p>
          ) : (
            <dl className="run-observations">
              <Metric label="実行数" value={`${latestRuns.length}`} />
              <Metric
                label="完了 / 不完全"
                value={`${latestAssessment.completedRuns} / ${latestAssessment.incompleteRuns}`}
              />
              <Metric label="異なる完了出力" value={`${latestAssessment.uniqueOutputs}`} />
              <Metric
                label="待ち時間"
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
        ローカル保存: {policy.localPersistedFields.join(" / ")}。保存しない項目:{" "}
        {policy.localExcludedFields.join(" / ")}。
        `store=false`は保存済みResponseを作らない指定です。不正利用監視ログの保持やSQLiteへの保存とは別の制御です。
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
