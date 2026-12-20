import { useLanguage } from "../language.jsx";
import { Alert, Button, Status, StepsBar } from "../components/ui.jsx";
import { ProfileSignals } from "../components/Journey.jsx";

export default function Matching({ count, failed, error, onRetry }) {
  const { t } = useLanguage();
  return (
    <>
      <StepsBar active={2} />
      <section className="chapter">
        <div className="chapter-copy">
          <div className="eyebrow">{t("Reviewing your answers")}</div>
          <h1>{t("Matching your profile to careers")}</h1>
          <p>{t("We’re looking for patterns in how you approach problems and checking which careers could fit your interests and background.")}</p>
        </div>
        <ProfileSignals count={count} active={!failed} />
      </section>
      <Status label={failed ? "Something went wrong" : "Finding careers you could explore…"}
              state={failed ? "error" : "running"} />
      {failed && (
        <>
          {error && <Alert>{t(error)}</Alert>}
          <div><Button onClick={onRetry}>{t("Try again")}</Button></div>
        </>
      )}
    </>
  );
}
