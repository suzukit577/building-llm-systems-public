# ドキュメント索引

[English](../README.md) · [プロジェクト概要](README.md)

LLMの出力をどう記録し、評価し、次の処理に使うかを扱う。アプリを動かす手順、各章の解説、実装や運用上の判断を確認できる文書を目的別にまとめた。

[全8章の本文と実験の手引き](CHAPTERS.md)

## はじめに読む文書

| 目的 | 文書 | 確認できること |
| --- | --- | --- |
| アプリを動かす | [セットアップ](GETTING_STARTED.md) | 必要環境、ローカル起動、保存先 |
| 章構成を理解する | [章構成](CURRICULUM.md) | 背景、8章の説明順、実験の証拠区分、数学と哲学の役割 |
| 実装を評価する | [アーキテクチャ](ARCHITECTURE.md) | システム境界、データ、実行時の責任 |
| 選択理由を追う | [設計判断](ENGINEERING_DECISIONS.md) | 採用・不採用・トレードオフ |
| 開発の変遷を確認する | [開発履歴](PROJECT_HISTORY.md) | Workshop prototype から現行構成までの節目 |
| 安全性を確認する | [セキュリティ](SECURITY.md) | キー、データ、保持期間、脅威境界 |
| 品質証拠を確認する | [品質と検証](QUALITY.md) | テスト、実API、ブラウザー、既知の未検証事項 |
| 変更へ参加する | [コントリビューションガイド](CONTRIBUTING.md) | コード、教材、文書の変更手順 |

## 保守者向け文書

保守文書も公開リポジトリに含まれるため、秘密情報や個人情報を記載してはならない。

- [ドキュメント規約](maintainers/DOCUMENTATION_STANDARD.md): 文書の配置と更新手順
- [章内容の規約](maintainers/CONTENT_STANDARD.md): 章と実験の品質基準
- [依存関係の方針](maintainers/DEPENDENCY_POLICY.md): 依存関係の追加・更新ルール
- [命名規約](maintainers/NAMING_CONVENTIONS.md): プロジェクト名、パス、ドメイン語彙
- [SQLコーディング規約](maintainers/SQL_STYLE.md): SQLite、parameter binding、schema、日時、transaction の規約
- [プロジェクト引き継ぎ](maintainers/PROJECT_HANDOFF.md): 現在地と継続作業

## 適合性の記録

次の文書は、特定日時に確認した依存関係と運用判断を記録している。現在のバージョンは `uv.lock` と `package-lock.json` で確認する。

- [依存関係一覧](compliance/DEPENDENCIES.md)
- [依存関係の適合性レビュー](compliance/DEPENDENCY_COMPLIANCE_REVIEW.md)

## Web画面

- 技術ガイド: `/handbook`
- 章ページ: `/chapters/<slug>`

技術ガイドは8章の設計問題を選ぶための索引である。章ページは、解説、設計実験、参照実装を一つの流れで確認する画面である。どちらも`src/building_llm_systems/content/chapters.json`を読み、本文と実装マップを別々に管理しない。

## データ処理の実践

[保存・再実行・復旧の手順](maintainers/DATA_ENGINEERING_PRACTICE.md)から、対象の契約と合成入力による検証へ進む。

## 作業とレビューの手順

- [作業指針](maintainers/AGENTS.md)
- [コードレビューの手順](maintainers/REVIEW.md)
- [レビュー用の作業指示](maintainers/CLAUDE.md)
