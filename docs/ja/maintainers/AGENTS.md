# 作業指針

[English](../../../AGENTS.md)

## 目的

このリポジトリは、不確実で誤りうるLLMを、観測・評価・制御できるsoftware systemとして扱うための設計を検討する技術研究と実行可能な参照実装である。特定の方法を正解として提示せず、技術ガイド、設計実験、参照実装を一つの実行経路で結び、前提、観測、失敗条件、適用限界を追跡可能にする。

## 作業前に読む文書

- [README](../README.md)
- [ドキュメント索引](../index.md)
- [アーキテクチャ](../ARCHITECTURE.md)
- [章構成](../CURRICULUM.md)
- [設計判断](../ENGINEERING_DECISIONS.md)
- [セキュリティ](../SECURITY.md)
- [ドキュメント規約](DOCUMENTATION_STANDARD.md)
- SQLite を変更するときは [SQLコーディング規約](SQL_STYLE.md)
- Review を行うときは [REVIEW.md](REVIEW.md)

## 実装原則

共通の実装規律は [Karpathy Guidelines の固定 revision](https://github.com/multica-ai/andrej-karpathy-skills/blob/64723a49ea6117894304eb491f0d32a60570bf45/skills/karpathy-guidelines/SKILL.md) を直接参照する。本文はこのリポジトリへ複製しない。

- 実装前に requirement、既存 architecture、関連 test、外部 interface、完了条件を確認する。
- 要求を満たす最小の実装を選び、使途の決まっていない abstraction、configuration、dependency を増やさない。
- 無関係な refactor、rename、format、dependency update を混ぜない。
- API や library の挙動は公式文書と現在の実装で確認し、推測した interface を書かない。
- Test、lint、typecheck、build、必要な実機確認を行い、確認済み事項と未確認事項を分けて報告する。
- 不可逆な変更、課金、外部 service、公開、risk acceptance は人間が最終判断する。

## 実装時の構造セルフレビュー

実装を伴う作業では、変更規模にかかわらず次の確認を行う。

1. 実装前に、変更する責務の現在の所有先、caller、test、依存方向を確認し、既存の directory と module のどこへ置くかを決める。
2. 実装中に、異なる変更理由、外部 integration、persistence、state lifecycle、security boundary、test boundary が同じ module へ混在していないか確認する。
3. 実装後に、変更 file 一覧と diff を読み、対象 directory と module を `KEEP`、`MERGE`、`SPLIT` のいずれかでセルフレビューする。変更不要の場合も `KEEP` の根拠を確認する。
4. 要求に直接関係する境界の不整合は同じ作業内で再構成する。無関係な再構成、行数だけを理由にした分割、pass-through module の追加は行わない。
5. 最終報告では、構造判断、実施した再構成、実行した検証、残した課題を区別して示す。

### 抽象化の判定基準

変更した処理は、function、class、module、型、registry の各水準で次を確認する。

- 抽象化は、domain rule、不変条件、外部 integration、persistence、state lifecycle、security boundary、または独立して検証すべき workflow のいずれかを所有する場合に導入する。将来の可能性や行数だけを根拠にしない。
- Caller には手順の列ではなく目的を表す操作を公開し、内部機構の変更を caller へ波及させない。ただし、引数をそのまま転送するだけで policy、validation、変換、failure contract を持たない wrapper は作らない。
- 同じ domain knowledge、対応表、分岐条件を複数箇所へ置かない。重複した構文ではなく、同時に変更されるべき知識かどうかで共通化を判断する。
- Provider call、database write、外部副作用と、それらを並べる workflow を区別する。部分成功、retry、timeout、commit 順序、error mapping の所有先を曖昧にしない。
- 有限状態と request／response の対応は、自由な文字列、`Any`、`unknown`、無関係な generic ではなく、enum、union、schema、resource mapping 等の検証可能な契約で表す。
- 抽象化の公開面は利用者が必要とする最小限にする。一つの実装しかない interface、単一用途の factory、wrapper の多層化は、交換境界または test boundary として具体的な価値を説明できる場合だけ許容する。
- Test は内部の呼び出し順だけでなく、抽象化が所有する成功、境界値、部分失敗、状態遷移を検証する。

実装後の `KEEP`、`MERGE`、`SPLIT` 判定では、module 配置に加えて、重複した知識を `MERGE` すべきか、混在した workflow や副作用を `SPLIT` すべきか、既存の局所処理を `KEEP` すべきかを確認する。

## Project 固有の境界

- Model output を正しい事実、認可済み操作、永続 state として直接採用しない。検証、認可、承認、上限、停止条件は application が所有する。
- API key、Authorization header、secret を browser、SQLite、log、生成物へ渡さない。
- Provider へ送る input、保持設定、request ID、token、latency の境界を明示する。`store=False` と local SQLite の保持は別の制御として扱う。
- 架空 data だけを技術ガイド・test・公開 screenshot に使う。実在案件、顧客・勤務先情報、個人情報を追加しない。
- Prompt／context boundary、structured output validation、tool permission、retry、timeout、termination、context growth、nondeterminism を変更時に確認する。

## Code と文書

- このリポジトリは個人で進める技術研究と参照実装である。リポジトリ自身や成果物を `product`、プロダクト、製品と呼ばず、文脈に応じて project、技術ガイド、application、system、実装を使う。外部 API や技術資料の正式名称等、別概念の canonical term は維持する。
- 公開する機能と文書は、LLM systemの観測、評価、制御のどの責任を扱うかを明示する。確立済みの方法論や保証として表現せず、repository evidenceで確認できる範囲と適用限界を併記する。
- 手書き module の行数は複雑性を調べる弱い signal としてだけ使い、行数だけを理由に分割しない。300 行未満は通常の範囲、300–500 行は凝集していれば許容、500–700 行は変更理由・分岐・state・dependency が増えている場合に責務を確認し、700–1000 行は自然な境界と file 間移動を比較する。1000 行超は原則として分割候補だが、単一 algorithm、生成 code、宣言的 data 等の保持理由を説明できる場合は例外とする。
- 分割は、domain concept、provider や database 等の外部 integration、persistence、独立 algorithm、state lifecycle、security boundary、test boundary 等、変更理由が異なる説明可能な境界で行う。関連する処理は局所化し、pass-through module、単一用途の factory・interface・wrapper、行数だけを根拠にした review finding を作らない。
- Python の docstring、JSDoc、インラインコメントは英語で書く。処理の逐語訳ではなく、security boundary、state lifecycle、不変条件、選択理由を説明する。docstring とコメントの末尾には句点を付けない。
- Root README は portfolio の入口、`docs/README.md` は現行文書の索引とする。文書を追加・移動・廃止したら索引と link test を同じ変更で更新する。
- 英語版の章データは `src/building_llm_systems/content/` で編集し、技術ノート、章ページ、API で共有する。日本語版は画面の `frontend/src/chapters.ja.json` と通読用の [章本文](../CHAPTERS.md) を併せて更新する。操作名は `frontend/src/messages.ja.json` で編集し、章の識別子、数式、リンク、条件、数値を照合する。実装と出典を確かめて食い違いを解消し、ビルドと文書テストを実行する。
- SQLite access は `infrastructure` に閉じ、project-local SQL profile に従う。

## ローカル情報の扱い

- 個人用のエージェント設定と外部から得た非公開情報を実装の根拠にせず、Git 管理するファイルにも転記しない。実装方針や挙動は、このリポジトリのコード、API、SQLiteスキーマ、テスト、設計書を照合して確認する。
- Commit前にstaged diffを確認し、credential、個人の絶対path・識別子、勤務先・顧客情報、未承認のprivate materialを除外する。

## 実装と独立レビュー

- Codex は主実装 Agent、Claude Code は独立 reviewer、人間は最終意思決定者とする。
- Agent 間の一次資料は requirement、repository、Git diff、test／eval 結果とする。実装 Agent の自己評価を reviewer の前提にしない。
- Claude Code は `REVIEW.md` に従い、明示的に修正を依頼されない限り review 中に file を変更しない。
- Codex は finding を `VALID`、`PARTIALLY_VALID`、`INVALID` に分類し、repository evidence で成立する問題だけを修正する。
- `AGENTS.md`、`CLAUDE.md`、`REVIEW.md` は project 共通契約として Git 管理する。`CLAUDE.local.md`、`.claude/settings.local.json`、`.agent-handoff.md` は local-only とする。
- 公開 review では code、技術ガイド、data、model output、画像、dependency、Agent 設定、Git history の provenance と再配布条件を確認する。

## 検証

通常の変更では次を実行する。

```sh
npm run check
git diff --check
```

UI を変更した場合は `npm run test:e2e` と desktop／mobile の実 browser 表示を確認する。依存関係や security boundary を変更した場合は `npm audit`、`uv run --cache-dir .uv-cache pip-audit`、関連する実行境界の検証も行う。

Commit と push は明示的に依頼された場合だけ行う。

## 可読性と日本語の推敲

- 公開文書は英語を入口にし、日本語版と相互にリンクする。更新時は両言語の条件、数値、制約を照合する。
- 章本文を変更するときは `src/building_llm_systems/content/` の編集対象と、その内容を読み込む画面や API を区別する。参照先と編集箇所を具体名で示し、反映方法や不一致の扱いが未確認ならその旨を書く。

Python の domain・service・infrastructure、React、技術ガイドに適用する。LLM の提案と application が保証する動作を区別する。

### コードと説明の照合

- 名前と説明には、provider 呼び出し、SQLite への追記、出力の切り詰め、停止条件など、呼び出し側の判断に関係する動作を反映する。
- 関連する型、呼び出し元・呼び出し先、仕様、テストを確認してから、命名の不一致や不要な防御を指摘する。HTTP 入力、model output、provider 応答、SQLite からの復元は実行時の検証対象である。静的な型があるだけで検証を外さず、不完全な応答を成功として隠さない。
- 閾値、上限、retry、fallback の採用理由を推測でコメントへ補わない。根拠が見つからない理由は未確認事項として報告する。
- 名前、コメント、テスト名と実際の動作、複雑な式を毎回確認する。分岐、変数の寿命、責務分割、テストの準備と期待値は変更内容に応じて確認し、短い式やガード節を一律に展開しない。
- Formatter、lint、型検査で検出済みの内容を可読性の指摘として重ねない。レビューだけの依頼ではコードを変更せず、根拠と具体的な誤読・失敗の影響を示す。根拠不足は `Areas not verified`、好みだけの提案は任意事項へ分ける。

### 日本語の意味を保つ推敲

- 主張、条件、例外、否定の対象、数量、順序、比較対象、確実性を保つ。許可・能力・義務・保証、完了した変更・現在の動作・予定を言い換えで入れ替えない。
- 主体、原因、担当、数値、設計意図を資料にないまま補わない。曖昧な箇所は確定できる範囲だけ直し、確認事項は読者向け本文と分けて報告する。
- 技術説明の擬人化や抽象名詞は、実装で確認できる入力・処理・出力・条件へ直す。定着した専門語、数式、識別子、引用は保ち、単語の一律置換は行わない。
- 元の常体・敬体と指定された見出しを保つ。読点や文長の数値目標を強制せず、修飾関係が変わる読点と必要な対比を残す。理由、導出、例、制約を短文化のために削らない。
- 推敲後は原文・資料・diff を照合し、意味の追加・欠落、見出しや参照の破損がないか確認する。既存の表記・コメント規約を優先し、推敲だけを理由に実装や検証の保証範囲を変更しない。

参考は[可読性レビューの記事](https://qiita.com/ZHAOJIAYI/items/cac18ca08732455c0f7d)と [yomiyasu 2.5.0 の固定コミット](https://github.com/nanaism/yomiyasu/blob/8394e099486aaa2e28cf89992e46f5ebe5ed839d/skills/yomiyasu/SKILL.md)。外部スキルの全文・スクリプト・権限設定は導入せず、このプロジェクトに必要な判断基準を記載した。参照先の更新は差分を確認してから採用する。

### 応答終了前の自己レビュー hook

Codex の `.codex/hooks.json` と Claude Code の `.claude/settings.json` は、`Stop` で `scripts/agent_review_stop.py` を実行する。最初の終了要求で同じセッションに可読性と日本語推敲の確認を要求し、`stop_hook_active` が真の継続では再要求しない。対象はその依頼で自分が変更した箇所と最終回答案に限定する。

これは既存の規則を再確認するための hook であり、独立レビューや意味保持の自動判定ではない。yomiyasu の upstream 検査スクリプトは実行しない。ファイルの一括読取・自動書換え・会話ログ保存・別 Agent の起動・外部送信を行わず、既存の Git hook と検証を維持する。

Codex は新規・変更した hook の信頼確認を必要とする。設定後は対象プロジェクトを開き直し、`/hooks` または Settings > Hooks で定義を確認して有効化する。信頼確認前は設定済みでも実行されない。Claude Code もセッションを開き直して `/hooks` で登録を確認する。

## 仕様の理解と階層化した説明

- 非自明な変更の前に、目的、対象外、期待する挙動、失敗条件、完了条件を既存の仕様・Issue・作業記録に整理する。既存資料で判断できる事項は調べて進め、結果を左右する未決事項だけを推奨案と影響を添えて確認する。
- 説明の導線は [文書索引](../index.md) → [設計判断](../ENGINEERING_DECISIONS.md) → [アーキテクチャ](../ARCHITECTURE.md)・対応するコードとテスト とする。変更の要点から入り、必要な判断だけを掘り下げられるようにする。詳細を複数の文書で管理せず、定義や手順を説明した節へリンクする。
- 主要な設計判断には見出しまたは識別子を付け、採用理由、代替案、成立条件、採用しない場合の影響を、仕様・コード・テストの根拠と結び付ける。モデルの提案とアプリケーションの保証、状態の所有先、外部送信、停止条件、評価で未確認の範囲を追跡し、未確認の理由を創作しない。
- 計画には対象ファイルと検証方法を示す。実装後は計画との差、検証結果、未確認事項を照合し、説明と実装を同じ変更で整合させる。人間が仕様・理由・限界を説明できるよう補助し、理解が未確認ならその状態を保つ。
- 軽微な修正は短い説明で済ませる。長大な計画、HTML、固定回数のレビュー、新しい文書階層を一律に増やさない。独立レビュー、権限、公開、commit の既存条件を維持し、追加 Agent や外部スキルを自動導入しない。

参考: [仕様の理解を保つ AI 開発手法](https://zenn.dev/avaintelligence/articles/dont-outsource-understanding-to-ai)。説明の導線と確認項目は、このリポジトリ向けの運用である。

## Web UI の選定と運用境界

対話的な Web UI は React・TypeScript と明示的な API 契約を基本とし、Streamlit を新規 UI の既定にしない。
試作や可視化の手軽さだけを理由に選ばず、既存構成、利用者の操作、状態、図と表、失敗時の挙動、検証・配備方法を比較する。
API・必要な永続化の設計を仕様と文書へ接続し、不要な DB やクラウドを追加しない。
実装時は Modern Web Guidance、型検査、API 契約検査、build、実ブラウザーでの操作と表示の確認を行う。

React・TypeScript、FastAPI、SQLite の構成を保ち、技術ガイドの章データは引き続き `src/building_llm_systems/content/` から読み込む。Provider 送信、評価、制御、local-only の実行境界を UI 都合で変更しない。

## データ処理の変更

取得・変換・保存を変更する場合は [データ処理の実践手順](DATA_ENGINEERING_PRACTICE.md) を確認する。対象の入力版・粒度・キー、再実行、部分失敗、完成結果の読取り、復旧判定を既存契約に照合し、一時領域の合成入力で検証する。実データや外部 API での実運用と自動テストを区別し、既存の公開・費用・commit 条件を維持する。
