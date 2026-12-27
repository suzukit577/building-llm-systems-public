# Naming conventions

[日本語](../ja/maintainers/NAMING_CONVENTIONS.md) · [Documentation](../README.md)

## Project and interface names

| Use | Name |
| --- | --- |
| Project | `Building LLM Systems` |
| Repository and Python distribution | `building-llm-systems` |
| Python import package | `building_llm_systems` |

- Avoid `workshop`, `session` and `lecture` in current materials.
- Call the eight units chapters (章) and the six steps phases (フェーズ).
- Use 技術ガイド for the chapter selector, 章ページ for the page containing the explanation and experiment, and 設計実験 for the part where readers vary conditions and observe results.
- Use 参照実装 for real source and tests tied to a design decision. Distinguish them from implementation exercises in which learners fill in unfinished code.
- Call the interactive Python rules バックエンド制御シミュレーター. Avoid the label 決定論的な実験.
- Keep `Lab`, `ハンドブック` and `Notebook` out of user-facing names.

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
| `model` (モデル) | A conditional probability model exposed by a provider |
| `sampling` (サンプリング) | A stochastic generation process including token selection |
| `run` (実行) | One provider request and the corresponding observation |
| `context` (コンテキスト) | Content sent with the current request |
| `memory` (記憶) | An application policy for storing state and selecting it for context |
| `proposal` (提案) | A model-generated candidate action without execution authority |
| `approval` (承認) | An explicit decision to grant permission |
| `checkpoint` (チェックポイント) | Committed state from which execution can resume |
| `evidence` (証拠) | An observation or source supporting a claim, with no guarantee of truth |
| `decision` (判断) | Acceptance, rejection or release determined by a person or policy |

When the application selects stored state for context, describe that operation directly. Avoid saying the model remembered it.
