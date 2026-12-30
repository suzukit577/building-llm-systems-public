import { ArrowRight } from "lucide-react";
import { useText } from "../../frontend/src/language";

type BackendExchangeProps = {
  error: string;
  request: unknown;
  resource: string;
  response: unknown;
};

// Expose the wire values so readers can inspect the contract between React and Python
export function BackendExchange({ error, request, resource, response }: BackendExchangeProps) {
  const t = useText();
  const responseBody = error ? { detail: error } : (response ?? { status: "requesting" });

  return (
    <details className="backend-exchange">
      <summary>{t("Inspect the REST request and response")}</summary>
      <div>
        <ExchangeBody label={t("Request")} meta={`POST /api/v1/experiments/${resource}`} value={request} />
        <ArrowRight aria-hidden="true" size={18} />
        <ExchangeBody
          label={t("Response")}
          meta={error ? "error" : response ? "200 OK" : "pending"}
          value={responseBody}
        />
      </div>
    </details>
  );
}

function ExchangeBody({ label, meta, value }: { label: string; meta: string; value: unknown }) {
  return (
    <section>
      <header>
        <strong>{label}</strong>
        <code>{meta}</code>
      </header>
      <pre>
        <code>{JSON.stringify(value, null, 2)}</code>
      </pre>
    </section>
  );
}
