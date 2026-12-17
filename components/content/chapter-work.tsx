import { ExternalLink } from "lucide-react";

import { ExperimentMethod } from "@/components/content/experiment-method";
import { ImplementationExercise } from "@/components/content/implementation-exercise";
import { ReferenceImplementation } from "@/components/content/reference-implementation";
import { TexText } from "@/components/content/tex-equation";
import { BlockLabel } from "@/components/content/theory-content";
import { ChapterExperiment, getExperimentResource } from "@/components/experiments/chapter-experiment";
import { EvaluationWorkbench } from "@/components/experiments/evaluation-workbench";
import { ExperimentRunner } from "@/components/experiments/experiment-runner";
import type { Chapter, ExperimentRun, LabSpecification, RunBatchAssessment, RunPolicy } from "@/frontend/src/types";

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

// 実験設計、backendの規則、modelの変動を分け、どの層が何を保証するかを示す
export function ChapterWork({
  chapter,
  defaultInstruction,
  defaultInput,
  runnerData,
  runnerError,
  labSpecification,
  labError,
}: ChapterWorkProps) {
  const experimentResource = getExperimentResource(chapter.slug);

  return (
    <>
      <section className="chapter-block" id="hypothesis">
        <BlockLabel number="3" title="実験設計" />
        <h2>実行前に、何を失敗とみなすか決める</h2>
        <div className="hypothesis-spec">
          <div>
            <span>変えるもの（独立変数）</span>
            <strong>
              <TexText text={chapter.experiment.independentVariable} />
            </strong>
          </div>
          <div>
            <span>固定するもの</span>
            <strong>
              <TexText text={chapter.experiment.controls.join(" / ")} />
            </strong>
          </div>
          <div>
            <span>失敗とみなす条件</span>
            <strong>
              <TexText text={chapter.experiment.rejectionCondition} />
            </strong>
          </div>
        </div>
      </section>

      <section className="chapter-block wide-block" id="experiment">
        <BlockLabel number="4" title="設計実験" />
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
            <p className="eyebrow">観測項目</p>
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
          <summary>試行単位、判断規則、解釈上の限界を確認する</summary>
          <div className="chapter-deep-dive-content">
            <ExperimentMethod experiment={chapter.experiment} />
          </div>
        </details>
        {experimentResource && (
          <div className="hands-on-layer-heading">
            <div>
              <span>バックエンド制御</span>
              <h3>Pythonバックエンドの判断規則</h3>
              <p>同じ入力に同じ結果を返す処理です。モデルではなく、アプリケーションが保証する境界を確認します。</p>
            </div>
            <code>POST /api/v1/experiments/{experimentResource}</code>
          </div>
        )}
        <ChapterExperiment chapterSlug={chapter.slug} />
        {labSpecification ? (
          <EvaluationWorkbench key={labSpecification.chapterSlug} specification={labSpecification} />
        ) : (
          <ExperimentSectionState error={labError} label="固定ケース比較" />
        )}
        <div className="hands-on-layer-heading model-layer">
          <div>
            <span>実モデル</span>
            <h3>LLMの比較実行</h3>
            <p>条件を固定して複数回呼び出し、出力の変動とバックエンドが記録する観測値を分けて確認します。</p>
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
          <ExperimentSectionState error={runnerError} label="モデル実行" />
        )}
      </section>

      <section className="chapter-block" id="implementation">
        <BlockLabel number="5" title="参照実装" />
        <h2>{chapter.referenceImplementation.artifact}</h2>
        <ReferenceImplementation implementation={chapter.referenceImplementation} />
        <details className="chapter-deep-dive implementation-exercise-details">
          <summary>実装演習を開く</summary>
          <div className="chapter-deep-dive-content">
            <ImplementationExercise exercise={chapter.implementationExercise} />
          </div>
        </details>
      </section>

      <section className="chapter-block" id="evaluate">
        <BlockLabel number="6" title="評価" />
        <h2>観測結果と解釈を区別する</h2>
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
            <p className="eyebrow">この章で確認したこと</p>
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
          <h3>参照資料</h3>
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
  return (
    <p className={`experiment-section-state${error ? " error" : ""}`} role={error ? "alert" : "status"}>
      {error || `${label}を読み込んでいます...`}
    </p>
  );
}
