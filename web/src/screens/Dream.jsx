import { useEffect, useRef } from "react";
import { useLanguage } from "../language.jsx";
import { Alert, Button, CareerPicture, StepsBar, revealIntoView } from "../components/ui.jsx";
import { DREAM_STEPS } from "./Mind.jsx";

const LETTERS = "ABCD";

// Questions get a little harder each time: warm-up, then building up, then medium
export function levelOf(index, total) {
  const share = index / Math.max(total - 1, 1);
  return share < .3 ? "Warm-up" : share < .7 ? "Building up" : "Medium";
}

export function dreamScore(dream) {
  if (!dream?.questions) return { score: 0, total: 0 };
  const score = dream.picks.filter((pick, index) => pick === dream.questions[index].answer).length;
  return { score, total: dream.questions.length };
}

function streakOf(dream) {
  let streak = 0;
  for (let index = dream.picks.length - 1; index >= 0 && dream.picks[index] === dream.questions[index].answer; index--) {
    streak++;
  }
  return streak;
}

function Intro({ career, busy, failed, onStart, onSkip }) {
  const { t } = useLanguage();
  return (
    <section className="dream-stage dream-intro" aria-labelledby="dream-title">
      <div className="dream-hero-art" aria-hidden="true">
        <span className="spark s1">✦</span><span className="spark s2">✧</span><span className="spark s3">✦</span>
        <CareerPicture id={career.id} size={200} />
      </div>
      <div className="eyebrow">{t("Your goal")}</div>
      <h1 id="dream-title">{t(career.name)}</h1>
      <p className="dream-lead">
        {t("Great choice. Take a 7-question skill check built around real situations in this career. It starts easy and gets a little harder each time, and shows where you already shine.")}
      </p>
      <ul className="dream-perks">
        <li><span aria-hidden="true">⚡</span>{t("7 challenges, easy to medium")}</li>
        <li><span aria-hidden="true">💡</span>{t("Learn something from every answer")}</li>
        <li><span aria-hidden="true">🗺️</span>{t("Your roadmap at the end")}</li>
      </ul>
      {failed && <Alert>{t("We couldn’t load the challenges. Try again, or skip to your roadmap.")}</Alert>}
      <div className="booth-match-actions">
        <Button kind="primary" onClick={onStart} disabled={busy}>
          {busy ? t("Getting your challenges ready…") : t("Start the skill check")}
        </Button>
        <Button onClick={onSkip} disabled={busy}>{t("Skip to my roadmap")}</Button>
      </div>
    </section>
  );
}

