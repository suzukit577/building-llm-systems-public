import type {
  ExpenseRequest,
  ExpenseRun,
  ExperimentRequest,
  ExperimentResource,
  ExperimentResponse,
  LabComparison,
  LabSpecification,
  ResponseFormat,
  RunsPayload,
  RuntimeConfig,
} from "@/frontend/src/types";

const API_ROOT = "/api/v1";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_ROOT}${path}`, init);
  if (!response.ok) {
    // Display only the details the server has marked safe to expose
    const payload = (await response.json().catch(() => null)) as { detail?: string } | null;
    throw new ApiError(typeof payload?.detail === "string" ? payload.detail : "The request failed.", response.status);
  }
  return (await response.json()) as T;
}

function jsonRequest(body: unknown, method = "POST", signal?: AbortSignal): RequestInit {
  return {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal,
  };
}

export const api = {
  runtime: () => request<RuntimeConfig>("/runtime-config"),
  expenses: {
    start: (body: ExpenseRequest) => request<ExpenseRun>("/expenses", jsonRequest(body)),
    read: (id: string) => request<ExpenseRun>(`/expenses/${encodeURIComponent(id)}`),
    step: (id: string, index: number) =>
      request<ExpenseRun>(`/expenses/${encodeURIComponent(id)}/steps/${index}`, { method: "POST" }),
    decide: (id: string, approve: boolean) =>
      request<ExpenseRun>(`/expenses/${encodeURIComponent(id)}/decision`, jsonRequest({ approve })),
  },
  runs: {
    list: (chapter?: string) =>
      request<RunsPayload>(`/runs${chapter ? `?chapter=${encodeURIComponent(chapter)}` : ""}`),
    create: (body: {
      chapterSlug: string;
      model: string;
      developerInstruction: string;
      input: string;
      repetitions: number;
      responseFormat: ResponseFormat;
    }) => request<RunsPayload>("/runs", jsonRequest(body)),
  },
  experiment: <Resource extends ExperimentResource>(
    resource: Resource,
    body: ExperimentRequest<Resource>,
    signal?: AbortSignal,
  ) => request<ExperimentResponse<Resource>>(`/experiments/${resource}`, jsonRequest(body, "POST", signal)),
  labs: {
    specification: (chapterSlug: string) => request<LabSpecification>(`/labs/${encodeURIComponent(chapterSlug)}`),
    compare: (chapterSlug: string, candidateId: string) =>
      request<LabComparison>(`/labs/${encodeURIComponent(chapterSlug)}/comparisons`, jsonRequest({ candidateId })),
  },
};
