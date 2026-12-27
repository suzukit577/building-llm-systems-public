import { ArrowRight, Clock3 } from "lucide-react";
import { Link } from "react-router-dom";

import type { Chapter } from "@/frontend/src/types";

type ChapterCardProps = {
  chapter: Chapter;
};

// 完了率ではなく、問いと所要時間から次に読む章を選べる入口にする
export function ChapterCard({ chapter }: ChapterCardProps) {
  return (
    <article className="chapter-card">
      <div className="chapter-card-topline">
        <span className="chapter-number">Chapter {chapter.number}</span>
        <span className="chapter-duration">
          <Clock3 size={14} aria-hidden="true" />
          {chapter.estimatedMinutes} min
        </span>
      </div>
      <h3>{chapter.title}</h3>
      <p className="chapter-subtitle">{chapter.subtitle}</p>
      <p className="chapter-question">{chapter.question}</p>
      <Link className="text-link" to={`/chapters/${chapter.slug}`}>
        Open chapter {chapter.number}
        <span className="sr-only"> {chapter.title}</span>
        <ArrowRight size={16} aria-hidden="true" />
      </Link>
    </article>
  );
}
