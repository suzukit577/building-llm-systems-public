import { Braces, FlaskConical, ShieldCheck } from "lucide-react";
import { useEffect } from "react";

import { ChapterCard } from "@/components/chapter-card";
import { chapters } from "@/frontend/src/content";

// 一覧は章本文を複製せず、中心問いと個別ページへの入口だけを所有する
export function HandbookPage() {
  useEffect(() => {
    document.title = "Handbook | Building LLM Systems";
  }, []);

  return (
    <main className="handbook-index">
      <header className="handbook-index-hero">
        <div className="content-width">
          <p className="eyebrow">Handbook</p>
          <h1>Eight design questions about what the application must control</h1>
          <p>
            Each chapter starts with a failure. Decide which checks the application should enforce, then test your
            design on fixed cases with the Python implementation.
          </p>
        </div>
      </header>

      <section className="handbook-index-method" aria-label="Three questions in each chapter">
        <div className="content-width handbook-index-method-grid">
          <GuideStep icon={<Braces />} label="Problem" text="What can go wrong if you use model output as it is?" />
          <GuideStep
            icon={<ShieldCheck />}
            label="Responsibility"
            text="Who controls validation, permissions, state and stopping rules?"
          />
          <GuideStep
            icon={<FlaskConical />}
            label="Experiment"
            text="Which inputs and criteria should you use to compare designs?"
          />
        </div>
      </section>

      <section className="content-width handbook-index-chapters" aria-labelledby="guide-chapters-title">
        <div className="section-heading split-heading">
          <div>
            <p className="eyebrow">Eight design questions</p>
            <h2 id="guide-chapters-title">Choose a chapter</h2>
          </div>
          <p>Read in any order. Start with the chapter closest to your design problem.</p>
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
