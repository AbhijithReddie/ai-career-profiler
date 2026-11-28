import { useCareerTranslations, useLanguage } from "./language.jsx";
/*
AI Career Profiler - React frontend (Task 4: Build the Final Experience)

Flow:  Welcome -> About you -> Seven questions -> Ranked career suggestions
       -> Your match -> Your career plan summary

The game state lives in one object that is saved to sessionStorage, so a refresh resumes the game,
and every screen gets a browser history entry, so the Back button works inside the game.
*/
import { useEffect, useRef, useState } from "react";
import { callApi, getToken, setToken } from "./api.js";
import { Alert, TextInput } from "./components/ui.jsx";
import { JourneyBrand } from "./components/Journey.jsx";
import { START, clearGame, loadGame, saveGame } from "./game.js";
import About from "./screens/About.jsx";
import Hero from "./screens/Hero.jsx";
import Matching from "./screens/Matching.jsx";
import Plan, { PlanLoading } from "./screens/Plan.jsx";
import Quiz from "./screens/Quiz.jsx";
import Reveal from "./screens/Reveal.jsx";
import Welcome from "./screens/Welcome.jsx";
import { preloadScenarioArt } from "./stories/ScenarioIllustration.jsx";
import { warmQuizPreviews } from "./stories/artAssets.js";

function viewOf(game) {
  return { page: game.page, guess: game.guess, answers: game.answers.length };
}

