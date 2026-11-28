import { useLanguage } from "../language.jsx";
import { useEffect, useRef } from "react";
import { Button, StepsBar } from "../components/ui.jsx";
import { ScenarioProgress } from "../components/Journey.jsx";
import ScenarioIllustration from "../stories/ScenarioIllustration.jsx";

export default function Quiz({ game, busy, onChoose, onUndo }) {
  const { t } = useLanguage();
  const { current, answers } = game;
  const question = current.question;
  const booth = Boolean(question.art_id);
  const heading = useRef(null);

  useEffect(() => {
    heading.current?.focus({ preventScroll: true });
  }, [question.id, current.number]);

  return (
    <>
      <StepsBar active={1} />
      <ScenarioProgress number={current.number} max={current.max} count={answers.length} booth={booth} />
      <section className="mission" key={question.id} aria-labelledby="scenario-question" aria-busy={busy}>
        <div className="qcard">
          <div className="scenario-art">
            <ScenarioIllustration key={question.id} question={question} priority />
          </div>
          <div className="scenario-copy">
            <h1 id="scenario-question" className="text" ref={heading} tabIndex={-1}>{t(question.text)}</h1>
            {!booth && <p>{t("Pick what you would naturally do.")}</p>}
          </div>
        </div>
        <div className={question.options.at(-1) === "None of these" ? "options options-with-none" : "options"}>
          {question.options.map((label, index) => (
            <Button key={index} onClick={() => onChoose(question.id, index)} disabled={busy}>
              <span className="choice-letter" aria-hidden="true">{String.fromCharCode(65 + index)}</span>
              <span>{t(label)}</span>
            </Button>
          ))}
        </div>
      </section>
      {answers.length > 0 && <Button kind="tertiary" onClick={onUndo} disabled={busy}>{t("↩ Undo last answer")}</Button>}
    </>
  );
}
