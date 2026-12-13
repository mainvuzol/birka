import {
  test,
  expect,
  fromPaper,
  expectFold,
  expectOwed,
  expectSeries,
  menu,
  namedFromPaper,
  paperSheet,
  openStore,
  returnUnits,
  section,
} from "./fixtures";
import type { Page, Request } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { createHmac, randomBytes, randomInt, randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

/**
 * Returns and debt payments typed from paper (owner decision, 2026-10-10;
 * ADR-0021), against the real server: the till's switch «з паперу» on
 * «Повернення» and «Внесок», the mark naming who took it and the paper's
 * hour, the money never handed over or charged a second time, and the mark
 * in «Звіт» and in the debt's history.
 */
// A phone in a shop in Kyiv: the paper's hour reads as the store's clock,
// as in `outage.spec.ts`, whatever zone the machine running the journeys is in.
test.use({ timezoneId: "Europe/Kyiv" });

interface Fixture {
  network_owner_telegram_user_id: string;
  network_centre_seller_telegram_user_id: string;
  network_centre_cashier_telegram_user_id: string;
  network_centre_store_id: string;
  network_shared_location_id: string;
}
const fixture = JSON.parse(
  readFileSync(
    process.env.BIRKA_E2E_FIXTURE ?? "/tmp/birka-orders-ui-fixture.json",
    "utf8",
  ),
) as Fixture;
const backend = fileURLToPath(new URL("../../backend", import.meta.url));

/** «Покупці» › the customer found by name › their card's «Внесок»: the
 * till's S21 on their one debt. */
async function payOnCard(page: Page, name: string): Promise<void> {
  await section(page, "Покупці");
  await page.getByLabel("Ім’я або телефон").fill(name);
  // Her card's row, named by who (audit 2026-11-18, sale P2-3).
  await page.getByRole("button", { name: new RegExp(`^${name},`) }).click();
  await page.getByRole("button", { name: "Внесок", exact: true }).click();
  await expect(page.getByLabel("Сума, грн")).toBeVisible();
}

/** The app's keypad: the digits of a sum. */
async function keyIn(page: Page, sum: string): Promise<void> {
  for (const one of sum)
    await page
      .locator(".keypad")
      .getByRole("button", { name: one, exact: true })
      .click();
}

/** Telegram's launch data for a person the seed knows, signed. */
function initData(telegramUserId: string, name: string): string {
  const fields = new URLSearchParams({
    auth_date: String(Math.floor(Date.now() / 1000)),
    user: `{"id":${telegramUserId},"first_name":"${name}"}`,
  });
  const check = [...fields]
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([key, value]) => `${key}=${value}`)
    .join("\n");
  const secret = createHmac("sha256", "WebAppData")
    .update("123456:TEST-TOKEN-not-a-real-secret")
    .digest();
  fields.set("hash", createHmac("sha256", secret).update(check).digest("hex"));
  return fields.toString();
}

/** The app, opened from Telegram by this person, at «Центр». */
async function openAs(
  page: Page,
  telegramUserId: string,
  name: string,
): Promise<void> {
  // A change of the hash alone would not reload the app.
  await page.goto("about:blank");
  await page.goto(
    `/#${new URLSearchParams({ tgWebAppData: initData(telegramUserId, name) }).toString()}`,
  );
  await openStore(page, "Центр CENTRE");
}

async function headersOf(page: Page): Promise<Record<string, string>> {
  const auth = await page.request.post("/api/v1/auth/telegram", {
    data: {
      init_data: initData(
        fixture.network_centre_seller_telegram_user_id,
        "Ганна",
      ),
    },
  });
  const { access_token } = (await auth.json()) as { access_token: string };
  return { Authorization: `Bearer ${access_token}` };
}

/** One coat of a model of the journey's own, received and sold by «Ганна»
 * at 2500: in cash, or 500 now and 2000 owed by a customer of its own. */