export default function App() {
  const { t } = useLanguage();
  const [health, setHealth] = useState(undefined);        // undefined = checking, null = unreachable
  const [unlocked, setUnlocked] = useState(Boolean(getToken()));
  const [password, setPassword] = useState("");
  const [passwordError, setPasswordError] = useState("");

  const [game, setGame] = useState(loadGame);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [matchFailed, setMatchFailed] = useState(false);
  const [resultFailed, setResultFailed] = useState(false);
  useCareerTranslations(game, health?.ai === "groq");

  const gameRef = useRef(game);
  gameRef.current = game;
  const update = (changes) => setGame((old) => ({ ...old, ...changes }));

  // Check the backend once when the app opens
  useEffect(() => {
    callApi("/api/health").then(({ data }) => setHealth(data || null));
  }, []);

  // Save progress for this tab after every change
  useEffect(() => { saveGame(game); }, [game]);

  // ---------- Browser history: one entry per screen, so Back works inside the game ----------

  const fromHistory = useRef(false);
  const view = viewOf(game);
  const viewKey = `${view.page}|${view.guess}|${view.answers}`;
  useEffect(() => {
    if (fromHistory.current) { fromHistory.current = false; return; }
    const entry = { careerProfiler: viewOf(gameRef.current) };
    const previous = window.history.state?.careerProfiler;
    if (!previous || game.page === "matching" || previous.page === "matching") window.history.replaceState(entry, "");
    else window.history.pushState(entry, "");
    const reducedMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: 0, behavior: reducedMotion ? "auto" : "smooth" });
  }, [viewKey]);   // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    function onBack(event) {
      const target = event.state?.careerProfiler;
      const now = gameRef.current;
      fromHistory.current = true;
      if (!target || target.page === "welcome") { playAgain(); return; }
      if (target.page === "boarding") { update({ page: "boarding" }); return; }
      if (target.page === "about" && now.aboutOptions) { update({ page: "about" }); return; }
      if (target.page === "quiz" && now.current) {
        if (target.answers < now.answers.length) loadNext(now.answers.slice(0, target.answers));
        else update({ page: "quiz" });
        return;
      }
      if (target.page === "reveal" && now.match) { update({ page: "reveal", guess: target.guess ?? 0 }); return; }
      if (target.page === "result" && now.result) { update({ page: "result" }); return; }
      fromHistory.current = false;
    }
    window.addEventListener("popstate", onBack);
    return () => window.removeEventListener("popstate", onBack);
  }, []);   // eslint-disable-line react-hooks/exhaustive-deps

  async function api(path, payload) {
    const response = await callApi(path, payload);
    if (response.locked) { setToken(""); setUnlocked(false); }
    if (response.error) setError(response.error);
    return response.data ?? null;
  }

  // ---------- Button actions ----------

  async function start(name) {
    if (busy) return;
    setBusy(true); setError("");
    const options = await api(`/api/about?flow=${START.flow}`);
    setBusy(false);
    if (!options) return;
    warmQuizPreviews();
    preloadScenarioArt(options.art_sequence?.[0]);
    update({ ...START, page: "about", name, aboutOptions: options });
  }

  // One request at a time, so double taps cannot answer twice
  async function loadNext(answers, about = gameRef.current.about, stage = gameRef.current.stage) {
    setBusy(true); setError("");
    const { flow, aboutOptions } = gameRef.current;
    preloadScenarioArt(aboutOptions?.art_sequence?.[answers.length]);
    const data = await api("/api/next", { stage, flow, about, answers });
    setBusy(false);
    if (!data) return;
    preloadScenarioArt(data.next_art_id);
    if (data.done) {
      setMatchFailed(false);
      update({ answers, about, stage, match: null, page: "matching" });
    } else {
      update({ answers, about, stage, current: data, page: "quiz" });
    }
  }

  function submitAbout() {
    if (busy) return;
    const { form, aboutOptions } = game;
    const about = {
      education: form.education,
      field: form.field,
    };
    const stage = aboutOptions.stage_education.includes(form.education) ? form.stage : aboutOptions.education_only_stage;
    if (!about.education || !about.field || !stage) {
      setError("Please answer the questions marked with *.");
      return;
    }
    loadNext([], about, stage);
  }

  function choose(questionId, optionIndex) {
    // Ignore double taps: only answer the question that is actually on screen right now
    const now = gameRef.current;
    if (busy || now.page !== "quiz" || now.current?.question?.id !== questionId) return;
    loadNext([...now.answers, { q: questionId, o: optionIndex }]);
  }

  function undo() {
    const now = gameRef.current;
    if (busy || now.page !== "quiz" || now.answers.length === 0) return;
    loadNext(now.answers.slice(0, -1));
  }

  function confirm(careerId) {
    setResultFailed(false); setError("");
    update({ chosenId: careerId, result: null, page: "result" });
  }

  function playAgain() {
    clearGame();
    prefetch.current = null;
    resultRun.current++;
    matchRun.current++;
    setError("");
    setGame(START);
  }

  async function unlock() {
    if (!password) return;
    const { data, error: failed } = await callApi("/api/unlock", { password });
    if (data?.token) { setToken(data.token); setUnlocked(true); setPasswordError(""); }
    else setPasswordError(failed || "Wrong password.");
  }

  // ---------- The AI picks the careers (runs when the matching page opens) ----------

  const matchRun = useRef(0);
  async function runMatch() {
    const run = ++matchRun.current;
    const now = gameRef.current;
    setMatchFailed(false); setError("");
    const data = await api("/api/match", { stage: now.stage, flow: now.flow, about: now.about, answers: now.answers });
    if (run !== matchRun.current) return;
    if (!data) { setMatchFailed(true); return; }
    update({ match: data, guess: 0, page: "reveal" });
  }
  useEffect(() => { if (game.page === "matching") runMatch(); }, [game.page]);   // eslint-disable-line react-hooks/exhaustive-deps

  // ---------- The career plan ----------
  // While the player looks at the first guess, its plan is already being written,
  // so "Yes, that's me!" usually opens the plan without the 10-20 second AI wait.

  const prefetch = useRef(null);
  function requestPlan(careerId) {
    const now = gameRef.current;
    return callApi("/api/result", {
      name: now.name, stage: now.stage, flow: now.flow, answers: now.answers, career_id: careerId, about: now.about,
      matches: now.match.matches, signature: now.match.signature,
    });
  }
  useEffect(() => {
    const first = game.match?.matches?.[0];
    if (game.flow !== "classic" || game.page !== "reveal" || game.guess !== 0 || !first) return;
    const key = `${first.id}|${game.match.signature}`;
    if (prefetch.current?.key !== key) prefetch.current = { key, request: requestPlan(first.id) };
  }, [game.page, game.guess, game.match]);   // eslint-disable-line react-hooks/exhaustive-deps

  const resultRun = useRef(0);
  async function runResult() {
    const run = ++resultRun.current;
    const now = gameRef.current;
    setResultFailed(false); setError("");
    const key = `${now.chosenId}|${now.match?.signature}`;
    const pending = prefetch.current?.key === key ? prefetch.current.request : requestPlan(now.chosenId);
    prefetch.current = null;
    const reply = await pending;
    if (run !== resultRun.current) return;
    if (reply.locked) { setToken(""); setUnlocked(false); }
    if (!reply.data) { setError(reply.error || "Something went wrong."); setResultFailed(true); return; }
    update({ result: reply.data });
    if (reply.data.profile_id) void callApi("/api/jobs", { profile_id: reply.data.profile_id });
  }
  useEffect(() => {
    if (game.page === "result" && !game.result && game.match) runResult();
  }, [game.page, game.chosenId]);   // eslint-disable-line react-hooks/exhaustive-deps


  // =====================================================
  // SCREENS
  // =====================================================

  if (health?.locked && !unlocked) {
    return (
      <main className="page">
        <JourneyBrand />
        <TextInput label={t("Enter the access password")} type="password" value={password}
                   onChange={setPassword} onEnter={unlock} />
        {passwordError && <Alert>{t(passwordError)}</Alert>}
      </main>
    );
  }

  const errorBanner = error && !(game.page === "matching" || (game.page === "result" && !game.result))
    ? <Alert>{t(error)}</Alert> : null;

  let screen;
  if (game.page === "about") {
    screen = <About game={game} busy={busy} onSubmit={submitAbout}
                    onChange={(form) => { setError(""); update({ form }); }} />;
  } else if (game.page === "quiz" && game.current) {
    screen = <Quiz game={game} busy={busy} onChoose={choose} onUndo={undo} />;
  } else if (game.page === "matching") {
    screen = <Matching count={game.answers.length} failed={matchFailed} error={error} onRetry={runMatch} />;
  } else if (game.page === "reveal" && game.match) {
    screen = <Reveal game={game} onConfirm={confirm} onNext={(guess) => update({ guess })} />;
  } else if (game.page === "result" && game.result) {
    screen = <Plan result={game.result} onPlayAgain={playAgain} />;
  } else if (game.page === "result") {
    screen = <PlanLoading failed={resultFailed} error={error} onRetry={runResult} />;
  } else if (game.page === "boarding") {
    screen = <Welcome health={health} busy={busy} name={game.name}
                      onNameChange={(name) => update({ name })} onStart={start} />;
  } else {
    return <main className="booth-home"><Hero onPlay={() => {
      warmQuizPreviews();
      preloadScenarioArt("saturday");
      update({ page: "boarding" });
    }} /></main>;
  }

  return (
    <main className={`page page-${game.page}`}>
      <JourneyBrand demo={health?.ai === "demo"} />
      {errorBanner}
      {screen}
    </main>
  );
}
