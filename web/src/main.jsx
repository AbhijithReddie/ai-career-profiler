import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "@fontsource/dm-sans/latin-400.css";
import "@fontsource/dm-sans/latin-600.css";
import "@fontsource/dm-sans/latin-700.css";
import "@fontsource/source-serif-4/latin-600.css";
import "@fontsource/source-serif-4/latin-700.css";
import App from "./App.jsx";
import ErrorBoundary from "./ErrorBoundary.jsx";
import { LanguageProvider } from "./language.jsx";
import "./styles.css";
import "./journey.css";
import "./stories/illustration.css";
import "./booth.css";
import "./paths.css";
import "./coach.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <LanguageProvider>
      <ErrorBoundary>
        <App />
      </ErrorBoundary>
    </LanguageProvider>
  </StrictMode>,
);
