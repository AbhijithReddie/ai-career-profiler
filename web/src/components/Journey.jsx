import { LanguagePicker, useLanguage } from "../language.jsx";
import { artSources, previewBackground, revealDecodedArtwork } from "../stories/artAssets.js";
const SCENE_ART = {
  crossroads: "career-crossroads",
  switch: "career-switch",
  hawker: "scenario-hawker",
  work: "scenario-work",
  analysis: "ai-match",
  plan: "career-next-step",
};

const STAMPS = [
  { label: "First choice", symbol: "✓", earned: (count) => count >= 1 },
  { label: "Patterns forming", symbol: "✦", earned: (count) => count >= 3 },
  { label: "Route complete", symbol: "⚑", earned: (_count, complete) => complete },
];

export function CareerScene({ scene, priority = false, lazy = false, sizes }) {
  const id = SCENE_ART[scene];
  const { src, ...responsive } = artSources("journey", id, sizes ?? "(max-width: 900px) 95vw, 900px");
  const preview = previewBackground("journey", id);
  return (
    <div className={`city-scene scene-${scene} has-art-preview`} style={preview}>
      <img src={src} {...responsive} alt="" decoding={priority ? "auto" : "async"} loading={lazy ? "lazy" : undefined}
           fetchPriority={priority ? "high" : undefined} onLoad={revealDecodedArtwork} />
    </div>
  );
}

export function JourneyBrand({ demo, onHome }) {
  const { t } = useLanguage();
  return (
    <header className="journey-brand">
      <a className="brand-name" href="/" title={t("Career Orbit home")}
         onClick={(event) => { if (onHome) { event.preventDefault(); onHome(); } }}>
        <img className="brand-mark" src="/career-orbit.svg" alt="" width="59" height="40" />
        <img className="brand-wordmark" src="/career-orbit-wordmark.svg" alt="Career Orbit" width="524" height="76" />
      </a>
      <LanguagePicker />
      {demo && <p className="preview-note">{t("Playable preview · sample matches · live jobs and PDF reports unavailable")}</p>}
    </header>
  );
}

export function Passport({ count, complete = false }) {
  const { t } = useLanguage();
  return (
    <ul className="passport" aria-label={t("Journey stamps")}>
      {STAMPS.map(({ label, symbol, earned }) => {
        const unlocked = earned(count, complete);
        return (
          <li key={label} className={unlocked ? "earned" : undefined}>
            <span aria-hidden="true">{unlocked ? symbol : "○"}</span>
            <span>{t(label)}<span className="visually-hidden"> {t(unlocked ? "stamp earned" : "stamp pending")}</span></span>
          </li>
        );
      })}
    </ul>
  );
}

export function ScenarioProgress({ number, max, count, booth }) {
  const { t } = useLanguage();
  return (
    <section className="scenario-progress" aria-label={t("Scenario progress")}>
      <div className="scenario-counter" aria-live="polite">
        {t(booth ? "Question {number} of {total}" : "Question {number} · the AI may guess early 👀", { number, total: max })}
      </div>
      <ol className="station-track" aria-label={t("Question stops")}>
        {Array.from({ length: max }, (_, index) => (
          <li key={index} className={index < count ? "passed" : undefined}
              aria-current={index === number - 1 ? "step" : undefined}>
            <span className="visually-hidden">{t(index < count ? "Question {number}, answered" : "Question {number}", { number: index + 1 })}</span>
          </li>
        ))}
      </ol>
      <Passport count={count} />
    </section>
  );
}

export function ProfileSignals({ count, active }) {
  const { t } = useLanguage();
  return (
    <div className={`profile-signals${active ? " active" : ""}`}>
      <ul aria-label={t("Information used to find your career matches")}>
        <li>{t(count === 1 ? "{count} scenario answer" : "{count} scenario answers", { count })}</li>
        <li>{t("Studies & experience")}</li>
        <li>{t("Skills you shared")}</li>
      </ul>
      <span className="signal-path" aria-hidden="true"><i /></span>
      <strong>{t("Career shortlist")}</strong>
    </div>
  );
}
