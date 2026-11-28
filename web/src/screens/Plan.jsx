import { useEffect, useState } from "react";
import QRCode from "qrcode";
import { Alert, Bars, Button, CareerPicture, Ring, Status, StepsBar, Tags, Toggle } from "../components/ui.jsx";
import { PART_KEYS, PLAN_PARTS } from "../game.js";

function salaryText(job) {
  if (job.salary_min && job.salary_max) {
    return `S$${job.salary_min.toLocaleString("en-US")} - S$${job.salary_max.toLocaleString("en-US")} ${String(job.salary_type || "").toLowerCase()}`;
  }
  return "Salary not shown";
}

export function PlanLoading({ step, failed, error, onRetry }) {
  const lines = ["✅ Matched your answers and studies against 150+ careers",
                 "🤖 The AI is writing your personal career story..."];
  if (step >= 1) lines.push("💼 Looking for real jobs in Singapore...");
  return (
    <>
      <StepsBar active={3} />
      <Status label={failed ? "Something went wrong" : "✨ Building your career plan..."}
              state={failed ? "error" : "running"} lines={lines} />
      {failed && (
        <>
          {error && <Alert>{error}</Alert>}
          <div><Button onClick={onRetry}>Try again</Button></div>
        </>
      )}
    </>
  );
}

function FitPart({ profile, story, chosen, reasons }) {
  return (
    <>
      <h2 className="part-title">📊 Why you fit</h2>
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

      <h3 className="sub-title">⚡ Your strengths</h3>
      <div className="cols">
        {story.strengths.map((strength) => (
          <div key={strength.title} className="card" style={{ height: "100%" }}>
            <h4>{strength.title}</h4><p>{strength.detail}</p>
          </div>
        ))}
      </div>

      <h3 className="sub-title">🎯 Your top careers</h3>
      <div className="card">
        {profile.matches.map((item) => (
          <div key={item.id} style={{ margin: ".2rem 0 1rem" }}>
            <b>{item.emoji} {item.name}{item.id === chosen.id ? " ⭐" : ""}</b>
            <span style={{ float: "right", color: "#1f6cc4", fontWeight: 800 }}>{item.overall_fit}%</span>
            <div className="bar" style={{ height: 14 }} aria-hidden="true"><div style={{ width: `${item.overall_fit}%`, height: 14 }} /></div>
            <div style={{ fontSize: ".85rem", color: "#555" }}>
              AI match {item.personality_fit}% · Skills ready {item.skills_ready}% · <span className="path-badge">{item.path.label}</span>
            </div>
            <div style={{ fontSize: ".9rem", marginTop: ".2rem" }}>{reasons[item.id]?.why || ""}</div>
          </div>
        ))}
        <div style={{ fontSize: ".8rem", color: "#666" }}>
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
  );
}

function PathPart({ profile, story, chosen }) {
  const plan = Object.fromEntries(story.gap_plan.map((item) => [item.skill, item.how]));
  return (
    <>
      <h2 className="part-title">🧭 Your path & roadmap</h2>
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

      <h3 className="sub-title">🗺️ Your learning roadmap</h3>
      <ol className="card roadmap">
        {story.roadmap.map((step, index) => (
          <li key={step.step} className="step">
            <div className="num" aria-hidden="true">{index + 1}</div>
            <div><b>{step.step}</b><br />{step.action}</div>
          </li>
        ))}
      </ol>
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
  );
}

