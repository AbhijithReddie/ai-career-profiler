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
      {qrImage && <img src={qrImage} alt={t("QR code for your career report")} width={176} height={176} />}
      <div>
        <h2>{t("Scan for your full plan")}</h2>
        <p>{t("Your step-by-step roadmap and a one-page PDF, on your phone.")}</p>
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
        <div className="eyebrow">{t(profile.dream ? "Your goal" : "A career worth exploring")}</div>
        <h1 id="booth-result-title">{t(chosen.name)}</h1>
        {profile.dream?.total > 0 && (
          <div className={`readiness level-${profile.dream.level}`}>
            {t("Skill check {score}/{total} · {label}", { score: profile.dream.score, total: profile.dream.total,
                                                          label: t(profile.dream.label) })}
          </div>
        )}
      </div>
      <p className="booth-finale-message">{message}</p>
      {reportUrl ? <ReportCode key={reportUrl} reportUrl={reportUrl} /> :
        <Alert kind="info">{t("Your career pamphlet could not be saved.")}</Alert>}
      <button type="button" className="booth-button booth-return" onClick={onPlayAgain}>{t("Back to Home")}</button>
    </section>
  );
}