async function soldAtCentre(
  page: Page,
  credit?: { customer_name: string; customer_phone: string },
): Promise<{ model: string; credit: string | null }> {
  const headers = await headersOf(page);
  const model = `Папір ${randomUUID().slice(0, 8)}`;
  const created = await page.request.post("/api/v1/catalog/products", {
    headers: { ...headers, "Idempotency-Key": randomUUID() },
    data: {
      store_id: fixture.network_centre_store_id,
      concept: model,
      variant: { color: "графіт" },
      sizes: [{ system: "ALPHA", code: "M" }],
    },
  });
  expect(created.status()).toBe(201);
  const product = (await created.json()) as {
    product_variant_id: string;
    sizes: { size_id: string }[];
  };
  const size = product.sizes[0]?.size_id ?? "";
  const received = await page.request.post("/api/v1/inventory/receipts", {
    headers: { ...headers, "Idempotency-Key": randomUUID() },
    data: {
      store_id: fixture.network_centre_store_id,
      location_id: fixture.network_shared_location_id,
      command_id: randomUUID(),
      lines: [
        {
          product_variant_id: product.product_variant_id,
          size_id: size,
          quantity: 1,
          acquisition_type: "PURCHASE",
          unit_cost: null,
        },
      ],
      notes: null,
    },
  });
  expect(received.status()).toBe(201);
  const sold = await page.request.post("/api/v1/sales", {
    headers: { ...headers, "Idempotency-Key": randomUUID() },
    data: {
      store_id: fixture.network_centre_store_id,
      command_id: randomUUID(),
      lines: [
        {
          product_variant_id: product.product_variant_id,
          size_id: size,
          source_location_id: fixture.network_shared_location_id,
          quantity: 1,
          unit_price: "2500.00",
        },
      ],
      payment_method: "CASH",
      ...(credit ? { credit: { ...credit, paid_now: "500.00" } } : {}),
    },
  });
  expect(sold.status()).toBe(201);
  const body = (await sold.json()) as { credit?: { credit_id: string } | null };
  return { model, credit: body.credit?.credit_id ?? null };
}

/** dd.mm of yesterday, by the phone's clock. */
async function yesterdayOf(page: Page): Promise<string> {
  return page.evaluate(() => {
    const at = new Date();
    at.setDate(at.getDate() - 1);
    return `${String(at.getDate()).padStart(2, "0")}.${String(at.getMonth() + 1).padStart(2, "0")}`;
  });
}

function bodiesOf(page: Page, path: string): Record<string, unknown>[] {
  const bodies: Record<string, unknown>[] = [];
  page.on("request", (request: Request) => {
    if (
      request.method() === "POST" &&
      new URL(request.url()).pathname.endsWith(path)
    )
      bodies.push(request.postDataJSON() as Record<string, unknown>);
  });
  return bodies;
}

test("a return typed from paper by «Ліда» naming «Ганна» says not to give the money back again, and shows in «Звіт» with who took it and who typed it", async ({
  page,
}) => {
  const { model } = await soldAtCentre(page);
  const sent = bodiesOf(page, "/refunds");

  await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");
  await section(page, "Повернення");
  await page.getByLabel("Що повертають?").fill(model);
  await page.getByLabel("Що повертають?").press("Enter");
  await page
    .getByRole("article")
    .filter({ hasText: model })
    .getByRole("button", { name: "Оформити повернення" })
    .click();
  await fromPaper(page, "Вношу повернення з паперу");
  await expect(
    page.getByRole("region", { name: "Режим: з паперу" }),
  ).toContainText("Гроші, які віддали під час збою, вдруге не віддавайте.");
  // A seller does not see «Звіт» (owner, 2026-10-15).
  await expect(
    page.getByRole("region", { name: "Режим: з паперу" }),
  ).toContainText(
    "Воно увійде в сьогоднішні повернення й у касу до наступного закриття.",
  );
  // Who took it, in «З паперу»; the series' row says it (stage 2, orders
  // task list, P0-4).
  await namedFromPaper(page, "Ганна");
  await expectSeries(page, "Сервер не відповідав", "Хто прийняв: Ганна");
  await page.getByLabel("Час з паперу").fill("19:40");
  await expect(
    page.getByRole("switch", { name: "Це було вчора" }),
  ).toBeVisible();
  await page.getByLabel("Це було вчора").check();
  await returnUnits(page, { intact: 1 });
  // One line under the button (returns task list, P1-4), and the warning
  // not to hand money back twice said once, in the band.
  await expect(
    page.getByText("Хто прийняв: Ганна · за папером вчора, 19:40", {
      exact: true,
    }),
  ).toBeVisible();
  await expect(page.getByText(/вдруге не віддавайте/)).toHaveCount(1);
  await page
    .getByRole("button", {
      name: "З паперу · Повернути покупцю 2 500,00 грн готівкою",
    })
    .click();

  const yesterday = await yesterdayOf(page);
  const mark = `Повернено під час збою · хто прийняв: Ганна · за папером ${yesterday}, 19:40`;
  // Handed back already: what went, large, and never «Поверніть»
  // (returns task list, P0-5).
  const done = page.locator("section.return-result");
  await expect(
    done.getByRole("heading", { name: "Повернення записано" }),
  ).toBeVisible();
  await expect(done).toContainText(mark);
  // The paper's mark as a warning (returns task list, P2-4).
  await expect(done.locator(".sticker").first()).toHaveClass(/\btone-warn\b/);
  await expect(done.locator(".hand-back-what")).toHaveText(
    "Уже повернули під час збою",
  );
  await expect(done.locator(".hand-back-sum")).toHaveText("2 500,00 грн");
  await expect(done).toContainText(
    "2 500,00 грн готівкою повернули під час збою — вдруге не повертайте.",
  );
  await expect(done).not.toContainText(/Поверніть/i);
  expect(sent).toHaveLength(1);
  const outage = sent[0]?.outage as { by_user_id: unknown; at: unknown };
  expect(typeof outage.by_user_id).toBe("string");
  expect(outage.at).toMatch(/^\d{4}-\d{2}-\d{2}T19:40$/);

  // The owner reads it in today's «Звіт»: taken by «Ганна», typed by «Ліда».
  await openAs(page, fixture.network_owner_telegram_user_id, "Власник мережі");
  await section(page, "Звіт про продажі");
  await page
    .getByRole("button", { name: "Продажі й повернення", exact: true })
    .click();
  const entry = page
    .getByRole("list", { name: "Продажі й повернення" })
    .getByRole("listitem")
    .filter({ hasText: model })
    .filter({ hasText: "Повернення" });
  await expect(entry).toContainText(`${mark} · внесено: Ліда`);
});

