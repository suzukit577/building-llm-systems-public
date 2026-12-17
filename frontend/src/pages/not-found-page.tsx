import { Link } from "react-router-dom";

// 不明なURLを空白画面にせず、章一覧へ戻す
export function NotFoundPage() {
  return (
    <main className="content-width route-state">
      <h1>ページが見つかりません</h1>
      <Link className="primary-action" to="/">
        章一覧へ戻る
      </Link>
    </main>
  );
}
