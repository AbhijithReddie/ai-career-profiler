import { careerReason, useLanguage } from "../language.jsx";
import { useEffect, useState } from "react";
import QRCode from "qrcode";
import { Alert, Bars, Button, CareerPicture, Ring, Status, StepsBar, Tags, Toggle } from "../components/ui.jsx";
import { PART_KEYS, PLAN_PARTS } from "../game.js";

function salaryText(job, t) {
  if (job.salary_min && job.salary_max) {
    return `S$${job.salary_min.toLocaleString("en-SG")} - S$${job.salary_max.toLocaleString("en-SG")} ${t(String(job.salary_type || "").toLowerCase())}`;
  }
  return t("Salary not shown");
}

export function PlanLoading({ step, failed, error, onRetry }) {
  const { t } = useLanguage();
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
          {error && <Alert>{t(error)}</Alert>}
          <div><Button onClick={onRetry}>{t("Try again")}</Button></div>
        </>
      )}
    </>
  );
}

function FitPart({ profile, story, chosen, reasons }) {
  const { t } = useLanguage();
  return (
    <>
      <h2 className="part-title">{t("📊 Why you fit")}</h2>
      <div className="cols">
        {[["Overall fit", chosen.overall_fit], ["AI match", chosen.personality_fit], ["Skills ready", chosen.skills_ready]]
          .map(([label, value]) => (
            <div key={label} className="card kpi"><div className="label">{t(label)}</div><div className="value">{value}%</div></div>
          ))}
      </div>

      <div className="card">
        <div className="label">{t("Who you are")}</div>
        <p style={{ marginTop: ".4rem" }}>{t(story.summary)}</p>
        <p style={{ marginTop: ".6rem" }}><b>{t("Why {career}:", { career: t(chosen.name) })}</b> {careerReason(t, reasons[chosen.id], "why")}</p>
      </div>

      <h3 className="sub-title">{t("⚡ Your strengths")}</h3>
      <div className="cols">
        {story.strengths.map((strength) => (
          <div key={strength.title} className="card" style={{ height: "100%" }}>
            <h4>{t(strength.title)}</h4><p>{t(strength.detail)}</p>
          </div>
        ))}
      </div>

      <h3 className="sub-title">{t("🎯 Your top careers")}</h3>
      <div className="card">
        {profile.matches.map((item) => (
          <div key={item.id} style={{ margin: ".2rem 0 1rem" }}>
            <b>{item.emoji} {t(item.name)}{item.id === chosen.id ? " ⭐" : ""}</b>
            <span style={{ float: "right", color: "var(--primary)", fontWeight: 800 }}>{item.overall_fit}%</span>
            <div className="bar" style={{ height: 14 }} aria-hidden="true"><div style={{ width: `${item.overall_fit}%`, height: 14 }} /></div>
            <div style={{ fontSize: ".85rem", color: "#555" }}>
              {t(story.ai_used ? "AI match" : "Career match")} {item.personality_fit}% · {t("Skills ready")} {item.skills_ready}% · <span className="path-badge">{t(item.path.label)}</span>
            </div>
            <div style={{ fontSize: ".9rem", marginTop: ".2rem" }}>{careerReason(t, reasons[item.id], "why")}</div>
          </div>
        ))}
        <div style={{ fontSize: ".8rem", color: "#666" }}>
          {t(story.ai_used ? "Chosen by the AI from 150+ careers using your answers, studies and experience. Overall fit = 70% AI match + 30% skills you already have."
            : "Overall fit = 70% career match + 30% skills you already have.")}
        </div>
      </div>

      <div className="cols">
        <div className="card"><div className="label">{t("Your interests")}</div><Bars scores={profile.interests} /></div>
        <div className="card"><div className="label">{t("Your soft skills (estimated)")}</div><Bars scores={profile.soft_skills} /></div>
      </div>
      <div className="card">
        <div className="label">{t("Transferable skills you already have")}</div>
        <div style={{ marginTop: ".4rem" }}><Tags skills={story.transferable_skills} kind="plain" /></div>
      </div>
      {!story.ai_used && <div className="caption">{t("AI was unavailable, so this analysis was built from our career guide.")}</div>}
    </>
  );
}

