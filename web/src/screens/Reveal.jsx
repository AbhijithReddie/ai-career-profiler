import { Button, CareerPicture, StepsBar } from "../components/ui.jsx";

const INTROS = ["🔮 I've got it... I think you'd make a brilliant",
                "🤔 Hmm, okay. Then you must be a",
                "😏 Last guess. You're definitely a"];

export default function Reveal({ game, onConfirm, onGuessAgain }) {
  const { matches, dream } = game.match;
  const shown = matches[game.guess];
  return (
    <>
      <StepsBar active={2} />

      {shown ? (
        <>
          <div className="hero" key={shown.id}>
            <p>{INTROS[game.guess]}</p>
            <div style={{ margin: ".8rem 0 .4rem" }}><CareerPicture id={shown.id} size={210} /></div>
            <h1>{shown.name}</h1>
            <p>{shown.category} · AI match <b>{shown.fit}%</b></p>
            <div className="badge">{shown.path.label} · {shown.path.note}</div>
          </div>
          {shown.reason && (
            <div className="card" style={{ textAlign: "center" }} key={`reason_${shown.id}`}>
              <div className="label">{game.match.ai_used ? "Why the AI picked this" : "Why this fits you"}</div>
              <p style={{ marginTop: ".3rem" }}>{shown.reason}</p>
            </div>
          )}
          <div style={{ textAlign: "center" }}>
            {game.match.traits.map((trait) => <span key={trait} className="tag">{trait}</span>)}
          </div>
          <div className="big-btn" style={{ marginTop: ".5rem" }}>
            <Button kind="primary" onClick={() => onConfirm(shown.id)}>🎉 Yes, that's me!  See my career plan →</Button>
          </div>
          <Button onClick={onGuessAgain}>🙅 Not quite - guess again</Button>
          <div className="plan-intro">Next: <b>your personal career plan</b> - why you fit, your path and roadmap,
            real jobs, and a report to take home.</div>
        </>
      ) : (
        <>
          <div className="hero">
            <div className="big" aria-hidden="true">😅</div>
            <h1>You're hard to read!</h1>
            <p>Which of my guesses was closest? Tap it to see your career plan.</p>
          </div>
          {matches.map((item) => (
            <Button key={item.id} onClick={() => onConfirm(item.id)}>
              {item.emoji} {item.name}  ·  {item.fit}%  ·  {item.path.label}
            </Button>
          ))}
        </>
      )}

      {dream && (
        <>
          <div className="card">
            <div className="label">Your answers also fit</div>
            <h4 style={{ marginTop: ".3rem" }}>{dream.emoji} {dream.name} · {dream.fit}%</h4>
            <p><span className="path-badge">{dream.path.label}</span> {dream.path.note}</p>
          </div>
          <Button kind="tertiary" onClick={() => onConfirm(dream.id)}>I still want to explore {dream.name} →</Button>
        </>
      )}
    </>
  );
}