function JobsPart({ jobData }) {
  const [onlyReady, setOnlyReady] = useState(false);
  if (!jobData?.jobs?.length) {
    return (
      <>
        <h2 className="part-title">💼 Real jobs for you</h2>
        <Alert kind="info">
          {jobData?.message || "No jobs found."}{" "}
          <a href={jobData?.search_url || "https://www.mycareersfuture.gov.sg/"} target="_blank" rel="noreferrer">
            Search MyCareersFuture yourself →</a>
        </Alert>
      </>
    );
  }
  const shownJobs = jobData.jobs.filter((job) => job.experience_ok || !onlyReady);
  return (
    <>
      <h2 className="part-title">💼 Real jobs for you</h2>
      <div className="caption">
        {jobData.total_found} live listings found on MyCareersFuture.gov.sg for "{jobData.search_term}" · best
        matches first · ✓ skills you have · + skills to build
      </div>
      <Toggle label="Only show jobs that fit my experience" value={onlyReady} onChange={setOnlyReady} />
      {!shownJobs.length && <Alert kind="info">None of the top matches fit your experience yet - switch the filter off to see them all.</Alert>}
      {shownJobs.map((job) => (
        <div key={job.url} className="card">
          <span className="pill">{job.match_score}% match</span>
          <b style={{ fontSize: "1.05rem" }}>{job.title}</b><br />
          <span style={{ color: "#555" }}>
            {job.company} · {salaryText(job)} · {job.min_experience ? `${job.min_experience}+ yrs experience` : "No minimum experience"}
          </span>
          <div style={{ marginTop: ".5rem" }}>
            <Tags skills={(job.matched_skills || []).slice(0, 5)} kind="have" />
            <Tags skills={(job.missing_skills || []).slice(0, 4)} kind="missing" />
          </div>
          <a href={job.url} target="_blank" rel="noreferrer"
             style={{ display: "inline-block", marginTop: ".5rem", fontWeight: 700 }}>Apply on MyCareersFuture →</a>
        </div>
      ))}
    </>
  );
}

function HomePart({ reportUrl }) {
  const [qrImage, setQrImage] = useState("");
  useEffect(() => {
    if (!reportUrl) return;
    QRCode.toDataURL(reportUrl, { errorCorrectionLevel: "M", margin: 2, scale: 7,
                                  color: { dark: "#0b3d91", light: "#ffffff" } })
      .then(setQrImage)
      .catch(() => setQrImage(""));
  }, [reportUrl]);
  return (
    <>
      <h2 className="part-title">📱 Take your plan home</h2>
      {reportUrl ? (
        <div className="card qr">
          <div>
            <div className="label">Your personal report</div>
            <h3 style={{ margin: ".3rem 0 .4rem", padding: 0, color: "#0b3d91" }}>Scan to download your career plan</h3>
            <p>Point your phone camera at the code. Your PDF report - with why you fit, your path,
              roadmap and job links - downloads straight to your phone.</p>
            <p style={{ fontSize: ".8rem", color: "#666", marginTop: ".5rem" }}>Link valid for 30 days · unique to you</p>
          </div>
          {qrImage && <img src={qrImage} alt="QR code for your career report" />}
        </div>
      ) : (
        <Alert kind="info">Your report could not be saved this time, so there is no QR code. Everything above is still yours to read.</Alert>
      )}
    </>
  );
}

export default function Plan({ game, onPart, onPlayAgain }) {
  const { result, jobData, part } = game;
  const profile = result.profile;
  const story = result.analysis;
  const chosen = profile.chosen;
  const reasons = Object.fromEntries(story.careers.map((item) => [item.id, item]));
  const partIndex = PART_KEYS.indexOf(part);

  return (
    <>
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
      <nav className="cols plan-nav" aria-label="Career plan parts">
        {PLAN_PARTS.map(([key, label], index) => (
          <Button key={key} kind={key === part ? "primary" : "secondary"} onClick={() => onPart(key)}
                  pressed={key === part}>
            {index < partIndex ? "✓ " : ""}{label}
          </Button>
        ))}
      </nav>

      {part === "fit" && <FitPart profile={profile} story={story} chosen={chosen} reasons={reasons} />}
      {part === "path" && <PathPart profile={profile} story={story} chosen={chosen} />}
      {part === "jobs" && <JobsPart jobData={jobData} />}
      {part === "home" && <HomePart reportUrl={result.report_url} />}

      {/* Guided "next" button at the bottom of every part */}
      <div className="big-btn" style={{ marginTop: ".5rem" }}>
        {partIndex < PLAN_PARTS.length - 1 ? (
          <Button kind="primary" onClick={() => onPart(PLAN_PARTS[partIndex + 1][0])}>
            Next: {PLAN_PARTS[partIndex + 1][1]} →
          </Button>
        ) : (
          <Button kind="primary" onClick={onPlayAgain}>🔁 Done - next player</Button>
        )}
      </div>
    </>
  );
}
