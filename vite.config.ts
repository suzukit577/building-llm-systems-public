import path from "node:path";

import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  // UI sourceとPython package内の共有教材JSONを同じbuild graphへ含める
  root: "frontend",
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(import.meta.dirname),
    },
  },
  build: {
    outDir: "../dist",
    emptyOutDir: true,
  },
  server: {
    fs: { allow: [import.meta.dirname] },
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
});
