# 依存関係一覧

[English](../../compliance/DEPENDENCIES.md) · [文書一覧](../index.md)

調査基準日: 2026-10-09

Python の依存関係は `pyproject.toml`、Web の依存関係は `package.json` で指定する。解決済みのバージョンはそれぞれ `uv.lock` と `package-lock.json` で確認する。表には調査日時点の解決値を載せている。

## Python実行環境

| パッケージ／基盤 | 固定バージョン | ライセンス | 用途 |
| --- | ---: | --- | --- |
| Python | `3.13.x` | PSF License | 実行環境、標準`sqlite3` |
| `fastapi` | `0.142.2` | MIT | REST API、OpenAPI |
| `starlette` | `1.7.0` | BSD-3-Clause | ミドルウェア、SPA静的配信 |
| `pydantic` | `2.13.5` | MIT | リクエスト、レスポンス、教材契約 |
| `pydantic-settings` | `2.15.0` | MIT | `.env`／OS環境変数の設定読込 |
| `openai` | `3.24.0` | Apache-2.0 | Responses API client |
| `uvicorn[standard]` | `0.54.0` | BSD-3-Clause | ASGIサーバー |

## Python開発環境

| パッケージ | 固定バージョン | ライセンス | 用途 |
| --- | ---: | --- | --- |
| `ruff` | `0.16.10` | MIT | 整形、リント、読み込み順序 |
| `mypy` | `2.4.0` | MIT | 厳格な型検査 |
| `pytest` | `9.1.1` | MIT | 単体、API、方針テスト |
| `pytest-cov` | `7.1.0` | MIT | 網羅率計測との統合 |
| `httpx` | `0.28.1` | BSD-3-Clause | FastAPIテストクライアントの通信 |
| `pip-audit` | `2.10.1` | Apache-2.0 | Pythonの既知脆弱性走査 |

`uv 0.11.8`は環境とロックの管理に使用する。

## Web実行時依存関係

| パッケージ | 正確なバージョン | ライセンス | 用途 |
| --- | ---: | --- | --- |
| `react` / `react-dom` | `19.3.0` | MIT | 対話型学習UI |
| `react-router-dom` | `7.18.4` | MIT | クライアント側ルーティング |
| `lucide-react` | `1.51.0` | ISC | UIアイコン |
| `katex` | `0.19.0` | MIT | TeX数式のHTML／MathML組版 |

本番相当のサーバーはPythonであり、Web実行時パッケージはVite配布物へ組み込まれる。

## Web開発環境

| パッケージ | 正確なバージョン | ライセンス | 用途 |
| --- | ---: | --- | --- |
| `vite` | `8.3.2` | MIT | フロントエンドのビルド／開発サーバー |
| `@vitejs/plugin-react` | `6.1.1` | MIT | React変換 |
| `typescript` | `6.0.3` | Apache-2.0 | 厳格な型検査 |
| `@biomejs/biome` | `2.5.15` | MIT / Apache-2.0 | 整形、リント、読み込み順序 |
| `vitest` / `@vitest/coverage-v8` | `5.0.3` | MIT | 教材、文書、方針テスト |
| `@playwright/test` | `1.63.0` | Apache-2.0 | デスクトップ／モバイルのブラウザーテスト |
| `concurrently` | `10.0.6` | MIT | ローカルAPI／UIプロセスのライフサイクル |
| `@types/node` | `26.6.4` | MIT | Node.js型定義 |
| `@types/react` / `@types/react-dom` | `19.3.0` | MIT | React型定義 |

## 基盤となる依存関係

- VS Code拡張機能: Microsoft Python `ms-python.python`とPylance `ms-python.vscode-pylance`を推奨する。
- OpenAI API: SDKライセンスとは別に、APIアカウント、課金、サービス規約、組織承認が必要である。
- SQLite: 外部パッケージではなくPython標準`sqlite3`を使う。
- Ollama: 現行の実行時・開発時依存関係、モデルダウンロードに含まれない。

## 監査の証跡

最終結果は[品質と検証](../QUALITY.md)で確認する。ライセンス、VS Code、OpenAIのデータ制御、Ollama脆弱性の情報源と判断は[依存関係の適合性レビュー](DEPENDENCY_COMPLIANCE_REVIEW.md)に記録する。
