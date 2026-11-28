/*
AI Career Profiler - React frontend (Task 4: Build the Final Experience)

Flow:  Welcome -> About you -> Questions (6-7, adaptive, 8 options each) -> AI picks your careers
       -> Your match -> Your career plan (4 parts)

Same screens and behaviour as the earlier Streamlit app; the Flask backend is unchanged.
*/
import { useEffect, useRef, useState } from "react";
import QRCode from "qrcode";
import { BACKEND_URL, callApi, getToken, setToken } from "./api.js";

const STAGES = {
  student: "🎒 Student",
  fresher: "🎓 Fresh graduate",
  working: "💼 Working",
  switcher: "🔄 Switching careers",
};

// The 4 parts of the career plan, shown as a guided tour after the match
const PLAN_PARTS = [
  ["fit", "📊 Why you fit"],
  ["path", "🧭 Path & roadmap"],
  ["jobs", "💼 Jobs"],
  ["home", "📱 Take it home"],
];
const PART_KEYS = PLAN_PARTS.map(([key]) => key);

// Questions that have a cartoon scene (the rest show their emoji)
const SCENES = new Set(["ai_half", "best_workday", "big_mistake", "first_week", "friend", "group_project", "hawker",
  "headline", "ikea", "job_offers", "movie_night", "mrt", "office", "one_tool", "promotion", "saturday",
  "school_project", "superpower", "windfall", "workshop", "zombie"]);

const EMPTY_ABOUT = { education: null, field: null, skillsByField: {}, other_skills: "", experience: null, years: null, role: "" };


// ---------- Small building blocks ----------

function CareerPicture({ id, size }) {
  return <img src={`/art/careers/${id}.svg`} alt=""
              style={{ width: size, height: size, borderRadius: 28, display: "block", margin: "0 auto" }} />;
}

function QuestionPicture({ question }) {
  if (!SCENES.has(question.id)) return <div className="emoji">{question.emoji}</div>;
  return <img src={`/art/questions/${question.id}.svg`} alt=""
              style={{ width: 360, maxWidth: "100%", borderRadius: 24, display: "block", margin: "0 auto" }} />;
}

// Progress pills at the top of every page, so players always know what comes next
function StepsBar({ active }) {
  const names = ["About you", "Questions", "Your match", "Your career plan"];
  return (
    <div className="steps">
      {names.map((name, index) => (
        <div key={name} className={index < active ? "done" : index === active ? "now" : ""}>
          {index < active ? "✓ " : ""}{name}
        </div>
      ))}
    </div>
  );
}

function Button({ children, onClick, kind = "secondary", disabled }) {
  return <button className={`btn ${kind}`} onClick={onClick} disabled={disabled}>{children}</button>;
}

function Pills({ options, value, onChange, multi = false }) {
  const entries = Array.isArray(options) ? options.map((option) => [option, option]) : Object.entries(options);
  const selected = multi ? value || [] : value;
  const toggle = (key) => {
    if (multi) onChange(selected.includes(key) ? selected.filter((item) => item !== key) : [...selected, key]);
    else onChange(selected === key ? null : key);
  };
  return (
    <div className="pills">
      {entries.map(([key, label]) => {
        const on = multi ? selected.includes(key) : selected === key;
        return <button key={key} className={`pill-btn${on ? " on" : ""}`} onClick={() => toggle(key)}>{label}</button>;
      })}
    </div>
  );
}

function TextInput({ label, value, onChange, placeholder, type = "text", hideLabel = false, onEnter }) {
  return (
    <div className="field">
      {!hideLabel && <label>{label}</label>}
      <input className="input" type={type} value={value} placeholder={placeholder} aria-label={label}
             onChange={(event) => onChange(event.target.value)}
             onKeyDown={(event) => { if (event.key === "Enter" && onEnter) onEnter(); }} />
    </div>
  );
}

