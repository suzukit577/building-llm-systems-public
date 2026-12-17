import { expect, test } from "@playwright/test";

// 読み順の簡素化がdesktopとmobileの実画面で維持されることを確認する
test("home states the purpose and exposes eight chapters", async ({ page }) => {
  const response = await page.goto("/");
  await expect(page.getByRole("heading", { level: 1, name: "Building LLM Systems" })).toBeVisible();
  await expect(page.getByText("モデルに任せてはいけない責任", { exact: false })).toBeVisible();
  await expect(page.getByRole("link", { name: "技術ガイドを読む" })).toHaveAttribute("href", "/handbook");
  await expect(page.locator(".chapter-card")).toHaveCount(8);
  await expect(page.getByRole("link", { exact: true, name: "概要" })).toHaveAttribute("aria-current", "page");
  expect(response?.headers()["x-content-type-options"]).toBe("nosniff");
  expect(response?.headers()["x-frame-options"]).toBe("DENY");

  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(1);
});

test("chapter keeps the main explanation short and reveals detail on demand", async ({ page }) => {
  await page.goto("/chapters/contracts-evaluation");
  await expect(page.getByRole("heading", { level: 1, name: "契約と評価" })).toBeVisible();
  await expect(page.getByText("この章で扱う設計問題")).toBeVisible();
  await expect(page.getByText("前章から何が変わるか")).toHaveCount(0);
  const primaryNav = page.getByRole("navigation", { name: "主要ナビゲーション" });
  await expect(primaryNav.getByRole("link", { exact: true, name: "技術ガイド" })).toHaveAttribute(
    "aria-current",
    "page",
  );

  const theoryDetails = page.getByText("前提・数式・用語を詳しく読む");
  await expect(theoryDetails).toBeVisible();
  await expect(page.getByRole("heading", { name: "前提、不変条件、形式化、適用限界" })).not.toBeVisible();
  await theoryDetails.click();
  await expect(page.locator(".tex-equation .katex")).toHaveCount(3);
  await expect(page.getByRole("heading", { name: "用語と実装上の意味" })).toBeVisible();

  await page.getByText("RESTリクエストとレスポンスを確認").click();
  const exchange = page.locator(".backend-exchange");
  await expect(exchange.getByText("POST /api/v1/experiments/contract-evaluations")).toBeVisible();
  await expect(exchange.locator("pre")).toHaveCount(2);

  const workbench = page.locator(".evaluation-workbench");
  await workbench.getByLabel("比較する候補案").selectOption("evidence-gated");
  await workbench.getByRole("button", { name: "固定ケースで比較" }).click();
  await expect(workbench.locator(".lab-case-table tbody tr")).toHaveCount(6);
  await expect(workbench.getByText("採用条件を満たす")).toBeVisible();

  const responseFormat = page.getByRole("group", { name: "応答形式" });
  await expect(responseFormat.getByRole("radio", { name: "Text（Schemaなし）" })).toBeChecked();
  await responseFormat.getByRole("radio", { name: "JSON Schema" }).check();
  await expect(responseFormat.getByRole("radio", { name: "JSON Schema" })).toBeChecked();

  await page.getByText("実装演習を開く").click();
  const exercise = page.locator(".implementation-exercise");
  await expect(exercise.getByRole("heading", { name: "検査結果へ機械可読な理由コードを導入する" })).toBeVisible();
  await expect(page.getByText("次章への引き継ぎ")).toHaveCount(0);
  await expect(page.getByText("次章の問い")).toHaveCount(0);

  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(1);
  const run = page.getByRole("button", { name: "3回実行" });
  await expect(run).toBeVisible();
  await expect(run).toHaveAccessibleDescription(/OpenAI API.*3回.*利用料.*SQLite.*個人情報や機密情報/);
  await expect(workbench.getByRole("button", { name: "固定ケースで比較" })).not.toHaveAccessibleDescription(/利用料/);
});

test("chapter explanation survives independent experiment API failures", async ({ page }) => {
  await page.route("**/api/v1/runs*", (route) => route.abort());
  await page.route("**/api/v1/runtime-config", (route) => route.abort());
  await page.route("**/api/v1/labs/**", (route) => route.abort());

  await page.goto("/chapters/contracts-evaluation");

  await expect(page.getByRole("heading", { level: 1, name: "契約と評価" })).toBeVisible();
  await expect(page.getByText("この章で扱う設計問題")).toBeVisible();
  await expect(page.getByRole("alert")).toHaveCount(2);
});

test("handbook is an index rather than a second copy of every chapter", async ({ page }) => {
  await page.goto("/handbook");
  await expect(
    page.getByRole("heading", { level: 1, name: "モデルに任せない責任を、8つの設計問題から考える" }),
  ).toBeVisible();
  await expect(page.locator(".chapter-card")).toHaveCount(8);
  await expect(page.locator(".handbook-chapter")).toHaveCount(0);
  await expect(page.getByRole("link", { exact: true, name: "技術ガイド" })).toHaveAttribute("aria-current", "page");
  await page.locator(".chapter-card .text-link").first().click();
  await expect(page).toHaveURL(/\/chapters\/probability-sampling-uncertainty$/);
});

test("mobile chapter keeps expanded detail within the viewport", async ({ page }, testInfo) => {
  test.skip(testInfo.project.name !== "mobile", "Mobile-specific viewport check");
  await page.goto("/chapters/retrieval-evidence");
  await page.getByText("前提・数式・用語を詳しく読む").click();
  await page.getByText("試行単位、判断規則、解釈上の限界を確認する").click();
  await page.getByText("実装演習を開く").click();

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
