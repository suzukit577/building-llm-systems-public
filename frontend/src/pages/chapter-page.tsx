import { ArrowLeft, Clock3 } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ChapterNavigation } from "@/components/chapter-navigation";
import { ChapterWork } from "@/components/content/chapter-work";
import { TheoryContent } from "@/components/content/theory-content";
import { api } from "@/frontend/src/api/client";
import { experimentPrompts, getChapter, useChapters } from "@/frontend/src/content";
import { NotFoundPage } from "@/frontend/src/pages/not-found-page";
import type { ExperimentRun, LabSpecification, RunBatchAssessment, RunPolicy } from "@/frontend/src/types";
import { useText } from "../language";

type ChapterData = {
  runs: ExperimentRun[];
  assessments: RunBatchAssessment[];
  apiAvailable: boolean;
  allowedModels: string[];
  runPolicy: RunPolicy;
};

export function ChapterPage() {
  const t = useText();
  const { slug } = useParams();
  const chapter = useChapters().find((entry) => entry.slug === slug);
  const [data, setData] = useState<ChapterData | null>(null);
  const [labSpecification, setLabSpecification] = useState<LabSpecification | null>(null);
  const [runnerError, setRunnerError] = useState("");
  const [labError, setLabError] = useState("");

  useEffect(() => {
    if (!chapter) return;
    document.title = `${chapter.title} | Building LLM Systems`;
  }, [chapter]);

  useEffect(() => {
    if (!slug || !getChapter(slug)) return;
    setData(null);
    setLabSpecification(null);
    setRunnerError("");
    setLabError("");
    let active = true;
    // Render the static chapter first so the text remains available during API outages
    Promise.all([api.runs.list(slug), api.runtime()])
      .then(([runs, runtime]) => {
        if (active) setData({ runs: runs.runs, assessments: runs.assessments, ...runtime });
      })
      .catch((reason: unknown) => {
        if (active) setRunnerError(reason instanceof Error ? reason.message : "Could not load model runs.");
      });
    api.labs
      .specification(slug)
      .then((specification) => {
        if (active) setLabSpecification(specification);
      })
      .catch((reason: unknown) => {
        if (active) setLabError(reason instanceof Error ? reason.message : "Could not load the fixed-case comparison.");
      });
    return () => {
      active = false;
    };
  }, [slug]);

  if (!chapter || !slug) return <NotFoundPage />;

  const prompt = experimentPrompts[slug];
  return (
    <main>
      <header className="chapter-hero">
        <div className="content-width">
          <Link className="back-link" to="/handbook">
            <ArrowLeft size={16} />
            {t("Handbook")}
          </Link>
          <div className="chapter-kicker">
            <span>
              {t("Chapter")} {chapter.number}
            </span>
            <span>
              <Clock3 size={15} />
              {chapter.estimatedMinutes} {t("min")}
            </span>
          </div>
          <h1>{chapter.title}</h1>
          <p>{chapter.subtitle}</p>
        </div>
      </header>
      <div className="content-width chapter-layout">
        <ChapterNavigation />
        <article className="chapter-content">
          <TheoryContent chapter={chapter} />
          <ChapterWork
            chapter={chapter}
            defaultInput={prompt.input}
            defaultInstruction={prompt.developerInstruction}
            labError={labError}
            labSpecification={labSpecification}
            runnerData={data}
            runnerError={runnerError}
          />
        </article>
      </div>
    </main>
  );
}
