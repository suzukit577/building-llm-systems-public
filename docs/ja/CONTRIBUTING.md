# 変更への参加方法

[English](../CONTRIBUTING.md) · [文書一覧](index.md)

## 変更手順

抽象化を判断するときは[Repository Agent Policy](../../AGENTS.md#抽象化の判定基準)の基準に従う。

1. 変更対象のファイルを[ドキュメント索引](index.md)で確認する
2. 挙動を変える前に、テストまたは観測可能な完了条件を決める
3. 実装前に、変更する責務の所有先、caller、test、依存方向を確認し、配置するdirectoryとmoduleを決める
4. 変更した処理について、domain rule、不変条件、外部副作用、workflow、有限状態、request／response対応の所有先を確認する。重複する知識は一か所へ集約し、既知の対応は型で表す
5. 実装後に変更file一覧とdiffを読み、対象directory、module、処理の抽象化を`KEEP`、`MERGE`、`SPLIT`でセルフレビューする
6. 異なる変更理由、外部integration、persistence、state lifecycle、security boundary、test boundaryが混在する場合は、要求に関係する範囲で再構成する。LOCは弱いsignalとしてだけ使う
7. 将来の可能性だけを根拠にしたinterface、単一用途のfactory、policyを持たないpass-through wrapperを追加しない
8. 非自明な制約、セキュリティ境界、状態遷移には、日本語で理由を説明するコメントを置く
9. コード、教材、REST契約、文書、生成成果物を同じ変更で整合させる
10. 関連する検査を実行し、構造判断と未検証項目を作業結果へ記録する。継続的な制約は[品質と検証](QUALITY.md)へ残す

## 章を変更する場合

章本文は `src/building_llm_systems/content/chapters.json` で編集する。[教材内容の規約](maintainers/CONTENT_STANDARD.md)に従い、中心問い、反例、一変数の実験、棄却条件、参照実装、未解決の問いを維持する。

章の変更後は次を実行する。

```bash
npm test
npm run test:e2e
```

Pydanticによる教材検証、技術ガイド、章ページを一組で確認する。同じ本文を画面ごとに複製せず、章JSONを変更する。

## Pythonを変更する場合

- APIルートはHTTP契約だけを扱い、判断規則を`domain`へ置く
- Pydanticモデルは外部入力とレスポンスの境界に使う
- SQLiteへのアクセスは`infrastructure`のリポジトリへ閉じ込める
- OpenAI SDKのオブジェクトをドメインやブラウザーへ漏らさず、正規化した記録へ変換する
- 隠れた再試行、無制限ループ、暗黙の副作用を追加しない
- 公開目的はdocstring、判断理由は該当分岐直前のコメントで説明する
- docstringとコメントの末尾には句点を付けない

## フロントエンドを変更する場合

- ブラウザーは`frontend/src/api/client.ts`経由で`/api/v1`を使う
- Pythonのドメイン規則をReactへ複製しない
- アイコン、操作部品、レスポンシブ制約は既存UIのパターンへ合わせる
- デスクトップとモバイルで文字のはみ出し、配置ずれ、キーボード操作を確認する
- 秘密情報、プロバイダーエラー、未加工のレスポンスをクライアント状態へ入れない

## フレームワークを変更する場合

LangChain、LangGraph、Agents SDKなどを追加する場合は[設計判断](ENGINEERING_DECISIONS.md)の比較条件を満たす。SDK直接利用の基準実装に対する改善、追加される状態、再試行、テレメトリー、囲い込みを評価と文書で示す。

## 必須の検査

```bash
npm run check
npm run test:e2e
uv run --cache-dir .uv-cache pip-audit
npm audit
```

依存関係または実APIの挙動を変えた場合は、該当する追加検証も行う。