function Status({ label, state = "running", lines = [] }) {
  const icon = state === "running" ? <div className="spinner" /> : null;
  return (
    <div className={`status ${state}`}>
      <div className="status-head">{icon}<span>{label}</span></div>
      {state !== "complete" && lines.length > 0 &&
        <div className="status-body">{lines.map((line) => <div key={line}>{line}</div>)}</div>}
    </div>
  );
}

function Toggle({ label, value, onChange }) {
  return (
    <div className={`toggle${value ? " on" : ""}`} role="switch" aria-checked={value} tabIndex={0}
         onClick={() => onChange(!value)} onKeyDown={(event) => { if (event.key === " ") onChange(!value); }}>
      <div className="track" /><span>{label}</span>
    </div>
  );
}

function Bars({ scores, limit = 5 }) {
  return Object.entries(scores).slice(0, limit).map(([name, score]) => (
    <div key={name} style={{ fontSize: ".9rem", marginTop: ".45rem" }}>
      {name}<span style={{ float: "right" }}>{score}%</span>
      <div className="bar"><div style={{ width: `${score}%` }} /></div>
    </div>
  ));
}

function Ring({ percent, label }) {
  return (
    <div style={{ textAlign: "center" }}>
      <div className="ring" style={{ background: `conic-gradient(#257de0 ${percent}%, #e6f0fc 0)` }}>
        <div>{percent}%</div>
      </div>
      <div className="label" style={{ marginTop: ".4rem" }}>{label}</div>
    </div>
  );
}

function Tags({ skills, kind }) {
  const mark = kind === "have" ? "✓ " : "+ ";
  return skills.map((skill) => <span key={skill} className={`tag ${kind}`}>{mark}{skill}</span>);
}

function salaryText(job) {
  if (job.salary_min && job.salary_max) {
    return `S$${job.salary_min.toLocaleString("en-US")} - S$${job.salary_max.toLocaleString("en-US")} ${job.salary_type.toLowerCase()}`;
  }
  return "Salary not shown";
}


// =====================================================
// THE APP
// =====================================================

