import {
  test,
  expect,
  basketDone,
  basketSheet,
  checkKept,
  expectStub,
  fillLine,
  grn,
  openStore,
  tapSize,
  sellsFrom,
  shortage,
} from "./fixtures";
import type { Page, Response } from "@playwright/test";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";

interface Fixture {
  telegram_user_id: string;
  store_id: string;
  location_id: string;
  /** The till's own warehouse: never reserved against by the order specs. */
  till_location_id: string;
  variant_id: string;
  size_id: string;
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
    user: `{"id":${fixture.telegram_user_id},"first_name":"Оля"}`,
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

/** The till's list as it opened, by page: read by `pickFirstProduct`. */
const listed = new WeakMap<Page, Promise<Response>>();

/** The till of a store that sells from its own warehouse alone (P0-5). */
async function enter(page: Page): Promise<void> {
  await sellsFrom(page, fixture.till_location_id);
  // That warehouse's list, not every warehouse's (P2-5).
  const options = page.waitForResponse(
    (r) =>
      r.url().includes("/catalog/stock-options?") &&
      r.url().includes(`location_id=${fixture.till_location_id}`) &&
      r.status() === 200,
  );
  // A journey that never reads it lets it go with the page.
  options.catch(() => undefined);
  listed.set(page, options);
  await page.goto(launch());
  await openStore(page, "Основний MAIN");
  await page.getByRole("button", { name: "Продаж", exact: true }).click();
}

/** The seeded product in the basket, returning what the ledger holds. */
async function pickFirstProduct(page: Page): Promise<number> {
  const options = listed.get(page);
  if (!options) throw new Error("The till was not entered");
  const body = (await (await options).json()) as {
    items: {
      product_variant_id: string;
      size_id: string;
      available_quantity: number;
    }[];
  };
  const first = body.items[0];
  if (!first) throw new Error("Missing stock fixture");
  await tapSize(page, first.product_variant_id, first.size_id);
  return first.available_quantity;
}

async function addToBasket(page: Page, quantity: number): Promise<void> {
  await fillLine(page, { quantity, price: "150.00" });
}

/**
 * A fixed shelf for the cases that are about the till's own behaviour.
 *
 * The two tests above sell against the real ledger and empty it — which is
 * the point of the second one. Everything below is about what the screen does
 * with an answer, so it states its own starting balance instead of depending
 * on what is left.
 */
async function stubStock(page: Page, available: number): Promise<void> {
  await page.route("**/api/v1/catalog/stock-options?**", async (route) => {
    await route.fulfill({
      json: {
        items: [
          {
            product_variant_id: fixture.variant_id,
            size_id: fixture.size_id,
            display_name: "Лоран шоколад",
            size_label: "M",
            size_is_unknown: false,
            quantity: available,
            reserved_quantity: 0,
            available_quantity: available,
          },
        ],
        has_more: false,
      },
    });
  });
}

test("a seller sells stock the ledger agrees with, and the sale is recorded once", async ({
  page,
}) => {
  await enter(page);
  await pickFirstProduct(page);
  await addToBasket(page, 2);
  // How many and at what price, in the line itself (redesign P0-3), in the
  // basket's sheet («Усе на бірці» task list, P0-5).
  const line = (await basketSheet(page)).locator(".line");
  await expect(line.locator("output")).toHaveText("2");
  await expect(line.getByLabel("Ціна, грн")).toHaveValue("150.00");
  await basketDone(page);
  await expect(page.getByText("Разом 300,00 грн")).toBeVisible();
  // «Продати» is the way the customer pays (owner decision, 2026-10-04): the
  // press comes first, then the terminal, for the sum the receipt shows.
  const ways = page.getByRole("group", {
    name: "Продати — як платить покупець",
  });
  await expect(ways.getByRole("button")).toHaveText([
    "Готівка",
    "Картка",
    "Переказ",
  ]);
  await expect(
    page.getByText(
      "Спершу натисніть, як платить покупець, потім проведіть на терміналі суму з чека: вона може змінитися, якщо товару не виявиться на полиці.",
    ),
  ).toBeVisible();
  const posted = page.waitForResponse(
    (r) => r.url().endsWith("/api/v1/sales") && r.request().method() === "POST",
  );
  await page.getByRole("button", { name: "Готівка", exact: true }).click();
  const response = await posted;
  expect(response.status()).toBe(201);
  // The command carries both identifiers, and the transport key is a header.
  expect(await response.request().headerValue("Idempotency-Key")).toMatch(
    /^[0-9a-f-]{36}$/,
  );
  // The way travels at the top of the body, one per sale.
  expect(
    (response.request().postDataJSON() as { payment_method?: string })
      .payment_method,
  ).toBe("CASH");
  const receipt = (await response.json()) as {
    total: string;
    corrections: string[];
    shortages: string[];
    payment_method: string | null;
  };
  expect(receipt.total).toBe("300.00");
  expect(receipt.corrections).toEqual([]);
  expect(receipt.shortages).toEqual([]);
  expect(receipt.payment_method).toBe("CASH");
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  await expectStub(page, { way: "Готівка", say: "У касу", sum: "300,00 грн" });
  // Nothing is left in the journal to recover.
  await expect(page.getByText("Продаж ще не підтверджено")).toHaveCount(0);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth > innerWidth,
    ),
  ).toBe(false);
  await page.screenshot({
    path: "test-results/sale-mobile.png",
    fullPage: true,
  });
});

