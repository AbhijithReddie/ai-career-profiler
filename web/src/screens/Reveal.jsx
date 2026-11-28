import { useLanguage } from "../language.jsx";
import { Button, CareerPicture, StepsBar } from "../components/ui.jsx";
import { CareerScene } from "../components/Journey.jsx";

export default function Reveal({ game, onConfirm }) {
  const { t } = useLanguage();
  const { matches, limited_experience: limited } = game.match;

  return (
    <>
      <StepsBar active={2} />
      <section className="booth-suggestions" aria-labelledby="suggestions-title">
        <h1 id="suggestions-title">{t("Careers worth exploring")}</h1>
        <p>{t(limited
          ? "These ideas come mainly from your interests. Try a small activity before choosing a direction."
          : "Use these ideas to compare real work and check what each pathway requires.")}</p>
        <CareerScene scene="plan" lazy />
        <div className="booth-suggestion-grid">
          {matches.map((career) => (
            <article className="booth-suggestion" key={career.id}>
              <CareerPicture id={career.id} size={64} />
              <h2>{t(career.name)}</h2>
              {career.evidence_option && <p><strong>{t("Your answer")}</strong> {t(career.evidence_option)}</p>}
              {career.check_title && (
                <details>
                  <summary><strong>{t("What to check")}</strong> {t(career.check_title)}</summary>
                  <p>{t(career.check_detail)}</p>
                </details>
              )}
              {career.try_next && <p><strong>{t("Try next")}</strong> {t(career.try_next)}</p>}
              <Button kind="primary" onClick={() => onConfirm(career.id)}>
                {t("See roadmap for {career}", { career: t(career.name) })}
              </Button>
            </article>
          ))}
        </div>
      </section>
    </>
  );
}
