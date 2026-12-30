# Code review policy

[日本語](docs/ja/maintainers/REVIEW.md)

Review Building LLM Systems independently. Compare requirements with application contracts, model boundaries, SQLite, the browser interface, documentation and publication conditions. Leave project files unchanged during review.

## Inputs

Collect requirements and acceptance criteria, the base and head or the target diff, relevant architecture, security, curriculum and API contracts, completed tests and evaluations, and unverified areas.

## Review dimensions

1. Check expected behavior, failures and completion criteria.
2. Trace ownership and dependency direction across browser, API, services, domain, providers and persistence.
3. Check application control of prompts, context, structured output, nondeterminism, tool permissions, retries, timeouts, termination and budget.
4. Identify state ownership, append and update rules, transactions, concurrent access, recovery and retention.
5. Compare versioned REST contracts with OpenAPI, Pydantic, TypeScript and error mapping.
6. Follow the [SQL conventions](docs/maintainers/SQL_STYLE.md) for binding, schema, transactions, timestamps, `NULL` and sensitive data.
7. Check API keys, provider errors, prompt injection, local records, browser exposure, logs and generated files.
8. Separate deterministic invariants from model-dependent observations. Check evaluation cases, rejection criteria and run conditions.
9. Cover expected results, boundary values, failures, provider failures, database behavior, frontend contracts and regressions.
10. Compare the README, teaching materials, architecture, security, quality and generated PDFs with implementation behavior.
11. Apply the [abstraction criteria](AGENTS.md#abstraction-criteria). Check who owns domain rules, integrations, persistence, workflows and state lifecycles. Look for repeated knowledge or mappings. Verify typed states and request–response relationships, partial failures and the order of effects.
12. Check each abstraction for a policy, invariant, transformation, failure contract or independent test boundary. Challenge forwarding layers, single-use factories, speculative interfaces, extra dependencies or fallbacks and unrelated refactors.

## Publication readiness

Apply this section to publication, releases and additions of external data, models, images, documents or generated files.

- Inventory code, curriculum data, SQLite files, model input and output, images, PDFs, dependencies and agent settings by asset.
- Verify authors or providers, URLs, versions, acquisition or generation, licenses, terms, attribution and redistribution rights. Leave unresolved assets unapproved.
- Confirm that examples are fictional and exclude keys, SQLite contents, logs, request IDs and local paths.
- Inspect the current tree, history, tags, releases and Git LFS for material that cannot be published.
- Check the three agent guides and shared permissions for secrets, personal paths, private endpoints and excessive access.

## Findings

Report ID, severity (`BLOCKER`, `MAJOR` or `MINOR`), file and line, category, problem, failure scenario, evidence, proposed direction and confidence. Summarize the overall assessment, requirements and tests checked, unverified areas and remaining uncertainty. Prioritize user impact, safety, maintenance and publication eligibility over preferences.

## Review artifact

Claude Code saves each completed review to `.ai/reviews/current.md` even when it finds no defects. Complete the independent analysis using repository evidence, requirements, the Git diff and test results before reading prior artifacts.

Move any previous report to `.ai/reviews/archive/<YYYY-MM-DD-HHMM>.md` without relying on its contents. Record the review time, base and head or diff, requirements, documents and tests checked, summary, findings, gaps and residual uncertainty. Mark each finding `Codex validation: UNREVIEWED`.

Keep these temporary files local and untracked. Exclude credentials, personal absolute paths, private data and unnecessary source listings. Codex appends `VALID`, `PARTIALLY_VALID` or `INVALID`, evidence, response, verification and resolution commit. Record lasting decisions in architecture documents, decision records, specifications or tests.

## Verification

```sh
npm run check
git diff --check
```

Add `npm run test:e2e` for UI changes and relevant audits and runtime checks for changes to dependencies or security. Codex verifies each finding and limits fixes to confirmed problems.

## Readability and accuracy

Follow [the editing guidelines](AGENTS.md#readability-and-japanese-prose) within existing scope and severity criteria. Explain how misleading names, comments or test descriptions can cause errors using the call path and specification. Separate uncertainties and style suggestions from findings.

Compare claims, conditions, negation, quantities, certainty, permissions, obligations, guarantees and tense with the original. Keep correctness, safety and numerical checks.

## Evidence for design decisions

Follow [the explanation guidelines](AGENTS.md#explaining-decisions). Trace the summary to reasons and evidence. Check model proposals, application guarantees, state ownership, external transmissions, stopping conditions and evaluation gaps against specifications, code and tests. Identify deviations from the plan, unsupported statements and untested work marked complete. Document length, missing diagrams or HTML and unanswered questions about understanding alone do not establish a defect.

## Data processing

Check [the data engineering procedure](docs/maintainers/DATA_ENGINEERING_PRACTICE.md) against actual storage, readers and synthetic tests for repeat runs, failures and recovery. Assess preservation, recovery and continuous availability separately. Leave untested operations and unconfirmed understanding explicit.
