import { Braces, FlaskConical, ShieldCheck } from "lucide-react";
import { useEffect } from "react";
import { ChapterCard } from "@/components/chapter-card";
import { useChapters } from "@/frontend/src/content";
import { useText } from "../language";

// Keep only the question and the chapter link in the index
export function HandbookPage() {
  const t = useText();
  const chapters = useChapters();
  useEffect(() => {
    document.title = "Handbook | Building LLM Systems";
  }, []);

  return (
    <main className="handbook-index">
      <header className="handbook-index-hero">
        <div className="content-width">
          <p className="eyebrow">{t("Handbook")}</p>
          <h1>{t("Eight design questions about what the application must control")}</h1>
          <p>
            {t(
              "Each chapter starts with a failure. Decide which checks the application should enforce, then test your design on fixed cases with the Python implementation.",
            )}
          </p>
        </div>
      </header>

      <section className="handbook-index-method" aria-label={t("Three questions in each chapter")}>
        <div className="content-width handbook-index-method-grid">
          <GuideStep
            icon={<Braces />}
            label={t("Problem")}
            text="What can go wrong if you use model output as it is?"
          />
          <GuideStep
            icon={<ShieldCheck />}
            label={t("Responsibility")}
            text="Who controls validation, permissions, state and stopping rules?"
          />
          <GuideStep
            icon={<FlaskConical />}
            label={t("Experiment")}
            text="Which inputs and criteria should you use to compare designs?"
          />
        </div>
      </section>

      <section className="content-width handbook-index-chapters" aria-labelledby="guide-chapters-title">
        <div className="section-heading split-heading">
          <div>
            <p className="eyebrow">{t("Eight design questions")}</p>
            <h2 id="guide-chapters-title">{t("Choose a chapter")}</h2>
          </div>
          <p>{t("Read in any order. Start with the chapter closest to your design problem.")}</p>
        </div>
        <div className="chapter-grid">
          {chapters.map((chapter) => (
            <ChapterCard chapter={chapter} key={chapter.slug} />
          ))}
        </div>
      </section>
    </main>
  );
}

function GuideStep({ icon, label, text }: { icon: React.ReactNode; label: string; text: string }) {
  return (
    <div className="handbook-index-step">
      <span aria-hidden="true">{icon}</span>
      <div>
        <strong>{label}</strong>
        <p>{text}</p>
      </div>
    </div>
  );
}