function PathPart({ profile, story, chosen }) {
  const { t } = useLanguage();
  const plan = Object.fromEntries(story.gap_plan.map((item) => [item.skill, item.how]));
  return (
    <>
      <h2 className="part-title">{t("🧭 Your path & roadmap")}</h2>
      <div className="card">
        <div className="label">{t("Your path from {field}", { field: t(profile.education.field) })}</div>
        <h4 style={{ marginTop: ".3rem" }}>{t(chosen.path.label)}</h4>
        <p>{t(chosen.path.note)}</p>
        <p style={{ marginTop: ".6rem" }}><b>{t("The usual route:")}</b> {t(chosen.route)}</p>
      </div>

      <div className="cols">
        <div className="card" style={{ flex: 1 }}><Ring percent={chosen.skills_ready} label={t("Skills ready")} /></div>
        <div className="card" style={{ flex: 2 }}>
          <div className="label">{t("Skills you have")}</div>
          <div style={{ margin: ".4rem 0 .8rem" }}>
            {chosen.have_skills.length ? <Tags skills={chosen.have_skills} kind="have" /> : t("None yet - that is okay!")}
          </div>
          <div className="label">{t("Skills to build")}</div>
          <div style={{ marginTop: ".4rem" }}>
            {chosen.missing_skills.length ? <Tags skills={chosen.missing_skills} kind="missing" /> : t("None - you are ready to apply!")}
          </div>
        </div>
      </div>

      {chosen.missing_skills.length > 0 && (
        <div className="card">
          <div className="label">{t("Courses & ways to close the gap")}</div>
          {chosen.missing_skills.map((skill) => (
            <div key={skill} style={{ margin: ".5rem 0" }}>
              <span className="tag missing">+ {t(skill)}</span> <span style={{ color: "#444" }}>{t(plan[skill] || "")}</span>
            </div>
          ))}
        </div>
      )}

      <h3 className="sub-title">{t("🗺️ Your learning roadmap")}</h3>
      <ol className="card roadmap">
        {story.roadmap.map((step, index) => (
          <li key={step.step} className="step">
            <div className="num" aria-hidden="true">{index + 1}</div>
            <div><b>{t(step.step)}</b><br />{t(step.action)}</div>
          </li>
        ))}
      </ol>
      <div className="card">
        <div className="label">{t("🇸🇬 Getting started in Singapore")}</div>
        <p style={{ marginTop: ".4rem" }}>{t(story.singapore_tip)}</p>
      </div>

      {profile.matches.filter((item) => item.id !== chosen.id).map((item) => (
        <details key={item.id} className="expander">
          <summary>{t("Skill gap for {career}", { career: `${item.emoji} ${t(item.name)}` })}</summary>
          <div><Tags skills={item.have_skills} kind="have" /><Tags skills={item.missing_skills} kind="missing" /></div>
        </details>
      ))}
    </>
  );
}