export default function App() {
  const [health, setHealth] = useState(undefined);        // undefined = checking, null = unreachable
  const [unlocked, setUnlocked] = useState(Boolean(getToken()));
  const [password, setPassword] = useState("");
  const [passwordError, setPasswordError] = useState("");

  const [page, setPage] = useState("welcome");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const [nameInput, setNameInput] = useState("");
  const [name, setName] = useState("");
  const [stage, setStage] = useState(null);
  const [aboutOptions, setAboutOptions] = useState(null);
  const [form, setForm] = useState(EMPTY_ABOUT);
  const [about, setAbout] = useState(null);
  const [answers, setAnswers] = useState([]);
  const [current, setCurrent] = useState(null);           // the question on screen
  const [match, setMatch] = useState(null);               // the AI's top 3, traits and dream career
  const [matchFailed, setMatchFailed] = useState(false);
  const [guess, setGuess] = useState(0);
  const [chosenId, setChosenId] = useState(null);
  const [result, setResult] = useState(null);
  const [jobData, setJobData] = useState(null);
  const [resultStep, setResultStep] = useState(0);
  const [resultFailed, setResultFailed] = useState(false);
  const [part, setPart] = useState("fit");
  const [onlyReady, setOnlyReady] = useState(false);
  const [qrImage, setQrImage] = useState("");

  // Check the backend once when the app opens
  useEffect(() => {
    callApi("/api/health").then(({ data }) => setHealth(data || null));
  }, []);

  // Jump back to the top on every new view
  const view = `${page}|${part}|${answers.length}|${guess}`;
  useEffect(() => { window.scrollTo({ top: 0, behavior: "smooth" }); }, [view]);

  // One request at a time, so double taps cannot answer twice
  async function api(path, payload) {
    const response = await callApi(path, payload);
    if (response.locked) { setToken(""); setUnlocked(false); }
    if (response.error) setError(response.error);
    return response.data ?? null;
  }

  // ---------- Button actions ----------

  async function start(chosenStage) {
    if (busy) return;
    setBusy(true); setError("");
    const options = await api(`/api/about?stage=${chosenStage}`);
    setBusy(false);
    if (!options) return;
    setStage(chosenStage);
    setName(nameInput.trim());
    setAboutOptions(options);
    setForm(EMPTY_ABOUT);
    setPage("about");
  }

  async function loadNext(newAnswers, aboutData = about) {
    setBusy(true); setError("");
    const data = await api("/api/next", { stage, about: aboutData, answers: newAnswers });
    setBusy(false);
    if (!data) return false;
    setAnswers(newAnswers);
    if (data.done) {
      setMatch(null); setMatchFailed(false);
      setPage("matching");                     // the AI now decides the careers
    } else {
      setCurrent(data);
      setPage("quiz");
    }
    return true;
  }

  async function submitAbout() {
    if (busy) return;
    const working = stage === "working" || stage === "switcher";
    const aboutData = {
      education: form.education,
      field: form.field,
      skills: form.skillsByField[form.field] || [],
      other_skills: form.other_skills,
      experience: form.experience,
      years: form.years,
      role: form.role,
    };
    if (!aboutData.education || !aboutData.field || !(working ? aboutData.years : aboutData.experience)) {
      setError("Please answer the questions marked with *.");
      return;
    }
    setAbout(aboutData);
    await loadNext([], aboutData);
  }

  function choose(questionId, optionIndex) {
    // Ignore double taps: only answer the question that is actually on screen right now
    if (busy || page !== "quiz" || current?.question?.id !== questionId) return;
    loadNext([...answers, { q: questionId, o: optionIndex }]);
  }

  function undo() {
    if (busy || page !== "quiz" || answers.length === 0) return;
    loadNext(answers.slice(0, -1));
  }

  function confirm(careerId) {
    setChosenId(careerId);
    setResult(null); setJobData(null); setResultFailed(false);
    setPart("fit"); setOnlyReady(false);
    setPage("result");
  }

  function playAgain() {
    setPage("welcome"); setError(""); setNameInput(""); setName(""); setStage(null); setAboutOptions(null);
    setForm(EMPTY_ABOUT); setAbout(null); setAnswers([]); setCurrent(null); setMatch(null); setGuess(0);
    setChosenId(null); setResult(null); setJobData(null); setPart("fit"); setQrImage("");
  }

  async function unlock() {
    if (!password) return;
    const { data, error: failed } = await callApi("/api/unlock", { password });
    if (data?.token) { setToken(data.token); setUnlocked(true); setPasswordError(""); }
    else setPasswordError(failed || "Wrong password.");
  }

  // ---------- The AI picks the careers (runs when the matching page opens) ----------

  const matchRun = useRef(0);
  async function runMatch() {
    const run = ++matchRun.current;
    setMatchFailed(false); setError("");
    const data = await api("/api/match", { stage, about, answers });
    if (run !== matchRun.current) return;
    if (!data) { setMatchFailed(true); return; }
    setMatch(data);
    setGuess(0);
    setPage("reveal");
  }
  useEffect(() => { if (page === "matching") runMatch(); }, [page]);   // eslint-disable-line react-hooks/exhaustive-deps

  // ---------- Build the career plan (runs when the result page opens) ----------

  const resultRun = useRef(0);
  async function runResult() {
    const run = ++resultRun.current;
    setResultFailed(false); setResultStep(0); setError("");
    const data = await api("/api/result", {
      name, stage, answers, career_id: chosenId, about,
      matches: match.matches,                  // the AI's top 3
    });
    if (run !== resultRun.current) return;
    if (!data) { setResultFailed(true); return; }
    setResultStep(1);
    const jobsReply = await callApi("/api/jobs", { profile_id: data.profile_id });
    if (run !== resultRun.current) return;
    setJobData(jobsReply.data || {
      jobs: [], total_found: 0, search_term: "",
      message: jobsReply.error || "Job search is not available right now.",
      search_url: "https://www.mycareersfuture.gov.sg/",
    });
    setResult(data);
    QRCode.toDataURL(data.report_url, { errorCorrectionLevel: "M", margin: 2, scale: 7,
                                        color: { dark: "#0b3d91", light: "#ffffff" } }).then(setQrImage);
  }
  useEffect(() => { if (page === "result" && !result) runResult(); }, [page, chosenId]);   // eslint-disable-line react-hooks/exhaustive-deps


  // =====================================================
  // PASSWORD (only when the server has a site password)
  // =====================================================

  if (health?.locked && !unlocked) {
    return (
      <div className="page">
        <h3 style={{ margin: 0 }}>🔒 AI Career Profiler</h3>
        <TextInput label="Enter the access password" type="password" value={password}
                   onChange={setPassword} onEnter={unlock} />
        {passwordError && <div className="alert error">{passwordError}</div>}
      </div>
    );
  }

  const errorBanner = error && <div className="alert error">{error}</div>;


  // =====================================================
  // WELCOME
  // =====================================================

  if (page === "welcome") {
    return (
      <div className="page">
        {errorBanner}
        <div className="hero">
          <div className="big">🔮</div>
          <h1>AI Career Profiler</h1>
          <p>Tell us a little about you, answer a few fun questions, and our AI will pick the
            career you were made for from 150+ careers - with a plan to get there. All in under 3 minutes.</p>
        </div>

        {health === null &&
          <div className="alert error">⚠️ Can't reach the server at {BACKEND_URL}. Please refresh this page in a moment.</div>}
        {health && health.ai !== "groq" &&
          <div className="caption">ℹ️ AI key not set on the server - results will use the built-in career guide.</div>}

        <TextInput label="What should we call you?" value={nameInput} onChange={setNameInput}
                   placeholder="Your first name (optional)" />
        <p><b>Who are you right now?</b> Tap to start 👇</p>
        <div className="stages" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          {[0, 2].map((row) => (
            <div className="cols" key={row}>
              {Object.entries(STAGES).slice(row, row + 2).map(([key, label]) => (
                <Button key={key} onClick={() => start(key)} disabled={busy}>{label}</Button>
              ))}
            </div>
          ))}
        </div>
      </div>
    );
  }


  // =====================================================
  // ABOUT YOU (asked first, so suggestions fit the player's education)
  // =====================================================

  if (page === "about") {
    const options = aboutOptions;
    const working = stage === "working" || stage === "switcher";
    const update = (changes) => { setError(""); setForm((old) => ({ ...old, ...changes })); };
    return (
      <div className="page">
        {errorBanner}
        <StepsBar active={0} />
        <div className="hero" style={{ padding: "1.3rem 1.5rem 1.1rem" }}>
          <h1 style={{ fontSize: "1.6rem" }}>First, a little about you 👋</h1>
          <p>Your studies and experience shape which careers are realistic for you - so the AI only suggests
            paths that make sense.</p>
        </div>

        <p><b>🎓 Your highest education *</b></p>
        <Pills options={options.education} value={form.education} onChange={(value) => update({ education: value })} />
        <p><b>📚 Field of study *</b></p>
        <Pills options={options.field} value={form.field} onChange={(value) => update({ field: value })} />

        {working ? (
          <>
            <p><b>💼 Years of work experience *</b></p>
            <Pills options={options.years} value={form.years} onChange={(value) => update({ years: value })} />
            <TextInput label="Current or last job title" value={form.role} onChange={(value) => update({ role: value })}
                       placeholder="Current or last job title (optional)" />
          </>
        ) : (
          <>
            <p><b>💼 Your experience so far *</b></p>
            <Pills options={options.experience} value={form.experience}
                   onChange={(value) => update({ experience: value })} />
          </>
        )}

        {form.field && (
          <>
            <p><b>🛠️ Skills you already have</b> (optional - tap all that apply)</p>
            <Pills multi options={options.skills[form.field]} value={form.skillsByField[form.field]}
                   onChange={(value) => update({ skillsByField: { ...form.skillsByField, [form.field]: value } })} />
            <TextInput label="Other skills" hideLabel value={form.other_skills}
                       onChange={(value) => update({ other_skills: value })}
                       placeholder="Other skills, comma separated (optional)" />
          </>
        )}

        <div className="big-btn" style={{ marginTop: ".5rem" }}>
          <Button kind="primary" onClick={submitAbout} disabled={busy}>Start the questions →</Button>
        </div>
      </div>
    );
  }


  // =====================================================
  // QUIZ (one tap per question)
  // =====================================================

  if (page === "quiz") {
    const question = current.question;
    const done = current.number - 1;
    return (
      <div className="page">
        {errorBanner}
        <StepsBar active={1} />
        <div>
          <div className="dots">{"●".repeat(done)}<span>{"●".repeat(current.max - done)}</span></div>
          <div className="counter">Question {current.number} · the AI may guess early 👀</div>
        </div>
        <div className="qcard" key={question.id}>
          <QuestionPicture question={question} />
          <div className="text">{question.text}</div>
        </div>

        <div className="options" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          {[0, 2, 4, 6].filter((row) => row < question.options.length).map((row) => (
            <div className="cols" key={`${question.id}_${row}`}>
              {question.options.slice(row, row + 2).map((label, offset) => (
                <Button key={label} onClick={() => choose(question.id, row + offset)} disabled={busy}>{label}</Button>
              ))}
            </div>
          ))}
        </div>

        {answers.length > 0 && <Button kind="tertiary" onClick={undo} disabled={busy}>↩ Undo last answer</Button>}
      </div>
    );
  }


  // =====================================================
  // THE AI PICKS THE CAREERS (short loading step between the questions and the guess)
  // =====================================================

  if (page === "matching") {
    return (
      <div className="page">
        <StepsBar active={2} />
        <div className="hero">
          <div className="big">🔮</div>
          <h1>Reading your answers...</h1>
          <p>Our AI is comparing you with 150+ careers.</p>
        </div>
        <Status label={matchFailed ? "Something went wrong" : "🤖 The AI is choosing your best careers..."}
                state={matchFailed ? "error" : "running"}
                lines={["✅ Shortlisted realistic careers for your studies and experience",
                        "🤖 The AI is weighing your answers, education and skills..."]} />
        {matchFailed && (
          <>
            {errorBanner}
            <div><Button onClick={runMatch}>Try again</Button></div>
          </>
        )}
      </div>
    );
  }


  // =====================================================
  // YOUR MATCH (the AI's guess)
  // =====================================================

  if (page === "reveal") {
    const { matches, dream } = match;
    const intro = ["🔮 I've got it... I think you'd make a brilliant",
                   "🤔 Hmm, okay. Then you must be a",
                   "😏 Last guess. You're definitely a"][guess];
    const shown = matches[guess];
    return (
      <div className="page">
        {errorBanner}
        <StepsBar active={2} />

        {shown ? (
          <>
            <div className="hero" key={shown.id}>
              <p>{intro}</p>
              <div style={{ margin: ".8rem 0 .4rem" }}><CareerPicture id={shown.id} size={210} /></div>
              <h1>{shown.name}</h1>
              <p>{shown.category} · AI match <b>{shown.fit}%</b></p>
              <div className="badge">{shown.path.label} · {shown.path.note}</div>
            </div>
            {shown.reason && (
              <div className="card" style={{ textAlign: "center" }} key={`reason_${shown.id}`}>
                <div className="label">{match.ai_used ? "Why the AI picked this" : "Why this fits you"}</div>
                <p style={{ marginTop: ".3rem" }}>{shown.reason}</p>
              </div>
            )}
            <div style={{ textAlign: "center" }}>
              {match.traits.map((trait) => <span key={trait} className="tag">{trait}</span>)}
            </div>
            <div className="big-btn" style={{ marginTop: ".5rem" }}>
              <Button kind="primary" onClick={() => confirm(shown.id)}>🎉 Yes, that's me!  See my career plan →</Button>
            </div>
            <Button onClick={() => setGuess(guess + 1)}>🙅 Not quite - guess again</Button>
            <div className="plan-intro">Next: <b>your personal career plan</b> - why you fit, your path and roadmap,
              real jobs, and a report to take home.</div>
          </>
        ) : (
          <>
            <div className="hero">
              <div className="big">😅</div>
              <h1>You're hard to read!</h1>
              <p>Which of my guesses was closest? Tap it to see your career plan.</p>
            </div>
            {matches.map((item) => (
              <Button key={item.id} onClick={() => confirm(item.id)}>
                {item.emoji} {item.name}  ·  {item.fit}%  ·  {item.path.label}
              </Button>
            ))}
          </>
        )}

        {dream && (
          <>
            <div className="card">
              <div className="label">Your answers also fit</div>
              <h4 style={{ marginTop: ".3rem" }}>{dream.emoji} {dream.name} · {dream.fit}%</h4>
              <p><span className="path-badge">{dream.path.label}</span> {dream.path.note}</p>
            </div>
            <Button kind="tertiary" onClick={() => confirm(dream.id)}>I still want to explore {dream.name} →</Button>
          </>
        )}
      </div>
    );
  }


  // =====================================================
  // YOUR CAREER PLAN (guided, 4 parts)
  // =====================================================

  if (!result) {
    const lines = ["✅ Matched your answers and studies against 150+ careers",
                   "🤖 The AI is writing your personal career story..."];
    if (resultStep >= 1) lines.push("💼 Looking for real jobs in Singapore...");
    return (
      <div className="page">
        <StepsBar active={3} />
        <Status label={resultFailed ? "Something went wrong" : "✨ Building your career plan..."}
                state={resultFailed ? "error" : "running"} lines={lines} />
        {resultFailed && (
          <>
            {errorBanner}
            <div><Button onClick={runResult}>Try again</Button></div>
          </>
        )}
      </div>
    );
  }

  const profile = result.profile;
  const story = result.analysis;
  const chosen = profile.chosen;
  const reasons = Object.fromEntries(story.careers.map((item) => [item.id, item]));
  const partIndex = PART_KEYS.indexOf(part);
  const plan = Object.fromEntries(story.gap_plan.map((item) => [item.skill, item.how]));

  return (
    <div className="page">
      {errorBanner}
      <StepsBar active={3} />

      {/* Header (same picture as the guess, so the two pages feel connected) */}
      <div className="hero" style={{ padding: "1.5rem 1.5rem 1.3rem" }}>
        <p>Here's your career plan, {profile.name || "you"}</p>
        <div style={{ margin: ".6rem 0 .3rem" }}><CareerPicture id={chosen.id} size={140} /></div>
        <h1>{chosen.name}</h1>
        <p>{story.headline}</p>
        <div className="badge">{chosen.path.label}</div>
      </div>

      <div className="plan-intro">Your plan has <b>4 parts</b> - you are on part <b>{partIndex + 1}</b>.
        Tap any part, or use the button at the bottom 👇</div>
      <div className="cols plan-nav">
        {PLAN_PARTS.map(([key, label], index) => (
          <Button key={key} kind={key === part ? "primary" : "secondary"} onClick={() => setPart(key)}>
            {index < partIndex ? "✓ " : ""}{label}
          </Button>
        ))}
      </div>

      {/* ---------- Part 1: why you fit ---------- */}
      {part === "fit" && (
        <>
          <div className="part-title">📊 Why you fit</div>
          <div className="cols">
            {[["Overall fit", chosen.overall_fit], ["AI match", chosen.personality_fit], ["Skills ready", chosen.skills_ready]]
              .map(([label, value]) => (
                <div key={label} className="card kpi"><div className="label">{label}</div><div className="value">{value}%</div></div>
              ))}
          </div>

          <div className="card">
            <div className="label">Who you are</div>
            <p style={{ marginTop: ".4rem" }}>{story.summary}</p>
            <p style={{ marginTop: ".6rem" }}><b>Why {chosen.name}:</b> {reasons[chosen.id]?.why || ""}</p>
          </div>

          <h5>⚡ Your strengths</h5>
          <div className="cols">
            {story.strengths.map((strength) => (
              <div key={strength.title} className="card" style={{ height: "100%" }}>
                <h4>{strength.title}</h4><p>{strength.detail}</p>
              </div>
            ))}
          </div>

          <h5>🎯 Your top careers</h5>
          <div className="card">
            {profile.matches.map((item) => (
              <div key={item.id} style={{ margin: ".2rem 0 1rem" }}>
                <b>{item.emoji} {item.name}{item.id === chosen.id ? " ⭐" : ""}</b>
                <span style={{ float: "right", color: "#257de0", fontWeight: 800 }}>{item.overall_fit}%</span>
                <div className="bar" style={{ height: 14 }}><div style={{ width: `${item.overall_fit}%`, height: 14 }} /></div>
                <div style={{ fontSize: ".85rem", color: "#666" }}>
                  AI match {item.personality_fit}% · Skills ready {item.skills_ready}% · <span className="path-badge">{item.path.label}</span>
                </div>
                <div style={{ fontSize: ".9rem", marginTop: ".2rem" }}>{reasons[item.id]?.why || ""}</div>
              </div>
            ))}
            <div style={{ fontSize: ".8rem", color: "#888" }}>
              Chosen by the AI from 150+ careers using your answers, studies and experience.
              Overall fit = 70% AI match + 30% skills you already have.
            </div>
          </div>

          <div className="cols">
            <div className="card"><div className="label">Your interests</div><Bars scores={profile.interests} /></div>
            <div className="card"><div className="label">Your soft skills (estimated)</div><Bars scores={profile.soft_skills} /></div>
          </div>
          <div className="card">
            <div className="label">Transferable skills you already have</div>
            <div style={{ marginTop: ".4rem" }}><Tags skills={story.transferable_skills} kind="plain" /></div>
          </div>
          {!story.ai_used && <div className="caption">AI was unavailable, so this analysis was built from our career guide.</div>}
        </>
      )}

      {/* ---------- Part 2: path, skill gap and roadmap ---------- */}
      {part === "path" && (
        <>
          <div className="part-title">🧭 Your path & roadmap</div>
          <div className="card">
            <div className="label">Your path from {profile.education.field}</div>
            <h4 style={{ marginTop: ".3rem" }}>{chosen.path.label}</h4>
            <p>{chosen.path.note}</p>
            <p style={{ marginTop: ".6rem" }}><b>The usual route:</b> {chosen.route}</p>
          </div>

          <div className="cols">
            <div className="card" style={{ flex: 1 }}><Ring percent={chosen.skills_ready} label="Skills ready" /></div>
            <div className="card" style={{ flex: 2 }}>
              <div className="label">Skills you have</div>
              <div style={{ margin: ".4rem 0 .8rem" }}>
                {chosen.have_skills.length ? <Tags skills={chosen.have_skills} kind="have" /> : "None yet - that is okay!"}
              </div>
              <div className="label">Skills to build</div>
              <div style={{ marginTop: ".4rem" }}>
                {chosen.missing_skills.length ? <Tags skills={chosen.missing_skills} kind="missing" /> : "None - you are ready to apply!"}
              </div>
            </div>
          </div>

          {chosen.missing_skills.length > 0 && (
            <div className="card">
              <div className="label">Courses & ways to close the gap</div>
              {chosen.missing_skills.map((skill) => (
                <div key={skill} style={{ margin: ".5rem 0" }}>
                  <span className="tag missing">+ {skill}</span> <span style={{ color: "#444" }}>{plan[skill] || ""}</span>
                </div>
              ))}
            </div>
          )}

          <h5>🗺️ Your learning roadmap</h5>
          <div className="card">
            {story.roadmap.map((step, index) => (
              <div key={step.step} className="step">
                <div className="num">{index + 1}</div>
                <div><b>{step.step}</b><br />{step.action}</div>
              </div>
            ))}
          </div>
          <div className="card">
            <div className="label">🇸🇬 Getting started in Singapore</div>
            <p style={{ marginTop: ".4rem" }}>{story.singapore_tip}</p>
          </div>

          {profile.matches.filter((item) => item.id !== chosen.id).map((item) => (
            <details key={item.id} className="expander">
              <summary>Skill gap for {item.emoji} {item.name}</summary>
              <div><Tags skills={item.have_skills} kind="have" /><Tags skills={item.missing_skills} kind="missing" /></div>
            </details>
          ))}
        </>
      )}

      {/* ---------- Part 3: job matches ---------- */}
      {part === "jobs" && (
        <>
          <div className="part-title">💼 Real jobs for you</div>
          {!jobData.jobs.length ? (
            <div className="alert info">
              {jobData.message || "No jobs found."}{" "}
              <a href={jobData.search_url} target="_blank" rel="noreferrer">Search MyCareersFuture yourself →</a>
            </div>
          ) : (
            <>
              <div className="caption">
                {jobData.total_found} live listings found on MyCareersFuture.gov.sg for "{jobData.search_term}" · best
                matches first · ✓ skills you have · + skills to build
              </div>
              <Toggle label="Only show jobs that fit my experience" value={onlyReady} onChange={setOnlyReady} />
              {(() => {
                const shownJobs = jobData.jobs.filter((job) => job.experience_ok || !onlyReady);
                if (!shownJobs.length) {
                  return <div className="alert info">None of the top matches fit your experience yet - switch the filter off to see them all.</div>;
                }
                return shownJobs.map((job) => (
                  <div key={job.url} className="card">
                    <span className="pill">{job.match_score}% match</span>
                    <b style={{ fontSize: "1.05rem" }}>{job.title}</b><br />
                    <span style={{ color: "#555" }}>
                      {job.company} · {salaryText(job)} · {job.min_experience ? `${job.min_experience}+ yrs experience` : "No minimum experience"}
                    </span>
                    <div style={{ marginTop: ".5rem" }}>
                      <Tags skills={job.matched_skills.slice(0, 5)} kind="have" />
                      <Tags skills={job.missing_skills.slice(0, 4)} kind="missing" />
                    </div>
                    <a href={job.url} target="_blank" rel="noreferrer"
                       style={{ display: "inline-block", marginTop: ".5rem", fontWeight: 700 }}>Apply on MyCareersFuture →</a>
                  </div>
                ));
              })()}
            </>
          )}
        </>
      )}

      {/* ---------- Part 4: QR code - the report downloads on the player's own phone ---------- */}
      {part === "home" && (
        <>
          <div className="part-title">📱 Take your plan home</div>
          <div className="card qr">
            <div>
              <div className="label">Your personal report</div>
              <h3 style={{ margin: ".3rem 0 .4rem", padding: 0, color: "#0b3d91" }}>Scan to download your career plan</h3>
              <p>Point your phone camera at the code. Your PDF report - with why you fit, your path,
                roadmap and job links - downloads straight to your phone.</p>
              <p style={{ fontSize: ".8rem", color: "#888", marginTop: ".5rem" }}>Link valid for 30 days · unique to you</p>
            </div>
            {qrImage && <img src={qrImage} alt="QR code for your career report" />}
          </div>
        </>
      )}

      {/* ---------- Guided "next" button at the bottom of every part ---------- */}
      <div className="big-btn" style={{ marginTop: ".5rem" }}>
        {partIndex < PLAN_PARTS.length - 1 ? (
          <Button kind="primary" onClick={() => setPart(PLAN_PARTS[partIndex + 1][0])}>
            Next: {PLAN_PARTS[partIndex + 1][1]} →
          </Button>
        ) : (
          <Button kind="primary" onClick={playAgain}>🔁 Done - next player</Button>
        )}
      </div>
    </div>
  );
}
