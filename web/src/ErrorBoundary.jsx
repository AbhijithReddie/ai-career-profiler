import { Component } from "react";
import { clearGame } from "./game.js";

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
    return (
      <main className="page">
        <div className="hero">
          <div className="big" aria-hidden="true">😵</div>
          <h1>Oops, something went wrong</h1>
          <p>Sorry about that. Your answers were not lost forever - but this screen could not be shown.</p>
        </div>
        <div className="big-btn">
          <button type="button" className="btn primary" onClick={this.restart}>🔁 Start again</button>
        </div>
      </main>
    );
  }
}