test("«товар на місці» answers a real refusal and completes the same sale", async ({
  page,
}) => {
  await enter(page);
  const available = await pickFirstProduct(page);
  // Deliberately one more than the ledger believes in: the coat is on the rack.
  await addToBasket(page, available + 1);
  const refused = page.waitForResponse(
    (r) => r.url().endsWith("/api/v1/sales") && r.request().method() === "POST",
  );
  await page.getByRole("button", { name: "Картка", exact: true }).click();
  expect((await refused).status()).toBe(409);
  await shortage(page);
  await expect(
    page.getByText(
      `у кошику ${String(available + 1)} шт., в обліку ${String(available)} шт.`,
    ),
  ).toBeVisible();
  const sold = page.waitForResponse(
    (r) =>
      r.url().endsWith("/api/v1/sales") &&
      r.request().method() === "POST" &&
      r.status() === 201,
  );
  // The answer resends the same sale the same way, and says which.
  await page
    .getByRole("button", {
      name: `Товар на місці — продати ${String(available + 1)} · Картка`,
      exact: true,
    })
    .click();
  const answered = await sold;
  expect(
    (answered.request().postDataJSON() as { payment_method?: string })
      .payment_method,
  ).toBe("CARD");
  const receipt = (await answered.json()) as {
    items: { quantity: number }[];
    corrections: string[];
    total: string;
  };
  expect(receipt.items[0]?.quantity).toBe(available + 1);
  expect(receipt.corrections).toHaveLength(1);
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  await expectStub(page, {
    way: "Картка",
    say: "Проведіть на терміналі",
    sum: grn(receipt.total),
  });
  // In coats, as the server counted them (redesign P1-1).
  await expect(
    page.getByText("Знайдене на полиці додано в облік: 1 шт."),
  ).toBeVisible();
  await expect(page.getByText(/рух\(и\)/)).toHaveCount(0);
});

