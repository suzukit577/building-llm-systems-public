# Dependency inventory

[日本語](../ja/compliance/DEPENDENCIES.md) · [Documentation](../README.md)

Review date 2026-10-09

The tables record versions resolved on the review date. Check `pyproject.toml` and `package.json` for the declared Python and web dependency constraints and `uv.lock` and `package-lock.json` for resolved versions.

## Python runtime

| Package or runtime | Locked version | License | Use |
| --- | ---: | --- | --- |
| Python | `3.13.x` | PSF License | Runtime and standard `sqlite3` module |
| `fastapi` | `0.142.2` | MIT | REST API and OpenAPI |
| `starlette` | `1.7.0` | BSD-3-Clause | Middleware and static SPA delivery |
| `pydantic` | `2.13.5` | MIT | Request, response and chapter contracts |
| `pydantic-settings` | `2.15.0` | MIT | Settings from `.env` and operating system environment variables |
| `openai` | `3.24.0` | Apache-2.0 | Responses API client |
| `uvicorn[standard]` | `0.54.0` | BSD-3-Clause | ASGI server |

## Python development

| Package | Locked version | License | Use |
| --- | ---: | --- | --- |
| `ruff` | `0.16.10` | MIT | Formatting, linting and import order |
| `mypy` | `2.4.0` | MIT | Strict type checking |
| `pytest` | `9.1.1` | MIT | Unit, API and policy tests |
| `pytest-cov` | `7.1.0` | MIT | Coverage integration |
| `httpx` | `0.28.1` | BSD-3-Clause | FastAPI test client transport |
| `pip-audit` | `2.10.1` | Apache-2.0 | Known Python vulnerability checks |

`uv 0.11.8` manages environments and lockfiles.

## Web runtime

| Package | Exact version | License | Use |
| --- | ---: | --- | --- |
| `react` / `react-dom` | `19.3.0` | MIT | Interactive learning interface |
| `react-router-dom` | `7.18.4` | MIT | Client-side routing |
| `lucide-react` | `1.51.0` | ISC | Interface icons |
| `katex` | `0.19.0` | MIT | TeX rendering to HTML and MathML |

Vite bundles the web runtime packages. Python serves the production-style build.

## Web development

| Package | Exact version | License | Use |
| --- | ---: | --- | --- |
| `vite` | `8.3.2` | MIT | Frontend build and development server |
| `@vitejs/plugin-react` | `6.1.1` | MIT | React transforms |
| `typescript` | `6.0.3` | Apache-2.0 | Strict type checking |
| `@biomejs/biome` | `2.5.15` | MIT / Apache-2.0 | Formatting, linting and import order |
| `vitest` / `@vitest/coverage-v8` | `5.0.3` | MIT | Chapter, documentation and policy tests |
| `@playwright/test` | `1.63.0` | Apache-2.0 | Desktop and mobile browser tests |
| `concurrently` | `10.0.6` | MIT | Local API and UI process lifecycle |
| `@types/node` | `26.6.4` | MIT | Node.js type definitions |
| `@types/react` / `@types/react-dom` | `19.3.0` | MIT | React type definitions |

## Supporting tools and services

- The recommended VS Code extensions are Microsoft Python `ms-python.python` and Pylance `ms-python.vscode-pylance`.
- OpenAI API use requires an API account, billing, service terms and organizational approval separately from the SDK license.
- SQLite access uses Python’s standard `sqlite3` module without an external package.
- Current runtime and development dependencies and model downloads exclude Ollama.

## Audit evidence

Check [quality and verification](../QUALITY.md) for final results. The [dependency compliance review](DEPENDENCY_COMPLIANCE_REVIEW.md) records sources and assessments for licenses, VS Code, OpenAI data controls and Ollama vulnerabilities.
