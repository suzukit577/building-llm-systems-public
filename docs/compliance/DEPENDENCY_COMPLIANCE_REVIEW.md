# Dependency compliance review

[日本語](../ja/compliance/DEPENDENCY_COMPLIANCE_REVIEW.md) · [Documentation](../README.md)

Review date 2026-10-04. Scope covers the runtime reviewed for Building LLM Systems 0.2.0.

This record informs technical, licensing and data handling decisions. Final approval remains with legal, procurement and information management. Check the lockfiles for versions and [quality and verification](../QUALITY.md) for audit results.

## Summary

| Category | Criterion | Assessment | Conditions |
| --- | --- | --- | --- |
| VS Code | Official Microsoft extensions | Meets | Recommend only `ms-python.python` and `ms-python.vscode-pylance`. |
| VS Code | No separate license procurement | Conditional | Use official VS Code for development and testing and accept the applicable terms. |
| VS Code | Vulnerability management available | Meets | Keep automatic updates and signature checks enabled for the editor and extensions. |
| Python packages | No separate license procurement | Meets | Observe open source attribution and redistribution requirements. |
| Python packages | Vulnerability management available | Meets | Maintain `uv.lock`, `pip-audit` and regular updates. |
| npm packages | No separate license procurement | Meets | Observe open source attribution and redistribution requirements. |
| npm packages | Vulnerability management available | Meets | Use exact direct versions, a lockfile and `npm audit`. |
| OpenAI API | No separate license for each model | Conditional | API agreement, billing and internal external-service approval are required. |
| OpenAI API | Inputs excluded from training | Meets | Do not explicitly opt in to data sharing. |
| OpenAI API | Provider logs | May be retained | Ordinary abuse monitoring can retain logs for up to 30 days. ZDR requires separate approval. |
| Ollama and local models | Current runtime | Out of scope | Review the executable and each model separately if reintroduced. |

## VS Code extensions

`.vscode/extensions.json` recommends only the two extensions below. The project uses pinned CLI tools through VS Code tasks in place of non-Microsoft extensions such as Ruff.

