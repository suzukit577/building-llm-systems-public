# Building LLM Systems

A language model can suggest a tool call. How does the application decide whether to run it?

This Japanese guide pairs eight design questions with Python experiments. You can check which claims a source supports, test tool permissions, and see what stops an agent loop.

[Browse the chapters](#章構成) or [run the experiments locally](#クイックスタート). The examples use fictional data and work without an API key. You can also run them against the OpenAI API for a fee.

モデルがツールの実行を提案したとき、誰の権限で、どこまで許可するのか。こうした判断をアプリケーション側でどう実装するか、全8章の解説とPythonの実験で確かめます。

![Building LLM Systemsのホーム画面](docs/assets/building-llm-systems-overview.jpg)

## 何を確かめるか

モデルの出力を受け取ってからアプリケーションが次の処理に進むまでに、何を記録し、何を検査し、どこで処理を止めるかを調べます。

| 観点 | 確認すること |
| --- | --- |
| 観測 | 入力、出力、根拠、使用量、待ち時間、失敗の原因を分けて記録できるか |
| 評価 | 同じ入力例と判定基準を使い、形式の正しさ、課題の達成度、重大な失敗の有無を個別に評価できるか |
| 制御 | アプリケーション側で権限、予算、停止条件、保存、再試行を管理しているか |

実験ごとに、どの条件を固定し、何が分かり、何がまだ分からないかをコードとともに示します。特定の方法がどの場面でも正しいとは限りません。

## 読む・動かす・実装を追う

各章では、一つの設計上の問題を次の手順で調べます。

1. 解説を読み、失敗の原因と、アプリケーション側で判断すべきことを確認します。
2. Pythonの実験で、入力例を一つ選んで判定の過程を追い、固定ケースで設計の違いを比較します。APIキーは不要です。
3. 実モデルを試す場合は、同じ入力をOpenAI APIへ1〜5回送ります。まとめて実行した結果から、応答の状態、出力、使用量、待ち時間を比較します。
4. 判定処理を実装したファイルと、その動作を確かめるテストを読みます。

OpenAI APIを使わない場合も、章本文、制御シミュレーター、固定ケース比較を利用できます。すべての例は架空データです。

## 章構成

| 章 | 設計問題 | 中心となる問い |
| --- | --- | --- |
| 1 | 確率・サンプリング・不確実性 | 同じ入力から異なる出力が得られるシステムをどうテストするか |
| 2 | 契約と評価 | 形式が正しい出力をいつ受け入れられるか |
| 3 | コンテキスト・記憶・状態 | 会話の履歴をどこに保存し、誰が次の入力を組み立てるか |
| 4 | 検索と証拠 | 検索した文書はどの主張をどこまで支持するか |
| 5 | ツールと副作用 | 誰の権限でモデルの提案を外部操作へ変えるか |
| 6 | エージェントループと制御 | どの予算と停止条件で反復を許容するか |
| 7 | 協調と引き継ぎ | 分業は独立した情報を増やし、失敗を減らすか |
| 8 | 本番運用と人間の判断 | 誰がどの証拠でリリースと停止に責任を負うか |

`/handbook`から各章の解説と実験を開けます。章ごとに独立しているので、いま取り組んでいる課題に近い章から読めます。

[章構成と説明順](docs/CURRICULUM.md#通読時の説明順)では、出力の受け入れから状態・根拠、操作・反復、分業・運用判断へ進む流れを示します。今後の点検順と完了条件は[プロジェクト引き継ぎ](docs/maintainers/PROJECT_HANDOFF.md#次の作業と完了条件)に記録します。

## アーキテクチャ

```text
React + TypeScript
  -> /api/v1 REST + OpenAPI
      -> FastAPI + Pydantic
          -> Pythonの判断規則と固定ケース比較
          -> OpenAI Responses API（任意）
          -> SQLiteの実行記録
```

ブラウザーは表示と操作を担当します。Python側で入力を検証し、判断規則、使用できるモデル、出力の上限、再試行、保存を管理します。モデルの出力をそのまま事実や認可済みの操作とみなしたり、永続状態として採用したりはしません。

詳細は[アーキテクチャ](docs/ARCHITECTURE.md)と[設計判断](docs/ENGINEERING_DECISIONS.md)を参照してください。

### 技術スタック

| 層 | 技術 |
| --- | --- |
| 実行環境 | Python 3.13、FastAPI、Uvicorn、Pydantic 2 |
| モデルAPI | OpenAI Python SDK、Responses API |
| 永続化 | Python標準`sqlite3`、WAL、追記型の実行記録 |
| Web UI | React 19、TypeScript 6、Vite 8、React Router 7、KaTeX |
| 品質管理 | uv、Ruff、mypy、pytest、Biome、Vitest、Playwright、pip-audit、npm audit、Gitleaks |
| 開発・実行 | uv、npm、Vite開発サーバー、FastAPI単一プロセス配信 |

## クイックスタート

Python 3.13、[uv](https://docs.astral.sh/uv/)、Node.js 24以上を使用します。

### 初回のみ

```bash
cp .env.example .env
uv sync --locked --cache-dir .uv-cache
npm ci
```

OpenAI APIを使わない場合は、`.env`の`OPENAI_API_KEY`を空のままにします。

### 起動するたびに

```bash
npm run dev
```

- Web UI: `http://127.0.0.1:3000`
- 技術ガイド: `http://127.0.0.1:3000/handbook`
- REST API文書: `http://127.0.0.1:8000/api/docs`

### APIキーなしで試す実験

[契約と評価](http://127.0.0.1:3000/chapters/contracts-evaluation)を開き、「比較する候補案」で「証拠まで検査」を選んで「固定ケースで比較」を押します。6件の入力について、基準案と候補案の判定を見比べられます。ここで使うのはあらかじめ用意した入力と判定規則です。

実モデルを実行すると、入力と開発者指示をOpenAI APIへ送信し、利用料が発生します。入力と応答はこのPCのSQLiteに保存します。個人情報や機密情報を含まない架空の例だけを使ってください。[送信内容と保存先](docs/GETTING_STARTED.md#ローカルデータ)も確認できます。

## 品質と制約

`npm run check`はPythonとTypeScriptのリント、型検査、単体テスト、文書方針、Viteビルドを実行します。`npm run test:e2e`はデスクトップとモバイルの実画面を検証し、`npm run audit`は固定した依存関係を既知脆弱性情報と照合します。CIではGitleaksが追跡対象とGit履歴も走査します。

固定ケースで比較できるのは、用意した架空の入力に判断規則を適用した結果です。未登録の入力や実際の業務データ全体に対する性能、モデル更新後の挙動は保証しません。[品質と検証](docs/QUALITY.md)に検証結果を、[セキュリティ](docs/SECURITY.md)にデータの送信先と保存範囲を記載しています。

## ドキュメント

[ドキュメント索引](docs/README.md)から、セットアップ、章構成、アーキテクチャ、設計判断、セキュリティ、品質、依存関係の記録へ移動できます。

## データとライセンス

章の例と比較用の固定ケースには、教材用に作成した架空の入力を使います。固定ケースの実行に外部データの取得は不要です。実モデルに送る入力と応答は[ローカルデータ](docs/GETTING_STARTED.md#ローカルデータ)として扱い、配布物には含めません。

本リポジトリの独自成果物は[MIT License](LICENSE)で提供します。第三者の商標、引用、[依存ライブラリ](docs/compliance/DEPENDENCIES.md)には、それぞれの権利者が定める条件が適用されます。
