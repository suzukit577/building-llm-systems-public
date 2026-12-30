import { ExternalLink } from "lucide-react";
import { ExperimentMethod } from "@/components/content/experiment-method";
import { ImplementationExercise } from "@/components/content/implementation-exercise";
import { ReferenceImplementation } from "@/components/content/reference-implementation";
import { TexText } from "@/components/content/tex-equation";
import { BlockLabel } from "@/components/content/theory-content";
import { ChapterExperiment, getExperimentResource } from "@/components/experiments/chapter-experiment";
import { EvaluationWorkbench } from "@/components/experiments/evaluation-workbench";
import { ExpenseExperiment } from "@/components/experiments/expense-experiment";
import { ExperimentRunner } from "@/components/experiments/experiment-runner";
import type { Chapter, ExperimentRun, LabSpecification, RunBatchAssessment, RunPolicy } from "@/frontend/src/types";
import { useText } from "../../frontend/src/language";

type RunnerData = {
  runs: ExperimentRun[];
  assessments: RunBatchAssessment[];
  apiAvailable: boolean;
  allowedModels: string[];
  runPolicy: RunPolicy;
};

type ChapterWorkProps = {
  chapter: Chapter;
  defaultInstruction: string;
  defaultInput: string;
  runnerData: RunnerData | null;
  runnerError: string;
  labSpecification: LabSpecification | null;
  labError: string;
};

// Distinguish the experiment design, backend guarantees and variability of model outputs
export function ChapterWork({
  chapter,
  defaultInstruction,
  defaultInput,
  runnerData,
  runnerError,
  labSpecification,
  labError,
}: ChapterWorkProps) {
  const t = useText();
  const experimentResource = getExperimentResource(chapter.slug);

  return (
    <>
      <section className="chapter-block" id="hypothesis">
        <BlockLabel number="3" title={t("Experiment design")} />
        <h2>{t("Define failure before you run the experiment")}</h2>
        <div className="hypothesis-spec">
          <div>
            <span>{t("What you vary (independent variable)")}</span>
            <strong>
              <TexText text={chapter.experiment.independentVariable} />
            </strong>
          </div>
          <div>
            <span>{t("What you hold fixed")}</span>
            <strong>
              <TexText text={chapter.experiment.controls.join(" / ")} />
            </strong>
          </div>
          <div>
            <span>{t("What counts as failure")}</span>
            <strong>
              <TexText text={chapter.experiment.rejectionCondition} />
            </strong>
          </div>
        </div>
      </section>

      <section className="chapter-block wide-block" id="experiment">
        <BlockLabel number="4" title={t("Experiment")} />
        <h2>{chapter.experiment.title}</h2>
        <div className="experiment-brief">
          <ol>
            {chapter.experiment.steps.map((step) => (
              <li key={step}>
                <TexText text={step} />
              </li>
            ))}
          </ol>
          <div>
            <p className="eyebrow">{t("What to measure")}</p>
            <ul>
              {chapter.experiment.measurements.map((metric) => (
                <li key={metric}>
                  <TexText text={metric} />
                </li>
              ))}
            </ul>
          </div>
        </div>
        <details className="chapter-deep-dive experiment-method-section">
          <summary>{t("Units of analysis, decision rules and limits")}</summary>
          <div className="chapter-deep-dive-content">
            <ExperimentMethod experiment={chapter.experiment} />
          </div>
        </details>
        {chapter.number >= 4 && chapter.number <= 7 && <ExpenseExperiment chapter={chapter.number} />}
        {experimentResource && (
          <div className="hands-on-layer-heading">
            <div>
              <span>{t("Application controls")}</span>
              <h3>{t("How the Python backend decides")}</h3>
              <p>
                {t(
                  "The same input always gives the same result. Check what the application can guarantee without calling a model.",
                )}
              </p>
            </div>
            <code>POST /api/v1/experiments/{experimentResource}</code>
          </div>
        )}
        <ChapterExperiment chapterSlug={chapter.slug} />
        {labSpecification ? (
          <EvaluationWorkbench key={labSpecification.chapterSlug} specification={labSpecification} />
        ) : (
          <ExperimentSectionState error={labError} label={t("fixed-case comparison")} />
        )}
        <div className="hands-on-layer-heading model-layer">
          <div>
            <span>{t("Live model")}</span>
            <h3>{t("Compare repeated model calls")}</h3>
            <p>
              {t(
                "Repeat the call under the same conditions. Compare how the outputs change, then inspect the measurements the backend records.",
              )}
            </p>
          </div>
          <code>POST /api/v1/runs</code>
        </div>
        {runnerData ? (
          <ExperimentRunner
            apiAvailable={runnerData.apiAvailable}
            allowedModels={runnerData.allowedModels}
            chapterSlug={chapter.slug}
            defaultInput={defaultInput}
            defaultInstruction={defaultInstruction}
            initialAssessments={runnerData.assessments}
            initialRuns={runnerData.runs}
            runPolicy={runnerData.runPolicy}
          />
        ) : (
          <ExperimentSectionState error={runnerError} label={t("model runs")} />
        )}
      </section>

      <section className="chapter-block" id="implementation">
        <BlockLabel number="5" title={t("Reference implementation")} />
        <h2>{chapter.referenceImplementation.artifact}</h2>
        <ReferenceImplementation implementation={chapter.referenceImplementation} />
        <details className="chapter-deep-dive implementation-exercise-details">
          <summary>{t("Implementation exercise")}</summary>
          <div className="chapter-deep-dive-content">
            <ImplementationExercise exercise={chapter.implementationExercise} />
          </div>
        </details>
      </section>

      <section className="chapter-block" id="evaluate">
        <BlockLabel number="6" title={t("Evaluation")} />
        <h2>{t("Separate observations from interpretations")}</h2>
        <div className="evaluation-questions">
          {chapter.evaluationQuestions.map((question, index) => (
            <div key={question}>
              <span>{index + 1}</span>
              <p>
                <TexText text={question} />
              </p>
            </div>
          ))}
        </div>
        <div className="checkpoint-box">
          <div>
            <p className="eyebrow">{t("Chapter checklist")}</p>
            <ul>
              {chapter.checkpoint.map((item) => (
                <li key={item}>
                  <TexText text={item} />
                </li>
              ))}
            </ul>
          </div>
        </div>
        <div className="references">
          <h3>{t("References")}</h3>
          {chapter.references.map((reference) => (
            <a href={reference.href} key={reference.href} rel="noreferrer" target="_blank">
              <span>
                <strong>{reference.label}</strong>
                <small>{reference.supports}</small>
              </span>
              <ExternalLink aria-hidden="true" size={14} />
            </a>
          ))}
        </div>
      </section>
    </>
  );
}

function ExperimentSectionState({ error, label }: { error: string; label: string }) {
  const t = useText();
  return (
    <p className={`experiment-section-state${error ? t(" error") : ""}`} role={error ? "alert" : "status"}>
      {error || `Loading ${label}…`}
    </p>
  );
}
