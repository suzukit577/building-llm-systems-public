import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  // Repeat each interaction on desktop and mobile to catch width-dependent failures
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
    // Exercise FastAPI static serving and security headers through the production path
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
