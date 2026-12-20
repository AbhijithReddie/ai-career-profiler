// The game's state in one place, so it can be saved and restored after a refresh.

export const EMPTY_FORM = { who: null, level: null, track: null, year: null, field: null, subjects: [], completed: null,
                            status: null, programme: "", role: "" };

// Life stages shown as cards on the About page. Students pick a study level next;
// graduates and working players pick their highest qualification.
// Ordered for the booth's main audience: working adults and career switchers first.
export const LIFE_STAGES = [
  { id: "mid", title: "Mid-career professional", detail: "5 to 15 years of work experience" },
  { id: "senior", title: "Senior professional", detail: "More than 15 years of work experience" },
  { id: "returner", title: "Returning to work", detail: "After a career break, or between roles" },
  { id: "early", title: "Early career", detail: "Less than 5 years of work experience" },
  { id: "fresher", title: "Fresh graduate", detail: "Finished studying and looking for a first role" },
  { id: "student", title: "Student", detail: "Secondary, pre-university, ITE, polytechnic or university",
    levels: ["secondary", "preu", "poly", "ite", "ug", "pg"] },
];

export const START = {
  flow: "booth-v10",
  page: "welcome",        // welcome | boarding | about | mind | dream | quiz | matching | reveal | result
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
  mode: null,             // "dream" when the player already has a career in mind, "discover" otherwise
  dreamId: null,          // the career they have in mind
  dreamTitle: null,       // a specific job title under that career, e.g. Cardiologist under Doctor
  dreamName: "",
  dream: null,            // skill check: { questions, picks, ai_used } or { skipped: true }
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
    if (game.page === "mind" && !game.about) game.page = game.aboutOptions ? "about" : "welcome";
    if (game.page === "dream" && !game.dreamId) game.page = game.about ? "mind" : "welcome";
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
