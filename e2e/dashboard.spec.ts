import { expect, test } from "@playwright/test";

test("navigates reports, languages, news and portfolio currencies", async ({
  page,
}) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Операции инсайдеров", level: 1 }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "NVDA", exact: true }),
  ).toBeVisible();
  await expect(page.getByLabel("Поиск компаний")).toBeVisible();
  await page.getByRole("button", { name: "Открепить MU" }).click();
  await expect(
    page.getByRole("button", { name: "MU", exact: true }),
  ).toHaveCount(0);
  await page.reload();
  await expect(
    page.getByRole("button", { name: "MU", exact: true }),
  ).toHaveCount(0);

  await page.getByRole("button", { name: "Отчёты" }).click();
  await expect(
    page.getByRole("heading", { name: "Финансовые отчёты" }),
  ).toBeVisible();
  await expect(page.getByText("Прогнозы банков и аналитиков")).toBeVisible();
  await expect(
    page.getByText("Выручка", { exact: true }).first(),
  ).toBeVisible();

  await page.getByRole("button", { name: "eng" }).click();
  await page.getByRole("button", { name: "News" }).click();
  await expect(
    page.getByRole("heading", { name: "Market news" }),
  ).toBeVisible();
  await expect(
    page
      .locator(
        '[aria-label="positive"],[aria-label="negative"],[aria-label="neutral"]',
      )
      .first(),
  ).toBeVisible();

  await page.getByRole("button", { name: "Portfolio" }).click();
  await expect(
    page.getByRole("heading", { name: "Portfolio", exact: true, level: 1 }),
  ).toBeVisible();
  await page.getByLabel("Display currency").selectOption("KZT");
  await expect(page.getByRole("cell", { name: /NBIS/ })).toBeVisible();
  await expect(page.getByText("RUB", { exact: true })).toHaveCount(0);

  await page.goto("/intelligence/opportunities");
  await expect(
    page.getByRole("heading", { name: "Лента возможностей" }),
  ).toBeVisible();
  await expect(page.getByText("Минимальный score")).toBeVisible();
});