test("a card payment typed from paper never says to charge the card, and the debt's history names who took it", async ({
  page,
}) => {
  const name = `Папір ${randomUUID().slice(0, 6)}`;
  const phone = `067${String(randomBytes(4).readUInt32BE() % 10_000_000).padStart(7, "0")}`;
  await soldAtCentre(page, { customer_name: name, customer_phone: phone });
  const sent = bodiesOf(page, "/payments");

  await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");
  await payOnCard(page, name);
  // Ticked, «З паперу» opens; closed with nothing said, nothing is paid
  // until the series says which paper it is.
  await page.getByLabel("Вношу внесок з паперу").check();
  const sheet = await paperSheet(page);
  // «Не вказано» first, and chosen (В-ЗП5 (а)); no paper chosen for them.
  const people = sheet.getByRole("group", { name: "Хто прийняв" });
  await expect(people.getByRole("radio").first()).toHaveAccessibleName(
    "Не вказано",
  );
  await expect(people.getByRole("radio").first()).toBeChecked();
  await expect(
    sheet.getByRole("radio", { name: "Сервер не відповідав" }),
  ).not.toBeChecked();
  await sheet.getByRole("button", { name: "Готово" }).click();
  await expectSeries(page, "Оберіть, що вносите з паперу", null);
  await keyIn(page, "300");
  await expect(
    page
      .getByRole("group", { name: "Внесок", exact: true })
      .getByRole("button", { name: "З паперу · Картка" }),
  ).toBeDisabled();
  await (
    await paperSheet(page)
  )
    .getByRole("radio", { name: "Сервер не відповідав" })
    .check();
  await namedFromPaper(page, "Ганна");
  await expect(
    page.getByRole("region", { name: "Режим: з паперу" }),
  ).toContainText("на терміналі нічого не проводьте");
  // Said once, in the band; under the ways, who took it, in one line
  // (credits task list, P0-4).
  await expect(page.getByText(/на терміналі нічого не проводьте/i)).toHaveCount(
    1,
  );
  const panel = page.getByRole("group", { name: "Внесок", exact: true });
  await expect(panel.locator(".pay-seller")).toHaveText("Хто прийняв: Ганна");
  await expect(page.getByLabel("Сума, грн")).toHaveValue("300");
  await panel.getByRole("button", { name: "З паперу · Картка" }).click();

  await expect(
    page.getByText(
      "Внесок 300,00 грн з паперу записано: карткою — оплату провели під час збою, на терміналі не проводьте ще раз. Залишок боргу 1 700,00 грн.",
    ),
  ).toBeVisible();
  // What is left, in the sentence the eye reads from paper: the debt's
  // colour and its arrow, once, in both themes; heard as it was (audit
  // 2026-11-15, sale P2-4).
  await expectOwed(page.locator(".paid-result"), "1 700,00 грн", "light");
  await expect(
    page.getByRole("heading", { name: "Внесок записано" }),
  ).toHaveAccessibleDescription(
    /^Внесок 300,00\sгрн з паперу записано: .+ Залишок боргу 1\s700,00\sгрн\.$/,
  );
  await page.emulateMedia({ colorScheme: "dark" });
  await expectOwed(page.locator(".paid-result"), "1 700,00 грн", "dark");
  await page.emulateMedia({ colorScheme: "light" });
  // From paper, the money was taken already: the mark, never «Проведіть»
  // (credits task list, P0-5).
  const paid = page.locator(".paid-result");
  // The paper's mark as the history says it (review, 2026-10-18).
  await expect(paid.locator(".sticker.tone-warn")).toHaveText(
    "Внесок під час збою · хто прийняв: Ганна",
  );
  await expect(paid).toContainText("Уже взяли під час збою");
  await expect(paid).not.toContainText("Проведіть");
  await page
    .getByRole("button", { name: "Відкрити борг", exact: true })
    .click();
  const history = page.getByRole("button", { name: /^Історія · \d+/ });
  // Its chevron the set's 16, turned down while open, never a «›» (audit
  // after stage 2, frame P2-2) — a fold's one look, what it opens named
  // (audit 2026-11-13, frame P2-3).
  await expectFold(
    history,
    /^Історія · \d+$/,
    page.getByRole("list", { name: "Історія боргу" }),
  );
  await expect(page.getByRole("list", { name: "Історія боргу" })).toContainText(
    "Внесок під час збою · хто прийняв: Ганна · внесено: Ліда",
  );
  expect(sent).toHaveLength(1);
  expect(sent[0]?.payment_method).toBe("CARD");
  expect(sent[0]?.outage).toEqual({
    by_user_id: expect.any(String) as string,
    at: null,
  });
});

