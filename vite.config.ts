import path from "node:path";

import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  // Include the UI and the Python curriculum JSON in the same build graph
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
    // Keep the Japanese curriculum in a separate cacheable asset when the application changes
    rolldownOptions: {
      output: { codeSplitting: { groups: [{ name: "chapters-ja", test: /chapters\.ja\.json$/ }] } },
    },
  },
  server: {
    fs: { allow: [import.meta.dirname] },
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
});
