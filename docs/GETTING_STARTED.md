# Setup and startup

[日本語](ja/GETTING_STARTED.md) · [Documentation](README.md)

## Requirements

- Python `3.13.x`
- [uv](https://docs.astral.sh/uv/)
- Node.js 24 or later and npm
- A project-scoped API key only for use with the OpenAI API

The chapters, Python control simulator and fixed comparisons work without a key.

## Running locally

### Prepare the environment once

From a fresh checkout, run

```bash
cp .env.example .env
uv sync --locked --cache-dir .uv-cache
npm ci
```

This creates an untracked configuration file, a Python virtual environment and the Node.js dependencies. Skip the copy if `.env` already exists. Leave `OPENAI_API_KEY` empty for the handbook, simulator and fixed comparisons.

When `uv.lock` or `package-lock.json` changes, rerun the corresponding command.

```bash
uv sync --locked --cache-dir .uv-cache
npm ci
```

### Start the development servers each time

```bash
npm run dev
```

This starts two processes.

| Interface | URL | Process |
| --- | --- | --- |
| Web UI | `http://127.0.0.1:3000` | Vite development server |
| REST API documentation | `http://127.0.0.1:8000/api/docs` | Uvicorn / FastAPI |

Vite proxies `/api` to port `8000`. Both processes bind only to loopback.

Press `Ctrl+C` in the terminal running `npm run dev` to stop. The configuration and installed dependencies remain in place, so `npm run dev` is enough next time.

## Run Ollama locally

Start [Ollama](https://ollama.com/) on `127.0.0.1:11434`. If the desktop app is already serving this address, use that instance. Otherwise run `OLLAMA_NO_CLOUD=1 ollama serve` in another terminal. Pick one chat model for the chapters. The travel experiment also needs `nomic-embed-text-v2-moe` for retrieval. Download all five models only if you plan to repeat the full comparison.

```sh
ollama pull qwen2.5:3b
ollama pull nomic-embed-text-v2-moe
ollama pull qwen2.5:7b
ollama pull gemma3:4b
ollama pull llama3.1:8b
```

Choose an Ollama model under **Model** in any chapter. Use only fictional text. Set **Repetitions** to 1–5 and check the destination above the run button. Chapter 2 offers **Text (no schema)** and **JSON Schema**. The model tags can change, so compare the digests from `ollama list` with the [measurements](QUALITY.md#local-travel-claim-results). Model weights are downloaded separately and remain subject to their respective licenses.

### Travel claims

1. Open [Chapter 4](http://127.0.0.1:3000/chapters/retrieval-evidence#expense). Use **Rail**, **Current policies only** and 2 results. **Search policies** computes embeddings for the question and seven policies, ranks them by cosine similarity after filtering and saves the matches. Including expired policies changes the candidate set.
2. Select **Run next call** to see a decision without policies. **Run remaining calls** adds one answer with the retrieved text and four sequential roles using the same text. Expand any result for its reason, limit, citation, tokens and elapsed time.
3. Reload the same tab. **Load saved run** reads the most recent run ID from session storage and restores the checkpoint from SQLite. A new search replaces that shortcut. Previous runs remain in SQLite. Never start a new search as a retry of an approval.
4. When an eligible claim reaches review, select **Simulate a lost response after approval**, approve the mock claim and select **Retry approval**. The browser discards the first confirmation after commit. Retrying returns the same decision. A hold or decline creates no claim.
5. Repeat with Hotel, Taxi and Dinner. Compare the actions and evidence checks, then change one retrieval setting. If a call fails, check `ollama list` and the server, load the saved run and retry the unfinished step.

The [Ollama chat](https://docs.ollama.com/api/chat) and [embedding](https://docs.ollama.com/api/embed) requests use the local server. The app never switches to a paid service after an error.

To reproduce the [comparison](QUALITY.md#local-travel-claim-results) without the browser, run the commands below in order with Ollama running and all five models installed. For the second pass, reverse the order of the four commands. Each command uses a temporary database, makes four embedding requests and 24 local chat calls, and prints each decision, its two checks, token counts and timings as JSON. It stops before human approval.

```bash
uv run --locked python scripts/compare_local_claims.py --model qwen2.5:3b
uv run --locked python scripts/compare_local_claims.py --model gemma3:4b
uv run --locked python scripts/compare_local_claims.py --model qwen2.5:7b
uv run --locked python scripts/compare_local_claims.py --model llama3.1:8b
```

## Optional OpenAI API access

For chapter-level OpenAI comparisons, set a key in the untracked `.env` file. Only copy the example if you have not created it yet.

```bash
cp .env.example .env
```

```dotenv
OPENAI_API_KEY=<project-scoped key>
```

Never place a real key in `.env.example`. If both the operating system and `.env` define `OPENAI_API_KEY`, the environment takes precedence.

To use a temporary environment variable on macOS or Linux, run

```bash
export OPENAI_API_KEY="<project-scoped key>"
npm run dev
```

In PowerShell, run

```powershell
$env:OPENAI_API_KEY = "<project-scoped key>"
npm run dev
```

Keep keys out of browser bundles, SQLite and application logs. Restrict read access to `.env` to its owner. Before use, check project budget, data sharing and retention against your organization’s rules.

### Run a chapter comparison

On a chapter page, **Compare repeated model calls** sends the displayed developer instruction and fictional input to the same model for each repetition. Choose the model and one to five repetitions. Review the input, instructions and storage scope shown before starting.

FastAPI validates the model allowlist, repetition cap, timeout and output limit. Calls run sequentially. The server saves each provider-finalized complete or incomplete response with its status in `data/app.db`. In Chapter 2, compare Text output requested as JSON by instruction alone with provider-enforced JSON Schema. The application can apply the same contract checks to both after saving.

## Serving the local production build

Build static assets with Vite and serve the UI and API from FastAPI alone.

```bash
npm run build
npm run start
```

| Resource | URL |
| --- | --- |
| UI | `http://127.0.0.1:3000` |
| REST API documentation | `http://127.0.0.1:3000/api/docs` |
| Health check | `http://127.0.0.1:3000/api/v1/health` |

## Local data

| Data | Location | Git |
| --- | --- | --- |
| Chapter comparison inputs, outputs, response status, usage, latency, request IDs and instruction hashes | `data/app.db` | Untracked |

SQLite contains model input and output. Use only fictional data. At the end of the retention period, stop the server and delete `data/app.db` and any remaining `data/app.db-wal` and `data/app.db-shm`.

## Development checks

```bash
npm run check
npm run test:e2e
npm run audit
```

`npm run check` combines Python and web lint, format checks, type checks, unit and policy tests and the production build.

## Troubleshooting

### The OpenAI run button is disabled

FastAPI cannot resolve `OPENAI_API_KEY` from `.env` or the operating system environment. The control simulator and fixed comparisons remain available.

### The interface loads but API requests fail

In development, check that Uvicorn is running on `8000` and Vite on `3000`. For a production-style run, run `npm run build` first.

### uv uses another virtual environment

Run `uv sync --locked --cache-dir .uv-cache` at the repository root. The virtual environment path is `.venv` and the project name is `building-llm-systems`.

## Reruns and recovery

See [storage, reruns and recovery](maintainers/DATA_ENGINEERING_PRACTICE.md) for updates to stored results, reruns after partial failure and checks for completion.
