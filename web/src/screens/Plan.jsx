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
  const alternatives = profile.matches.filter(({ id }) => id !== chosen.id).slice(0, 2);
  const points = [
    ["Your answer", chosen.evidence_option ? t(chosen.evidence_option) : ""],
    ["First step", result.next_milestone ? t(result.next_milestone) : ""],
    ["Also explore", alternatives.map(({ name }) => t(name)).join(" · ")],
    ["Try next", chosen.try_next ? t(chosen.try_next) : ""],
  ].filter(([, value]) => value);

  return (
    <section className="booth-result" aria-labelledby="booth-result-title">
      <div className="booth-result-heading">
        <CareerPicture id={chosen.id} size={88} />
        <div>
          <div className="eyebrow">{t("Your career plan")}</div>
          <h1 id="booth-result-title">{t(chosen.name)}</h1>
        </div>
      </div>
      <ul className="booth-points">
        {points.map(([label, value]) => <li key={label}><b>{t(label)}</b><span>{value}</span></li>)}
      </ul>
      {reportUrl ? <ReportCode key={reportUrl} reportUrl={reportUrl} /> :
        <Alert kind="info">{t("Your career pamphlet could not be saved.")}</Alert>}
      <button type="button" className="booth-button booth-return" onClick={onPlayAgain}>{t("Back to Home")}</button>
    </section>
  );
}
