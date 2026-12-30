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
    await expect(page.locator('a[href="/planner"]')).toBeVisible();
    await expect(page.locator('a[href="/calculators/education-cost"]')).toBeVisible();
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
    await expect(page.locator('[data-testid="university-card"]')).toContainText(/MIT|Massachusetts/);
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
    await expect(page.locator("text=Monthly EMI")).toBeVisible({ timeout: 10000 });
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