test("«на місці лише стільки» sends the count present, not the shortage", async ({
  page,
}) => {
  // The one number in this flow that is easy to invert, so it is asserted on
  // the wire. The server's own bounds are covered by the backend suite; what
  // is proven here is that the till states what the seller actually saw.
  let sent: {
    missing_in_store: { line_index: number; quantity: number }[];
    payment_method?: string;
  }[] = [];
  await page.route("**/api/v1/sales", async (route) => {
    const body = route.request().postDataJSON() as {
      missing_in_store: { line_index: number; quantity: number }[];
      payment_method?: string;
    };
    sent = [...sent, body];
    if (body.missing_in_store.length === 0) {
      await route.fulfill({
        status: 409,
        json: {
          code: "INSUFFICIENT_STOCK",
          message: "Not enough stock for this operation",
          details: {
            location_id: fixture.till_location_id,
            product_variant_id: fixture.variant_id,
            size_id: fixture.size_id,
            requested: 3,
            available: 2,
            correctable: true,
          },
        },
      });
      return;
    }
    await route.fulfill({
      status: 201,
      json: {
        id: "11111111-1111-4111-8111-111111111111",
        store_id: fixture.store_id,
        currency_code: "UAH",
        subtotal: "150.00",
        discount_total: "0.00",
        total: "150.00",
        items: [
          {
            id: "22222222-2222-4222-8222-222222222222",
            product_variant_id: fixture.variant_id,
            size_id: fixture.size_id,
            source_location_id: fixture.till_location_id,
            quantity: 1,
            unit_price: "150.00",
            discount_amount: "0.00",
            final_unit_price: "150.00",
            line_total: "150.00",
            display_name: "Лоран шоколад",
          },
        ],
        corrections: [],
        shortages: ["33333333-3333-4333-8333-333333333333"],
        size_reclassifications: [],
        payment_method: body.payment_method,
      },
    });
  });
  await stubStock(page, 2);
  await enter(page);
  await pickFirstProduct(page);
  await addToBasket(page, 3);
  await page.getByRole("button", { name: "Переказ", exact: true }).click();
  await shortage(page);

  // Refuses a count that is not a shortage at all, and names the zero case.
  await page.getByLabel("На місці фактично є, шт.").fill("3");
  await page
    .getByRole("button", {
      name: "Продати стільки, скільки є · Переказ",
      exact: true,
    })
    .click();
  await expect(page.getByText(/Вкажіть від 1 до 2/)).toBeVisible();
  // None on the shelf has its own answer (owner decision, 2026-10-01; Q-G).
  await expect(
    page.getByText(/натисніть «На полиці немає жодної»/),
  ).toBeVisible();

  await page.getByLabel("На місці фактично є, шт.").fill("1");
  await page
    .getByRole("button", {
      name: "Продати стільки, скільки є · Переказ",
      exact: true,
    })
    .click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  // This stubbed answer counts nothing, as one stored before the counts
  // did: said without a number (redesign P1-1).
  await expect(
    page.getByText(
      "На полиці не знайшли — з обліку знято. Перевірте склад із менеджером.",
    ),
  ).toBeVisible();
  // A transfer is checked before the goods go (ADR-0012 G38).
  await expectStub(page, {
    way: "Переказ",
    say: "Перевірте, що переказ надійшов, перш ніж віддати товар",
    sum: "150,00 грн",
  });
  expect(sent.map((body) => body.missing_in_store)).toEqual([
    [],
    [{ line_index: 0, quantity: 1 }],
  ]);
  // The answer kept the way the seller pressed.
  expect(sent.map((body) => body.payment_method)).toEqual([
    "TRANSFER",
    "TRANSFER",
  ]);
});

