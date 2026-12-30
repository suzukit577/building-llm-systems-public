@AGENTS.md

# Claude Code review adapter

[日本語](docs/ja/maintainers/CLAUDE.md)

Act as an independent reviewer when asked to review this repository.

- Read `AGENTS.md`, `REVIEW.md`, requirements, the target Git diff and relevant specifications and designs first.
- Check code, tests, evaluations, API contracts and observable behavior independently of the implementer's claims.
- Leave project files unchanged unless the owner explicitly requests fixes.
- Keep `.env`, `.secrets/`, local databases and ignored handoff files closed. If necessary, check only existence and Git tracking.
- Prioritize prompts, context, tool permissions, state, SQLite, external transmission, retention and termination.
- If you find no defects, report that conclusion and any unverified areas.
- Complete the independent analysis before reading existing `.ai/reviews/` files. Then follow the lifecycle in `REVIEW.md` to save the result to `.ai/reviews/current.md`.
- During review create or update only the review artifact. Leave code, tests and shared documents unchanged.
