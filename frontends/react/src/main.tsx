import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import { LangProvider } from "./i18n";
import { ConsentProvider } from "./hooks/useConsent";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <ConsentProvider>
      <LangProvider>
        <App />
      </LangProvider>
    </ConsentProvider>
  </React.StrictMode>
);
