# 実行記録の保存・再実行・復旧

[English](../../maintainers/DATA_ENGINEERING_PRACTICE.md) · [文書一覧](../index.md)

## 対象とデータ契約

任意の実モデル実行から SQLite へ保存する観測を扱う。固定入力の設計実験は DB を必要としない。保存先と起動は [セットアップ](../GETTING_STARTED.md)、列・日時・transaction の規約は [SQL 規約](SQL_STYLE.md)、外部送信と保持は [セキュリティ](../SECURITY.md) で確認する。

1行は1回のモデル応答であり、`id` が主キー、`batch_id` が逐次実行のまとまりを表す。`ExperimentRun` は入力・出力、モデル、指示 hash、応答形式、完了状態、token 数、ミリ秒の遅延、作成日時を保持する。`request_id` や過去データの指示 hash は欠損し得る。`incomplete` を `completed` と同じ成功に集計しない。

`models/records.py` と `infrastructure/database.py` で保存形式を定義し、`infrastructure/run_repository.py` が読取りと書込みを担当する。生成内容の事実性は型や DB 制約では保証されない。架空の入力だけで検証し、実入力・出力を Git や障害ログへ転記しない。

## 再実行と部分失敗

- 保存は追記であり、同じ `id` の再挿入は主キー違反として拒否する。訂正を上書きする API はない。
- 同じ入力でモデルを再度呼ぶと別の観測と費用が発生する。結果の同値性や重複課金防止を保証する再実行ではない。
- workflow は1件ずつ応答を保存する。後続呼出しが失敗しても既に保存した行は残り、batch 全体の rollback は行わない。
- 単一の `connect` transaction 中の例外では、その transaction の書込みを rollback し connection を閉じる。過去に commit した行は維持する。
- モデル応答の取得後、保存前に停止した場合の自動照合・再送はない。履歴と保存件数を確認し、未保存を成功と扱わず、追加費用を伴う再実行を判断する。

## 復旧手順

1. エラーと保存済み件数を確認し、実行を止める。再試行前に対象 DB と使用したコード版を特定する。
2. DB を保全する場合は書込みを停止し、SQLite の整合した backup 手順を使う。WAL 利用中の本体ファイルだけのコピーを復旧可能な backup とみなさない。
3. 原因を一時 DB で再現し、既存 schema と migration の対応を確認する。未知 schema を推測して書き換えない。
4. 復旧後に履歴の件数・状態・対象 batch を読み直す。自動復旧や無停止提供を保証する手順ではない。

## 合成入力で確認する

```sh
uv run --cache-dir .uv-cache pytest tests/python/test_database.py tests/python/test_openai_runner.py tests/python/test_api.py
npm run check
git diff --check
```

`test_connect_rolls_back_failed_transaction_and_keeps_committed_rows` は保存途中の例外、既存行の保持、再接続を確認する。既存 workflow テストは後続呼出しの失敗と先行結果の保存を確認する。実 API、電源断、実 DB の復元はこの検証に含めない。

理解確認では「1行と batch の違い」「再呼出しが同じ結果を保証しない理由」「応答後・保存前に停止した場合の判定」を説明する。テスト成功と本人の説明確認は別に記録する。

## 旅費申請の再開と再送

`models/expense.py` の記録形式と `infrastructure/expense_repository.py` の保存条件を使う。スキーマ3では、実行IDごとに検索結果と直近の状態を保持する。計測時間はミリ秒、金額は円。DBの更新は推論の後に行い、推論中に別の要求が先に保存されていたら409を返す。同時に推論が走ることはある。承認は直前の状態を検査し、模擬申請と同一トランザクションで確定する。

失敗したら同じIDを読み直す。同じ段階の再送は保存済みの結果を返し、未保存の段階だけを再実行する。再検索するとIDが変わるため重複防止の対象外となる。新しい実行と再送の違いは `tests/python/test_expenses.py` と `tests/e2e/expense.spec.ts` で確認する。
