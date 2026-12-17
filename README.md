# Building LLM Systems

When a language model proposes an action, what should the application check before it acts?
This eight-chapter guide in Japanese pairs each design question with a Python experiment, from checking evidence to enforcing tool permissions and stopping an agent loop.
[Browse the chapters](#章構成) or [run the experiments locally](#クイックスタート) with fictional data and no API key. Live OpenAI calls are optional.

本リポジトリは、LLMを組み込んだシステムでモデルに任せてはいけない責任を見つけ、それを検証、権限、状態、評価、停止条件として実装する方法を、技術ガイドと設計実験で確かめるプロジェクトです。

![Building LLM Systemsのホーム画面](docs/assets/building-llm-systems-overview.jpg)

## 何を確かめるか

モデルが文章を生成できることと、その出力をソフトウェアとして利用できることは同じではありません。本リポジトリでは、モデル呼び出しの外側に必要な責任を三つの観点で整理します。

| 観点 | 確認すること |
| --- | --- |
| 観測 | 入力、出力、証拠、使用量、待ち時間、失敗原因を分けて記録できるか |
| 評価 | 形式、課題達成、重大失敗を、固定したケースと判断条件で区別できるか |
| 制御 | 権限、予算、停止条件、保存、再試行をアプリケーションが所有しているか |

特定の方法を正解として提示するものではありません。各実験で固定した条件、観測できた結果、結論できない範囲をコードと対応づけます。

## 読む・動かす・実装を追う

各章は一つの設計問題を扱います。

1. 技術ガイドで、失敗の原因とアプリケーションが持つべき境界を確認する
2. APIキー不要のPython実験で、一入力の判断過程と固定ケースの構成差を比較する
3. 任意で同じ入力をOpenAI APIへ1〜5回送り、応答状態、出力、使用量、待ち時間の差をbatch単位で観測する
4. 参照実装のファイルとテストから、その境界をコード上で追う

OpenAI APIを使わない場合も、章本文、制御シミュレーター、固定ケース比較を利用できます。すべての例は架空データです。

## 章構成

| 章 | 設計問題 | 中心となる問い |
| --- | --- | --- |
| 1 | 確率・サンプリング・不確実性 | 同じ入力から異なる出力が得られるシステムをどうテストするか |
| 2 | 契約と評価 | 形式が正しい出力をいつ受け入れられるか |
| 3 | コンテキスト・記憶・状態 | 会話の連続性をどこへ保存し、誰が入力へ組み立てるか |
| 4 | 検索と証拠 | 検索した文書はどの主張をどこまで支持するか |
| 5 | ツールと副作用 | 誰の権限でモデルの提案を外部操作へ変えるか |
| 6 | エージェントループと制御 | どの予算と停止条件で反復を許容するか |
| 7 | 協調と引き継ぎ | 分業は独立した情報を増やし、失敗を減らすか |
| 8 | 本番運用と人間の判断 | 誰がどの証拠でリリースと停止に責任を負うか |

`/handbook`は章の入口を示し、詳細な解説と設計実験は各章ページに集約しています。章同士は独立しており、現在の設計課題に近い章から確認できます。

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

ブラウザーは表示と操作を担当します。入力検証、判断規則、モデル許可リスト、出力上限、再試行、保存はPython側が所有します。モデル出力を事実、認可済み操作、永続状態として直接採用しません。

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

固定ケースの結果は、登録済みの架空入力と判断規則に対する比較です。未登録入力、業務データの母集団性能、モデル更新後の挙動を保証しません。最新の検証結果は[品質と検証](docs/QUALITY.md)、データ送信と保持は[セキュリティ](docs/SECURITY.md)に記録します。

## ドキュメント

[ドキュメント索引](docs/README.md)から、セットアップ、章構成、アーキテクチャ、設計判断、セキュリティ、品質、依存関係の記録へ移動できます。

## データとライセンス

章の例と比較用の固定ケースには、教材用に作成した架空の入力を使います。固定ケースの実行に外部データの取得は不要です。実モデルに送る入力と応答は[ローカルデータ](docs/GETTING_STARTED.md#ローカルデータ)として扱い、配布物には含めません。

本リポジトリの独自成果物は[MIT License](LICENSE)で提供します。第三者の商標、引用、[依存ライブラリ](docs/compliance/DEPENDENCIES.md)には、それぞれの権利者が定める条件が適用されます。
