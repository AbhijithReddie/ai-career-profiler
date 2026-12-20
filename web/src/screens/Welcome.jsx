import { useLanguage } from "../language.jsx";
import { BACKEND_URL } from "../api.js";
import { Alert, Button, TextInput } from "../components/ui.jsx";

const STORY = [
  { scene: "work", title: "Share your experience", detail: "Tell us about the work you have done and what you enjoy." },
  { scene: "analysis", title: "See what suits you", detail: "Compare careers that match your interests and background." },
  { scene: "plan", title: "Take the next step", detail: "See the skills to build and a practical first step for each career." },
];

export default function Welcome({ health, busy, name, onNameChange, onStart }) {
  const { t } = useLanguage();
  return (
    <>
      {health === null &&
        <Alert>{t("Can't reach the server at {url}. Please refresh this page in a moment.", { url: BACKEND_URL })}</Alert>}
      {health && !["groq", "demo"].includes(health.ai) &&
        <p className="caption">{t("The built-in career guide is providing matches for this session.")}</p>}

      <section className="boarding" id="boarding" aria-labelledby="boarding-title" aria-busy={busy}>
        <div className="boarding-heading">
          <div>
            <div className="eyebrow">{t("Getting started")}</div>
            <h2 id="boarding-title">{t("Welcome")}</h2>
          </div>
          <TextInput label={t("What should we call you?")} value={name} onChange={onNameChange}
                     placeholder={t("Your first name (optional)")} maxLength={40}
                     onEnter={() => onStart(name.trim())} />
        </div>
        <Button kind="primary" onClick={() => onStart(name.trim())} disabled={busy}>{t("Continue")}</Button>
        {busy && <p className="boarding-status" role="status">{t("Getting things ready…")}</p>}
      </section>
      <section className="career-story" aria-labelledby="career-story-title">
        <h2 id="career-story-title">{t("How your answers become a career plan")}</h2>
        <ol>
          {STORY.map(({ scene, title, detail }) => (
            <li key={scene}>
              <div><h3>{t(title)}</h3><p>{t(detail)}</p></div>
            </li>
          ))}
        </ol>
      </section>
    </>
  );
}
