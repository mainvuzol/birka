import { test, expect, openStore, section } from "./fixtures";
import type { Page } from "@playwright/test";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";

/**
 * The page as the server serves it (security review 2026-12-14): the built
 * bundle (playwright.config.ts serves it on its own port, as `vite preview`
 * does) under the very Content-Security-Policy the Caddyfile sends, read from
 * it. Anything the policy refuses — a script, a style, a font, an image, a
 * request — is a `securitypolicyviolation` on the document, and fails the
 * journey: on a phone it would be a screen without its style, or none.
 *
 * The journeys elsewhere run the development server, whose own inline
 * scripts no strict policy allows; this one alone runs what Caddy serves.
 */

const BUILT = "http://127.0.0.1:5179";

const policy = /Content-Security-Policy "([^"]+)"/.exec(
  readFileSync(new URL("../../infra/Caddyfile", import.meta.url), "utf8"),
)?.[1];

interface Fixture {
  telegram_user_id: string;
}
const fixture = JSON.parse(
  readFileSync(
    process.env.BIRKA_E2E_FIXTURE ?? "/tmp/birka-orders-ui-fixture.json",
    "utf8",
  ),
) as Fixture;

function launch(): string {
  const fields = new URLSearchParams({
    auth_date: String(Math.floor(Date.now() / 1000)),
    user: `{"id":${fixture.telegram_user_id},"first_name":"Власниця"}`,
  });
  const check = [...fields]
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([key, value]) => `${key}=${value}`)
    .join("\n");
  const secret = createHmac("sha256", "WebAppData")
    .update("123456:TEST-TOKEN-not-a-real-secret")
    .digest();
  fields.set("hash", createHmac("sha256", secret).update(check).digest("hex"));
  return `/#${new URLSearchParams({ tgWebAppData: fields.toString() }).toString()}`;
}

/** The page's documents answered with the Caddyfile's policy, and whatever
 * it refuses heard from the first byte the page parses. */
async function servedAsCaddyServes(page: Page): Promise<void> {
  expect(policy, "the Caddyfile names a Content-Security-Policy").toBeTruthy();
  await page.addInitScript(() => {
    const refused: string[] = [];
    Object.assign(window, { refused });
    document.addEventListener("securitypolicyviolation", (event) => {
      refused.push(`${event.effectiveDirective} ${event.blockedURI}`);
    });
  });
  await page.route(`${BUILT}/**`, async (route) => {
    if (route.request().resourceType() !== "document") {
      await route.fallback();
      return;
    }
    const response = await route.fetch();
    await route.fulfill({
      response,
      headers: {
        ...response.headers(),
        "content-security-policy": policy ?? "",
      },
    });
  });
}

async function refused(page: Page): Promise<string[]> {
  return page.evaluate(
    () => (window as unknown as { refused: string[] }).refused,
  );
}

test.use({ baseURL: BUILT });

test("outside Telegram the built page draws its door under the server's policy, nothing refused", async ({
  page,
}) => {
  await servedAsCaddyServes(page);
  const answer = await page.goto("/");
  expect(answer?.headers()["content-security-policy"]).toBe(policy);
  await expect(
    page.getByRole("heading", { name: "Вхід через Telegram" }),
  ).toBeVisible();
  await page.waitForLoadState("networkidle");
  expect(await refused(page)).toEqual([]);
});

test("signed in, the till, a return, orders, the money and «Ще»'s screens open under the server's policy, nothing refused — and an inline script is", async ({
  page,
}) => {
  await servedAsCaddyServes(page);
  await page.goto(launch());
  await openStore(page, "Основний MAIN");
  // «Сьогодні» first, where the store opens; then every screen this person
  // reaches at this store, by the way a person does.
  await page.waitForLoadState("networkidle");
  expect(await refused(page), "on «Сьогодні»").toEqual([]);
  for (const name of [
    "Продаж",
    "Повернення",
    "Замовлення",
    "Каса",
    "Звіт про продажі",
    "Приймання",
    "Брак",
    "Інвентаризація",
    "Моделі",
    "Покупці",
    "Постачальникам",
    "Позичене й під реалізацію",
  ]) {
    await section(page, name);
    await page.waitForLoadState("networkidle");
    expect(await refused(page), `on «${name}»`).toEqual([]);
  }
  // The policy is in force, not merely sent: a script written into the
  // page, as an injection would, never runs.
  const ran = await page.evaluate(() => {
    const script = document.createElement("script");
    script.textContent = "window.inlineRan = true";
    document.head.append(script);
    return (window as unknown as { inlineRan?: boolean }).inlineRan === true;
  });
  expect(ran).toBe(false);
  await expect.poll(() => refused(page)).toEqual(["script-src-elem inline"]);
});
