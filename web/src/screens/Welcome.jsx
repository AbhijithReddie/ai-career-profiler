import { useState } from "react";
import { BACKEND_URL } from "../api.js";
import { Alert, Button, TextInput } from "../components/ui.jsx";
import { STAGES } from "../game.js";

export default function Welcome({ health, busy, onStart }) {
  const [name, setName] = useState("");
  return (
    <>
      <div className="hero">
        <div className="big" aria-hidden="true">🔮</div>
        <h1>AI Career Profiler</h1>
        <p>Tell us a little about you, answer a few fun questions, and our AI will pick the
          career you were made for from 150+ careers - with a plan to get there. All in under 3 minutes.</p>
      </div>

      {health === null &&
        <Alert>⚠️ Can't reach the server at {BACKEND_URL}. Please refresh this page in a moment.</Alert>}
      {health && health.ai !== "groq" &&
        <div className="caption">ℹ️ AI key not set on the server - results will use the built-in career guide.</div>}

      <TextInput label="What should we call you?" value={name} onChange={setName}
                 placeholder="Your first name (optional)" maxLength={40} />
      <p><b>Who are you right now?</b> Tap to start 👇</p>
      <div className="stages" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        {[0, 2].map((row) => (
          <div className="cols" key={row}>
            {Object.entries(STAGES).slice(row, row + 2).map(([key, label]) => (
              <Button key={key} onClick={() => onStart(key, name.trim())} disabled={busy}>{label}</Button>
            ))}
          </div>
        ))}
      </div>
    </>
  );
}
