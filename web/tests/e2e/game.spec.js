import { expect, test } from "@playwright/test";

// A fake backend, so these tests need no server, database or AI key
const QUESTIONS = ["saturday", "zombie", "first_week", "hawker", "superpower", "office"];
const MATCHES = ["Data Analyst", "Teacher", "Chef"].map((name, i) => ({
  id: ["data_analyst", "teacher", "chef"][i], name, emoji: "⭐", category: "Test", category_id: "tech", fit: 90 - i * 10,
  reason: `Reason ${i}`, path: { type: "open", label: "🟢 Open to everyone", note: "Anyone can start." },
}));
const card = (m) => ({ ...m, overall_fit: 70, personality_fit: m.fit, skills_ready: 50, have_skills: ["Excel"],
                      missing_skills: ["SQL"], route: "A course.", evidence_option: "Investigate data", try_next: "Use a public dataset" });

async function mockApi(page) {
  await page.route("http://api.test/**", async (route) => {
    const path = new URL(route.request().url()).pathname;
    const body = route.request().postDataJSON?.() ?? null;
    const json = (data) => route.fulfill({ json: data, headers: { "Access-Control-Allow-Origin": "*" } });
    if (path === "/api/health") return json({ status: "ok", ai: "groq", locked: false });
    if (path === "/api/about") return json({ study: { levels: { finished: "Finished studying" }, tracks: {}, years: {},
      subjectLevels: {}, subjects: {}, fields: { it_eng: "Computing / IT" },
      completed: { degree: "Bachelor's degree" }, statuses: { fresher: "Fresher" } } });
    if (path === "/api/next") {
      const n = body.answers.length;
      if (n >= 6) return json({ done: true, traits: [] });
      return json({ done: false, number: n + 1, max: 7, question: { id: QUESTIONS[n], emoji: "🙂",
        text: `Question ${QUESTIONS[n]}?`, options: Array.from({ length: 8 }, (_, i) => `Option ${i + 1}`) } });
    }
    if (path === "/api/match") return json({ matches: MATCHES, ai_used: true, traits: ["💻 Tech builder"], dream: null, signature: "s" });
    if (path === "/api/result") {
      return json({ profile_id: "p1", report_url: "http://api.test/r/p1", next_milestone: "Learn data foundations",
        profile: { name: "Ana", chosen: card(MATCHES.find(({ id }) => id === body.career_id)),
                   matches: MATCHES.map(card), education: { level: "Bachelor's degree", field: "IT" },
                   career_skills: ["Lesson planning", "Classroom management"],
                   interests: { Tech: 90 }, soft_skills: { Teamwork: 60 } },
        analysis: { headline: "Data fan", summary: "You like data.", ai_used: true,
                    strengths: [{ title: "Analytical", detail: "Yes." }], transferable_skills: ["Excel"],
                    careers: MATCHES.map((m) => ({ id: m.id, why: "Because." })), gap_plan: [{ skill: "SQL", how: "Course." }],
                    roadmap: [{ step: "This month", action: "Learn SQL." }], singapore_tip: "SkillsFuture." } });
    }
    if (path === "/api/jobs") return json({ jobs: [], total_found: 0, search_term: "x", message: "No jobs.", search_url: "https://www.mycareersfuture.gov.sg/" });
    return route.fulfill({ status: 404, json: { error: "Not found" } });
  });
}

async function toQuiz(page) {
  await mockApi(page);
  await page.goto("/");
  await expect(page.getByRole("banner").getByRole("img", { name: "Career Orbit" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Find what fits. See where it leads." })).toBeVisible();
  await expect(page.getByRole("button")).toHaveCount(1);
  await page.getByRole("button", { name: "Play" }).click();
  await page.getByRole("button", { name: "Continue", exact: true }).click();
  await page.getByRole("radio", { name: /Fresh graduate/ }).click();
  await page.getByRole("button", { name: "Bachelor's degree" }).click();
  await page.getByRole("button", { name: "Computing / IT" }).click();
  await page.getByRole("button", { name: "Continue →" }).click();
  await page.getByRole("button", { name: /Not yet, help me discover/ }).click();
  await expect(page.getByText("Question 1 · the AI may guess early 👀")).toBeVisible();
}

async function answer(page, count) {
  for (let i = 0; i < count; i++) {
    await page.getByRole("button", { name: "Option 1", exact: true }).click();
    await page.waitForTimeout(150);
  }
}

test("a player goes from welcome to the QR code", async ({ page }) => {
  await toQuiz(page);
  await answer(page, 6);
  await expect(page.getByRole("heading", { name: "Data Analyst" })).toBeVisible();
  await page.getByRole("button", { name: "Show another match" }).click();
  await expect(page.getByRole("heading", { name: "Teacher" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Data Analyst" })).toHaveCount(0);
  await page.getByRole("button", { name: "Yes, that's me!" }).click();
  await expect(page.getByRole("heading", { name: "Teacher" })).toBeVisible();
  await expect(page.getByAltText("QR code for your career report")).toBeVisible();
  await expect(page.getByRole("link", { name: /Open career pamphlet/ })).toHaveAttribute("href", "http://api.test/r/p1");
  await expect(page.locator(".booth-finale-message")).toContainText("Congrats on finishing!");
  const skills = page.getByRole("region", { name: "Primary skills" });
  await expect(skills.getByRole("listitem")).toHaveText(["Lesson planning", "Classroom management"]);
  await expect(skills.getByRole("button")).toHaveCount(0);
  await page.getByRole("button", { name: "Back to Home" }).click();
  await expect(page.getByRole("button", { name: "Play" })).toBeVisible();
});

test("the Back button goes to the previous question instead of leaving the site", async ({ page }) => {
  await toQuiz(page);
  await answer(page, 2);
  const quizUrl = page.url();
  await expect(page.getByText("Question 3 · the AI may guess early 👀")).toBeVisible();
  await page.goBack();
  await expect(page.getByText("Question 2 · the AI may guess early 👀")).toBeVisible();
  expect(page.url()).toBe(quizUrl);
});

test("a refresh keeps the game", async ({ page }) => {
  await toQuiz(page);
  await answer(page, 3);
  await expect(page.getByText("Question 4 · the AI may guess early 👀")).toBeVisible();
  await page.reload();
  await expect(page.getByText("Question 4 · the AI may guess early 👀")).toBeVisible();
});
