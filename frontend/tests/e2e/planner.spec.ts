import { test, expect } from "@playwright/test";

for (const funded of [false, true]) {
  test(
    funded ? "fully funded plan" : "loan plan and private report",
    async ({ page }) => {
      const errors: string[] = [];
      page.on("pageerror", (e) => errors.push(e.message));
      await page.goto("/planner");
      const field = (name: string) => page.locator('[name="' + name + '"]');
      const next = () => page.locator("form button[type=submit]").click();
      const title = (text: string) =>
        expect(page.locator("form h2")).toContainText(text);
      await page
        .getByRole("combobox", { name: "University" })
        .selectOption({ label: "Massachusetts Institute of Technology" });
      await page
        .getByRole("combobox", { name: "Course" })
        .selectOption({ index: 1 });
      await next();
      await title("Costs");
      await field("exchange_rate").fill("84");
      await field("monthly_living_cost").fill("1200");
      await next();
      await expect(page.locator("form").getByRole("alert")).toContainText(
        "annual tuition",
      );
      await field("annual_tuition").fill("18000");
      await next();
      await title("Funding");
      await field("savings").fill(funded ? "20000000" : "1000000");
      await next();
      if (!funded) {
        await title("Loans");
        await field("annual_interest_rate").fill("10.5");
        await field("moratorium_months").fill("12");
        await next();
        await title("Repayment");
        await next();
      }
      await title("ROI");
      await field("income").fill("250000");
      await field("expenses").fill("80000");
      await next();
      await title("Scenarios");
      await expect(page.locator("form")).toContainText("expected");
      await next();
      await title("Report");
      const download = page.waitForEvent("download");
      await page.getByText("Download PDF report").click();
      expect(await (await download).failure()).toBeNull();
      await page.getByText("Delete report and plan").click();
      await title("Scenarios");
      expect(errors).toEqual([]);
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBeTruthy();
    },
  );
}
