import { useLanguage } from "../language.jsx";
import { CareerScene } from "../components/Journey.jsx";
import { HERO_ART_SIZES } from "../stories/artAssets.js";

export default function Hero({ onPlay }) {
  const { t } = useLanguage();
  return (
    <main className="booth-hero" aria-labelledby="booth-title">
      <div className="booth-hero-copy">
        <h1 id="booth-title">
          <span>{t("Find what fits.")}</span>{" "}
          <span>{t("See where it leads.")}</span>
        </h1>
        <p>{t("Play the quiz. Get your career roadmap.")}</p>
        <button type="button" className="booth-button" onClick={onPlay}>
          <span aria-hidden="true">▶</span> {t("Play")}
        </button>
      </div>
      <CareerScene scene="crossroads" priority sizes={HERO_ART_SIZES} />
    </main>
  );
}
