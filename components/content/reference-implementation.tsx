import { ExternalLink, FileCode2 } from "lucide-react";

import { TexText } from "@/components/content/tex-equation";
import type { Chapter } from "@/frontend/src/types";

export const SOURCE_ROOT = "https://github.com/suzukit577/building-llm-systems-public/blob/main";

type ReferenceImplementationProps = {
  implementation: Chapter["referenceImplementation"];
};

// 解説上の判断を実在するソースへ結び付け、計画と実装済み機能を混同させない
export function ReferenceImplementation({ implementation }: ReferenceImplementationProps) {
  return (
    <div className="reference-implementation">
      <p className="thesis">
        <TexText text={implementation.purpose} />
      </p>
      <div className="implementation-boundaries">
        <h3>What the code enforces</h3>
        <ul>
          {implementation.boundaries.map((boundary) => (
            <li key={boundary}>
              <TexText text={boundary} />
            </li>
          ))}
        </ul>
      </div>
      <div className="implementation-files">
        <h3>Read the implementation</h3>
        <div>
          {implementation.files.map((file) => (
            <a href={`${SOURCE_ROOT}/${file.path}`} key={file.path} rel="noreferrer" target="_blank">
              <FileCode2 aria-hidden="true" size={18} />
              <span>
                <code>{file.path}</code>
                <small>{file.responsibility}</small>
              </span>
              <ExternalLink aria-hidden="true" size={14} />
            </a>
          ))}
        </div>
      </div>
    </div>
  );
}