test("the switch is one for the store: ticked on «Повернення», the till and a debt's «Внесок» are in paper mode too, a name chosen at the till is not taken for a return, and unticked at the till it is off everywhere", async ({
  page,
}) => {
  const name = `Перемикач ${randomUUID().slice(0, 6)}`;
  const phone = `067${String(randomBytes(4).readUInt32BE() % 10_000_000).padStart(7, "0")}`;
  await soldAtCentre(page, { customer_name: name, customer_phone: phone });
  const { model } = await soldAtCentre(page);
  await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");

  // At the till: paper mode, «Ганна» named as having sold.
  await page.getByRole("button", { name: "Продаж", exact: true }).click();
  await fromPaper(page, undefined, false, "Ганна");
  await expectSeries(page, "Сервер не відповідав", "Продавець: Ганна");

  // «Повернення»: in paper mode too, and nobody named for the return.
  await section(page, "Повернення");
  await page.getByLabel("Що повертають?").fill(model);
  await page.getByLabel("Що повертають?").press("Enter");
  await page
    .getByRole("article")
    .filter({ hasText: model })
    .getByRole("button", { name: "Оформити повернення" })
    .click();
  await expect(page.getByLabel("Вношу повернення з паперу")).toBeChecked();
  // The paper said once for the series; nobody named for the return.
  await expectSeries(page, "Сервер не відповідав", "Хто прийняв: не вказано");
  await expect(page.getByRole("dialog", { name: "З паперу" })).toHaveCount(0);
  // The return's form a task's screen (stage 2, orders task list, P0-6):
  // left by «До списку» before the menu.
  await page.getByRole("button", { name: "До списку", exact: true }).click();
  await expect(menu(page)).toBeVisible();

  // A debt's «Внесок»: the same; back on the card, the menu again.
  await payOnCard(page, name);
  await expect(page.getByLabel("Вношу внесок з паперу")).toBeChecked();
  await expect(
    page
      .getByRole("group", { name: "Внесок", exact: true })
      .getByRole("button", { name: "З паперу · Готівка" }),
  ).toBeVisible();
  await page.getByRole("button", { name, exact: true }).click();
  await expect(page.getByRole("navigation", { name: "Розділи" })).toBeVisible();

  // Unticked at the till: off on «Повернення».
  await page.getByRole("button", { name: "Продаж", exact: true }).click();
  await page.getByLabel("Вношу продаж з паперу").uncheck();
  await section(page, "Повернення");
  await page.getByLabel("Що повертають?").fill(model);
  await page.getByLabel("Що повертають?").press("Enter");
  await page
    .getByRole("article")
    .filter({ hasText: model })
    .getByRole("button", { name: "Оформити повернення" })
    .click();
  await expect(page.getByLabel("Вношу повернення з паперу")).not.toBeChecked();
  await returnUnits(page, { intact: 1 });
  await expect(
    page.getByRole("button", {
      name: "Повернути покупцю 2 500,00 грн готівкою",
    }),
  ).toBeVisible();
});

