import { careerReason, useLanguage } from "../language.jsx";
import { Button, CareerPicture, StepsBar } from "../components/ui.jsx";
import { CareerScene, Passport } from "../components/Journey.jsx";

const INTROS = ["Your first career match", "Your second career match", "Your third career match"];

export default function Reveal({ game, onConfirm, onGuessAgain }) {
  const { t } = useLanguage();
  const { matches, dream } = game.match;
  const shown = matches[game.guess];
  return (
    <>
      <StepsBar active={2} />

      {shown ? (
        <>
          <section className="reveal-ticket" key={shown.id}>
            {game.guess === 0 && <CareerScene scene="plan" />}
            <div className="ticket-body">
              <div className="ticket-career-art"><CareerPicture id={shown.id} size={144} /></div>
              <div>
                <div className="eyebrow">{t(INTROS[game.guess])}</div>
                <h1>{t(shown.name)}</h1>
                <p>{t(shown.category)} · {t(game.match.ai_used ? "AI match" : "Career match")} <b>{shown.fit}%</b></p>
                <p className="ticket-path"><strong>{t(shown.path.label)}</strong> · {t(shown.path.note)}</p>
              </div>
            </div>
          </section>
          {(shown.reason || shown.evidence_option) && (
            <div className="card" style={{ textAlign: "center" }} key={`reason_${shown.id}`}>
              <div className="label">{t(game.match.ai_used ? "Why the AI picked this" : "Why this fits you")}</div>
              <p style={{ marginTop: ".3rem" }}>{careerReason(t, shown)}</p>
            </div>
          )}
          <div style={{ textAlign: "center" }}>
            {game.match.traits.map((trait) => <span key={trait} className="tag">{t(trait)}</span>)}
          </div>
          <div className="big-btn" style={{ marginTop: ".5rem" }}>
            <Button kind="primary" onClick={() => onConfirm(shown.id)}>{t("🎉 Yes, that's me!  See my career plan →")}</Button>
          </div>
          <Button onClick={onGuessAgain}>{t("🙅 Not quite - guess again")}</Button>
          <div className="plan-intro">{t("Your career plan explains why this path might fit, which skills to build and how to get started.")}</div>
        </>
      ) : (
        <>
          <div className="hero">
            <div className="big" aria-hidden="true">😅</div>
            <h1>{t("Which path would you explore?")}</h1>
            <p>{t("Choose any of your matches to see a career plan for it.")}</p>
          </div>
          {matches.map((item) => (
            <Button key={item.id} onClick={() => onConfirm(item.id)}>
              {item.emoji} {t(item.name)}  ·  {item.fit}%  ·  {t(item.path.label)}
            </Button>
          ))}
        </>
      )}

      <Passport count={game.answers.length} complete />

      {dream && (
        <>
          <div className="card">
            <div className="label">{t("Your answers also fit")}</div>
            <h4 style={{ marginTop: ".3rem" }}>{dream.emoji} {t(dream.name)} · {dream.fit}%</h4>
            <p><span className="path-badge">{t(dream.path.label)}</span> {t(dream.path.note)}</p>
          </div>
          <Button kind="tertiary" onClick={() => onConfirm(dream.id)}>{t("I still want to explore {career} →", { career: t(dream.name) })}</Button>
        </>
      )}
    </>
  );
}
