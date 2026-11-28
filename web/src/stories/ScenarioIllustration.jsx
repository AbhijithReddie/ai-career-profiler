import { useState } from "react";
import { QuestionPicture } from "../components/ui.jsx";
import { useLanguage } from "../language.jsx";
import catalogue from "./questions.json";

const illustrations = new Map(catalogue.map((item) => [item.id, item]));

export default function ScenarioIllustration({ question, showCaption = false }) {
  const { t } = useLanguage();
  const [failed, setFailed] = useState(false);
  const art = illustrations.get(question.art_id ?? question.id);

  if (!art || failed) return <QuestionPicture question={question} />;

  return (
    <figure className="scenario-illustration">
      <img src={`/art/storybook/${art.id}.webp`} alt={t(art.description)}
           width={960} height={640} decoding="async" data-story={art.id}
           onError={() => setFailed(true)} />
      {showCaption && <figcaption>{t(art.title)}</figcaption>}
    </figure>
  );
}
