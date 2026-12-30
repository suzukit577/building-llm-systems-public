import { useEffect, useMemo, useState } from "react";

import { api } from "@/frontend/src/api/client";
import type { ExperimentRequest, ExperimentResource, ExperimentResponse } from "@/frontend/src/types";

type ExperimentState<T> = { result: T | null; error: string; loading: boolean };

// Cancel stale requests as inputs change and display only the latest selection
export function useExperimentResult<Resource extends ExperimentResource>(
  resource: Resource,
  input: ExperimentRequest<Resource>,
): ExperimentState<ExperimentResponse<Resource>> {
  const payload = useMemo(() => JSON.stringify(input), [input]);
  const [state, setState] = useState<ExperimentState<ExperimentResponse<Resource>>>({
    result: null,
    error: "",
    loading: true,
  });

  useEffect(() => {
    const controller = new AbortController();
    const timer = window.setTimeout(async () => {
      setState((current) => ({ ...current, error: "", loading: true }));
      try {
        const result = await api.experiment(
          resource,
          JSON.parse(payload) as ExperimentRequest<Resource>,
          controller.signal,
        );
        setState({ result, error: "", loading: false });
      } catch (error) {
        if (controller.signal.aborted) return;
        setState((current) => ({
          ...current,
          error: error instanceof Error ? error.message : "Could not run the experiment.",
          loading: false,
        }));
      }
    }, 120);

    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [payload, resource]);

  return state;
}
