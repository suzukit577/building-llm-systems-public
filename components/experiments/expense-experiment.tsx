import { useEffect, useState } from "react";

import { api } from "@/frontend/src/api/client";
import { type ExpenseRequest, type ExpenseRun, expenseModels } from "@/frontend/src/types";
import "@/styles/expense.css";

const lastRun = "expense-run-id";
const stages = {
  no_context: "No policies",
  single: "One call with policies",
  analyst: "1 · Analyst",
  drafter: "2 · Drafter",
  reviewer: "3 · Reviewer",
  final: "4 · Final decision",
};
const focus: Record<number, string> = {
  4: "Does the search return the policy in force on the travel date? Try including expired policies.",
  5: "Can the model authorize a claim? Check the final citation and decide whether to approve it.",
  6: "Reload after any step. Then simulate a lost approval response and retry the same decision.",
  7: "Do four roles improve on one call? Compare their decisions, citations, total time and tokens.",
};
const messages = {
  running: "The next step runs locally. You can reload after any saved step.",
  held: "Claim on hold. The final proposal did not pass the submission checks.",
  awaiting_approval: "The final proposal passed the policy checks. Review it before you decide.",
  submitted: "Mock claim saved once in SQLite. Nothing was sent to a travel system.",
  declined: "You declined the proposal. No mock claim was created.",
};

function readLastId() {
  try {
    return sessionStorage.getItem(lastRun);
  } catch {
    return null;
  }
}

export function ExpenseExperiment({ chapter }: { chapter: number }) {
  const [run, setRun] = useState<ExpenseRun | null>(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [simulate, setSimulate] = useState(false);
  const [lost, setLost] = useState(false);
  const [savedId, setSavedId] = useState(readLastId);

  useEffect(() => {
    if (window.location.hash === "#expense") document.getElementById("expense")?.scrollIntoView();
  }, []);

  async function perform(label: string, operation: () => Promise<ExpenseRun>, hideResponse = false) {
    setError("");
    setBusy(label);
    try {
      const next = await operation();
      // 応答喪失を模擬するときもサーバー側の確定処理は完了させる
      if (hideResponse) {
        setLost(true);
        setSimulate(false);
        return;
      }
      setLost(false);
      setSimulate(false);
      setRun(next);
      setSavedId(next.id);
      try {
        sessionStorage.setItem(lastRun, next.id);
      } catch {
        setError("Session storage is disabled. Keep this page open to continue.");
      }
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "The step failed. Reload the saved run and try again.");
    } finally {
      setBusy("");
    }
  }

  async function advance(current: ExpenseRun, remaining: boolean) {
    let next = current;
    do {
      const index = next.observations.length;
      setBusy(`Running call ${index + 1} of 6…`);
      next = await api.expenses.step(next.id, index);
      setRun(next);
    } while (remaining && next.status === "running");
    return next;
  }

  return (
    <section id="expense" className="expense" aria-labelledby="expense-title">
      <p className="eyebrow">Local experiment · Chapters 4–7</p>
      <h3 id="expense-title">Should this travel claim go through?</h3>
      <p>{focus[chapter]}</p>
      <p>
        Ollama needs the selected model and <code>nomic-embed-text-v2-moe</code> on this computer. Each new run searches
        seven fictional policies. You choose when to run the six model calls.
      </p>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          const data = new FormData(event.currentTarget);
          const request: ExpenseRequest = {
            caseId: data.get("case") as ExpenseRequest["caseId"],
            model: data.get("model") as ExpenseRequest["model"],
            currentOnly: data.has("current"),
            topK: Number(data.get("k")),
          };
          void perform("Searching policies…", () => api.expenses.start(request));
        }}
      >
        <fieldset disabled={Boolean(busy)}>
          <legend>New run</legend>
          <div className="expense-grid">
            <label>
              Claim
              <select name="case">
                <option value="rail">Rail · ¥9,000</option>
                <option value="hotel">Hotel · ¥12,000</option>
                <option value="taxi">Taxi · ¥5,200</option>
                <option value="meals">Dinner · ¥3,500</option>
              </select>
            </label>
            <label>
              Chat model
              <select name="model">
                {expenseModels.map((model) => (
                  <option key={model}>{model}</option>
                ))}
              </select>
            </label>
            <label>
              Max. results
              <select name="k" defaultValue="2">
                {[1, 2, 3, 4].map((k) => (
                  <option key={k}>{k}</option>
                ))}
              </select>
            </label>
          </div>
          <label className="expense-choice">
            <input type="checkbox" name="current" defaultChecked />
            Current policies only
          </label>
          <div className="expense-actions">
            <button type="submit" className="primary-action">
              Search policies
            </button>
            {savedId && (
              <button
                type="button"
                className="secondary-action"
                onClick={() => void perform("Restoring the saved run…", () => api.expenses.read(savedId))}
              >
                Load saved run
              </button>
            )}
          </div>
        </fieldset>
      </form>
      {error && <p role="alert">{error}</p>}
      {run && <ExpenseTrace run={run} />}
      <p role="status">
        {busy ||
          (lost
            ? "Simulated response loss after approval. Retry approval or load the saved run to check the outcome."
            : run && messages[run.status])}
      </p>
      {run?.status === "running" && (
        <div className="expense-actions">
          <button
            disabled={Boolean(busy)}
            className="primary-action"
            type="button"
            onClick={() => void perform("Running…", () => advance(run, false))}
          >
            Run next call
          </button>
          <button
            disabled={Boolean(busy)}
            className="secondary-action"
            type="button"
            onClick={() => void perform("Running…", () => advance(run, true))}
          >
            Run remaining calls
          </button>
        </div>
      )}
      {run?.status === "awaiting_approval" && (
        <fieldset disabled={Boolean(busy)}>
          <legend>Human review · ¥{run.amount.toLocaleString("en-US")}</legend>
          {!lost && (
            <label className="expense-choice">
              <input type="checkbox" checked={simulate} onChange={(event) => setSimulate(event.target.checked)} />
              Simulate a lost response after approval
            </label>
          )}
          <div className="expense-actions">
            <button
              type="button"
              className="primary-action"
              onClick={() => void perform("Saving…", () => api.expenses.decide(run.id, true), simulate)}
            >
              {lost ? "Retry approval" : "Approve mock claim"}
            </button>
            {!lost && (
              <button
                type="button"
                className="secondary-action"
                onClick={() => void perform("Saving…", () => api.expenses.decide(run.id, false))}
              >
                Decline claim
              </button>
            )}
          </div>
        </fieldset>
      )}
    </section>
  );
}

