import { useState } from "react";
import { QuestionPicture } from "../components/ui.jsx";
import { useLanguage } from "../language.jsx";
import { artSources, previewBackground, QUIZ_ART_SIZES, revealDecodedArtwork } from "./artAssets.js";
import catalogue from "./questions.json";

const illustrations = new Map(catalogue.map((item) => [item.id, item]));
const preloaded = new Map();

export function preloadScenarioArt(id) {
  if (!illustrations.has(id) || preloaded.has(id) || typeof Image === "undefined") return;
  const { src, srcSet, sizes } = artSources("storybook", id, QUIZ_ART_SIZES);
  const image = new Image();
  image.fetchPriority = "low";
  image.sizes = sizes;
  image.srcset = srcSet;
  image.src = src;
  preloaded.set(id, image);
  if (preloaded.size > 3) preloaded.delete(preloaded.keys().next().value);
  image.decode?.().catch(() => {
    if (preloaded.get(id) === image) preloaded.delete(id);
  });
}

export default function ScenarioIllustration({ question, showCaption = false, priority = false }) {
  const { t } = useLanguage();
  const [failure, setFailure] = useState(0);
  const art = illustrations.get(question.art_id ?? question.id);

  if (!art) return <QuestionPicture question={question} />;
  const preview = previewBackground("storybook", art.id);
  if (!preview && failure >= 2) return <QuestionPicture question={question} />;
  const sources = artSources("storybook", art.id, showCaption ? "(max-width: 850px) calc(100vw - 70px), 800px" : QUIZ_ART_SIZES);

  return (
    <figure className="scenario-illustration">
      <div className={preview ? "story-art-frame has-art-preview" : "story-art-frame"} style={preview}>
        {failure < 2 ? (
          <img {...(failure ? { src: sources.src } : sources)} alt={t(art.description)}
               width={960} height={640} fetchPriority={priority ? "high" : "auto"} data-story={art.id}
               onLoad={revealDecodedArtwork} onError={() => setFailure((count) => count + 1)} />
        ) : <div className="art-preview-description" role="img" aria-label={t(art.description)} />}
      </div>
      {showCaption && <figcaption>{t(art.title)}</figcaption>}
    </figure>
  );
}
