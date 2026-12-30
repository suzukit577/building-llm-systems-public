import { Link } from "react-router-dom";
import { useText } from "../language";

// Send unknown routes back to the chapter list
export function NotFoundPage() {
  const t = useText();
  return (
    <main className="content-width route-state">
      <h1>{t("Page not found")}</h1>
      <Link className="primary-action" to="/">
        {t("Back to the chapter list")}
      </Link>
    </main>
  );
}