/** The phone's own date `days` ago: the form's value and as a receipt
 * writes it. */
async function daysAgoOf(
  page: Page,
  days: number,
): Promise<{ value: string; shown: string }> {
  return page.evaluate((back) => {
    const at = new Date();
    at.setDate(at.getDate() - back);
    const two = (n: number): string => String(n).padStart(2, "0");
    return {
      value: `${String(at.getFullYear())}-${two(at.getMonth() + 1)}-${two(at.getDate())}`,
      shown: `${two(at.getDate())}.${two(at.getMonth() + 1)}`,
    };
  }, days);
}

test("the first days' paper: a return and a payment typed from it are «з паперу», of a day nine days back, with no word of an outage, in «Звіт» and the debt's history", async ({
  page,
}) => {
  const name = `Перші ${randomUUID().slice(0, 6)}`;
  const phone = `067${String(randomBytes(4).readUInt32BE() % 10_000_000).padStart(7, "0")}`;
  await soldAtCentre(page, { customer_name: name, customer_phone: phone });
  const { model } = await soldAtCentre(page);
  const returns = bodiesOf(page, "/refunds");
  const payments = bodiesOf(page, "/payments");
  const day = await daysAgoOf(page, 9);

  await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");
  await section(page, "Повернення");
  await page.getByLabel("Що повертають?").fill(model);
  await page.getByLabel("Що повертають?").press("Enter");
  await page
    .getByRole("article")
    .filter({ hasText: model })
    .getByRole("button", { name: "Оформити повернення" })
    .click();
  await page.getByLabel("Вношу повернення з паперу").check();
  await (
    await paperSheet(page)
  )
    .getByRole("button", { name: "Готово" })
    .click();
  // Nothing is sent until the series says which paper it is.
  await returnUnits(page, { intact: 1 });
  const press = page.locator(".return-go");
  await expect(press).toHaveText("Оберіть, що вносите з паперу");
  await expect(press).toBeDisabled();
  await (
    await paperSheet(page)
  )
    .getByRole("radio", { name: "Перші дні, до затвердження залишків" })
    .check();
  await page
    .getByRole("dialog", { name: "З паперу" })
    .getByRole("button", { name: "Готово" })
    .click();
  const band = page.getByRole("region", { name: "Режим: з паперу" });
  await expect(band).toContainText(
    "Повернення позначать «з паперу». Воно увійде в сьогоднішні повернення й у касу до наступного закриття. Гроші, які вже віддали, вдруге не віддавайте.",
  );
  // Said once, in the band (P1-4).
  await expect(page.getByText(/вдруге не віддавайте/)).toHaveCount(1);
  await expect(band).not.toContainText("збою");
  await expect(page.getByLabel("Це було вчора")).toHaveCount(0);
  await page.getByLabel("День з паперу").fill(day.value);
  await page.getByLabel("Час з паперу").fill("12:30");
  await expect(
    page.getByText(`Хто прийняв: не вказано · за папером ${day.shown}, 12:30`, {
      exact: true,
    }),
  ).toBeVisible();
  await page
    .getByRole("button", {
      name: "З паперу · Повернути покупцю 2 500,00 грн готівкою",
    })
    .click();
  const mark = `Повернено з паперу · за папером ${day.shown}, 12:30`;
  const done = page.locator("section.return-result");
  await expect(done).toContainText(mark);
  await expect(done.locator(".hand-back-what")).toHaveText(
    "Уже повернули раніше",
  );
  await expect(done).not.toContainText(/Поверніть/i);
  await expect(done).toContainText(
    "2 500,00 грн готівкою повернули раніше — вдруге не повертайте.",
  );
  expect(returns[0]?.outage).toEqual({
    by_user_id: null,
    at: `${day.value}T12:30`,
    first_days: true,
  });

  // A debt's «Внесок»: the series is the first days' paper there too.
  await payOnCard(page, name);
  await expectSeries(
    page,
    "Перші дні, до затвердження залишків",
    "Хто прийняв: не вказано",
  );
  await keyIn(page, "300");
  await page
    .getByRole("group", { name: "Внесок", exact: true })
    .getByRole("button", { name: "З паперу · Картка" })
    .click();
  await expect(
    page.getByText(
      "Внесок 300,00 грн з паперу записано: карткою — оплату вже провели, на терміналі не проводьте ще раз. Залишок боргу 1 700,00 грн.",
    ),
  ).toBeVisible();
  await expect(page.locator(".paid-result .sticker.tone-warn")).toHaveText(
    "Внесок з паперу",
  );
  await expect(page.locator(".paid-result")).toContainText("Уже взяли раніше");
  await expect(page.locator(".paid-result")).not.toContainText("Проведіть");
  await page
    .getByRole("button", { name: "Відкрити борг", exact: true })
    .click();
  await page.getByRole("button", { name: /^Історія · \d+/ }).click();
  await expect(page.getByRole("list", { name: "Історія боргу" })).toContainText(
    "Внесок з паперу · внесено: Ліда",
  );
  expect(payments[0]?.outage).toEqual({
    by_user_id: null,
    at: null,
    first_days: true,
  });

  await openAs(page, fixture.network_owner_telegram_user_id, "Власник мережі");
  await section(page, "Звіт про продажі");
  await page
    .getByRole("button", { name: "Продажі й повернення", exact: true })
    .click();
  await expect(
    page
      .getByRole("list", { name: "Продажі й повернення" })
      .getByRole("listitem")
      .filter({ hasText: model })
      .filter({ hasText: "Повернення" }),
  ).toContainText(`${mark} · внесено: Ліда`);
});

