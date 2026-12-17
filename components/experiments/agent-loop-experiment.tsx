import { CircleStop, Flag, Save } from "lucide-react";
import { useState } from "react";

import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import type { AgentState } from "@/frontend/src/types";

const stateLabels: Record<AgentState, string> = {
  READY: "準備完了",
  RUNNING: "実行中",
  BLOCKED: "中断",
  CHECKPOINTED: "確定済み",
  COMPLETED: "完了",
  BUDGET_EXHAUSTED: "上限到達",
};

// 表示するresume pointを外部side effectの安全性と一致させるため、failureはcommit前に注入する
export function AgentLoopExperiment() {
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
        <span>実行ループ</span>
        <h3>上限、失敗位置、再開位置を確認する</h3>
      </header>
      <div className="control-row compact">
        <label>
          最大ステップ数
          <input
            max={4}
            min={1}
            onChange={(event) => setBudget(Number(event.target.value))}
            type="number"
            value={budget}
          />
        </label>
        <label>
          失敗させる位置
          <select onChange={(event) => setFailureAt(Number(event.target.value))} value={failureAt}>
            <option value={0}>失敗なし</option>
            <option value={1}>ステップ1</option>
            <option value={2}>ステップ2</option>
            <option value={3}>ステップ3</option>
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
          <strong>{result ? (stateLabels[result.terminal] ?? result.terminal) : "評価中"}</strong>
          <p>
            {result ? `確定済みステップ${result.resumeFrom}から再開` : error || "上限付きループを実行しています..."}
          </p>
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="agent-loop-simulations" response={result} />
      <p className="experiment-insight">処理を開始した位置ではなく、外部状態と一致する最後の確定位置から再開します。</p>
    </div>
  );
}