test("the three ways wait for a basket, and an answer recorded without a way names none", async ({
  page,
}) => {
  // The server's answer is played back: with the way the till sent, and then
  // as an attempt saved before the way was asked was answered, without it.
  let echo = true;
  const sent: { payment_method?: string; lines: unknown[] }[] = [];
  await page.route("**/api/v1/sales", async (route) => {
    const body = route.request().postDataJSON() as {
      payment_method?: string;
      lines: unknown[];
    };
    sent.push(body);
    await route.fulfill({
      status: 201,
      json: {
        id: "66666666-6666-4666-8666-666666666666",
        store_id: fixture.store_id,
        currency_code: "UAH",
        subtotal: "150.00",
        discount_total: "0.00",
        total: "150.00",
        items: [],
        corrections: [],
        shortages: [],
        size_reclassifications: [],
        ...(echo ? { payment_method: body.payment_method } : {}),
      },
    });
  });
  await stubStock(page, 5);
  await enter(page);
  const ways = page.getByRole("group", {
    name: "Продати — як платить покупець",
  });
  // Nothing to sell yet: none of the three, nor the panel that holds them
  // (redesign direction §5).
  await expect(ways).toHaveCount(0);
  await pickFirstProduct(page);
  await addToBasket(page, 1);
  await page.getByRole("button", { name: "Картка", exact: true }).click();
  await expectStub(page, {
    way: "Картка",
    say: "Проведіть на терміналі",
    sum: "150,00 грн",
  });
  expect(sent[0]?.payment_method).toBe("CARD");

  echo = false;
  await page.getByRole("button", { name: "Новий продаж" }).click();
  // The warehouse stays chosen; only the product is picked again.
  await tapSize(page, fixture.variant_id, fixture.size_id);
  await addToBasket(page, 1);
  await page.getByRole("button", { name: "Готівка", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  // No way named: no sticker, nothing to do, «Разом» before the sum.
  await expectStub(page, { way: null, say: null, sum: "Разом 150,00 грн" });
  expect(sent[1]?.payment_method).toBe("CASH");
});

test("a seller without the correction permissions is offered neither", async ({
  page,
}) => {
  await page.route("**/api/v1/me", async (route) => {
    const response = await route.fetch();
    const body = (await response.json()) as {
      stores: { permissions: string[] }[];
    };
    for (const store of body.stores)
      store.permissions = store.permissions.filter(
        (p) =>
          p !== "inventory:correct_during_sale" &&
          p !== "inventory:report_missing_during_sale",
      );
    await route.fulfill({ response, json: body });
  });
  await stubStock(page, 2);
  await page.route("**/api/v1/sales", async (route) => {
    await route.fulfill({
      status: 409,
      json: {
        code: "INSUFFICIENT_STOCK",
        message: "Not enough stock for this operation",
        details: {
          location_id: fixture.till_location_id,
          product_variant_id: fixture.variant_id,
          size_id: fixture.size_id,
          requested: 3,
          available: 2,
          correctable: true,
        },
      },
    });
  });
  await enter(page);
  const available = await pickFirstProduct(page);
  await addToBasket(page, available + 1);
  await page.getByRole("button", { name: "Готівка", exact: true }).click();
  await shortage(page);
  await expect(
    page.getByRole("button", { name: /Товар на місці/ }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: "Продати стільки, скільки є" }),
  ).toHaveCount(0);
  // The next step alone, never the rule («Усе на бірці» task list, P2-1).
  await expect(
    page.getByText("Покличте менеджера або зменшіть кількість.", {
      exact: true,
    }),
  ).toBeVisible();
  await expect(page.getByText(/Немає права/)).toHaveCount(0);
});

test("a reserved shortfall is not offered as correctable", async ({ page }) => {
  await page.route("**/api/v1/sales", async (route) => {
    await route.fulfill({
      status: 409,
      json: {
        code: "INSUFFICIENT_STOCK",
        message: "Not enough stock for this operation",
        details: {
          location_id: fixture.till_location_id,
          product_variant_id: fixture.variant_id,
          size_id: fixture.size_id,
          requested: 2,
          available: 1,
          correctable: false,
        },
      },
    });
  });
  await stubStock(page, 1);
  await enter(page);
  await pickFirstProduct(page);
  await addToBasket(page, 2);
  await page.getByRole("button", { name: "Готівка", exact: true }).click();
  await expect(
    page.getByText(/частина одиниць у резерві замовлення/),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: /Товар на місці/ }),
  ).toHaveCount(0);
});

