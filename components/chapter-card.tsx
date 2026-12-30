import { ArrowRight, Clock3 } from "lucide-react";
import { Link } from "react-router-dom";
import type { Chapter } from "@/frontend/src/types";
import { useText } from "../frontend/src/language";

type ChapterCardProps = {
  chapter: Chapter;
};

// Show each question and reading time to help readers choose a chapter
export function ChapterCard({ chapter }: ChapterCardProps) {
  const t = useText();
  return (
    <article className="chapter-card">
      <div className="chapter-card-topline">
        <span className="chapter-number">
          {t("Chapter")} {chapter.number}
        </span>
        <span className="chapter-duration">
          <Clock3 size={14} aria-hidden="true" />
          {chapter.estimatedMinutes} {t("min")}
        </span>
      </div>
      <h3>{chapter.title}</h3>
      <p className="chapter-subtitle">{chapter.subtitle}</p>
      <p className="chapter-question">{chapter.question}</p>
      <Link className="text-link" to={`/chapters/${chapter.slug}`}>
        {t("Open chapter")} {chapter.number}
        <span className="sr-only"> {chapter.title}</span>
        <ArrowRight size={16} aria-hidden="true" />
      </Link>
    </article>
  );
}
