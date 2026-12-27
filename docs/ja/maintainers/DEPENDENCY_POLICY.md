# 依存関係の方針

[English](../../maintainers/DEPENDENCY_POLICY.md) · [文書一覧](../index.md)

## 依存関係を指定するファイル

| エコシステム | 直接指定 | 解決済みロック |
| --- | --- | --- |
| Python | `pyproject.toml` | `uv.lock` |
| Web | `package.json` | `package-lock.json` |
| 実行環境のバージョン | `.python-version`, `.nvmrc` | CIのセットアップ |

Pythonは`uv sync --locked`、Webは`npm ci`で導入する。手作業でロックファイルだけを編集しない。

## 追加基準

依存関係を追加する前に、標準ライブラリまたは既存依存で実現できないか確認する。追加時は次を記録する。

- 実装上の必要性と標準ライブラリでは不足する理由
- ライセンスと再配布条件
- 保守状況とリリース頻度
- 公開された脆弱性情報と更新手段
- 間接依存関係、ネイティブビルド、インストールスクリプト
- ネットワーク、テレメトリー、秘密情報、データ保持への影響
- 削除または代替への移行経路

ソースコードから直接読み込むパッケージは直接依存関係へ宣言する。間接依存関係の偶然の存在へ依存しない。

## 現在の責務分担

- FastAPI / Starlette: HTTP、OpenAPI、ミドルウェア、静的配信
- Pydantic / pydantic-settings: 通信契約と環境設定
- OpenAI Python SDK: Responses API接続
- Python標準`sqlite3`: 永続化。ORMは追加しない
- React / React Router: 表示とブラウザールート
- Lucide React: アイコン
- Vite: フロントエンドのビルドと開発用プロキシ
- Ruff / mypy / pytest: Pythonの品質管理
- Biome / TypeScript / Vitest / Playwright: Webの品質管理

同じ責任を持つライブラリを並行導入しない。

## OpenAIとの境界

- 直接リクエストには公式`openai` Pythonパッケージを使う
- モデルはサーバーの許可リストで管理する
- APIキーはGit管理外の`.env`またはサーバーのOS環境変数からだけ読む
- Responses API requestへ`store=False`を明示する
- SDKの自動再試行は`0`とし、処理全体の再試行をアプリケーション方針で判断する
- LangChain、LangGraph、Agents SDKは比較評価なしに共通実行環境へ導入しない

## バージョン方針

`pyproject.toml`は互換範囲、`uv.lock`は実際の解決済みバージョンを記録する。`package.json`の直接依存関係は正確なバージョンを保存する。

依存関係の更新は一つのエコシステム単位で行い、API移行、ロック差分、脆弱性情報、テスト結果をレビューする。メジャー更新は挙動変更として扱う。

[Dependabot](../../../.github/dependabot.yml)は、ReactとReact DOMの通常更新を同じグループにまとめる。両方のバージョンをそろえて動作を確認する。その他の依存関係は、マイナー更新とパッチ更新をuv、npm、GitHub Actionsごとにまとめ、メジャー更新は個別に確認する。セキュリティ更新にはこのグループ分けを適用しない。

## 検証

```bash
uv sync --locked --cache-dir .uv-cache
npm ci
npm run check
npm run test:e2e
npm run audit
```

`npm run audit`はnpmの全ロック依存と、`uv.lock`からexportした全依存グループを検査する。ローカルproject自身は公開packageではないためPython監査対象から除外する。Security workflowはpull request、`main`へのpush、週次schedule、手動実行で同じコマンドを実行する。

監査0件は実行日時点の既知脆弱性情報に対する結果である。修正版がない脆弱性は、到達可能性、入力経路、権限、代替パッケージを評価し、抑止策と期限を適合性レビューへ記録する。例外を設ける場合は脆弱性ID、理由、緩和策、失効日を記録し、監査コマンドへ無期限の除外を追加しない。
