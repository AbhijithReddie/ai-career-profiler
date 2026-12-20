import { useEffect, useMemo, useRef, useState } from "react";
import { useLanguage } from "../language.jsx";
import { CareerPicture, StepsBar, revealIntoView } from "../components/ui.jsx";

// Shown before the player types; the server sends its own list (catalogue.popular)
const POPULAR = ["data_analyst", "ai_engineer", "cybersecurity", "digital_marketer", "software_engineer",
                 "project_manager", "business_analyst", "procurement", "financial_analyst", "sales"];
export const DREAM_STEPS = ["About you", "Your goal", "Skill check", "Your roadmap"];

// Every broad career plus the specific job titles under it (Cardiologist under Doctor, and so on)
export function careerEntries(careers) {
  const entries = [];
  for (const career of careers) {
    entries.push({ key: career.id, id: career.id, name: career.name, category: career.category, aliases: career.aliases });
    for (const title of career.titles || []) {
      entries.push({ key: `${career.id}|${title}`, id: career.id, title, name: title, parent: career.name,
                     category: career.category, aliases: [] });
    }
  }
  return entries;
}

// Rank careers for a search: name matches first, then other names people use (IPS -> Police Officer).
export function searchCareers(entries, categories, query, category, popular = POPULAR) {
  const pool = category ? entries.filter((entry) => entry.category === category) : entries;
  const words = query.trim().toLowerCase();
  if (!words) {
    if (category) return pool.map((career) => ({ career }));
    return popular.map((id) => pool.find((entry) => entry.key === id)).filter(Boolean).map((career) => ({ career }));
  }
  const ranked = [];
  for (const career of pool) {
    const name = career.name.toLowerCase();
    const alias = career.aliases.find((item) => item.toLowerCase().includes(words));
    let score = 0;
    if (name.startsWith(words) || name.split(/[\s/()]+/).some((part) => part.startsWith(words))) score = 3;
    else if (name.includes(words)) score = 2;
    else if ((career.parent || "").toLowerCase().includes(words)) score = 1.6;
    else if (alias) score = 1.5;
    else if ((categories[career.category] || "").toLowerCase().includes(words)) score = 1;
    if (score) ranked.push({ career, score: score + (career.title ? 0 : .1), alias: score === 1.5 ? alias : null });
  }
  return ranked.sort((a, b) => b.score - a.score || a.career.name.localeCompare(b.career.name)).slice(0, 30);
}

export default function Mind({ game, catalogue, busy, onDiscover, onDream, onLoadCatalogue }) {
  const { t } = useLanguage();
  const [open, setOpen] = useState(Boolean(game.dreamId));
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");
  const [picked, setPicked] = useState(game.dreamId ? (game.dreamTitle ? `${game.dreamId}|${game.dreamTitle}` : game.dreamId) : null);
  const search = useRef(null);
  const picker = useRef(null);
  const cta = useRef(null);

  useEffect(() => {
    if (open && !catalogue) onLoadCatalogue();
    if (open) {
      search.current?.focus({ preventScroll: true });
      requestAnimationFrame(() => revealIntoView(picker.current, "start"));
    }
  }, [open]);   // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (picked) requestAnimationFrame(() => revealIntoView(cta.current, "nearest"));
  }, [picked]);

  const entries = useMemo(() => catalogue ? careerEntries(catalogue.careers) : [], [catalogue]);
  const results = useMemo(() => catalogue ? searchCareers(entries, catalogue.categories, query, category, catalogue.popular) : [],
                          [catalogue, entries, query, category]);
  const chosen = entries.find((entry) => entry.key === picked);
  const firstName = game.name ? `, ${game.name}` : "";

  return (
    <>
      <StepsBar active={1} names={open ? DREAM_STEPS : undefined} />
      <section className="mind" aria-labelledby="mind-title">
        <div className="mind-head">
          <div className="eyebrow">{t("Before we start")}</div>
          <h1 id="mind-title">{t("Do you already have a career in mind{name}?", { name: firstName })}</h1>
          <p>{t("If you do, we’ll check your readiness and map the route. If not, we’ll help you find options that suit you.")}</p>
        </div>

        <div className="mind-choices">
          <button type="button" className={`mind-choice${open ? " on" : ""}`} aria-expanded={open}
                  onClick={() => setOpen(true)}>
            <strong>{t("Yes, I have a role in mind")}</strong>
            <small>{t("Get a short skill check and a step-by-step roadmap.")}</small>
          </button>
          <button type="button" className="mind-choice" onClick={onDiscover} disabled={busy}>
            <strong>{t("Not yet, help me explore")}</strong>
            <small>{t("Answer 7 short questions and see careers that suit you.")}</small>
          </button>
        </div>

        {open && (
          <div ref={picker} className="dream-picker reveal-in">
            <label className="dream-search">
              <span>{t("Which career?")}</span>
              <input ref={search} className="input" type="search" value={query} maxLength={40}
                     placeholder={t("Try data analyst, digital marketing, cybersecurity…")}
                     onChange={(event) => setQuery(event.target.value)} />
            </label>
            {catalogue && (
              <div className="category-chips" role="group" aria-label={t("Filter by field")}>
                <button type="button" className={!category ? "on" : ""} aria-pressed={!category}
                        onClick={() => setCategory("")}>{t(query ? "All fields" : "Popular")}</button>
                {Object.entries(catalogue.categories).map(([id, label]) => (
                  <button type="button" key={id} className={category === id ? "on" : ""} aria-pressed={category === id}
                          onClick={() => setCategory(category === id ? "" : id)}>{t(label)}</button>
                ))}
              </div>
            )}
            {!catalogue && <p className="form-hint" role="status">{t("Loading careers…")}</p>}
            {catalogue && results.length === 0 && (
              <p className="form-hint">{t("No match yet. Try a broader word, like “data”, “marketing” or “manager”.")}</p>
            )}
            <div className="dream-grid" role="radiogroup" aria-label={t("Careers")}>
              {results.map(({ career, alias }) => (
                <button type="button" key={career.key} role="radio" aria-checked={picked === career.key}
                        className={`dream-card${picked === career.key ? " on" : ""}`} onClick={() => setPicked(career.key)}>
                  <CareerPicture id={career.id} size={56} />
                  <span>
                    <strong>{t(career.name)}</strong>
                    <small>{alias ? t("includes “{alias}”", { alias }) : career.parent ? t(career.parent)
                      : t(catalogue.categories[career.category])}</small>
                  </span>
                </button>
              ))}
            </div>
            {chosen && (
              <div ref={cta} className="dream-cta reveal-in">
                <button type="button" className="btn primary" disabled={busy} onClick={() => onDream(chosen)}>
                  {t("Continue with {career} →", { career: t(chosen.name) })}
                </button>
              </div>
            )}
          </div>
        )}
      </section>
    </>
  );
}
