import { useLanguage } from "../language.jsx";
import { Pills, StepsBar, TextInput } from "../components/ui.jsx";
import { CareerScene } from "../components/Journey.jsx";
import { EMPTY_FORM } from "../game.js";

export default function About({ game, busy, onChange, onSubmit }) {
  const { t } = useLanguage();
  const options = game.aboutOptions.study;
  const { form } = game;
  const { level, track } = form;
  const tracks = options.tracks[level];
  const years = options.years[level === "preu" ? track : level];
  const subjectLevel = level === "preu" && options.subjectLevels[track];
  const update = (changes) => onChange({ ...form, ...changes });

  function group(label, key, choices, onChange = (value) => update({ [key]: value })) {
    return (
      <div className="study-field">
        <h2>{t(label)}</h2>
        <Pills label={t(label)} options={choices} value={form[key]} onChange={onChange} />
      </div>
    );
  }

  function chooseSubjects(values) {
    const newest = values.find((value) => !form.subjects.includes(value));
    const special = (value) => value === "none" || value === "unsure";
    update({ subjects: special(newest) ? [newest] : values.filter((value) => !special(value)) });
  }

  return (
    <>
      <StepsBar active={0} />
      <section className="study-layout" aria-labelledby="study-title">
        <h1 id="study-title">{t("Where are you in your studies?")}</h1>
        <CareerScene scene={form.status === "working" ? "switch" : "crossroads"}
                     sizes="(max-width: 760px) calc(100vw - 64px), (max-width: 1250px) 46vw, 575px" />
        <form className="study-form" onSubmit={(event) => { event.preventDefault(); onSubmit(); }}>
          <Pills label={t("Current study stage")} options={options.levels} value={level}
                 onChange={(value) => onChange({ ...EMPTY_FORM, level: value })} />
          {tracks && group(level === "preu" ? "Qualification route" : "Programme type", "track", tracks,
                           (value) => update({ track: value, year: null, subjects: [] }))}
          {years && group("Current year", "year", years)}
          {level === "finished" && group("Highest completed qualification", "completed", options.completed)}
          {level === "finished" && form.completed && group("Your current status", "status", options.statuses)}
          {subjectLevel && (
            <div className="study-field">
              <h2>{t("Subjects at {level}", { level: t(subjectLevel) })}</h2>
              <p>{t("Select all that apply at this level.")}</p>
              <Pills multi label={t("Subjects at {level}", { level: t(subjectLevel) })} options={options.subjects}
                     value={form.subjects} onChange={chooseSubjects} />
            </div>
          )}
          {level && (!tracks || track) && !subjectLevel && group("Field of study", "field", options.fields)}
          {level && ["poly", "ite", "ug", "pg"].includes(level) && (!tracks || track) && (
            <TextInput label={t("Course or major (optional)")} value={form.programme}
                       onChange={(value) => update({ programme: value })} maxLength={100}
                       placeholder={t("e.g. Mechanical Engineering")} />
          )}
          <div className="big-btn">
            <button type="submit" className="btn primary" disabled={busy}>{t("Start the questions →")}</button>
          </div>
        </form>
      </section>
    </>
  );
}
