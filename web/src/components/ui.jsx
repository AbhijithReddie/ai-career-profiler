// Small building blocks shared by every screen
import { SCENES } from "../art.js";

export function CareerPicture({ id, size }) {
  return <img src={`/art/careers/${id}.svg`} alt="" width={size} height={size}
              style={{ width: size, height: size, borderRadius: 28, display: "block", margin: "0 auto" }} />;
}

export function QuestionPicture({ question }) {
  if (!SCENES.has(question.id)) return <div className="emoji" aria-hidden="true">{question.emoji}</div>;
  return <img src={`/art/questions/${question.id}.svg`} alt="" width="360" height="216"
              style={{ width: 360, maxWidth: "100%", height: "auto", borderRadius: 24, display: "block", margin: "0 auto" }} />;
}

// Progress pills at the top of every page, so players always know what comes next
export function StepsBar({ active }) {
  const names = ["About you", "Questions", "Your match", "Your career plan"];
  return (
    <ol className="steps" aria-label="Progress">
      {names.map((name, index) => (
        <li key={name} className={index < active ? "done" : index === active ? "now" : ""}
            aria-current={index === active ? "step" : undefined}>
          {index < active ? "✓ " : ""}{name}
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
                  onClick={() => toggle(key)}>{text}</button>
        );
      })}
    </div>
  );
}

export function TextInput({ label, value, onChange, placeholder, type = "text", hideLabel = false, onEnter, maxLength }) {
  return (
    <div className="field">
      {!hideLabel && <label>{label}</label>}
      <input className="input" type={type} value={value} placeholder={placeholder} aria-label={label}
             maxLength={maxLength}
             onChange={(event) => onChange(event.target.value)}
             onKeyDown={(event) => { if (event.key === "Enter" && onEnter) onEnter(); }} />
    </div>
  );
}

export function Status({ label, state = "running", lines = [] }) {
  return (
    <div className={`status ${state}`} role="status" aria-live="polite">
      <div className="status-head">{state === "running" && <div className="spinner" aria-hidden="true" />}<span>{label}</span></div>
      {state !== "complete" && lines.length > 0 &&
        <div className="status-body">{lines.map((line) => <div key={line}>{line}</div>)}</div>}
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
  return Object.entries(scores).slice(0, limit).map(([name, score]) => (
    <div key={name} style={{ fontSize: ".9rem", marginTop: ".45rem" }}>
      {name}<span style={{ float: "right" }}>{score}%</span>
      <div className="bar" aria-hidden="true"><div style={{ width: `${score}%` }} /></div>
    </div>
  ));
}

export function Ring({ percent, label }) {
  return (
    <div style={{ textAlign: "center" }}>
      <div className="ring" style={{ background: `conic-gradient(#257de0 ${percent}%, #e6f0fc 0)` }}>
        <div>{percent}%</div>
      </div>
      <div className="label" style={{ marginTop: ".4rem" }}>{label}</div>
    </div>
  );
}

export function Tags({ skills, kind }) {
  const mark = kind === "have" ? "✓ " : "+ ";
  return skills.map((skill) => <span key={skill} className={`tag ${kind}`}>{mark}{skill}</span>);
}
