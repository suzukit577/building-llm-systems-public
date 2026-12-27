# 命名規約

[English](../../maintainers/NAMING_CONVENTIONS.md) · [文書一覧](../index.md)

## プロジェクト名の表記

- プロジェクト名: `Building LLM Systems`
- リポジトリ名、Python配布名: `building-llm-systems`
- Python import package: `building_llm_systems`
- 現行資料で`workshop`、`session`、`lecture`を使わない
- 8つの単位は「章」、6段階の進め方は「フェーズ」と呼ぶ
- 章を選ぶ画面は「Handbook」（技術ガイド）、解説と実験を扱う単位は「章ページ」、条件を変えて観測する部分は「設計実験」と呼ぶ
- 設計判断に対応する実在のソースとテストは「参照実装」と呼び、学習者が未完成コードを補う実装演習とは区別する
- Pythonの固定規則を操作する部分は「バックエンド制御シミュレーター」と呼び、「決定論的な実験」と表示しない
- `Lab`、`Notebook`を利用者向け名称として使わない

## 章の識別子

人が見る章番号は`1`から`8`、ルートとデータベースのキーは番号なしのケバブケースによるスラッグを使う。

| 番号 | スラッグ |
| --- | --- |
| 1 | `probability-sampling-uncertainty` |
| 2 | `contracts-evaluation` |
| 3 | `context-memory-state` |
| 4 | `retrieval-evidence` |
| 5 | `tools-side-effects` |
| 6 | `agent-loops-control` |
| 7 | `coordination-handoffs` |
| 8 | `production-human-judgment` |

スラッグはSQLiteの永続キーである。変更時は教材、ルート、保存済み記録の移行を同時に設計する。

## ソースファイル

- Pythonのモジュール／パッケージ: スネークケース
- Pythonのクラス: パスカルケース、関数／変数: スネークケース
- Reactコンポーネントのファイル名: ケバブケース、公開名: パスカルケース
- TypeScript補助ファイル名: ケバブケース、公開名: キャメルケースまたはパスカルケースの型
- Pythonテスト: `test_<responsibility>.py`
- TypeScriptテスト: `<responsibility>.test.ts`
- ブラウザーテスト: `tests/e2e/<surface>.spec.ts`
- スタイルシート: 一つのUI画面または責任ごとのケバブケース
- 生成成果物: `output/<format>/`配下の小文字ケバブケース

章ごとのアプリケーションディレクトリを作らない。共有ルートが検証済み教材データを描画し、画面構造のずれを防ぐ。

## RESTリソース

- バージョン接頭辞は`/api/v1`
- コレクションは複数形名詞を使う: `/runs`
- 計算処理は作成される観測リソースとして名詞化する: `/contract-evaluations`
- リソース識別子はパス、絞り込み条件はクエリー、変更内容は本文へ置く
- Python内部はスネークケース、JSON通信形式はキャメルケース
- エラー詳細は秘密情報やプロバイダー本文を含まない安定した表現にする

## ドメイン語彙

- `model`（モデル）: プロバイダーが公開する条件付き確率モデル
- `sampling`（サンプリング）: トークン選択を含む確率的生成過程
- `run`（実行）: 一つのプロバイダーリクエストと観測記録
- `context`（コンテキスト）: 現在のリクエストへ送る内容
- `memory`（記憶）: 状態を保存し、コンテキストへ選択するアプリケーション方針
- `proposal`（提案）: 実行権限を持たない、モデル生成の操作候補
- `approval`（承認）: 明示的な許可判断
- `checkpoint`（チェックポイント）: 実行を再開できる確定済み状態
- `evidence`（証拠）: 主張を支持する観測または情報源。真理そのものではない
- `decision`（判断）: 人が決めるか、方針に従って決まる採用・棄却・リリースの判断

実装が「保存状態をコンテキストへ選んだ」ことを「モデルが記憶した」と表現しない。
