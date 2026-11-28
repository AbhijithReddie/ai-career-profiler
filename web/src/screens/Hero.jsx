import { useLanguage } from "../language.jsx";
import { CareerScene } from "../components/Journey.jsx";
import { HERO_ART_SIZES } from "../stories/artAssets.js";

export default function Hero({ onPlay }) {
  const { t } = useLanguage();
  return (
    <section className="booth-hero" aria-labelledby="booth-title">
      <div className="booth-hero-copy">
      <div className="booth-art" aria-hidden="true">
        <span className="booth-orbit booth-orbit-wide" />
        <span className="booth-orbit booth-orbit-tall" />
        <span className="booth-star booth-star-left">✦</span>
        <span className="booth-star booth-star-right">✧</span>
        <span className="booth-star booth-star-small">✦</span>
        <span className="booth-compass"><i /></span>
        <span className="booth-planet" />
      </div>
      <h1 id="booth-title">AI Career Profiler</h1>
      <button type="button" className="booth-button" onClick={onPlay}>
        <span aria-hidden="true">▶</span> {t("Play")}
      </button>
      </div>
      <CareerScene scene="crossroads" priority sizes={HERO_ART_SIZES} />
    </section>
  );
}