function Challenge({ dream, career, onPick, onNext }) {
  const { t } = useLanguage();
  const index = dream.seen;
  const question = dream.questions[index];
  const picked = dream.picks.length > index ? dream.picks[index] : null;
  const answered = picked !== null;
  const right = answered && picked === question.answer;
  const streak = streakOf(dream);
  const heading = useRef(null);
  const next = useRef(null);
  const feedback = useRef(null);
  useEffect(() => {
    heading.current?.focus({ preventScroll: true });
    requestAnimationFrame(() => revealIntoView(heading.current, "center"));
  }, [index]);
  useEffect(() => {
    if (!answered) return;
    next.current?.focus({ preventScroll: true });
    requestAnimationFrame(() => revealIntoView(feedback.current, "nearest"));
  }, [answered]);

  return (
    <section className="dream-stage dream-play" aria-labelledby="challenge-title">
      <div className="dream-play-top">
        <CareerPicture id={career.id} size={44} />
        <div className="dream-dots" aria-label={t("Challenge {number} of {total}", { number: index + 1, total: dream.questions.length })}>
          {dream.questions.map((item, at) => {
            const state = at < dream.picks.length ? (dream.picks[at] === item.answer ? "right" : "wrong") : at === index ? "now" : "";
            return <span key={at} className={`dot ${state}`} />;
          })}
        </div>
        <div className={`streak${streak >= 2 ? " hot" : ""}`} aria-live="polite">
          {streak >= 2 ? t("🔥 {count} in a row", { count: streak }) : t("Challenge {number}/{total}", { number: index + 1, total: dream.questions.length })}
        </div>
      </div>
      <span className={`level-chip level-${levelOf(index, dream.questions.length).split(" ")[0].toLowerCase()}`}>
        {t(levelOf(index, dream.questions.length))}
      </span>
      <h1 id="challenge-title" ref={heading} tabIndex={-1}>{question.question}</h1>
      <div className="dream-options">
        {question.options.map((option, at) => {
          const state = !answered ? "" : at === question.answer ? " right" : at === picked ? " wrong" : " faded";
          return (
            <button type="button" key={at} className={`dream-option${state}`} disabled={answered}
                    aria-pressed={picked === at} onClick={() => onPick(at)}>
              <span className="choice-letter" aria-hidden="true">{LETTERS[at]}</span>
              <span>{option}</span>
              {answered && at === question.answer && <span className="mark" aria-label={t("Correct answer")}>✓</span>}
              {answered && at === picked && !right && <span className="mark" aria-label={t("Your answer")}>✗</span>}
            </button>
          );
        })}
      </div>
      {answered && (
        <div ref={feedback} className={`dream-feedback ${right ? "right" : "wrong"}`} role="status">
          <strong>{right ? t("Nice, that’s it!") : t("Not quite, here’s why")}</strong>
          {question.why && <p>{question.why}</p>}
          <button type="button" ref={next} className="btn primary" onClick={onNext}>
            {index + 1 < dream.questions.length ? t("Next challenge →") : t("See my score →")}
          </button>
        </div>
      )}
    </section>
  );
}

function Score({ dream, career, busy, onFinish }) {
  const { t } = useLanguage();
  const { score, total } = dreamScore(dream);
  const share = total ? score / total : 0;
  const label = share >= .8 ? "Strong start" : share >= .5 ? "Good foundation" : "Room to grow";
  const note = share >= .8 ? "You already think like a pro. Your roadmap shows how to turn that into real experience."
    : share >= .5 ? "A solid base to build on. Your roadmap shows what to learn next."
      : "Everyone starts somewhere. Your roadmap shows the skills to learn first.";
  return (
    <section className="dream-stage dream-score" aria-labelledby="score-title">
      <div className="score-ring" style={{ "--share": `${Math.round(share * 100)}%` }}>
        <div><strong>{score}</strong><span>/{total}</span></div>
      </div>
      <div className="eyebrow">{t("Skill check complete")}</div>
      <h1 id="score-title">{t(label)}</h1>
      <p className="dream-lead">{t(note)}</p>
      <ol className="score-recap">
        {dream.questions.map((item, at) => (
          <li key={at} className={dream.picks[at] === item.answer ? "right" : "wrong"}>
            <span aria-hidden="true">{dream.picks[at] === item.answer ? "✓" : "✗"}</span>{item.question}
          </li>
        ))}
      </ol>
      <div className="booth-match-actions">
        <Button kind="primary" onClick={onFinish} disabled={busy}>{t("See my roadmap →")}</Button>
      </div>
    </section>
  );
}

export default function Dream({ game, career, busy, failed, onStart, onSkip, onPick, onNext, onFinish }) {
  const { dream } = game;
  const done = dream?.questions && dream.seen >= dream.questions.length;
  return (
    <>
      <StepsBar active={2} names={DREAM_STEPS} />
      {!dream?.questions && <Intro career={career} busy={busy} failed={failed} onStart={onStart} onSkip={onSkip} />}
      {dream?.questions && !done && <Challenge dream={dream} career={career} onPick={onPick} onNext={onNext} />}
      {done && <Score dream={dream} career={career} busy={busy} onFinish={onFinish} />}
    </>
  );
}
