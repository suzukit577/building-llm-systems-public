# Repository agent policy

[日本語](docs/ja/maintainers/AGENTS.md)

## Purpose

Building LLM Systems is a technical study and a runnable reference for observing, evaluating and controlling systems whose models can make mistakes. Connect the guide, experiments and implementation so readers can trace assumptions, observations, failures and limits. Explain when each approach applies.

## Read first

- [Overview](README.md), [documentation index](docs/README.md) and [architecture](docs/ARCHITECTURE.md)
- [Curriculum](docs/CURRICULUM.md), [design decisions](docs/ENGINEERING_DECISIONS.md) and [security](docs/SECURITY.md)
- [Documentation standard](docs/maintainers/DOCUMENTATION_STANDARD.md)
- [SQL conventions](docs/maintainers/SQL_STYLE.md) for SQLite changes
- [Review policy](REVIEW.md) for reviews

## Implementation

Follow the [pinned Karpathy Guidelines](https://github.com/multica-ai/andrej-karpathy-skills/blob/64723a49ea6117894304eb491f0d32a60570bf45/skills/karpathy-guidelines/SKILL.md) directly without copying them here.

- Identify requirements, architecture, relevant tests, external interfaces and acceptance criteria before coding.
- Choose the smallest implementation that meets the requirement. Avoid speculative abstractions, configuration and dependencies. Keep unrelated refactoring, renaming, formatting and upgrades separate.
- Verify interfaces against official documentation and current code.
- Run applicable tests, linting, type checks, builds and device checks. Report gaps separately.
- The owner decides on irreversible changes, spending, external services, publication and risk acceptance.

## Structural review

For every implementation, locate the current owner, callers, tests and dependency direction first. Choose the directory and module before editing. During implementation, check whether a module mixes unrelated changes, integrations, persistence, state lifecycles, security or test boundaries.

Review the changed file list and diff afterward. Decide whether to `KEEP`, `MERGE` or `SPLIT` the affected responsibilities. Explain why cohesive code should stay together. Fix problems introduced within the scope of the task. Report the decision, any restructuring, verification and remaining work separately.

### Abstraction criteria

Check functions, classes, modules, types and registries.

- Introduce an abstraction for a domain rule, invariant, integration, persistence, lifecycle, security boundary or independently testable workflow. Expose the caller's goal while keeping implementation details local.
- Share rules, mappings and conditions that must change together. Similar syntax alone is weak evidence.
- Separate provider calls, database writes and other effects from the workflow that orders them. Identify who handles partial success, retries, timeout, commit order and error mapping.
- Model finite states and request–response relationships with enums, unions, schemas or resource mappings. Avoid unchecked strings, `Any`, `unknown` and unrelated generics for those contracts.
- Keep interfaces small. Require a concrete substitution or test need for a one-implementation interface, single-use factory or layered wrapper. Avoid pass-through modules without policy, validation, transformation or error handling.
- Test success, boundary values, partial failures and state transitions. Call order alone is insufficient.
- Consider merging duplicated knowledge, splitting unrelated workflows and effects, and keeping behavior local when it belongs together.

## System boundaries

- Treat model output as a proposal. The application owns validation, authorization, approval, limits and stop conditions. Verify facts, permission and state before acting on a proposal.
- Keep API keys, authorization headers and secrets out of browsers, SQLite, logs and generated files.
- Document provider input, retention settings, request IDs, token usage and latency. Distinguish `store=False` from local SQLite retention.
- Use fictional examples only in guides, tests and public screenshots. Exclude real cases, personal information and employer or client details.
- Check prompts, context boundaries and growth, structured output, tool permissions, retries, timeouts, termination and nondeterminism when behavior changes.

## Code and documentation

Use project, guide, application, system or implementation as appropriate. Reserve “product” for a distinct external term. Identify the responsibility addressed by each public feature or document, the evidence available here and its limits.

Treat handwritten module length as a weak signal. Below 300 lines is ordinary. At 300–500 lines check cohesion. At 500–700 lines examine growing branches, state, dependencies and reasons for change. At 700–1000 lines weigh natural boundaries against navigation across files. Above 1000 lines consider splitting unless there is a reason to keep a single algorithm, generated code or declarative data together. Base splits and findings on responsibilities, including domain concepts, external providers, persistence, algorithms, lifecycles and trust or test boundaries.

- Write Python docstrings, JSDoc and inline comments in English. Explain the relevant constraint, choice, invariant or boundary. Omit terminal Japanese full stops.
- Use the root README as the entry point and [documentation index](docs/README.md) to find current documents. Update the index and link tests when adding, moving or retiring documents.
- Edit the shared English data under `src/building_llm_systems/content/`. The guide, chapter pages and API consume it. Maintain the Japanese app chapter text in `frontend/src/chapters.ja.json` and the [Japanese reading edition](docs/ja/CHAPTERS.md) together. Edit interface labels in `frontend/src/messages.ja.json`. Compare chapter identifiers, equations, links, conditions and numerical values across editions. Rebuild the browser application and run the documentation tests. Resolve discrepancies against the implementation and cited references.
- Keep SQLite access in `infrastructure` and follow the local SQL conventions.

## Local information

Use repository code, API contracts, SQLite schemas, tests and design documents to verify behavior. Keep local agent settings and external private information out of implementation decisions and tracked files. Inspect the staged diff before committing. Exclude credentials, personal paths and identifiers, employer or client information and unapproved private material.

## Implementation and independent review

Codex implements changes, Claude Code reviews independently and the owner makes final decisions. Use requirements, repository contents, diffs and test or evaluation results as evidence. Verify the implementer's claims independently.

Follow [the review policy](REVIEW.md). Reviewers leave project files unchanged unless the owner explicitly requests fixes. Codex classifies each finding as `VALID`, `PARTIALLY_VALID` or `INVALID` and addresses only confirmed issues.

Track `AGENTS.md`, `CLAUDE.md` and `REVIEW.md`. Keep `CLAUDE.local.md`, `.claude/settings.local.json` and `.agent-handoff.md` local. Before publication check provenance and redistribution conditions for code, guides, data, model output, images, dependencies, agent configuration and Git history.

## Verification

```sh
npm run check
git diff --check
```

For UI changes also run `npm run test:e2e` and inspect desktop and mobile layouts in real browsers. For dependency or security boundary changes add `npm audit`, `uv run --cache-dir .uv-cache pip-audit` and tests at the affected runtime boundaries.

Commit and push only when explicitly requested.

## Readability and Japanese prose

Open public documents in English and cross-link the Japanese edition. Compare conditions, numbers and limits after changes. Name the files readers consult, the files authors edit and the consumers. Report any unverified update or conflict procedure. Apply this review to Python domain logic, services and infrastructure, React and the guide. Distinguish model proposals from application guarantees.

### Code review

- Explain observable behavior that affects callers, including provider requests, SQLite appends, truncation and stop conditions.
- Trace types, callers, callees, specifications and tests before reporting misleading names or removing guards. Validate HTTP input, model output, provider responses and restored data at runtime. Static types alone cannot justify removing these checks. Preserve incomplete statuses.
- Report unknown reasons for thresholds, caps, retries and fallbacks without inventing explanations.
- Check names, comments, test descriptions and complex expressions against behavior. Review branches, variable lifetimes, responsibility boundaries and test setup as needed. Keep clear short expressions and guards.
- Avoid repeating formatter, lint and type diagnostics. During review keep code unchanged and identify the evidence and likely failure or misunderstanding. Put unknowns under `Areas not verified` and preferences under optional suggestions.

### Editing Japanese

Preserve claims, conditions, exceptions, negation, quantities, order, comparisons, certainty and tense. Keep permission, ability, obligation and guarantee distinct. Distinguish completed, current and planned behavior.

Avoid inventing actors, causes, owners, values or intentions. Explain inputs, operations, outputs and conditions concretely. Report unresolved questions outside the reader-facing text. Keep established terms, equations, identifiers, quotations, register, required headings, meaningful punctuation, reasoning, derivations, examples and constraints. Avoid mechanical substitutions and sentence-length targets.

Compare the revised text with the original, supporting material and diff. Check links and headings. Preserve local formatting and comment conventions and the scope of verified guarantees.

See the [readability article](https://qiita.com/ZHAOJIAYI/items/cac18ca08732455c0f7d) and [pinned yomiyasu 2.5.0 revision](https://github.com/nanaism/yomiyasu/blob/8394e099486aaa2e28cf89992e46f5ebe5ed839d/skills/yomiyasu/SKILL.md). Review upstream changes before adoption. Keep external scripts, permissions and full skill text out of this project.

### Stop hook

Codex and Claude Code register `scripts/agent_review_stop.py` in `.codex/hooks.json` and `.claude/settings.json`. On the first Stop event, review only this session's changes and proposed answer. Do not repeat when `stop_hook_active` is true. This is a reminder. It provides neither independent review nor automatic verification of meaning.

Do not launch upstream checks, bulk reads, automatic edits, conversation logging, another agent or external transmission for this step. Keep existing Git hooks and verification steps. Reopen the project and trust new or modified Codex hooks under `/hooks` or Settings > Hooks before expecting them to run. Reopen Claude Code and confirm registration under `/hooks`.

## Explaining decisions

Before substantial changes, record the purpose, exclusions, expected behavior, failures and acceptance criteria in the existing specification, issue or work record. Investigate available evidence and ask only about consequential unresolved choices, giving a recommendation and impact.

Lead from the [index](docs/README.md) to [decisions](docs/ENGINEERING_DECISIONS.md), [architecture](docs/ARCHITECTURE.md), code and tests. Link to detailed procedures. Give each major decision a heading or ID, rationale, alternatives, conditions and supported consequences. Trace model proposals, application guarantees, state ownership, external transmissions, stop conditions and evaluation gaps.

Identify files and checks in the plan. Compare actual changes with that plan, update explanations with the implementation and report limitations. Help the owner explain the design without assuming understanding. Keep small changes brief. Avoid imposing HTML, long plans, extra hierarchies or fixed review counts. See [the article on understanding AI-assisted development](https://zenn.dev/avaintelligence/articles/dont-outsource-understanding-to-ai).

## Browser and runtime

Keep React, TypeScript, FastAPI, SQLite and the explicit API contract. Evaluate existing controls, user actions, state, charts, failures, tests and deployment when choosing a UI. Avoid defaulting to Streamlit for convenience or adding unnecessary databases or cloud services. Follow Modern Web Guidance and verify types, API contracts, builds and real browser behavior. Preserve the shared curriculum, provider, evaluation, control and local execution boundaries.

## Data changes

Follow the [data engineering procedure](docs/maintainers/DATA_ENGINEERING_PRACTICE.md). Check versions, granularity, keys, repeat runs, partial failures, completed results and recovery against the contract using synthetic inputs in temporary storage. Distinguish tests from real operations. Preserve publication, cost and commit approvals.