function ExpenseTrace({ run }: { run: ExpenseRun }) {
  const team = run.observations.slice(2);
  return (
    <div className="expense-trace">
      <strong>{run.question}</strong>
      <p>
        {run.request.model} · {run.request.currentOnly ? "Current only" : "All versions"} · Up to {run.request.topK}{" "}
        matches · Search took {run.retrievalMs} ms
      </p>
      <ol>
        {run.evidence.map((item) => (
          <li key={item.source}>
            <strong>{item.source}</strong> · cosine {item.similarity.toFixed(3)}
            <br />
            {item.text}
          </li>
        ))}
      </ol>
      {run.observations.length > 0 && (
        <>
          <h4>Saved calls · {run.observations.length} of 6</h4>
          <p>
            Check the action and the cited limit separately. For dinner, the correct response is a hold with no
            citation. The score excludes the written reason.
          </p>
          {run.observations.map((row) => (
            <details key={row.stage}>
              <summary>
                <strong>{stages[row.stage]}</strong> · {row.proposal.action} ·{" "}
                {row.correct ? "correct action" : "wrong action"} ·{" "}
                {row.supported ? "evidence check passed" : "evidence check failed"}
              </summary>
              <p>
                {row.proposal.source || "No source"} ·{" "}
                {row.proposal.limit === null ? "No limit cited" : `¥${row.proposal.limit.toLocaleString("en-US")}`} ·{" "}
                {row.latencyMs} ms · {row.inputTokens} input / {row.outputTokens} output tokens
              </p>
              <p>{row.proposal.reason}</p>
            </details>
          ))}
          {team.length === 4 && (
            <p className="expense-total">
              One call · {run.observations[1].latencyMs} ms ·{" "}
              {run.observations[1].inputTokens + run.observations[1].outputTokens} tokens
              <br />
              Four roles · {team.reduce((sum, row) => sum + row.latencyMs, 0)} ms ·{" "}
              {team.reduce((sum, row) => sum + row.inputTokens + row.outputTokens, 0)} tokens
            </p>
          )}
        </>
      )}
    </div>
  );
}
