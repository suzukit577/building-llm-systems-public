import { ArrowRight, BookOpen, Braces, Gauge, ShieldCheck } from "lucide-react";
import { useEffect } from "react";
import { Link } from "react-router-dom";

import { ChapterCard } from "@/components/chapter-card";
import { chapters } from "@/frontend/src/content";

// 中心目的、三つの責任、各章の順に絞り、独立した機能紹介を増やさない
export function HomePage() {
  useEffect(() => {
    document.title = "Building LLM Systems";
  }, []);

  return (
    <main>
      <section className="project-intro">
        <div className="content-width intro-grid">
          <div>
            <p className="eyebrow">技術研究と実行可能な参照実装</p>
            <h1>Building LLM Systems</h1>
            <p className="intro-copy">
              LLMを組み込んだシステムで、モデルに任せてはいけない責任を見つけ、それを検証、権限、状態、評価、停止条件として実装する方法を、技術ガイドと設計実験で確かめます。
            </p>
            <div className="intro-actions">
              <Link className="primary-action" to="/handbook">
                <BookOpen size={17} aria-hidden="true" />
                技術ガイドを読む
              </Link>
              <a className="secondary-action" href="#chapters">
                章を選ぶ
                <ArrowRight size={18} aria-hidden="true" />
              </a>
            </div>
          </div>
          <div className="intro-status">
            <div>
              <strong>8</strong>
              <span>章</span>
            </div>
            <p>一つの設計問題を、説明、固定ケース、Python実装から確認</p>
          </div>
        </div>
      </section>

      <section className="principles-band" aria-labelledby="principles-title">
        <div className="content-width">
          <div className="section-heading">
            <p className="eyebrow">扱う範囲</p>
            <h2 id="principles-title">LLMシステムを三つの責任で捉える</h2>
          </div>
          <div className="principle-grid">
            <Principle icon={<Gauge />} title="観測" body="入力、出力、証拠、使用量、失敗原因を分けて記録する" />
            <Principle icon={<Braces />} title="評価" body="契約、課題達成、重大失敗を同じ指標へ畳み込まない" />
            <Principle
              icon={<ShieldCheck />}
              title="制御"
              body="権限、予算、停止条件、保存をアプリケーションが所有する"
            />
          </div>
        </div>
      </section>

      <section className="chapter-section content-width" id="chapters" aria-labelledby="chapters-title">
        <div className="section-heading split-heading">
          <div>
            <p className="eyebrow">背景を掘り下げる8つのテーマ</p>
            <h2 id="chapters-title">技術ガイド</h2>
          </div>
          <p>観測・評価・制御を支える確率、契約、コンテキスト、証拠、権限、状態、協調、運用を順に検討します。</p>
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

function Principle({ icon, title, body }: { icon: React.ReactNode; title: string; body: string }) {
  return (
    <div className="principle-item">
      <span aria-hidden="true">{icon}</span>
      <div>
        <h3>{title}</h3>
        <p>{body}</p>
      </div>
    </div>
  );
}
