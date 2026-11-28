import { useLanguage } from "../language.jsx";
import { useState } from "react";
import { BACKEND_URL } from "../api.js";
import { Alert, TextInput } from "../components/ui.jsx";
import { STAGES } from "../game.js";
import { CareerScene } from "../components/Journey.jsx";
import IllustrationGallery from "../stories/IllustrationGallery.jsx";

const STAGE_DETAILS = {
  student: "Explore where your studies could take you.",
  fresher: "Find a direction for your first role.",
  working: "See where your experience fits.",
  switcher: "Find paths that build on your skills.",
};

const STORY = [
  { scene: "work", title: "Make a choice", detail: "Imagine your first week on a new team. What would you take on first?" },
  { scene: "analysis", title: "See what fits", detail: "AI looks for patterns in your answers and considers your studies, experience and skills." },
  { scene: "plan", title: "Try a next step", detail: "See why a career surfaced, which skills you could build and what you can try first." },
];

export default function Welcome({ health, busy, onStart }) {
  const { t } = useLanguage();
  const [name, setName] = useState("");
  return (
    <>
      <section className="welcome-hero" aria-labelledby="welcome-title">
        <div className="welcome-copy">
          <div className="eyebrow"><span className="route-dot" />{" "}{t("The Singapore career game")}</div>
          <h1 id="welcome-title">{t("What should I do next?")}</h1>
          <p>{t("Continue your studies, take your first job or change direction? Play through everyday scenarios and see which careers your choices point toward.")}</p>
          <a className="board-link" href="#boarding">{t("Find my starting point")}{" "}<span aria-hidden="true">↘</span></a>
        </div>
        <CareerScene scene="crossroads" priority />
      </section>

      <section className="career-story" aria-labelledby="career-story-title">
        <h2 id="career-story-title">{t("How your answers become a career plan")}</h2>
        <ol>
          {STORY.map(({ scene, title, detail }) => (
            <li key={scene}>
              <CareerScene scene={scene} lazy />
              <div><h3>{t(title)}</h3><p>{t(detail)}</p></div>
            </li>
          ))}
        </ol>
      </section>

      {health === null &&
        <Alert>{t("Can't reach the server at {url}. Please refresh this page in a moment.", { url: BACKEND_URL })}</Alert>}
      {health && !["groq", "demo"].includes(health.ai) &&
        <p className="caption">{t("The built-in career guide is providing matches for this session.")}</p>}

      <section className="boarding" id="boarding" aria-labelledby="boarding-title" aria-busy={busy}>
        <div className="boarding-heading">
          <div>
            <div className="eyebrow">{t("Boarding point")}</div>
            <h2 id="boarding-title">{t("Where are you starting from?")}</h2>
          </div>
          <TextInput label={t("What should we call you?")} value={name} onChange={setName}
                     placeholder={t("Your first name (optional)")} maxLength={40} />
        </div>
        <div className="stage-grid">
          {Object.entries(STAGES).map(([key, label]) => {
            const [icon, ...words] = label.split(" ");
            return (
              <button className="stage-ticket" type="button" key={key} disabled={busy}
                      onClick={() => onStart(key, name.trim())}>
                <span className="stage-icon" aria-hidden="true">{icon}</span>
                <span><strong>{t(words.join(" "))}</strong><small>{t(STAGE_DETAILS[key])}</small></span>
                <span className="stage-arrow" aria-hidden="true">↗</span>
              </button>
            );
          })}
        </div>
        {busy && <p className="boarding-status" role="status">{t("Getting your journey ready…")}</p>}
      </section>
      <IllustrationGallery />
    </>
  );
}
