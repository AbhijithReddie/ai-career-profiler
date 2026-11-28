import { useLanguage } from "../language.jsx";
import { useState } from "react";
import { BACKEND_URL } from "../api.js";
import { Alert, TextInput } from "../components/ui.jsx";
import { STAGES } from "../game.js";
import IllustrationGallery from "../stories/IllustrationGallery.jsx";

const STAGE_DETAILS = {
  student: "Explore where your studies could take you.",
  fresher: "Find a direction for your first role.",
  working: "See where your experience fits.",
  switcher: "Find paths that build on your skills.",
};

export default function Welcome({ health, busy, onStart }) {
  const { t } = useLanguage();
  const [name, setName] = useState("");
  return (
    <>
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
