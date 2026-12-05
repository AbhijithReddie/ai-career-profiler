import { useLanguage } from "../language.jsx";
import { useEffect, useRef } from "react";
import { Pills, StepsBar, TextInput, revealIntoView } from "../components/ui.jsx";
import { CareerScene } from "../components/Journey.jsx";
import { EMPTY_FORM, LIFE_STAGES } from "../game.js";

const WORKING = ["early", "experienced"];

// Step 1 of the journey: pick a life stage, then answer only the questions that stage needs.
export default function About({ game, busy, onChange, onSubmit }) {
  const { t } = useLanguage();
  const options = game.aboutOptions.study;
  const { form } = game;
  const { who, level, track } = form;
  const stage = LIFE_STAGES.find((item) => item.id === who);
  const tracks = options.tracks[level];
  const years = options.years[level === "preu" ? track : level];
  const subjectLevel = level === "preu" && options.subjectLevels[track];
  const finished = level === "finished";
  const update = (changes) => onChange({ ...form, ...changes });
  const ready = Boolean(level && (!tracks || track) && (!years || form.year)
    && (subjectLevel ? form.subjects.length : form.field) && (!finished || form.completed));

  // After each answer, glide to the next question that appeared below (or to Continue once all are answered)
  const formRef = useRef(null);
  const first = useRef(true);
  const answered = [who, level, track, form.year, form.completed, form.field, form.subjects.length > 0].join("|");
  useEffect(() => {
    if (first.current) { first.current = false; return; }
    const frame = requestAnimationFrame(() => {
      const root = formRef.current;
      if (!root) return;
      const pending = [...root.querySelectorAll(".study-field")]
        .find((group) => !group.querySelector('[aria-pressed="true"]'));
      if (pending) revealIntoView(pending, "center");
      else revealIntoView(root.querySelector(".big-btn"), "nearest");
    });
    return () => cancelAnimationFrame(frame);
  }, [answered]);

  function pickStage(id) {
    const picked = LIFE_STAGES.find((item) => item.id === id);
    if (picked.levels) onChange({ ...EMPTY_FORM, who: id });
    else onChange({ ...EMPTY_FORM, who: id, level: "finished", status: id });
  }

  function group(label, key, choices, change = (value) => update({ [key]: value }), hint) {
    return (
      <div className="study-field reveal-in" key={key}>
        <h2>{t(label)}</h2>
        {hint && <p>{t(hint)}</p>}
        <Pills label={t(label)} options={choices} value={form[key]} onChange={change} />
      </div>
    );
  }

  function chooseSubjects(values) {
    const newest = values.find((value) => !form.subjects.includes(value));
    const special = (value) => value === "none" || value === "unsure";
    update({ subjects: special(newest) ? [newest] : values.filter((value) => !special(value)) });
  }

  const levelChoices = stage?.levels && Object.fromEntries(stage.levels.map((id) => [id, options.levels[id]]));

  return (
    <>
      <StepsBar active={0} />
      <section className={`study-layout${who ? " has-stage" : ""}`} aria-labelledby="study-title">
        <h1 id="study-title">{t("Where are you right now?")}</h1>
        <CareerScene scene={WORKING.includes(who) ? "switch" : "crossroads"}
                     sizes="(max-width: 760px) calc(100vw - 64px), (max-width: 1250px) 46vw, 575px" />
        <form ref={formRef} className="study-form" onSubmit={(event) => { event.preventDefault(); if (ready) onSubmit(); }}>
          <div className="life-stages" role="radiogroup" aria-label={t("Your life stage")}>
            {LIFE_STAGES.map((item) => (
              <button type="button" key={item.id} role="radio" aria-checked={who === item.id}
                      className={`life-stage${who === item.id ? " on" : ""}${who && who !== item.id ? " dim" : ""}`}
                      onClick={() => pickStage(item.id)}>
                <span className="life-stage-icon" aria-hidden="true">{item.icon}</span>
                <span className="life-stage-text">
                  <strong>{t(item.title)}</strong>
                  <small>{t(item.detail)}</small>
                </span>
              </button>
            ))}
          </div>

          {levelChoices && group(who === "school" ? "Which class are you in?" : "What are you studying?", "level",
                                 levelChoices, (value) => onChange({ ...EMPTY_FORM, who, level: value }))}
          {tracks && !finished && group(level === "preu" ? "Qualification route" : "Programme type", "track", tracks,
                                        (value) => update({ track: value, year: null, subjects: [] }))}
          {years && (!tracks || track) && group("Current year", "year", years)}
          {finished && group("Highest qualification", "completed", options.completed)}
          {subjectLevel && (
            <div className="study-field reveal-in">
              <h2>{t("Subjects at {level}", { level: t(subjectLevel) })}</h2>
              <p>{t("Select all that apply at this level.")}</p>
              <Pills multi label={t("Subjects at {level}", { level: t(subjectLevel) })} options={options.subjects}
                     value={form.subjects} onChange={chooseSubjects} />
            </div>
          )}
          {level && (!tracks || track) && (!finished || form.completed) && !subjectLevel &&
            group(WORKING.includes(who) ? "Your field of study or work" : "Field of study", "field", options.fields)}
          {["poly", "ite", "ug", "pg"].includes(level) && track && (
            <TextInput label={t("Course or major (optional)")} value={form.programme}
                       onChange={(value) => update({ programme: value })} maxLength={100}
                       placeholder={t("e.g. Mechanical Engineering")} />
          )}
          {WORKING.includes(who) && form.field && (
            <TextInput label={t("Current job title (optional)")} value={form.role}
                       onChange={(value) => update({ role: value })} maxLength={60}
                       placeholder={t("e.g. Sales executive")} />
          )}
          {who && (
            <div className="big-btn">
              <button type="submit" className="btn primary" disabled={busy || !ready}>{t("Continue →")}</button>
              {!ready && <p className="form-hint">{t("Answer the questions above to continue.")}</p>}
            </div>
          )}
        </form>
      </section>
    </>
  );
}
