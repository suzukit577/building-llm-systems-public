import { ArrowRight } from "lucide-react";
import { Fragment } from "react";

import { TexText } from "@/components/content/tex-equation";

type ProcessFlowProps = {
  steps: string[];
  title?: string;
};

// Trace inputs to outputs to show the order of operations and where responsibilities change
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
