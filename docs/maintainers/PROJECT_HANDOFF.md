# プロジェクト引き継ぎ

更新日: 2026-11-15

## 現在の目的

Building LLM Systemsは、LLMを組み込んだシステムでモデルに任せてはいけない責任を見つけ、検証、権限、状態、評価、停止条件として実装する方法を確かめる技術ガイドと参照実装である。

特定の方法を唯一の正解として提示しない。架空データを使い、前提、観測、失敗条件、適用限界をコードと対応づける。

## 現在の構成

- `/handbook`は8章の設計問題を選ぶ索引
- `/chapters/<slug>`は解説、設計実験、参照実装を確認する画面
- Pythonが判断規則、REST API、OpenAI接続、SQLiteを所有
- ReactとTypeScriptは入力、実験条件、結果を表示
- 開発時はViteとUvicorn、本番相当のローカル実行はFastAPI単一プロセス
- APIキーなしで章本文、一入力の制御実験、固定ケース比較を利用可能
- APIキーがある場合だけ、章別のモデル比較を1〜5回逐次実行
- モデル実行はbatch、応答形式、完了状態を記録し、保存値から要約と第2章の契約検査を再計算
- 固定ケース比較は観測したsimulationと仮定した`declared`結果を画面上で区別

章横断の非同期評価ジョブ、専用統計、専用SQLiteテーブル、独立した評価画面は削除した。追加の配備経路は持たない。

## 情報の正本

| 対象 | 正本 |
| --- | --- |
| プロジェクトの入口 | `README.md` |
| 章本文と実装演習 | `src/building_llm_systems/content/chapters.json` |
| 章別のモデル入力 | `src/building_llm_systems/content/experiment_prompts.json` |
| 固定ケースと判断規則 | `src/building_llm_systems/domain/labs/` |
| REST契約 | FastAPIのモデル／ルーターと`/api/v1/openapi.json` |
| 実行時境界 | `docs/ARCHITECTURE.md` |
| 章構成 | `docs/CURRICULUM.md` |
| 設計判断 | `docs/ENGINEERING_DECISIONS.md` |
| セキュリティ境界 | `docs/SECURITY.md` |
| 最新の検証結果 | `docs/QUALITY.md` |
| 依存関係 | `pyproject.toml`、`uv.lock`、`package.json`、`package-lock.json` |

章本文を技術ガイドと章ページで別々に管理しない。`chapters.json`をPydanticで検証し、Reactも同じデータを読む。

## 実行とデータ

- Python `3.13.x`、uv、Node.js `24.x`
- 開発: Vite `3000`、Uvicorn `8000`
- 本番相当のローカル実行: FastAPI `3000`
- SQLite: `data/app.db`、Git管理対象外
- OpenAI: `store=False`、再試行`0`、タイムアウト`30`秒、出力上限800トークン
- 許可モデル: `gpt-6-luna`、`gpt-6.1-sol`
- Host: `127.0.0.1`、`localhost`だけを許可
- Browserからの書き込み: local `Origin`だけを許可

SQLiteへはProviderが確定した完了・不完全の`ExperimentRun`を保存する。batch、応答形式、入出力、状態、使用量、待ち時間、リクエストID、開発者指示のSHA-256を含む。APIキー、Authorizationヘッダー、開発者指示の本文、未加工のSDK応答、プロバイダーのエラー本文は保存しない。

## モジュール境界

- `api`: HTTP契約、入力検証、エラー変換
- `domain`: モデルへ委ねない判断規則と固定ケース
- `services`: 一回のOpenAI呼び出しと1〜5回の逐次処理
- `infrastructure`: SQLite接続、スキーマ、実行記録
- `models`: Pydanticの通信・保存契約
- `frontend/src`: ルート、APIクライアント、ページ構成
- `components`: 再利用する章表示と実験UI

行数だけを理由に分割しない。異なるdomain concept、外部integration、persistence、state lifecycle、security boundary、test boundaryが混在する場合だけ再構成する。現在の章別固定ケースは`domain/labs/foundations.py`と`controls.py`に分け、共通集計を`common.py`、解決を`catalog.py`が所有する。

## 検証

通常の変更では次を実行する。

```bash
npm run check
git diff --check
```

UIを変更した場合は次も実行する。

```bash
npm run test:e2e
```

依存関係またはセキュリティ境界を変更した場合は次も実行する。

```bash
npm audit
uv run --cache-dir .uv-cache pip-audit
```

結果と未検証項目は[品質と検証](../QUALITY.md)へ記録する。

## 次の作業と完了条件

2026-11-15に、既存の中心テーマを維持し、[通読時の説明順](../CURRICULUM.md#通読時の説明順)を定めた。各項目の実施状況は下表に記録する。章本文の改訂や追加の実モデル評価は未実施である。

| 作業 | 依存関係 | 現状 | 完了条件 |
| --- | --- | --- | --- |
| B1. 主張と証拠の対応を整理 | 既存8章、固定ケース、参照実装、品質記録 | 2026-11-15完了。8章の中心命題・実験計画・参照実装を照合し、全18候補を実行。[対応表と限界](../QUALITY.md#章の主張と証拠の対応)を記録 | 各章の主張が、規則による計算、仮定した結果、実モデル観測のどれに依拠するかを追える |
| B2. 基準案と候補案の失敗条件を確認 | B1、章ごとの共通ケースと判断条件 | 固定ケース比較あり。今回の全章点検は未実施 | 重大失敗、過剰な拒否、費用・待ち時間を区別し、未計測の項目と未知入力への限界を明記する |
| B3. 章間の接続を本文で確認 | B1・B2 | 通読方針を文書化。章本文の更新は未実施 | 各章が何を解決し、何を後段の判断へ残すかを説明できる。必要な改訂は `chapters.json` を正本として行い、内容テストと表示へ反映する |
| B4. 実モデルの観測が必要な問いを絞る | B1〜B3、固定した条件と送信範囲 | 任意実行の経路あり。現行条件の追加実API観測は未実施 | 観測の要否と未実施理由を残す。実行する場合は少数反復の結果と母集団性能を区別し、条件と限界を品質記録へ残す |

候補案が全ケースで優れることを完成条件にしない。読み手が、観測された失敗、規則の責任範囲、未確認事項から設計を選べることを本編の完成条件とする。実行結果と状態の更新先はこの表と [品質と検証](../QUALITY.md) とし、別の管理台帳は追加しない。

## 公開前に残る人間の判断

- 既存の非公開Git履歴は公開せず、現行ツリーから公開用の単一初回コミットを作る
- 公開用コミットにはGitHubのnoreplyメールなど公開可能な作者情報を使う
- 旧履歴に含まれるPDFの出自と再配布条件を人間が確認する
- 公開用履歴を秘密情報スキャナーで検査する
- Dependabot alerts、secret scanning、push protection、非公開脆弱性報告を公開時に有効化する
- リポジトリのvisibility変更は、現行画面と公開用履歴の目視承認後に別操作で行う

公開履歴の初期化やvisibility変更を、通常の実装変更と同じ作業で実行しない。

## 2026-11-22 のデータ処理整備

[実践手順](DATA_ENGINEERING_PRACTICE.md)と既存 transaction テストを更新した。検証結果は [品質記録](../QUALITY.md)に記載した。実 API・実データ復旧・本人の理解確認は未実施。独立レビューと commit・push は今回行っていない。
