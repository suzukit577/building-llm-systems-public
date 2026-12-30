// Browser types match camelCase API fields and the shared curriculum JSON

export type Chapter = {
  number: number;
  slug: string;
  title: string;
  subtitle: string;
  question: string;
  thesis: string;
  narrative: {
    inheritedState: string;
    newPressure: string;
    decision: string;
  };
  estimatedMinutes: number;
  outcomes: string[];
  mentalModel: string[];
  philosophicalFrame: Array<{
    lens: "Ontology" | "Epistemology" | "Normative ethics";
    question: string;
    position: string;
    designConsequence: string;
  }>;
  analyticalFrame: {
    assumptions: string[];
    invariants: string[];
    formalization: Array<{
      label: string;
      tex: string;
      interpretation: string;
      designUse: string;
    }>;
    limits: string[];
  };
  concepts: Array<{ term: string; definition: string; implication: string }>;
  theory: Array<{ title: string; paragraphs: string[] }>;
  workedExample: { title: string; situation: string; trace: string[]; conclusion: string };
  counterexample: { title: string; situation: string; failure: string; lesson: string };
  experiment: {
    title: string;
    independentVariable: string;
    controls: string[];
    rejectionCondition: string;
    unitOfAnalysis: string;
    samplePlan: string;
    inAppScope: string;
    decisionRule: string;
    steps: string[];
    measurements: string[];
    validityThreats: string[];
    doesNotEstablish: string[];
  };
  referenceImplementation: {
    artifact: string;
    purpose: string;
    boundaries: string[];
    files: Array<{ path: string; responsibility: string }>;
  };
  implementationExercise: {
    title: string;
    estimatedMinutes: number;
    goal: string;
    tasks: string[];
    constraints: string[];
    files: Array<{ path: string; responsibility: string }>;
    verificationCommands: string[];
    doneWhen: string[];
    stretchGoal: string;
  };
  evaluationQuestions: string[];
  checkpoint: string[];
  references: Array<{ citationKey: string; label: string; href: string; supports: string }>;
};

export type ExperimentRun = {
  id: string;
  batchId: string;
  chapterSlug: string;
  model: string;
  responseFormat: ResponseFormat;
  instructionSha256: string | null;
  input: string;
  output: string;
  status: "completed" | "incomplete";
  incompleteReason: string | null;
  inputTokens: number;
  outputTokens: number;
  reasoningTokens: number | null;
  latencyMs: number;
  requestId: string | null;
  createdAt: string;
};

export type ResponseFormat = "text" | "json_schema";
export type NumericRange = { minimum: number; median: number; maximum: number };
export type RunBatchAssessment = {
  batchId: string;
  chapterSlug: string;
  completedRuns: number;
  incompleteRuns: number;
  uniqueOutputs: number;
  latencyMs: NumericRange | null;
  totalTokens: NumericRange | null;
  contractAssessments: Array<{ runId: string; checks: ContractCheck[] }>;
};
export type RunsPayload = { runs: ExperimentRun[]; assessments: RunBatchAssessment[] };

export type RunPolicy = {
  maxDeveloperInstructionChars: number;
  maxInputChars: number;
  maxRepetitions: number;
  maxOutputTokens: number;
  timeoutSeconds: number;
  maxRetries: number;
  providerStore: boolean;
  localModels: string[];
  localTimeoutSeconds: number;
  localPersistedFields: string[];
  localExcludedFields: string[];
};

export type RuntimeConfig = {
  apiAvailable: boolean;
  allowedModels: string[];
  runPolicy: RunPolicy;
};

export type LabVariant = {
  id: string;
  label: string;
  description: string;
  evidenceKind: "simulated" | "declared";
};
export type LabCase = { id: string; label: string; target: string };
export type LabSpecification = {
  chapterSlug: string;
  title: string;
  baselineId: string;
  variants: LabVariant[];
  cases: LabCase[];
  decisionRule: string;
  costLimit: number;
  latencyLimit: number;
};
export type LabCaseObservation = {
  caseId: string;
  passed: boolean;
  critical: boolean;
  observation: string;
};
export type LabRun = {
  variant: LabVariant;
  observations: LabCaseObservation[];
  metrics: {
    total: number;
    passed: number;
    observedPassRate: number;
    criticalFailures: number;
    costUnits: number;
    latencyUnits: number;
  };
};
export type LabComparison = {
  specification: LabSpecification;
  baseline: LabRun;
  candidate: LabRun;
  decision: "ADOPT" | "REVISE";
  reasons: string[];
};

