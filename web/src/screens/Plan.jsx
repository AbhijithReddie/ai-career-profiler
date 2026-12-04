import { useEffect, useState } from "react";
import QRCode from "qrcode";
import { useLanguage } from "../language.jsx";
import { Alert, Button, CareerPicture, Status, StepsBar } from "../components/ui.jsx";

export function PlanLoading({ failed, error, onRetry }) {
  const { t } = useLanguage();
  return (
    <>
      <StepsBar active={3} />
      <Status label={failed ? "Something went wrong" : "✨ Building your career plan..."}
              state={failed ? "error" : "running"} lines={[]} />
      {failed && <>
        {error && <Alert>{t(error)}</Alert>}
        <div><Button onClick={onRetry}>{t("Try again")}</Button></div>
      </>}
    </>
  );
}

function ReportCode({ reportUrl }) {
  const { t } = useLanguage();
  const [qrImage, setQrImage] = useState("");
  useEffect(() => {
    let active = true;
    QRCode.toDataURL(reportUrl, { errorCorrectionLevel: "M", margin: 4, scale: 6,
                                color: { dark: "#211852", light: "#ffffff" } })
      .then((image) => { if (active) setQrImage(image); })
      .catch(() => { if (active) setQrImage(""); });
    return () => { active = false; };
  }, [reportUrl]);
  return (
    <div className="booth-report">
      {qrImage && <img src={qrImage} alt={t("QR code for your career report")} width={144} height={144} />}
      <div>
        <h2>{t("Scan for your full plan")}</h2>
        <p>{t("Your roadmap, BELLS Tech courses and a downloadable PDF.")}</p>
        <a href={reportUrl} target="_blank" rel="noreferrer">{t("Open career pamphlet")} ↗</a>
      </div>
    </div>
  );
}

export default function Plan({ result, onPlayAgain }) {
  const { t } = useLanguage();
  const { profile, report_url: reportUrl } = result;
  const { chosen } = profile;
  const message = result.analysis?.reveal_message
    ? t(result.analysis.reveal_message)
    : chosen.evidence_option
      ? t("Congrats on finishing! Your answer “{answer}” helped bring this career into view.", { answer: t(chosen.evidence_option) })
      : t("Congrats on finishing! Explore this career to see how the day-to-day work feels.");

  return (
    <section className="booth-result booth-final" aria-labelledby="booth-result-title">
      <div className="booth-finale-banner">
        <div className="booth-finale-art" aria-hidden="true">
          <span>✦</span><span>✧</span><span>✦</span>
          <CareerPicture id={chosen.id} size={256} />
        </div>
        <div className="eyebrow">{t(profile.dream ? "Your roadmap to becoming a" : "A career worth exploring")}</div>
        <h1 id="booth-result-title">{t(chosen.name)}</h1>
        {profile.dream?.total > 0 && (
          <div className={`readiness level-${profile.dream.level}`}>
            {t("Skill check {score}/{total} · {label}", { score: profile.dream.score, total: profile.dream.total,
                                                          label: t(profile.dream.label) })}
          </div>
        )}
      </div>
      <p className="booth-finale-message">{message}</p>
      {result.roadmap?.steps?.length > 0 && (
        <section className="roadmap" aria-labelledby="roadmap-title">
          <h2 id="roadmap-title">{t("How to get there")}</h2>
          <ol>
            {result.roadmap.steps.map((step, index) => (
              <li key={step.title}>
                <span className="roadmap-step" aria-hidden="true">{index + 1}</span>
                <div><h3>{t(step.title)}</h3><p>{t(step.detail)}</p></div>
              </li>
            ))}
          </ol>
          {(result.roadmap.do || result.roadmap.dont) && (
            <div className="roadmap-tips">
              {result.roadmap.do && <p><span aria-hidden="true">👍 </span><strong>{t("Tip:")}</strong> {t(result.roadmap.do)}</p>}
              {result.roadmap.dont && <p><span aria-hidden="true">⚠️ </span><strong>{t("Watch out:")}</strong> {t(result.roadmap.dont)}</p>}
            </div>
          )}
        </section>
      )}
      {chosen.pathway?.requirement && result.roadmap?.steps?.length > 0 && (
        <div className="booth-pathway">
          <div className="eyebrow">{t("Singapore entry pathway")}</div>
          <p>{t(chosen.pathway.requirement)}</p>
        </div>
      )}
      {chosen.pathway && !result.roadmap?.steps?.length && (
        <div className="booth-pathway">
          {chosen.pathway.requirement && <div className="eyebrow">{t("Singapore entry pathway")}</div>}
          <h2>{t(chosen.pathway.title)}</h2>
          <p>{t(chosen.pathway.detail)}</p>
        </div>
      )}
      {profile.career_skills?.length > 0 && (
        <section className="booth-primary-skills" aria-labelledby="booth-skills-title">
          <h2 id="booth-skills-title">{t("Primary skills")}</h2>
          <ul>
            {profile.career_skills.map((skill) => <li key={skill}>{t(skill)}</li>)}
          </ul>
        </section>
      )}
      {profile.nearby?.length > 0 && (
        <section className="nearby" aria-labelledby="nearby-title">
          <h2 id="nearby-title">{t("Careers that use similar strengths")}</h2>
          <p>{t("Good to know while you go for your goal.")}</p>
          <ul>{profile.nearby.map((item) => <li key={item.id}><CareerPicture id={item.id} size={32} />{t(item.name)}</li>)}</ul>
        </section>
      )}
      {reportUrl ? <ReportCode key={reportUrl} reportUrl={reportUrl} /> :
        <Alert kind="info">{t("Your career pamphlet could not be saved.")}</Alert>}
      <button type="button" className="booth-button booth-return" onClick={onPlayAgain}>{t("Back to Home")}</button>
    </section>
  );
}
