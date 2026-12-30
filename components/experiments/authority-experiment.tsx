import { ShieldAlert, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { BackendExchange } from "@/components/experiments/backend-exchange";
import { useExperimentResult } from "@/frontend/src/hooks/use-experiment-result";
import type { ActionClass, AuthorityState } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

const actionLabels: Record<ActionClass, string> = { read: "Read", draft: "Draft", write: "Write" };
const stateLabels: Record<AuthorityState, string> = {
  REJECTED: "Invalid input",
  DENIED: "Permission denied",
  DEDUPLICATED: "Duplicate skipped",
  AWAITING_APPROVAL: "Awaiting approval",
  DRAFTED: "Draft created",
  EXECUTED: "Executed",
};

// Give approval its own switch to distinguish it from validation and authorization
export function AuthorityExperiment() {
  const t = useText();
  const [actionClass, setActionClass] = useState<ActionClass>("write");
  const [schemaValid, setSchemaValid] = useState(true);
  const [authorized, setAuthorized] = useState(true);
  const [approved, setApproved] = useState(false);
  const [duplicate, setDuplicate] = useState(false);
  const request = {
    actionClass,
    schemaValid,
    authorized,
    approved,
    duplicate,
  };
  const { result, error } = useExperimentResult("authority-decisions", request);
  const passed = result?.state === "EXECUTED" || result?.state === "DRAFTED";

  return (
    <div className="deterministic-experiment">
      <header>
        <span>{t("Authorization states")}</span>
        <h3>{t("Change the conditions for executing a proposal")}</h3>
      </header>
      <fieldset className="segmented-control" aria-label={t("Action type")}>
        {(["read", "draft", "write"] as ActionClass[]).map((item) => (
          <button
            className={actionClass === item ? "active" : ""}
            key={item}
            onClick={() => setActionClass(item)}
            type="button"
          >
            {actionLabels[item]}
          </button>
        ))}
      </fieldset>
      <div className="switch-grid">
        <Switch checked={schemaValid} label={t("Valid input format")} setChecked={setSchemaValid} />
        <Switch checked={authorized} label={t("Authorized to execute")} setChecked={setAuthorized} />
        <Switch checked={approved} label={t("Human approval granted")} setChecked={setApproved} />
        <Switch checked={duplicate} label={t("Action already executed")} setChecked={setDuplicate} />
      </div>
      <div className={passed ? "state-result pass" : "state-result stop"}>
        {passed ? <ShieldCheck size={23} /> : <ShieldAlert size={23} />}
        <div>
          <strong>{result ? stateLabels[result.state] : t("Evaluating…")}</strong>
          <p>{result?.reason ?? (error || t("Checking conditions…"))}</p>
        </div>
      </div>
      <BackendExchange error={error} request={request} resource="authority-decisions" response={result} />
      <p className="experiment-insight">
        {t("The checks run in a fixed order. Human approval cannot override invalid input or missing permissions.")}
      </p>
    </div>
  );
}

function Switch({
  checked,
  label,
  setChecked,
}: {
  checked: boolean;
  label: string;
  setChecked: (value: boolean) => void;
}) {
  return (
    <label className="toggle-label">
      <input checked={checked} onChange={(event) => setChecked(event.target.checked)} type="checkbox" />
      {label}
    </label>
  );
}
