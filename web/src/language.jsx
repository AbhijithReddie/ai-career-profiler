import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { callApi } from "./api.js";

const LANGUAGES = [
  { id: "en", tag: "en-SG", label: "English" },
  { id: "zh", tag: "zh-Hans-SG", label: "简体中文 · Mandarin" },
  { id: "ms", tag: "ms-SG", label: "Bahasa Melayu" },
  { id: "ta", tag: "ta-SG", label: "தமிழ் · Tamil" },
  { id: "singlish", tag: "en-SG", label: "Singlish" },
];
const CATALOGUES = import.meta.glob("./locales/*.json", { import: "default" });
const FONTS = {
  zh: () => import("@fontsource/noto-sans-sc/400.css"),
  ta: () => import("@fontsource/noto-sans-tamil/tamil-400.css"),
};
const MEMORY_KEY = "career-profiler-language";
const Language = createContext({ language: "en", choose: () => {}, t: format, catalogue: null, translate: false });

function format(template, values) {
  return values ? template.replace(/\{(\w+)\}/g, (token, key) => values[key] ?? token) : template;
}

function savedLanguage() {
  try {
    const id = localStorage.getItem(MEMORY_KEY);
    return LANGUAGES.some((item) => item.id === id) ? id : "en";
  } catch {
    return "en";
  }
}

export function LanguageProvider({ children }) {
  const [language, setLanguage] = useState(savedLanguage);
  const [catalogues, setCatalogues] = useState({});
  const [runtime, setRuntime] = useState({});
  const catalogue = catalogues[language];

  const choose = (id) => {
    setLanguage(id);
    try { localStorage.setItem(MEMORY_KEY, id); } catch { /* Choice still applies for this page. */ }
  };

  useEffect(() => {
    document.documentElement.lang = LANGUAGES.find((item) => item.id === language).tag;
    document.documentElement.dataset.language = language;
    FONTS[language]?.().catch(() => {});
    if (catalogue || !CATALOGUES[`./locales/${language}.json`]) return;
    CATALOGUES[`./locales/${language}.json`]().then((data) => {
      setCatalogues((current) => ({ ...current, [language]: data }));
    }).catch(() => {});
  }, [language, catalogue]);

  const t = (text, values) => {
    if (typeof text !== "string") return text;
    const translation = Object.hasOwn(catalogue ?? {}, text) ? catalogue[text]
      : Object.hasOwn(runtime[language] ?? {}, text) ? runtime[language][text] : text;
    return format(translation, values);
  };

  const translate = useCallback(async (texts, target) => {
    const { data } = await callApi("/api/translate", { language: target, texts });
    const received = data?.translations;
    if (!Array.isArray(received) || received.length !== texts.length) return;
    setRuntime((current) => ({
      ...current,
      [target]: { ...current[target], ...Object.fromEntries(texts.map((text, index) => [text, received[index] || text])) },
    }));
  }, []);

  return <Language.Provider value={{ language, choose, t, catalogue, translate }}>{children}</Language.Provider>;
}

export function useLanguage() {
  return useContext(Language);
}

// Translate display copy only. The original payload still drives the game and its signed matches.
export function useCareerTranslations(game, enabled) {
  const { language, catalogue, translate } = useLanguage();
  const requested = useRef(new Set());
  const { match, result, jobData } = game;

  useEffect(() => {
    if (!enabled || !catalogue || !translate) return;
    const values = new Set();
    function collect(value) {
      if (typeof value === "string") values.add(value);
      else if (Array.isArray(value)) value.forEach(collect);
    }
    for (const item of [...(match?.matches ?? []), match?.dream, result?.profile?.chosen]) {
      if (item) collect([item.name, item.category, item.reason, item.route, item.path?.label, item.path?.note]);
    }
    const story = result?.analysis;
    if (story) {
      collect([story.headline, story.summary, story.singapore_tip, story.transferable_skills]);
      story.strengths?.forEach((item) => collect([item.title, item.detail]));
      story.careers?.forEach((item) => collect(item.why));
      story.gap_plan?.forEach((item) => collect(item.how));
      story.roadmap?.forEach((item) => collect([item.step, item.action]));
    }
    collect(jobData?.message);
    jobData?.jobs?.slice(0, 8).forEach((item) => collect(item.title));
    const pending = [...values].filter((text) => text.trim() && text.length <= 600
      && !Object.hasOwn(catalogue, text) && !requested.current.has(language + "\0" + text));
    if (!pending.length) return;
    for (const text of pending) requested.current.add(language + "\0" + text);
    for (let offset = 0; offset < pending.length; offset += 10) {
      translate(pending.slice(offset, offset + 10), language);
    }
  }, [enabled, catalogue, language, match, result, jobData, translate]);
}

export function careerReason(t, item, field = "reason") {
  if (item?.evidence_option) {
    return t("One choice that contributed to this match: “{choice}”", { choice: t(item.evidence_option) });
  }
  return t(item?.[field] || "");
}

export function LanguagePicker() {
  const { language, choose, t } = useLanguage();
  return (
    <label className="language-picker">
      <span>{t("Language")}</span>
      <select aria-label={t("Language")} value={language} onChange={(event) => choose(event.target.value)}>
        {LANGUAGES.map(({ id, tag, label }) => <option key={id} value={id} lang={tag}>{label}</option>)}
      </select>
    </label>
  );
}
