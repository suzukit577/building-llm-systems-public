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

## Optional OpenAI API access

For chapter-level live comparisons, set a key in the untracked `.env` file. Only copy the example if you have not created it yet.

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

On a chapter page, **LLMの比較実行** sends the displayed developer instruction and fictional input to the same model for each repetition. Choose the model and one to five repetitions. Review the input, instructions and storage scope shown before starting.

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

### The run button is disabled

FastAPI cannot resolve `OPENAI_API_KEY` from `.env` or the operating system environment. The control simulator and fixed comparisons remain available.

### The interface loads but API requests fail

In development, check that Uvicorn is running on `8000` and Vite on `3000`. For a production-style run, run `npm run build` first.

### uv uses another virtual environment

Run `uv sync --locked --cache-dir .uv-cache` at the repository root. The virtual environment path is `.venv` and the project name is `building-llm-systems`.

## Reruns and recovery

See [storage, reruns and recovery](maintainers/DATA_ENGINEERING_PRACTICE.md) for updates to stored results, reruns after partial failure and checks for completion.
