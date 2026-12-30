import { Route, Routes } from "react-router-dom";

import { AppHeader } from "@/components/app-header";
import { ChapterPage } from "@/frontend/src/pages/chapter-page";
import { HandbookPage } from "@/frontend/src/pages/handbook-page";
import { HomePage } from "@/frontend/src/pages/home-page";
import { NotFoundPage } from "@/frontend/src/pages/not-found-page";

// Keep the shell outside the routes to preserve navigation state across page changes
export function App() {
  return (
    <>
      <AppHeader />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/chapters/:slug" element={<ChapterPage />} />
        <Route path="/handbook" element={<HandbookPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </>
  );
}
