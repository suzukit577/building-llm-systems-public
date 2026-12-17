# Code Review Policy

## 目的

Building LLM Systems の独立 review で、requirement、application contract、LLM 境界、SQLite、Web UI、文書、公開条件を照合するための基準を定める。Review 中は原則として file を変更しない。

## Review の入力

1. Requirement と acceptance criteria。
2. Base と head、または対象 Git diff。
3. 関連する architecture、security、curriculum、API contract。
4. 実行済みの test／eval と未確認領域。

## Review dimensions

1. **Requirement correctness**：期待する挙動、failure behavior、完了条件を満たすか。
2. **Architecture**：browser、API、service、domain、provider、persistence の責務と依存方向を守るか。
3. **LLM boundary**：prompt／context、structured output、nondeterminism、tool permission、retry、timeout、termination、budget を application が制御するか。
4. **State and persistence**：state ownership、append／update contract、transaction、concurrency、recovery、retention が明示されるか。
5. **API and type safety**：OpenAPI、Pydantic、TypeScript、error mapping、versioned REST contract が一致するか。
6. **SQL**：[SQLコーディング規約](docs/maintainers/SQL_STYLE.md)に従い、parameter binding、schema、transaction、日時、`NULL`、機微 data の扱いが正しいか。
7. **Security and privacy**：API key、provider error、prompt injection、local data、browser exposure、log、生成物の境界を守るか。
8. **Evaluation**：決定論的 invariant と model-dependent な観測を分け、評価 case、棄却条件、実行条件を記録するか。
9. **Test adequacy**：expected、boundary、failure、provider failure、database、frontend contract、回帰条件を検証するか。
10. **Documentation consistency**：README、教材、architecture、security、quality、生成 PDF が実装と一致するか。
11. **Abstraction boundaries**：[抽象化の判定基準](AGENTS.md#抽象化の判定基準)に従い、domain rule、外部integration、persistence、workflow、state lifecycleの所有先が明確か。同じdomain knowledgeや対応表が重複していないか。有限状態とrequest／response対応が検証可能な型で表され、部分失敗と副作用の順序が境界のcontractに含まれるか。
12. **Maintainability and scope**：抽象化がpolicy、不変条件、変換、failure contract、独立したtest boundaryのいずれかを所有するか。pass-through wrapper、単一用途のfactory、将来予測だけのinterface、不要なdependency、fallback、無関係なrefactorを追加していないか。

## Publication readiness

公開、release、外部 data・model・画像・文書・生成物の追加時だけ適用する。

- Code、教材 data、SQLite、model input／output、画像、PDF、dependency、Agent 設定を asset ごとに inventory する。
- Author／provider、source URL、version、取得・生成方法、license、利用規約、attribution、再配布条件を確認する。
- 架空 data 限定、API key 非同梱、SQLite／log／request ID／local path の非公開を確認する。
- Current tree だけでなく Git history、tag、release、Git LFS に公開不可 asset がないか確認する。
- `AGENTS.md`、`CLAUDE.md`、`REVIEW.md` と共有 permission に secret、個人 path、private endpoint、過大な権限がないか確認する。
- 条件不明の asset を公開可能と推定しない。

## Finding format

各 finding は ID、severity、file／line、category、problem、failure scenario、evidence、recommended direction、confidence を含める。Severity は `BLOCKER`、`MAJOR`、`MINOR` を使う。

Summary には overall assessment、確認した requirement と test、未確認領域、残る不確実性を記載する。Style の好みではなく、利用者の失敗、安全性、保守性、公開可否へ影響する問題を優先する。

## Review artifact

Claude Code は、finding がない場合も含め、完了した review を `.ai/reviews/current.md` へ保存する。独立性を保つため、repository、requirement、Git diff、test 結果による分析が完了するまで、既存の review artifact を読まない。

既存の `current.md` がある場合は、内容を判断材料にせず `.ai/reviews/archive/<YYYY-MM-DD-HHMM>.md` へ移してから新しい結果を書く。Artifact には review 日時、base／head または対象 diff、確認した requirement・文書・test、summary、finding、未確認領域、残る不確実性を記録する。各 finding には `Codex validation: UNREVIEWED` を付ける。

`.ai/reviews/` は local-only の一時成果物であり、Git 管理しない。Credential、個人の絶対 path、private data、不要な code 全文を転記しない。Codex は各 finding を検証し、`VALID`、`PARTIALLY_VALID`、`INVALID`、根拠、対応、verification、resolution commit を artifact へ追記する。恒久的な設計判断だけを architecture、ADR、仕様、test へ反映し、raw review を正本にしない。

## Verification

```sh
npm run check
git diff --check
```

UI 変更では `npm run test:e2e`、dependency／security 変更では該当 audit と実行境界の検証を追加する。Codex は各 finding の妥当性を分類し、成立する部分だけを最小変更で修正する。

## 可読性と文章の意味の確認

[可読性と日本語の推敲](AGENTS.md#可読性と日本語の推敲)を、既存の対象範囲と severity に従って確認する。命名・コメント・テスト名の不一致は、呼び出し経路と仕様を根拠に、誤読や変更時の失敗を説明する。未確認事項を finding へ昇格させず、整形や好みだけの提案は分ける。

文章の修正では、主張、条件、否定、数量、確実性、許可・義務・保証と時制を原文に照合する。正確性・安全性・数値的妥当性などの既存レビューを、可読性の確認だけで代替しない。

## 設計説明と根拠の対応

[仕様の理解と階層化した説明](AGENTS.md#仕様の理解と階層化した説明)に従い、変更の要点から判断理由と根拠へたどれるか確認する。
特に、モデルの提案とアプリケーションの保証、状態の所有先、外部送信、停止条件、評価で未確認の範囲が、対象の仕様・コード・テストと一致するかを確認する。
計画と実装の差、根拠のない説明、未検証事項の完了扱いを区別する。
説明は案内として使い、独立レビューでは元の根拠を照合する。文書の長さ、図や HTML の有無、人間の理解確認への未回答だけを不具合の根拠にしない。

## データ処理の確認

[実践手順](docs/maintainers/DATA_ENGINEERING_PRACTICE.md) の再実行・失敗・復旧の説明を、実際の保存処理、読取り側、合成入力の検証と照合する。旧版保持、復旧、無停止提供を別々に判断し、未実施の実運用や本人の理解を確認済みと扱わない。
