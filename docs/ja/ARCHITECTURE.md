# アーキテクチャ

[English](../ARCHITECTURE.md) · [文書一覧](index.md)

## システム境界

Building LLM Systemsは、一人の利用者がローカルで動かす技術ガイドと参照実装である。ブラウザーは表示と操作を担当し、判断規則、モデル接続、保存はPython実行環境に置く。

```text
Browser
  -> React + TypeScript
      -> JSON over HTTP
          -> FastAPI + Pydantic
              -> Python domain rules
              -> OpenAI Responses API
              -> Ollama (127.0.0.1:11434)
              -> SQLite
```

開発時はViteが`3000`、Uvicornが`8000`で動き、Viteが`/api`をプロキシする。本番相当のローカル実行では、FastAPIがビルド済みSPAとAPIを`3000`から配信する。

## 責任の分け方

| 層 | 担当する処理 |
| --- | --- |
| React | 入力、実験条件、結果、実行経路の表示 |
| FastAPI | HTTP契約、入力検証、依存関係の解決、エラー変換 |
| Domain | 契約、検索、権限、状態遷移、停止条件、固定ケースの採点 |
| Services | OllamaまたはOpenAIの逐次実行と旅費申請の承認処理 |
| Infrastructure | SQLite接続、スキーマ、実行記録の追記と読出し |

モデルは文章や操作案を生成する。アプリケーションは出力を検証し、認可と承認を経て操作を実行する。状態、予算、データの保存もアプリケーション側で管理する。

## REST APIの境界

UIとPythonの境界には`/api/v1`のREST APIを使う。Pydantic契約からOpenAPIを生成し、同じ挙動をReact、curl、pytestから検証できるようにする。

| メソッド | パス | 責務 |
| --- | --- | --- |
| `GET` | `/api/v1/health` | プロセスの健全性 |
| `GET` | `/api/v1/runtime-config` | API利用可否、モデル許可リスト、実行上限 |
| `GET` / `POST` | `/api/v1/runs` | 直近20件に含まれる各バッチの保存済み実行をすべて取得。POSTではモデルを1〜5回実行し、保存失敗時は500と保存確認済みの件数を返して停止 |
| `POST` | `/api/v1/expenses` | 架空の旅費とモデルを選び、規程を検索して保存する |
| `GET` | `/api/v1/expenses/{run_id}` | 保存した実験を読み込む |
| `POST` | `/api/v1/expenses/{run_id}/steps/{step}` | 0〜5のうち次の段階を実行する。実行済みなら保存結果を返す |
| `POST` | `/api/v1/expenses/{run_id}/decision` | 人の承認か却下を記録し、承認された模擬申請を同じトランザクションで保存する |
| `POST` | `/api/v1/experiments/*` | 章ごとの一入力に対する判断過程 |
| `GET` | `/api/v1/labs/{chapter_slug}` | 固定した設計案、ケース、判断規則 |
| `POST` | `/api/v1/labs/{chapter_slug}/comparisons` | 基準案と候補案の固定ケース比較 |

対話型API文書は`/api/docs`、OpenAPI JSONは`/api/v1/openapi.json`で公開する。Python内部はスネークケース、通信形式はキャメルケースに統一する。

## 章ページの実行経路

各章に共通する三つの確認方法に加え、第4〜7章にはローカルの旅費申請実験がある。目的が異なるため、結果を同じ証拠として扱わない。

```text
一入力の制御実験
  -> 純粋なPython規則
  -> 判断過程を表示

固定ケース比較
  -> 基準案と候補案を同じケースへ適用
  -> 通過数、重大失敗、相対的な費用と待ち時間を比較

任意のモデル実行
  -> OllamaまたはOpenAI Responses APIを1〜5回呼び出す
  -> 完了・不完全の状態、出力、使用量、待ち時間をSQLiteへ追記
  -> 保存値からbatch単位の差と章固有の契約検査を再計算
```

制御実験と固定ケース比較は架空データだけを使い、OpenAI APIへ送信せずSQLiteにも保存しない。権限、復旧、リリースの比較は候補ごとのPython方針を同じ入力へ適用する。協調処理の固定ケースでは複数Agentを実行せず、仮定したケース結果を`declared`として表示する。固定ケースの費用と待ち時間は設計間の相対値であり、API料金や実測時間ではない。

