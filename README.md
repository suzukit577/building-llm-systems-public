# Building LLM Systems

[日本語](docs/ja/README.md) · [Run the examples](#quick-start) · [Chapters](#eight-design-questions) · [Documentation](docs/README.md)

A rail ticket costs ¥9,000. The travel policy allows up to ¥9,000. Qwen 2.5 7B finds the right policy, quotes the right limit and still says to hold the claim. Where did the decision go wrong?

The eight chapters follow a decision from the first model response to a human review. Use fixed examples without a model, run a local model through Ollama, or compare calls to the OpenAI API. The handbook opens in English. Select **日本語** to switch the chapters and controls to Japanese without resetting the experiment. The [Japanese edition](docs/ja/CHAPTERS.md) includes all eight chapters.

![A rail claim with retrieved policies, one call, four roles and human approval](docs/assets/expense-experiment.png)

Qwen 2.5 3B, shown here, accepted the same ticket. [Compare both Qwen sizes, Gemma and Llama on all four claims](docs/QUALITY.md#local-travel-claim-results).

## Quick start

Install Python 3.13, [uv](https://docs.astral.sh/uv/), Node.js 24 or later and npm. From the repository root, run the setup commands once. Copy the example configuration only if you do not already have a local `.env` file.

```bash
cp .env.example .env
uv sync --locked --cache-dir .uv-cache
npm ci
```

Leave `OPENAI_API_KEY` empty for the built-in experiments. Start the development servers with `npm run dev`, then open the [handbook](http://127.0.0.1:3000/handbook), the [home page](http://127.0.0.1:3000) or the [API documentation](http://127.0.0.1:8000/api/docs).

### Compare two checks without a model call

1. Open [Chapter 2, Contracts and evaluation](http://127.0.0.1:3000/chapters/contracts-evaluation).
2. Under **Candidate**, choose **Check evidence**.
3. Select **Compare fixed cases**. Inspect the baseline and candidate decisions on six inputs. Which answers pass the format check even though their claims lack supporting evidence?

The decisions come from fixed rules. They describe what happens on those six cases only. Each chapter links to the implementation and its tests.

### Try a local model

Start [Ollama](https://ollama.com/) and run `ollama pull qwen2.5:3b`. In any chapter, choose **qwen2.5:3b · Ollama** under **Model**. No API key is required. The local runner never retries a failed call through OpenAI.

For the [travel claim experiment](http://127.0.0.1:3000/chapters/retrieval-evidence#expense), also run `ollama pull nomic-embed-text-v2-moe`. Select **Search policies**, then **Run next call**. Reload the page, select **Load saved run** and run the remaining calls. A valid proposal still requires your approval. The application can write one mock claim per run to SQLite. It makes no payment.

On [four fictional claims](docs/QUALITY.md#local-travel-claim-results), Llama 3.1 8B changed the rail decision from hold to submit when four roles reviewed the same evidence. Its score rose from two to three correct actions. Gemma 3 4B passed every evidence check with four roles and still held an eligible hotel claim. [Reproduce the comparison](docs/GETTING_STARTED.md#run-ollama-locally) to see why the evidence and action scores differ.

### Optional paid runs

For OpenAI calls, supply a project key in the local `.env` file or the server environment. The environment takes precedence. Never put a key in `.env.example`. Choose a model, inspect the fictional input and developer instructions, then select one to five repetitions. Each request sends those materials to the OpenAI API and incurs charges. Compare status, output, usage and latency across runs.

The server stores inputs and responses in `data/app.db` on your computer. Use fictional inputs without personal or confidential information. See [local data handling](docs/GETTING_STARTED.md#local-data) and [security](docs/SECURITY.md).

To serve the built UI and API from one local process, run `npm run build` followed by `npm run start`. The [API documentation](http://127.0.0.1:3000/api/docs) then shares port 3000 with the UI.

## Eight design questions

| Chapter | Topic | Question |
| --- | --- | --- |
| 1 | Sampling and uncertainty | How do you test a system whose answers vary on identical inputs? |
| 2 | Contracts and evaluation | When is a well-formed response acceptable? |
| 3 | Context, memory and state | Who stores the history and constructs the next input? |
| 4 | Retrieval and evidence | Which claims does a passage support? |
| 5 | Tools and side effects | Whose authority permits an external action? |
| 6 | Agent loops | What budget and stopping rules govern another iteration? |
| 7 | Collaboration and handoffs | Does dividing the work add independent evidence or reduce errors? |
| 8 | Operations and human judgment | Who can release or stop the system, and what evidence do they need? |

Start with any chapter or follow the [suggested sequence](docs/CURRICULUM.md#suggested-reading-order). Each experiment identifies the conditions held fixed, the observations and the limits of the comparison. The [maintenance notes](docs/maintainers/PROJECT_HANDOFF.md#next-steps-and-completion-criteria) describe planned evaluations.

## How the application handles a request

React and TypeScript render the guide and collect choices. The browser calls the FastAPI server through `/api/v1`. Python and Pydantic validate requests, enforce permissions, limit model selection and output, and control retries. A model response by itself cannot authorize a tool call or establish a fact. The server records runs in SQLite using write-ahead logging.

The UI uses Vite, React Router and KaTeX. The backend runs under Uvicorn and uses the local Ollama HTTP API or the OpenAI Python SDK for optional model calls. See the [architecture](docs/ARCHITECTURE.md) and [design decisions](docs/ENGINEERING_DECISIONS.md).

## Verification

- `npm run check` runs Python and TypeScript linting, type checks, unit tests, documentation checks and the Vite build.
- `npm run test:e2e` exercises the desktop and mobile layouts in Playwright.
- `npm run audit` checks locked dependencies for known vulnerabilities. CI also scans tracked files and Git history with Gitleaks.

The fixed cases cannot establish performance on unfamiliar inputs, real operational data or future model versions. The [quality report](docs/QUALITY.md) describes the checks and their limits.

## Data and license

All teaching examples and fixed inputs are fictional. No external dataset is required. Local model inputs and responses are excluded from the distribution. The [MIT License](LICENSE) covers original work. Third-party trademarks, quotations and [dependencies](docs/compliance/DEPENDENCIES.md) remain subject to their respective terms.
