import { Button, QuestionPicture, StepsBar } from "../components/ui.jsx";

export default function Quiz({ game, busy, onChoose, onUndo }) {
  const { current, answers } = game;
  const question = current.question;
  const done = current.number - 1;
  return (
    <>
      <StepsBar active={1} />
      <div>
        <div className="dots" aria-hidden="true">{"●".repeat(done)}<span>{"●".repeat(current.max - done)}</span></div>
        <div className="counter">Question {current.number} · the AI may guess early 👀</div>
      </div>
      <div className="qcard" key={question.id}>
        <QuestionPicture question={question} />
        <h2 className="text">{question.text}</h2>
      </div>

      <div className="options" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        {[0, 2, 4, 6].filter((row) => row < question.options.length).map((row) => (
          <div className="cols" key={`${question.id}_${row}`}>
            {question.options.slice(row, row + 2).map((label, offset) => (
              <Button key={label} onClick={() => onChoose(question.id, row + offset)} disabled={busy}>{label}</Button>
            ))}
          </div>
        ))}
      </div>

      {answers.length > 0 && <Button kind="tertiary" onClick={onUndo} disabled={busy}>↩ Undo last answer</Button>}
    </>
  );
}
