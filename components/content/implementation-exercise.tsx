import { CheckCircle2, ExternalLink, FileCode2, Terminal } from "lucide-react";
import { SOURCE_ROOT } from "@/components/content/reference-implementation";
import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

type ImplementationExerciseProps = {
  exercise: Chapter["implementationExercise"];
};

function TextList({ items }: { items: string[] }) {
  return (
    <ul>
      {items.map((item) => (
        <li key={item}>
          <TexText text={item} />
        </li>
      ))}
    </ul>
  );
}

// Start with working code, then walk through a change, its constraints and its checks
export function ImplementationExercise({ exercise }: ImplementationExerciseProps) {
  const t = useText();
  return (
    <div className="implementation-exercise">
      <header>
        <div>
          <p className="eyebrow">
            {t("Implementation exercise · About")} {exercise.estimatedMinutes} {t("min")}
          </p>
          <h3>{exercise.title}</h3>
        </div>
        <Terminal aria-hidden="true" size={22} />
      </header>

      <p className="implementation-exercise-goal">
        <TexText text={exercise.goal} />
      </p>

      <div className="implementation-exercise-files">
        <h4>{t("Files to change")}</h4>
        {exercise.files.map((file) => (
          <a href={`${SOURCE_ROOT}/${file.path}`} key={file.path} rel="noreferrer" target="_blank">
            <FileCode2 aria-hidden="true" size={16} />
            <span>
              <code>{file.path}</code>
              <small>{file.responsibility}</small>
            </span>
            <ExternalLink aria-hidden="true" size={13} />
          </a>
        ))}
      </div>

      <div className="implementation-exercise-grid">
        <section>
          <h4>{t("Tasks")}</h4>
          <TextList items={exercise.tasks} />
        </section>
        <section>
          <h4>{t("Constraints")}</h4>
          <TextList items={exercise.constraints} />
        </section>
        <section>
          <h4>{t("Completion criteria")}</h4>
          <TextList items={exercise.doneWhen} />
        </section>
      </div>

      <div className="implementation-verification">
        <h4>{t("Verification")}</h4>
        {exercise.verificationCommands.map((command) => (
          <pre key={command}>
            <code>{command}</code>
          </pre>
        ))}
      </div>

      <p className="implementation-stretch">
        <CheckCircle2 aria-hidden="true" size={17} />
        <span>
          <strong>{t("Stretch goal")}</strong>
          <br />
          <TexText text={exercise.stretchGoal} />
        </span>
      </p>
    </div>
  );
}