/** A seller of «Центр» of the journey's own, added on the server by the
 * real command on the network owner's word; `gone` takes her out of the
 * store again, as the technical administrator would. */
function seller(name: string): { gone: () => void } {
  const telegramId = String(randomInt(2 ** 40, 2 ** 47));
  const people = (...args: string[]): void => {
    execFileSync(
      process.env.BIRKA_E2E_PYTHON ?? "python",
      [
        "-m",
        "scripts.people",
        ...args,
        "--approved-by",
        fixture.network_owner_telegram_user_id,
        "--telegram-user-id",
        telegramId,
        "--store",
        "CENTRE",
      ],
      { cwd: backend, encoding: "utf8" },
    );
  };
  // The network's seller role, as the seed composed it (`E2E-SELLER`).
  people("grant", "--role", "E2E-SELLER", "--name", name);
  return {
    gone: () => {
      people("remove");
    },
  };
}

test("a return typed from paper naming a person taken out of the store since the sheet read its list is refused, and «З паперу» reads who may be named again and stops offering her; pressed again, nobody named, it is recorded (rehearsal 2026-12-13)", async ({
  page,
}) => {
  const { model } = await soldAtCentre(page);
  const named = `Ніна ${randomUUID().slice(0, 6)}`;
  const nina = seller(named);
  const sent = bodiesOf(page, "/refunds");

  await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");
  await section(page, "Повернення");
  await page.getByLabel("Що повертають?").fill(model);
  await page.getByLabel("Що повертають?").press("Enter");
  await page
    .getByRole("article")
    .filter({ hasText: model })
    .getByRole("button", { name: "Оформити повернення" })
    .click();
  await fromPaper(page, "Вношу повернення з паперу", false, named);
  await expectSeries(page, "Сервер не відповідав", `Хто прийняв: ${named}`);
  await returnUnits(page, { intact: 1 });
  nina.gone();
  const readAgain = page.waitForResponse(
    (response) =>
      response.request().method() === "GET" &&
      new URL(response.url()).pathname.endsWith("/sellers") &&
      response.url().includes("for=refund"),
  );
  const press = page.getByRole("button", {
    name: "З паперу · Повернути покупцю 2 500,00 грн готівкою",
  });
  await press.click();
  await expect(
    page.getByText(
      /^Ця людина не може приймати це в цьому магазині\. Оберіть іншу або залиште «не вказано»\./,
    ),
  ).toBeVisible();
  await readAgain;
  await expectSeries(page, "Сервер не відповідав", "Хто прийняв: не вказано");
  const sheet = await paperSheet(page);
  const people = sheet.getByRole("group", { name: "Хто прийняв" });
  await expect(
    people.getByRole("radio", { name: named, exact: true }),
  ).toHaveCount(0);
  await expect(people.getByRole("radio", { name: "Не вказано" })).toBeChecked();
  await sheet.getByRole("button", { name: "Готово" }).click();

  await press.click();
  await expect(
    page
      .locator("section.return-result")
      .getByRole("heading", { name: "Повернення записано" }),
  ).toBeVisible();
  expect(sent).toHaveLength(2);
  expect((sent[0]?.outage as { by_user_id: unknown }).by_user_id).toEqual(
    expect.any(String),
  );
  expect((sent[1]?.outage as { by_user_id: unknown }).by_user_id).toBeNull();
});

