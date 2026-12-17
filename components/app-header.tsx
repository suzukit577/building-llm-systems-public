import { BookOpen, Braces, Home } from "lucide-react";
import { Link, useLocation } from "react-router-dom";

// 現在地をrouteから導出し、ページを移動しても同じnavigation contractを保つ
export function AppHeader() {
  const { pathname } = useLocation();
  const overviewActive = pathname === "/";
  const guideActive = pathname === "/handbook" || pathname.startsWith("/chapters/");

  return (
    <header className="app-header">
      <div className="header-inner">
        <Link className="brand" to="/" aria-label="Building LLM Systems ホーム">
          <span className="brand-mark" aria-hidden="true">
            <Braces size={19} strokeWidth={2.2} />
          </span>
          <strong>Building LLM Systems</strong>
        </Link>
        <nav aria-label="主要ナビゲーション">
          <Link
            aria-current={overviewActive ? "page" : undefined}
            className={overviewActive ? "active" : undefined}
            to="/"
          >
            <Home size={17} aria-hidden="true" />
            概要
          </Link>
          <Link
            aria-current={guideActive ? "page" : undefined}
            className={guideActive ? "active" : undefined}
            to="/handbook"
          >
            <BookOpen size={17} aria-hidden="true" />
            技術ガイド
          </Link>
        </nav>
      </div>
    </header>
  );
}
