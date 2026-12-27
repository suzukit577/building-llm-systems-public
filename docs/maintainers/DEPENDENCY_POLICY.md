# Dependency policy

[日本語](../ja/maintainers/DEPENDENCY_POLICY.md) · [Documentation](../README.md)

## Where versions are specified

| Ecosystem | Declared in | Resolved by |
| --- | --- | --- |
| Python | `pyproject.toml` | `uv.lock` |
| Web | `package.json` | `package-lock.json` |
| Runtime versions | `.python-version`, `.nvmrc` | CI setup |

Install Python dependencies with `uv sync --locked` and web dependencies with `npm ci`. Do not edit a lockfile by hand in isolation.

## Adding a dependency

First check whether the standard library or an existing dependency can do the job. When adding a package, record

- the implementation need and where the standard library falls short
- license and redistribution conditions
- maintenance activity and release frequency
- published vulnerabilities and update mechanisms
- transitive dependencies, native builds and installation scripts
- effects on network traffic, telemetry, secrets and data retention
- a path for removal or replacement.

Declare packages imported directly in source as direct dependencies. Never rely on their incidental presence through another package.

## Current responsibilities

| Packages | Responsibility |
| --- | --- |
| FastAPI / Starlette | HTTP, OpenAPI, middleware and static files |
| Pydantic / pydantic-settings | Wire contracts and environment configuration |
| OpenAI Python SDK | Responses API integration |
| Python `sqlite3` | Persistence without an ORM |
| React / React Router | Rendering and browser routes |
| Lucide React | Icons |
| Vite | Frontend builds and the development proxy |
| Ruff / mypy / pytest | Python quality checks |
| Biome / TypeScript / Vitest / Playwright | Web quality checks |

Avoid parallel libraries for the same responsibility.

## OpenAI boundary

- Use the official `openai` Python package for direct requests.
- Maintain the model allowlist on the server.
- Read the API key only from an untracked `.env` or the server’s operating system environment.
- Specify `store=False` on Responses API requests.
- Set SDK retries to `0`. Application policy determines whether to retry the entire operation.
- Compare LangChain, LangGraph or the Agents SDK with the baseline before adding any of them to the shared runtime.

## Version policy

`pyproject.toml` records compatible ranges and `uv.lock` records resolved versions. Save exact versions of direct dependencies in `package.json`.

Update one ecosystem at a time. Review API migrations, lockfile differences, vulnerability information and test results. Treat major upgrades as behavior changes.

[Dependabot](../../.github/dependabot.yml) groups routine React and React DOM updates. Align the two versions and verify them together. For other packages, group minor and patch updates by uv, npm and GitHub Actions. Review major upgrades individually. This grouping excludes security updates.

## Verification

```bash
uv sync --locked --cache-dir .uv-cache
npm ci
npm run check
npm run test:e2e
npm run audit
```

`npm run audit` checks all locked npm dependencies and all groups exported from `uv.lock`. The Python audit excludes the local project itself because it is unpublished. The security workflow runs the same command on pull requests, pushes to `main`, a weekly schedule and manual runs.

Zero findings reflects only known advisories on the audit date. If there is no fix, assess reachability, input paths, permissions and alternatives. Record mitigations and a deadline in the compliance review. For any exception, record the vulnerability ID, justification, mitigation and expiry date. Do not add indefinite exclusions to audit commands.
