import { Component } from "react";
import { clearGame } from "./game.js";
import { JourneyBrand } from "./components/Journey.jsx";
import { useLanguage } from "./language.jsx";

function CrashScreen({ onRestart }) {
  const { t } = useLanguage();
  return (
    <main className="page">
      <JourneyBrand />
      <div className="hero">
        <h1>{t("Oops, something went wrong")}</h1>
        <p>{t("We couldn’t show this screen. Try starting the game again.")}</p>
      </div>
      <div className="big-btn">
        <button type="button" className="btn primary" onClick={onRestart}>{t("🔁 Start again")}</button>
      </div>
    </main>
  );
}

// If any screen crashes, show a friendly way back instead of a blank page.
export default class ErrorBoundary extends Component {
  state = { crashed: false };

  static getDerivedStateFromError() {
    return { crashed: true };
  }

  componentDidCatch(error) {
    console.error("The app crashed:", error);
  }

  restart = () => {
    clearGame();
    window.location.reload();
  };

  render() {
    if (!this.state.crashed) return this.props.children;
    return <CrashScreen onRestart={this.restart} />;
  }
}
