import { expect, test } from "@playwright/test";

test("the travel claim menu matches the local models allowed by the API", async ({ page }) => {
  const config = await page.request.get("/api/v1/runtime-config");
  expect(config.ok()).toBe(true);
  const { localModels } = (await config.json()).runPolicy;
  await page.goto("/chapters/coordination-handoffs#expense");
  const select = page.getByRole("combobox", { name: "Chat model" });
  await expect(select.getByRole("option")).toHaveText(localModels);
  for (const model of localModels) {
    await select.selectOption(model);
    await expect(select).toHaveValue(model);
  }
});

test("switch languages without resetting the travel model or posting another experiment", async ({ page }) => {
  // The page evaluates its initial coordination settings once before the first language change
  const firstEvaluation = page.waitForResponse("**/experiments/coordination-evaluations");
  const posts: string[] = [];
  page.on("request", (request) => {
    if (request.method() === "POST") posts.push(new URL(request.url()).pathname);
  });
  await page.goto("/chapters/coordination-handoffs#expense");
  const select = page.getByRole("combobox", { name: "Chat model" });
  await expect(select.locator("option").nth(1)).toBeAttached();
  expect((await firstEvaluation).ok()).toBe(true);
  const [value] = await select.selectOption({ index: 1 });
  await page.getByRole("button", { name: "日本語" }).press("Enter");
  await expect(page.locator("html")).toHaveAttribute("lang", "ja");
  await expect(page.getByRole("combobox", { name: "チャットモデル" })).toHaveValue(value);
  await expect(page).toHaveURL(/coordination-handoffs#expense$/);
  await page.getByRole("button", { name: "English" }).click();
  await expect(select).toHaveValue(value);
  expect(posts).toEqual(["/api/v1/experiments/coordination-evaluations"]);
});

// Verify resume and repeat approval with a stable ID without calling a model
test("resume a local claim and retry a lost confirmation", async ({ page }) => {
  const decisions: unknown[] = [];
  const run = {
    id: "test-run",
    status: "running",
    amount: 9000,
    retrievalMs: 42,
    request: { caseId: "rail", model: "qwen2.5:3b", currentOnly: true, topK: 2 },
    question: "Can I claim a rail ticket costing JPY 9000?",
    evidence: [{ source: "rail-current", text: "The inclusive limit is JPY 9000.", current: true, similarity: 0.91 }],
    observations: [] as object[],
  };
  const order = ["no_context", "single", "analyst", "drafter", "reviewer", "final"];
  await page.route("**/api/v1/expenses**", async (route) => {
    const request = route.request();
    const path = new URL(request.url()).pathname;
    if (path.endsWith("/expenses")) expect(request.postDataJSON()).toEqual(run.request);
    else if (path.endsWith("/decision")) {
      expect(path).toBe("/api/v1/expenses/test-run/decision");
      decisions.push(request.postDataJSON());
      run.status = "submitted";
    } else if (request.method() === "POST") {
      const step = run.observations.length;
      expect(path).toBe(`/api/v1/expenses/test-run/steps/${step}`);
      run.observations.push({
        stage: order[step],
        proposal: { action: "submit", limit: 9000, source: "rail-current", reason: "At the limit." },
        latencyMs: 15,
        inputTokens: 10,
        outputTokens: 5,
        correct: true,
        supported: step > 0,
      });
      if (run.observations.length === 6) run.status = "awaiting_approval";
    } else expect(path).toBe("/api/v1/expenses/test-run");
    await route.fulfill({ json: run });
  });
  await page.goto("/");
  await page.getByRole("link", { name: "Try the local travel claim experiment" }).click();
  const panel = page.getByRole("region", { name: "Should this travel claim go through?" });
  const click = (name: string) => panel.getByRole("button", { name, exact: true }).click();
  await click("Search policies");
  await click("Run next call");
  await expect(panel.locator("details")).toHaveCount(1);
  await page.reload();
  await click("Load saved run");
  await click("Run remaining calls");
  await expect(panel.getByText(/Four roles · 60 ms · 60 tokens/)).toBeVisible();
  expect(decisions).toHaveLength(0);
  await panel.getByLabel("Simulate a lost response after approval").check();
  await click("Approve mock claim");
  await click("Retry approval");
  await expect(panel.getByRole("status")).toContainText("Mock claim saved once");
  expect(decisions).toEqual([{ approve: true }, { approve: true }]);
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
});

test("Ollama errors leave the fixed comparison available", async ({ page }) => {
  await page.route("**/api/v1/expenses", (route) =>
    route.fulfill({ status: 502, json: { detail: "Ollama could not complete this step." } }),
  );
  await page.goto("/chapters/coordination-handoffs#expense");
  await page.getByRole("button", { name: "Search policies" }).click();
  await expect(page.getByRole("alert")).toHaveText("Ollama could not complete this step.");
  await expect(page.getByRole("button", { name: "Compare fixed cases" })).toBeEnabled();
});
