# Documentation

[日本語](ja/index.md) · [Project overview](../README.md)

How should an application record, evaluate and act on model output? Use these guides to run the application, explore the eight chapters and follow the decisions behind the implementation and its operation.

## Using and assessing the application

[Japanese text of all eight chapters](ja/CHAPTERS.md)

| English | 日本語 | What you can check |
| --- | --- | --- |
| [Project overview](../README.md) | [プロジェクト概要](ja/README.md) | Purpose, examples and quick start |
| [Getting started](GETTING_STARTED.md) | [セットアップ](ja/GETTING_STARTED.md) | Requirements, local startup and storage |
| [Curriculum](CURRICULUM.md) | [章構成](ja/CURRICULUM.md) | Background, reading order, evidence types and the roles of mathematics and philosophy |
| [Architecture](ARCHITECTURE.md) | [アーキテクチャ](ja/ARCHITECTURE.md) | System boundaries, data and runtime responsibilities |
| [Engineering decisions](ENGINEERING_DECISIONS.md) | [設計判断](ja/ENGINEERING_DECISIONS.md) | Alternatives, trade-offs and reasons to revisit a choice |
| [Project history](PROJECT_HISTORY.md) | [開発履歴](ja/PROJECT_HISTORY.md) | Milestones from the workshop prototype to the current design |
| [Security](SECURITY.md) | [セキュリティ](ja/SECURITY.md) | Keys, data, retention and trust boundaries |
| [Quality and verification](QUALITY.md) | [品質と検証](ja/QUALITY.md) | Tests, live API and browser checks, and what remains unverified |
| [Contributing](CONTRIBUTING.md) | [変更への参加方法](ja/CONTRIBUTING.md) | How to change code, teaching materials and documentation |

## Maintainer guides

These documents are public too. Keep secrets and personal information out of them.

| English | 日本語 | What to look up |
| --- | --- | --- |
| [Documentation standard](maintainers/DOCUMENTATION_STANDARD.md) | [ドキュメント規約](ja/maintainers/DOCUMENTATION_STANDARD.md) | Where to put information and when to update it |
| [Chapter content standard](maintainers/CONTENT_STANDARD.md) | [章内容の規約](ja/maintainers/CONTENT_STANDARD.md) | Quality criteria for chapters and experiments |
| [Dependency policy](maintainers/DEPENDENCY_POLICY.md) | [依存関係の方針](ja/maintainers/DEPENDENCY_POLICY.md) | Adding and updating packages |
| [Naming conventions](maintainers/NAMING_CONVENTIONS.md) | [命名規約](ja/maintainers/NAMING_CONVENTIONS.md) | Project names, paths and domain vocabulary |
| [SQL conventions](maintainers/SQL_STYLE.md) | [SQL コーディング規約](ja/maintainers/SQL_STYLE.md) | SQLite parameters, schema, timestamps and transactions |
| [Storage, reruns and recovery](maintainers/DATA_ENGINEERING_PRACTICE.md) | [保存・再実行・復旧](ja/maintainers/DATA_ENGINEERING_PRACTICE.md) | Data contracts and checks with synthetic input |
| [Project handoff](maintainers/PROJECT_HANDOFF.md) | [プロジェクト引き継ぎ](ja/maintainers/PROJECT_HANDOFF.md) | Current status and remaining work |

## Compliance records

These records describe the versions and operational decisions reviewed on particular dates. For current versions, check `uv.lock` and `package-lock.json`.

| English | 日本語 |
| --- | --- |
| [Dependency inventory](compliance/DEPENDENCIES.md) | [依存関係一覧](ja/compliance/DEPENDENCIES.md) |
| [Dependency compliance review](compliance/DEPENDENCY_COMPLIANCE_REVIEW.md) | [依存関係の適合性レビュー](ja/compliance/DEPENDENCY_COMPLIANCE_REVIEW.md) |

## In the application

Choose one of eight design questions at `/handbook`. Each `/chapters/<slug>` page brings together the explanation, design experiments and reference implementation. Both views read `src/building_llm_systems/content/chapters.json` so the chapter text and implementation map stay together.

## Implementation and review

- [AGENTS.md](../AGENTS.md) · [日本語](ja/maintainers/AGENTS.md)
- [REVIEW.md](../REVIEW.md) · [日本語](ja/maintainers/REVIEW.md)
- [CLAUDE.md](../CLAUDE.md) · [日本語](ja/maintainers/CLAUDE.md)
