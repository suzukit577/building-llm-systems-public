import { expect, test } from "@playwright/test";

// Check reading order in both desktop and mobile browsers
test("home states the purpose and exposes eight chapters", async ({ page }) => {
  const response = await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("lang", "en");
  await expect(page.getByRole("heading", { level: 1, name: "Building LLM Systems" })).toBeVisible();
  await expect(
    page.getByText("Which decisions should your application keep under its control?", { exact: false }),
  ).toBeVisible();
  await expect(page.getByRole("link", { name: "Read the handbook" })).toHaveAttribute("href", "/handbook");
  await expect(page.locator(".chapter-card")).toHaveCount(8);
  await expect(page.getByRole("link", { exact: true, name: "Overview" })).toHaveAttribute("aria-current", "page");
  expect(response?.headers()["x-content-type-options"]).toBe("nosniff");
  expect(response?.headers()["x-frame-options"]).toBe("DENY");

  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(1);
});

test("chapter keeps the main explanation short and reveals detail on demand", async ({ page }) => {
  await page.goto("/chapters/contracts-evaluation");
  await expect(page.getByRole("heading", { level: 1, name: "Contracts and evaluation" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "The design problem", exact: true })).toBeVisible();
  await expect(page.getByText("What changed since the previous chapter")).toHaveCount(0);
  const primaryNav = page.getByRole("navigation", { name: "Primary" });
  await expect(primaryNav.getByRole("link", { exact: true, name: "Handbook" })).toHaveAttribute("aria-current", "page");

  const theoryDetails = page.getByText("Assumptions, equations and terminology");
  await expect(theoryDetails).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Assumptions, invariants, formalization and limits" }),
  ).not.toBeVisible();
  await theoryDetails.click();
  await expect(page.locator(".tex-equation .katex")).toHaveCount(3);
  await expect(page.getByRole("heading", { name: "What the terms mean in code" })).toBeVisible();

  await page.getByText("Inspect the REST request and response").click();
  const exchange = page.locator(".backend-exchange");
  await expect(exchange.getByText("POST /api/v1/experiments/contract-evaluations")).toBeVisible();
  await expect(exchange.locator("pre")).toHaveCount(2);

  const workbench = page.locator(".evaluation-workbench");
  const candidate = workbench.getByRole("combobox", { name: "Candidate", exact: true });
  await candidate.selectOption({ label: "Check evidence" });
  await expect(candidate).toHaveValue("evidence-gated");
  await workbench.getByRole("button", { name: "Compare fixed cases" }).click();
  await expect(workbench.locator(".lab-case-table tbody tr")).toHaveCount(6);
  await expect(workbench.getByText("Meets adoption criteria")).toBeVisible();

  const responseFormat = page.getByRole("group", { name: "Response format" });
  await expect(responseFormat.getByRole("radio", { name: "Text (no schema)" })).toBeChecked();
  await responseFormat.getByRole("radio", { name: "JSON Schema" }).check();
  await expect(responseFormat.getByRole("radio", { name: "JSON Schema" })).toBeChecked();

  await page.getByText("Implementation exercise", { exact: true }).click();
  const exercise = page.locator(".implementation-exercise");
  await expect(
    exercise.getByRole("heading", { name: "Add machine-readable reason codes to check results" }),
  ).toBeVisible();
  await expect(page.getByText("Handoff to the next chapter")).toHaveCount(0);
  await expect(page.getByText("Next chapter’s question")).toHaveCount(0);

  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(1);
  const run = page.getByRole("button", { name: "Run 3 times" });
  await expect(run).toBeVisible();
  await expect(run).toHaveAccessibleDescription(
    /input and developer instructions.*OpenAI API.*3 calls.*API charges.*SQLite.*fictional examples.*personal or confidential information/,
  );
  await expect(workbench.getByRole("button", { name: "Compare fixed cases" })).not.toHaveAccessibleDescription(
    /API charges/,
  );
  await page.getByRole("spinbutton", { name: "Repetitions" }).fill("1");
  await expect(page.getByRole("button", { name: "Run once" })).toHaveAccessibleDescription(
    /OpenAI API.*1 call\. API charges/,
  );
  await page.getByRole("combobox", { name: "Model", exact: true }).selectOption("qwen2.5:3b");
  const once = page.getByRole("button", { name: "Run once" });
  await expect(once).toBeEnabled();
  await expect(once).toHaveAccessibleDescription(/Ollama on this computer.*1 call/);
  await expect(once).not.toHaveAccessibleDescription(/OpenAI API|API charges/);
  await expect(page.locator(".execution-path")).toContainText("Local chat API");
  await page.getByRole("combobox", { name: "Model", exact: true }).selectOption("gpt-6-luna");
  await expect(once).toBeDisabled();
});

