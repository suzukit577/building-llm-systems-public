import { ArrowRight, BookOpen, Braces, Gauge, ShieldCheck } from "lucide-react";
import { useEffect } from "react";
import { Link } from "react-router-dom";
import { ChapterCard } from "@/components/chapter-card";
import { useChapters } from "@/frontend/src/content";
import { useText } from "../language";

// Lead with the goal, the three responsibilities and the chapters
export function HomePage() {
  const t = useText();
  const chapters = useChapters();
  useEffect(() => {
    document.title = "Building LLM Systems";
  }, []);

  return (
    <main>
      <section className="project-intro">
        <div className="content-width intro-grid">
          <div>
            <p className="eyebrow">{t("Technical study and runnable reference implementation")}</p>
            <h1>Building LLM Systems</h1>
            <p className="intro-copy">
              {t(
                "Which decisions should your application keep under its control? Use the handbook and experiments to explore how to validate model output, enforce permissions, manage state, evaluate results and decide when to stop.",
              )}
            </p>
            <div className="intro-actions">
              <Link className="primary-action" to="/handbook">
                <BookOpen size={17} aria-hidden="true" />
                {t("Read the handbook")}
              </Link>
              <a className="secondary-action" href="#chapters">
                {t("Choose a chapter")}
                <ArrowRight size={18} aria-hidden="true" />
              </a>
            </div>
            <p className="local-link">
              <a href="/chapters/retrieval-evidence#expense">{t("Try the local travel claim experiment")}</a> · Ollama
            </p>
          </div>
          <div className="intro-status">
            <div>
              <strong>8</strong>
              <span>{t("chapters")}</span>
            </div>
            <p>{t("Each chapter explores one design question through an explanation, fixed cases and Python code.")}</p>
          </div>
        </div>
      </section>

      <section className="principles-band" aria-labelledby="principles-title">
        <div className="content-width">
          <div className="section-heading">
            <p className="eyebrow">{t("Scope")}</p>
            <h2 id="principles-title">{t("Three responsibilities in an LLM system")}</h2>
          </div>
          <div className="principle-grid">
            <Principle
              icon={<Gauge />}
              title={t("Observe")}
              body={t("Record inputs, outputs, evidence, usage and causes of failure separately.")}
            />
            <Principle
              icon={<Braces />}
              title={t("Evaluate")}
              body={t("Track contract compliance, task success and critical failures as separate measures.")}
            />
            <Principle
              icon={<ShieldCheck />}
              title={t("Control")}
              body={t("Give the application control over permissions, budgets, stopping rules and storage.")}
            />
          </div>
        </div>
      </section>

      <section className="chapter-section content-width" id="chapters" aria-labelledby="chapters-title">
        <div className="section-heading split-heading">
          <div>
            <p className="eyebrow">{t("Eight design questions")}</p>
            <h2 id="chapters-title">{t("Handbook")}</h2>
          </div>
          <p>
            {t(
              "Explore how probability, contracts, context, evidence, permissions, state, coordination and operations shape these responsibilities.",
            )}
          </p>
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

function Principle({ icon, title, body }: { icon: React.ReactNode; title: string; body: string }) {
  return (
    <div className="principle-item">
      <span aria-hidden="true">{icon}</span>
      <div>
        <h3>{title}</h3>
        <p>{body}</p>
      </div>
    </div>
  );
}
