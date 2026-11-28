import { Button, Pills, StepsBar, TextInput } from "../components/ui.jsx";
import { isWorking } from "../game.js";

export default function About({ game, busy, onChange, onSubmit }) {
  const options = game.aboutOptions;
  const form = game.form;
  const update = (changes) => onChange({ ...form, ...changes });
  return (
    <>
      <StepsBar active={0} />
      <div className="hero" style={{ padding: "1.3rem 1.5rem 1.1rem" }}>
        <h1 style={{ fontSize: "1.6rem" }}>First, a little about you 👋</h1>
        <p>Your studies and experience shape which careers are realistic for you - so the AI only suggests
          paths that make sense.</p>
      </div>

      <p><b>🎓 Your highest education *</b></p>
      <Pills label="Your highest education" options={options.education} value={form.education}
             onChange={(value) => update({ education: value })} />
      <p><b>📚 Field of study *</b></p>
      <Pills label="Field of study" options={options.field} value={form.field}
             onChange={(value) => update({ field: value })} />

      {isWorking(game.stage) ? (
        <>
          <p><b>💼 Years of work experience *</b></p>
          <Pills label="Years of work experience" options={options.years} value={form.years}
                 onChange={(value) => update({ years: value })} />
          <TextInput label="Current or last job title" value={form.role} onChange={(value) => update({ role: value })}
                     placeholder="Current or last job title (optional)" maxLength={60} />
        </>
      ) : (
        <>
          <p><b>💼 Your experience so far *</b></p>
          <Pills label="Your experience so far" options={options.experience} value={form.experience}
                 onChange={(value) => update({ experience: value })} />
        </>
      )}

      {form.field && (
        <>
          <p><b>🛠️ Skills you already have</b> (optional - tap all that apply)</p>
          <Pills multi label="Skills you already have" options={options.skills[form.field]}
                 value={form.skillsByField[form.field]}
                 onChange={(value) => update({ skillsByField: { ...form.skillsByField, [form.field]: value } })} />
          <TextInput label="Other skills" hideLabel value={form.other_skills} maxLength={200}
                     onChange={(value) => update({ other_skills: value })}
                     placeholder="Other skills, comma separated (optional)" />
        </>
      )}

      <div className="big-btn" style={{ marginTop: ".5rem" }}>
        <Button kind="primary" onClick={onSubmit} disabled={busy}>Start the questions →</Button>
      </div>
    </>
  );
}