## 旅費規程の検索と申請

`services/ollama.py` が質問と規程の埋め込み、構造化した提案、使用量を検証する。`domain/expense.py` は検索順位と現行規程の適用条件を扱う。`services/expense_workflow.py` は検索、各段階の保存、承認の順序を制御する。`infrastructure/expense_repository.py` は以前の記録が変わっていない場合だけ更新する。途中で失敗したら保存済みの段階から再開できる。モデルには書き込み権限を与えない。

## モデル実行

章ごとの反復実験では、`runPolicy.localModels` に含まれるモデルだけをローカルのOllamaに渡す。接続先は固定で、自動再試行はなく、ソケットのタイムアウトは120秒、生成上限は800トークン。`length` で終わった応答は不完全として保存する。以下のAPIキー、30秒のタイムアウト、`store=False` はOpenAIを選んだ場合に適用する。

OpenAI Python SDKを直接使う。`openai_runner.py`は1回の呼び出し結果を`ExperimentRun`に変換する。`run_workflow.py`は1〜5回の呼び出しを順に実行し、結果を保存する順序を決める。

- APIキーはサーバーだけが読む
- `Host`は`127.0.0.1`と`localhost`だけを受け入れる
- Browserからの状態変更は許可したlocal `Origin`だけを受け入れる
- モデルは許可リストから選ぶ
- `store=False`、再試行`0`、タイムアウト`30`秒をサーバーで固定する
- 出力上限は800トークンとし、ブラウザーから変更できない
- Providerが確定した完了または不完全応答を一回ごとに保存し、後続callの失敗時も保存済み記録を残す
- `status`、不完全理由、reasoning tokenを出力と分け、不完全応答を完了標本の評価へ混ぜない
- 使用量が欠落した応答を0トークンとして保存せず、観測不能な失敗として扱う
- 第2章では指示だけでJSONを求めるText出力とProviderが強制するJSON Schemaを切り替え、保存した出力へ同じ契約検査を適用する
- プロバイダーのエラー本文をブラウザーや通常ログへ返さない

LangChain、LangGraph、OpenAI Agents SDKは現時点の実行時依存関係ではない。状態管理や復旧に必要になった場合、同じ課題と評価条件でSDK直接利用と比較してから導入する。

## データ

章ごとの比較では、SQLiteの `experiment_runs` に `ExperimentRun` を保存する。旅費実験では、[別の2テーブル](maintainers/SQL_STYLE.md)に進行状態と承認済みの模擬申請を保存する。

| 保存する | 保存しない |
| --- | --- |
| 章、batch ID、モデル、応答形式、入力、出力 | APIキー、Authorizationヘッダー |
| 完了・不完全の状態、不完全理由 | 開発者指示の本文 |
| 入出力・reasoningのトークン数、待ち時間 | 未加工のSDK応答、エラー本文 |
| 指示のSHA-256、リクエストID、実行日時 | 反復回数 |

開発者指示は本文ではなく照合用ハッシュだけを保存するため、保存済み記録だけから同じ呼び出しを完全には再構成できない。画面上の「Reset inputs to defaults」は現行の章データへ戻す操作であり、過去の呼び出しを再現する操作ではない。

## 章データ

章本文と実験プロンプトは`src/building_llm_systems/content/`に置く。章に必要な説明、分析枠組み、実験条件、参照実装の件数と形式はPydantic contractで検証する。TypeScriptも同じJSONを読み、技術ガイドの一覧と章ページで別の本文を管理しない。

`/handbook`は8章の入口だけを表示する。詳細な解説、実験、参照実装は`/chapters/<slug>`へ集約し、各章を単独で読めるようにする。

## ライフサイクル

SQLiteファイルは`data/app.db`に置き、Git管理しない。起動時に章データを検証し、SQLiteは`PRAGMA user_version`による前進migrationを適用する。新しすぎる、または既知の契約と一致しないschemaでは配信を開始しない。ローカル単一利用者を対象とするため、ログイン、テナント、遠隔同期、分散キューは持たない。
