import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { App } from "@/frontend/src/app";
import { LanguageProvider } from "./LanguageButton";

import "./main.css";

const root = document.getElementById("root");

// Report a missing mount point at startup so a broken build cannot fail silently
if (!root) throw new Error("Application root was not found");

createRoot(root).render(
  <StrictMode>
    <LanguageProvider>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </LanguageProvider>
  </StrictMode>,
);
