import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test("authenticated shell meets WCAG 2.1 AA in light and dark mode", async ({
  page,
}) => {
  await page.route("**/api/v1/auth/me", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        sub: "owner-1",
        email: "owner@example.com",
        roles: ["owner"],
        ws_id: null,
        perms: [],
      }),
    });
  });
  await page.route("**/healthz", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        status: "ok",
        version: "0.1.0",
        environment: "test",
        auth_mode: "owner-private",
        database: "sqlite",
      }),
    });
  });

  await page.goto("/");
  await expect(page.getByText("Project Template")).toBeVisible();
  await expect(page.getByRole("heading", { name: /Signed in/i })).toBeVisible();
  await expect(page.getByText("owner@example.com")).toBeVisible();

  const lightScan = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa"])
    .analyze();
  expect(lightScan.violations).toEqual([]);

  await page.emulateMedia({ colorScheme: "dark" });
  const darkScan = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa"])
    .analyze();
  expect(darkScan.violations).toEqual([]);
});
