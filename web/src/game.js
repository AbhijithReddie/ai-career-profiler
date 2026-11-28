// The game's state in one place, so it can be saved and restored after a refresh.

export const EMPTY_FORM = { level: null, track: null, year: null, field: null, subjects: [], completed: null,
                            status: null, programme: "" };

export const START = {
  flow: "booth-v6",
  page: "welcome",        // welcome | boarding | about | quiz | matching | reveal | result
  name: "",
  stage: null,
  aboutOptions: null,
  form: EMPTY_FORM,
  about: null,
  answers: [],
  current: null,          // the question on screen
  match: null,            // the AI's top 3, traits, dream career and signature
  guess: 0,
  chosenId: null,
  result: null,
};

// ---------- Saving progress for this browser tab ----------

const SAVE_KEY = "career_profiler_game";

export function loadGame() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(SAVE_KEY) || "null");
    if (!saved || typeof saved !== "object" || !saved.page) {
      const galleryLink = ["#illustration-gallery", "#motion-gallery"].includes(window.location.hash);
      return galleryLink ? { ...START, page: "boarding" } : START;
    }
    const game = { ...START, ...saved, flow: saved.flow ?? "classic" };
    if (game.flow !== START.flow) {
      if (game.page === "result" && game.result) {
        return { ...START, page: "result", chosenId: game.chosenId, result: game.result };
      }
      return { ...START, name: game.name, page: game.page === "welcome" ? "welcome" : "boarding" };
    }
    // A screen whose data did not get saved goes back to a safe point
    if (game.page === "quiz" && !game.current) game.page = game.about ? "about" : "welcome";
    if (game.page === "about" && !game.aboutOptions) game.page = "welcome";
    if (game.page === "reveal" && !game.match) game.page = game.answers.length ? "matching" : "welcome";
    if (game.page === "result" && !game.chosenId) game.page = "welcome";
    return game;
  } catch {
    return START;
  }
}

export function saveGame(game) {
  try {
    if (game.page === "welcome") sessionStorage.removeItem(SAVE_KEY);
    else sessionStorage.setItem(SAVE_KEY, JSON.stringify(game));
  } catch { /* storage full or blocked: the game still works, it just won't survive a refresh */ }
}

export function clearGame() {
  try { sessionStorage.removeItem(SAVE_KEY); } catch { /* ignore */ }
}
