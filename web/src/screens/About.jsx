import { useLanguage } from "../language.jsx";
import { Button, Pills, StepsBar, TextInput } from "../components/ui.jsx";
import { CareerScene } from "../components/Journey.jsx";
import { isWorking } from "../game.js";

export default function About({ game, busy, onChange, onSubmit }) {
  const { t } = useLanguage();
  const options = game.aboutOptions;
  const form = game.form;
  const update = (changes) => onChange({ ...form, ...changes });
  return (
    <>
      <StepsBar active={0} />
      <section className="chapter">
        <CareerScene scene={isWorking(game.stage) ? "switch" : "crossroads"} />
        <div className="chapter-copy">
          <div className="eyebrow">{t("Your starting point")}</div>
          <h1>{t("First, a little about you")}</h1>
          <p>{t("Your studies, experience and skills help us find paths you can begin exploring.")}</p>
        </div>
      </section>

      <p><b>{t("🎓 Your highest education *")}</b></p>
      <Pills label={t("Your highest education")} options={options.education} value={form.education}
             onChange={(value) => update({ education: value })} />
      <p><b>{t("📚 Field of study *")}</b></p>
      <Pills label={t("Field of study")} options={options.field} value={form.field}
             onChange={(value) => update({ field: value })} />

      {isWorking(game.stage) ? (
        <>
          <p><b>{t("💼 Years of work experience *")}</b></p>
          <Pills label={t("Years of work experience")} options={options.years} value={form.years}
                 onChange={(value) => update({ years: value })} />
          <TextInput label={t("Current or last job title")} value={form.role} onChange={(value) => update({ role: value })}
                     placeholder={t("Current or last job title (optional)")} maxLength={60} />
        </>
      ) : (
        <>
          <p><b>{t("💼 Your experience so far *")}</b></p>
          <Pills label={t("Your experience so far")} options={options.experience} value={form.experience}
                 onChange={(value) => update({ experience: value })} />
        </>
      )}

      {form.field && (
        <>
          <p><b>{t("🛠️ Skills you already have")}</b>{" "}{t("(optional - tap all that apply)")}</p>
          <Pills multi label={t("Skills you already have")} options={options.skills[form.field]}
                 value={form.skillsByField[form.field]}
                 onChange={(value) => update({ skillsByField: { ...form.skillsByField, [form.field]: value } })} />
          <TextInput label={t("Other skills")} hideLabel value={form.other_skills} maxLength={200}
                     onChange={(value) => update({ other_skills: value })}
                     placeholder={t("Other skills, comma separated (optional)")} />
        </>
      )}

      <div className="big-btn" style={{ marginTop: ".5rem" }}>
        <Button kind="primary" onClick={onSubmit} disabled={busy}>{t("Start the questions →")}</Button>
      </div>
    </>
  );
}
