# Contributing

[日本語](ja/CONTRIBUTING.md) · [Documentation](README.md)

## Making a change

See the [repository agent policy](../AGENTS.md#抽象化の判定基準) for detailed criteria for introducing abstractions.

1. Use the [documentation index](README.md) to identify the files to update.
2. Before changing behavior, specify a test or observable completion criterion.
3. Identify the current owner, callers, tests and dependency direction. Choose the directory and module before implementing.
4. Locate the domain rules, invariants, external effects, workflows, finite states and request–response mappings involved. Consolidate duplicate knowledge and represent known mappings with types.
5. Read the changed file list and diff. Review affected directories, modules and abstractions using `KEEP`, `MERGE` and `SPLIT`.
6. If a module mixes reasons for change, external integration, persistence, state lifecycles, security or test boundaries, restructure within the scope of the request. Treat line counts only as a weak signal.
7. Avoid speculative interfaces, single-purpose factories and pass-through wrappers with no policy.
8. Use Japanese comments to explain non-obvious constraints, security boundaries and transitions.
9. Update code, teaching materials, REST contracts, documentation and generated artifacts together.
10. Run relevant checks and record your structural decision and unverified items. Keep enduring limitations in [quality and verification](QUALITY.md).

## Changing a chapter

Edit chapter text in `src/building_llm_systems/content/chapters.json`. Follow the [content standard](maintainers/CONTENT_STANDARD.md). Preserve the central question, counterexample, single-variable experiment, rejection conditions, reference implementation and open question.

After a chapter change, run

```bash
npm test
npm run test:e2e
```

Check Pydantic content validation, the handbook and the chapter page together. Edit the shared JSON and avoid separate copies of the text for each view.

## Changing Python

- Keep HTTP contracts in API routes and decision rules in `domain`.
- Use Pydantic models at external input and response boundaries.
- Confine SQLite access to repositories in `infrastructure`.
- Convert OpenAI SDK objects to normalized records before data reaches the domain or browser.
- Introduce no hidden retries, unbounded loops or implicit side effects.
- Put the public purpose in the docstring and the reason for a decision immediately before its branch.
- Omit final Japanese punctuation from docstrings and comments.

## Changing the frontend

- Call `/api/v1` from the browser through `frontend/src/api/client.ts`.
- Keep Python domain rules out of React.
- Follow existing patterns for icons, controls and responsive layouts.
- Check text overflow, alignment and keyboard operation on desktop and mobile.
- Keep secrets, provider errors and raw responses out of client state.

## Changing frameworks

Before introducing LangChain, LangGraph, the Agents SDK or a similar framework, meet the comparison conditions in [engineering decisions](ENGINEERING_DECISIONS.md). Evaluate and document improvements over the direct SDK baseline, additional state, retries, telemetry and lock-in.

## Required checks

```bash
npm run check
npm run test:e2e
uv run --cache-dir .uv-cache pip-audit
npm audit
```

Run the applicable additional checks for changes to dependencies or live API behavior.
