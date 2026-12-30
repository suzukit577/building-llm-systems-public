import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

type ChapterNarrativeProps = {
  narrative: Chapter["narrative"];
};

// Include the initial state and the design decision so each chapter stands on its own
export function ChapterNarrative({ narrative }: ChapterNarrativeProps) {
  const t = useText();
  return (
    <div className="chapter-narrative">
      <h3>{t("The design problem")}</h3>
      <ol>
        <li>
          <span>1</span>
          <div>
            <strong>{t("Starting point")}</strong>
            <TexText text={narrative.inheritedState} />
          </div>
        </li>
        <li>
          <span>2</span>
          <div>
            <strong>{t("What goes wrong")}</strong>
            <TexText text={narrative.newPressure} />
          </div>
        </li>
        <li>
          <span>3</span>
          <div>
            <strong>{t("Design decision")}</strong>
            <TexText text={narrative.decision} />
          </div>
        </li>
      </ol>
    </div>
  );
}
