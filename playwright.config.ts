import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  // 画面幅に依存する崩れを検出するため、同じ操作をdesktopとmobileの両方で検証する
  testDir: "./tests/e2e",
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 2 : 0,
  reporter: "list",
  use: {
    baseURL: "http://127.0.0.1:3000",
    trace: "on-first-retry",
  },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    { name: "mobile", use: { ...devices["iPhone 14"], browserName: "chromium" } },
  ],
  webServer: {
    // 開発proxyではなくFastAPIのstatic配信とsecurity headerを含む本番経路を検証する
    command: "npm run test:e2e:serve",
    url: "http://127.0.0.1:3000",
    reuseExistingServer: false,
    env: {
      ...process.env,
      APP_DATABASE_PATH: "test-results/e2e-app.db",
      OPENAI_API_KEY: "",
    },
  },
});
