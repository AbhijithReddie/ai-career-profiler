import { useLanguage } from "../language.jsx";
import { Alert, Button, Status, StepsBar } from "../components/ui.jsx";
import { CareerScene, Passport, ProfileSignals } from "../components/Journey.jsx";

export default function Matching({ count, failed, error, onRetry }) {
  const { t } = useLanguage();
  return (
    <>
      <StepsBar active={2} />
      <section className="chapter">
        <CareerScene scene="analysis" />
        <div className="chapter-copy">
          <div className="eyebrow">{t("Building your profile")}</div>
          <h1>{t("What do your choices point toward?")}</h1>
          <p>{t("We’re looking for patterns in how you approach problems and checking which careers could fit your interests and background.")}</p>
        </div>
        <ProfileSignals count={count} active={!failed} />
      </section>
      <Passport count={count} complete />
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
