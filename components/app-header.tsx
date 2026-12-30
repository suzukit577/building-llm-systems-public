import { BookOpen, Braces, Home } from "lucide-react";
import { Link, useLocation } from "react-router-dom";
import { LanguageButton } from "../frontend/src/LanguageButton";
import { useText } from "../frontend/src/language";

// Derive the active link from the route so navigation stays consistent across pages
export function AppHeader() {
  const t = useText();
  const { pathname } = useLocation();
  const overviewActive = pathname === "/";
  const guideActive = pathname === "/handbook" || pathname.startsWith("/chapters/");

  return (
    <header className="app-header">
      <div className="header-inner">
        <Link className="brand" to="/" aria-label={t("Building LLM Systems home")}>
          <span className="brand-mark" aria-hidden="true">
            <Braces size={19} strokeWidth={2.2} />
          </span>
          <strong>Building LLM Systems</strong>
        </Link>
        <nav aria-label={t("Primary")}>
          <Link
            aria-current={overviewActive ? "page" : undefined}
            className={overviewActive ? "active" : undefined}
            to="/"
          >
            <Home size={17} aria-hidden="true" />
            {t("Overview")}
          </Link>
          <Link
            aria-current={guideActive ? "page" : undefined}
            className={guideActive ? "active" : undefined}
            to="/handbook"
          >
            <BookOpen size={17} aria-hidden="true" />
            {t("Handbook")}
          </Link>
          <LanguageButton />
        </nav>
      </div>
    </header>
  );
}
