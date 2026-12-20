import { useLanguage } from "../language.jsx";

const STEPS = [
  ["Tell us where you are", "Your studies, experience and current stage of career."],
  ["Answer 7 short questions", "About the work you enjoy and how you like to learn. About three minutes."],
  ["Get your career plan", "Careers that suit you, the skills to build and a roadmap on your phone."],
];

export default function Hero({ onPlay }) {
  const { t } = useLanguage();
  return (
    <main className="booth-hero" aria-labelledby="booth-title">
      <div className="booth-hero-copy">
        <div className="eyebrow">{t("Your AI Career Coach")}</div>
        <h1 id="booth-title">{t("Plan your next career move with confidence.")}</h1>
        <p>{t("Whether you are starting out, changing direction or returning to work, get clear, practical guidance for Singapore’s job market.")}</p>
        <button type="button" className="booth-button" onClick={onPlay}>{t("Get started")}</button>
      </div>
      <aside className="hero-steps" aria-label={t("How it works")}>
        <h2>{t("How it works")}</h2>
        <ol>
          {STEPS.map(([title, detail]) => (
            <li key={title}><strong>{t(title)}</strong><span>{t(detail)}</span></li>
          ))}
        </ol>
      </aside>
    </main>
  );
}