test("a debt's payment typed from paper naming a person taken out of the store since the sheet read its list is refused, and «З паперу» reads who may be named again and stops offering her; pressed again, nobody named, it is recorded (rehearsal 2026-12-13)", async ({
  page,
}) => {
  const name = `Пішла ${randomUUID().slice(0, 6)}`;
  const phone = `067${String(randomInt(10_000_000)).padStart(7, "0")}`;
  await soldAtCentre(page, { customer_name: name, customer_phone: phone });
  const named = `Віра ${randomUUID().slice(0, 6)}`;
  const vira = seller(named);
  const sent = bodiesOf(page, "/payments");

  await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");
  await payOnCard(page, name);
  await fromPaper(page, "Вношу внесок з паперу", false, named);
  await expectSeries(page, "Сервер не відповідав", `Хто прийняв: ${named}`);
  await keyIn(page, "300");
  const panel = page.getByRole("group", { name: "Внесок", exact: true });
  await expect(panel.locator(".pay-seller")).toHaveText(
    `Хто прийняв: ${named}`,
  );
  vira.gone();
  const readAgain = page.waitForResponse(
    (response) =>
      response.request().method() === "GET" &&
      new URL(response.url()).pathname.endsWith("/sellers") &&
      response.url().includes("for=credit"),
  );
  await panel.getByRole("button", { name: "З паперу · Готівка" }).click();
  await expect(
    page.getByText(
      /^Ця людина не може приймати це в цьому магазині\. Оберіть іншу або залиште «не вказано»\./,
    ),
  ).toBeVisible();
  await readAgain;
  await expectSeries(page, "Сервер не відповідав", "Хто прийняв: не вказано");
  await expect(panel.locator(".pay-seller")).toHaveText(
    "Хто прийняв: не вказано",
  );
  const sheet = await paperSheet(page);
  const people = sheet.getByRole("group", { name: "Хто прийняв" });
  await expect(
    people.getByRole("radio", { name: named, exact: true }),
  ).toHaveCount(0);
  await expect(people.getByRole("radio", { name: "Не вказано" })).toBeChecked();
  await sheet.getByRole("button", { name: "Готово" }).click();

  await panel.getByRole("button", { name: "З паперу · Готівка" }).click();
  await expect(
    page.getByRole("heading", { name: "Внесок записано" }),
  ).toBeVisible();
  expect(sent).toHaveLength(2);
  expect((sent[0]?.outage as { by_user_id: unknown }).by_user_id).toEqual(
    expect.any(String),
  );
  expect((sent[1]?.outage as { by_user_id: unknown }).by_user_id).toBeNull();
});

/** The first sending's answer is the server's own failure: nothing is
 * recorded, the attempt is kept on the phone, and the server is not down,
 * so it is checked only when its button is pressed. */
async function failOnce(page: Page, path: string): Promise<void> {
  await page.route(
    `**/api/v1/${path}`,
    async (route) => {
      await route.fulfill({
        status: 500,
        json: {
          code: "INTERNAL_ERROR",
          message: "Internal error",
          details: {},
        },
      });
    },
    { times: 1 },
  );
}