function JobsPart({ jobData }) {
  const { t } = useLanguage();
  const [onlyReady, setOnlyReady] = useState(false);
  if (!jobData?.jobs?.length) {
    return (
      <>
        <h2 className="part-title">{t("💼 Real jobs for you")}</h2>
        <Alert kind="info">
          {t(jobData?.message || "No jobs found.")}{" "}
          <a href={jobData?.search_url || "https://www.mycareersfuture.gov.sg/"} target="_blank" rel="noreferrer">
            {t("Search MyCareersFuture yourself →")}</a>
        </Alert>
      </>
    );
  }
  const shownJobs = jobData.jobs.filter((job) => job.experience_ok || !onlyReady);
  return (
    <>
      <h2 className="part-title">{t("💼 Real jobs for you")}</h2>
      <div className="caption">
        {t('{count} live listings found on MyCareersFuture.gov.sg for “{term}” · best matches first · ✓ skills you have · + skills to build',
          { count: jobData.total_found, term: jobData.search_term })}
      </div>
      <Toggle label={t("Only show jobs that fit my experience")} value={onlyReady} onChange={setOnlyReady} />
      {!shownJobs.length && <Alert kind="info">{t("None of the top matches fit your experience yet - switch the filter off to see them all.")}</Alert>}
      {shownJobs.map((job) => (
        <div key={job.url} className="card">
          <span className="pill">{t("{score}% match", { score: job.match_score })}</span>
          <b style={{ fontSize: "1.05rem" }}>{t(job.title)}</b><br />
          <span style={{ color: "#555" }}>
            {job.company} · {salaryText(job, t)} · {job.min_experience
              ? t("{years}+ yrs experience", { years: job.min_experience }) : t("No minimum experience")}
          </span>
          <div style={{ marginTop: ".5rem" }}>
            <Tags skills={(job.matched_skills || []).slice(0, 5)} kind="have" />
            <Tags skills={(job.missing_skills || []).slice(0, 4)} kind="missing" />
          </div>
          <a href={job.url} target="_blank" rel="noreferrer"
             style={{ display: "inline-block", marginTop: ".5rem", fontWeight: 700 }}>{t("Apply on MyCareersFuture →")}</a>
        </div>
      ))}
    </>
  );
}

function HomePart({ reportUrl }) {
  const { t } = useLanguage();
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
      <h2 className="part-title">{t("📱 Take your plan home")}</h2>
      {reportUrl ? (
        <div className="card qr">
          <div>
            <div className="label">{t("Your personal report")}</div>
            <h3 style={{ margin: ".3rem 0 .4rem", padding: 0, color: "#0b3d91" }}>{t("Scan to download your career plan")}</h3>
            <p>{t("Point your phone camera at the code. Your PDF report - with why you fit, your path, roadmap and job links - downloads straight to your phone.")}</p>
            <p style={{ fontSize: ".8rem", color: "#666", marginTop: ".5rem" }}>{t("Link valid for 30 days · unique to you")}</p>
          </div>
          {qrImage && <img src={qrImage} alt={t("QR code for your career report")} />}
        </div>
      ) : (
        <Alert kind="info">{t("Your report could not be saved this time, so there is no QR code. Everything above is still yours to read.")}</Alert>
      )}
    </>
  );
}

export default function Plan({ game, onPart, onPlayAgain }) {
  const { t } = useLanguage();
  const { result, jobData, part } = game;
  const profile = result.profile;
  const story = result.analysis;
  const chosen = profile.chosen;
  const reasons = Object.fromEntries(story.careers.map((item) => [item.id, item]));
  const partIndex = PART_KEYS.indexOf(part);

  return (
    <>
      <StepsBar active={3} />

      <section className="reveal-ticket">
        <div className="ticket-body">
          <div className="ticket-career-art"><CareerPicture id={chosen.id} size={140} /></div>
          <div>
            <div className="eyebrow">{profile.name ? t("{name}’s career plan", { name: profile.name }) : t("Your career plan")}</div>
            <h1>{t(chosen.name)}</h1>
            <p>{t(story.headline)}</p>
            <p className="ticket-path"><strong>{t(chosen.path.label)}</strong></p>
          </div>
        </div>
      </section>

      <div className="plan-intro">{t("Your plan has 4 parts. You’re on part {number}.", { number: partIndex + 1 })}</div>
      <nav className="cols plan-nav" aria-label={t("Career plan parts")}>
        {PLAN_PARTS.map(([key, label], index) => (
          <Button key={key} kind={key === part ? "primary" : "secondary"} onClick={() => onPart(key)}
                  pressed={key === part}>
            {index < partIndex ? "✓ " : ""}{t(label)}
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
            {t("Next: {part} →", { part: t(PLAN_PARTS[partIndex + 1][1]) })}
          </Button>
        ) : (
          <Button kind="primary" onClick={onPlayAgain}>{t("🔁 Done - next player")}</Button>
        )}
      </div>
    </>
  );
}
