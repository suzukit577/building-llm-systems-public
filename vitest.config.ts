import { defineConfig } from "vitest/config";

export default defineConfig({
  // Applicationとtestで同じ絶対importを解決し、環境差による偽の成功を防ぐ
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