test("a return typed from paper, kept on the phone and refused on its check for a person taken out of the store meanwhile: who may be named is read again at once, and «З паперу» no longer offers her; typed again, nobody named, it is recorded (2026-12-13)", async ({
  page,
}) => {
  const { model } = await soldAtCentre(page);
  const named = `Оксана ${randomUUID().slice(0, 6)}`;
  const oksana = seller(named);
  const sent = bodiesOf(page, "/refunds");

  await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");
  await section(page, "Повернення");
  const open = async (): Promise<void> => {
    await page.getByLabel("Що повертають?").fill(model);
    await page.getByLabel("Що повертають?").press("Enter");
    await page
      .getByRole("article")
      .filter({ hasText: model })
      .getByRole("button", { name: "Оформити повернення" })
      .click();
  };
  await open();
  await fromPaper(page, "Вношу повернення з паперу", false, named);
  await returnUnits(page, { intact: 1 });
  const press = page.getByRole("button", {
    name: "З паперу · Повернути покупцю 2 500,00 грн готівкою",
  });
  await failOnce(page, "sales/*/refunds");
  await press.click();
  await expect(
    page.getByRole("heading", { name: "Повернення ще не підтверджено" }),
  ).toBeVisible();
  oksana.gone();
  const readAgain = page.waitForResponse(
    (response) =>
      response.request().method() === "GET" &&
      new URL(response.url()).pathname.endsWith("/sellers") &&
      response.url().includes("for=refund"),
  );
  await page
    .getByRole("button", { name: "Перевірити результат повернення" })
    .click();
  await expect(
    page.getByText(
      /^Повернення не записано\. Ця людина не може приймати це в цьому магазині\. Оберіть іншу або залиште «не вказано»\./,
    ),
  ).toBeVisible();
  // Read again as the refusal is said, before the return is typed again.
  await readAgain;

  await open();
  await expectSeries(page, "Сервер не відповідав", "Хто прийняв: не вказано");
  const sheet = await paperSheet(page);
  const people = sheet.getByRole("group", { name: "Хто прийняв" });
  await expect(
    people.getByRole("radio", { name: named, exact: true }),
  ).toHaveCount(0);
  await expect(people.getByRole("radio", { name: "Не вказано" })).toBeChecked();
  await sheet.getByRole("button", { name: "Готово" }).click();
  await returnUnits(page, { intact: 1 });
  await press.click();
  await expect(
    page
      .locator("section.return-result")
      .getByRole("heading", { name: "Повернення записано" }),
  ).toBeVisible();
  // The kept attempt sent twice as it was, then the new one naming nobody.
  expect(sent).toHaveLength(3);
  expect(sent[1]?.command_id).toBe(sent[0]?.command_id);
  expect((sent[1]?.outage as { by_user_id: unknown }).by_user_id).toEqual(
    expect.any(String),
  );
  expect((sent[2]?.outage as { by_user_id: unknown }).by_user_id).toBeNull();
});

test("a debt's payment typed from paper, kept on the phone and refused on its check for a person taken out of the store meanwhile: who may be named is read again at once, and «З паперу» no longer offers her; pressed again, nobody named, it is recorded (2026-12-13)", async ({
  page,
}) => {
  const name = `Чекала ${randomUUID().slice(0, 6)}`;
  const phone = `067${String(randomInt(10_000_000)).padStart(7, "0")}`;
  await soldAtCentre(page, { customer_name: name, customer_phone: phone });
  const named = `Олеся ${randomUUID().slice(0, 6)}`;
  const olesia = seller(named);
  const sent = bodiesOf(page, "/payments");

  await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");
  await payOnCard(page, name);
  await fromPaper(page, "Вношу внесок з паперу", false, named);
  await keyIn(page, "300");
  const panel = page.getByRole("group", { name: "Внесок", exact: true });
  await failOnce(page, "credits/*/payments");
  await panel.getByRole("button", { name: "З паперу · Готівка" }).click();
  await expect(
    page.getByRole("heading", { name: "Внесок ще не підтверджено" }),
  ).toBeVisible();
  olesia.gone();
  const readAgain = page.waitForResponse(
    (response) =>
      response.request().method() === "GET" &&
      new URL(response.url()).pathname.endsWith("/sellers") &&
      response.url().includes("for=credit"),
  );
  await page
    .getByRole("button", { name: "Перевірити результат внеску" })
    .click();
  await expect(
    page.getByText(
      /^Внесок не записано\. Ця людина не може приймати це в цьому магазині\. Оберіть іншу або залиште «не вказано»\./,
    ),
  ).toBeVisible();
  await readAgain;
  await expectSeries(page, "Сервер не відповідав", "Хто прийняв: не вказано");
  await expect(panel.locator(".pay-seller")).toHaveText(
    "Хто прийняв: не вказано",
  );
  const sheet = await paperSheet(page);
  const people = sheet.getByRole("group", { name: "Хто прийняв" });
  await expect(
    people.getByRole("radio", { name: named, exact: true }),
  ).toHaveCount(0);
  await expect(people.getByRole("radio", { name: "Не вказано" })).toBeChecked();
  await sheet.getByRole("button", { name: "Готово" }).click();

  await panel.getByRole("button", { name: "З паперу · Готівка" }).click();
  await expect(
    page.getByRole("heading", { name: "Внесок записано" }),
  ).toBeVisible();
  expect(sent).toHaveLength(3);
  expect(sent[1]?.command_id).toBe(sent[0]?.command_id);
  expect((sent[1]?.outage as { by_user_id: unknown }).by_user_id).toEqual(
    expect.any(String),
  );
  expect((sent[2]?.outage as { by_user_id: unknown }).by_user_id).toBeNull();
});
