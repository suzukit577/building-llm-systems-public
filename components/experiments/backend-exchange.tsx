import { ArrowRight } from "lucide-react";

type BackendExchangeProps = {
  error: string;
  request: unknown;
  resource: string;
  response: unknown;
};

// 視覚表現だけでなくwire上の値を示し、ReactとPythonの責務境界を検査できるようにする
export function BackendExchange({ error, request, resource, response }: BackendExchangeProps) {
  const responseBody = error ? { detail: error } : (response ?? { status: "requesting" });

  return (
    <details className="backend-exchange">
      <summary>Inspect the REST request and response</summary>
      <div>
        <ExchangeBody label="Request" meta={`POST /api/v1/experiments/${resource}`} value={request} />
        <ArrowRight aria-hidden="true" size={18} />
        <ExchangeBody label="Response" meta={error ? "error" : response ? "200 OK" : "pending"} value={responseBody} />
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
