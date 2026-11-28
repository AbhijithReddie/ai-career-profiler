import { useEffect, useRef } from "react";
import { useLanguage } from "../language.jsx";
import { Button, CareerPicture, StepsBar } from "../components/ui.jsx";
import { CareerScene } from "../components/Journey.jsx";

export default function Reveal({ game, onConfirm, onNext }) {
  const { t } = useLanguage();
  const matches = game.match.matches.slice(0, 3);
  const index = Math.min(Math.max(0, game.guess), matches.length - 1);
  const career = matches[index];
  const next = (index + 1) % matches.length;
  const heading = useRef(null);

  useEffect(() => {
    heading.current?.focus({ preventScroll: true });
  }, [index]);

  return (
    <>
      <StepsBar active={2} />
      <section className="booth-result booth-suggestions" aria-labelledby="suggestions-title">
        <div className="booth-result-heading">
          <CareerPicture id={career.id} size={88} />
          <div>
            <div className="eyebrow">{index === 0
              ? t("Your strongest match")
              : t("Match {number} of {total}", { number: index + 1, total: matches.length })}</div>
            <h1 id="suggestions-title" ref={heading} tabIndex={-1}>{t(career.name)}</h1>
          </div>
        </div>
        <CareerScene scene="plan" lazy />
        {(career.evidence_option || career.reason) && (
          <p className="booth-match-evidence">{t(career.evidence_option || career.reason)}</p>
        )}
        <div className="booth-match-actions">
          <Button kind="primary" onClick={() => onConfirm(career.id)}>{t("Yes, that's me!")}</Button>
          {matches.length > 1 && (
            <Button onClick={() => onNext(next)}>{t(next ? "Show another match" : "Review from the first match")}</Button>
          )}
        </div>
      </section>
    </>
  );
}