test("a sale whose outcome is unknown blocks the till until it is settled", async ({
  page,
}) => {
  const keys: (string | null)[] = [];
  // Every send lost until the journey asks: the phone sends a kept
  // operation again by itself as soon as anything answers (ADR-0013 §4.3),
  // and that send, answered, would settle it before it is looked at (CI,
  // 2026-12-17).
  let lost = true;
  await page.route("**/api/v1/sales", async (route) => {
    keys.push(await route.request().headerValue("Idempotency-Key"));
    if (lost) {
      await route.abort("connectionfailed");
      return;
    }
    await route.fulfill({
      status: 201,
      json: {
        id: "44444444-4444-4444-8444-444444444444",
        store_id: fixture.store_id,
        currency_code: "UAH",
        subtotal: "150.00",
        discount_total: "0.00",
        total: "150.00",
        items: [
          {
            id: "55555555-5555-4555-8555-555555555555",
            product_variant_id: fixture.variant_id,
            size_id: fixture.size_id,
            source_location_id: fixture.till_location_id,
            quantity: 1,
            unit_price: "150.00",
            discount_amount: "0.00",
            final_unit_price: "150.00",
            line_total: "150.00",
            display_name: "Лоран шоколад",
          },
        ],
        corrections: [],
        shortages: [],
        size_reclassifications: [],
      },
    });
  });
  await stubStock(page, 5);
  await enter(page);
  await pickFirstProduct(page);
  await addToBasket(page, 1);
  await page.getByRole("button", { name: "Готівка", exact: true }).click();
  await expect(page.getByText("Продаж ще не підтверджено")).toBeVisible();
  // Which customer it was: the attempt's sum and way, not confirmed yet
  // (redesign P1-4).
  await expect(
    page.getByText(
      "Продаж на 150,00 грн · Готівка — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.",
    ),
  ).toBeVisible();
  // Everything else is locked while one sale's outcome is unknown: the
  // menu's other tabs («Усе на бірці» task list, P0-4).
  await expect(
    page.getByRole("button", { name: "Замовлення", exact: true }),
  ).toBeDisabled();
  lost = false;
  await checkKept(
    page.getByRole("button", { name: "Перевірити результат продажу" }),
    // The stubbed answer names no way, as one recorded before ways did.
    page.getByText("Разом 150,00 грн.", { exact: true }),
  );
  await expect(page.getByText("Продаж ще не підтверджено")).toHaveCount(0);
  // The journal replays the attempt it wrote down, under its own key, every
  // time.
  expect(keys.length).toBeGreaterThanOrEqual(2);
  expect(new Set(keys)).toEqual(new Set([keys[0]]));
  await expect(
    page.getByRole("button", { name: "Замовлення", exact: true }),
  ).toBeEnabled();
});

test("a store that reaches one sellable warehouse does not ask which", async ({
  page,
}) => {
  // Permitted by the sale API itself: the client may prefill when there is
  // exactly one reachable warehouse, and the server still never chooses.
  await page.route("**/api/v1/stock-locations?**", async (route) => {
    const response = await route.fetch();
    const rows = (await response.json()) as { id: string }[];
    await route.fulfill({
      response,
      json: rows.filter((row) => row.id === fixture.till_location_id),
    });
  });
  await stubStock(page, 4);
  await enter(page);
  // Nothing asked, nor said above the search: there is no choice to make
  // (redesign P0-2; «Усе на бірці» task list, P0-5).
  await expect(
    page.getByRole("combobox", { name: "Склад", exact: true }),
  ).toHaveCount(0);
  await expect(page.getByText(/^Склад: /)).toHaveCount(0);
  await expect(
    page.getByRole("searchbox", { name: "Знайти модель" }),
  ).toBeVisible();
  await tapSize(page, fixture.variant_id, fixture.size_id);
  // The line says it, under its name, in the basket's sheet (P0-5).
  const sheet = await basketSheet(page);
  await expect(sheet.locator(".line")).toHaveCount(1);
  await expect(sheet.locator(".line .line-place")).toHaveText(
    "Склад: Каса-склад",
  );
});
