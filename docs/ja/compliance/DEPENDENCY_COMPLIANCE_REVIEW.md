# 依存関係の適合性レビュー

[English](../../compliance/DEPENDENCY_COMPLIANCE_REVIEW.md) · [文書一覧](../index.md)

調査基準日: 2026-10-04
対象: Building LLM Systems 0.2.0の現行実行環境

本書は技術、ライセンス、データ処理の判断材料であり、法務、購買、情報管理上の最終承認ではない。バージョンはロックファイルで、監査結果は[品質と検証](../QUALITY.md)で確認する。

## 要約

| 分類 | 確認基準 | 判断 | 必要条件 |
| --- | --- | --- | --- |
| VS Code | Microsoft公式 | 適合 | `ms-python.python`と`ms-python.vscode-pylance`だけを推奨 |
| VS Code | 別途ライセンス手配不要 | 条件付き適合 | 公式VS Codeで開発・テスト用途に使用し、各規約を受諾 |
| VS Code | 脆弱性対策可能 | 適合 | 本体と拡張機能の自動更新、署名検証を維持 |
| Pythonパッケージ | 別途ライセンス手配不要 | 適合 | OSSの表示義務と再配布条件を遵守 |
| Pythonパッケージ | 脆弱性対策可能 | 適合 | `uv.lock`、`pip-audit`、定期更新を継続 |
| npmパッケージ | 別途ライセンス手配不要 | 適合 | OSSの表示義務と再配布条件を遵守 |
| npmパッケージ | 脆弱性対策可能 | 適合 | 直接依存の正確なバージョン、ロック、`npm audit`を継続 |
| OpenAI API | モデル個別ライセンス手配不要 | 条件付き | API契約、課金、社内の外部サービス承認が必要 |
| OpenAI API | 入力が学習へ利用されない | 適合 | データ共有へ明示的に同意しない |
| OpenAI API | プロバイダー側ログ | 残り得る | 通常の不正利用監視は最大30日。ZDRは別途承認 |
| Ollama／ローカルモデル | 現行実行環境 | 対象外 | 再導入時は実行ファイルとモデルを別々に再審査 |

## VS Code拡張機能

`.vscode/extensions.json`が推奨するのは次の2件だけである。Ruffなどの非Microsoft拡張機能は推奨せず、プロジェクトで固定したCLIをVS Codeタスクから実行する。