export type ContractCheck = { name: string; layer: string; passed: boolean; detail: string };
export type ContextPolicy = "full" | "recent" | "summary" | "summary_safe";
export type ContextResult = {
  records: Array<{ id: string; turn: number; text: string; invariant: string | null }>;
  lost: string[];
};
export type RetrievalResult = {
  selected: Array<{
    id: string;
    title: string;
    version: string;
    authority: "approved" | "obsolete" | "draft";
    score: number;
    supports: string[];
  }>;
  supportsCurrentPolicy: boolean;
};
export type ActionClass = "read" | "draft" | "write";
export type AuthorityState = "REJECTED" | "DENIED" | "DEDUPLICATED" | "AWAITING_APPROVAL" | "DRAFTED" | "EXECUTED";
export type AuthorityResult = { state: AuthorityState; reason: string };
export type AgentState = "READY" | "RUNNING" | "BLOCKED" | "CHECKPOINTED" | "COMPLETED" | "BUDGET_EXHAUSTED";
export type AgentTerminal = "BLOCKED" | "COMPLETED" | "BUDGET_EXHAUSTED";
export type AgentLoopResult = {
  terminal: AgentTerminal;
  resumeFrom: number;
  events: Array<{ step: number; state: AgentState; event: string }>;
};
export type CoordinationPattern = "single" | "chain" | "manager";
export type CoordinationResult = {
  metrics: { calls: number; relativeCost: number; latencyMs: number; criticalFailures: number };
  adopted: boolean;
};
export type ReleaseResult = { decision: "BLOCK" | "REWORK" | "CANARY" | "RELEASE"; reasons: string[] };

export type ExperimentContracts = {
  "contract-evaluations": { request: { candidate: string }; response: ContractCheck[] };
  "context-assemblies": { request: { policy: ContextPolicy }; response: ContextResult };
  retrievals: { request: { topK: number; approvedOnly: boolean }; response: RetrievalResult };
  "authority-decisions": {
    request: {
      actionClass: ActionClass;
      schemaValid: boolean;
      authorized: boolean;
      approved: boolean;
      duplicate: boolean;
    };
    response: AuthorityResult;
  };
  "agent-loop-simulations": {
    request: { stepBudget: number; failureAt: number | null };
    response: AgentLoopResult;
  };
  "coordination-evaluations": {
    request: { pattern: CoordinationPattern; independentEvidence: boolean };
    response: CoordinationResult;
  };
  "release-decisions": {
    request: {
      criticalFailures: number;
      dataApproved: boolean;
      ownerNamed: boolean;
      rollbackTested: boolean;
      quality: number;
      latencyP95: number;
      costPerSuccess: number;
    };
    response: ReleaseResult;
  };
};

export type ExperimentResource = keyof ExperimentContracts;
export type ExperimentRequest<Resource extends ExperimentResource> = ExperimentContracts[Resource]["request"];
export type ExperimentResponse<Resource extends ExperimentResource> = ExperimentContracts[Resource]["response"];

export const expenseModels = ["qwen2.5:3b", "qwen2.5:7b", "gemma3:4b", "llama3.1:8b"] as const;

export type ExpenseRequest = {
  caseId: "rail" | "hotel" | "taxi" | "meals";
  model: (typeof expenseModels)[number];
  currentOnly: boolean;
  topK: number;
};

export type ExpenseRun = {
  id: string;
  request: ExpenseRequest;
  question: string;
  amount: number;
  retrievalMs: number;
  evidence: { source: string; text: string; current: boolean; similarity: number }[];
  observations: {
    stage: "no_context" | "single" | "analyst" | "drafter" | "reviewer" | "final";
    proposal: { action: "hold" | "submit"; limit: number | null; source: string; reason: string };
    latencyMs: number;
    inputTokens: number;
    outputTokens: number;
    correct: boolean;
    supported: boolean;
  }[];
  status: "running" | "awaiting_approval" | "submitted" | "declined" | "held";
};
