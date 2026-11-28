import { useLanguage } from "../language.jsx";
import { BACKEND_URL } from "../api.js";
import { Alert, Button, TextInput } from "../components/ui.jsx";
import { CareerScene } from "../components/Journey.jsx";
import IllustrationGallery from "../stories/IllustrationGallery.jsx";

const STORY = [
  { scene: "work", title: "Make a choice", detail: "Imagine your first week on a new team. What would you take on first?" },
  { scene: "analysis", title: "See what fits", detail: "Use these ideas to compare real work and check what each pathway requires." },
  { scene: "plan", title: "Try a next step", detail: "See why a career surfaced, which skills you could build and what you can try first." },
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
            <div className="eyebrow">{t("Boarding point")}</div>
            <h2 id="boarding-title">{t("Where are you starting from?")}</h2>
          </div>
          <TextInput label={t("What should we call you?")} value={name} onChange={onNameChange}
                     placeholder={t("Your first name (optional)")} maxLength={40}
                     onEnter={() => onStart(name.trim())} />
        </div>
        <Button kind="primary" onClick={() => onStart(name.trim())} disabled={busy}>{t("Continue")}</Button>
        {busy && <p className="boarding-status" role="status">{t("Getting your journey ready…")}</p>}
      </section>
      <section className="career-story" aria-labelledby="career-story-title">
        <h2 id="career-story-title">{t("How your answers become a career plan")}</h2>
        <ol>
          {STORY.map(({ scene, title, detail }) => (
            <li key={scene}>
              <CareerScene scene={scene} lazy sizes="(max-width: 650px) 36vw, 290px" />
              <div><h3>{t(title)}</h3><p>{t(detail)}</p></div>
            </li>
          ))}
        </ol>
      </section>
      <IllustrationGallery />
    </>
  );
}
