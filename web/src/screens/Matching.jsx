import { Alert, Button, Status, StepsBar } from "../components/ui.jsx";

export default function Matching({ failed, error, onRetry }) {
  return (
    <>
      <StepsBar active={2} />
      <div className="hero">
        <div className="big" aria-hidden="true">🔮</div>
        <h1>Reading your answers...</h1>
        <p>Our AI is comparing you with 150+ careers. This usually takes 5-20 seconds.</p>
      </div>
      <Status label={failed ? "Something went wrong" : "🤖 The AI is choosing your best careers..."}
              state={failed ? "error" : "running"}
              lines={["✅ Shortlisted realistic careers for your studies and experience",
                      "🤖 The AI is weighing your answers, education and skills..."]} />
      {failed && (
        <>
          {error && <Alert>{error}</Alert>}
          <div><Button onClick={onRetry}>Try again</Button></div>
        </>
      )}
    </>
  );
}
