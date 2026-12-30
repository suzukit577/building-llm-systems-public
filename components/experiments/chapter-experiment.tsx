import type { ComponentType } from "react";

import { AgentLoopExperiment } from "@/components/experiments/agent-loop-experiment";
import { AuthorityExperiment } from "@/components/experiments/authority-experiment";
import { ContextExperiment } from "@/components/experiments/context-experiment";
import { ContractExperiment } from "@/components/experiments/contract-experiment";
import { CoordinationExperiment } from "@/components/experiments/coordination-experiment";
import { ReleaseGateExperiment } from "@/components/experiments/release-gate-experiment";
import { RetrievalExperiment } from "@/components/experiments/retrieval-experiment";
import type { ExperimentResource } from "@/frontend/src/types";

type ExperimentDefinition = {
  resource: ExperimentResource;
  Component: ComponentType;
};

const experiments: Readonly<Record<string, ExperimentDefinition>> = {
  "contracts-evaluation": { resource: "contract-evaluations", Component: ContractExperiment },
  "context-memory-state": { resource: "context-assemblies", Component: ContextExperiment },
  "retrieval-evidence": { resource: "retrievals", Component: RetrievalExperiment },
  "tools-side-effects": { resource: "authority-decisions", Component: AuthorityExperiment },
  "agent-loops-control": { resource: "agent-loop-simulations", Component: AgentLoopExperiment },
  "coordination-handoffs": { resource: "coordination-evaluations", Component: CoordinationExperiment },
  "production-human-judgment": { resource: "release-decisions", Component: ReleaseGateExperiment },
};

export function getExperimentResource(chapterSlug: string) {
  return experiments[chapterSlug]?.resource ?? null;
}

// Let readers exercise the rules the application enforces independently of model output
export function ChapterExperiment({ chapterSlug }: { chapterSlug: string }) {
  const definition = experiments[chapterSlug];
  if (!definition) return null;
  const Experiment = definition.Component;
  return <Experiment />;
}
