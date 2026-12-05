import { useLanguage } from "../language.jsx";
// Small building blocks shared by every screen
import { useId } from "react";
import { SCENES } from "../art.js";
import careerPortraits from "../stories/careerPortraits.json";

const illustratedCareers = new Set(careerPortraits);

export function preloadCareerPicture(id) {
  if (!illustratedCareers.has(id)) return;
  const image = new Image();
  image.fetchPriority = "low";
  image.src = `/art/career-scenes-v1/${id}.webp`;
}

export function CareerPicture({ id, size }) {
  const icon = `/art/careers/${id}.svg`;
  const portrait = illustratedCareers.has(id) ? `/art/career-scenes-v1/${id}.webp` : icon;
  return <img key={id} className="career-picture" src={portrait} alt="" width={size} height={size}
              decoding="async" style={{ width: size }}
              onError={(event) => {
                if (!event.currentTarget.src.endsWith(icon)) event.currentTarget.src = icon;
              }} />;
}

export function QuestionPicture({ question }) {
  if (!SCENES.has(question.id)) return <div className="emoji" aria-hidden="true">{question.emoji}</div>;
  return <img src={`/art/questions/${question.id}.svg`} alt="" width="360" height="216"
              style={{ width: 360, maxWidth: "100%", height: "auto", borderRadius: 24, display: "block", margin: "0 auto" }} />;
}

// Progress pills at the top of every page, so players always know what comes next
const DISCOVER_STEPS = ["About you", "Questions", "Your match", "Your career plan"];

export function StepsBar({ active, names = DISCOVER_STEPS }) {
  const { t } = useLanguage();
  return (
    <ol className="steps" aria-label={t("Progress")}>
      {names.map((name, index) => (
        <li key={name} className={index < active ? "done" : index === active ? "now" : ""}
            aria-current={index === active ? "step" : undefined}>
          {index < active ? "✓ " : ""}{t(name)}
        </li>
      ))}
    </ol>
  );
}

export function Button({ children, onClick, kind = "secondary", disabled, pressed }) {
  return (
    <button type="button" className={`btn ${kind}`} onClick={onClick} disabled={disabled} aria-pressed={pressed}>
      {children}
    </button>
  );
}

export function Pills({ label, options, value, onChange, multi = false }) {
  const { t } = useLanguage();
  const entries = Array.isArray(options) ? options.map((option) => [option, option]) : Object.entries(options);
  const selected = multi ? value || [] : value;
  const toggle = (key) => {
    if (multi) onChange(selected.includes(key) ? selected.filter((item) => item !== key) : [...selected, key]);
    else onChange(selected === key ? null : key);
  };
  return (
    <div className="pills" role="group" aria-label={label}>
      {entries.map(([key, text]) => {
        const on = multi ? selected.includes(key) : selected === key;
        return (
          <button type="button" key={key} className={`pill-btn${on ? " on" : ""}`} aria-pressed={on}
                  onClick={() => toggle(key)}>{t(text)}</button>
        );
      })}
    </div>
  );
}

export function TextInput({ label, value, onChange, placeholder, type = "text", hideLabel = false, onEnter, maxLength }) {
  const inputId = useId();
  return (
    <div className="field">
      {!hideLabel && <label htmlFor={inputId}>{label}</label>}
      <input id={inputId} className="input" type={type} value={value} placeholder={placeholder}
             aria-label={hideLabel ? label : undefined}
             maxLength={maxLength}
             onChange={(event) => onChange(event.target.value)}
             onKeyDown={(event) => { if (event.key === "Enter" && onEnter) onEnter(); }} />
    </div>
  );
}

export function Status({ label, state = "running", lines = [] }) {
  const { t } = useLanguage();
  return (
    <div className={`status ${state}`} role="status" aria-live="polite">
      <div className="status-head">{state === "running" && <div className="spinner" aria-hidden="true" />}<span>{t(label)}</span></div>
      {state !== "complete" && lines.length > 0 &&
        <div className="status-body">{lines.map((line) => <div key={line}>{t(line)}</div>)}</div>}
    </div>
  );
}

export function Alert({ children, kind = "error" }) {
  return <div className={`alert ${kind}`} role={kind === "error" ? "alert" : "status"}>{children}</div>;
}

export function Toggle({ label, value, onChange }) {
  return (
    <div className={`toggle${value ? " on" : ""}`} role="switch" aria-checked={value} tabIndex={0}
         onClick={() => onChange(!value)}
         onKeyDown={(event) => { if (event.key === " " || event.key === "Enter") { event.preventDefault(); onChange(!value); } }}>
      <div className="track" aria-hidden="true" /><span>{label}</span>
    </div>
  );
}

export function Bars({ scores, limit = 5 }) {
  const { t } = useLanguage();
  return Object.entries(scores).slice(0, limit).map(([name, score]) => (
    <div key={name} style={{ fontSize: ".9rem", marginTop: ".45rem" }}>
      {t(name)}<span style={{ float: "right" }}>{score}%</span>
      <div className="bar" aria-hidden="true"><div style={{ width: `${score}%` }} /></div>
    </div>
  ));
}

export function Ring({ percent, label }) {
  return (
    <div style={{ textAlign: "center" }}>
      <div className="ring" style={{ background: `conic-gradient(var(--primary) ${percent}%, #e6eee0 0)` }}>
        <div>{percent}%</div>
      </div>
      <div className="label" style={{ marginTop: ".4rem" }}>{label}</div>
    </div>
  );
}

export function Tags({ skills, kind }) {
  const { t } = useLanguage();
  const mark = kind === "have" ? "✓ " : "+ ";
  return skills.map((skill) => <span key={skill} className={`tag ${kind}`}>{mark}{t(skill)}</span>);
}

// Bring something that just appeared into view, only if it isn't already fully visible
export function revealIntoView(element, block = "center") {
  if (!element || typeof element.scrollIntoView !== "function") return;
  const box = element.getBoundingClientRect();
  const header = 72;   // sticky brand bar
  if (box.top >= header && box.bottom <= window.innerHeight) return;
  const smooth = !window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  element.scrollIntoView({ behavior: smooth ? "smooth" : "auto", block });
}
