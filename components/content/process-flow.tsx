import { ArrowRight } from "lucide-react";
import { Fragment } from "react";

import { TexText } from "@/components/content/tex-equation";

type ProcessFlowProps = {
  steps: string[];
  title?: string;
};

// 箇条書きでは見落としやすい処理順と境界を、入力から出力へ向かう図として固定する
export function ProcessFlow({ steps, title = "Process flow" }: ProcessFlowProps) {
  return (
    <figure className="process-diagram">
      <figcaption>{title}</figcaption>
      <div className="process-flow">
        {steps.map((step, index) => (
          <Fragment key={step}>
            <div className="process-node">
              <span>{index + 1}</span>
              <p>
                <TexText text={step} />
              </p>
            </div>
            {index < steps.length - 1 && <ArrowRight aria-hidden="true" className="process-arrow" size={18} />}
          </Fragment>
        ))}
      </div>
    </figure>
  );
}
