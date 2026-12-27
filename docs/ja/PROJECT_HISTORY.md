# 開発履歴

[English](../PROJECT_HISTORY.md) · [文書一覧](index.md)

公開前のGit履歴と現行文書から確認できる、開発上の節目をまとめます。個々のcommitの説明は省き、目的、構成、検証方法が変わった時点を記録します。

## Workshop prototype の作成

2026年5月から6月にかけて、LLM と Agent の基本動作を確認する workshop prototype として開発を始めました。Local model、会話履歴、compaction、persona、tool、実行指標を小さな例で扱い、Agent framework へ処理を委ねず、状態遷移をコードから追える構成を試しました。

## Agentic AI curriculum への展開

2026年9月には、単一Agent、検索拡張生成、ツール利用、評価、複数Agent、業務適用を順に扱う教材へ再構成しました。画面と章資料は同じ章データを参照し、例ごとの重複を減らしました。

## LLM systems learning lab への再構成

2026年10月に、主題を「Agent の作り方」から「LLM application を software system として構築する方法」へ変更しました。確率的出力と決定論的な application contract、context、retrieval、tool permission、state、評価、運用を一つの学習経路へ統合し、Python の FastAPI runtime、React UI、SQLite、OpenAI API を明示的な境界で接続しました。

章本文を構造化 data に集約し、章を選ぶ技術ガイド、解説と実験を扱う章ページ、REST APIが同じ内容を参照する構成にしました。Pythonのバックエンド制御シミュレーターとproviderを使う比較実行を分け、API keyがなくても主要な教材と検査を実行できます。

## 公開準備

公開準備では、日本語中心の読者向け文書、アーキテクチャ、設計判断、セキュリティ、品質証拠、依存関係、SQL 規約、Cross-Agent レビューを整理しました。API key は OS 環境変数または Git 管理外の dotenv file から読み、browser、SQLite、log、生成物へ渡さない構成です。

公開履歴では、この状態を最初の基準点とします。旧履歴は公開リポジトリの外へ保管し、公開後の変更は通常の Git 履歴で追跡します。

## この文書の扱い

ここに記載した内容は、公開前履歴から確認できる目的と設計の変遷です。現行仕様はアーキテクチャ、章構成、設計判断、セキュリティ、品質の各文書で確認してください。本書を現行手順の代わりには使用しません。
