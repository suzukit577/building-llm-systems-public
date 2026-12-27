# Naming conventions

[日本語](../ja/maintainers/NAMING_CONVENTIONS.md) · [Documentation](../README.md)

## Project and interface names

| Use | Name |
| --- | --- |
| Project | `Building LLM Systems` |
| Repository and Python distribution | `building-llm-systems` |
| Python import package | `building_llm_systems` |

- Avoid `workshop`, `session` and `lecture` in current materials.
- Call the eight units chapters and the six steps phases.
- Use **Handbook** for the chapter selector and **Experiment** for the area where readers change conditions and inspect results.
- **Reference implementation** identifies the source and tests behind a design decision. **Implementation exercise** gives readers a task to complete.
- Use **Application controls** for the interactive Python rules.
- Keep `Lab` and `Notebook` out of user-facing names.

## Chapter identifiers

Display chapter numbers `1` to `8`. Use unnumbered kebab-case slugs for routes and database keys.

| Number | Slug |
| --- | --- |
| 1 | `probability-sampling-uncertainty` |
| 2 | `contracts-evaluation` |
| 3 | `context-memory-state` |
| 4 | `retrieval-evidence` |
| 5 | `tools-side-effects` |
| 6 | `agent-loops-control` |
| 7 | `coordination-handoffs` |
| 8 | `production-human-judgment` |

Slugs persist as SQLite keys. Plan content, routing and stored-record migration together before changing one.

## Source files

| Item | Convention |
| --- | --- |
| Python modules and packages | snake_case |
| Python classes, functions and variables | PascalCase for classes, snake_case for functions and variables |
| React components | kebab-case files, PascalCase exports |
| TypeScript helpers | kebab-case files, camelCase exports or PascalCase types |
| Python tests | `test_<responsibility>.py` |
| TypeScript tests | `<responsibility>.test.ts` |
| Browser tests | `tests/e2e/<surface>.spec.ts` |
| Stylesheets | kebab-case per screen or responsibility |
| Generated artifacts | Lowercase kebab-case under `output/<format>/` |

Avoid separate application directories for each chapter. Shared routes render validated material to keep page structures aligned.

## REST resources

- Prefix versions with `/api/v1`.
- Use plural nouns for collections, such as `/runs`.
- Name computations after the observation resource they create, such as `/contract-evaluations`.
- Put identifiers in paths, filters in queries and changes in bodies.
- Use snake_case within Python and camelCase for JSON on the wire.
- Return stable error details without secrets or provider response bodies.

## Domain vocabulary

| Term | Meaning |
| --- | --- |
| `model` | A conditional probability model exposed by a provider |
| `sampling` | A stochastic generation process including token selection |
| `run` | One provider request and the corresponding observation |
| `context` | Content sent with the current request |
| `memory` | An application policy for storing state and selecting it for context |
| `proposal` | A model-generated candidate action without execution authority |
| `approval` | An explicit decision to grant permission |
| `checkpoint` | Committed state from which execution can resume |
| `evidence` | An observation or source supporting a claim, with no guarantee of truth |
| `decision` | Acceptance, rejection or release determined by a person or policy |

When the application selects stored state for context, describe that operation directly. Avoid saying the model remembered it.
