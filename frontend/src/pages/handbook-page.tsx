import { Braces, FlaskConical, ShieldCheck } from "lucide-react";
import { useEffect } from "react";

import { ChapterCard } from "@/components/chapter-card";
import { chapters } from "@/frontend/src/content";

// 一覧は章本文を複製せず、中心問いと個別ページへの入口だけを所有する
export function HandbookPage() {
  useEffect(() => {
    document.title = "技術ガイド | Building LLM Systems";
  }, []);

  return (
    <main className="handbook-index">
      <header className="handbook-index-hero">
        <div className="content-width">
          <p className="eyebrow">技術ガイド</p>
          <h1>モデルに任せない責任を、8つの設計問題から考える</h1>
          <p>各章は一つの失敗を起点に、アプリケーションが所有する境界を決め、固定ケースとPython実装で確かめます。</p>
        </div>
      </header>

      <section className="handbook-index-method" aria-label="各章で確認する三つの観点">
        <div className="content-width handbook-index-method-grid">
          <GuideStep icon={<Braces />} label="問題" text="モデル出力をそのまま使うと、どこで失敗するか" />
          <GuideStep icon={<ShieldCheck />} label="境界" text="検証、権限、状態、停止条件を誰が所有するか" />
          <GuideStep icon={<FlaskConical />} label="実験" text="どの入力と判定条件で設計を比較するか" />
        </div>
      </section>

      <section className="content-width handbook-index-chapters" aria-labelledby="guide-chapters-title">
        <div className="section-heading split-heading">
          <div>
            <p className="eyebrow">8つの設計問題</p>
            <h2 id="guide-chapters-title">章を選ぶ</h2>
          </div>
          <p>順番に読む必要はありません。現在の設計課題に近い章から開けます。</p>
        </div>
        <div className="chapter-grid">
          {chapters.map((chapter) => (
            <ChapterCard chapter={chapter} key={chapter.slug} />
          ))}
        </div>
      </section>
    </main>
  );
}

function GuideStep({ icon, label, text }: { icon: React.ReactNode; label: string; text: string }) {
  return (
    <div className="handbook-index-step">
      <span aria-hidden="true">{icon}</span>
      <div>
        <strong>{label}</strong>
        <p>{text}</p>
      </div>
    </div>
  );
}
