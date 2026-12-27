# Project handoff

[日本語](../ja/maintainers/PROJECT_HANDOFF.md) · [Documentation](../README.md)

Updated 2026-11-15

## Current objective

Building LLM Systems is a technical guide and reference implementation for identifying responsibilities that should stay outside a language model and implementing them through validation, permissions, state, evaluation and stopping conditions.

The guide uses fictional data to connect assumptions, observations, failures and limitations to code. It makes no claim that one approach is uniquely correct.

## Current design

- `/handbook` indexes eight design problems. `/chapters/<slug>` brings together explanations, experiments and reference implementations.
- Python owns decision rules, REST, OpenAI and Ollama integration and SQLite. React and TypeScript display inputs, experiment conditions and results.
- Development uses Vite and Uvicorn. Local production-style runs use one FastAPI process.
- Chapter text, single-input controls and fixed comparisons require no API key.
- With a key, chapter comparisons can make one to five sequential model calls.
- Model runs record the batch, response format and completion status. Summaries and Chapter 2 contract checks are recomputed from stored values.
- Fixed comparisons distinguish observed simulation results from assumed `declared` outcomes in the UI.

The cross-chapter asynchronous evaluation job, dedicated statistics, SQLite tables and standalone evaluation screen were removed. There is no additional deployment path.

## Where to find and update information

| Topic | Location |
| --- | --- |
| Entry point | `README.md` |
| Chapter text and implementation exercises | `src/building_llm_systems/content/chapters.json` |
| Chapter model inputs | `src/building_llm_systems/content/experiment_prompts.json` |
| Fixed cases and rules | `src/building_llm_systems/domain/labs/` |
| REST contract | FastAPI models and routers and `/api/v1/openapi.json` |
| Runtime boundaries | `docs/ARCHITECTURE.md` |
| Curriculum | `docs/CURRICULUM.md` |
| Engineering decisions | `docs/ENGINEERING_DECISIONS.md` |
| Security boundaries | `docs/SECURITY.md` |
| Latest verification | `docs/QUALITY.md` |
| Dependencies | `pyproject.toml`, `uv.lock`, `package.json` and `package-lock.json` |

The handbook and chapter pages share the same text. Pydantic validates `chapters.json` and React reads the same data.

## Runtime and data

- Python `3.13.x`, uv and Node.js `24.x`
- Vite on `3000` and Uvicorn on `8000` in development
- FastAPI on `3000` in local production-style runs
- SQLite at `data/app.db`, outside Git
- OpenAI with `store=False`, `0` retries, a `30`-second timeout and an 800-token output limit
- Allowed OpenAI models `gpt-6-luna` and `gpt-6.1-sol`
- Local chat models `qwen2.5:3b`, `qwen2.5:7b`, `gemma3:4b` and `llama3.1:8b`, with `nomic-embed-text-v2-moe:latest` for travel policy retrieval
- Allowed Host values `127.0.0.1` and `localhost` only
- Browser writes from local `Origin` values only

SQLite saves complete and incomplete `ExperimentRun` records finalized by the provider. They contain batch, response format, input, output, status, usage, latency, request ID and developer instruction SHA-256. Exclude API keys, Authorization headers, developer instruction text, raw SDK responses and provider error bodies.

## Module boundaries

| Module | Responsibility |
| --- | --- |
| `api` | HTTP contracts, request validation and error mapping |
| `domain` | Decision rules and fixed cases independent of the model |
| `services` | Chapter runs on OpenAI or Ollama, travel claim steps and approval |
| `infrastructure` | SQLite connections, schema and run records |
| `models` | Pydantic wire and storage contracts |
| `frontend/src` | Routes, API client and page structure |
| `components` | Reusable chapter views and experimental controls |

Line count alone cannot justify a split. Reconsider structure only when domain concepts, external integrations, persistence, state lifecycles, security or test boundaries become mixed. Chapter cases live in `domain/labs/foundations.py` and `controls.py`. Shared aggregation lives in `common.py`. `catalog.py` locates and compares experiments by chapter.

## Verification

For routine changes, run

```bash
npm run check
git diff --check
```

For UI changes, also run

```bash
npm run test:e2e
```

For dependency or security boundary changes, also run

```bash
npm audit
uv run --cache-dir .uv-cache pip-audit
```

Record results and unverified items in [quality and verification](../QUALITY.md).

## Next steps and completion criteria

On 2026-11-15, the project retained its central theme and established a [reading order](../CURRICULUM.md#suggested-reading-order). Chapter text revisions and additional live model evaluations remain pending.

| Work | Dependencies | Status | Completion criteria |
| --- | --- | --- | --- |
| B1. Map claims to evidence | Existing eight chapters, fixed cases, reference implementation and quality record | Completed 2026-11-15. Cross-checked theses, experiment plans and implementations in all eight chapters. Ran all 18 candidates. Recorded the [mapping and limitations](../QUALITY.md#chapter-claims-and-evidence). | Readers can trace each claim to a computed rule, assumed result or live observation. |
| B2. Check baseline and candidate failure conditions | B1, shared cases and decision rules per chapter | Fixed comparisons exist. A full review across chapters is pending. | Distinguish critical failures, overrejection, cost and latency. Identify unmeasured items and limits on unfamiliar inputs. |
| B3. Check chapter transitions in the text | B1 and B2 | Eight English chapters and a separate Japanese edition. | Explain what each chapter resolves and what it leaves for later decisions. Edit `chapters.json` as needed and update content tests and rendering. |
| B4. Identify questions needing live observations | B1–B3, fixed conditions and transfer scope | Completed [two passes with four local models](../QUALITY.md#local-travel-claim-results) on Ollama 0.40.26. The default and OpenAI path are unchanged. | Record whether observations are needed and why any were omitted. For live runs, distinguish a few repetitions from population performance and record conditions and limits in the quality record. |

The main guide is complete when readers can choose a design based on observed failures, the scope of the rules and remaining unknowns. A candidate need not outperform the baseline in every case. Track status and results here and in the [quality record](../QUALITY.md) without another ledger.

## Human decisions before publication

- Keep the existing private Git history private. Create a single initial public commit from the current tree.
- Use publishable author information such as a GitHub noreply address.
- Have a person check provenance and redistribution conditions for PDFs in earlier history.
- Scan the public history for secrets.
- At publication, enable Dependabot alerts, secret scanning, push protection and private vulnerability reporting.
- Change visibility in a separate operation after visual approval of the current interface and public history.

Do not initialize public history or change visibility as part of an ordinary implementation change.

## Data handling work on 2026-11-22

The [procedure](DATA_ENGINEERING_PRACTICE.md) and existing transaction tests were updated. The [quality record](../QUALITY.md) contains results. This work excluded live API verification, recovery of real data, confirmation of the user’s understanding, independent review, commit and push.

## Local expense exercise

All eight chapters offer a choice of Ollama and OpenAI. See the [local measurements](../QUALITY.md#local-travel-claim-results) for retrieval, evidence checks, recovery and approval retries. The exercise uses fictional policies and makes no payment.
