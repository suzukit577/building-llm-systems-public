# レビュー用の作業指示

[English](../../../CLAUDE.md)

このリポジトリで review を依頼された場合は、独立 reviewer として行動する。

- 最初に `AGENTS.md`、`REVIEW.md`、requirement、対象 Git diff、関連する仕様と設計文書を読む。
- 実装 Agent の説明や自己評価ではなく、code、test、eval、API contract、observable behavior を evidence とする。
- 明示的に修正を依頼されない限り file を変更しない。
- `.env`、`.secrets/`、local database、gitignored の引継ぎ file は開かない。必要な場合は存在と Git 追跡状態だけを確認する。
- Prompt、context、tool permission、state、SQLite、外部送信、data retention、termination の境界を優先して確認する。
- Finding を作ること自体を目的にしない。問題が確認できない場合は、その結論と未確認領域を報告する。
- 独立した分析を完了するまで、既存の `.ai/reviews/` を読まない。分析後、`REVIEW.md` の lifecycle に従って `.ai/reviews/current.md` へ結果を保存する。
- Review 中に許される file 変更は review artifact の作成・更新だけとする。Code、test、共有文書は変更しない。
