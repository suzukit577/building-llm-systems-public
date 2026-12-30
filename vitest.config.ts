import { defineConfig } from "vitest/config";

export default defineConfig({
  // Resolve absolute imports consistently in the application and tests
  test: {
    environment: "node",
    include: ["tests/**/*.test.{ts,mjs}"],
    coverage: {
      reporter: ["text", "html"],
    },
  },
  resolve: {
    alias: {
      "@": import.meta.dirname,
    },
  },
});
