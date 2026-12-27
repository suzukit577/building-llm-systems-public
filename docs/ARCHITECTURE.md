# Architecture

[日本語](ja/ARCHITECTURE.md) · [Documentation](README.md)

## System boundary

Building LLM Systems combines a handbook and a reference implementation for one person running it locally. The browser handles display and interaction. Python runs the decision rules, talks to the model and stores results.

```text
Browser
  -> React + TypeScript
      -> JSON over HTTP
          -> FastAPI + Pydantic
              -> Python domain rules
              -> OpenAI Responses API
              -> Ollama (127.0.0.1:11434)
              -> SQLite
```

During development, Vite runs on `3000` and proxies `/api` to Uvicorn on `8000`. In a local production-style run, FastAPI serves the built single-page application and API on `3000`.

## Responsibilities

| Layer | Responsibilities |
| --- | --- |
| React | Display inputs, experiment conditions, results and execution paths |
| FastAPI | Define HTTP contracts, validate input, resolve dependencies and map errors |
| Domain | Apply contracts, retrieval, permissions, transitions, stopping rules and scoring for fixed cases |
| Services | Sequence local or OpenAI calls and handle travel claim approval |
| Infrastructure | Manage SQLite connections and schema, append and read run records |

The model generates text or proposes an action. The application validates the output, checks authorization and obtains approval before acting. It also manages state, budget and persistence.

## REST API

React and Python communicate through `/api/v1`. Pydantic contracts generate OpenAPI so React, curl and pytest can exercise the same behavior.

| Method | Path | Behavior |
| --- | --- | --- |
| `GET` | `/api/v1/health` | Report process health. |
| `GET` | `/api/v1/runtime-config` | Report API availability, allowed models and run limits. |
| `GET` / `POST` | `/api/v1/runs` | GET returns every saved run from each batch represented among the 20 most recent records. POST makes one to five model calls. On a storage failure, stop and return 500 with the count confirmed saved. |
| `POST` | `/api/v1/expenses` | Choose a fictional claim and model, retrieve policy excerpts and save the initial checkpoint. |
| `GET` | `/api/v1/expenses/{run_id}` | Load a saved run. |
| `POST` | `/api/v1/expenses/{run_id}/steps/{step}` | Run the next call (0–5). Retrying a saved step returns the checkpoint. |
| `POST` | `/api/v1/expenses/{run_id}/decision` | Record approval or rejection and commit an approved mock claim in the same transaction. |
| `POST` | `/api/v1/experiments/*` | Show how the chapter’s rules decide on one input. |
| `GET` | `/api/v1/labs/{chapter_slug}` | Return fixed designs, cases and decision rules. |
| `POST` | `/api/v1/labs/{chapter_slug}/comparisons` | Compare a baseline and candidate on fixed cases. |

Interactive documentation is available at `/api/docs` and OpenAPI JSON at `/api/v1/openapi.json`. Python uses snake_case internally and camelCase on the wire.

## Three paths shared by all chapters

The paths answer different questions. Keep their evidence distinct.

```text
Single-input control experiment
  -> Apply pure Python rules
  -> Show how the decision was reached

Fixed-case comparison
  -> Apply the baseline and candidate to the same cases
  -> Compare passes, critical failures, relative cost and latency

Optional live model run
  -> Call Ollama or the OpenAI Responses API one to five times
  -> Append completion status, output, usage and latency to SQLite
  -> Recompute batch differences and chapter-specific checks from stored values
```

Control experiments and fixed comparisons use only fictional data. They neither call OpenAI nor write to SQLite. Permission, recovery and release comparisons apply each candidate’s Python policy to identical inputs. The collaboration comparison uses assumed case outcomes labeled `declared`. It runs no agents. Costs and latencies in fixed cases are relative units with no direct interpretation as API charges or measured durations.

## Model execution

For OpenAI, the application uses the Python SDK directly. `openai_runner.py` converts a single result to an `ExperimentRun`. `run_workflow.py` sequences one to five calls and controls when results are saved.

- Only the server reads the API key.
- Accept only `127.0.0.1` and `localhost` as `Host` values.
- Accept browser requests that modify state only from an allowed local `Origin`.
- Choose models from an allowlist.
- For OpenAI, the server fixes `store=False`, retries at `0` and timeout at `30` seconds.
- The browser cannot override the 800-token output limit.
- Save each complete or incomplete response as soon as the provider finalizes it. Keep saved records if a subsequent call fails.
- Store `status`, the reason for incompleteness and reasoning token counts separately from the output. Exclude incomplete responses from evaluation of completed samples.
- Missing usage means the observation failed. Never save it as zero tokens.
- In Chapter 2, switch between Text with instructions requesting JSON and provider-enforced JSON Schema. Apply the same contract checks to saved outputs.
- Keep provider error bodies out of the browser and ordinary logs.

LangChain, LangGraph and the OpenAI Agents SDK are absent from the current runtime. If state management or recovery calls for one of them, compare it against direct SDK use on the same task and evaluation conditions before adoption.

## Local inference and travel claims

For chapter runs the server routes models in `runPolicy.localModels` to Ollama. Local chat uses a 120-second socket timeout, no automatic retries and an 800-token output cap. A response ending in `length` is saved as incomplete. The OpenAI key, 30-second timeout and `store=False` apply only to OpenAI calls.

Chapters 4–7 also share a travel claim. `services/ollama.py` validates embeddings, structured responses and usage. `domain/expense.py` ranks policies and checks the submitted amount and source. `services/expense_workflow.py` sequences the calls, checkpoints and approval. `infrastructure/expense_repository.py` checks the previous state before committing. A failed step leaves prior checkpoints available. A model has no permission to issue a payment.

## Data

Chapter comparisons store `ExperimentRun` records in `experiment_runs`. Two [additional tables](maintainers/SQL_STYLE.md) hold expense checkpoints and approved mock claims.

| Saved | Excluded |
| --- | --- |
| Chapter, batch ID, model, response format, input and output | API key and Authorization header |
| Complete or incomplete status, reason for incompleteness | Developer instruction text |
| Input, output and reasoning token counts, latency | Raw SDK response and error body |
| Instruction SHA-256, request ID and run time | Requested repetition count |

Only a hash of the developer instructions is available for comparison. Stored records alone cannot reconstruct the exact call. The **Reset inputs to defaults** control resets the input to current chapter defaults. It cannot replay an earlier call.

## Chapter data

Edit chapter text and experimental prompts in `src/building_llm_systems/content/`. Pydantic checks the number and shape of explanations, analytical frameworks, experiment conditions and implementation references. TypeScript reads the same JSON for the guide and chapter pages.

`/handbook` lists the eight chapters. Each `/chapters/<slug>` page stands on its own, with explanations, experiments and implementation references.

## Lifecycle

The local SQLite file `data/app.db` stays out of Git. Startup validates chapter data and applies forward migrations using `PRAGMA user_version`. A newer or unrecognized schema prevents startup. The application has no login, tenants, remote synchronization or distributed queue because it targets one local user.
