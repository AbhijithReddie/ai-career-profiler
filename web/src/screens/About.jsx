import { useLanguage } from "../language.jsx";
import { Button, Pills, StepsBar } from "../components/ui.jsx";
import { CareerScene } from "../components/Journey.jsx";

export default function About({ game, busy, onChange, onSubmit }) {
  const { t } = useLanguage();
  const options = game.aboutOptions;
  const form = game.form;
  const asksStage = options.stage_education.includes(form.education);
  const update = (changes) => onChange({ ...form, ...changes });
  return (
    <>
      <StepsBar active={0} />
      <section className="chapter">
        <CareerScene scene={form.stage === "working" ? "switch" : "crossroads"} />
        <div className="chapter-copy">
          <div className="eyebrow">{t("Your starting point")}</div>
          <h1>{t("First, a little about you")}</h1>
        </div>
      </section>

      <p><b>{t("🎓 Your highest education *")}</b></p>
      <Pills label={t("Your highest education")} options={options.education} value={form.education}
             onChange={(value) => update({ education: value, stage: null })} />
      <p><b>{t("📚 Field of study *")}</b></p>
      <Pills label={t("Field of study")} options={options.field} value={form.field}
             onChange={(value) => update({ field: value })} />

      {asksStage && (
        <>
          <p><b>{t("Your current status")} *</b></p>
          <Pills label={t("Your current status")} options={options.stages} value={form.stage}
                 onChange={(value) => update({ stage: value })} />
        </>
      )}

      <div className="big-btn" style={{ marginTop: ".5rem" }}>
        <Button kind="primary" onClick={onSubmit} disabled={busy}>{t("Start the questions →")}</Button>
      </div>
    </>
  );
}
