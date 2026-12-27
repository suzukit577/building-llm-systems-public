# Engineering decisions

[日本語](ja/ENGINEERING_DECISIONS.md) · [Documentation](README.md)

These decisions explain the current implementation, its costs and when to revisit it.

## Keep validation and control in the application

The handbook examines how an application owns validation, permissions, state, evaluation and stopping conditions. Model output alone cannot establish facts, compliance with a contract, supporting evidence, authority to act or durable state. Each chapter connects its explanation, experiment and code to one decision so readers can identify which layer guarantees what.

Claims are limited to fictional data and a local single-user environment. No approach is presented as uniquely correct or guaranteed in production. General chat services, model rankings, exhaustive framework coverage and operating a production service are outside the project’s scope.

## Group the guide by chapter

Use `/handbook` as the entry point to eight chapters. Put the explanation, experiments and reference implementation together at `/chapters/<slug>`. Duplicating the text across a continuous guide and separate pages would lengthen the guide and separate reading from interaction. Each chapter poses a self-contained design problem.

Show the main theory, concrete examples and failures by default. Let readers expand equations, philosophical analysis, terminology and implementation exercises as needed.

## Keep experiments small and local to each chapter

Each chapter provides a single-input experiment, fixed comparisons and optional repeated model runs. A dedicated cross-chapter system would need asynchronous jobs, statistics, storage and its own interface. That would exceed the needs of a handbook. Chapter-level experiments already connect decisions to observations.

Revisit this choice if evaluation data sampled from real usage, multiple models, long-running jobs or resumable evaluations become concrete requirements.

## Use Python for runtime behavior

Python 3.13 implements domain rules, REST, model integration and persistence. React and TypeScript handle presentation. This lets readers follow Pydantic contracts, evaluation, transitions and SQLite in one language, including responsibilities outside model calls.

The UI still requires a Node.js build environment. The project must maintain the wire contract between Python and TypeScript.

## Separate the UI and Python through REST

The browser uses `/api/v1` and OpenAPI defines the machine-readable contract. This keeps decision rules, the SDK and SQLite outside the UI. curl, pytest and Playwright can verify the same behavior.

Reconsider handwritten types if the number of public clients grows enough to make generated clients or schema compatibility checks simpler.

## Use the OpenAI SDK directly as the baseline

Call the Responses API through the official Python SDK. Readers can trace requests, retention settings, retries, timeouts, usage and latency in code. This reduces the risk of mistaking a framework default for model behavior.

LangChain, LangGraph and the OpenAI Agents SDK remain options. Add one if it improves state ownership or recovery under the same task, model, budget and evaluation cases.

## Separate fixed cases from live observations

Use pure Python rules over fictional fixed cases to verify what the application guarantees. Use repeated Ollama or OpenAI calls to observe variation. Fixed cases are reproducible but cannot represent the stochastic behavior of a live model. OpenAI calls incur charges. Outputs can vary on either path. Keep the two kinds of evidence separate.

For permissions, recovery and release, apply typed policies to identical cases and compute the outcomes. The fixed collaboration comparison uses assumed results labeled `declared`. The separate Ollama exercise runs four roles in sequence. Cost and latency are comparison units without measured values.

## Store observations and mock claims in local SQLite

Append provider-finalized complete and incomplete responses as `ExperimentRun` records. The application has no login, remote database or telemetry. This lets readers examine local and provider retention separately, preserve truncated responses and distinguish later call failures from completed samples.

The design excludes multiple users, remote synchronization and public hosting. Only the hash of developer instructions is stored, so records cannot fully reconstruct a call. Evaluation values are recomputed under the current contract. Changing a contract can therefore change how old runs appear.

## Share chapter data through JSON

Python and React read the same Pydantic-validated JSON. This keeps the handbook, chapter pages and API descriptions aligned.

JSON lacks comments and long prose diffs are hard to read. Document the reasons for the structure in the documentation standard and content tests.

## Serve the local production build from one Python process

Vite builds the frontend. FastAPI then serves both the SPA and API. This reduces the processes, ports and secret boundaries a user must manage and eliminates the Node.js process while serving.

CDN-scale delivery and independent frontend deployment are outside scope.

## Keep evidence checks separate from approval

The travel experiment uses the same retrieved policies for one call and four sequential roles. A model can cite a limit correctly and still misclassify a claim. The application rechecks the current policy, amount and final proposal, then requires a human decision. Keeping the checkpoint and mock claim in one SQLite transaction makes it safe to retry approval for the same run if the confirmation is lost.
