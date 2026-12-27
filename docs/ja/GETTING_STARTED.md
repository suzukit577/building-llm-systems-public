# セットアップと起動

[English](../GETTING_STARTED.md) · [文書一覧](index.md)

## 必要な環境

- Python `3.13.x`
- [uv](https://docs.astral.sh/uv/)
- Node.js 24以上とnpm
- OpenAI APIを使う場合だけプロジェクト単位のAPIキー

章本文、Pythonのバックエンド制御シミュレーター、固定ケース比較は、APIキーなしで利用できる。

## ローカル環境で起動する

### 初回のみ: 環境を準備する

```bash
cp .env.example .env
uv sync --locked --cache-dir .uv-cache
npm ci
```

この操作で、Git管理外の設定ファイル、Python仮想環境、Node.js依存関係を準備します。`.env`の`OPENAI_API_KEY`は任意です。空値の場合も、章本文、バックエンド制御シミュレーター、固定ケース比較は利用できます。

`uv.lock`または`package-lock.json`が更新された場合は、対応する同期コマンドをもう一度実行します。

```bash
uv sync --locked --cache-dir .uv-cache
npm ci
```

### 毎回: 開発サーバーを起動する

```bash
npm run dev
```

`npm run dev`は次の2プロセスを起動する。

| 提供画面 | URL | プロセス |
| --- | --- | --- |
| Web UI | `http://127.0.0.1:3000` | Vite開発サーバー |
| REST API文書 | `http://127.0.0.1:8000/api/docs` | Uvicorn / FastAPI |

Viteは`/api`を`8000`へプロキシする。両プロセスともループバックアドレスだけにバインドする。

終了するときは、`npm run dev`を実行したターミナルで`Ctrl+C`を押します。`.env`とインストール済みの依存関係は残るため、次回は`npm run dev`だけで起動できます。

## Ollamaで各章の実験を実行する

[Ollama](https://ollama.com/)を `127.0.0.1:11434` で起動します。デスクトップアプリが起動済みならそのまま使えます。未起動の場合は別のターミナルで `OLLAMA_NO_CLOUD=1 ollama serve` を実行します。各章では生成モデルを一つ選びます。旅費の実験には、規程を検索する `nomic-embed-text-v2-moe` も必要です。全モデルを比較する場合は次の五つを取得してください。

```sh
ollama pull qwen2.5:3b
ollama pull nomic-embed-text-v2-moe
ollama pull qwen2.5:7b
ollama pull gemma3:4b
ollama pull llama3.1:8b
```

各章の「Model」でOllamaのモデルを選び、架空の入力と送信先を確認してから「Repetitions」で1〜5回を指定します。第2章では「Text (no schema)」と「JSON Schema」を切り替えられます。モデルのタグが同じでも中身が変わるため、`ollama list` の識別値を[実測条件](QUALITY.md#旅費申請の実測結果)と照合してください。モデルの重みは別途取得し、それぞれのライセンスに従います。

## 旅費申請をローカルで試す

1. [第4章](http://127.0.0.1:3000/chapters/retrieval-evidence#expense)で「Rail」を選び、「Current policies only」にチェックを入れて上限を2件にします。「Search policies」で質問と架空の規程7件を埋め込み、対象の版を絞ってからコサイン類似度順に並べ、検索結果を保存します。
2. 「Run next call」で規程を渡さない場合の判断を確認します。「Run remaining calls」で同じ検索結果を使った単独の判断と4役の判断を比較します。各行を開くと、理由、引用元、上限額、トークン数と所要時間が分かります。
3. 同じタブを再読み込みし、「Load saved run」を押すと、タブに記録した直近の実行IDでSQLiteから状態を復元できます。再検索すると直近のIDは変わりますが、以前の記録もSQLiteに残ります。承認を再送するときは新しい検索を始めないでください。
4. 承認待ちになったら「Simulate a lost response after approval」を選び、「Approve mock claim」を押します。保存後にブラウザーが応答を破棄します。「Retry approval」で同じ承認結果が返ることを確認します。保留または却下で模擬申請は作成されません。
5. ホテル、タクシー、会食でも試し、判断と根拠を別々に比較します。検索条件を変えるときは一度に一つだけ変えます。失敗したら `ollama list` とサーバーの状態を確認して、保存した段階から再開してください。

[生成](https://docs.ollama.com/api/chat)と[埋め込み](https://docs.ollama.com/api/embed)にはローカルのOllamaを使います。失敗時に有料のAPIへ切り替える処理はありません。

ブラウザーを使わずに[4例の比較](QUALITY.md#旅費申請の実測結果)を再現するには、五つのモデルを用意し、Ollama を起動した状態で次のコマンドを順に実行します。2 回目は逆順に実行します。各コマンドは一時DBを使い、ローカルで埋め込みを4回、チャットを24回実行します。各申請の判断と二つの採点結果、トークン数、所要時間をJSONで出力し、人の承認に進む前に終了します。

```bash
uv run --locked python scripts/compare_local_claims.py --model qwen2.5:3b
uv run --locked python scripts/compare_local_claims.py --model gemma3:4b
uv run --locked python scripts/compare_local_claims.py --model qwen2.5:7b
uv run --locked python scripts/compare_local_claims.py --model llama3.1:8b
```

## OpenAI APIを使う場合

章別のモデル比較を使う場合は、Git管理外の`.env`へAPI keyを設定する。バックエンド制御シミュレーターと固定ケース比較には必要ない。まだ作成していない場合はexampleを複製する。

```bash
cp .env.example .env
```

```dotenv
OPENAI_API_KEY=<project-scoped key>
```

`.env`はGit管理対象外であり、実値を`.env.example`へ書かない。OS環境変数の`OPENAI_API_KEY`も利用でき、両方に値がある場合はOS環境変数を優先する。

一時的にOS環境変数だけを使う場合は、起動前に次のように設定する。

macOS / Linux:

```bash
export OPENAI_API_KEY="<project-scoped key>"
npm run dev
```

PowerShell:

```powershell
$env:OPENAI_API_KEY = "<project-scoped key>"
npm run dev
```

キーはブラウザー配布物、SQLite、アプリケーションログへ保存しない。`.env`の権限を所有者だけが読める状態にし、利用前にプロジェクト予算、データ共有、保持期間を組織のルールと照合する。

### 章別のモデル比較を実行する

各章ページの「Compare repeated model calls」では、画面に表示した一つの開発者指示と架空入力を同じモデルへ送る。モデルと1〜5回の反復回数を選び、入力と保存範囲を確認してから実行する。

FastAPIはモデル許可リスト、反復上限、タイムアウト、出力上限を検証する。各呼び出しは逐次実行し、Providerが確定した完了・不完全応答を`data/app.db`へ状態付きで保存する。画面には入力、開発者指示、保存範囲を実行前に表示する。第2章では指示だけでJSONを求めるText出力とProviderが強制するJSON Schemaを切り替え、保存後に同じ契約検査を適用できる。

## 本番相当のローカル起動

Viteの静的ファイルをビルドし、FastAPIだけでUIとAPIを配信する。

```bash
npm run build
npm run start
```

- UI: `http://127.0.0.1:3000`
- REST API文書: `http://127.0.0.1:3000/api/docs`
- ヘルスチェック: `http://127.0.0.1:3000/api/v1/health`

## ローカルデータ

| データ | 保存場所 | Gitでの扱い |
| --- | --- | --- |
| 章別比較の入出力、応答状態、使用量、待ち時間、リクエストID、指示のハッシュ | `data/app.db` | 管理対象外 |

SQLiteにはモデルへの入力と出力が含まれる。架空データだけを使い、保持期間の終了時はサーバーを停止し、`data/app.db` と、残っている場合は `data/app.db-wal`、`data/app.db-shm` を利用者が削除する。

## 開発時の検証

```bash
npm run check
npm run test:e2e
npm run audit
```

`npm run check`はPythonとWebのリント、整形確認、型検査、単体・方針テスト、本番ビルドをまとめて実行する。

## よくある問題

### OpenAIの実行ボタンが無効になっている

FastAPIプロセスから`.env`またはOS環境変数の`OPENAI_API_KEY`を解決できていない。バックエンド制御シミュレーターと固定ケース比較はそのまま利用できる。

### UIは開くがAPI呼び出しに失敗する

開発環境では、Uvicornの`8000`とViteの`3000`の両方が起動しているか確認する。本番相当の起動では、先に`npm run build`を実行する。

### uvが別の仮想環境を使う

リポジトリルートで`uv sync --locked --cache-dir .uv-cache`を実行する。仮想環境のパスは`.venv`、プロジェクト名は`building-llm-systems`である。

## データの再実行と復旧

保存結果の更新、部分失敗からの再実行、完了判定は [データ処理の実践手順](maintainers/DATA_ENGINEERING_PRACTICE.md) を参照する。
