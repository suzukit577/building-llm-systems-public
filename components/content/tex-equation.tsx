import { useEffect, useState } from "react";
import "katex/dist/katex.min.css";

type TexEquationProps = {
  label: string;
  tex: string;
};

type TexTextProps = {
  text: string;
};

function useTexRenderer(element: HTMLElement | null, tex: string, displayMode: boolean) {
  useEffect(() => {
    if (!element) {
      return;
    }
    let cancelled = false;

    // 数式がある画面でだけ組版器を読み込み、ホーム画面の初期JavaScriptへKaTeXを含めない
    void import("katex").then(({ default: katex }) => {
      if (cancelled) {
        return;
      }
      // 教材JSONだけを入力源とし、信頼コマンドは無効化して任意HTMLの生成を防ぐ
      katex.render(tex, element, {
        displayMode,
        output: "htmlAndMathml",
        strict: "error",
        throwOnError: true,
        trust: false,
      });
    });

    return () => {
      cancelled = true;
    };
  }, [displayMode, element, tex]);
}

function TexInline({ tex }: { tex: string }) {
  const [element, setElement] = useState<HTMLSpanElement | null>(null);
  useTexRenderer(element, tex, false);

  return <span aria-label={tex} className="tex-inline" data-tex={tex} ref={setElement} role="math" />;
}

export function TexText({ text }: TexTextProps) {
  const parts: Array<{ content: string; offset: number; tex: boolean }> = [];
  const pattern = /\\\((.+?)\\\)/g;
  let cursor = 0;

  for (const match of text.matchAll(pattern)) {
    if (match.index > cursor) {
      parts.push({ content: text.slice(cursor, match.index), offset: cursor, tex: false });
    }
    parts.push({ content: match[1], offset: match.index, tex: true });
    cursor = match.index + match[0].length;
  }

  if (cursor < text.length) {
    parts.push({ content: text.slice(cursor), offset: cursor, tex: false });
  }

  return (
    <>
      {parts.map((part) =>
        part.tex ? <TexInline key={`${part.offset}-${part.content}`} tex={part.content} /> : part.content,
      )}
    </>
  );
}

export function TexEquation({ label, tex }: TexEquationProps) {
  const [element, setElement] = useState<HTMLDivElement | null>(null);
  useTexRenderer(element, tex, true);
  return <div aria-label={label} className="tex-equation" data-tex={tex} ref={setElement} role="math" />;
}
