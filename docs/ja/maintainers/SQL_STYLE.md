# SQLコーディング規約

[English](../../maintainers/SQL_STYLE.md) · [文書一覧](../index.md)

## 目的

Python 標準の `sqlite3` を安全に使い、SQL の構造、実行時の値、row grain、日時、保存対象、transaction 境界を review できる状態に保つ。この文書を Building LLM Systems の project-local SQL profile とする。

## 適用範囲

- `src/building_llm_systems/infrastructure/` の SQLite connection、schema、repository。
- SQLite の挙動を確認する test。
- `data/app.db` に保存するモデル実行。

## 値と SQL を分離する

実行時に決まる値は SQL 文字列へ補間せず、`sqlite3` の `?` placeholder と parameter sequence を使う。

```python
query_select_runs = """
    SELECT
      id, chapter_slug, model, created_at
    FROM experiment_runs
    WHERE chapter_slug = ?
    ORDER BY created_at DESC
    LIMIT ?
"""
rows = connection.execute(query_select_runs, (chapter_slug, limit)).fetchall()
```

- f-string、`str.format()`、文字列結合、`%` 演算で値を SQL へ埋め込まない。
- Table 名、column 名、sort direction、operator は placeholder へ bind できない。固定 SQL を選ぶか、code 内の allowlist から写像する。
- 動的な identifier が不要な設計を優先する。
- 複数行または再利用する SQL は、役割が分かる `query_<動作>_<対象>` へ格納する。
- 固定した短い `PRAGMA`、transaction 制御文、単純な query literal は直接実行できるが、実行時 data を含めない。

`tests/python/test_sql_policy.py` は、`execute()`、`executemany()`、`executescript()` へ f-string、連結、format call 等で組み立てた SQL を渡す変更と、parameter のない `?` placeholder を検出する。識別子、row grain、transaction の意味は review でも確認する。

## Schema と row grain

| Table | 一行の意味 | Key |
| --- | --- | --- |
| `expense_runs` | 旅費規程の検索条件、検索結果、最大6回の観測、判断状態を含む最新のチェックポイント | `id` |
| `mock_claims` | 承認確定時に保存する模擬申請の金額（円） | `run_id` が主キーと外部キーを兼ねる |
| `experiment_runs` | Providerが完了・不完全と確定した一回の model request | `id` |

- `SELECT *` を新規 SQL へ追加せず、repository が返す contract に必要な column を明示する。既存 query を変更するときも明示列へ移行する。
- `INSERT` は対象 column を明示する。
- `NOT NULL`、`CHECK`、`PRIMARY KEY` は application validation の代替ではなく、永続化境界の invariant として保つ。
- スキーマは `infrastructure/database.py` で定義する。既存 DB と互換でない変更には migration または明示的な再作成手順と回帰 test を用意する。

## 日時、単位、NULL

- `created_at` と `updated_at` は UTC の timezone-aware `datetime` から ISO 8601 文字列として保存する。
- `latency_ms` は millisecond、token 数は個数として保存し、別単位を同じ column へ混ぜない。
- `NULL` は値が存在しない場合に使う。空文字や `0` で未観測を代用しない。
- `request_id` は provider が返した場合だけ保存し、API key、Authorization header、未加工 SDK object を保存しない。

## Transaction、connection、保存境界

- Connection は repository operation ごとに短く開き、context manager で commit／rollback と close を管理する。
- 複数 statement が一つの invariant を作る場合は同じ transaction に入れる。
- Transaction 中に OpenAI API 呼び出しや長時間処理を行わない。
- Foreign key を有効にし、local single-user の read/write 競合には WAL を使う。複数 process や multi-user を追加する場合は SQLite 前提を再評価する。
- `data/app.db` と `-wal`／`-shm` は Git 管理外であり、model input／output と同じ機密区分、保持期間、削除方針を適用する。

## レビューチェックリスト

1. SQL と実行時の値が分離されているか。
2. 出力一行の意味、key、取得 column が repository contract と一致するか。
3. 日時、単位、`NULL` の意味が保存前後で変わらないか。
4. Transaction が application invariant と一致し、外部 I/O を含まないか。
5. Schema 変更が既存 DB と test へ与える影響を扱っているか。
6. Query、parameter、error log から model input、output、request ID 等を不用意に公開しないか。

## 参考仕様

- [Python `sqlite3`](https://docs.python.org/3/library/sqlite3.html)
- [Python Database API Specification v2.0](https://peps.python.org/pep-0249/)
- [SQLite Transaction](https://www.sqlite.org/lang_transaction.html)