| Extension | Microsoft provenance | License evidence | Assessment |
| --- | --- | --- | --- |
| Python `ms-python.python` | The [Marketplace](https://www.marketplace.visualstudio.com/itemdetails?itemName=ms-python.python) identifies Microsoft as publisher. The [package metadata](https://github.com/microsoft/vscode-python/blob/main/package.json) names Microsoft Corporation as author. | Package metadata specifies MIT. Marketplace Terms also apply to Marketplace distribution. | Official. Ordinary development use requires no separate paid license. |
| Pylance `ms-python.vscode-pylance` | Microsoft distributes it through the [Marketplace](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance) as the Python extension’s default language support. | The [Pylance license](https://marketplace.visualstudio.com/items/ms-python.vscode-pylance/license) permits installation and use to develop and test applications with Visual Studio products and services. | Fits this use in official VS Code. Unofficial builds fall outside the licensing assumptions reviewed. |

Applicable terms remain in force even when no additional purchase is needed. Use an organization-approved official distribution of VS Code. Do not redistribute Pylance on its own.

### Vulnerability management

The [VS Code Extension Marketplace guide](https://code.visualstudio.com/docs/configure/extensions/extension-marketplace) describes extension signing, verification during installation and automatic update checks and installation. The review therefore sets these operating conditions.

- Enable automatic updates for VS Code and its extensions.
- Leave signature verification enabled.
- Check the version before re-enabling an extension because disabled extensions do not update automatically.
- Check Workspace Trust before opening a repository.
- Review Microsoft security information and extension releases regularly.

The Python extension’s [Data and telemetry section](https://www.marketplace.visualstudio.com/itemdetails?itemName=ms-python.python) describes usage data transmission and how the extension respects `telemetry.telemetryLevel`. Configure telemetry according to the organization’s VS Code policy.

## Python packages

### Licensing

The reviewed direct dependencies use permissive open source licenses. Ordinary package use generally requires no paid license purchase. Preserve copyright statements, license texts and notices on redistribution.

| Package group | Primary source | License |
| --- | --- | --- |
| FastAPI | [fastapi/LICENSE](https://github.com/fastapi/fastapi/blob/master/LICENSE) | MIT |
| Starlette | [starlette LICENSE](https://github.com/Kludex/starlette/blob/master/LICENSE.md) | BSD-3-Clause |
| Pydantic / settings | [pydantic LICENSE](https://github.com/pydantic/pydantic/blob/main/LICENSE) / [settings LICENSE](https://github.com/pydantic/pydantic-settings/blob/main/LICENSE) | MIT |
| OpenAI Python SDK | [openai-python LICENSE](https://github.com/openai/openai-python/blob/main/LICENSE) | Apache-2.0 |
| Uvicorn | [uvicorn LICENSE](https://github.com/Kludex/uvicorn/blob/master/LICENSE.md) | BSD-3-Clause |
| uv / Ruff | [uv LICENSE](https://github.com/astral-sh/uv/blob/main/LICENSE-APACHE) / [ruff LICENSE](https://github.com/astral-sh/ruff/blob/main/LICENSE) | Dual MIT / Apache-2.0 for uv, MIT for Ruff |
| mypy / pytest | [mypy LICENSE](https://github.com/python/mypy/blob/master/LICENSE) / [pytest LICENSE](https://github.com/pytest-dev/pytest/blob/main/LICENSE) | MIT |
| pip-audit | [pip-audit LICENSE](https://github.com/pypa/pip-audit/blob/main/LICENSE) | Apache-2.0 |

### Vulnerability management

- `uv.lock` pins artifact URLs and hashes.
- Local setup uses `uv sync --locked`.
- `pip-audit` checks runtime and development packages against published vulnerability databases.
- Ruff, mypy and pytest check input contracts, source policies and failure paths.
- Declare directly imported packages as direct dependencies. Avoid relying on transitive installation.

Audits cover only published advisories available at the time. They cannot rule out undisclosed vulnerabilities.

## npm packages

The reviewed packages generally require no additional paid license. Redistribution conditions still apply.

| License | Packages and references |
| --- | --- |
| MIT | [React](https://github.com/facebook/react/blob/main/LICENSE), [React Router](https://github.com/remix-run/react-router/blob/main/LICENSE.md), [Vite](https://github.com/vitejs/vite/blob/main/LICENSE), Vitest and [KaTeX](https://github.com/KaTeX/KaTeX/blob/main/LICENSE) |
| ISC | [Lucide](https://github.com/lucide-icons/lucide/blob/main/LICENSE) |
| Apache-2.0 | [TypeScript](https://github.com/microsoft/TypeScript/blob/main/LICENSE.txt) and [Playwright](https://github.com/microsoft/playwright/blob/main/LICENSE) |
| Dual MIT / Apache-2.0 | [Biome](https://github.com/biomejs/biome) |

`package-lock.json` pins resolved versions and integrity hashes. Install with `npm ci`. Follow the [npm audit documentation](https://docs.npmjs.com/auditing-package-dependencies-for-security-vulnerabilities/) to audit all production and development dependencies when the lockfile changes and before release.

## OpenAI API and SDK

### Library and service

The [official SDK](https://developers.openai.com/api/docs/libraries), `openai`, is an Apache-2.0 open source client library requiring no separate purchase. Model calls use the OpenAI API service. They require an account, credits or billing, applicable service terms and data processing approval.

The project confines the Python SDK to the server and allows `gpt-6-luna` and `gpt-6.1-sol`. The review cited the [model catalog](https://developers.openai.com/api/docs/models) for the first model’s focus on cost-sensitive high-volume workloads and the second’s balance of performance and cost. Chapter comparisons run one to five calls sequentially with `store=False`, `0` retries and a `30`-second timeout.

### Training and provider retention

The review recorded the following conditions from [OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data).

- API data is excluded from model training and improvement unless the customer explicitly opts in to sharing.
- The training data entry for `/v1/responses` is “No.”
- Ordinary abuse monitoring logs may contain prompts and responses and may be kept for up to 30 days.
- Eligible customers can configure Modified Abuse Monitoring or Zero Data Retention (ZDR) after approval.
- `store=false` prevents creation of a stored Responses API response. It does not switch ordinary abuse monitoring to ZDR.
- Without ZDR, supported models may keep a prompt cache as application state. The encrypted cache is local to the GPU and may persist for up to 24 hours.

Under these conditions the service meets the requirement to exclude input from training. Default settings do not meet a requirement for no provider retention at all. Check organization and project sharing and retention settings before use.

### Local retention

Chapter comparisons store inputs, outputs, response status, usage, latency, request IDs and instruction hashes in `data/app.db`. They exclude API keys, Authorization headers, developer instruction text and raw SDK objects. Provider and local retention are independent. `store=False` does not remove SQLite records.

## Historical Ollama vulnerability review

The current runtime includes neither Ollama nor local models. This section preserves an earlier review request and decisions to revisit if they return.

### Reported vulnerabilities

| CVE | Cause | Potential impact |
| --- | --- | --- |
| `CVE-2026-42248` | The Windows updater failed to check the integrity and authenticity of a downloaded executable. | An attacker able to interfere with the update response could supply a malicious executable. |
| `CVE-2026-42249` | An unchecked HTTP response header supplied part of a local path, allowing traversal. | An arbitrary executable could be written to a location such as the startup directory, potentially resulting in persistent code execution. |

The review drew on four sources.

- [CERT Polska’s analysis](https://cert.pl/en/posts/2026/04/CVE-2026-42248/) identified Windows versions `0.12.10` through `0.17.5` as confirmed vulnerable and described the potential for automatic, persistent code execution when the issues are combined.
- [GitHub’s advisory for CVE-2026-42249](https://github.com/advisories/GHSA-7mp6-jmch-f3fh) described an attacker-controlled header passed to `filepath.Join` and the risk of writes outside the staging directory.
- [Ollama PR #16100](https://github.com/ollama/ollama/pull/16100) introduced Windows updater protections and verification tests in merge commit `3d5a011`.
- The [comparison with v0.24.0](https://github.com/ollama/ollama/compare/3d5a011...v0.24.0) shows that `v0.24.0` includes the hardening commit in its ancestry.

### Versions and automatic updates

The review concluded that versions `0.24.0` and later include the hardening commit. These two issues alone therefore did not warrant disabling Windows automatic updates, which could delay subsequent security fixes. The review specified these operating conditions.

- Use a current, organization-approved release at least as recent as `0.24.0`.
- Continue reviewing version lists, release notes and commits.
- Apply security updates promptly through automatic updates or managed distribution.
- Monitor outbound traffic, update sources and endpoint protection. Evaluate future updater vulnerabilities separately.

Meeting the `0.24.0` minimum does not exclude other vulnerabilities in Ollama.

### Local-only operation and logs

The [Ollama FAQ](https://docs.ollama.com/faq) states that Ollama does not see prompts or data from local runs. Cloud models involve external processing. The FAQ also describes `OLLAMA_NO_CLOUD=1` to disable cloud features.

For local-only operation, explicitly configure the following settings in addition to choosing a local model.

```text
OLLAMA_HOST=127.0.0.1:11434
OLLAMA_NO_CLOUD=1
OLLAMA_NOHISTORY=1
OLLAMA_DEBUG=0
OLLAMA_DEBUG_LOG_REQUESTS=0
```

The [environment configuration code](https://github.com/ollama/ollama/blob/main/envconfig/config.go) identifies `OLLAMA_NOHISTORY` as the control for disabling readline history and `OLLAMA_DEBUG_LOG_REQUESTS` as the control for writing inference requests to disk. Local artifacts can still remain. Check GUI chat history, model files, application and operating system logs, terminal history, crash dumps and caller logs separately. Confirm effective settings after startup and verify on the target device that no history file is created.

### Ollama Cloud

Review Ollama Cloud separately from local inference. The [Ollama FAQ](https://docs.ollama.com/faq) states that cloud models process prompts and responses to provide the service without storing, logging or training on their contents. Recheck contracts, account, region, usage metadata and feature changes at the time of use.

### Model licensing

The Ollama executable and downloaded models have separate licenses. For each model, check the model card or registry for scope, commercial use, redistribution, attribution and acceptable use. Even a small 3B model used briefly for learning remains subject to its license.

## Approval checklist

- [x] Confirm only the two official Microsoft extensions are recommended.
- [x] Apply the MIT License to the project itself.
- [ ] Check official VS Code and Pylance terms against organizational requirements.
- [ ] Check open source notices and license conditions.
- [x] Confirm that `pip-audit` and `npm audit` results are acceptable.
- [ ] Approve the OpenAI API agreement, billing and project budget.
- [ ] Confirm there has been no explicit opt-in to OpenAI data sharing.
- [ ] Check standard retention periods or ZDR requirements.
- [ ] Approve fictional-only input and local SQLite retention.
- [ ] If Ollama returns, reassess version, network, logs and model licenses.
