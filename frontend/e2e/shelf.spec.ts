import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test("searching, shelving and removing a book updates suggestions", async ({ page }) => {
  await page.goto("/en");
  await page.getByRole("combobox").fill("animal farm");
  await page.getByRole("option", { name: /Orwell/ }).click();

  await expect(page).toHaveURL(/shelf=/);
  await expect(page.getByRole("heading", { name: "Your next books" })).toBeVisible();
  await expect(page.getByRole("heading", { name: /^1984/ })).toBeVisible();

  await page.reload();
  await page.getByRole("button", { name: /^Remove from shelf: Animal Farm/ }).click();
  await expect(page.getByText("Your shelf is empty.")).toBeVisible();
});

test("a book page lists similar books and starts a shelf", async ({ page }) => {
  await page.goto("/en");
  const card = page.getByRole("article").first();
  const title = await card.getByRole("heading").innerText();
  await card.getByRole("link").click();
  await expect(page.getByRole("heading", { level: 1, name: title })).toBeVisible();
  await expect(page.getByRole("article")).not.toHaveCount(0);
  await page.getByRole("link", { name: "Start a shelf with this book" }).click();
  await expect(
    page.getByRole("button", { name: `Remove from shelf: ${title}` }),
  ).toBeVisible();
});

test("the browser language decides the first page", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveURL(/\/en$/);
  await page.getByRole("link", { name: "Türkçe" }).click();
  await expect(page.locator("html")).toHaveAttribute("lang", "tr");
});

test("an unknown book explains itself", async ({ page }) => {
  await page.goto("/en/books/none");
  await expect(page.getByText("This book is not in the catalog.")).toBeVisible();
});

test("an API failure offers a retry", async ({ page }) => {
  await page.route("**/api/v1/books/popular*", (route) => route.fulfill({ status: 502 }));
  await page.goto("/en");
  await expect(page.getByText("Books could not be loaded.")).toBeVisible();
  await page.unroute("**/api/v1/books/popular*");
  await page.getByRole("button", { name: "Try again" }).click();
  await expect(page.getByRole("article").first()).toBeVisible();
});

for (const colorScheme of ["light", "dark"] as const) {
  test(`the ${colorScheme} page has no accessibility violations`, async ({ page }) => {
    await page.emulateMedia({ colorScheme, reducedMotion: "reduce" });
    await page.goto("/en");
    await page
      .getByRole("button", { name: /^Add to shelf/ })
      .first()
      .click();
    await expect(page.getByRole("button", { name: /^Remove from shelf/ })).toBeVisible();
    await expect(page.getByRole("article").first()).toBeVisible();
    const { violations } = await new AxeBuilder({ page }).analyze();
    expect(violations).toEqual([]);
  });
}
