import { test, expect } from "@playwright/test";

test.describe("Landing Page", () => {
  test("loads successfully", async ({ page }) => {
    await page.goto("/");
    await expect(page).toHaveTitle(/EduFinance AI/);
  });

  test("displays hero section", async ({ page }) => {
    await page.goto("/");
    await expect(page.locator("h1")).toContainText("Education Finances");
  });

  test("has navigation links", async ({ page }) => {
    await page.goto("/");
    await expect(page.locator('main a[href="/planner"]').first()).toBeVisible();
    await expect(page.locator('main a[href="/calculators/education-cost"]').first()).toBeVisible();
  });
});

test.describe("University Directory", () => {
  test("loads university list", async ({ page }) => {
    await page.goto("/universities");
    await expect(page.locator("h1")).toContainText("University Directory");
    await expect(page.locator('[data-testid="university-card"]').first()).toBeVisible({ timeout: 10000 });
  });

  test("search filters universities", async ({ page }) => {
    await page.goto("/universities");
    await page.fill('input[placeholder*="Search"]', "MIT");
    await page.click('button[type="submit"]');
    await expect(page.locator('article').first()).toContainText(/MIT|Massachusetts/);
  });
});

test.describe("Education Cost Calculator", () => {
  test("loads calculator page", async ({ page }) => {
    await page.goto("/calculators/education-cost");
    await expect(page.locator("h1")).toContainText("Education Cost Calculator");
  });

  test("shows course dropdown", async ({ page }) => {
    await page.goto("/calculators/education-cost");
    await expect(page.locator('select[id="course_id"]')).toBeVisible();
  });
});

test.describe("Loan EMI Calculator", () => {
  test("loads EMI calculator", async ({ page }) => {
    await page.goto("/calculators/education-loan-emi");
    await expect(page.locator("h1")).toContainText("Education Loan EMI Calculator");
  });

  test("calculates EMI", async ({ page }) => {
    await page.goto("/calculators/education-loan-emi");
    await page.fill('input[id="principal"]', "4000000");
    await page.fill('input[id="annual_interest_rate"]', "10");
    await page.fill('input[id="tenure_months"]', "120");
    await page.click('button[type="submit"]');
    await expect(page.getByText("Monthly EMI",{exact:true})).toBeVisible({ timeout: 10000 });
  });
});

test.describe("Funding Gap Calculator", () => {
  test("loads funding gap calculator", async ({ page }) => {
    await page.goto("/calculators/funding-gap");
    await expect(page.locator("h1")).toContainText("Funding Gap Calculator");
  });
});

test.describe("Loan Comparison", () => {
  test("loads loan comparison page", async ({ page }) => {
    await page.goto("/loans");
    await expect(page.locator("h1")).toContainText("Education Loan Comparison");
  });

  test("displays loan products", async ({ page }) => {
    await page.goto("/loans");
    await expect(page.locator("table tbody tr").first()).toBeVisible({ timeout: 10000 });
  });
});
test("calculator carries a USD cost into the planner", async ({ page }) => {
  await page.goto("/calculators/education-cost");
  await page.locator("#course_id").selectOption({index:1});
  await page.locator('[name="annual_tuition"]').fill("22500");
  await page.locator('[name="monthly_living_cost"]').fill("1100");
  await page.locator("#display_currency").selectOption("USD");
  await page.locator("form button[type=submit]").click();
  await page.getByText("Continue to Funding Analysis").click();
  await expect(page.locator("form h2")).toContainText("Funding");
  await expect(page.locator("form")).toContainText("Total cost $");
});

test("funding gap to filtered loan detail",async ({page})=>{
  await page.goto("/calculators/funding-gap");
  await page.locator("form button[type=submit]").click();
  await page.getByText("Compare loan options",{exact:true}).click();
  await expect(page.locator('input[type=number]')).toHaveValue("3300000.0000");
  await page.locator('a[href^="/loans/"]').first().click();
  await expect(page.locator("main")).toContainText("Processing fee");
});

test("university detail carries selected program into planner",async ({page})=>{
  await page.goto("/universities/mit");
  await page.getByText("Plan with this program").first().click();
  await expect(page.locator("form select").nth(1)).not.toHaveValue("");
  await page.locator("form button[type=submit]").click();
  await expect(page.locator("form h2")).toContainText("Costs");
});

test("information pages render without horizontal overflow",async ({page})=>{
  for(const route of ["/","/guides","/terms","/privacy","/disclaimer","/loans","/universities","/calculators/education-cost"]){
    await page.goto(route);
    await expect(page.locator("h1").first()).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),route).toBeTruthy();
  }
});
