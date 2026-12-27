# セキュリティとデータ境界

[English](../SECURITY.md) · [文書一覧](index.md)

## 対象範囲

Building LLM Systemsは、一人の利用者がローカル端末で動かすアプリケーションである。公開された複数利用者向けサービスとして設計していない。インターネットへ公開する場合は、認証、認可、流量制限、遠隔保存、CSRF、不正利用への対策を別途設計する。

## 信頼境界

```text
ブラウザー
  -> ローカルFastAPI REST API
      -> OpenAI API
      -> Ollama (127.0.0.1:11434)
      -> ローカルSQLite
```

- ブラウザーはAPIキー、プロバイダークライアント、未加工のAuthorizationヘッダーへアクセスしない
- FastAPIは`Host`を`127.0.0.1`と`localhost`へ限定し、DNS rebindingによる別hostへの到達を拒否する
- Browserが送る非安全methodの`Origin`をlocal URLに限定する。`Origin`を付与しないCLI clientはローカル用APIの対象として許可する
- Pydanticは全リクエストをサーバー側で検証し、モデルを許可リストへ制限する
- OpenAIへのリクエストは`store=False`、自動再試行`0`、タイムアウト`30`秒、出力上限800トークンを使う
- SQLiteはProviderが確定した完了・不完全応答の入出力、状態、使用量、待ち時間、リクエストID、開発者指示のSHA-256を保存する。APIキー、Authorizationヘッダー、開発者指示の本文、プロバイダーのエラー本文は保存しない
- ツール実行の実験は、提案、検証、認可、承認、実行を別の状態として扱う
- `/api/v1/labs`の評価スイートは、登録済み候補案と架空の固定ケースだけを使い、外部送信とSQLite保存を行わない
- `/api/v1/runs`は1リクエスト1〜5回の上限を検証する。実モデルの実行ボタンの直前に、入力と開発者指示の送信先、実行回数、API利用料、ローカル保存の範囲と入力禁止事項を表示する。固定ケース比較には適用しない
- 反復実行は逐次処理し、各呼び出しが完了または不完全と確定した直後に保存する。後続呼び出しが失敗しても保存済み記録は残す
- プロバイダーのエラー本文はブラウザーや通常ログへ返さない

## ブラウザー側の制御

FastAPIはUIとAPIへ次のヘッダーを付与する。

- `Content-Security-Policy`: 通常画面ではsame-originのscript / style / connectだけを許可
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: no-referrer`
- カメラ、マイク、位置情報をPermissions Policyで無効化

SPAのフォールバックは拡張子のないブラウザールートだけへ適用し、欠落ファイルをHTMLの200応答で隠さない。

`/api/docs`だけはFastAPI既定のSwagger UIを表示するため、jsDelivrのscriptとstyle、および初期化用のinline scriptを専用CSPで許可する。この例外を通常画面とAPI応答へ適用しない。

## データ方針

- 架空データだけを入力する
- 個人情報、顧客情報、秘密情報、未公開業務データを送らない
- `data/app.db`とそこに含まれるモデル入出力、応答状態、使用量、待ち時間、リクエストID、指示のハッシュは利用者がローカルで管理する
- スクリーンショット、Issue、コミットへモデル入力、リクエストID、秘密情報を含めない
- `data/app.db`、`.env`、ローカルキャッシュはGit管理から除外する

OpenAI APIのデータは、利用者がデータ共有へ明示的に同意しない限り、学習へ使用されない。通常の不正利用監視ログは最大30日保持され得る。`store=False`はResponses APIの保存済みレスポンスを作らない指定だが、Zero Data Retentionを有効にせず、不正利用監視ログやプロンプトキャッシュを無効化する指定でもない。情報源と適合判断は[依存関係の適合性レビュー](compliance/DEPENDENCY_COMPLIANCE_REVIEW.md)を参照する。

## ローカルでの保持

`ExperimentRun`はモデルへの入力と出力を含む。削除UIは現時点で実装していないため、保持期間の終了時はサーバー停止後に次を削除する。

- ローカル実行: `data/app.db`と関連する`-wal` / `-shm`
- 出力物: スクリーンショットなど、利用者が別途保存したファイル

## 依存関係の制御

- Python依存関係は`uv.lock`、npm依存関係は`package-lock.json`で固定する
- Python実行時パッケージは`uv sync --locked`、Webパッケージは`npm ci`で導入する
- `.github/dependabot.yml`でuv、npm、GitHub Actionsの更新を毎週確認する
- `npm run audit`でnpmの全ロック依存と、ローカルproject自身を除くuvの全依存グループを検査する
- `.github/workflows/security.yml`はpull request、`main`へのpush、週次schedule、手動実行で依存関係を監査し、GitleaksでGit履歴と追跡対象を走査する
- Ruff、mypy、Biome、TypeScript、pytest、Vitest、Playwrightを挙動変更時に実行する

依存関係の監査はPyPIとnpmの脆弱性情報へオンラインで照会する。CIには秘密情報と書込権限を与えず、修正やロック更新を自動実行しない。依存監査は公開済みの既知脆弱性、秘密情報走査は検知ルールに合致する値だけを対象とする。いずれも0件は未知の問題がない保証ではない。

## 脆弱性の報告

サポート対象は`main`の最新commitだけである。脆弱性の詳細を公開Issueへ書かず、公開時に有効化する[GitHubの非公開脆弱性報告](https://github.com/suzukit577/building-llm-systems-public/security/advisories/new)を利用する。報告には、影響、再現条件、対象versionまたはcommit、確認できる範囲の回避策を含める。認証情報、個人情報、第三者の秘密情報は添付しない。

GitHubの非公開脆弱性報告は公開repositoryで利用できる機能であるため、repositoryを公開する操作と同時に有効化し、報告画面が利用できることを確認する。有効化が確認できるまでは公開完了としない。

## 公開リポジトリの確認

公開前に現行ツリーとGit履歴を秘密情報スキャナーで検査する。生成したPNG、SQLite、テスト追跡情報に秘密情報やローカルパスが残っていないかも確認する。

公開時にDependabot alerts、Dependabot security updates、secret scanning、push protection、非公開脆弱性報告を有効化する。設定後は、Security画面と非公開報告URLを実際に開いて確認する。

## ローカルのOllama

Pythonは `127.0.0.1:11434` に直接接続する。リクエストで任意のURLは指定できない。章ごとの比較は入力と開発者指示をローカルの選択モデルに渡す。旅費実験では架空の例だけを使う。前段の出力も未検証の提案として扱う。モデルが失敗してもOpenAIに切り替えない。Ollamaの実行環境、ログとモデルの取得元は別に確認する。

旅費の提案と根拠はSQLiteに、直近の旅費実験のIDはブラウザーの `sessionStorage` に残る。タブを閉じてもDBの記録は消えない。ローカルデータの保持と削除の手順は旅費実験にも適用する。
