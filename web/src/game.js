// The game's state in one place, so it can be saved and restored after a refresh.

export const STAGES = {
  student: "🎒 Student",
  fresher: "🎓 Fresh graduate",
  working: "💼 Working",
  switcher: "🔄 Switching careers",
};

// The 4 parts of the career plan, shown as a guided tour after the match
export const PLAN_PARTS = [
  ["fit", "📊 Why you fit"],
  ["path", "🧭 Path & roadmap"],
  ["jobs", "💼 Jobs"],
  ["home", "📱 Take it home"],
];
export const PART_KEYS = PLAN_PARTS.map(([key]) => key);

export const EMPTY_FORM = { education: null, field: null, skillsByField: {}, other_skills: "", experience: null, years: null, role: "" };

export const START = {
  page: "welcome",        // welcome | about | quiz | matching | reveal | result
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
  jobData: null,
  part: "fit",
};

export function isWorking(stage) {
  return stage === "working" || stage === "switcher";
}

// ---------- Saving progress for this browser tab ----------

const SAVE_KEY = "career_profiler_game";

export function loadGame() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(SAVE_KEY) || "null");
    if (!saved || typeof saved !== "object" || !saved.page) return START;
    const game = { ...START, ...saved };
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
