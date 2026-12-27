# Security and data boundaries

[日本語](ja/SECURITY.md) · [Documentation](README.md)

## Scope

Building LLM Systems runs locally for one user. Internet-facing multi-user deployment would need separate designs for authentication, authorization, rate limits, remote storage, CSRF protection and abuse prevention.

## Trust boundaries

```text
Browser
  -> Local FastAPI REST API
      -> OpenAI API
      -> Ollama (127.0.0.1:11434)
      -> Local SQLite
```

- The browser cannot access the API key, provider client or raw Authorization header.
- FastAPI restricts `Host` to `127.0.0.1` and `localhost` to reject other hosts reached through DNS rebinding.
- For unsafe browser methods, restrict `Origin` to local URLs. Local CLI clients that omit `Origin` are allowed.
- Pydantic validates all requests on the server and limits models to an allowlist.
- OpenAI requests use `store=False`, `0` automatic retries, a `30`-second timeout and an 800-token output cap.
- SQLite saves the input, output, status, usage, latency, request ID and developer instruction SHA-256 for provider-finalized complete and incomplete responses. It excludes API keys, Authorization headers, developer instruction text and provider error bodies.
- Tool experiments model proposal, validation, authorization, approval and execution as separate states.
- The `/api/v1/labs` suite uses only registered candidates and fictional fixed cases. It neither sends data externally nor writes to SQLite.
- `/api/v1/runs` permits one to five calls per request. Immediately before the live run button, the UI shows where it sends inputs and instructions, the call count, API charges, local storage scope and prohibited inputs. This applies only to live runs.
- Run repetitions sequentially. Save each response as soon as the provider marks it complete or incomplete. Later failures leave saved records intact.
- Never return provider error bodies to the browser or ordinary logs.

## Browser controls

FastAPI adds the following headers and policies to the UI and API.

- `Content-Security-Policy` allows only same-origin scripts, styles and connections on ordinary pages.
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: no-referrer`
- Permissions Policy disables the camera, microphone and geolocation.

Only extensionless browser routes receive the SPA fallback. A missing file must not be hidden behind an HTML 200 response.

FastAPI’s default Swagger UI at `/api/docs` has a dedicated CSP allowing scripts and styles from jsDelivr and an inline initialization script. This exception does not extend to ordinary pages or API responses.

## Data policy

- Enter only fictional data. Exclude personal information, customer data, secrets and unpublished business data.
- Users manage `data/app.db` locally, including model inputs and outputs, response status, usage, latency, request IDs and instruction hashes.
- Keep model inputs, request IDs and secrets out of screenshots, issues and commits.
- Exclude `data/app.db`, `.env` and local caches from Git.

The [dependency compliance review](compliance/DEPENDENCY_COMPLIANCE_REVIEW.md) records the sources and assessment for provider retention. Under the conditions reviewed, OpenAI API data is excluded from training unless the user explicitly opts in to data sharing. Ordinary abuse monitoring logs may be kept for up to 30 days. `store=False` prevents creation of a stored Responses API response. It neither enables Zero Data Retention nor disables abuse monitoring logs or prompt caching.

## Local retention

`ExperimentRun` includes model input and output. There is currently no deletion interface. At the end of the retention period, stop the server and remove

- `data/app.db` and its `-wal` and `-shm` files
- separately saved artifacts such as screenshots.

## Dependency controls

- Pin Python packages in `uv.lock` and npm dependencies in `package-lock.json`.
- Install Python runtime packages with `uv sync --locked` and web packages with `npm ci`.
- `.github/dependabot.yml` checks uv, npm and GitHub Actions updates weekly.
- `npm run audit` checks all locked npm dependencies and every uv dependency group, excluding the local project itself.
- `.github/workflows/security.yml` audits dependencies and scans Git history and tracked files with Gitleaks on pull requests, pushes to `main`, weekly schedules and manual runs.
- Run Ruff, mypy, Biome, TypeScript, pytest, Vitest and Playwright after behavior changes.

Audits query PyPI and npm advisories online. CI receives no secrets or write permissions and performs no automatic fixes or lock updates. Dependency audits see published known vulnerabilities. Secret scanning detects values matched by its rules. A clean result cannot exclude unknown issues.

## Reporting vulnerabilities

Only the latest commit on `main` is supported. Use [GitHub private vulnerability reporting](https://github.com/suzukit577/building-llm-systems-public/security/advisories/new), enabled at publication, and keep details out of public issues. Include impact, conditions to reproduce, affected version or commit and any known workaround. Exclude credentials, personal information and third-party secrets.

Private reporting is available for public repositories. Enable it when making the repository public and check that the reporting form works. Publication remains incomplete until this is verified.

## Public repository checks

Before publication, scan the current tree and Git history for secrets. Check generated PNGs, SQLite and test traces for secrets and local paths as well.

Enable Dependabot alerts, Dependabot security updates, secret scanning, push protection and private vulnerability reporting at publication. Open the Security page and the private reporting URL to verify the configuration.

## Local Ollama boundary

Python connects directly to `127.0.0.1:11434`. The browser cannot supply a URL. Chapter runs send the developer instructions and input to the selected local model. Travel claims use only fixed fictional examples. Each role treats earlier outputs as untrusted suggestions. No failure triggers a call to OpenAI. Check your own Ollama service, logs and model downloads separately.

SQLite retains the travel proposals and evidence. Browser `sessionStorage` holds the last expense run ID. Closing the tab leaves the database intact. The same local retention and deletion procedure covers both kinds of run.
