import { useEffect, useRef, useState } from "react";
import { useLanguage } from "../language.jsx";
import ScenarioIllustration from "./ScenarioIllustration.jsx";
import questions from "./questions.json";

const GALLERY_HASHES = ["#illustration-gallery", "#motion-gallery"];
const shouldOpen = () => GALLERY_HASHES.includes(window.location.hash);

export default function IllustrationGallery() {
  const { t } = useLanguage();
  const gallery = useRef(null);
  const [open, setOpen] = useState(shouldOpen);
  const [index, setIndex] = useState(() => {
    const selected = new URLSearchParams(window.location.search).get("scene");
    return Math.max(0, questions.findIndex(({ id }) => id === selected));
  });
  const question = questions[index];

  useEffect(() => {
    if (shouldOpen()) gallery.current?.scrollIntoView();
  }, []);

  return (
    <details id="illustration-gallery" className="illustration-gallery" ref={gallery} open={open}
             onToggle={(event) => setOpen(event.currentTarget.open)}>
      <summary>{t("Explore Sago’s illustrated stories")}</summary>
      {open && (
        <div className="gallery-body">
          <label>
            <span>{t("Choose a scenario")}</span>
            <select value={index} onChange={(event) => setIndex(Number(event.target.value))}>
              {questions.map(({ id, text }, position) => (
                <option key={id} value={position}>{t(text)}</option>
              ))}
            </select>
          </label>
          <ScenarioIllustration key={question.id} question={question} showCaption />
        </div>
      )}
    </details>
  );
}