test("chapter explanation survives independent experiment API failures", async ({ page }) => {
  await page.route("**/api/v1/runs*", (route) => route.abort());
  await page.route("**/api/v1/runtime-config", (route) => route.abort());
  await page.route("**/api/v1/labs/**", (route) => route.abort());

  await page.goto("/chapters/contracts-evaluation");

  await expect(page.getByRole("heading", { level: 1, name: "Contracts and evaluation" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "The design problem", exact: true })).toBeVisible();
  await expect(page.getByRole("alert")).toHaveCount(2);
});

test("handbook is an index rather than a second copy of every chapter", async ({ page }) => {
  await page.goto("/handbook");
  await expect(
    page.getByRole("heading", { level: 1, name: "Eight design questions about what the application must control" }),
  ).toBeVisible();
  await expect(page.locator(".chapter-card")).toHaveCount(8);
  await expect(page.locator(".handbook-chapter")).toHaveCount(0);
  await expect(page.getByRole("link", { exact: true, name: "Handbook" })).toHaveAttribute("aria-current", "page");
  await page.locator(".chapter-card .text-link").first().click();
  await expect(page).toHaveURL(/\/chapters\/probability-sampling-uncertainty$/);
});

test("context controls and model runs fit narrow columns", async ({ page, isMobile }) => {
  await page.setViewportSize({ width: isMobile ? 320 : 860, height: 844 });
  await page.goto("/chapters/context-memory-state");
  await page.getByRole("button", { name: "Summary with constraints" }).click();
  await expect(page.locator(".context-record")).toHaveCount(1);
  await expect(page.locator(".audit-good")).toHaveText("All required constraints are present.");
  await expect(page.locator(".experiment-runner")).toBeVisible();
  const overflow = await page
    .locator("html, .context-policies button, .experiment-runner")
    .evaluateAll((elements) => Math.max(...elements.map((element) => element.scrollWidth - element.clientWidth)));
  expect(overflow).toBeLessThanOrEqual(1);
});

test("retrieval distinguishes draft documents from obsolete ones", async ({ page }) => {
  await page.goto("/chapters/retrieval-evidence");
  await page.getByRole("slider", { name: /Top-k/ }).press("End");
  const results = page.locator(".evidence-list article");
  await expect(results).toHaveCount(4);
  await expect(results.first()).toContainText("2024.04 · obsolete");
  await expect(results.last().locator("p")).toHaveText("draft");
  await page.getByRole("checkbox", { name: "Use approved documents only" }).check();
  await expect(results).toHaveCount(2);
  await expect(results.filter({ hasText: "approved" })).toHaveCount(2);
});

test("mobile chapter keeps expanded detail within the viewport", async ({ page }, testInfo) => {
  test.skip(testInfo.project.name !== "mobile", "Mobile-specific viewport check");
  await page.goto("/chapters/retrieval-evidence");
  await page.getByText("Assumptions, equations and terminology").click();
  await page.getByText("Units of analysis, decision rules and limits").click();
  await page.getByText("Implementation exercise", { exact: true }).click();

  const layout = await page.evaluate(() => {
    const columns = (selector: string) => {
      const node = document.querySelector<HTMLElement>(selector);
      return node ? getComputedStyle(node).gridTemplateColumns.split(" ").length : 0;
    };
    return {
      perspectives: columns(".philosophical-perspectives"),
      analysis: columns(".analytical-frame-grid"),
      concepts: columns(".concept-grid"),
      interpretation: columns(".method-interpretation"),
      exercise: columns(".implementation-exercise-grid"),
      overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    };
  });

  expect(layout.perspectives).toBe(1);
  expect(layout.analysis).toBe(1);
  expect(layout.concepts).toBe(1);
  expect(layout.interpretation).toBe(1);
  expect(layout.exercise).toBe(1);
  expect(layout.overflow).toBeLessThanOrEqual(1);
});

test("mobile handbook stacks its guide structure", async ({ page }, testInfo) => {
  test.skip(testInfo.project.name !== "mobile", "Mobile-specific guide check");
  await page.goto("/handbook");
  await expect(page.locator(".chapter-card")).toHaveCount(8);

  const layout = await page.evaluate(() => {
    const method = document.querySelector<HTMLElement>(".handbook-index-method-grid");
    const chapters = document.querySelector<HTMLElement>(".chapter-grid");
    return {
      methodColumns: method ? getComputedStyle(method).gridTemplateColumns.split(" ").length : 0,
      chapterColumns: chapters ? getComputedStyle(chapters).gridTemplateColumns.split(" ").length : 0,
      overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    };
  });

  expect(layout.methodColumns).toBe(1);
  expect(layout.chapterColumns).toBe(1);
  expect(layout.overflow).toBeLessThanOrEqual(1);
});