| 拡張機能 | Microsoft公式である根拠 | ライセンスの根拠と該当部分 | 判断 |
| --- | --- | --- | --- |
| Python `ms-python.python` | [Marketplace](https://www.marketplace.visualstudio.com/itemdetails?itemName=ms-python.python)の発行元はMicrosoftで、[パッケージ情報](https://github.com/microsoft/vscode-python/blob/main/package.json)は作成者をMicrosoft Corporationとする | パッケージ情報はMITを示す。Marketplaceでの配布にはMarketplace Termsも適用される | 公式。通常の開発利用に別途有償ライセンス購入は不要 |
| Pylance `ms-python.vscode-pylance` | [Marketplace](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance)では、Python拡張機能の既定言語サポートとしてMicrosoftが配布している | [Pylanceライセンス](https://marketplace.visualstudio.com/items/ms-python.vscode-pylance/license)は、Visual Studioの製品・サービスでアプリケーションを開発・テストするための導入と利用を許可する | 公式VS Codeでの本用途に適合。非公式VS Codeビルドでの利用は許諾前提から外れる |

「別途license手配不要」は、termsが存在しないという意味ではない。組織が承認した公式VS Code distributionを使い、Pylanceをstandalone再配布しない。

### 脆弱性対策

[VS Code Extension Marketplace](https://code.visualstudio.com/docs/configure/extensions/extension-marketplace)は、Marketplace拡張機能の署名、導入時の署名検証、拡張機能更新の自動確認・適用を説明している。したがって次を運用条件とする。

- VS Code本体と拡張機能の自動更新を有効にする
- 署名検証を無効化しない
- 無効化した拡張機能は自動更新されないため、再有効化前にバージョンを確認する
- Repositoryを開く前にWorkspace Trustを確認する
- Microsoftのセキュリティ情報と拡張機能のリリースを定期確認する

Python拡張機能は[MarketplaceのData and telemetry節](https://www.marketplace.visualstudio.com/itemdetails?itemName=ms-python.python)で利用データ送信と`telemetry.telemetryLevel`への追従を説明している。テレメトリー要件は組織のVS Code方針で設定する。

## Pythonパッケージ

### ライセンス

直接依存関係はいずれも寛容なOSSライセンスで、パッケージ利用自体に有償ライセンス購入は通常要求されない。再配布時は著作権表示、ライセンス本文、通知を維持する。

| パッケージ群 | 一次情報 | 該当部分 |
| --- | --- | --- |
| FastAPI | [fastapi/LICENSE](https://github.com/fastapi/fastapi/blob/master/LICENSE) | MIT |
| Starlette | [starlette LICENSE](https://github.com/Kludex/starlette/blob/master/LICENSE.md) | BSD-3-Clause |
| Pydantic / settings | [pydantic LICENSE](https://github.com/pydantic/pydantic/blob/main/LICENSE) / [settings LICENSE](https://github.com/pydantic/pydantic-settings/blob/main/LICENSE) | MIT |
| OpenAI Python SDK | [openai-python LICENSE](https://github.com/openai/openai-python/blob/main/LICENSE) | Apache-2.0 |
| Uvicorn | [uvicorn LICENSE](https://github.com/Kludex/uvicorn/blob/master/LICENSE.md) | BSD-3-Clause |
| uv / Ruff | [uv LICENSE](https://github.com/astral-sh/uv/blob/main/LICENSE-APACHE) / [ruff LICENSE](https://github.com/astral-sh/ruff/blob/main/LICENSE) | MIT / Apache-2.0 dual、MIT |
| mypy / pytest | [mypy LICENSE](https://github.com/python/mypy/blob/master/LICENSE) / [pytest LICENSE](https://github.com/pytest-dev/pytest/blob/main/LICENSE) | MIT |
| pip-audit | [pip-audit LICENSE](https://github.com/pypa/pip-audit/blob/main/LICENSE) | Apache-2.0 |

### 脆弱性対策

- `uv.lock`が成果物URLとハッシュを固定する
- ローカルセットアップは`uv sync --locked`を使う
- `pip-audit`で実行時・開発時依存関係を公開脆弱性データベースへ照合する
- Ruff、mypy、pytestで入力契約、ソース方針、失敗分岐を検査する
- 直接読み込むパッケージを直接依存関係として宣言し、間接依存関係へ依存しない

監査結果は実施時点で公開済みの脆弱性情報に限られ、未公開脆弱性がない保証ではない。

## npmパッケージ

React、React Router、Vite、Vitest、KaTeXはMIT、LucideはISC、TypeScriptとPlaywrightはApache-2.0、BiomeはMIT／Apache-2.0のデュアルライセンスである。利用に別途有償ライセンス購入は通常要求されないが、再配布条件は維持する。

情報源と該当部分:

- [React LICENSE](https://github.com/facebook/react/blob/main/LICENSE): MIT
- [React Router LICENSE](https://github.com/remix-run/react-router/blob/main/LICENSE.md): MIT
- [Vite LICENSE](https://github.com/vitejs/vite/blob/main/LICENSE): MIT
- [KaTeX LICENSE](https://github.com/KaTeX/KaTeX/blob/main/LICENSE): MIT
- [Lucide LICENSE](https://github.com/lucide-icons/lucide/blob/main/LICENSE): ISC
- [TypeScript LICENSE](https://github.com/microsoft/TypeScript/blob/main/LICENSE.txt): Apache-2.0
- [Playwright LICENSE](https://github.com/microsoft/playwright/blob/main/LICENSE): Apache-2.0
- [Biome licenses](https://github.com/biomejs/biome): MIT / Apache-2.0 dual

`package-lock.json`は解決済みバージョンと完全性ハッシュを固定し、導入は`npm ci`を使う。[npm audit公式文書](https://docs.npmjs.com/auditing-package-dependencies-for-security-vulnerabilities/)に従い、ロック変更時とリリース前に本番・開発依存関係の全体を監査する。

## OpenAI APIとSDK

### ライブラリとサービスの区別

`openai`はApache-2.0のOSSクライアントライブラリで、ライブラリ利用の追加購入は不要である。モデル呼び出しはOpenAI APIサービスであり、アカウント、クレジット／課金、適用されるサービス規約、データ処理承認が別に必要である。[SDK公式文書](https://developers.openai.com/api/docs/libraries)

本プロジェクトはOpenAI Python SDKをサーバーへ閉じ込め、モデルを`gpt-6-luna`と`gpt-6.1-sol`の許可リストに限定する。[OpenAI公式モデル一覧](https://developers.openai.com/api/docs/models)は、前者を費用重視の大量処理向け、後者を性能と費用の均衡向けとして掲載している。章別比較は1〜5回を逐次実行し、`store=False`、再試行`0`、タイムアウト`30`秒を指定する。

### 学習利用とプロバイダー側の保持

[OpenAIのデータ制御](https://developers.openai.com/api/docs/guides/your-data)の該当部分:

- APIデータは明示的なデータ共有への同意がない限り、モデルの学習／改善へ利用しない
- `/v1/responses`の「学習へのデータ使用」は「なし」
- 通常の不正利用監視ログはプロンプト／レスポンスを含み得て最大30日保持される
- Eligible customerは承認後にModified Abuse MonitoringまたはZero Data Retentionを設定できる
- `store=false`はResponses APIの保存済みレスポンスを作らない指定で、通常の不正利用監視をZDRへ変更する指定ではない
- ZDRが有効でない場合、対応モデルのプロンプトキャッシュがアプリケーション状態として保持され得る。暗号化されたキャッシュはGPUローカルに置かれ、最大保持期間は24時間である

したがって「学習利用なし」には適合するが、「プロバイダー側に一切残らない」には通常設定では適合しない。組織／プロジェクトのデータ共有と保持設定を利用前に確認する。

### ローカルでの保持

章別比較の入力、出力、応答状態、使用量、待ち時間、リクエストID、指示のハッシュは`data/app.db`へ保存する。APIキー、Authorizationヘッダー、開発者指示、未加工のSDKオブジェクトは保存しない。プロバイダー側とローカル側の保持は独立しており、`store=False`はSQLiteを削除しない。

## Ollamaの脆弱性記録

Ollamaとローカルモデルは現行実行環境に存在しない。この節は過去の審査要求と、将来再導入する場合の判断記録である。

### 報告された脆弱性

| CVE | 根本原因 | 攻撃による影響 |
| --- | --- | --- |
| `CVE-2026-42248` | Windows更新機能がダウンロードした更新実行ファイルの完全性・真正性を検証しない | 更新応答へ介入できる攻撃者が悪意ある実行ファイルを供給し得る |
| `CVE-2026-42249` | HTTP応答ヘッダー由来の値を未検証でローカルパスへ使い、パストラバーサルを許す | スタートアップディレクトリなどへ任意の実行ファイルを書き込み、永続的なコード実行につながり得る |

情報源と該当部分:

- [CERT Polskaの分析](https://cert.pl/en/posts/2026/04/CVE-2026-42248/): Windows版`0.12.10`から`0.17.5`を検証済みの脆弱な範囲とし、2件を連鎖すると自動・永続的なコード実行になり得ると説明する。
- [GitHub Advisory CVE-2026-42249](https://github.com/advisories/GHSA-7mp6-jmch-f3fh): 攻撃者が制御するヘッダーを`filepath.Join`へ渡し、準備ディレクトリ外へ書き込めると説明する。
- [Ollama PR #16100](https://github.com/ollama/ollama/pull/16100): Windows更新処理の堅牢化と検証テストを追加したマージコミット`3d5a011`。
- [堅牢化コミットとv0.24.0の比較](https://github.com/ollama/ollama/compare/3d5a011...v0.24.0): `v0.24.0`が堅牢化コミットを祖先に含むことを示す。

### バージョンと自動更新の判断

`0.24.0`以上は上記の堅牢化コミットを含むため、この2件だけを理由にWindows自動更新を停止しない。自動更新を止めると後続のセキュリティ修正を受け取れない期間が生じる。次を運用条件にする。

- `0.24.0`以上かつ組織が承認した現行バージョンを使う
- バージョン一覧とリリースノート／コミットの確認を継続する
- 自動更新または管理配布のどちらかでセキュリティ更新を適時適用する
- 外向き通信、更新元、エンドポイント保護を監視し、将来の更新機能の脆弱性を別途評価する

`0.24.0`以上という条件は、Ollama全体に他の脆弱性がないことを意味しない。

### ローカル限定運用とログ

[Ollama FAQ](https://docs.ollama.com/faq)は、ローカル実行のプロンプト／データをOllama側が見ないと説明する。一方、クラウド上のモデルは外部処理経路である。同FAQはクラウド機能を無効化する`OLLAMA_NO_CLOUD=1`も示す。

ローカル限定運用では、ローカルモデルを選ぶだけに依存せず次を明示する。

```text
OLLAMA_HOST=127.0.0.1:11434
OLLAMA_NO_CLOUD=1
OLLAMA_NOHISTORY=1
OLLAMA_DEBUG=0
OLLAMA_DEBUG_LOG_REQUESTS=0
```

[Ollamaの環境設定ソース](https://github.com/ollama/ollama/blob/main/envconfig/config.go)の該当部分では、`OLLAMA_NOHISTORY`はreadline履歴を無効化し、`OLLAMA_DEBUG_LOG_REQUESTS`は推論リクエストのディスクログを制御する。これは全ローカル成果物を消す設定ではない。GUIのチャット履歴、モデルファイル、アプリケーション／OSログ、端末履歴、クラッシュダンプ、呼び出し元アプリケーションのログを別に確認する。起動後に有効設定を確認し、履歴ファイルが生成されないことを実機で検証する。

### Ollama Cloudの扱い

Ollama Cloudを使う場合は、ローカル推論とは別サービスとして審査する。[Ollama FAQ](https://docs.ollama.com/faq)は、クラウド上のモデルでプロンプト／レスポンスをサービス提供のため処理するが、その内容を保存・記録せず、学習にも使わないと説明する。契約、アカウント、リージョン、利用メタデータ、機能変更を利用時点で再確認する。

### モデルのライセンス

Ollama実行ファイルのライセンスと、ダウンロードするモデルのライセンスは別である。モデルカード／レジストリにある利用範囲、商用利用、再配布、帰属表示、許容用途をモデル単位で確認する。小規模な3Bモデルを短時間の学習用途だけに使う場合も、用途の狭さだけでライセンス条件は消えない。

## 承認確認表

- [x] 推奨extensionがMicrosoft公式の2件だけであることを確認
- [x] プロジェクト本体へMIT Licenseを適用
- [ ] 公式VS CodeとPylance利用termsを組織条件へ照合
- [ ] OSS notice / license条件を確認
- [x] `pip-audit`と`npm audit`が許容状態であることを確認
- [ ] OpenAI API契約、課金、プロジェクト予算を承認
- [ ] OpenAIのデータ共有へ明示的に同意していないことを確認
- [ ] 通常の保持期間またはZDR要件を確認
- [ ] 架空データ限定とローカルSQLiteの保持を承認
- [ ] Ollama再導入時はバージョン、ネットワーク、ログ、モデルライセンスを再審査
