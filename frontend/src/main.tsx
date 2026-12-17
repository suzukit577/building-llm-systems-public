import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";

import { App } from "@/frontend/src/app";

import "./main.css";

const root = document.getElementById("root");

// 欠落したmount pointを黙って無視せず、壊れた配布物を起動時に検出する
if (!root) throw new Error("Application root was not found");

createRoot(root).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
);
