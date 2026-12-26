import {
  alone,
  basketDone,
  basketSheet,
  changeStore,
  comeBack,
  confirmClose,
  test,
  expect,
  expectPlate,
  countTaps,
  expectSeries,
  expectStub,
  fillLine,
  fromPaper,
  grn,
  haptics,
  namedFromPaper,
  paperSheet,
  menu,
  more,
  openStore,
  ownStub,
  section,
  tapSize,
  waitsFor,
  tillWays,
  shortage,
  expectOneSticker,
  expectOwed,
  expectHeldLook,
  tokenColour,
  expectAsking,
  expectPressed,
  unrouted,
} from "./fixtures";
import type { Locator, Page, Request, Route } from "@playwright/test";
import { createHmac, randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";

/**
 * The server is unreachable (owner decisions, 2026-10-04 and 2026-10-07;
 * ADR-0013): the shop sells on paper and types it in once the server
 * answers.
 *
 * - Every screen says so in the owner's words when no answer came, and an
 *   error of the app's own code never does.
 * - A kept operation is checked by the phone itself: once when the server
 *   comes back, and once when the app is opened again — the identical
 *   attempt, never a new one, and never in a loop.
 * - A sale typed from paper carries the mark «продано під час збою», with
 *   who sold and the paper's time, and offers nothing that describes the
 *   shelf now. A live sale is untouched.
 * - A kept sale, debt payment or «Клієнт забрав» refused on resend says what
 *   to do with the customer's goods or money.
 *
 * The server is played with stubs, as `failures.spec.ts` does: its answers
 * are another part's work. Kyiv's clock, as the shops': "yesterday" on paper
 * is a day in the store's zone.
 */
test.use({ timezoneId: "Europe/Kyiv" });

const UNREACHABLE =
  "Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси.";
// What a place not read says while the server is silent: the owner's words
// whole stand once, in the paper banner (stage 2, orders task list, P0-3;
// В-ЗП1 (а)).
const SILENT = "Сервер не відповідає.";

/** The paper banner over every screen of a store while the server is silent. */
function paperBanner(page: Page): Locator {
  return page.getByRole("status", { name: "Сервер не відповідає" });
}

// A person nobody else's journey knows, signed in by stubs alone.
const telegramId = "777000222";
const ids = {
  organization: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c01",
  user: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c02",
  store: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c03",
  own: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c04",
  shared: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c05",
  variant: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c06",
  size: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c07",
  unknownSize: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c08",
  colleague: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c09",
  credit: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c0a",
  sale: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c0b",
};
const person = "Олена Шевчук";
const colleague = "Марина Коваль";
const saleKey = `birka:sale-pending:${ids.organization}:${ids.user}:${ids.store}`;
const creditKey = `birka:credit-pending:${ids.organization}:${ids.user}:${ids.store}`;
const orderKey = `birka:pending:${ids.organization}:${ids.user}:${ids.store}`;
const coat = "Пальто «Затишок»";

const me = {
  user_id: ids.user,
  organization_id: ids.organization,
  display_name: person,
  organization_permissions: [],
  stores: [
    {
      id: ids.store,
      name: "Подільський",
      code: "POD",
      state: "ACTIVE",
      state_since: null,
      permissions: [
        "sale:create",
        "sale:credit",
        "inventory:correct_during_sale",
        "inventory:report_missing_during_sale",
        "inventory:receive",
        "cash:close",
      ],
    },
  ],
};

function warehouse(id: string, name: string): object {
  return {
    id,
    name,
    code: name.toUpperCase(),
    is_active: true,
    can_sell: true,
    can_receive: true,
    damaged_returns: false,
  };
}

const stockItems = [
  {
    product_variant_id: ids.variant,
    size_id: ids.size,
    display_name: coat,
    size_label: "M",
    size_is_unknown: false,
    quantity: 3,
    reserved_quantity: 0,
    available_quantity: 3,
    suggested_price: "3000.00",
  },
  {
    product_variant_id: ids.variant,
    size_id: ids.unknownSize,
    display_name: coat,
    size_label: "?",
    size_is_unknown: true,
    quantity: 1,
    reserved_quantity: 0,
    available_quantity: 1,
    suggested_price: "3000.00",
  },
];

interface SaleBody {
  lines: { unit_price: string; quantity: number }[];
  payment_method?: string;
  outage?: { sold_by_user_id: string | null; sold_at: string | null };
  found_in_store?: unknown[];
}

/** The server's receipt for `body`, as `POST /sales` answers it. */
function receiptOf(body: SaleBody): object {
  const total = body.lines
    .reduce((sum, line) => sum + Number(line.unit_price) * line.quantity, 0)
    .toFixed(2);
  return {
    id: randomUUID(),
    store_id: ids.store,
    currency_code: "UAH",
    subtotal: total,
    discount_total: "0.00",
    total,
    items: body.lines.map((line) => ({
      ...line,
      id: randomUUID(),
      final_unit_price: line.unit_price,
      line_total: (Number(line.unit_price) * line.quantity).toFixed(2),
      display_name: `${coat} · M`,
    })),
    corrections: [],
    shortages: [],
    size_reclassifications: [],
    credit: null,
    payment_method: body.payment_method ?? null,
    outage: body.outage
      ? {
          sold_by_user_id: body.outage.sold_by_user_id,
          sold_by:
            body.outage.sold_by_user_id === ids.colleague ? colleague : null,
          // The store's wall clock, read back in the phone's zone: the same.
          sold_at: body.outage.sold_at ? `${body.outage.sold_at}:00` : null,
        }
      : null,
  };
}

/** The app opened from Telegram by the stubbed person; nothing is checked. */
function launch(): string {
  const fields = new URLSearchParams({
    auth_date: String(Math.floor(Date.now() / 1000)),
    user: `{"id":${telegramId},"first_name":"Олена"}`,
    hash: "0".repeat(64),
  });
  return `/#${new URLSearchParams({ tgWebAppData: fields.toString() }).toString()}`;
}

type Handler = (route: Route, request: Request) => Promise<void>;

/** Answers `path` under `/api/v1` (any query) with `handler`. */
async function on(page: Page, path: string, handler: Handler): Promise<void> {
  await page.route(
    (url) => url.pathname === `/api/v1${path}`,
    (route, request) => handler(route, request),
  );
}

/**
 * The whole server gone at once: from now on nothing under `/api/v1` gets an
 * answer, whatever the stubs say. Returns what was asked meanwhile, as
 * «GET /api/v1/…».
 */
async function gone(page: Page): Promise<string[]> {
  const asked: string[] = [];
  // Registered last, so it answers before every stub.
  await page.route("**/api/v1/**", async (route, request) => {
    asked.push(`${request.method()} ${new URL(request.url()).pathname}`);
    await route.abort("connectionreset");
  });
  return asked;
}

const drawer = {
  store_id: ids.store,
  store_name: "Подільський",
  store_state: "ACTIVE",
  last_close: {
    id: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c10",
    number: 1,
    business_day: "2026-10-01",
    closed_at: "2026-10-01T18:00:00Z",
    closed_by: colleague,
    mine: false,
  },
  next_is_opening: false,
  closed_today: false,
  may_close: true,
  movement_kinds: [],
  may_correct: false,
  movements: [],
  unclosed_days: [],
  reason_owed: null,
};

interface Server {
  /** Every `POST /sales`, with its key and body as sent. */
  sales: { key: string | null; body: string }[];
  /** How many times `/ready` was asked. */
  readies: number;
  /** What `POST /sales` answers next: a receipt, by default. */
  sale: (route: Route, body: SaleBody) => Promise<void>;
  /** What `/ready` answers. */
  ready: "503" | "html" | "ok";
  /** What the drawer read does: no answer, or the server's own error. */
  drawer: "ok" | "lost" | "error";
  /** What the till's stock read does: a captive portal's page answers it. */
  stock: "ok" | "lost" | "portal";
}

/** A captive portal's page, answering for the server with a 200. */
const portal = {
  status: 200,
  contentType: "text/html",
  body: "<html><body>Увійдіть у мережу Wi-Fi</body></html>",
};

/**
 * The server, stubbed: a seller of «Подільський» with the default rights,
 * one warehouse or two, and a readiness that says not ready until told.
 */
async function serve(
  page: Page,
  warehouses: object[] = [warehouse(ids.shared, "Спільний")],
): Promise<Server> {
  const server: Server = {
    sales: [],
    readies: 0,
    sale: async (route, body) => {
      await route.fulfill({ status: 201, json: receiptOf(body) });
    },
    ready: "503",
    drawer: "ok",
    stock: "ok",
  };
  // Anything not stubbed below is a mistake of the journey's.
  await page.route("**/api/v1/**", async (route) => {
    await route.fulfill({
      status: 404,
      json: { code: "NOT_FOUND", message: route.request().url() },
    });
  });
  await on(page, "/client-errors", async (route) => {
    await route.fulfill({ status: 204 });
  });
  await on(page, "/auth/telegram", async (route) => {
    await route.fulfill({ json: { access_token: "stubbed-session" } });
  });
  await on(page, "/me", async (route) => {
    await route.fulfill({ json: me });
  });
  await on(page, "/stock-locations", async (route) => {
    await route.fulfill({ json: warehouses });
  });
  await on(page, "/catalog/stock-options", async (route) => {
    if (server.stock === "lost") {
      await alone(route);
      await route.abort("connectionreset");
    } else if (server.stock === "portal") await route.fulfill(portal);
    else await route.fulfill({ json: { items: stockItems, has_more: false } });
  });
  await on(page, "/catalog/sizes", async (route) => {
    await route.fulfill({
      json: [{ size_id: ids.size, code: "M", system: "ALPHA" }],
    });
  });
  await on(page, `/stores/${ids.store}/sellers`, async (route) => {
    await route.fulfill({
      json: {
        sellers: [
          { user_id: ids.colleague, display_name: colleague },
          { user_id: ids.user, display_name: person },
        ],
      },
    });
  });
  await on(page, "/cash/drawer", async (route) => {
    if (server.drawer === "lost") {
      await alone(route);
      await route.abort("connectionreset");
    } else if (server.drawer === "error")
      // The server answered, with a fault of its own code.
      await route.fulfill({
        status: 500,
        headers: { "X-Request-ID": "7d1e5b20-4c3a-4f6e-9a8b-0c1d2e3f4a5b" },
        json: { code: "INTERNAL_ERROR", message: "Внутрішня помилка сервера." },
      });
    else await route.fulfill({ json: drawer });
  });
  await on(page, "/ready", async (route) => {
    server.readies += 1;
    if (server.ready === "ok")
      await route.fulfill({ json: { status: "ready" } });
    else if (server.ready === "html") await route.fulfill(portal);
    else
      await route.fulfill({
        status: 503,
        json: { status: "not_ready", reason: "database" },
      });
  });
  await on(page, "/sales", async (route, request) => {
    server.sales.push({
      key: await request.headerValue("Idempotency-Key"),
      body: request.postData() ?? "",
    });
    await server.sale(route, request.postDataJSON() as SaleBody);
  });
  return server;
}

/** The app, its store, and the till. */
async function openTill(page: Page): Promise<void> {
  await page.goto(launch());
  await openStore(page, /Подільський/);
  await page.getByRole("button", { name: "Продаж", exact: true }).click();
}

/** One coat of size M in the basket at 3 000,00 грн. */
async function basket(page: Page, size = ids.size): Promise<void> {
  await tapSize(page, ids.variant, size);
  await fillLine(page, { price: "3000" });
}

function pay(page: Page, label: string) {
  return page
    .getByRole("group", { name: "Продати — як платить покупець" })
    .getByRole("button", { name: label, exact: true });
}

/** A sale whose answer never comes: the seller pressed, the server is gone. */
async function soldWithNoAnswer(
  page: Page,
  server: Server,
  way = "Готівка",
): Promise<void> {
  server.sale = async (route) => {
    await route.abort("connectionreset");
  };
  await pay(page, way).click();
  await expect(
    page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
  ).toBeVisible();
}

/** «14:20» of the kept sale's `since`, as the phone shows it now — «учора
 * о 14:20» once the phone's clock is past its midnight (audit 2026-11-20,
 * frame P2-3). */
async function keptSince(page: Page): Promise<string> {
  return page.evaluate((key) => {
    const saved = JSON.parse(localStorage.getItem(key) ?? "{}") as {
      since?: string;
    };
    const since = new Date(saved.since ?? "");
    const time = since.toLocaleTimeString("uk-UA", {
      hour: "2-digit",
      minute: "2-digit",
    });
    return since.toDateString() === new Date().toDateString()
      ? time
      : `учора о ${time}`;
  }, saleKey);
}

/** Puts entries in the phone's storage, as an earlier visit left them. */
async function seed(
  page: Page,
  entries: Record<string, string>,
): Promise<void> {
  // Outside Telegram the app only asks to be opened from the bot.
  await page.goto("/");
  await page.evaluate((saved) => {
    for (const [key, value] of Object.entries(saved))
      localStorage.setItem(key, value);
  }, entries);
  await page.goto("about:blank");
}

/**
 * A kept command's check pressed while the server answers «not found»,
 * `before` of them already in a row — once, by the phone itself on opening,
 * by default: its words ask for a manager only at the third (owner
 * decision, 2026-10-19). `sent` counts what reached the server.
 */
async function thriceNotFound(
  check: Locator,
  sent: () => number,
  said: Locator,
  unconfirmed: string,
  before = 1,
): Promise<void> {
  const first = sent();
  for (let more = 1; more <= 3 - before; more += 1) {
    await check.click();
    await expect.poll(sent).toBe(first + more);
    await expect(check).toBeEnabled();
    await expect(said).toHaveText(
      before + more === 3
        ? `${unconfirmed} Зверніться до менеджера: нехай перевірить, чи записано.`
        : unconfirmed,
    );
  }
}

/** A sale kept on the phone by an earlier visit, its answer never heard. */
function keptSale(way: string): string {
  return JSON.stringify({
    key: randomUUID(),
    ambiguous: true,
    since: new Date(Date.now() - 30 * 60_000).toISOString(),
    body: {
      store_id: ids.store,
      command_id: randomUUID(),
      lines: [
        {
          product_variant_id: ids.variant,
          size_id: ids.size,
          source_location_id: ids.shared,
          quantity: 1,
          unit_price: "3000.00",
          discount_amount: "0.00",
        },
      ],
      found_in_store: [],
      missing_in_store: [],
      size_clarified: [],
      payment_method: way,
    },
  });
}

test("a kept sale the server answered, whose reading back failed, keeps the shared words: it is recorded (review, 2026-10-20)", async ({
  page,
}) => {
  const sale = randomUUID();
  const kept = JSON.parse(keptSale("CARD")) as Record<string, unknown>;
  await seed(page, {
    [saleKey]: JSON.stringify({ ...kept, acknowledged: true, saleId: sale }),
  });
  await serve(page);
  await on(page, `/sales/${sale}`, async (route) => {
    await route.fulfill({
      status: 500,
      headers: { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" },
      json: { code: "INTERNAL_ERROR", message: "Internal error" },
    });
  });
  await page.goto(launch());
  await openStore(page, /Подільський/);
  await expect(
    page.getByText(
      "Не вдалося виконати операцію. Спробуйте ще раз. Номер запиту: 5a6b7c8d.",
      { exact: true },
    ),
  ).toBeVisible();
  // The alert's words, not the banner's heading, which names it as before.
  await expect(
    page.getByRole("alert").filter({ hasText: /ще не підтверджено/ }),
  ).toHaveCount(0);
});

test("a kept sale a server fails to answer is still unconfirmed, and three «not found» in a row ask for a manager (owner decisions, 2026-10-19)", async ({
  page,
}) => {
  await seed(page, { [saleKey]: keptSale("CARD") });
  const server = await serve(page);
  let status = 500;
  server.sale = async (route) => {
    await route.fulfill({
      status,
      headers:
        status === 500
          ? { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" }
          : {},
      json: {
        code: status === 404 ? "NOT_FOUND" : "INTERNAL_ERROR",
        message: "Refused",
      },
    });
  };
  await page.goto(launch());
  await openStore(page, /Подільський/);
  const said = page.getByRole("alert");
  const unconfirmed =
    "Продаж ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться.";
  // Asked by itself on opening: a server's error, its number kept.
  await expect(said).toHaveText(`${unconfirmed} Номер запиту: 5a6b7c8d.`);
  const check = page.getByRole("button", {
    name: "Перевірити результат продажу",
  });
  status = 404;
  for (const asked of [2, 3]) {
    await check.click();
    await expect.poll(() => server.sales.length).toBe(asked);
    // Answered: the check is free again, and only then is it read.
    await expect(check).toBeEnabled();
    // Once and twice «not found»: still only unconfirmed.
    await expect(said).toHaveText(unconfirmed);
  }
  await check.click();
  await expect.poll(() => server.sales.length).toBe(4);
  await expect(check).toBeEnabled();
  // The third in a row: someone to look.
  await expect(said).toHaveText(
    `${unconfirmed} Зверніться до менеджера: нехай перевірить, чи записано.`,
  );
  // Any other answer begins the count again.
  status = 500;
  await check.click();
  await expect.poll(() => server.sales.length).toBe(5);
  await expect(check).toBeEnabled();
  await expect(said).toHaveText(`${unconfirmed} Номер запиту: 5a6b7c8d.`);
  status = 404;
  await check.click();
  await expect.poll(() => server.sales.length).toBe(6);
  await expect(check).toBeEnabled();
  await expect(said).toHaveText(unconfirmed);
});

test("a kept sale's «not found» count is kept when Telegram reopens the app: the third, across reopening, asks for a manager (owner decision, 2026-10-21)", async ({
  page,
}) => {
  await seed(page, { [saleKey]: keptSale("CARD") });
  const server = await serve(page);
  server.sale = async (route) => {
    await route.fulfill({
      status: 404,
      json: { code: "NOT_FOUND", message: "Refused" },
    });
  };
  await page.goto(launch());
  await openStore(page, /Подільський/);
  const said = page.getByRole("alert");
  const unconfirmed =
    "Продаж ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться.";
  // Asked by itself on opening, then by its button: twice «not found».
  await expect(said).toHaveText(unconfirmed);
  const check = page.getByRole("button", {
    name: "Перевірити результат продажу",
  });
  await check.click();
  await expect.poll(() => server.sales.length).toBe(2);
  await expect(check).toBeEnabled();
  await expect(said).toHaveText(unconfirmed);
  // Kept beside the sale, never in what is sent.
  const kept = await page.evaluate(
    (key) => JSON.parse(localStorage.getItem(key) ?? "{}") as unknown,
    saleKey,
  );
  expect(kept).toMatchObject({ misses: 2 });
  for (const sent of server.sales) expect(sent.body).not.toContain("misses");
  // Telegram closes the app and opens it again: the check it makes by
  // itself is the third in a row.
  await page.goto("about:blank");
  await page.goto(launch());
  await openStore(page, /Подільський/);
  await expect.poll(() => server.sales.length).toBe(3);
  await expect(said).toHaveText(
    `${unconfirmed} Зверніться до менеджера: нехай перевірить, чи записано.`,
  );
  // Each resend the same, byte for byte, under the same key.
  expect(
    new Set(server.sales.map((sent) => `${sent.key ?? ""}|${sent.body}`)).size,
  ).toBe(1);
});

test("a kept sale answered that the server did not take the request — a 400, or a 422 the shared words call «перевірте дані» — is still unconfirmed, in those words (owner decision, 2026-10-21)", async ({
  page,
}) => {
  await seed(page, { [saleKey]: keptSale("CARD") });
  const server = await serve(page);
  let status = 400;
  let reason: string | null = null;
  server.sale = async (route) => {
    await route.fulfill({
      status,
      headers: { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" },
      json: {
        code: status === 400 ? "BAD_REQUEST" : "VALIDATION_ERROR",
        message: "Refused",
        details: reason ? { reason } : {},
      },
    });
  };
  await page.goto(launch());
  await openStore(page, /Подільський/);
  const said = page.getByRole("alert");
  const notTaken =
    "Продаж ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі він не запишеться.";
  // A request's number is said for a server's own failure only.
  await expect(said).toHaveText(notTaken);
  const check = page.getByRole("button", {
    name: "Перевірити результат продажу",
  });
  status = 422;
  await check.click();
  await expect.poll(() => server.sales.length).toBe(2);
  await expect(check).toBeEnabled();
  await expect(said).toHaveText(notTaken);
  // A 422 with words of its own keeps them.
  reason = "CUSTOMER_PHONE";
  await check.click();
  await expect.poll(() => server.sales.length).toBe(3);
  await expect(check).toBeEnabled();
  await expect(said).toHaveText(
    "Телефон покупця має містити від 10 до 15 цифр.",
  );
  // Still kept: nothing proves it was not recorded.
  expect(
    await page.evaluate((key) => localStorage.getItem(key), saleKey),
  ).not.toBeNull();
});

test("a kept sale's banner says which sale it was: its sum and way, the part paid now, or no way for an attempt kept from before", async ({
  page,
}) => {
  const lost = async (route: Route): Promise<void> => {
    await route.abort("connectionreset");
  };
  const banner = page.locator("section.notice", {
    has: page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
  });
  const waits =
    "сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.";

  // A line answered «на місці лише 1» of two sells one.
  const short = JSON.parse(keptSale("CARD")) as {
    body: { lines: { quantity: number }[]; missing_in_store: unknown[] };
  };
  const [line] = short.body.lines;
  if (line) line.quantity = 2;
  short.body.missing_in_store = [{ line_index: 0, quantity: 1 }];
  await seed(page, { [saleKey]: JSON.stringify(short) });
  let server = await serve(page);
  server.sale = lost;
  await page.goto(launch());
  await openStore(page, /Подільський/);
  await expect(banner).toContainText(
    `Продаж на 3 000,00 грн · Картка — ${waits}`,
  );
  // Not the old words, which named neither.
  await expect(banner).not.toContainText("Нові операції заблоковано");

  // Paid in parts: the part paid now.
  const parts = JSON.parse(keptSale("TRANSFER")) as {
    body: Record<string, unknown>;
  };
  parts.body.credit = {
    customer_name: "Оксана Петренко",
    customer_phone: "+380 67 123 45 67",
    paid_now: "1000.00",
  };
  await unrouted(page);
  await seed(page, { [saleKey]: JSON.stringify(parts) });
  server = await serve(page);
  server.sale = lost;
  await page.goto(launch());
  await openStore(page, /Подільський/);
  await expect(banner).toContainText(
    `Продаж частинами, зараз 1 000,00 грн · Переказ — ${waits}`,
  );

  // Kept from before the way was asked: no way named.
  const old = JSON.parse(keptSale("CASH")) as {
    body: Record<string, unknown>;
  };
  delete old.body.payment_method;
  await unrouted(page);
  await seed(page, { [saleKey]: JSON.stringify(old) });
  server = await serve(page);
  server.sale = lost;
  await page.goto(launch());
  await openStore(page, /Подільський/);
  await expect(banner).toContainText(`Продаж на 3 000,00 грн — ${waits}`);
  // Its own lines, by the person's own phone, as before (G17).
  await expect(banner).toContainText("Запишіть цю операцію на папері");

  // Figures that do not read never break the banner: the way alone.
  const odd = JSON.parse(keptSale("CARD")) as {
    body: { lines: Record<string, unknown>[] };
  };
  const [oddLine] = odd.body.lines;
  if (oddLine) oddLine.unit_price = 3000;
  await unrouted(page);
  await seed(page, { [saleKey]: JSON.stringify(odd) });
  server = await serve(page);
  server.sale = lost;
  await page.goto(launch());
  await openStore(page, /Подільський/);
  await expect(banner).toContainText(`Продаж · Картка — ${waits}`);
});

test.describe("1. the seller is told to sell on paper", () => {
  test("at sign-in, for 503, 502, 504 and no answer at all: on the paper's banner, read as a status, never a refusal's red; «Спробувати ще раз» pressed keeps its look, its ring turning, and asks once (audit 2026-11-22, frame P2-1, P2-2)", async ({
    page,
  }) => {
    let answer: "502" | "503" | "504" | "lost" = "503";
    let held: Promise<void> | null = null;
    let asked = 0;
    await page.route("**/api/v1/auth/telegram", async (route) => {
      asked += 1;
      if (held) await held;
      if (answer === "lost") await route.abort("connectionreset");
      else if (answer === "503")
        // The server's own: its database does not answer (ADR-0013 §2).
        await route.fulfill({
          status: 503,
          headers: { "X-Request-ID": "3f9c2a7e-1b2c-4d5e-8f90-a1b2c3d4e5f6" },
          json: {
            code: "SERVER_UNAVAILABLE",
            message: "Сервер тимчасово недоступний.",
            details: { reason: "DATABASE" },
          },
        });
      // The edge's own: no body, no number.
      else await route.fulfill({ status: Number(answer) });
    });
    const paper = page.locator("section.banner-paper");
    const again = page.getByRole("button", { name: "Спробувати ще раз" });
    // The paper's words on the paper's banner, as in the store and on «Щось
    // пішло не так», in a status that stands with the screen; no alert.
    const said = async (): Promise<void> => {
      await expect(paper).toHaveText(UNREACHABLE);
      await expect(paper).toHaveAccessibleName("Сервер не відповідає");
      await expect(page.getByRole("status").filter({ has: paper })).toHaveCount(
        1,
      );
      await expect(page.getByRole("alert")).toHaveCount(0);
      await expect(page.getByText(UNREACHABLE)).toHaveCount(1);
    };
    // The status's children as it first stood: born empty, so its words
    // are heard as they come (a region born with its words is not read).
    await page.addInitScript(() => {
      const host = window as unknown as { bornWith?: number };
      new MutationObserver((records) => {
        for (const record of records)
          for (const node of record.addedNodes) {
            if (!(node instanceof Element) || host.bornWith !== undefined)
              continue;
            const status = node.matches('.before-store [role="status"]')
              ? node
              : node.querySelector('.before-store [role="status"]');
            if (status) host.bornWith = status.childElementCount;
          }
      }).observe(document, { childList: true, subtree: true });
    });
    await page.goto(launch());
    await expect(
      page.getByRole("heading", { name: "Вхід через Telegram" }),
    ).toBeVisible();
    await said();
    expect(
      await page.evaluate(
        () => (window as unknown as { bornWith?: number }).bornWith,
      ),
    ).toBe(0);
    for (const next of ["502", "504", "lost"] as const) {
      answer = next;
      const sent = asked;
      await again.click();
      // Answered: the screen stood meanwhile, its words said again.
      await expect.poll(() => asked).toBe(sent + 1);
      await expect(again).toBeEnabled();
      await said();
    }
    // Pressed, it keeps its look while the server is asked, the ring
    // turning before its words, the words still said; no second ask.
    let release = (): void => undefined;
    held = new Promise<void>((done) => {
      release = done;
    });
    const before = asked;
    await again.click();
    await expectPressed(again, "--link");
    await expectAsking(again, "Спробувати ще раз");
    await expect.poll(() => asked).toBe(before + 1);
    await again.click({ force: true });
    await said();
    release();
    held = null;
    await expect(again).toBeEnabled();
    await expect(again).not.toHaveClass(/\bpressed\b/);
    await expect(again.locator(".eyelet")).toHaveCount(0);
    await said();
    expect(asked).toBe(before + 1);
    // At 360 in both themes, the paper's banner the crash screen's: its
    // fill and its triangle.
    await page.setViewportSize({ width: 360, height: 640 });
    for (const scheme of ["light", "dark"] as const) {
      await page.emulateMedia({ colorScheme: scheme });
      await expect(paper).toHaveCSS(
        "background-color",
        await tokenColour(page, "--warning-bg"),
      );
      await expect(paper.locator(".banner-glyph svg")).toBeVisible();
    }
    await page.emulateMedia({ colorScheme: "light" });
  });

  test("at the till, whose stock read went unanswered, with «Спробувати ще раз»", async ({
    page,
  }) => {
    const server = await serve(page);
    server.stock = "lost";
    await openTill(page);
    const failed = page.getByRole("alert");
    // The place, «Сервер не відповідає.» and its retry; the owner's words
    // once, over the screen (stage 2, orders task list, P0-3).
    await expect(failed.locator("p")).toHaveText(SILENT);
    await expect(
      failed.getByRole("button", { name: "Спробувати ще раз" }),
    ).toBeVisible();
    await expect(paperBanner(page)).toHaveText(UNREACHABLE);
    await expect(paperBanner(page)).toHaveClass(/\bbanner-paper\b/);
    await expect(page.getByText(UNREACHABLE)).toHaveCount(1);
    // A warning's plate and its triangle, never a refusal's nor a debt's,
    // in both themes (stage 2, orders task list, P0-2).
    await expectPlate(failed, "unread");
    await page.emulateMedia({ colorScheme: "dark" });
    await expectPlate(failed, "unread", "dark");
    await page.emulateMedia({ colorScheme: "light" });

    server.stock = "ok";
    await failed.getByRole("button", { name: "Спробувати ще раз" }).click();
    await expect(
      page.getByRole("searchbox", { name: "Знайти модель" }),
    ).toBeVisible();
    // Answered: gone at once, and «Сервер знову відповідає» in its place.
    await expect(paperBanner(page)).toHaveCount(0);
    await expect(
      page.getByRole("region", { name: "Сервер знову відповідає" }),
    ).toBeVisible();
  });

  test("the paper banner stands over the till without covering its search or moving the menu (stage 2, orders task list, P0-3)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 360, height: 640 });
    const server = await serve(page);
    await openTill(page);
    await basket(page);
    const search = page.getByRole("searchbox", { name: "Знайти модель" });
    // The bottom menu, under the thumb: it stays where it was.
    const dock = page.getByRole("navigation", { name: "Розділи" });
    const before = await dock.boundingBox();
    server.stock = "lost";
    await search.fill("ко");
    await expect(paperBanner(page)).toHaveText(UNREACHABLE);
    await expect(page.getByText(UNREACHABLE)).toHaveCount(1);
    await expect(search).toBeInViewport();
    const banner = await paperBanner(page).boundingBox();
    const field = await search.boundingBox();
    expect((banner?.y ?? 0) + (banner?.height ?? 0)).toBeLessThanOrEqual(
      field?.y ?? 0,
    );
    expect(await dock.boundingBox()).toEqual(before);
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(360);
  });

  test("at the till, whose stock read a captive portal's page answered", async ({
    page,
  }) => {
    const server = await serve(page);
    server.stock = "portal";
    await openTill(page);
    const failed = page.getByRole("alert");
    await expect(failed.locator("p")).toHaveText(SILENT);
    await expect(paperBanner(page)).toHaveText(UNREACHABLE);
    await expect(failed).not.toContainText("Не вдалося виконати операцію");
    // The list unread: nothing to find up there (audit 2026-11-23, sale
    // P2-2).
    await expect(page.getByText("Кошик порожній")).toHaveCount(0);
  });

  test("three kept operations the phone cannot read: one refusal's plate, each said in it (stage 2, orders task list, P0-2)", async ({
    page,
  }) => {
    await seed(page, {
      [saleKey]: "{",
      [orderKey]: "{",
      [`birka:receipt-pending:${ids.organization}:${ids.user}:${ids.store}`]:
        "{",
    });
    await serve(page);
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const failed = page.getByRole("alert");
    await expect(failed).toHaveCount(1);
    // Each line in one form, the order's «операцію із замовленням», and
    // «Створення операцій зупинено.» once, last (audit 2026-11-23, frame
    // P2-3).
    await expect(failed.locator("p")).toHaveText([
      "Не вдалося прочитати збережену операцію із замовленням. Не очищайте дані застосунку; зверніться до менеджера.",
      "Не вдалося прочитати збережений продаж. Не очищайте дані застосунку; зверніться до менеджера.",
      "Не вдалося прочитати збережене приймання. Не очищайте дані застосунку; зверніться до менеджера.",
      "Створення операцій зупинено.",
    ]);
    await expectPlate(failed, "refused");
    await page.emulateMedia({ colorScheme: "dark" });
    await expectPlate(failed, "refused", "dark");
    await page.setViewportSize({ width: 360, height: 640 });
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(360);
  });

  test("one kept sale the phone cannot read: its line, then «Створення операцій зупинено.» (audit 2026-11-23, frame P2-3)", async ({
    page,
  }) => {
    await seed(page, { [saleKey]: "{" });
    await serve(page);
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const failed = page.getByRole("alert");
    await expect(failed).toHaveCount(1);
    await expect(failed.locator("p")).toHaveText([
      "Не вдалося прочитати збережений продаж. Не очищайте дані застосунку; зверніться до менеджера.",
      "Створення операцій зупинено.",
    ]);
  });

  test("a kept sale unread where «Перевірка каталогу» is open: its line alone, as that check is held by its own journal and the order's only; the order's unread too, «Створення операцій зупинено.» last (frame TZ, Д3; review of audit 2026-11-23)", async ({
    page,
  }) => {
    await seed(page, { [saleKey]: "{" });
    await serve(page);
    // A seller's own right: «Перевірка каталогу» in «Ще».
    await on(page, "/me", async (route) => {
      await route.fulfill({
        json: {
          ...me,
          stores: me.stores.map((store) => ({
            ...store,
            permissions: [...store.permissions, "catalog:confirm"],
          })),
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const failed = page.getByRole("alert").filter({
      hasText: "Не вдалося прочитати збережений продаж.",
    });
    await expect(failed.locator("p")).toHaveText([
      "Не вдалося прочитати збережений продаж. Не очищайте дані застосунку; зверніться до менеджера.",
    ]);
    // Written with the app closed, which keeps its own journals on leaving.
    await seed(page, { [orderKey]: "{" });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(failed.locator("p")).toHaveText([
      "Не вдалося прочитати збережену операцію із замовленням. Не очищайте дані застосунку; зверніться до менеджера.",
      "Не вдалося прочитати збережений продаж. Не очищайте дані застосунку; зверніться до менеджера.",
      "Створення операцій зупинено.",
    ]);
  });

  test("at «Каса», whose drawer read went unanswered, with how to close later", async ({
    page,
  }) => {
    const server = await serve(page);
    server.drawer = "lost";
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await section(page, "Каса");
    const failed = page.getByRole("alert");
    await expect(failed.locator("p").first()).toHaveText(SILENT);
    await expect(paperBanner(page)).toHaveText(UNREACHABLE);
    await expect(page.getByText(UNREACHABLE)).toHaveCount(1);
    await expectPlate(failed, "unread");
    await expect(failed).toContainText(
      "Касу зараз не закрити: сервер не відповідає. Перерахуйте гроші й запишіть суму для себе. Якщо сервер відповість сьогодні — спершу внесіть усе з паперу, потім закрийте касу; якщо ні — закриєте наступного вечора.",
    );
    await expect(
      page.getByRole("button", { name: "Закрити касу" }),
    ).toHaveCount(0);
  });

  test("not at «Каса» when the server answered its drawer read with its own error", async ({
    page,
  }) => {
    const server = await serve(page);
    server.drawer = "error";
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await section(page, "Каса");
    const failed = page.getByRole("alert");
    await expect(failed).toContainText(
      "Не вдалося виконати операцію. Спробуйте ще раз. Номер запиту: 7d1e5b20.",
    );
    await expect(failed).not.toContainText("Продавайте на папері");
    await expect(failed).not.toContainText("Касу зараз не закрити");
  });

  test("never for an error of the app's own code", async ({ page }) => {
    const server = await serve(page);
    await openTill(page);
    await basket(page);
    // An old web view's `crypto.randomUUID` that fails: a TypeError, as no
    // network is — and still not the connection's.
    await page.evaluate(() => {
      Object.defineProperty(crypto, "randomUUID", {
        configurable: true,
        value: () => {
          throw new TypeError("crypto.randomUUID is not a function");
        },
      });
    });
    await pay(page, "Готівка").click();
    const said = page.getByRole("alert");
    await expect(said).toHaveText(
      "Не вдалося виконати операцію. Спробуйте ще раз. Кошик збережено — нічого не продано.",
    );
    await expect(said).not.toContainText("Продавайте на папері");
    expect(server.sales).toHaveLength(0);
  });
});

test.describe("2. a kept sale is checked by the phone itself", () => {
  test("once the server is back: the same sale under the same key, the time it began to wait kept, and a captive portal's page is no answer", async ({
    page,
  }) => {
    await page.clock.install();
    const server = await serve(page);
    await openTill(page);
    await basket(page);
    await soldWithNoAnswer(page, server);
    const banner = page.locator("section.notice", {
      has: page.getByRole("heading", { name: /продаж/i }),
    });
    const since = await keptSince(page);
    await expect(banner).toContainText(
      `Чекає відповіді сервера з ${since}. Запишіть цю операцію на папері з позначкою «у телефоні — ${person}» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано».`,
    );

    // Ten seconds on, the phone asks whether the server is ready: not yet.
    await page.clock.fastForward("00:10");
    await expect.poll(() => server.readies).toBe(1);
    // Then every 20 s, never sooner: nineteen seconds on, still once.
    await page.waitForTimeout(300);
    await page.clock.runFor("00:19");
    await page.waitForTimeout(300);
    expect(server.readies).toBe(1);
    // A captive portal's 200 answers for the server: no answer either.
    server.ready = "html";
    await page.clock.runFor("00:01");
    await expect.poll(() => server.readies).toBe(2);
    // Two minutes later still: a time written again would show here.
    await page.clock.fastForward("02:00");
    await expect.poll(() => server.readies).toBe(3);
    expect(server.sales).toHaveLength(1);
    await expect(
      page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
    ).toBeVisible();

    // The server is back, and the phone hears it: the sale is resent with
    // no tap. Held on its way, so the banner can be read meanwhile.
    let release: () => void = () => undefined;
    const held = new Promise<void>((resolve) => {
      release = resolve;
    });
    server.sale = async (route, body) => {
      await held;
      await route.fulfill({ status: 201, json: receiptOf(body) });
    };
    server.ready = "ok";
    await page.evaluate(() => window.dispatchEvent(new Event("online")));
    await expect.poll(() => server.sales.length).toBe(2);
    await expect(banner).toContainText(
      `Чекає відповіді сервера з ${await keptSince(page)}.`,
    );
    release();
    await expect(
      page.getByRole("heading", { name: "Продаж записано один раз" }),
    ).toBeVisible();
    // Said once, with its way (redesign P1-4).
    await expect(
      page.getByText("Разом 3 000,00 грн готівкою.", {
        exact: true,
      }),
    ).toBeVisible();
    const [first, second] = server.sales;
    expect(second?.key).toBe(first?.key);
    expect(second?.body).toBe(first?.body);
    // The waiting time is the phone's own, beside the sale, never in it.
    expect(JSON.parse(first?.body ?? "{}")).not.toHaveProperty("since");
    expect(
      await page.evaluate((key) => localStorage.getItem(key), saleKey),
    ).toBeNull();

    // Settled: nothing more is sent, however long the phone waits.
    await page.clock.fastForward("01:00");
    await page.waitForTimeout(500);
    expect(server.sales).toHaveLength(2);
  });

  test("once per return: a resend answered with an error is not sent again", async ({
    page,
  }) => {
    const server = await serve(page);
    await openTill(page);
    await basket(page);
    await soldWithNoAnswer(page, server);

    // Back, but the resend meets a server error: an answer, so the server is
    // still reachable, and nothing is resent until it goes and comes back.
    server.sale = async (route) => {
      await route.fulfill({
        status: 500,
        json: { code: "INTERNAL_ERROR", message: "Внутрішня помилка сервера." },
      });
    };
    server.ready = "ok";
    await page.evaluate(() => window.dispatchEvent(new Event("online")));
    await expect.poll(() => server.sales.length).toBe(2);
    // Still unconfirmed, never «спробуйте ще раз» (owner decision,
    // 2026-10-19).
    await expect(
      page.getByText(
        "Продаж ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться.",
        { exact: true },
      ),
    ).toBeVisible();
    // More answers come: the app shown again reads the till anew, and the
    // phone says it is online. None of them is a return.
    const reads = page.waitForResponse((response) =>
      response.url().includes("/api/v1/catalog/stock-options"),
    );
    await page.evaluate(() => {
      document.dispatchEvent(new Event("visibilitychange", { bubbles: true }));
      window.dispatchEvent(new Event("online"));
    });
    await reads;
    await page.waitForTimeout(1500);
    expect(server.sales).toHaveLength(2);
    await expect(
      page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
    ).toBeVisible();

    // The whole server goes again, and the till's reads get no answer. Going
    // away is no return either: nothing is sent to a server that is gone.
    const asked = await gone(page);
    await page.evaluate(() => {
      document.dispatchEvent(new Event("visibilitychange", { bubbles: true }));
    });
    await expect
      .poll(() => asked)
      .toContain("GET /api/v1/catalog/stock-options");
    await page.waitForTimeout(1500);
    expect(asked).not.toContain("POST /api/v1/sales");
    expect(server.sales).toHaveLength(2);
  });

  test("asked while something is kept, even when the server was already gone before it was", async ({
    page,
  }) => {
    await page.clock.install();
    const server = await serve(page);
    await openTill(page);
    await basket(page);
    // The server goes before the press: a search typed reads the goods
    // anew, and gets no answer.
    server.stock = "lost";
    await page.getByRole("searchbox", { name: "Знайти модель" }).fill("ко");
    await expect(page.getByRole("alert")).toContainText(SILENT);
    expect(server.readies).toBe(0);

    // Now a sale is kept as well: the phone starts asking.
    await soldWithNoAnswer(page, server);
    await page.clock.fastForward("00:10");
    await expect.poll(() => server.readies).toBe(1);
  });

  test("never asked while nothing is kept, however long the server is gone", async ({
    page,
  }) => {
    await page.clock.install();
    const server = await serve(page);
    server.stock = "lost";
    await openTill(page);
    await expect(page.getByRole("alert")).toContainText(SILENT);
    await page.clock.fastForward("00:10");
    await page.clock.fastForward("01:00");
    await page.waitForTimeout(1000);
    expect(server.readies).toBe(0);
  });

  test("a sale kept before the waiting time was written down is given none", async ({
    page,
  }) => {
    const kept = JSON.parse(keptSale("CASH")) as { since?: string };
    delete kept.since;
    await seed(page, { [saleKey]: JSON.stringify(kept) });
    const server = await serve(page);
    // Checked by itself on opening, and held until the till has read its
    // stock: an answer after the resend's failure would be a return.
    let release: () => void = () => undefined;
    const held = new Promise<void>((resolve) => {
      release = resolve;
    });
    server.sale = async (route) => {
      await held;
      await route.abort("connectionreset");
    };
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("searchbox", { name: "Знайти модель" }),
    ).toBeVisible();
    await expect.poll(() => server.sales.length).toBe(1);
    // Still no answer: kept, with no time it would wrongly claim to wait
    // since.
    release();
    const check = page.getByRole("button", {
      name: "Перевірити результат продажу",
    });
    await expect(check).toBeEnabled();
    const banner = page.locator("section.notice", {
      has: page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
    });
    await expect(banner).toContainText(
      `Запишіть цю операцію на папері з позначкою «у телефоні — ${person}»`,
    );
    await expect(banner).not.toContainText("Чекає відповіді сервера");
    expect(
      await page.evaluate(
        (key) =>
          (JSON.parse(localStorage.getItem(key) ?? "{}") as { since?: string })
            .since,
        saleKey,
      ),
    ).toBeUndefined();
    expect(server.sales).toHaveLength(1);
  });

  test("once when the app is opened again, with no tap", async ({ page }) => {
    await seed(page, { [saleKey]: keptSale("CASH") });
    const server = await serve(page);
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Продаж записано один раз" }),
    ).toBeVisible();
    await page.waitForTimeout(500);
    expect(server.sales).toHaveLength(1);
    expect(
      await page.evaluate((key) => localStorage.getItem(key), saleKey),
    ).toBeNull();
  });

  test("a card sale it confirms says not to charge the card twice", async ({
    page,
  }) => {
    await seed(page, { [saleKey]: keptSale("CARD") });
    const server = await serve(page);
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const confirmed = page.locator("section.notice", {
      has: page.getByRole("heading", { name: "Продаж записано один раз" }),
    });
    await expect(confirmed).toContainText(
      "Разом 3 000,00 грн карткою. Якщо картку ще не провели — проведіть на терміналі 3 000,00 грн. Якщо вже провели, поки сервер не відповідав, — не проводьте вдруге.",
    );
    await expect(confirmed).not.toContainText(
      /Проведіть на терміналі 3\s000,00\sгрн\./,
    );
    expect(server.sales).toHaveLength(1);
  });

  test("inside Telegram a kept sale the phone confirms by itself on opening is felt once, a success; the till left and come back to, nothing more (audit 2026-11-24, sale P2-1)", async ({
    page,
  }) => {
    await seed(page, { [saleKey]: keptSale("CASH") });
    const felt = await haptics(page);
    const server = await serve(page);
    await page.goto(`${launch()}&tgWebAppVersion=8.0`);
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Продаж записано один раз" }),
    ).toBeVisible();
    const success = { type: "notification", notification_type: "success" };
    const told = async (): Promise<unknown[]> =>
      (await felt()).filter(
        (one) => (one as { type?: string }).type === "notification",
      );
    await expect.poll(told).toEqual([success]);
    expect(server.sales).toHaveLength(1);
    await more(page);
    await menu(page)
      .getByRole("button", { name: "Продаж", exact: true })
      .click();
    await expect(
      page.getByRole("heading", { name: "Продаж записано один раз" }),
    ).toBeVisible();
    expect(await told()).toEqual([success]);
  });

  test("inside Telegram a kept sale checked with no answer is felt as nothing; confirmed — by «Перевірити результат продажу», or by the phone first — once, a success (audit 2026-11-24, sale P2-1)", async ({
    page,
  }) => {
    await seed(page, { [saleKey]: keptSale("CASH") });
    const felt = await haptics(page);
    const server = await serve(page);
    // The phone's own checks go unanswered until the button is pressed.
    let lost = true;
    server.sale = async (route, body) => {
      if (lost) await route.abort("failed");
      else await route.fulfill({ status: 201, json: receiptOf(body) });
    };
    await page.goto(`${launch()}&tgWebAppVersion=8.0`);
    await openStore(page, /Подільський/);
    const check = page
      .getByRole("button", { name: "Перевірити результат продажу" })
      .first();
    await expect.poll(() => server.sales.length).toBeGreaterThan(0);
    await expect(check).toBeEnabled();
    const told = async (): Promise<unknown[]> =>
      (await felt()).filter(
        (one) => (one as { type?: string }).type === "notification",
      );
    expect(await told()).toEqual([]);
    // Pressed — unless the phone, its reads answered, checks it by itself
    // first: either way it is confirmed once, and felt once.
    lost = false;
    const settled = page
      .getByRole("heading", { name: "Продаж записано один раз" })
      .first();
    const pressed = check.click().catch(() => undefined);
    await Promise.race([pressed, settled.waitFor()]);
    await expect(settled).toBeVisible();
    const success = { type: "notification", notification_type: "success" };
    await expect.poll(told).toEqual([success]);
    await page.waitForTimeout(500);
    expect(await told()).toEqual([success]);
  });

  test("a card sale in parts it confirms says not to charge the part paid now twice", async ({
    page,
  }) => {
    const kept = JSON.parse(keptSale("CARD")) as {
      body: Record<string, unknown>;
    };
    kept.body.credit = {
      customer_name: "Оксана Петренко",
      customer_phone: "+380 67 123 45 67",
      paid_now: "1000.00",
    };
    await seed(page, { [saleKey]: JSON.stringify(kept) });
    const server = await serve(page);
    server.sale = async (route, body) => {
      await route.fulfill({
        status: 201,
        json: {
          ...receiptOf(body),
          credit: {
            credit_id: ids.credit,
            paid_now: "1000.00",
            owed: "2000.00",
          },
        },
      });
    };
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const confirmed = page.locator("section.notice", {
      has: page.getByRole("heading", { name: "Продаж записано один раз" }),
    });
    await expect(confirmed).toContainText(
      "Оплата частинами: сплачено зараз 1 000,00 грн карткою, покупець винен 2 000,00 грн. Якщо картку ще не провели — проведіть на терміналі 1 000,00 грн. Якщо вже провели, поки сервер не відповідав, — не проводьте вдруге.",
    );
    await expect(confirmed).not.toContainText(/Проведіть на терміналі/);
    expect(server.sales).toHaveLength(1);
  });
});

test.describe("3. a kept sale refused on resend settles the phone", () => {
  for (const refusal of [
    {
      name: "goods gone from the ledger",
      status: 409,
      json: {
        code: "INSUFFICIENT_STOCK",
        message: "Insufficient stock",
        details: {
          location_id: ids.shared,
          product_variant_id: ids.variant,
          size_id: ids.size,
          requested: 1,
          available: 0,
          correctable: true,
          reserved: false,
          recorded: false,
        },
      },
      reason:
        "цього товару вже немає в обліку — спершу попросіть менеджера виправити залишок",
    },
    {
      // A manager decides about the order, never the balance (owner
      // decision, 2026-10-07).
      name: "units reserved for an order meanwhile",
      status: 409,
      json: {
        code: "INSUFFICIENT_STOCK",
        message: "Insufficient stock",
        details: {
          location_id: ids.shared,
          product_variant_id: ids.variant,
          size_id: ids.size,
          requested: 1,
          available: 0,
          correctable: false,
          reserved: true,
          recorded: false,
        },
      },
      reason:
        "частина цих одиниць у резерві замовлення — спершу менеджер має вирішити із замовленням",
    },
    {
      // A conflict the till knows no more of: not «спробуйте ще раз», the
      // basket being gone (sale-slice TZ, P2-4).
      name: "a conflict the server names no more of",
      status: 409,
      json: {
        code: "CONFLICT",
        message: "Conflict",
        details: { recorded: false },
      },
      reason: "дані змінилися, поки сервер не відповідав",
    },
    {
      name: "too few coats of no size to clarify",
      status: 422,
      json: {
        code: "VALIDATION_ERROR",
        message: "Request failed validation",
        details: {
          reason: "SIZE_NOT_KNOWN_SHORT",
          available: 0,
          recorded: false,
        },
      },
      reason:
        "одиниць цієї моделі з невідомим розміром на складі менше, ніж треба уточнити (є 0 шт.). Зменшіть кількість або продайте як «розмір невідомий»",
    },
  ])
    test(`${refusal.name}: said, and nothing sold later`, async ({ page }) => {
      const server = await serve(page);
      await openTill(page);
      await basket(page);
      await soldWithNoAnswer(page, server);

      server.sale = async (route) => {
        await route.fulfill({ status: refusal.status, json: refusal.json });
      };
      await page
        .getByRole("button", { name: "Перевірити результат продажу" })
        .click();
      await expect(
        page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
      ).toHaveCount(0);
      await expect(
        page.getByText(
          `Продаж не записано (${refusal.reason}). Якщо товар віддали покупцю — внесіть його з паперу з позначкою «Вношу продаж з паперу». Кошик треба зібрати знову.`,
        ),
      ).toBeVisible();
      await expect(
        page.getByText("Перевірте товар, кількість і ціну."),
      ).toHaveCount(0);
      expect(
        await page.evaluate((key) => localStorage.getItem(key), saleKey),
      ).toBeNull();
      // Settled: nothing holds the phone. Its person has one store, so its
      // sections say so (redesign P0-1).
      await expect(
        page.getByRole("button", { name: "Продаж", exact: true }),
      ).toBeEnabled();

      // The goods come in later, and the server comes back: the refused sale
      // is never sold.
      server.sale = async (route, body) => {
        await route.fulfill({ status: 201, json: receiptOf(body) });
      };
      server.ready = "ok";
      await page.evaluate(() => window.dispatchEvent(new Event("online")));
      await page.waitForTimeout(1000);
      expect(server.sales).toHaveLength(2);
    });

  test("inside Telegram a kept sale refused on its check is felt as its warning alone: the refusal said, never buzzed (audit 2026-11-24, sale P2-1)", async ({
    page,
  }) => {
    const felt = await haptics(page);
    const server = await serve(page);
    await page.goto(`${launch()}&tgWebAppVersion=8.0`);
    await openStore(page, /Подільський/);
    await page.getByRole("button", { name: "Продаж", exact: true }).click();
    await basket(page);
    await soldWithNoAnswer(page, server);
    const told = async (): Promise<unknown[]> =>
      (await felt()).filter(
        (one) => (one as { type?: string }).type === "notification",
      );
    const warning = { type: "notification", notification_type: "warning" };
    await expect.poll(told).toEqual([warning]);

    server.sale = async (route) => {
      await route.fulfill({
        status: 409,
        json: {
          code: "CONFLICT",
          message: "Conflict",
          details: { recorded: false },
        },
      });
    };
    await page
      .getByRole("button", { name: "Перевірити результат продажу" })
      .click();
    await expect(
      page.getByText(
        "Продаж не записано (дані змінилися, поки сервер не відповідав). Якщо товар віддали покупцю — внесіть його з паперу з позначкою «Вношу продаж з паперу». Кошик треба зібрати знову.",
      ),
    ).toBeVisible();
    await page.waitForTimeout(500);
    expect(await told()).toEqual([warning]);
  });
});

test("4. an offline phone never leaves «Спробувати ще раз» waiting, and reads again by itself once online", async ({
  page,
  context,
}) => {
  const server = await serve(page, [
    warehouse(ids.own, "Свій"),
    warehouse(ids.shared, "Спільний"),
  ]);
  await openTill(page);
  // Both warehouses at once, nothing chosen (P0-5).
  const goods = page.getByRole("searchbox", { name: "Знайти модель" });
  await expect(goods).toBeVisible();
  // Vite's development client reloads the whole page when its socket comes
  // back: this tells a page read again by itself from a page loaded anew.
  await page.evaluate(() => Object.assign(window, { samePage: 1 }));

  // The web view says it is offline, and nothing reaches the server: the
  // stubs answer whatever the browser's state, so they are told too.
  await context.setOffline(true);
  server.stock = "lost";
  // A search typed: the goods read anew.
  await goods.fill("ко");
  const failed = page.getByRole("alert");
  await expect(failed).toContainText(SILENT, { timeout: 3000 });
  await failed.getByRole("button", { name: "Спробувати ще раз" }).click();
  await expect(failed).toContainText(SILENT, { timeout: 3000 });
  await expect(page.getByText("Завантажуємо товари…")).toHaveCount(0);

  server.stock = "ok";
  await context.setOffline(false);
  await expect(goods).toBeVisible();
  expect(
    await page.evaluate(
      () => (window as unknown as { samePage?: number }).samePage,
    ),
  ).toBe(1);
});

test("5. a live sale is untouched: no switch ticked, no mark sent, the three ways", async ({
  page,
}) => {
  const server = await serve(page);
  await openTill(page);
  await expect(page.getByLabel("Вношу продаж з паперу")).not.toBeChecked();
  await expect(page.getByText("Режим: продаж з паперу")).toHaveCount(0);
  await basket(page);
  const ways = page
    .getByRole("group", { name: "Продати — як платить покупець" })
    .getByRole("button");
  await expect(ways).toHaveText(["Готівка", "Картка", "Переказ"]);
  await pay(page, "Картка").click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  const [sent] = server.sales;
  expect(JSON.parse(sent?.body ?? "{}")).not.toHaveProperty("outage");
  await expect(page.getByText("Продано під час збою")).toHaveCount(0);
  await expect(page.getByText(/Проведіть на терміналі/)).toBeVisible();
});

test("6. a sale typed from paper carries the mark, says who sold and from where, and the next one keeps the mode but not the time", async ({
  page,
}) => {
  const server = await serve(page);
  await openTill(page);
  await fromPaper(page);
  await expect(
    page.getByRole("heading", { name: "Режим: продаж з паперу" }),
  ).toBeVisible();
  await expect(
    page.getByText(
      "Продаж позначать «продано під час збою». Він увійде в сьогоднішні продажі й у касу до наступного закриття.",
    ),
  ).toBeVisible();
  // Who sold it, in «З паперу» (stage 2, orders task list, P0-4).
  await namedFromPaper(page, colleague);
  await page.getByLabel("Час з паперу").fill("19:40");
  await page.getByLabel("Це було вчора").check();
  await basket(page);
  await expect(pay(page, "З паперу · Картка")).toBeVisible();
  await expect(
    page.getByText(`Продавець: ${colleague} · склад: Спільний`),
  ).toBeVisible();
  await expect(
    page.getByText(
      "Оплату взяли під час збою: натисніть, як оплатили. На терміналі нічого не проводьте.",
    ),
  ).toBeVisible();
  await pay(page, "З паперу · Картка").click();

  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  const yesterday = await page.evaluate(() => {
    const at = new Date();
    at.setDate(at.getDate() - 1);
    return `${String(at.getFullYear())}-${String(at.getMonth() + 1).padStart(2, "0")}-${String(at.getDate()).padStart(2, "0")}`;
  });
  const body = JSON.parse(server.sales[0]?.body ?? "{}") as SaleBody;
  expect(body.outage).toEqual({
    sold_by_user_id: ids.colleague,
    sold_at: `${yesterday}T19:40`,
  });
  expect(body.payment_method).toBe("CARD");
  const [, month = "", day = ""] = yesterday.split("-");
  await expect(
    page.getByText(
      `Продано під час збою · продавець: ${colleague} · за папером ${day}.${month}, 19:40`,
    ),
  ).toBeVisible();
  await expectStub(page, {
    way: "Картка",
    say: "Оплату провели під час збою, на терміналі не проводьте ще раз.",
  });
  await expectOneSticker(page.locator(".stub-head"));
  await expect(page.getByText(/Проведіть на терміналі/)).toHaveCount(0);

  // The next paper sale of the series: the mode and who sold stay, the
  // paper's time and «вчора» do not.
  await page.getByRole("button", { name: "Новий продаж" }).click();
  await expect(
    page.getByRole("heading", { name: "Режим: продаж з паперу" }),
  ).toBeVisible();
  await expectSeries(page, "Сервер не відповідав", `Продавець: ${colleague}`);
  await expect(page.getByLabel("Час з паперу")).toHaveValue("");
  await expect(page.getByLabel("Це було вчора")).toHaveCount(0);
  await basket(page);
  await pay(page, "З паперу · Готівка").click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  expect(
    (JSON.parse(server.sales[1]?.body ?? "{}") as SaleBody).outage,
  ).toEqual({ sold_by_user_id: ids.colleague, sold_at: null });
});

test("6a. who sold, refused as no longer one of the store's: «З паперу» reads who may be named again and stops offering her, the basket kept, and pressed again nobody named is sent (rehearsal 2026-12-13)", async ({
  page,
}) => {
  const server = await serve(page);
  // Taken out of the store after the till read who may be named.
  let left = false;
  let reads = 0;
  await on(page, `/stores/${ids.store}/sellers`, async (route) => {
    reads += 1;
    await route.fulfill({
      json: {
        sellers: [
          ...(left
            ? []
            : [{ user_id: ids.colleague, display_name: colleague }]),
          { user_id: ids.user, display_name: person },
        ],
      },
    });
  });
  server.sale = async (route, body) => {
    const mark = body.outage as { sold_by_user_id: string };
    await route.fulfill({
      status: 422,
      json: {
        code: "VALIDATION_ERROR",
        message: "Whoever is named as having sold may not sell in this store",
        details: {
          reason: "OUTAGE_SELLER_UNKNOWN",
          sold_by_user_id: mark.sold_by_user_id,
        },
      },
    });
  };
  await openTill(page);
  await fromPaper(page, undefined, false, colleague);
  await expectSeries(page, "Сервер не відповідав", `Продавець: ${colleague}`);
  await basket(page);
  left = true;
  const before = reads;
  await pay(page, "З паперу · Готівка").click();
  await expect(
    page.getByText(
      "Цієї людини немає серед продавців магазину. Оберіть іншу або залиште «не вказано». Кошик збережено — нічого не продано.",
    ),
  ).toBeVisible();
  // Read again once: she is gone from the series' row, the line over the
  // ways and the sheet; until the app was opened again she stayed offered.
  await expect.poll(() => reads).toBe(before + 1);
  await expectSeries(page, "Сервер не відповідав", "Продавець: не вказано");
  await expect(
    page.getByText("Продавець: не вказано · склад: Спільний", { exact: true }),
  ).toBeVisible();
  const sheet = await paperSheet(page);
  const who = sheet.getByRole("group", { name: "Хто продав" });
  await expect(
    who.getByRole("radio", { name: colleague, exact: true }),
  ).toHaveCount(0);
  await expect(who.getByRole("radio", { name: "Не вказано" })).toBeChecked();
  await expect(
    who.getByRole("radio", { name: person, exact: true }),
  ).toBeVisible();
  await sheet.getByRole("button", { name: "Готово" }).click();

  // Pressed again: nobody named is sent, and the sale is recorded.
  server.sale = async (route, body) => {
    await route.fulfill({ status: 201, json: receiptOf(body) });
  };
  await pay(page, "З паперу · Готівка").click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  expect(server.sales).toHaveLength(2);
  expect(
    (JSON.parse(server.sales[1]?.body ?? "{}") as SaleBody).outage,
  ).toEqual({ sold_by_user_id: null, sold_at: null });
});

test("6a, kept. who sold, refused on a kept sale's check as no longer one of the store's: who may be named is read again, and the till left empty no longer offers her; sold again, nobody named is sent (2026-12-13)", async ({
  page,
}) => {
  const server = await serve(page);
  let left = false;
  let reads = 0;
  await on(page, `/stores/${ids.store}/sellers`, async (route) => {
    reads += 1;
    await route.fulfill({
      json: {
        sellers: [
          ...(left
            ? []
            : [{ user_id: ids.colleague, display_name: colleague }]),
          { user_id: ids.user, display_name: person },
        ],
      },
    });
  });
  // The first answer is the server's own failure: kept on the phone, the
  // server not down, so it is checked only on its button.
  server.sale = async (route) => {
    await route.fulfill({
      status: 500,
      json: { code: "INTERNAL_ERROR", message: "Internal error", details: {} },
    });
  };
  await openTill(page);
  await fromPaper(page, undefined, false, colleague);
  await basket(page);
  await pay(page, "З паперу · Готівка").click();
  await expect(
    page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
  ).toBeVisible();
  left = true;
  server.sale = async (route, body) => {
    const mark = body.outage as { sold_by_user_id: string };
    await route.fulfill({
      status: 422,
      json: {
        code: "VALIDATION_ERROR",
        message: "Whoever is named as having sold may not sell in this store",
        details: {
          reason: "OUTAGE_SELLER_UNKNOWN",
          sold_by_user_id: mark.sold_by_user_id,
          recorded: false,
        },
      },
    });
  };
  const before = reads;
  await page
    .getByRole("button", { name: "Перевірити результат продажу" })
    .click();
  await expect(
    page.getByText(
      "Продаж не записано (цієї людини немає серед продавців магазину. Оберіть іншу або залиште «не вказано»). Якщо товар віддали покупцю — внесіть його з паперу з позначкою «Вношу продаж з паперу». Кошик треба зібрати знову.",
    ),
  ).toBeVisible();
  await expect.poll(() => reads).toBeGreaterThan(before);
  await expectSeries(page, "Сервер не відповідав", "Продавець: не вказано");
  const sheet = await paperSheet(page);
  const who = sheet.getByRole("group", { name: "Хто продав" });
  await expect(
    who.getByRole("radio", { name: colleague, exact: true }),
  ).toHaveCount(0);
  await expect(who.getByRole("radio", { name: "Не вказано" })).toBeChecked();
  await sheet.getByRole("button", { name: "Готово" }).click();

  // The basket gathered again and sold: nobody named is sent.
  server.sale = async (route, body) => {
    await route.fulfill({ status: 201, json: receiptOf(body) });
  };
  await basket(page);
  await pay(page, "З паперу · Готівка").click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  expect(server.sales).toHaveLength(3);
  expect(
    (JSON.parse(server.sales[1]?.body ?? "{}") as SaleBody).outage,
  ).toEqual({ sold_by_user_id: ids.colleague, sold_at: null });
  expect(
    (JSON.parse(server.sales[2]?.body ?? "{}") as SaleBody).outage,
  ).toEqual({ sold_by_user_id: null, sold_at: null });
});

test("6b. the series ends when the switch is unticked, and when the store is left", async ({
  page,
}) => {
  await serve(page);
  // A second store to leave for: one store has nothing to change to
  // (redesign P0-1).
  await page.route("**/api/v1/me", async (route) => {
    await route.fulfill({
      json: {
        ...me,
        stores: [
          ...me.stores,
          {
            id: "6a3c1f0e-0000-4000-8000-0000000000c3",
            name: "Ринок",
            code: "RIN",
            state: "ACTIVE",
            state_since: null,
            permissions: [],
          },
        ],
      },
    });
  });
  await openTill(page);
  const paper = page.getByLabel("Вношу продаж з паперу");
  await fromPaper(page, undefined, false, colleague);
  // Unticked and ticked again: a new series — its paper said anew, nobody
  // named yet («Не вказано» first and chosen, В-ЗП5 (а)).
  await paper.uncheck();
  await paper.check();
  const sheet = await paperSheet(page);
  await expect(
    sheet.getByRole("radio", { name: "Сервер не відповідав" }),
  ).not.toBeChecked();
  const who = sheet.getByRole("group", { name: "Хто продав" });
  await expect(who.getByRole("radio").first()).toHaveAccessibleName(
    "Не вказано",
  );
  await expect(who.getByRole("radio").first()).toBeChecked();

  // Leaving the store ends the series: back at its till, the switch is off.
  await sheet.getByRole("radio", { name: "Сервер не відповідав" }).check();
  await who.getByRole("radio", { name: colleague, exact: true }).check();
  await sheet.getByRole("button", { name: "Готово" }).click();
  await changeStore(page);
  await openStore(page, /Подільський/);
  await page.getByRole("button", { name: "Продаж", exact: true }).click();
  await expect(
    page.getByRole("searchbox", { name: "Знайти модель" }),
  ).toBeVisible();
  await expect(paper).not.toBeChecked();
  await expect(
    page.getByRole("heading", { name: "Режим: продаж з паперу" }),
  ).toHaveCount(0);
});

test("6d. a series typed from paper: its first sale in 7 taps and its time, each next in 3 and its time (stage 2, orders task list, P0-4)", async ({
  page,
}) => {
  const server = await serve(page);
  await openTill(page);
  const taps = await countTaps(page);
  // The switch: «З паперу» in the same tap — which paper, who sold,
  // «Готово».
  await page.getByLabel("Вношу продаж з паперу").click();
  const sheet = page.getByRole("dialog", { name: "З паперу" });
  await expect(sheet).toHaveAttribute("data-ready", "");
  await sheet.getByRole("radio", { name: "Сервер не відповідав" }).click();
  await sheet.getByRole("radio", { name: colleague, exact: true }).click();
  await sheet.getByRole("button", { name: "Готово" }).click();
  await page.getByLabel("Час з паперу").fill("19:40");
  await tapSize(page, ids.variant, ids.size);
  await pay(page, "З паперу · Готівка").click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  const first = await taps();
  expect(first).toBeLessThanOrEqual(7);
  // The next: the series said, only the sale and its time.
  await page.getByRole("button", { name: "Новий продаж" }).click();
  await page.getByLabel("Час з паперу").fill("19:55");
  await tapSize(page, ids.variant, ids.size);
  await pay(page, "З паперу · Готівка").click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  expect((await taps()) - first).toBe(3);
  const marks = server.sales.map(
    (sale) => (JSON.parse(sale.body) as SaleBody).outage,
  );
  expect(marks).toEqual([
    {
      sold_by_user_id: ids.colleague,
      sold_at: expect.stringMatching(/T19:40$/) as string,
    },
    {
      sold_by_user_id: ids.colleague,
      sold_at: expect.stringMatching(/T19:55$/) as string,
    },
  ]);
});

test("6c. a paper time with no «вчора» is today's, and «вчора» goes with a cleared time", async ({
  page,
}) => {
  const server = await serve(page);
  await openTill(page);
  await fromPaper(page);
  const time = page.getByLabel("Час з паперу");
  const yesterday = page.getByLabel("Це було вчора");
  await time.fill("00:05");
  await yesterday.check();
  // The time cleared and typed again: «вчора» is asked anew, unticked.
  await time.fill("");
  await expect(yesterday).toHaveCount(0);
  await time.fill("00:05");
  await expect(yesterday).not.toBeChecked();
  await basket(page);
  await pay(page, "З паперу · Готівка").click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  const today = await page.evaluate(() => {
    const at = new Date();
    return `${String(at.getFullYear())}-${String(at.getMonth() + 1).padStart(2, "0")}-${String(at.getDate()).padStart(2, "0")}`;
  });
  expect(
    (JSON.parse(server.sales[0]?.body ?? "{}") as SaleBody).outage,
  ).toEqual({ sold_by_user_id: null, sold_at: `${today}T00:05` });
});

test("6d. the pay buttons name the basket's warehouses: the one its coat leaves from, then both", async ({
  page,
}) => {
  const server = await serve(page, [
    warehouse(ids.own, "Свій"),
    warehouse(ids.shared, "Спільний"),
  ]);
  // The coat at each, a cell each (P0-5).
  await on(page, "/catalog/stock-options", async (route) => {
    const [first] = stockItems;
    await route.fulfill({
      json: {
        items: [
          { ...first, location_id: ids.own },
          { ...first, location_id: ids.shared },
        ],
        has_more: false,
      },
    });
  });
  await openTill(page);
  await fromPaper(page);
  await tapSize(page, ids.variant, ids.size, ids.own);
  await fillLine(page, { price: "3000" });
  // Both listed: the coat leaves from «Свій».
  await expect(
    page.getByText("Продавець: не вказано · склад: Свій", { exact: true }),
  ).toBeVisible();
  // A second coat from the other: both named.
  await tapSize(page, ids.variant, ids.size, ids.shared);
  await fillLine(page, { price: "3000" });
  await expect(
    page.getByText("Продавець: не вказано · склади: Свій, Спільний", {
      exact: true,
    }),
  ).toBeVisible();
  await pay(page, "З паперу · Готівка").click();
  await expect(
    page.getByRole("heading", { name: "Продаж записано" }),
  ).toBeVisible();
  const body = JSON.parse(server.sales[0]?.body ?? "{}") as {
    lines: { source_location_id: string }[];
  };
  expect(body.lines.map((line) => line.source_location_id)).toEqual([
    ids.own,
    ids.shared,
  ]);
});

test.describe("7. a paper sale refused on stock offers no way around it", () => {
  const offers = [
    /Товар на місці/,
    /На полиці немає жодної/,
    /На місці фактично є/,
    /Розмір з етикетки — продати як/,
  ];

  for (const shortfall of [
    {
      correctable: true,
      reserved: false,
      said: "Цього товару вже немає в обліку — продаж з паперу не записано. Попросіть менеджера спершу виправити залишок, потім внесіть цей продаж ще раз. Кошик збережено — нічого не продано.",
    },
    {
      correctable: false,
      reserved: false,
      said: "Цього товару вже немає в обліку — продаж з паперу не записано. Попросіть менеджера спершу виправити залишок, потім внесіть цей продаж ще раз. Кошик збережено — нічого не продано.",
    },
    {
      correctable: false,
      reserved: true,
      said: "Частина цих одиниць у резерві замовлення — продаж з паперу не записано. Менеджер має вирішити із замовленням, потім внесіть цей продаж ще раз. Кошик збережено — нічого не продано.",
    },
  ])
    test(`correctable ${String(shortfall.correctable)}, reserved ${String(shortfall.reserved)}`, async ({
      page,
    }) => {
      const server = await serve(page);
      server.sale = async (route) => {
        await route.fulfill({
          status: 409,
          json: {
            code: "INSUFFICIENT_STOCK",
            message: "Insufficient stock",
            details: {
              location_id: ids.shared,
              product_variant_id: ids.variant,
              size_id: ids.size,
              requested: 1,
              available: 0,
              correctable: shortfall.correctable,
              reserved: shortfall.reserved,
              recorded: false,
            },
          },
        });
      };
      await openTill(page);
      await fromPaper(page);
      await basket(page);
      await pay(page, "З паперу · Готівка").click();
      await expect(page.getByText(shortfall.said)).toBeVisible();
      for (const offer of offers)
        await expect(page.getByRole("button", { name: offer })).toHaveCount(0);
      await expect(page.getByLabel(/На місці фактично є/)).toHaveCount(0);
    });

  test("no size read off a label in paper mode", async ({ page }) => {
    await serve(page);
    await openTill(page);
    await tapSize(page, ids.variant, ids.unknownSize);
    // In the basket's sheet («Усе на бірці» task list, P0-5).
    await basketSheet(page);
    await expect(
      page.getByRole("group", { name: "Розмір з етикетки" }),
    ).toBeVisible();
    await basketDone(page);
    await fromPaper(page);
    await basketSheet(page);
    await expect(
      page.getByRole("group", { name: "Розмір з етикетки" }),
    ).toHaveCount(0);
    // Owner decision, 2026-10-15 (В5): «без розміру» read as «безрозмірна».
    await expect(
      page.getByText(
        "Товар з невідомим розміром вносьте як «розмір невідомий».",
      ),
    ).toBeVisible();
  });

  test("7b. unticking the switch clears the refused basket", async ({
    page,
  }) => {
    const server = await serve(page);
    server.sale = async (route) => {
      await route.fulfill({
        status: 409,
        json: {
          code: "INSUFFICIENT_STOCK",
          message: "Insufficient stock",
          details: {
            location_id: ids.shared,
            product_variant_id: ids.variant,
            size_id: ids.size,
            requested: 1,
            available: 0,
            correctable: true,
            reserved: false,
            recorded: false,
          },
        },
      });
    };
    await openTill(page);
    await fromPaper(page);
    await basket(page);
    await pay(page, "З паперу · Готівка").click();
    await shortage(page);

    // The question closed first: the switch is under its sheet («Усе на
    // бірці» task list, P0-5).
    await page.keyboard.press("Escape");
    await page.getByLabel("Вношу продаж з паперу").uncheck();
    await expect(page.getByText("Залишку не вистачає")).toHaveCount(0);
    await expect(
      page.getByRole("button", { name: `Прибрати ${coat}` }),
    ).toHaveCount(0);
    // An empty basket shows no ways at all (redesign direction §5).
    await expect(pay(page, "Готівка")).toHaveCount(0);
    await expect(
      page.getByRole("button", { name: /Товар на місці/ }),
    ).toHaveCount(0);
    expect(server.sales).toHaveLength(1);
  });

  test("7c. a live sale's question about the shelf closed, the switch ticked brings it back no more", async ({
    page,
  }) => {
    const server = await serve(page);
    server.sale = async (route) => {
      await route.fulfill({
        status: 409,
        json: {
          code: "INSUFFICIENT_STOCK",
          message: "Insufficient stock",
          details: {
            location_id: ids.shared,
            product_variant_id: ids.variant,
            size_id: ids.size,
            requested: 1,
            available: 0,
            correctable: true,
            reserved: false,
            recorded: false,
          },
        },
      });
    };
    await openTill(page);
    await basket(page);
    await pay(page, "Готівка").click();
    await shortage(page);

    // The seller turns to the paper instead, the question's sheet closed
    // («Усе на бірці» task list, P0-5): it does not come back, and nothing
    // says a paper sale was refused.
    await page.keyboard.press("Escape");
    await fromPaper(page);
    await expect(page.getByText("Залишку не вистачає")).toHaveCount(0);
    await expect(page.getByText(/продаж з паперу не записано/)).toHaveCount(0);
    for (const offer of offers)
      await expect(page.getByRole("button", { name: offer })).toHaveCount(0);
    // The basket stays, for the paper's line.
    await expect(pay(page, "З паперу · Готівка")).toBeEnabled();
    expect(server.sales).toHaveLength(1);
  });
});

test.describe("8. the real server keeps the mark", () => {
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
    fields.set(
      "hash",
      createHmac("sha256", secret).update(check).digest("hex"),
    );
    return fields.toString();
  }

  /** The app, opened from Telegram by this person, at «Центр». Telegram's
   * first name is the name the app shows. */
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

  async function headersOf(
    page: Page,
    telegramUserId: string,
    name: string,
  ): Promise<Record<string, string>> {
    const auth = await page.request.post("/api/v1/auth/telegram", {
      data: { init_data: initData(telegramUserId, name) },
    });
    const { access_token } = (await auth.json()) as { access_token: string };
    return { Authorization: `Bearer ${access_token}` };
  }

  /** One coat of a model of the journey's own, in the network's warehouse,
   * received by «Ганна». */
  async function coatAtCentre(
    page: Page,
  ): Promise<{ model: string; variant: string; size: string }> {
    const headers = await headersOf(
      page,
      fixture.network_centre_seller_telegram_user_id,
      "Ганна",
    );
    const model = `Збій ${randomUUID().slice(0, 8)}`;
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
    return { model, variant: product.product_variant_id, size };
  }

  test("a sale typed by «Ліда» naming «Ганна» shows in «Звіт» as sold during the outage, with who sold, the paper's time and who typed it", async ({
    page,
  }) => {
    const coat = await coatAtCentre(page);

    // «Ліда» types yesterday's paper line: «Ганна» sold it at 19:40.
    await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");
    await page.getByRole("button", { name: "Продаж", exact: true }).click();
    await fromPaper(page, undefined, false, "Ганна");
    await page.getByLabel("Час з паперу").fill("19:40");
    await page.getByLabel("Це було вчора").check();
    await tapSize(page, coat.variant, coat.size);
    await fillLine(page, { price: "2500" });
    await expect(page.getByText("Продавець: Ганна · склад:")).toBeVisible();
    const sold = page.waitForResponse(
      (r) =>
        r.url().endsWith("/api/v1/sales") && r.request().method() === "POST",
    );
    await pay(page, "З паперу · Готівка").click();
    expect((await sold).status()).toBe(201);
    const yesterday = await page.evaluate(() => {
      const at = new Date();
      at.setDate(at.getDate() - 1);
      return `${String(at.getDate()).padStart(2, "0")}.${String(at.getMonth() + 1).padStart(2, "0")}`;
    });
    const mark = `Продано під час збою · продавець: Ганна · за папером ${yesterday}, 19:40`;
    await expect(page.getByText(mark)).toBeVisible();

    // The owner reads it in today's «Звіт»: sold by «Ганна», typed by
    // «Ліда», counted the day it was typed.
    await openAs(
      page,
      fixture.network_owner_telegram_user_id,
      "Власник мережі",
    );
    await section(page, "Звіт про продажі");
    await page
      .getByRole("button", { name: "Продажі й повернення", exact: true })
      .click();
    const entry = page
      .getByRole("list", { name: "Продажі й повернення" })
      .getByRole("listitem")
      .filter({ hasText: coat.model });
    await expect(entry).toContainText(`${mark} · внесено: Ліда`);
    await expect(entry).toContainText("Продаж 2 500,00 грн");
  });

  test("a kept sale refused by the real server for goods gone settles the phone, and says to type it from paper", async ({
    page,
  }) => {
    const coat = await coatAtCentre(page);
    const line = {
      product_variant_id: coat.variant,
      size_id: coat.size,
      source_location_id: fixture.network_shared_location_id,
      quantity: 1,
      unit_price: "2500.00",
      discount_amount: "0.00",
    };
    // «Ганна» sells the only coat meanwhile.
    const elsewhere = await page.request.post("/api/v1/sales", {
      headers: {
        ...(await headersOf(
          page,
          fixture.network_centre_seller_telegram_user_id,
          "Ганна",
        )),
        "Idempotency-Key": randomUUID(),
      },
      data: {
        store_id: fixture.network_centre_store_id,
        command_id: randomUUID(),
        lines: [line],
        payment_method: "CASH",
      },
    });
    expect(elsewhere.status()).toBe(201);
    // «Ліда»'s phone kept a sale of the same coat, its answer never heard.
    const who = (await (
      await page.request.get("/api/v1/me", {
        headers: await headersOf(
          page,
          fixture.network_centre_cashier_telegram_user_id,
          "Ліда",
        ),
      })
    ).json()) as { organization_id: string; user_id: string };
    const key = `birka:sale-pending:${who.organization_id}:${who.user_id}:${fixture.network_centre_store_id}`;
    await seed(page, {
      [key]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        body: {
          store_id: fixture.network_centre_store_id,
          command_id: randomUUID(),
          lines: [line],
          found_in_store: [],
          missing_in_store: [],
          size_clarified: [],
          payment_method: "CASH",
        },
      }),
    });
    // Checked by itself as the store opens: refused, recording nothing.
    const answered = page.waitForResponse(
      (r) =>
        r.url().endsWith("/api/v1/sales") && r.request().method() === "POST",
    );
    await openAs(page, fixture.network_centre_cashier_telegram_user_id, "Ліда");
    const response = await answered;
    expect(response.status()).toBe(409);
    expect(await response.json()).toMatchObject({
      code: "INSUFFICIENT_STOCK",
      details: { recorded: false },
    });
    await expect(
      page.getByText(
        "Продаж не записано (цього товару вже немає в обліку — спершу попросіть менеджера виправити залишок). Якщо товар віддали покупцю — внесіть його з паперу з позначкою «Вношу продаж з паперу». Кошик треба зібрати знову.",
      ),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
    ).toHaveCount(0);
    expect(
      await page.evaluate((name) => localStorage.getItem(name), key),
    ).toBeNull();
  });
});

test.describe("9. what to do with money after the outage", () => {
  test("«Каса»: the close form reminds to type the paper first, and one tap gives the reason", async ({
    page,
  }) => {
    await serve(page);
    const close = {
      ...drawer.last_close,
      id: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c11",
      number: 2,
      business_day: "2026-10-08",
      closed_at: new Date().toISOString(),
      closed_by: person,
      mine: true,
      store_id: ids.store,
      store_name: "Подільський",
      opening: false,
      since: "2026-10-01T18:00:00Z",
      counted: "850.00",
      expected: "1000.00",
      difference: "-150.00",
      card: {
        came_in: "0.00",
        went_out: "0.00",
        corrected: "0.00",
        net: "0.00",
      },
      transfer: {
        came_in: "0.00",
        went_out: "0.00",
        corrected: "0.00",
        net: "0.00",
      },
      unclosed_days: [],
      reason: null,
      reason_by: null,
      reason_required: true,
      opening_float: null,
      cash_in: null,
      cash_out: null,
      taken_out: null,
      put_in: null,
      cash_corrected: null,
      prepaid_transfer: null,
      carrier_cod: null,
      not_stated: null,
      explained: null,
      unexplained: null,
      explanations: [],
    };
    await on(page, "/cash/closes", async (route) => {
      await route.fulfill({ status: 201, json: close });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await section(page, "Каса");
    // On the count's screen, always (owner decision, 2026-10-21, В1 (а)).
    await page
      .getByRole("button", { name: "Закрити касу", exact: true })
      .click();
    await expect(
      page.getByText(
        "Спершу внесіть усе з паперу й перевірте, чи нічого не чекає на інших телефонах.",
        { exact: true },
      ),
    ).toBeVisible();
    await page.getByLabel("Скільки готівки в касі зараз").fill("850");
    await page
      .getByRole("button", { name: "Закрити касу", exact: true })
      .click();
    await confirmClose(page);
    const reason = page.getByLabel("Чому не збігається? (обов’язково)");
    await expect(reason).toBeVisible();
    await page.getByRole("button", { name: "Продаж під час збою" }).click();
    await expect(reason).toHaveValue("Продаж під час збою");
    await page
      .getByRole("button", { name: "Повернення чи внесок під час збою" })
      .click();
    await expect(reason).toHaveValue("Повернення чи внесок під час збою");
    // Words to edit, never a rule: the reason stays free text.
    await reason.fill("Продаж під час збою, 6 жовтня");
    await expect(reason).toHaveValue("Продаж під час збою, 6 жовтня");
  });

  test("«Каса»: a close whose answer was lost says which count waits, and that the phone checks it itself — nothing of the drawer goes on paper (owner decision, 2026-10-21, В2)", async ({
    page,
  }) => {
    await serve(page);
    await on(page, "/cash/closes", async (route) => {
      await route.abort("connectionreset");
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await section(page, "Каса");
    await page
      .getByRole("button", { name: "Закрити касу", exact: true })
      .click();
    await page.getByLabel("Скільки готівки в касі зараз").fill("850");
    await page
      .getByRole("button", { name: "Закрити касу", exact: true })
      .click();
    await confirmClose(page);
    const banner = page.locator("section.notice", {
      has: page.getByRole("heading", { name: "Підрахунок ще не підтверджено" }),
    });
    await waitsFor(page, /Підрахунок ще не підтверджено/);
    await expect(banner).toContainText(
      "Підрахунок 850,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні.",
    );
    await expect(banner.locator("p").nth(1)).toHaveText(
      /^Чекає відповіді сервера з (?:учора о )?\d{2}:\d{2}\. Телефон перевірить сам\. Нічого не повторюйте, поки він не скаже «не записано»\.$/,
    );
    await expect(banner).not.toContainText("у телефоні —");
    await expect(banner).not.toContainText(person);
  });

  const credit = {
    id: ids.credit,
    sale_id: ids.sale,
    store_id: ids.store,
    store_name: "Подільський",
    store_state: "ACTIVE",
    customer_name: "Оксана Петренко",
    customer_phone: "+380 67 123 45 67",
    amount: "3000.00",
    currency_code: "UAH",
    status: "OPEN",
    paid: "1000.00",
    returned: "0.00",
    cash_back: "0.00",
    written_off: "0.00",
    owed: "2000.00",
    opened_at: "2026-10-01T10:00:00Z",
    last_payment_at: null,
    closed_at: null,
    goods: [coat],
    entries: [],
  };
  const notOwed = {
    code: "VALIDATION_ERROR",
    message: "Request failed validation",
    details: { reason: "NOT_OWED", recorded: false },
  };

  /** «Покупці», stubbed: one customer, one debt; payments refused NOT_OWED,
   * or, with `left`, as more than the `left` still owed. */
  async function debts(page: Page, left?: string): Promise<string[]> {
    const payments: string[] = [];
    await on(page, "/credits/customers", async (route) => {
      await route.fulfill({
        json: {
          items: [
            {
              phone_digits: "0671234567",
              customer_name: credit.customer_name,
              customer_phone: credit.customer_phone,
              owed: credit.owed,
              open_debts: 1,
              credits: [credit],
            },
          ],
          has_more: false,
        },
      });
    });
    await on(page, "/credits/summary", async (route) => {
      await route.fulfill({
        json: { owed: "2000.00", customers: 1, debts: 1 },
      });
    });
    await on(page, `/credits/${ids.credit}`, async (route) => {
      // Paid off, or paid in part, meanwhile, by a colleague.
      await route.fulfill({
        json:
          left === undefined
            ? { ...credit, status: "SETTLED", paid: "3000.00", owed: "0.00" }
            : { ...credit, paid: "2500.00", owed: left },
      });
    });
    await on(
      page,
      `/credits/${ids.credit}/payments`,
      async (route, request) => {
        payments.push(request.postData() ?? "");
        await route.fulfill({
          status: 422,
          json:
            left === undefined
              ? notOwed
              : {
                  ...notOwed,
                  details: {
                    reason: "MORE_THAN_OWED",
                    owed: left,
                    recorded: false,
                  },
                },
        });
      },
    );
    return payments;
  }

  /** «Покупці» › the customer's card › «Внесок»: the till's S21, its sum
   * keyed in. */
  async function payOnCard(page: Page, sum: string): Promise<void> {
    await section(page, "Покупці");
    await page.getByRole("button", { name: /^Оксана Петренко,/ }).click();
    await page.getByRole("button", { name: "Внесок", exact: true }).click();
    for (const one of sum)
      await page
        .locator(".keypad")
        .getByRole("button", { name: one, exact: true })
        .click();
  }

  // The money goes back the way it came, never another: cash from the
  // drawer, a card through the terminal, a transfer by transfer (owner
  // decision, 2026-10-07; G9).
  for (const way of [
    {
      button: "Готівка",
      said: "За цим продажем уже нічого не винні — внесок не записано. Якщо гроші вже взяли, поверніть їх покупцю. Поки не повернули, вони зайві в касі: при закритті вкажіть причину.",
      more: "Це більше, ніж винні: залишок боргу 500,00 грн. Прийміть 500,00 грн, а решту поверніть покупцю.",
    },
    {
      button: "Картка",
      said: "За цим продажем уже нічого не винні — внесок не записано. Якщо гроші вже взяли, поверніть їх покупцю на картку через термінал. На касу це не впливає.",
      more: "Це більше, ніж винні: залишок боргу 500,00 грн. Прийміть 500,00 грн, а решту поверніть покупцю на картку через термінал.",
    },
    {
      button: "Переказ",
      said: "За цим продажем уже нічого не винні — внесок не записано. Якщо гроші вже взяли, поверніть їх покупцю переказом. На касу це не впливає.",
      more: "Це більше, ніж винні: залишок боргу 500,00 грн. Прийміть 500,00 грн, а решту поверніть покупцю переказом.",
    },
  ]) {
    test(`«Покупці»: a payment by ${way.button} refused as not owed says to give the money back`, async ({
      page,
    }) => {
      await serve(page);
      await debts(page);
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await payOnCard(page, "500");
      await page
        .getByRole("group", { name: "Внесок", exact: true })
        .getByRole("button", { name: way.button, exact: true })
        .click();
      await expect(page.getByRole("alert")).toHaveText(way.said);
    });

    // Over what is owed, the keypad stops it before it is sent: here a
    // colleague took a part meanwhile, and the server says so.
    test(`«Покупці»: more than is owed by ${way.button} says to take what is owed and give the rest back`, async ({
      page,
    }) => {
      await serve(page);
      const payments = await debts(page, "500.00");
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await payOnCard(page, "1000");
      await page
        .getByRole("group", { name: "Внесок", exact: true })
        .getByRole("button", { name: way.button, exact: true })
        .click();
      await expect(page.getByRole("alert")).toHaveText(way.more);
      expect(payments).toHaveLength(1);
    });
  }

  // As the sale's (group 12): a journal's attempt the phone could not write
  // down is never sent, and nothing claims it is kept (2026-11-15).
  test("«Покупці»: a payment the phone could not keep keeps its plate: nothing sent, no stub says it is kept, nothing tries it again as the app comes back", async ({
    page,
  }) => {
    await serve(page);
    const payments = await debts(page, credit.owed);
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await page.evaluate(() => {
      const phone = window as unknown as { tried: number };
      phone.tried = 0;
      const set = Reflect.get(Storage.prototype, "setItem");
      Storage.prototype.setItem = function (key: string, value: string) {
        if (key.startsWith("birka:credit-pending:")) {
          phone.tried += 1;
          throw new DOMException("full", "QuotaExceededError");
        }
        set.call(this, key, value);
      };
    });
    const tried = (): Promise<number> =>
      page.evaluate(() => (window as unknown as { tried: number }).tried);
    await payOnCard(page, "500");
    await page
      .getByRole("group", { name: "Внесок", exact: true })
      .getByRole("button", { name: "Готівка", exact: true })
      .click();
    await expect(page.getByRole("alert")).toHaveText(
      "Не вдалося виконати операцію. Спробуйте ще раз.",
    );
    expect(payments).toHaveLength(0);
    await expect(page.locator(".stub")).toHaveCount(0);
    await expect(page.getByText(/Внесок ще не підтверджено/)).toHaveCount(0);
    expect(
      await page.evaluate((key) => localStorage.getItem(key), creditKey),
    ).toBeNull();
    await comeBack(page);
    await page.waitForTimeout(1500);
    expect(await tried()).toBe(1);
    expect(payments).toHaveLength(0);
    await expect(page.locator(".stub")).toHaveCount(0);
  });

  for (const { status, meanwhile } of [
    { status: "CANCELLED", meanwhile: "cancelled the order" },
    { status: "RETURNED", meanwhile: "took the order back" },
  ])
    test(`«Клієнт забрав» kept, refused once another phone ${meanwhile}: typed as a paper sale at the order's prices`, async ({
      page,
    }) => {
      const order = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c12";
      await seed(page, {
        [orderKey]: JSON.stringify({
          path: `/orders/${order}/collect`,
          body: { command_id: randomUUID(), payment_method: "CASH" },
          label: "Клієнт забрав",
          orderId: order,
          ambiguous: true,
        }),
      });
      await serve(page);
      const collects: string[] = [];
      await on(page, `/orders/${order}/collect`, async (route, request) => {
        collects.push(request.postData() ?? "");
        await route.fulfill({
          status: 422,
          json: {
            code: "VALIDATION_ERROR",
            message: "Invalid order transition",
            details: { status, action: "collect", recorded: false },
          },
        });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await expect(
        page.getByText(
          "Замовлення вже скасовано або повернено — «Клієнт забрав» не записано. Якщо товар віддали — внесіть його як продаж з паперу, за цінами замовлення.",
        ),
      ).toBeVisible();
      await expect(
        page.getByRole("heading", {
          name: /^Операцію «.+» ще не підтверджено$/,
        }),
      ).toHaveCount(0);
      expect(collects).toHaveLength(1);
      expect(
        await page.evaluate((key) => localStorage.getItem(key), orderKey),
      ).toBeNull();
    });

  test("«Покупці»: a kept card payment the phone confirms says not to charge the card twice", async ({
    page,
  }) => {
    await seed(page, {
      [creditKey]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        body: {
          kind: "payment",
          store_id: ids.store,
          credit_id: ids.credit,
          command_id: randomUUID(),
          amount: "500.00",
          payment_method: "CARD",
        },
      }),
    });
    await serve(page);
    await debts(page);
    const payments: string[] = [];
    await on(
      page,
      `/credits/${ids.credit}/payments`,
      async (route, request) => {
        payments.push(request.postData() ?? "");
        await route.fulfill({
          status: 201,
          json: { ...credit, paid: "1500.00", owed: "1500.00" },
        });
      },
    );
    await page.goto(launch());
    await openStore(page, /Подільський/);
    // The payment's result, compact (credits task list, P1-2): the way alone
    // over the sum; the card charged only if nobody did.
    const confirmed = page.locator("section.notice", {
      has: page.getByRole("heading", { name: "Внесок записано один раз" }),
    });
    await expect(confirmed.locator(".way-pill")).toHaveText("Картка");
    await expect(confirmed.locator(".hand-back-sum")).toHaveText("500,00 грн");
    // The pill and the sum, heard (review, 2026-10-18).
    await expect(
      confirmed.getByText("Внесок 500,00 грн карткою.", { exact: true }),
    ).toBeAttached();
    await expect(confirmed).toContainText(
      "Оксана Петренко: залишок боргу 1 500,00 грн. Якщо картку ще не провели — проведіть на терміналі 500,00 грн. Якщо вже провели, поки сервер не відповідав, — не проводьте вдруге.",
    );
    // The sum left with the debt's arrow, the one charged plain (audit
    // 2026-11-15, sale P2-4).
    await expectOwed(confirmed, "1 500,00 грн");
    await expect(confirmed).not.toContainText(/Проведіть на терміналі/);
    expect(payments).toHaveLength(1);
  });

  test("«Покупці»: a kept card payment typed from paper the phone confirms never says to charge the card, and is resent with its mark", async ({
    page,
  }) => {
    const outage = { by_user_id: null, at: null };
    await seed(page, {
      [creditKey]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        body: {
          kind: "payment",
          store_id: ids.store,
          credit_id: ids.credit,
          command_id: randomUUID(),
          amount: "500.00",
          payment_method: "CARD",
          outage,
        },
      }),
    });
    await serve(page);
    await debts(page);
    const payments: unknown[] = [];
    await on(
      page,
      `/credits/${ids.credit}/payments`,
      async (route, request) => {
        payments.push(request.postDataJSON());
        await route.fulfill({
          status: 201,
          json: { ...credit, paid: "1500.00", owed: "1500.00" },
        });
      },
    );
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const confirmed = page.locator("section.notice", {
      has: page.getByRole("heading", { name: "Внесок записано один раз" }),
    });
    await expect(confirmed.locator(".sticker.tone-warn")).toHaveText(
      "Внесок під час збою",
    );
    await expect(confirmed).toContainText("Уже взяли під час збою");
    await expect(
      confirmed.getByText("Внесок з паперу 500,00 грн карткою.", {
        exact: true,
      }),
    ).toBeAttached();
    await expect(confirmed).toContainText(
      "Оплату провели під час збою, на терміналі не проводьте ще раз.",
    );
    await expect(confirmed).not.toContainText("Якщо картку ще не провели");
    await expect(confirmed).not.toContainText("Проведіть");
    expect(payments).toEqual([
      {
        command_id: expect.any(String) as string,
        amount: "500.00",
        payment_method: "CARD",
        outage,
      },
    ]);
  });

  for (const kept of [
    {
      what: "names its sum, way and goods",
      body: {
        kind: "payment",
        amount: "500.00",
        payment_method: "CARD",
        goods: ["Лоран шоколад · M", "Альпака сіра · L"],
      },
      heading: "Внесок ще не підтверджено",
      said: "Внесок 500,00 грн карткою за «Лоран шоколад · M + ще 1» — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.",
    },
    {
      what: "from paper says so",
      body: {
        kind: "payment",
        amount: "500.00",
        payment_method: "CASH",
        outage: { by_user_id: null, at: null },
        goods: ["Лоран шоколад · M"],
      },
      heading: "Внесок ще не підтверджено",
      said: "Внесок з паперу 500,00 грн готівкою за «Лоран шоколад · M» — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.",
    },
    {
      what: "kept before its goods were names its sum and way",
      body: { kind: "payment", amount: "500.00", payment_method: "TRANSFER" },
      heading: "Внесок ще не підтверджено",
      said: "Внесок 500,00 грн переказом — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.",
    },
    {
      what: "kept before its way was names its sum, and goods it cannot read none",
      body: { kind: "payment", amount: "500.00", goods: "Лоран шоколад" },
      heading: "Внесок ще не підтверджено",
      said: "Внесок 500,00 грн — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.",
    },
    {
      what: "whose goods hold something not a name names its sum and way alone",
      body: {
        kind: "payment",
        amount: "500.00",
        payment_method: "CARD",
        goods: ["Лоран шоколад · M", 7],
      },
      heading: "Внесок ще не підтверджено",
      said: "Внесок 500,00 грн карткою — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.",
    },
    {
      what: "whose first good is empty names its sum and way alone",
      body: {
        kind: "payment",
        amount: "500.00",
        payment_method: "CASH",
        goods: ["", "Альпака сіра · L"],
      },
      heading: "Внесок ще не підтверджено",
      said: "Внесок 500,00 грн готівкою — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.",
    },
    {
      what: "of a write-off says so",
      body: { kind: "write-off", reason: "виїхав" },
      heading: "Списання ще не підтверджено",
      said: "Списання боргу — сервер не відповів. Двічі воно не запишеться. Поки чекаємо, інші дії недоступні.",
    },
  ])
    test(`«Покупці»: a kept payment's banner ${kept.what} (credits task list, P1-2)`, async ({
      page,
    }) => {
      await seed(page, {
        [creditKey]: JSON.stringify({
          key: randomUUID(),
          ambiguous: true,
          body: {
            store_id: ids.store,
            credit_id: ids.credit,
            command_id: randomUUID(),
            ...kept.body,
          },
        }),
      });
      await serve(page);
      await debts(page);
      const sent: unknown[] = [];
      const answer = async (route: Route, request: Request): Promise<void> => {
        sent.push(request.postDataJSON());
        // Still no answer: kept.
        await route.abort("connectionreset");
      };
      await on(page, `/credits/${ids.credit}/payments`, answer);
      await on(page, `/credits/${ids.credit}/write-off`, answer);
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await expect(
        page.getByRole("heading", { name: kept.heading }),
      ).toBeVisible();
      await expect(page.getByText(kept.said, { exact: true })).toBeVisible();
      // Resent as kept, the goods never sent.
      await expect.poll(() => sent.length).toBeGreaterThan(0);
      expect(sent[0]).not.toHaveProperty("goods");
    });

  for (const refused of [
    {
      what: "a payment answered with a conflict that proves nothing is still unconfirmed",
      body: { kind: "payment", amount: "500.00", payment_method: "CASH" },
      status: 409,
      recorded: undefined,
      said: "Внесок ще не підтверджено: сервер відповів, що дані змінилися. Перевірте результат ще раз — двічі він не запишеться.",
      kept: "Внесок ще не підтверджено",
    },
    {
      what: "a write-off answered with a request refused that proves nothing is still unconfirmed",
      body: { kind: "write-off", reason: "виїхав" },
      status: 422,
      recorded: undefined,
      said: "Списання ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі воно не запишеться.",
      kept: "Списання ще не підтверджено",
    },
    // Not an answer about the command: never «спробуйте ще раз», the
    // request's number kept (owner decision, 2026-10-18).
    {
      what: "a payment answered with a server's error is still unconfirmed",
      body: { kind: "payment", amount: "500.00", payment_method: "CARD" },
      status: 500,
      recorded: undefined,
      said: "Внесок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Номер запиту: 5a6b7c8d.",
      kept: "Внесок ще не підтверджено",
    },
    {
      what: "a write-off answered that its request was not found is still unconfirmed",
      body: { kind: "write-off", reason: "виїхав" },
      status: 404,
      recorded: undefined,
      said: "Списання ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться.",
      kept: "Списання ще не підтверджено",
    },
    {
      what: "a payment the server says it did not record after a conflict",
      body: { kind: "payment", amount: "500.00", payment_method: "CARD" },
      status: 409,
      recorded: false,
      said: "Внесок не записано. Дані змінилися, поки сервер не відповідав. Відкрийте борг у «Продажі» › «Внесок» і спробуйте ще раз.",
      kept: null,
    },
    {
      what: "a write-off the server says it did not record, its request refused",
      body: { kind: "write-off", reason: "виїхав" },
      status: 422,
      recorded: false,
      said: "Списання не записано. Сервер не прийняв запит. Відкрийте борг у «Покупцях» і спробуйте ще раз.",
      kept: null,
    },
  ])
    test(`«Покупці»: ${refused.what}, in the debt's words, never an order's (credits task list, P2-2)`, async ({
      page,
    }) => {
      // Every alert's words, as each is drawn: never, even for a moment,
      // another's — a write-off called «Внесок» (review, 2026-10-18).
      await page.addInitScript(() => {
        const seen: string[] = [];
        (window as unknown as { alerts: string[] }).alerts = seen;
        new MutationObserver(() => {
          for (const alert of document.querySelectorAll("[role=alert]")) {
            const text = alert.textContent;
            if (text && seen.at(-1) !== text) seen.push(text);
          }
        }).observe(document, {
          subtree: true,
          childList: true,
          characterData: true,
        });
      });
      await seed(page, {
        [creditKey]: JSON.stringify({
          key: randomUUID(),
          ambiguous: true,
          body: {
            store_id: ids.store,
            credit_id: ids.credit,
            command_id: randomUUID(),
            ...refused.body,
          },
        }),
      });
      await serve(page);
      await debts(page);
      const answer = async (route: Route): Promise<void> => {
        await route.fulfill({
          status: refused.status,
          // A number only where a server's error gives one.
          headers:
            refused.status === 500
              ? { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" }
              : {},
          json: {
            code:
              refused.status === 409
                ? "CONFLICT"
                : refused.status === 422
                  ? "VALIDATION_ERROR"
                  : refused.status === 404
                    ? "NOT_FOUND"
                    : "INTERNAL_ERROR",
            message: "Refused",
            details: refused.recorded === false ? { recorded: false } : {},
          },
        });
      };
      await on(page, `/credits/${ids.credit}/payments`, answer);
      await on(page, `/credits/${ids.credit}/write-off`, answer);
      await page.goto(launch());
      await openStore(page, /Подільський/);
      // Said once, in the debt's words alone.
      await expect(page.getByRole("alert")).toHaveText([refused.said]);
      expect(
        await page.evaluate(
          () => (window as unknown as { alerts: string[] }).alerts,
        ),
      ).toEqual([refused.said]);
      if (refused.kept === null)
        // Proven to have recorded nothing: settled, the app free again.
        await expect(
          page.getByRole("heading", { name: /ще не підтверджено$/ }),
        ).toHaveCount(0);
      else {
        await expect(
          page.getByRole("heading", { name: refused.kept }),
        ).toBeVisible();
        // Asked about by its own name.
        await expect(
          page.getByRole("button", {
            name:
              refused.body.kind === "payment"
                ? "Перевірити результат внеску"
                : "Перевірити результат списання",
          }),
        ).toBeVisible();
      }
    });

  test("«Покупці»: a kept payment answered «not found» three times in a row asks for a manager (owner decision, 2026-10-19)", async ({
    page,
  }) => {
    await seed(page, {
      [creditKey]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        body: {
          kind: "payment",
          store_id: ids.store,
          credit_id: ids.credit,
          command_id: randomUUID(),
          amount: "500.00",
          payment_method: "CASH",
        },
      }),
    });
    await serve(page);
    await debts(page);
    const sent: unknown[] = [];
    let status = 404;
    await on(
      page,
      `/credits/${ids.credit}/payments`,
      async (route, request) => {
        sent.push(request.postDataJSON());
        await route.fulfill({
          status,
          json: {
            code: status === 404 ? "NOT_FOUND" : "INTERNAL_ERROR",
            message: "Refused",
          },
        });
      },
    );
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const unconfirmed =
      "Внесок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться.";
    const said = page.getByRole("alert");
    await expect(said).toHaveText(unconfirmed);
    const check = page.getByRole("button", {
      name: "Перевірити результат внеску",
    });
    await thriceNotFound(check, () => sent.length, said, unconfirmed);
    // Any other answer begins the count again.
    status = 500;
    await check.click();
    await expect.poll(() => sent.length).toBe(4);
    await expect(check).toBeEnabled();
    await expect(said).toHaveText(unconfirmed);
    status = 404;
    await check.click();
    await expect.poll(() => sent.length).toBe(5);
    await expect(check).toBeEnabled();
    await expect(said).toHaveText(unconfirmed);
  });

  test("«Покупці»: a payment refused because the store that sold trades again says to pass the paper to a manager", async ({
    page,
  }) => {
    await serve(page);
    await debts(page);
    // Taken on paper here while the store that sold was blocked (G25).
    await on(page, `/credits/${ids.credit}/payments`, async (route) => {
      await route.fulfill({
        status: 422,
        json: {
          code: "VALIDATION_ERROR",
          message: "The store that sold takes the payments while it trades",
          details: {
            reason: "PAID_WHERE_SOLD",
            store_id: ids.store,
            recorded: false,
          },
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await payOnCard(page, "500");
    await page
      .getByRole("group", { name: "Внесок", exact: true })
      .getByRole("button", { name: "Готівка", exact: true })
      .click();
    await expect(page.getByRole("alert")).toHaveText(
      "Магазин, де продали, знову працює — внесок приймає він. Передайте папір менеджеру.",
    );
  });

  test("«Покупці»: a kept write-off refused on resend as not owed says the write-off was not recorded, with no money to give back", async ({
    page,
  }) => {
    await seed(page, {
      [creditKey]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        body: {
          kind: "write-off",
          store_id: ids.store,
          credit_id: ids.credit,
          command_id: randomUUID(),
          reason: "Покупець виїхав",
        },
      }),
    });
    await serve(page);
    await debts(page);
    const writeOffs: string[] = [];
    await on(
      page,
      `/credits/${ids.credit}/write-off`,
      async (route, request) => {
        writeOffs.push(request.postData() ?? "");
        await route.fulfill({ status: 422, json: notOwed });
      },
    );
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByText(
        "Списання не записано. За цим продажем уже нічого не винні.",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", {
        name: /^(Внесок|Списання) ще не підтверджено$|^Перевіряємо (внесок|списання)…$/,
      }),
    ).toHaveCount(0);
    expect(writeOffs).toHaveLength(1);
  });

  test("«Покупці»: a kept transfer payment refused on resend as more than owed says to send the rest back by transfer", async ({
    page,
  }) => {
    await seed(page, {
      [creditKey]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        body: {
          kind: "payment",
          store_id: ids.store,
          credit_id: ids.credit,
          command_id: randomUUID(),
          amount: "500.00",
          payment_method: "TRANSFER",
        },
      }),
    });
    await serve(page);
    await debts(page);
    const payments: string[] = [];
    await on(
      page,
      `/credits/${ids.credit}/payments`,
      async (route, request) => {
        payments.push(request.postData() ?? "");
        await route.fulfill({
          status: 422,
          json: {
            code: "VALIDATION_ERROR",
            message: "Request failed validation",
            details: {
              reason: "MORE_THAN_OWED",
              owed: "300.00",
              recorded: false,
            },
          },
        });
      },
    );
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByText(
        "Внесок не записано. Це більше, ніж винні: залишок боргу 300,00 грн. Прийміть 300,00 грн, а решту поверніть покупцю переказом.",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", {
        name: /^(Внесок|Списання) ще не підтверджено$|^Перевіряємо (внесок|списання)…$/,
      }),
    ).toHaveCount(0);
    expect(payments).toHaveLength(1);
  });

  test("«Покупці»: a kept payment refused on resend as not owed says the same, not an order's words", async ({
    page,
  }) => {
    await seed(page, {
      [creditKey]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        body: {
          kind: "payment",
          store_id: ids.store,
          credit_id: ids.credit,
          command_id: randomUUID(),
          amount: "500.00",
          payment_method: "CASH",
        },
      }),
    });
    await serve(page);
    const payments = await debts(page);
    await page.goto(launch());
    await openStore(page, /Подільський/);
    // Checked by itself on opening, and refused: settled.
    await expect(
      page.getByText(
        "За цим продажем уже нічого не винні — внесок не записано. Якщо гроші вже взяли, поверніть їх покупцю. Поки не повернули, вони зайві в касі: при закритті вкажіть причину.",
      ),
    ).toBeVisible();
    await expect(
      page.getByText("Перевірте дані та поточний статус замовлення."),
    ).toHaveCount(0);
    await expect(
      page.getByRole("heading", {
        name: /^(Внесок|Списання) ще не підтверджено$|^Перевіряємо (внесок|списання)…$/,
      }),
    ).toHaveCount(0);
    expect(payments).toHaveLength(1);
    expect(
      await page.evaluate((key) => localStorage.getItem(key), creditKey),
    ).toBeNull();
  });
});

test.describe("10. a kept operation the phone settles says what became of it", () => {
  const adjustmentKey = `birka:adjustment-pending:${ids.organization}:${ids.user}:${ids.store}`;
  const returnKey = `birka:return-pending:${ids.organization}:${ids.user}:${ids.store}`;
  const item = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c13";

  /** «Подільський», where this person also holds `more` — and, `till`
   * false, no till: whoever keeps the stock there, «Залишки» theirs
   * («Усе на бірці» sections task list, P0-6). */
  async function holding(
    page: Page,
    more: string[],
    till = true,
  ): Promise<void> {
    await on(page, "/me", async (route) => {
      await route.fulfill({
        json: {
          ...me,
          stores: me.stores.map((store) => ({
            ...store,
            permissions: [
              ...store.permissions.filter(
                (permission) => till || permission !== "sale:create",
              ),
              ...more,
            ],
          })),
        },
      });
    });
  }

  /** A stock correction kept on the phone, its answer never heard. */
  function keptAdjustment(body: object): string {
    return JSON.stringify({
      key: randomUUID(),
      ambiguous: true,
      since: new Date(Date.now() - 30 * 60_000).toISOString(),
      body: {
        store_id: ids.store,
        location_id: ids.shared,
        command_id: randomUUID(),
        product_variant_id: ids.variant,
        size_id: ids.size,
        note: null,
        ...body,
      },
    });
  }

  test("a kept stock correction a server fails to answer is still unconfirmed, its request's number kept (owner decision, 2026-10-19)", async ({
    page,
  }) => {
    await seed(page, {
      [adjustmentKey]: keptAdjustment({
        quantity_delta: -2,
        reason_code: "LOST",
        expected_quantity: null,
      }),
    });
    await serve(page);
    await holding(page, ["inventory:view", "inventory:adjust"], false);
    let status = 500;
    let sent = 0;
    await on(page, "/inventory/adjustments", async (route) => {
      sent += 1;
      await route.fulfill({
        status,
        headers:
          status === 500
            ? { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" }
            : {},
        json: {
          code: status === 404 ? "NOT_FOUND" : "INTERNAL_ERROR",
          message: "Refused",
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const unconfirmed =
      "Коригування ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться.";
    await expect(page.getByRole("alert")).toHaveText(
      `${unconfirmed} Номер запиту: 5a6b7c8d.`,
    );
    expect(
      await page.evaluate((key) => localStorage.getItem(key), adjustmentKey),
    ).not.toBeNull();
    // On «Залишки», with no till, «Ще» marked; «Ще»'s rows held, its notice
    // over it (navigation task list, P0-3; «Усе на бірці» task list, P0-4;
    // sections task list, P0-6).
    await expect(
      page.getByRole("heading", { name: "Залишки", exact: true }),
    ).toBeVisible();
    await expect(
      menu(page).getByRole("button", { name: /^Ще( — є що перевірити)?$/ }),
    ).toHaveAttribute("aria-current", "true");
    await more(page);
    const held = page
      .getByRole("navigation", { name: "Ще" })
      .getByRole("button", { name: "Прийшов товар", exact: true });
    await expect(held).toBeDisabled();
    // Held by §6.8: its label in pencil, nothing faded over it (audit after
    // stage 2, frame P2-2; review).
    expect(
      await held.evaluate((node) => {
        const probe = document.createElement("span");
        probe.style.color = "var(--pencil)";
        document.body.append(probe);
        const pencil = getComputedStyle(probe).color;
        probe.remove();
        const label = node.querySelector(".more-label");
        return [
          getComputedStyle(node).opacity,
          label !== null && getComputedStyle(label).color === pencil,
        ];
      }),
    ).toEqual(["1", true]);
    status = 404;
    await thriceNotFound(
      page.getByRole("button", { name: "Перевірити результат коригування" }),
      () => sent,
      page.getByRole("alert"),
      unconfirmed,
      0,
    );
  });

  const stocktake = randomUUID();
  for (const kept of [
    {
      name: "delivery",
      scope: "receipt-pending",
      path: "/inventory/receipts",
      body: {
        location_id: ids.shared,
        notes: null,
        lines: [
          {
            product_variant_id: ids.variant,
            size_id: ids.size,
            quantity: 1,
            acquisition_type: "PURCHASE",
            unit_cost: "1000.00",
          },
        ],
      },
      said: "Приймання ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Номер запиту: 5a6b7c8d.",
      check: "Перевірити результат приймання",
      own: true,
    },
    {
      name: "stocktake's count",
      scope: "stocktake-count-pending",
      path: `/stocktakes/${stocktake}/counts`,
      body: {
        stocktake_id: stocktake,
        product_variant_id: ids.variant,
        size_id: ids.size,
        counted_quantity: 3,
        expected_quantity: 5,
      },
      said: "Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Номер запиту: 5a6b7c8d.",
      check: "Перевірити результат підрахунку",
      own: false,
    },
  ])
    test(`a kept ${kept.name} a server fails to answer is still unconfirmed, by its own name (owner decision, 2026-10-19)`, async ({
      page,
    }) => {
      const key = `birka:${kept.scope}:${ids.organization}:${ids.user}:${ids.store}`;
      await seed(page, {
        [key]: JSON.stringify({
          key: randomUUID(),
          ambiguous: true,
          since: new Date(Date.now() - 30 * 60_000).toISOString(),
          body: { store_id: ids.store, command_id: randomUUID(), ...kept.body },
        }),
      });
      await serve(page);
      let status = 500;
      let sent = 0;
      await on(page, kept.path, async (route) => {
        sent += 1;
        await route.fulfill({
          status,
          headers:
            status === 500
              ? { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" }
              : {},
          json: {
            code: status === 404 ? "NOT_FOUND" : "INTERNAL_ERROR",
            message: "Refused",
          },
        });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      // Its own alert, whatever else the stub's rights make the screen say.
      await expect(
        page.getByRole("alert").filter({ hasText: kept.said }),
      ).toHaveText(kept.said);
      // Right under its stub: on its own screen under the title, a
      // delivery's «Прийшов товар»; a count, whose list is not open, over
      // «Продаж» as a banner — never apart from it (audit 2026-11-15, frame
      // P2-9; review).
      await expect(
        page.locator(
          kept.own
            ? ".under-header > .stub-notice + [role=alert]"
            : "main .banner-kept + [role=alert]",
        ),
      ).toHaveText(kept.said);
      await expect(page.locator(".under-header")).toHaveCount(kept.own ? 1 : 0);
      expect(
        await page.evaluate((stored) => localStorage.getItem(stored), key),
      ).not.toBeNull();
      // Its own banner counts its «not found».
      status = 404;
      const unconfirmed = kept.said.replace(" Номер запиту: 5a6b7c8d.", "");
      await thriceNotFound(
        page.getByRole("button", { name: kept.check }),
        () => sent,
        page.getByRole("alert").filter({ hasText: unconfirmed }),
        unconfirmed,
        0,
      );
    });

  test("a kept delivery of whoever may not read orders opens on «Прийшов товар», never on the first section instead (orders task list, P2-1; review, 2026-10-25), «Ще» marked, its screen always come back to (navigation task list, P0-3; «Усе на бірці» task list, P0-4)", async ({
    page,
  }) => {
    const key = `birka:receipt-pending:${ids.organization}:${ids.user}:${ids.store}`;
    await seed(page, {
      [key]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        since: new Date(Date.now() - 30 * 60_000).toISOString(),
        body: {
          store_id: ids.store,
          command_id: randomUUID(),
          location_id: ids.shared,
          notes: null,
          lines: [
            {
              product_variant_id: ids.variant,
              size_id: ids.size,
              quantity: 1,
              acquisition_type: "PURCHASE",
              unit_cost: "1000.00",
            },
          ],
        },
      }),
    });
    await serve(page);
    // No till, nor orders: every section under «Ще» — never opened on
    // «Замовлення», nothing of orders to read.
    await on(page, "/me", async (route) => {
      await route.fulfill({
        json: {
          ...me,
          stores: me.stores.map((store) => ({
            ...store,
            permissions: [
              "catalog:confirm",
              "inventory:receive",
              "inventory:view",
            ],
          })),
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Прийшов товар" }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Ще", exact: true }),
    ).toHaveCount(0);
    // «Ще» marked. Left while the delivery waits, its screen is come back
    // to: its row is held by every journal but its own, as «Каса»'s
    // («Усе на бірці» task list, P0-4; review, 2026-10-29).
    await expect(
      menu(page).getByRole("button", { name: /^Ще( — є що перевірити)?$/ }),
    ).toHaveAttribute("aria-current", "true");
    await page.getByRole("button", { name: "Назад до «Ще»" }).click();
    await expect(
      page.getByRole("heading", { name: "Ще", exact: true }),
    ).toBeVisible();
    const row = page
      .getByRole("navigation", { name: "Ще" })
      .getByRole("button", { name: "Прийшов товар", exact: true });
    await expect(row).toBeEnabled();
    await row.click();
    await expect(
      page.getByRole("heading", { name: "Прийшов товар" }),
    ).toBeVisible();
  });

  for (const kept of [
    {
      name: "delivery",
      scope: "receipt-pending",
      path: "/inventory/receipts",
      right: "inventory:receive",
      body: {
        location_id: ids.shared,
        notes: null,
        lines: [
          {
            product_variant_id: ids.variant,
            size_id: ids.size,
            quantity: 1,
            acquisition_type: "PURCHASE",
            unit_cost: "1000.00",
          },
        ],
      },
      check: "Перевірити результат приймання",
    },
    {
      name: "stock correction",
      scope: "adjustment-pending",
      path: "/inventory/adjustments",
      right: "inventory:view",
      body: {
        location_id: ids.shared,
        product_variant_id: ids.variant,
        size_id: ids.size,
        note: null,
        quantity_delta: -2,
        reason_code: "LOST",
        expected_quantity: null,
      },
      check: "Перевірити результат коригування",
    },
    {
      name: "stocktake's count",
      scope: "stocktake-count-pending",
      path: `/stocktakes/${stocktake}/counts`,
      right: "inventory:view",
      body: {
        stocktake_id: stocktake,
        product_variant_id: ids.variant,
        size_id: ids.size,
        counted_quantity: 3,
        expected_quantity: 5,
      },
      check: "Перевірити результат підрахунку",
    },
  ])
    test(`a kept ${kept.name} of whoever may not open its screen stays kept over the till, checked by itself, never «Немає права» («Усе на бірці» task list, P2-1)`, async ({
      page,
    }) => {
      const key = `birka:${kept.scope}:${ids.organization}:${ids.user}:${ids.store}`;
      await seed(page, {
        [key]: JSON.stringify({
          key: randomUUID(),
          ambiguous: true,
          since: new Date(Date.now() - 30 * 60_000).toISOString(),
          body: { store_id: ids.store, command_id: randomUUID(), ...kept.body },
        }),
      });
      await serve(page);
      await on(page, "/me", async (route) => {
        await route.fulfill({
          json: {
            ...me,
            stores: me.stores.map((store) => ({
              ...store,
              permissions: store.permissions.filter(
                (permission) => permission !== kept.right,
              ),
            })),
          },
        });
      });
      let sent = 0;
      await on(page, kept.path, async (route) => {
        sent += 1;
        await route.fulfill({
          status: 500,
          json: { code: "INTERNAL_ERROR", message: "Refused" },
        });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      // Checked by itself, its banner over the till.
      await expect.poll(() => sent).toBeGreaterThan(0);
      await expect(
        page.getByRole("button", { name: kept.check }),
      ).toBeVisible();
      expect(
        await page.evaluate((stored) => localStorage.getItem(stored), key),
      ).not.toBeNull();
      // The till beneath it, held, never the screen it was kept on.
      await expect(
        page.getByRole("heading", { name: "Продаж", exact: true }),
      ).toBeVisible();
      await expect(
        page.getByRole("switch", { name: "Вношу продаж з паперу" }),
      ).toBeDisabled();
      // Nothing of a screen's rule; a server that answers says it refused
      // the command in its own words, as for a kept return (below).
      await expect(page.getByText(/Немає права/)).toHaveCount(0);
    });

  test("a kept sale of whoever may not sell stays kept over another section, checked by itself, never the till nor «Немає права» («Усе на бірці» task list, P2-1)", async ({
    page,
  }) => {
    await seed(page, { [saleKey]: keptSale("CASH") });
    const server = await serve(page);
    await on(page, "/me", async (route) => {
      await route.fulfill({
        json: {
          ...me,
          stores: me.stores.map((store) => ({
            ...store,
            permissions: store.permissions.filter(
              (permission) => permission !== "sale:create",
            ),
          })),
        },
      });
    });
    let sent = 0;
    server.sale = async (route) => {
      sent += 1;
      await route.fulfill({
        status: 500,
        json: { code: "INTERNAL_ERROR", message: "Refused" },
      });
    };
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect.poll(() => sent).toBeGreaterThan(0);
    await expect(
      page.getByRole("button", { name: "Перевірити результат продажу" }),
    ).toBeVisible();
    expect(
      await page.evaluate((stored) => localStorage.getItem(stored), saleKey),
    ).not.toBeNull();
    // A section of theirs beneath it, marked; never the till.
    await expect(
      page
        .getByRole("navigation", { name: "Розділи" })
        .locator("[aria-current=page]"),
    ).toHaveCount(1);
    await expect(
      page.getByRole("switch", { name: "Вношу продаж з паперу" }),
    ).toHaveCount(0);
    await expect(page.getByText(/Немає права/)).toHaveCount(0);
  });

  test("a kept sale of whoever may not sell, answered already, settles in its words over a section of theirs, never the till («Усе на бірці» task list, P2-1)", async ({
    page,
  }) => {
    const sale = randomUUID();
    const kept = JSON.parse(keptSale("CASH")) as {
      body: SaleBody;
    } & Record<string, unknown>;
    await seed(page, {
      [saleKey]: JSON.stringify({ ...kept, acknowledged: true, saleId: sale }),
    });
    await serve(page);
    await on(page, "/me", async (route) => {
      await route.fulfill({
        json: {
          ...me,
          stores: me.stores.map((store) => ({
            ...store,
            permissions: store.permissions.filter(
              (permission) => permission !== "sale:create",
            ),
          })),
        },
      });
    });
    await on(page, `/sales/${sale}`, async (route) => {
      await route.fulfill({ json: receiptOf(kept.body) });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Продаж записано один раз" }),
    ).toBeVisible();
    await expect
      .poll(() =>
        page.evaluate((stored) => localStorage.getItem(stored), saleKey),
      )
      .toBeNull();
    await expect(
      page
        .getByRole("navigation", { name: "Розділи" })
        .locator("[aria-current=page]"),
    ).toHaveCount(1);
    await expect(
      page.getByRole("switch", { name: "Вношу продаж з паперу" }),
    ).toHaveCount(0);
  });

  // «Інвентаризація», where it was counted, for whoever may correct the
  // stock; «Залишки» for whoever only reads it with no till (sections task
  // list, P0-6, P1-5).
  for (const who of [
    {
      name: "may read the stock, with no till,",
      rights: [],
      till: false,
      opens: "Залишки",
    },
    {
      name: "may correct the stock",
      rights: ["inventory:adjust"],
      till: true,
      opens: "Інвентаризація",
    },
  ])
    test(`a kept stocktake's count of whoever ${who.name} still opens on «${who.opens}», «Ще» marked («Усе на бірці» task list, P2-1, P0-4; sections task list, P1-5)`, async ({
      page,
    }) => {
      const key = `birka:stocktake-count-pending:${ids.organization}:${ids.user}:${ids.store}`;
      await seed(page, {
        [key]: JSON.stringify({
          key: randomUUID(),
          ambiguous: true,
          since: new Date(Date.now() - 30 * 60_000).toISOString(),
          body: {
            store_id: ids.store,
            command_id: randomUUID(),
            stocktake_id: stocktake,
            product_variant_id: ids.variant,
            size_id: ids.size,
            counted_quantity: 3,
            expected_quantity: 5,
          },
        }),
      });
      await serve(page);
      await holding(page, ["inventory:view", ...who.rights], who.till);
      await on(page, `/stocktakes/${stocktake}/counts`, async (route) => {
        await route.fulfill({
          status: 500,
          json: { code: "INTERNAL_ERROR", message: "Refused" },
        });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await expect(
        page.getByRole("button", { name: "Перевірити результат підрахунку" }),
      ).toBeVisible();
      await expect(
        page.getByRole("heading", { name: who.opens, exact: true }),
      ).toBeVisible();
      await expect(
        menu(page).getByRole("button", { name: /^Ще( — є що перевірити)?$/ }),
      ).toHaveAttribute("aria-current", "true");
      await expect(
        page.getByRole("switch", { name: "Вношу продаж з паперу" }),
      ).toHaveCount(0);
    });

  test("a kept delivery met by a conflict that proves nothing is still unconfirmed; refused for its form, recorded nowhere, it says so in the delivery's words (owner decision, 2026-10-25)", async ({
    page,
  }) => {
    const key = `birka:receipt-pending:${ids.organization}:${ids.user}:${ids.store}`;
    await seed(page, {
      [key]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        since: new Date(Date.now() - 30 * 60_000).toISOString(),
        body: {
          store_id: ids.store,
          command_id: randomUUID(),
          location_id: ids.shared,
          notes: null,
          lines: [
            {
              product_variant_id: ids.variant,
              size_id: ids.size,
              quantity: 1,
              acquisition_type: "PURCHASE",
              unit_cost: "1000.00",
            },
          ],
        },
      }),
    });
    await serve(page);
    let status = 409;
    await on(page, "/inventory/receipts", async (route) => {
      await route.fulfill({
        status,
        json:
          status === 409
            ? { code: "CONFLICT", message: "Conflict", details: {} }
            : {
                code: "VALIDATION_ERROR",
                message: "Refused",
                details: { recorded: false },
              },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const unsure =
      "Приймання ще не підтверджено: сервер відповів, що дані змінилися. Перевірте результат ще раз — двічі воно не запишеться.";
    await expect(
      page.getByRole("alert").filter({ hasText: unsure }),
    ).toHaveText(unsure);
    status = 422;
    await page
      .getByRole("button", { name: "Перевірити результат приймання" })
      .click();
    const refused =
      "Приймання не записано. Перевірте список і внесіть його ще раз.";
    await expect(
      page.getByRole("alert").filter({ hasText: refused }),
    ).toHaveText(refused);
  });

  test("a kept delivery refused for a conflict, recorded nowhere, says it changed while the server did not answer (owner decision, 2026-10-25)", async ({
    page,
  }) => {
    const key = `birka:receipt-pending:${ids.organization}:${ids.user}:${ids.store}`;
    await seed(page, {
      [key]: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        since: new Date(Date.now() - 30 * 60_000).toISOString(),
        body: {
          store_id: ids.store,
          command_id: randomUUID(),
          location_id: ids.shared,
          notes: null,
          lines: [
            {
              product_variant_id: ids.variant,
              size_id: ids.size,
              quantity: 1,
              acquisition_type: "PURCHASE",
              unit_cost: "1000.00",
            },
          ],
        },
      }),
    });
    await serve(page);
    await on(page, "/inventory/receipts", async (route) => {
      await route.fulfill({
        status: 409,
        json: {
          code: "CONFLICT",
          message: "Conflict",
          details: { recorded: false },
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const said =
      "Приймання не записано. Дані змінилися, поки сервер не відповідав: перевірте список і внесіть його ще раз.";
    await expect(page.getByRole("alert").filter({ hasText: said })).toHaveText(
      said,
    );
  });

  test("a kept stock correction refused for its form, recorded nowhere, says it in the correction's words (owner decision, 2026-10-25)", async ({
    page,
  }) => {
    await seed(page, {
      [adjustmentKey]: keptAdjustment({
        quantity_delta: -2,
        reason_code: "LOST",
        expected_quantity: null,
      }),
    });
    await serve(page);
    await holding(page, ["inventory:view", "inventory:adjust"]);
    await on(page, "/inventory/adjustments", async (route) => {
      await route.fulfill({
        status: 422,
        json: {
          code: "VALIDATION_ERROR",
          message: "Refused",
          details: { recorded: false },
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const said =
      "Коригування не записано. Перевірте кількість та спробуйте ще раз.";
    await expect(page.getByRole("alert").filter({ hasText: said })).toHaveText(
      said,
    );
  });

  for (const refusal of [
    {
      name: "a count made against a balance that moved",
      kept: {
        quantity_delta: -2,
        reason_code: "STOCKTAKE",
        expected_quantity: 5,
      },
      code: "STOCK_CHANGED",
      details: { expected: 5, actual: 4 },
      said: "Коригування не записано. Поки ви рахували, облік змінився: було 5, тепер 4. Перерахуйте товар і введіть кількість ще раз.",
    },
    {
      name: "a write-off of more than is held",
      kept: {
        quantity_delta: -2,
        reason_code: "LOST",
        expected_quantity: null,
      },
      code: "INSUFFICIENT_STOCK",
      details: {},
      said: "Коригування не записано. В обліку вже менше, ніж ви списуєте. Залишки оновлено — перевірте кількість.",
    },
  ])
    test(`a kept stock correction refused on reopen, ${refusal.name}: said not recorded, and why`, async ({
      page,
    }) => {
      const stored = keptAdjustment(refusal.kept);
      await seed(page, { [adjustmentKey]: stored });
      await serve(page);
      await holding(page, ["inventory:view", "inventory:adjust"], false);
      // The balances of the warehouse shown, read again once refused.
      let reads = 0;
      await on(page, "/catalog/stock-options", async (route) => {
        reads += 1;
        await route.fulfill({ json: { items: stockItems, has_more: false } });
      });
      // The server answers the resend once the warehouse is shown.
      let answer: () => void = () => undefined;
      const answered = new Promise<void>((resolve) => {
        answer = resolve;
      });
      const sent: { key: string | null; body: string }[] = [];
      await on(page, "/inventory/adjustments", async (route, request) => {
        sent.push({
          key: await request.headerValue("Idempotency-Key"),
          body: request.postData() ?? "",
        });
        await answered;
        await route.fulfill({
          status: 409,
          json: {
            code: refusal.code,
            message: "Refused",
            details: { ...refusal.details, recorded: false },
          },
        });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      // Checked by itself on opening, with no tap: the title stands, the
      // ring turns (stage 2, orders task list, P0-1).
      await expect(
        page.getByRole("heading", { name: "Коригування ще не підтверджено" }),
      ).toBeVisible();
      await expect(page.locator(".check-line .eyelet-spin")).toHaveCount(1);
      // The only warehouse: said and taken, its stock read at once (stage
      // 2, goods task list, P2-5).
      await expect(
        page.getByText("Склад «Спільний»", { exact: true }),
      ).toBeVisible();
      await expect.poll(() => reads).toBe(1);
      answer();
      // Refused: settled, and said.
      await expect(page.getByText(refusal.said, { exact: true })).toBeVisible();
      await expect(
        page.getByRole("heading", { name: "Коригування ще не підтверджено" }),
      ).toHaveCount(0);
      await expect(
        page.getByRole("heading", { name: "Коригування записано один раз" }),
      ).toHaveCount(0);
      expect(
        await page.evaluate((key) => localStorage.getItem(key), adjustmentKey),
      ).toBeNull();
      // The identical attempt, once.
      const kept = JSON.parse(stored) as { key: string; body: object };
      expect(sent).toEqual([
        { key: kept.key, body: JSON.stringify(kept.body) },
      ]);
      await expect.poll(() => reads).toBe(2);
      // Nothing waits for it any more.
      await more(page);
      await expect(
        page
          .getByRole("navigation", { name: "Ще" })
          .getByRole("button", { name: "Прийшов товар", exact: true }),
      ).toBeEnabled();
    });

  test("a kept order step refused on resend says which was not recorded", async ({
    page,
  }) => {
    const order = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c14";
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/dispatch`,
        body: { command_id: randomUUID() },
        label: "Відправлено",
        orderId: order,
        ambiguous: true,
      }),
    });
    await serve(page);
    const dispatches: string[] = [];
    await on(page, `/orders/${order}/dispatch`, async (route, request) => {
      dispatches.push(request.postData() ?? "");
      await route.fulfill({
        status: 422,
        json: {
          code: "VALIDATION_ERROR",
          message: "Invalid order transition",
          details: { status: "CANCELLED", action: "dispatch", recorded: false },
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByText(
        "Операцію «Відправлено» не записано: замовлення вже «Скасовано».",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: /^Операцію «.+» ще не підтверджено$/ }),
    ).toHaveCount(0);
    expect(dispatches).toHaveLength(1);
    expect(
      await page.evaluate((key) => localStorage.getItem(key), orderKey),
    ).toBeNull();
  });

  test("a kept order step with what it names spoiled on the phone is kept and checked as ever, said by its step alone (orders task list, P1-1)", async ({
    page,
  }) => {
    const order = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c16";
    const command = randomUUID();
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/dispatch`,
        body: { command_id: command },
        label: "Відправлено",
        orderId: order,
        ambiguous: true,
        // Never trusted: anything but a string is dropped, the command kept.
        shown: { not: "a line" },
      }),
    });
    await serve(page);
    const dispatches: unknown[] = [];
    await on(page, `/orders/${order}/dispatch`, async (route, request) => {
      dispatches.push(request.postDataJSON());
      await route.fulfill({
        status: 500,
        headers: { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" },
        json: { code: "INTERNAL_ERROR", message: "Внутрішня помилка сервера." },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const banner = page.locator("section.notice", {
      has: page.getByRole("heading", {
        name: "Операцію «Відправлено» ще не підтверджено",
      }),
    });
    await expect(banner).toContainText(
      "Операція «Відправлено» — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні.",
    );
    // The phone's copy kept without it.
    const stored = await page.evaluate(
      (key) => localStorage.getItem(key),
      orderKey,
    );
    expect(JSON.parse(stored ?? "{}")).not.toHaveProperty("shown");
    // Checked by itself on opening, exactly as kept, nothing only shown sent.
    await expect.poll(() => dispatches.length).toBeGreaterThan(0);
    expect(dispatches[0]).toEqual({ command_id: command });
  });

  test("a kept order step whose line to show is past its length is kept, said by its step alone (orders task list, P1-1)", async ({
    page,
  }) => {
    const order = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c17";
    const command = randomUUID();
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/dispatch`,
        body: { command_id: command },
        label: "Відправлено",
        orderId: order,
        ambiguous: true,
        shown: "Лоран шоколад · M ".repeat(80),
      }),
    });
    await serve(page);
    const dispatches: unknown[] = [];
    await on(page, `/orders/${order}/dispatch`, async (route, request) => {
      dispatches.push(request.postDataJSON());
      await route.fulfill({
        status: 500,
        headers: { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" },
        json: { code: "INTERNAL_ERROR", message: "Внутрішня помилка сервера." },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const banner = page.locator("section.notice", {
      has: page.getByRole("heading", {
        name: "Операцію «Відправлено» ще не підтверджено",
      }),
    });
    await expect(banner).toContainText(
      "Операція «Відправлено» — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні.",
    );
    // Checked by itself on opening, exactly as kept, nothing only shown sent.
    await expect.poll(() => dispatches.length).toBeGreaterThan(0);
    expect(dispatches[0]).toEqual({ command_id: command });
  });

  test("a kept order step whose resend meets a server error stays kept, and is never said not recorded", async ({
    page,
  }) => {
    const order = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c15";
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/dispatch`,
        body: { command_id: randomUUID() },
        label: "Відправлено",
        orderId: order,
        ambiguous: true,
      }),
    });
    await serve(page);
    const dispatches: string[] = [];
    await on(page, `/orders/${order}/dispatch`, async (route, request) => {
      dispatches.push(request.postData() ?? "");
      // An answer that proves nothing: it may have been recorded.
      await route.fulfill({
        status: 500,
        headers: { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" },
        json: { code: "INTERNAL_ERROR", message: "Внутрішня помилка сервера." },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByText(
        "Операцію «Відправлено» ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Номер запиту: 5a6b7c8d.",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(page.getByText(/«Відправлено» не записано/)).toHaveCount(0);
    // Kept from before it named its goods: the step alone (P1-1).
    const banner = page.locator("section.notice", {
      has: page.getByRole("heading", {
        name: "Операцію «Відправлено» ще не підтверджено",
      }),
    });
    await expect(banner).toBeVisible();
    await expect(banner).toContainText(
      "Операція «Відправлено» — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні.",
    );
    await expect(banner).toContainText(
      "Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано».",
    );
    expect(dispatches).toHaveLength(1);
    expect(
      await page.evaluate((key) => localStorage.getItem(key), orderKey),
    ).not.toBeNull();
  });

  test("a kept order step the server answered, whose order could not be read, says it is recorded and how to read it again, never «спробуйте ще раз» (owner decision, 2026-10-21)", async ({
    page,
  }) => {
    const order = randomUUID();
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/dispatch`,
        body: { command_id: randomUUID() },
        label: "Відправлено",
        orderId: order,
        acknowledged: true,
        ambiguous: false,
      }),
    });
    await serve(page);
    let answer: "failed" | "busy" | "lost" = "failed";
    let reads = 0;
    await on(page, `/orders/${order}`, async (route) => {
      reads += 1;
      if (answer === "lost") {
        await route.abort("connectionreset");
        return;
      }
      await route.fulfill(
        answer === "busy"
          ? {
              status: 429,
              json: {
                code: "TOO_MANY_REQUESTS",
                message: "Too many requests",
                details: { retry_after: 30 },
              },
            }
          : {
              status: 500,
              headers: {
                "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d",
              },
              json: { code: "INTERNAL_ERROR", message: "Internal error" },
            },
      );
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const recorded =
      "Операцію «Відправлено» записано. Замовлення не вдалося показати — натисніть «Оновити результат».";
    // A server's own failure keeps its request's number.
    await expect(
      page.getByText(`${recorded} Номер запиту: 5a6b7c8d.`, { exact: true }),
    ).toBeVisible();
    await expect(
      page.getByText(/ще не підтверджено|Спробуйте ще раз/),
    ).toHaveCount(0);
    // Recorded: over the till, the banner in the paid colours, never the
    // kept one (stage 2, orders task list, P0-1).
    await expect(
      page
        .locator("section.banner-recorded")
        .getByRole("heading", { name: "Операцію «Відправлено» записано" }),
    ).toBeVisible();
    await expect(page.locator("section.banner-kept, .stub-kept")).toHaveCount(
      0,
    );
    // The banner's own button reads the order again.
    const again = page.getByRole("button", { name: "Оновити результат" });
    await expect(again).toBeEnabled();
    // An answer with words of its own keeps them (review, 2026-10-21).
    answer = "busy";
    let before = reads;
    await again.click();
    await expect.poll(() => reads).toBeGreaterThan(before);
    await expect(
      page.getByText(
        "Забагато дій за короткий час. Зачекайте 30 с і повторіть.",
        {
          exact: true,
        },
      ),
    ).toBeVisible();
    await expect(page.getByText(/записано\. Замовлення/)).toHaveCount(0);
    // Out of reach: told so, as anywhere.
    answer = "lost";
    before = reads;
    await again.click();
    await expect.poll(() => reads).toBeGreaterThan(before);
    await expect(
      page.getByRole("alert").filter({ hasText: /^Сервер не відповідає/ }),
    ).toBeVisible();
    await expect(page.getByText(recorded, { exact: true })).toHaveCount(0);
  });

  test("a kept order step answered «not found» three times in a row asks for a manager (owner decision, 2026-10-19)", async ({
    page,
  }) => {
    const order = randomUUID();
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/dispatch`,
        body: { command_id: randomUUID() },
        label: "Відправлено",
        orderId: order,
        ambiguous: true,
      }),
    });
    await serve(page);
    const dispatches: string[] = [];
    let status = 404;
    await on(page, `/orders/${order}/dispatch`, async (route, request) => {
      dispatches.push(request.postData() ?? "");
      await route.fulfill({
        status,
        json: {
          code: status === 404 ? "NOT_FOUND" : "INTERNAL_ERROR",
          message: "Refused",
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const unconfirmed =
      "Операцію «Відправлено» ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться.";
    // The alert, never the banner's heading of the same words.
    const said = page
      .getByRole("alert")
      .filter({ hasText: /^Операцію «Відправлено» ще не підтверджено/ });
    await expect(said).toHaveText(unconfirmed);
    const again = page.getByRole("button", {
      name: "Перевірити результат замовлення",
    });
    await thriceNotFound(again, () => dispatches.length, said, unconfirmed);
    // Any other answer begins the count again.
    status = 500;
    await again.click();
    await expect.poll(() => dispatches.length).toBe(4);
    await expect(again).toBeEnabled();
    await expect(said).toHaveText(unconfirmed);
    status = 404;
    await again.click();
    await expect.poll(() => dispatches.length).toBe(5);
    await expect(again).toBeEnabled();
    await expect(said).toHaveText(unconfirmed);
  });

  /** A return kept on the phone, its money going back `way`. */
  function keptReturn(way: string): string {
    return JSON.stringify({
      key: randomUUID(),
      ambiguous: true,
      since: new Date(Date.now() - 3 * 60 * 60_000).toISOString(),
      body: {
        store_id: ids.store,
        sale_id: ids.sale,
        command_id: randomUUID(),
        lines: [
          {
            sale_item_id: item,
            quantity: 1,
            restock: true,
            condition: "INTACT",
          },
        ],
        reason: null,
        payment_method: way,
      },
    });
  }

  /** «Повернення», stubbed: no sales to list; returns answered by `answer`. */
  async function returns(
    page: Page,
    answer: (route: Route, way: string) => Promise<void>,
  ): Promise<string[]> {
    const sent: string[] = [];
    await holding(page, ["sale:refund", "sale:view"]);
    await on(page, "/sales", async (route) => {
      await route.fulfill({ json: { sales: [], has_more: false } });
    });
    await on(page, `/sales/${ids.sale}/refunds`, async (route, request) => {
      sent.push(request.postData() ?? "");
      const body = request.postDataJSON() as { payment_method: string };
      await answer(route, body.payment_method);
    });
    return sent;
  }

  async function recorded(route: Route, way: string): Promise<void> {
    await route.fulfill({
      status: 201,
      json: {
        id: randomUUID(),
        sale_id: ids.sale,
        store_id: ids.store,
        taken_at_store_id: null,
        total_amount: "3000.00",
        items: [
          {
            sale_item_id: item,
            quantity: 1,
            amount: "3000.00",
            condition: "INTACT",
            destination_location_id: ids.shared,
            display_name: `${coat} · M`,
          },
        ],
        credit: null,
        payment_method: way,
      },
    });
  }

  const ways = [
    {
      way: "CASH",
      live: "Поверніть покупцю 3 000,00 грн готівкою.",
      said: "Якщо гроші ще не повернули — поверніть покупцю 3 000,00 грн готівкою. Якщо вже повернули, поки сервер не відповідав, — не повертайте вдруге.",
    },
    {
      way: "CARD",
      live: "Поверніть 3 000,00 грн на картку покупця через термінал.",
      said: "Якщо гроші ще не повернули — поверніть 3 000,00 грн на картку покупця через термінал. Якщо вже повернули, поки сервер не відповідав, — не повертайте вдруге.",
    },
    {
      way: "TRANSFER",
      live: "Надішліть покупцю 3 000,00 грн переказом.",
      said: "Якщо гроші ще не повернули — надішліть покупцю 3 000,00 грн переказом. Якщо вже повернули, поки сервер не відповідав, — не повертайте вдруге.",
    },
  ];

  for (const { way, live, said } of ways)
    test(`a kept return by ${way} the phone confirms by itself says to give the money back only if nobody did`, async ({
      page,
    }) => {
      const stored = keptReturn(way);
      await seed(page, { [returnKey]: stored });
      await serve(page);
      const sent = await returns(page, recorded);
      await page.goto(launch());
      await openStore(page, /Подільський/);
      // Checked by itself on opening, with no tap, and recorded.
      await expect(
        page.getByRole("heading", { name: "Повернення записано один раз" }),
      ).toBeVisible();
      await expect(page.getByText(said, { exact: true })).toBeVisible();
      await expect(page.getByText(live, { exact: true })).toHaveCount(0);
      expect(sent).toHaveLength(1);
      expect(
        await page.evaluate((key) => localStorage.getItem(key), returnKey),
      ).toBeNull();
    });

  test("a kept return typed from paper the phone confirms says the money went back during the outage, and is resent with its mark", async ({
    page,
  }) => {
    const stored = JSON.parse(keptReturn("CASH")) as {
      body: Record<string, unknown>;
    };
    const outage = { by_user_id: null, at: null };
    stored.body.outage = outage;
    await seed(page, { [returnKey]: JSON.stringify(stored) });
    await serve(page);
    const sent = await returns(page, async (route, way) => {
      await route.fulfill({
        status: 201,
        json: {
          id: randomUUID(),
          sale_id: ids.sale,
          store_id: ids.store,
          taken_at_store_id: null,
          total_amount: "3000.00",
          items: [
            {
              sale_item_id: item,
              quantity: 1,
              amount: "3000.00",
              condition: "INTACT",
              destination_location_id: ids.shared,
              display_name: `${coat} · M`,
            },
          ],
          credit: null,
          payment_method: way,
          outage: { by_user_id: null, by: null, at: null },
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Повернення записано один раз" }),
    ).toBeVisible();
    await expect(
      page.getByText(
        "3 000,00 грн готівкою повернули під час збою — вдруге не повертайте.",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(page.getByText("Повернено під час збою")).toBeVisible();
    await expect(page.getByText(/Якщо гроші ще не повернули/)).toHaveCount(0);
    expect(sent).toHaveLength(1);
    expect(
      (JSON.parse(sent[0] ?? "{}") as { outage?: unknown }).outage,
    ).toEqual(outage);
  });

  for (const kept of [
    {
      name: "names the goods, the sum and the way it kept",
      shown: { lines: [{ name: coat, size: "M", units: 1 }], sum: "3000.00" },
      said: `Повернення: ${coat} · M × 1 · 3 000,00 грн готівкою — сервер не відповів. Двічі воно не запишеться, і гроші двічі не повернуться. Поки чекаємо, інші дії недоступні.`,
    },
    {
      name: "whose goods are not even a list names its units and way, and is still resent",
      shown: null,
      said: "Повернення 1 шт. · готівкою — сервер не відповів. Двічі воно не запишеться, і гроші двічі не повернуться. Поки чекаємо, інші дії недоступні.",
    },
    {
      name: "whose goods do not read names its units and way, and is still resent",
      shown: { lines: "щось інше", sum: 3000 },
      said: "Повернення 1 шт. · готівкою — сервер не відповів. Двічі воно не запишеться, і гроші двічі не повернуться. Поки чекаємо, інші дії недоступні.",
    },
  ])
    test(`a kept return reopened ${kept.name}, and never sends them`, async ({
      page,
    }) => {
      const stored = JSON.parse(keptReturn("CASH")) as {
        body: Record<string, unknown>;
      };
      stored.body.shown = kept.shown;
      await seed(page, { [returnKey]: JSON.stringify(stored) });
      await serve(page);
      // Still being written by its first send: kept, its banner shown.
      let first = true;
      const sent = await returns(page, async (route, way) => {
        if (first) {
          first = false;
          await route.fulfill({
            status: 409,
            json: {
              code: "IDEMPOTENCY_IN_PROGRESS",
              message: "An identical request is currently being processed",
            },
          });
        } else await recorded(route, way);
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await expect(page.getByText(kept.said, { exact: true })).toBeVisible();
      await page
        .getByRole("button", { name: "Перевірити результат повернення" })
        .click();
      await expect(
        page.getByRole("heading", { name: "Повернення записано один раз" }),
      ).toBeVisible();
      expect(sent).toHaveLength(2);
      expect(sent[1]).toBe(sent[0]);
      expect(JSON.parse(sent[0] ?? "{}")).not.toHaveProperty("shown");
    });

  test("a kept return confirmed by its button says the same", async ({
    page,
  }) => {
    const { said, live } = ways[2] ?? { said: "", live: "" };
    await seed(page, { [returnKey]: keptReturn("TRANSFER") });
    await serve(page);
    // Checked on opening, and still being written by its first send: kept,
    // with no change in whether the server answers.
    let first = true;
    const sent = await returns(page, async (route, way) => {
      if (first) {
        first = false;
        await route.fulfill({
          status: 409,
          json: {
            code: "IDEMPOTENCY_IN_PROGRESS",
            message: "An identical request is currently being processed",
          },
        });
      } else await recorded(route, way);
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByText(
        "Попередня спроба ще виконується. Зачекайте кілька секунд і перевірте результат.",
      ),
    ).toBeVisible();
    // Kept before it said its goods: its units and its way (P1-2).
    await expect(
      page.getByText(
        "Повернення 1 шт. · переказом — сервер не відповів. Двічі воно не запишеться, і гроші двічі не повернуться. Поки чекаємо, інші дії недоступні.",
        { exact: true },
      ),
    ).toBeVisible();
    const check = page.getByRole("button", {
      name: "Перевірити результат повернення",
    });
    await expect(check).toBeEnabled();
    // Its own tab: «Продаж» marked, «Повернути» the way open — held, as the
    // row is, while it is kept (navigation task list, P0-1).
    await expect(
      page
        .getByRole("navigation", { name: "Розділи" })
        .getByRole("button", { name: "Продаж", exact: true }),
    ).toHaveAttribute("aria-current", "page");
    const switchOf = tillWays(page);
    await expect(
      switchOf.getByRole("button", { name: "Повернути", exact: true }),
    ).toHaveAttribute("aria-current", "page");
    await expect(
      switchOf.getByRole("button", { name: "Продати", exact: true }),
    ).toBeDisabled();
    expect(sent).toHaveLength(1);
    await check.click();
    await expect(page.getByText(said, { exact: true })).toBeVisible();
    await expect(page.getByText(live, { exact: true })).toHaveCount(0);
    expect(sent).toHaveLength(2);
    expect(sent[1]).toBe(sent[0]);
  });

  test("a kept return of a sale paid in parts the phone confirms by itself says to give the cash back only if nobody did", async ({
    page,
  }) => {
    await seed(page, { [returnKey]: keptReturn("CASH") });
    await serve(page);
    // The goods' worth lowered the debt, and what was paid beyond it goes
    // back in cash.
    await returns(page, async (route, way) => {
      await route.fulfill({
        status: 201,
        json: {
          id: randomUUID(),
          sale_id: ids.sale,
          store_id: ids.store,
          taken_at_store_id: null,
          total_amount: "3000.00",
          items: [
            {
              sale_item_id: item,
              quantity: 1,
              amount: "3000.00",
              condition: "INTACT",
              destination_location_id: ids.shared,
              display_name: `${coat} · M`,
            },
          ],
          credit: {
            debt_reduced: "2000.00",
            cash_back: "1000.00",
            owed_after: "0.00",
          },
          payment_method: way,
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Повернення записано один раз" }),
    ).toBeVisible();
    await expect(
      page.getByText(
        "Якщо гроші ще не повернули — поверніть покупцю 1 000,00 грн готівкою. Якщо вже повернули, поки сервер не відповідав, — не повертайте вдруге.",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(
      page.getByText("Поверніть покупцю 1 000,00 грн готівкою.", {
        exact: true,
      }),
    ).toHaveCount(0);
  });

  test("a kept return of a sale paid in parts with nothing beyond the goods kept says no money goes back", async ({
    page,
  }) => {
    await seed(page, { [returnKey]: keptReturn("CASH") });
    await serve(page);
    await returns(page, async (route, way) => {
      await route.fulfill({
        status: 201,
        json: {
          id: randomUUID(),
          sale_id: ids.sale,
          store_id: ids.store,
          taken_at_store_id: null,
          total_amount: "3000.00",
          items: [
            {
              sale_item_id: item,
              quantity: 1,
              amount: "3000.00",
              condition: "INTACT",
              destination_location_id: ids.shared,
              display_name: `${coat} · M`,
            },
          ],
          credit: {
            debt_reduced: "3000.00",
            cash_back: "0.00",
            owed_after: "500.00",
          },
          payment_method: way,
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const notice = page.locator("section.notice", {
      has: page.getByRole("heading", { name: "Повернення записано один раз" }),
    });
    await expect(notice).toBeVisible();
    await expect(notice.locator(".hand-back-sum")).toHaveText("0,00 грн");
    await expect(notice).toContainText("Грошей покупцю не повертаємо.");
    await expect(notice).toContainText(
      "Борг покупця зменшено на 3 000,00 грн.",
    );
    await expect(notice).toContainText("Покупець ще винен 500,00 грн.");
    await expect(notice).not.toContainText(/Поверніть/i);
  });

  /** The kept return's notice, once the phone has settled it. */
  function confirmedReturn(page: Page) {
    return page.locator("section.notice", {
      has: page.getByRole("heading", { name: "Повернення записано один раз" }),
    });
  }

  test("a kept return of this store's own sale the phone confirms by itself says the goods went back where they were sold from", async ({
    page,
  }) => {
    await seed(page, { [returnKey]: keptReturn("CASH") });
    await serve(page);
    const sent = await returns(page, recorded);
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const confirmed = confirmedReturn(page);
    await expect(confirmed).toBeVisible();
    await expect(
      confirmed.getByText("Цілі: 1 шт. — на склад, з якого продали.", {
        exact: true,
      }),
    ).toBeVisible();
    await expect(confirmed.getByText(/вашого магазину/)).toHaveCount(0);
    await expect(confirmed.getByText(/гроші віддаєте ви/)).toHaveCount(0);
    expect(sent).toHaveLength(1);
  });

  /** Another store of the network, which sold from its own warehouse. */
  const otherStore = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c16";

  /**
   * A return taken here of the other store's sale, kept on the phone: this
   * store does not reach the warehouse it was sold from, so its coat goes to
   * `place`, one of this store's the seller chose (owner decisions,
   * 2026-10-01).
   */
  function keptElsewhere(place: string): string {
    return JSON.stringify({
      key: randomUUID(),
      ambiguous: true,
      since: new Date(Date.now() - 3 * 60 * 60_000).toISOString(),
      body: {
        store_id: ids.store,
        sale_id: ids.sale,
        command_id: randomUUID(),
        lines: [
          {
            sale_item_id: item,
            quantity: 1,
            restock: true,
            condition: "INTACT",
            location_id: place,
          },
        ],
        reason: null,
        elsewhere: true,
        payment_method: "CASH",
      },
    });
  }

  for (const read of [
    {
      name: "names the warehouse chosen",
      warehouses: [
        warehouse(ids.shared, "Спільний"),
        warehouse(ids.own, "Склад Б"),
      ],
      said: "Цілі: 1 шт. — на склад «Склад Б» вашого магазину.",
    },
    {
      // Closed since the seller chose it: no longer among this store's.
      name: "with that warehouse closed since, names none",
      warehouses: [warehouse(ids.shared, "Спільний")],
      said: "Цілі: 1 шт. — на склад вашого магазину.",
    },
  ])
    test(`a kept return of another store's sale, its warehouse chosen, the phone confirms by itself ${read.name}, and never says it went where it was sold from`, async ({
      page,
    }) => {
      await seed(page, { [returnKey]: keptElsewhere(ids.own) });
      await serve(page, read.warehouses);
      const sent = await returns(page, async (route, way) => {
        await route.fulfill({
          status: 201,
          json: {
            id: randomUUID(),
            sale_id: ids.sale,
            store_id: otherStore,
            taken_at_store_id: ids.store,
            total_amount: "3000.00",
            items: [
              {
                sale_item_id: item,
                quantity: 1,
                amount: "3000.00",
                condition: "INTACT",
                destination_location_id: ids.own,
                display_name: `${coat} · M`,
              },
            ],
            credit: null,
            payment_method: way,
          },
        });
      });
      // This store's warehouses, read for the name once the form is gone.
      let reads = 0;
      page.on("requestfinished", (request) => {
        if (new URL(request.url()).pathname === "/api/v1/stock-locations")
          reads += 1;
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      const confirmed = confirmedReturn(page);
      await expect(confirmed).toBeVisible();
      await expect(
        confirmed.getByText(
          "Товар куплено в іншому магазині мережі — гроші віддаєте ви.",
          { exact: true },
        ),
      ).toBeVisible();
      await expect(
        confirmed.getByText(
          "Якщо гроші ще не повернули — поверніть покупцю 3 000,00 грн готівкою. Якщо вже повернули, поки сервер не відповідав, — не повертайте вдруге.",
          { exact: true },
        ),
      ).toBeVisible();
      await expect(confirmed.getByText(/з якого продали/)).toHaveCount(0);
      await expect.poll(() => reads).toBeGreaterThan(0);
      await expect(
        confirmed.getByText(read.said, { exact: true }),
      ).toBeVisible();
      // The identical attempt, the warehouse it named included.
      expect(sent).toHaveLength(1);
      expect(JSON.parse(sent[0] ?? "{}")).toMatchObject({
        store_id: ids.store,
        lines: [{ location_id: ids.own }],
      });
    });

  for (const refusal of [
    {
      status: 409,
      code: "CONFLICT",
      said: "Повернення не записано. Дані змінилися, поки сервер не відповідав. Поверніться до списку в «Поверненні» й спробуйте ще раз.",
    },
    {
      status: 422,
      code: "VALIDATION_ERROR",
      said: "Повернення не записано. Перевірте, що повертають, і спробуйте ще раз.",
    },
  ])
    test(`a kept return refused on resend (${String(refusal.status)}) for a reason nothing more is known of says so in «Повернення»'s words, never an order's`, async ({
      page,
    }) => {
      await seed(page, { [returnKey]: keptReturn("CASH") });
      await serve(page);
      const sent = await returns(page, async (route) => {
        await route.fulfill({
          status: refusal.status,
          json: {
            code: refusal.code,
            message: "Refused",
            details: { recorded: false },
          },
        });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await expect(page.getByText(refusal.said, { exact: true })).toBeVisible();
      // Not a word of an order in what is said (the sections' row names theirs).
      await expect(
        page.getByRole("alert").filter({ hasText: /замовлен/i }),
      ).toHaveCount(0);
      expect(sent).toHaveLength(1);
      expect(
        await page.evaluate((key) => localStorage.getItem(key), returnKey),
      ).toBeNull();
    });

  for (const refusal of [
    {
      status: 409,
      code: "CONFLICT",
      why: "a conflict",
      said: "Повернення ще не підтверджено: сервер відповів, що дані змінилися. Перевірте результат ще раз — двічі воно не запишеться.",
    },
    {
      status: 422,
      code: "VALIDATION_ERROR",
      why: "a request not taken",
      said: "Повернення ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі воно не запишеться.",
    },
    // Not an answer about the return: never «спробуйте ще раз», the
    // request's number kept (owner decision, 2026-10-18).
    {
      status: 500,
      code: "INTERNAL_ERROR",
      why: "a server's error",
      said: "Повернення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Номер запиту: 5a6b7c8d.",
    },
  ])
    test(`a kept return still unconfirmed, refused for ${refusal.why}, says so in its own words and stays kept`, async ({
      page,
    }) => {
      await seed(page, { [returnKey]: keptReturn("CASH") });
      await serve(page);
      // Refused, but not said to have recorded nothing: an unknown outcome.
      const sent = await returns(page, async (route) => {
        await route.fulfill({
          status: refusal.status,
          headers: { "X-Request-ID": "5a6b7c8d-1e2f-4a3b-8c4d-5e6f7a8b9c0d" },
          json: { code: refusal.code, message: "Refused", details: {} },
        });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await expect(page.getByText(refusal.said, { exact: true })).toBeVisible();
      await expect(
        page.getByRole("heading", { name: "Повернення ще не підтверджено" }),
      ).toBeVisible();
      // Not a word of an order in what is said (owner decisions, 2026-10-18).
      await expect(
        page.getByRole("alert").filter({ hasText: /замовлен/i }),
      ).toHaveCount(0);
      expect(
        await page.evaluate((key) => localStorage.getItem(key), returnKey),
      ).not.toBeNull();
      // Sent once, by the phone itself; nothing invites another.
      expect(sent).toHaveLength(1);
    });

  test("a kept return answered «not found» three times in a row asks for a manager (owner decision, 2026-10-19)", async ({
    page,
  }) => {
    await seed(page, { [returnKey]: keptReturn("CASH") });
    await serve(page);
    const sent = await returns(page, async (route) => {
      await route.fulfill({
        status: 404,
        json: { code: "NOT_FOUND", message: "Not found" },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const unconfirmed =
      "Повернення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться.";
    const said = page.getByRole("alert");
    await expect(said).toHaveText(unconfirmed);
    await thriceNotFound(
      page.getByRole("button", { name: "Перевірити результат повернення" }),
      () => sent.length,
      said,
      unconfirmed,
    );
  });

  // The server answers whoever took a return what it recorded, though they
  // may no longer take returns, and says when nothing was (owner decision,
  // 2026-10-18). This person holds neither `sale:refund` nor `sale:view`.
  test("a kept return on a phone whose person may no longer take returns is answered as recorded: its result over the till, and the till free", async ({
    page,
  }) => {
    await seed(page, { [returnKey]: keptReturn("CASH") });
    await serve(page);
    const sent: string[] = [];
    await on(page, `/sales/${ids.sale}/refunds`, async (route, request) => {
      sent.push(request.postData() ?? "");
      await recorded(route, "CASH");
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Повернення записано один раз" }),
    ).toBeVisible();
    await expect(
      page.getByText(
        "Якщо гроші ще не повернули — поверніть покупцю 3 000,00 грн готівкою. Якщо вже повернули, поки сервер не відповідав, — не повертайте вдруге.",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Повернення ще не підтверджено" }),
    ).toHaveCount(0);
    expect(
      await page.evaluate((key) => localStorage.getItem(key), returnKey),
    ).toBeNull();
    // Over the till, never «Повернення», which this person does not have;
    // the till free.
    await expect(
      page.getByRole("heading", { name: "Продаж", exact: true }),
    ).toBeVisible();
    await expect(
      page.getByRole("switch", { name: "Вношу продаж з паперу" }),
    ).toBeEnabled();
    await expect(
      tillWays(page).getByRole("button", { name: "Повернути" }),
    ).toHaveCount(0);
    await expect(page.getByText(/Немає права/)).toHaveCount(0);
    expect(sent).toHaveLength(1);
  });

  test("a kept return on a phone whose person may no longer take returns, proven to have recorded nothing, says so and frees the till", async ({
    page,
  }) => {
    await seed(page, { [returnKey]: keptReturn("CASH") });
    await serve(page);
    const sent: string[] = [];
    await on(page, `/sales/${ids.sale}/refunds`, async (route, request) => {
      sent.push(request.postData() ?? "");
      await route.fulfill({
        status: 403,
        json: {
          code: "PERMISSION_DENIED",
          message: "Missing permission sale:refund",
          details: {
            permission: "sale:refund",
            store_id: ids.store,
            recorded: false,
          },
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    // What to do of money already handed back (owner decision, 2026-10-18).
    await expect(
      page.getByText(
        "Повернення не записано. Немає доступу до цієї операції або складу. Зверніться до менеджера. Якщо гроші вже повернули — передайте папір менеджеру, щоб внести повернення з паперу.",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Повернення ще не підтверджено" }),
    ).toHaveCount(0);
    expect(
      await page.evaluate((key) => localStorage.getItem(key), returnKey),
    ).toBeNull();
    // The till free.
    await expect(
      page.getByRole("heading", { name: "Продаж", exact: true }),
    ).toBeVisible();
    await expect(
      page.getByRole("switch", { name: "Вношу продаж з паперу" }),
    ).toBeEnabled();
    await expect(page.getByText(/Немає права/)).toHaveCount(0);
    expect(sent).toHaveLength(1);
  });

  const paper =
    "Якщо гроші вже повернули — передайте папір менеджеру, щоб внести повернення з паперу.";
  for (const refusal of [
    {
      status: 403,
      code: "LOCATION_ACCESS_DENIED",
      details: {},
      why: "warehouse is no longer reached",
      said: `Повернення не записано. Немає доступу до цієї операції або складу. Зверніться до менеджера. ${paper}`,
    },
    {
      status: 404,
      code: "NOT_FOUND",
      details: { reason: "WAREHOUSE_UNAVAILABLE" },
      why: "warehouse is closed",
      said: `Повернення не записано. Склад, куди йшов цей товар, закрито. Зверніться до менеджера. ${paper}`,
    },
    {
      status: 422,
      code: "VALIDATION_ERROR",
      details: { reason: "CHOOSE_A_WAREHOUSE" },
      why: "sold-from warehouse is no longer reached",
      said: `Повернення не записано. Цілий товар цього продажу йде на склад вашого магазину — оберіть його ще раз. ${paper}`,
    },
    {
      status: 409,
      code: "DAMAGED_RETURNS_UNAVAILABLE",
      details: { reason: "NOT_SET_UP" },
      why: "«Брак» is undone",
      said: `Повернення не записано. У цього магазину ще немає складу «Брак» для пошкодженого товару. Зверніться до власника. ${paper}`,
    },
    {
      // A 404 naming nothing is no warehouse of its: the shared words.
      status: 404,
      code: "NOT_FOUND",
      details: {},
      why: "sale is not found",
      said: "Повернення не записано. Не вдалося виконати операцію. Спробуйте ще раз.",
    },
  ])
    test(`a kept return whose ${refusal.why}, proven to have recorded nothing, says so, and frees the till`, async ({
      page,
    }) => {
      await seed(page, { [returnKey]: keptReturn("CASH") });
      await serve(page);
      // Its person still takes returns; the store's reach is what went
      // (owner decision, 2026-10-18).
      const sent = await returns(page, async (route) => {
        await route.fulfill({
          status: refusal.status,
          json: {
            code: refusal.code,
            message: "Refused",
            details: { ...refusal.details, recorded: false },
          },
        });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await expect(page.getByText(refusal.said, { exact: true })).toBeVisible();
      await expect(
        page.getByRole("heading", { name: "Повернення ще не підтверджено" }),
      ).toHaveCount(0);
      expect(
        await page.evaluate((key) => localStorage.getItem(key), returnKey),
      ).toBeNull();
      expect(sent).toHaveLength(1);
    });

  test("a kept return refused for the right, with nothing said of what was recorded, stays kept over the till, never «Немає права»", async ({
    page,
  }) => {
    await seed(page, { [returnKey]: keptReturn("CASH") });
    await serve(page);
    // A refusal that does not say nothing was recorded — a private
    // warehouse's rule, say, or a server from before 2026-10-18 — leaves
    // the outcome unknown.
    let asked = 0;
    await on(page, `/sales/${ids.sale}/refunds`, async (route) => {
      asked += 1;
      await route.fulfill({
        status: 403,
        json: {
          code: "PERMISSION_DENIED",
          message: "Permission denied",
          details: {},
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Повернення ще не підтверджено" }),
    ).toBeVisible();
    await expect.poll(() => asked).toBeGreaterThan(0);
    // Under the banner, what the server answered and whom to see; the
    // return stays kept, and the till beneath it is held while it does.
    await expect(
      page.getByText(
        "Немає доступу до цієї операції або складу. Зверніться до менеджера.",
        { exact: true },
      ),
    ).toBeVisible();
    expect(
      await page.evaluate((key) => localStorage.getItem(key), returnKey),
    ).not.toBeNull();
    // The till beneath it, held, never «Повернення» (returns task list,
    // P2-1).
    await expect(
      page.getByRole("heading", { name: "Продаж", exact: true }),
    ).toBeVisible();
    await expect(
      page.getByRole("switch", { name: "Вношу продаж з паперу" }),
    ).toBeDisabled();
    await expect(page.getByText(/Немає права/)).toHaveCount(0);
  });

  /** A payment or a write-off of a debt, kept, its answer never heard. */
  function keptDebt(kind: "payment" | "write-off"): string {
    return JSON.stringify({
      key: randomUUID(),
      ambiguous: true,
      body:
        kind === "payment"
          ? {
              kind,
              store_id: ids.store,
              credit_id: ids.credit,
              command_id: randomUUID(),
              amount: "500.00",
              payment_method: "CASH",
            }
          : {
              kind,
              store_id: ids.store,
              credit_id: ids.credit,
              command_id: randomUUID(),
              reason: "Покупець виїхав",
            },
    });
  }

  /**
   * The debt as the server answers a payment or a write-off recorded to
   * whoever may no longer make it: their own entry alone, no phone.
   */
  function debtAnswered(kind: "payment" | "write-off"): object {
    return {
      id: ids.credit,
      sale_id: ids.sale,
      store_id: ids.store,
      store_name: "Подільський",
      store_state: "ACTIVE",
      customer_name: "Оксана Петренко",
      customer_phone: null,
      amount: "3000.00",
      currency_code: "UAH",
      status: kind === "payment" ? "OPEN" : "WRITTEN_OFF",
      paid: kind === "payment" ? "1500.00" : "1000.00",
      returned: "0.00",
      cash_back: "0.00",
      written_off: kind === "payment" ? "0.00" : "2000.00",
      owed: kind === "payment" ? "1500.00" : "0.00",
      opened_at: "2026-10-01T10:00:00Z",
      last_payment_at: kind === "payment" ? "2026-10-21T10:00:00Z" : null,
      closed_at: kind === "payment" ? null : "2026-10-21T10:00:00Z",
      goods: [coat],
      entries: [
        {
          kind: kind === "payment" ? "PAYMENT" : "WRITE_OFF",
          amount: kind === "payment" ? "500.00" : "2000.00",
          cash_back: "0.00",
          at: "2026-10-21T10:00:00Z",
          by: "Оля",
          note: kind === "payment" ? null : "Покупець виїхав",
          taken_at: null,
          payment_method: kind === "payment" ? "CASH" : null,
          corrected: false,
          outage: null,
        },
      ],
      customer_erased_at: null,
    };
  }

  // Whoever may no longer take payments, or write off, is answered what
  // their own command recorded, or that nothing was, and the till is freed —
  // as a kept return (owner decisions, 2026-10-18 and 2026-10-21). Their
  // phone never turns to «Покупці» (credits task list, P2-1).
  for (const [kind, path, what, right] of [
    [
      "payment",
      "payments",
      "Внесок",
      "приймати внески. Зверніться до менеджера.",
    ],
    [
      "write-off",
      "write-off",
      "Списання",
      "списувати борги. Зверніться до власника.",
    ],
  ] as const)
    for (const answer of ["recorded", "nothing", "unproven"] as const)
      test(`a kept ${kind} on a phone whose person may no longer open «Покупці», answered ${answer}, says so over the till, never «Немає доступу до боргів» (owner decision, 2026-10-21)`, async ({
        page,
      }) => {
        await seed(page, { [creditKey]: keptDebt(kind) });
        await serve(page);
        // This person no longer holds `sale:credit` here.
        await on(page, "/me", async (route) => {
          await route.fulfill({
            json: {
              ...me,
              stores: me.stores.map((store) => ({
                ...store,
                permissions: store.permissions.filter(
                  (permission) => permission !== "sale:credit",
                ),
              })),
            },
          });
        });
        let asked = 0;
        await on(page, `/credits/${ids.credit}/${path}`, async (route) => {
          asked += 1;
          if (answer === "recorded") {
            // Its own, replayed.
            await route.fulfill({
              status: kind === "payment" ? 201 : 200,
              json: debtAnswered(kind),
            });
            return;
          }
          // Refused for the right: proven to have recorded nothing, or — an
          // older server, or someone else's command — saying nothing.
          await route.fulfill({
            status: 403,
            json: {
              code: "PERMISSION_DENIED",
              message: "Permission denied",
              details: {
                permission:
                  kind === "payment" ? "sale:credit" : "credit:write_off",
                store_id: ids.store,
                ...(answer === "nothing" ? { recorded: false } : {}),
              },
            },
          });
        });
        await page.goto(launch());
        await openStore(page, /Подільський/);
        await expect.poll(() => asked).toBeGreaterThan(0);
        const kept = () =>
          page.evaluate((key) => localStorage.getItem(key), creditKey);
        if (answer === "recorded") {
          await expect(
            page.getByRole("heading", { name: `${what} записано один раз` }),
          ).toBeVisible();
          expect(await kept()).toBeNull();
        } else if (answer === "nothing") {
          await expect(page.getByRole("alert")).toHaveText(
            `${what} не записано: у вас більше немає права ${right}${
              kind === "payment"
                ? " Якщо гроші вже взяли — передайте папір менеджеру, щоб внести внесок з паперу."
                : ""
            }`,
          );
          expect(await kept()).toBeNull();
        } else {
          await expect(
            page.getByRole("heading", { name: `${what} ще не підтверджено` }),
          ).toBeVisible();
          await expect(
            page.getByText(
              `${what} ще не підтверджено: у вас більше немає права ${right}`,
              { exact: true },
            ),
          ).toBeVisible();
          expect(await kept()).not.toBeNull();
        }
        // The till beneath it — free once settled, held while kept — never
        // «Покупці».
        await expect(
          page.getByRole("heading", { name: "Продаж", exact: true }),
        ).toBeVisible();
        const paper = page.getByRole("switch", {
          name: "Вношу продаж з паперу",
        });
        if (answer === "unproven") await expect(paper).toBeDisabled();
        else await expect(paper).toBeEnabled();
        await expect(
          page.getByRole("button", { name: /^Покупці( |$)/ }),
        ).toHaveCount(0);
        // Neither debts nor orders: no «Замовлення» in the menu (navigation
        // task list, P0-2; «Усе на бірці» task list, P0-4).
        await expect(
          menu(page).getByRole("button", { name: "Замовлення", exact: true }),
        ).toHaveCount(0);
        await expect(page.getByText(/Немає доступу/)).toHaveCount(0);
      });

  // A delivery, a stock correction, a stocktake's count, a sale, a new
  // order or an order's step kept while its person lost the right is answered to them
  // what it recorded, or that nothing was, and the phone settles; a refusal
  // proving nothing keeps it, said in the right's words, never «Немає
  // доступу» (owner decision, 2026-10-18; words to be confirmed).
  const order = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c17";
  const sold = JSON.parse(keptSale("CASH")) as { body: SaleBody };
  // Sent, as the server answers it.
  const sent = {
    id: order,
    store_id: ids.store,
    status: "DISPATCHED",
    sale_id: null,
    currency_code: "UAH",
    total: "1500.00",
    created_at: "2026-10-20T10:00:00Z",
    items: [
      {
        id: randomUUID(),
        product_variant_id: ids.variant,
        size_id: ids.size,
        source_location_id: ids.shared,
        quantity: 1,
        unit_price: "1500.00",
        discount_amount: "0.00",
        display_name: "Лоран шоколад",
        size_label: "M",
      },
    ],
    destination: "UKRAINE",
    carrier: "NOVA_POSHTA",
    waybill: null,
    abroad_note: null,
    payment_method: null,
    shipping_history: [],
    same_waybill: [],
  };
  for (const kept of [
    {
      name: "delivery",
      key: `birka:receipt-pending:${ids.organization}:${ids.user}:${ids.store}`,
      path: "/inventory/receipts",
      stored: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        body: {
          store_id: ids.store,
          command_id: randomUUID(),
          location_id: ids.shared,
          notes: null,
          lines: [
            {
              product_variant_id: ids.variant,
              size_id: ids.size,
              quantity: 1,
              acquisition_type: "PURCHASE",
              unit_cost: "1000.00",
            },
          ],
        },
      }),
      permission: "inventory:receive",
      status: 201,
      answer: { id: randomUUID() } as object,
      what: "Приймання",
      right: "приймати товар",
      paper: "",
    },
    {
      name: "stock correction",
      key: adjustmentKey,
      path: "/inventory/adjustments",
      stored: keptAdjustment({
        quantity_delta: -2,
        reason_code: "LOST",
        expected_quantity: null,
      }),
      permission: "inventory:adjust",
      status: 201,
      answer: { quantity_before: 3, quantity_after: 1 },
      what: "Коригування",
      right: "коригувати залишки",
      // A manager's own right: only the owner gives it back.
      whom: "власника",
      paper: "",
    },
    {
      name: "stocktake's count",
      key: `birka:stocktake-count-pending:${ids.organization}:${ids.user}:${ids.store}`,
      path: `/stocktakes/${stocktake}/counts`,
      stored: JSON.stringify({
        key: randomUUID(),
        ambiguous: true,
        body: {
          store_id: ids.store,
          command_id: randomUUID(),
          stocktake_id: stocktake,
          product_variant_id: ids.variant,
          size_id: ids.size,
          counted_quantity: 3,
          expected_quantity: 5,
        },
      }),
      permission: "inventory:adjust",
      status: 201,
      answer: { quantity_before: 5, counted_quantity: 3, quantity_delta: -2 },
      what: "Підрахунок",
      right: "проводити інвентаризацію",
      whom: "власника",
      paper: "",
    },
    {
      name: "sale",
      key: saleKey,
      path: "/sales",
      stored: JSON.stringify(sold),
      permission: "sale:create",
      status: 201,
      answer: receiptOf(sold.body),
      what: "Продаж",
      right: "продавати",
      paper:
        " Якщо товар уже віддали покупцю — передайте папір менеджеру, щоб внести продаж з паперу.",
    },
    {
      name: "new order",
      key: orderKey,
      path: "/orders",
      stored: JSON.stringify({
        path: "/orders",
        body: {
          store_id: ids.store,
          command_id: randomUUID(),
          lines: [
            {
              product_variant_id: ids.variant,
              size_id: ids.size,
              source_location_id: ids.shared,
              quantity: 1,
              unit_price: "1500.00",
              discount_amount: "0.00",
            },
          ],
          destination: "UKRAINE",
          carrier: "NOVA_POSHTA",
        },
        label: "Резервування замовлення",
        ambiguous: true,
      }),
      permission: "sale:create",
      status: 201,
      answer: { ...sent, status: "READY_TO_DISPATCH" },
      what: "Операцію «Резервування замовлення»",
      right: "працювати із замовленнями",
      paper: "",
    },
    {
      name: "order's step",
      key: orderKey,
      path: `/orders/${order}/dispatch`,
      stored: JSON.stringify({
        path: `/orders/${order}/dispatch`,
        body: { command_id: randomUUID() },
        label: "Відправлено",
        orderId: order,
        ambiguous: true,
      }),
      permission: "sale:create",
      status: 200,
      answer: sent,
      what: "Операцію «Відправлено»",
      right: "працювати із замовленнями",
      paper: "",
    },
  ])
    for (const answer of ["recorded", "nothing", "unproven"] as const)
      test(`a kept ${kept.name} whose person lost the right, answered ${answer}, says so in the right's words, never «Немає доступу» (owner decision, 2026-10-18)`, async ({
        page,
      }) => {
        await seed(page, { [kept.key]: kept.stored });
        const server = await serve(page);
        // This person no longer holds the right here.
        await on(page, "/me", async (route) => {
          await route.fulfill({
            json: {
              ...me,
              stores: me.stores.map((store) => ({
                ...store,
                permissions: store.permissions.filter(
                  (permission) => permission !== kept.permission,
                ),
              })),
            },
          });
        });
        let asked = 0;
        const reply = async (route: Route): Promise<void> => {
          asked += 1;
          if (answer === "recorded") {
            // Its own, replayed.
            await route.fulfill({ status: kept.status, json: kept.answer });
            return;
          }
          // Refused for the right: proven to have recorded nothing, or —
          // someone else's command, another request under it — saying
          // nothing.
          await route.fulfill({
            status: 403,
            json: {
              code: "PERMISSION_DENIED",
              message: "Permission denied",
              details: {
                permission: kept.permission,
                store_id: ids.store,
                ...(answer === "nothing" ? { recorded: false } : {}),
              },
            },
          });
        };
        if (kept.name === "sale") server.sale = reply;
        else await on(page, kept.path, reply);
        // Recorded, the order no longer this person's to read: the step's
        // own answer stands, never a read it can never make.
        let read = 0;
        await on(page, `/orders/${order}`, async (route) => {
          read += 1;
          await route.fulfill({
            status: 403,
            json: {
              code: "PERMISSION_DENIED",
              message: "Permission denied",
              details: { permission: "sale:view", store_id: ids.store },
            },
          });
        });
        await page.goto(launch());
        await openStore(page, /Подільський/);
        await expect.poll(() => asked).toBeGreaterThan(0);
        const stored = () =>
          page.evaluate((key) => localStorage.getItem(key), kept.key);
        if (answer === "recorded") {
          // Over the screen they are on: an order's too, which this person
          // may no longer read.
          await expect(
            page.getByRole("heading", {
              name: `${kept.what} записано один раз`,
            }),
          ).toBeVisible();
          await expect.poll(stored).toBeNull();
          if (kept.name === "order's step" || kept.name === "new order")
            expect(read).toBe(1);
        } else if (answer === "nothing") {
          await expect(
            page.getByRole("alert").filter({ hasText: kept.what }),
          ).toHaveText(
            `${kept.what} не записано: у вас більше немає права ${kept.right}. Зверніться до ${kept.whom ?? "менеджера"}.${kept.paper}`,
          );
          await expect.poll(stored).toBeNull();
        } else {
          await expect(
            page.getByText(
              `${kept.what} ще не підтверджено: у вас більше немає права ${kept.right}. Зверніться до ${kept.whom ?? "менеджера"}.`,
              { exact: true },
            ),
          ).toBeVisible();
          expect(await stored()).not.toBeNull();
        }
        await expect(page.getByText(/Немає доступу/)).toHaveCount(0);
      });

  // The rest of the kept commands, as a sale's (decided 2026-12-01): a
  // return to a supplier, an invoice's payment, «Каса»'s count and expense,
  // a correction of the catalogue's, a store's state and a basket found
  // empty on the shelf, kept while their person lost the right. Answered
  // what it recorded, or that nothing was, the phone settles; a refusal
  // proving nothing keeps it, in the right's words, never «Немає доступу».
  // Those whose screen this person may no longer open say it over the
  // screen they are on (words to be confirmed).
  const invoice = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c18";
  const supplier = {
    id: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c19",
    name: "Тканини",
  };
  const journalOf = (scope: string): string =>
    `birka:${scope}:${ids.organization}:${ids.user}:${ids.store}`;
  const keptBody = (body: object): string =>
    JSON.stringify({
      key: randomUUID(),
      ambiguous: true,
      body: { store_id: ids.store, command_id: randomUUID(), ...body },
    });
  const shelf = JSON.parse(keptSale("CASH")) as {
    body: Omit<SaleBody, "payment_method">;
  };
  for (const kept of [
    {
      name: "return to a supplier",
      key: journalOf("supplier-return-pending"),
      path: "/supplier-returns",
      stored: keptBody({
        location_id: ids.shared,
        supplier_id: supplier.id,
        lines: [
          { product_variant_id: ids.variant, size_id: ids.size, quantity: 1 },
        ],
        note: null,
      }),
      lose: "supplier:return",
      permission: "supplier:return",
      storeId: ids.store as string | null,
      status: 201,
      answer: {
        id: randomUUID(),
        supplier,
        stock_lot_id: null,
        lines: [{ display_name: coat, size: "M", quantity: 1 }],
      } as object,
      // Checked by its button alone, as before.
      check: "Перевірити результат повернення" as string | null,
      what: "Повернення постачальнику",
      done: "Повернення постачальнику записано один раз",
      nothing: "Повернення постачальнику",
      right: "повертати товар постачальникам",
      whom: "власника",
    },
    {
      name: "payment of an invoice",
      key: journalOf("supplier-invoice-pending"),
      path: `/supplier-invoices/${invoice}/payments`,
      stored: keptBody({
        kind: "payment",
        invoice_id: invoice,
        amount: "500.00",
      }),
      lose: "supplier:debt",
      permission: "supplier:debt",
      storeId: ids.store,
      status: 201,
      answer: {
        id: invoice,
        supplier,
        status: "OPEN",
        amount: "1000.00",
        owed: "500.00",
      },
      check: "Перевірити результат оплати",
      what: "Оплату",
      done: "Оплату записано один раз",
      nothing: "Оплату",
      right: "вести борги постачальникам",
      whom: "власника",
    },
    {
      name: "count of «Каса»",
      key: journalOf("cash-pending"),
      path: "/cash/closes",
      stored: keptBody({
        command: "close",
        counted: "2000.00",
        counted_at: new Date(Date.now() - 30 * 60_000).toISOString(),
        after_close_id: null,
      }),
      lose: "cash:close",
      permission: "cash:close",
      storeId: ids.store,
      status: 201,
      answer: { id: randomUUID() },
      check: null,
      what: "Підрахунок",
      line: `Підрахунок ${grn("2000.00")}`,
      done: "Підрахунок записано один раз",
      nothing: "Підрахунок",
      right: "закривати касу",
      whom: "менеджера",
    },
    {
      name: "expense from «Каса»",
      key: journalOf("cash-pending"),
      path: "/cash/movements",
      stored: keptBody({
        command: "movement",
        movement_kind: "EXPENSES",
        amount: "150.00",
        note: null,
        after_close_id: null,
      }),
      // «Каса» no longer theirs to open: its right to close taken too.
      lose: "cash:close",
      permission: "cash:expense",
      storeId: ids.store,
      status: 201,
      answer: { id: randomUUID() },
      check: null,
      what: "Видачу",
      line: `Видача ${grn("150.00")} · Витрати`,
      done: "Видачу записано один раз",
      nothing: "Видачу",
      right: "записувати витрати з каси",
      whom: "менеджера",
    },
    {
      name: "correction of the catalogue",
      key: journalOf("catalog-correction-pending"),
      path: `/catalog/models/${ids.variant}/retire`,
      stored: keptBody({ kind: "retire", product_variant_id: ids.variant }),
      lose: "catalog:merge",
      permission: "catalog:merge",
      storeId: ids.store,
      status: 200,
      answer: { id: randomUUID() },
      check: null,
      what: "Зміну каталогу",
      done: "Зміну каталогу записано один раз",
      nothing: "Зміну каталогу",
      right: "виправляти каталог",
      whom: "власника",
    },
    {
      name: "store's state",
      key: journalOf("store-state-pending"),
      path: `/stores/${ids.store}/state`,
      stored: keptBody({
        target_id: ids.store,
        state: "BLOCKED",
        reason: "Перевірка",
      }),
      // Held across the network, never a store's.
      lose: "store:manage",
      permission: "store:manage",
      storeId: null,
      status: 200,
      answer: { id: ids.store },
      check: null,
      what: "Зміну стану магазину",
      done: "Зміну стану магазину записано один раз",
      nothing: "Зміну стану магазину",
      right: "керувати магазинами мережі",
      whom: "власника",
    },
    {
      name: "basket found empty on the shelf",
      key: saleKey,
      path: "/shelf-shortages",
      stored: JSON.stringify({
        ...shelf,
        emptyShelf: true,
        body: {
          ...shelf.body,
          payment_method: undefined,
          missing_in_store: [{ line_index: 0, quantity: 0 }],
        },
      }),
      lose: "sale:create",
      permission: "sale:create",
      storeId: ids.store,
      status: 201,
      answer: { id: randomUUID(), store_id: ids.store, lines: [] },
      check: null,
      what: "Запис нестачі",
      done: "Продажу не було",
      nothing: "Нестачу",
      right: "продавати",
      whom: "менеджера",
    },
    {
      // A manager made a seller: the right to mark a shortage during a sale
      // is a manager's own, only the owner gives it back (review of the
      // owner pack, 2026-12-02).
      name: "empty shelf of a manager made a seller",
      key: saleKey,
      path: "/shelf-shortages",
      stored: JSON.stringify({
        ...shelf,
        emptyShelf: true,
        body: {
          ...shelf.body,
          payment_method: undefined,
          missing_in_store: [{ line_index: 0, quantity: 0 }],
        },
      }),
      lose: "inventory:report_missing_during_sale",
      permission: "inventory:report_missing_during_sale",
      storeId: ids.store,
      status: 201,
      answer: { id: randomUUID(), store_id: ids.store, lines: [] },
      check: null,
      what: "Запис нестачі",
      done: "Продажу не було",
      nothing: "Нестачу",
      right: "позначати нестачу під час продажу",
      whom: "власника",
    },
  ])
    for (const answer of ["recorded", "nothing", "unproven"] as const)
      test(`a kept ${kept.name} whose person lost the right, answered ${answer}, says so in the right's words, never «Немає доступу» (decided 2026-12-01)`, async ({
        page,
      }) => {
        await seed(page, { [kept.key]: kept.stored });
        await serve(page);
        // This person no longer holds the right here.
        let meReads = 0;
        await on(page, "/me", async (route) => {
          meReads += 1;
          await route.fulfill({
            json: {
              ...me,
              stores: me.stores.map((store) => ({
                ...store,
                permissions: store.permissions.filter(
                  (permission) => permission !== kept.lose,
                ),
              })),
            },
          });
        });
        let asked = 0;
        // Answered once the store is open: what it reads again after is its.
        let release = (): void => undefined;
        const opened = new Promise<void>((resolve) => {
          release = resolve;
        });
        await on(page, kept.path, async (route) => {
          asked += 1;
          await opened;
          if (answer === "recorded") {
            // Its own, replayed.
            await route.fulfill({ status: kept.status, json: kept.answer });
            return;
          }
          // Refused for the right: proven to have recorded nothing, or —
          // someone else's command — saying nothing.
          await route.fulfill({
            status: 403,
            json: {
              code: "PERMISSION_DENIED",
              message: "Permission denied",
              details: {
                permission: kept.permission,
                store_id: kept.storeId,
                ...(answer === "nothing" ? { recorded: false } : {}),
              },
            },
          });
        });
        await page.goto(launch());
        await openStore(page, /Подільський/);
        const readBefore = meReads;
        release();
        if (kept.check !== null)
          await page.getByRole("button", { name: kept.check }).click();
        await expect.poll(() => asked).toBe(1);
        // Over the screen they are on, its screen shut to them: `KeptAway`'s,
        // every one checked by itself but the shelf's, the till's own.
        const away = kept.check === null && kept.key !== saleKey;
        const stored = () =>
          page.evaluate((key) => localStorage.getItem(key), kept.key);
        const right = `у вас більше немає права ${kept.right}. Зверніться до ${kept.whom}.`;
        if (answer === "recorded") {
          await expect(
            page.getByRole("heading", { name: kept.done }),
          ).toBeVisible();
          await expect.poll(stored).toBeNull();
          // A store's state confirmed: the stores read again, this person's
          // own among them, as «Магазини» does (review, 2026-12-01).
          if (kept.name === "store's state")
            await expect.poll(() => meReads).toBeGreaterThan(readBefore);
        } else if (answer === "nothing") {
          const said = page.getByText(`${kept.nothing} не записано: ${right}`, {
            exact: true,
          });
          await expect(said).toBeVisible();
          await expect.poll(stored).toBeNull();
          // Put away once read (review, 2026-12-01).
          if (away) {
            await page
              .getByRole("alert")
              .filter({ has: said })
              .getByRole("button", { name: "Зрозуміло" })
              .click();
            await expect(said).toHaveCount(0);
          }
        } else {
          await expect(
            page.getByText(`${kept.what} ще не підтверджено: ${right}`, {
              exact: true,
            }),
          ).toBeVisible();
          expect(await stored()).not.toBeNull();
          // Its plate over the screen names which one waits and for how
          // much, where the attempt holds it: its own screen is shut
          // (design check, 2026-12-26).
          if (away)
            await expect(
              page
                .locator("section.notice")
                .filter({
                  has: page.getByRole("heading", {
                    name: `${kept.what} ще не підтверджено`,
                    exact: true,
                  }),
                })
                .locator("p")
                .first(),
            ).toHaveText(
              `${"line" in kept ? `${kept.line}. ` : ""}Невідомо, чи записано цю операцію. Перевірте результат — двічі її не запишуть.`,
            );
        }
        await expect(page.getByText(/Немає доступу/)).toHaveCount(0);
      });

  for (const answer of ["nothing", "unproven"] as const)
    test(`a kept expense whose person lost only its right, answered ${answer}, says so on «Каса», still theirs to open, in the right's words (decided 2026-12-01)`, async ({
      page,
    }) => {
      const key = journalOf("cash-pending");
      await seed(page, {
        [key]: keptBody({
          command: "movement",
          movement_kind: "EXPENSES",
          amount: "150.00",
          note: null,
          after_close_id: null,
        }),
      });
      // Still closing «Каса», no longer recording its expenses.
      await serve(page);
      let asked = 0;
      await on(page, "/cash/movements", async (route) => {
        asked += 1;
        await route.fulfill({
          status: 403,
          json: {
            code: "PERMISSION_DENIED",
            message: "Permission denied",
            details: {
              permission: "cash:expense",
              store_id: ids.store,
              ...(answer === "nothing" ? { recorded: false } : {}),
            },
          },
        });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await expect.poll(() => asked).toBe(1);
      const right =
        "у вас більше немає права записувати витрати з каси. Зверніться до менеджера.";
      await expect(
        page.getByText(
          answer === "nothing"
            ? `Видачу не записано: ${right}`
            : `Видачу ще не підтверджено: ${right}`,
          { exact: true },
        ),
      ).toBeVisible();
      await expect(page.getByText(/Немає доступу/)).toHaveCount(0);
    });

  test("a shortage recorded, its reading refused to whoever may no longer read the store's sales, is asked for again under its command, never held by a read it can never make (decided 2026-12-01)", async ({
    page,
  }) => {
    const recorded = randomUUID();
    await seed(page, {
      [saleKey]: JSON.stringify({
        ...shelf,
        emptyShelf: true,
        acknowledged: true,
        shelfId: recorded,
        body: {
          ...shelf.body,
          payment_method: undefined,
          missing_in_store: [{ line_index: 0, quantity: 0 }],
        },
      }),
    });
    await serve(page);
    let read = 0;
    await on(page, `/shelf-shortages/${recorded}`, async (route) => {
      read += 1;
      await route.fulfill({
        status: 403,
        json: {
          code: "PERMISSION_DENIED",
          message: "Permission denied",
          details: { permission: "sale:view", store_id: ids.store },
        },
      });
    });
    const asked: unknown[] = [];
    await on(page, "/shelf-shortages", async (route, request) => {
      asked.push(request.postDataJSON());
      // Its own, replayed.
      await route.fulfill({
        status: 201,
        json: { id: recorded, store_id: ids.store, lines: [] },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Продажу не було" }),
    ).toBeVisible();
    expect(read).toBe(1);
    // The very command, once.
    expect(asked).toEqual([
      expect.objectContaining({ command_id: shelf.body.command_id }),
    ]);
    await expect
      .poll(() => page.evaluate((key) => localStorage.getItem(key), saleKey))
      .toBeNull();
  });

  test("a kept «Клієнт забрав» of whoever lost the right, proven unrecorded, hands the paper to a manager at the order's prices (owner decision, 2026-10-18)", async ({
    page,
  }) => {
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/collect`,
        body: { command_id: randomUUID(), payment_method: "CASH" },
        label: "Клієнт забрав",
        orderId: order,
        ambiguous: true,
      }),
    });
    await serve(page);
    await on(page, `/orders/${order}/collect`, async (route) => {
      await route.fulfill({
        status: 403,
        json: {
          code: "PERMISSION_DENIED",
          message: "Permission denied",
          details: {
            permission: "sale:create",
            store_id: ids.store,
            recorded: false,
          },
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("alert").filter({ hasText: "Клієнт забрав" }),
    ).toHaveText(
      "Операцію «Клієнт забрав» не записано: у вас більше немає права працювати із замовленнями. Зверніться до менеджера. Якщо товар уже віддали — передайте папір менеджеру, щоб внести продаж з паперу за цінами замовлення.",
    );
    await expect
      .poll(() => page.evaluate((key) => localStorage.getItem(key), orderKey))
      .toBeNull();
  });

  test("a kept «Клієнт забрав» answered as recorded to whoever may no longer read orders says so over the screen they are on, never on a card they cannot open (owner decision, 2026-10-18; review)", async ({
    page,
  }) => {
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/collect`,
        body: { command_id: randomUUID(), payment_method: "CASH" },
        label: "Клієнт забрав",
        orderId: order,
        ambiguous: true,
      }),
    });
    await serve(page);
    // Neither selling nor reading sales here any more: no «Замовлення».
    await on(page, "/me", async (route) => {
      await route.fulfill({
        json: {
          ...me,
          stores: me.stores.map((store) => ({
            ...store,
            permissions: store.permissions.filter(
              (permission) =>
                permission !== "sale:create" && permission !== "sale:view",
            ),
          })),
        },
      });
    });
    let asked = 0;
    await on(page, `/orders/${order}/collect`, async (route) => {
      asked += 1;
      await route.fulfill({
        json: {
          ...sent,
          status: "COLLECTED",
          sale_id: randomUUID(),
          payment_method: "CASH",
        },
      });
    });
    await on(page, `/orders/${order}`, async (route) => {
      await route.fulfill({
        status: 403,
        json: {
          code: "PERMISSION_DENIED",
          message: "Permission denied",
          details: { permission: "sale:view", store_id: ids.store },
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect.poll(() => asked).toBeGreaterThan(0);
    await expect(
      page.getByRole("heading", {
        name: "Операцію «Клієнт забрав» записано один раз",
      }),
    ).toBeVisible();
    await expect
      .poll(() => page.evaluate((key) => localStorage.getItem(key), orderKey))
      .toBeNull();
    await page.getByRole("button", { name: "Зрозуміло" }).click();
    await expect(
      page.getByRole("heading", {
        name: "Операцію «Клієнт забрав» записано один раз",
      }),
    ).toHaveCount(0);
    await expect(page.getByText(/Немає доступу/)).toHaveCount(0);
  });

  test("a kept sale refused at a private warehouse no longer theirs, proven unrecorded, names the warehouse, never the right to sell (owner decision, 2026-10-18)", async ({
    page,
  }) => {
    await seed(page, { [saleKey]: keptSale("CASH") });
    const server = await serve(page);
    server.sale = async (route) => {
      await route.fulfill({
        status: 403,
        json: {
          code: "PERMISSION_DENIED",
          message: "Private stock location requires a direct permission",
          details: {
            permission: "sale:create",
            store_id: ids.store,
            reason: "PRIVATE_WAREHOUSE",
            recorded: false,
          },
        },
      });
    };
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("alert").filter({ hasText: "Продаж не записано" }),
    ).toHaveText(
      "Продаж не записано: у вас більше немає доступу до цього складу. Зверніться до менеджера. Якщо товар уже віддали покупцю — передайте папір менеджеру, щоб внести продаж з паперу.",
    );
    await expect
      .poll(() => page.evaluate((key) => localStorage.getItem(key), saleKey))
      .toBeNull();
  });

  test("a kept payment answered three times in a row that the server did not take the request asks for a manager (owner decision, 2026-10-21)", async ({
    page,
  }) => {
    await seed(page, { [creditKey]: keptDebt("payment") });
    await serve(page);
    let status = 400;
    const sent: string[] = [];
    await on(
      page,
      `/credits/${ids.credit}/payments`,
      async (route, request) => {
        sent.push(request.postData() ?? "");
        await route.fulfill({
          status,
          json: {
            code:
              status === 500
                ? "INTERNAL_ERROR"
                : status === 422
                  ? "VALIDATION_ERROR"
                  : "BAD_REQUEST",
            message: "Refused",
            details: {},
          },
        });
      },
    );
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const notTaken =
      "Внесок ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі він не запишеться.";
    const said = page
      .getByRole("alert")
      .filter({ hasText: /^Внесок ще не підтверджено/ });
    await expect(said).toHaveText(notTaken);
    const check = page.getByRole("button", {
      name: "Перевірити результат внеску",
    });
    // A 400, then a 422: the second and the third in a row, whichever.
    await check.click();
    await expect.poll(() => sent.length).toBe(2);
    await expect(check).toBeEnabled();
    await expect(said).toHaveText(notTaken);
    status = 422;
    await check.click();
    await expect.poll(() => sent.length).toBe(3);
    await expect(check).toBeEnabled();
    await expect(said).toHaveText(
      `${notTaken} Зверніться до менеджера: нехай перевірить, чи записано.`,
    );
    // A server's failure begins the count again.
    status = 500;
    await check.click();
    await expect.poll(() => sent.length).toBe(4);
    await expect(check).toBeEnabled();
    await expect(said).not.toContainText("Зверніться до менеджера");
  });

  test("a kept payment's «not found» count is kept when Telegram reopens the app, and a count found on the phone is read, a malformed one as none (owner decision, 2026-10-21)", async ({
    page,
  }) => {
    await seed(page, { [creditKey]: keptDebt("payment") });
    await serve(page);
    const sent: string[] = [];
    await on(
      page,
      `/credits/${ids.credit}/payments`,
      async (route, request) => {
        sent.push(request.postData() ?? "");
        await route.fulfill({
          status: 404,
          json: { code: "NOT_FOUND", message: "Refused" },
        });
      },
    );
    await page.goto(launch());
    await openStore(page, /Подільський/);
    const unconfirmed =
      "Внесок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться.";
    const said = page
      .getByRole("alert")
      .filter({ hasText: /^Внесок ще не підтверджено/ });
    await expect(said).toHaveText(unconfirmed);
    const check = page.getByRole("button", {
      name: "Перевірити результат внеску",
    });
    await check.click();
    await expect.poll(() => sent.length).toBe(2);
    await expect(check).toBeEnabled();
    await expect(said).toHaveText(unconfirmed);
    for (const body of sent) expect(body).not.toContain("misses");
    // Reopened: its own check is the third in a row.
    await page.goto("about:blank");
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect.poll(() => sent.length).toBe(3);
    await expect(said).toHaveText(
      `${unconfirmed} Зверніться до менеджера: нехай перевірить, чи записано.`,
    );
    // A count that is not one, on the phone — written as text, though it
    // reads as three: none, and the payment read as ever, never «cannot be
    // read».
    await page.evaluate((key) => {
      const kept = JSON.parse(localStorage.getItem(key) ?? "{}") as object;
      localStorage.setItem(key, JSON.stringify({ ...kept, misses: "3" }));
    }, creditKey);
    await page.goto("about:blank");
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect.poll(() => sent.length).toBe(4);
    await expect(check).toBeEnabled();
    await expect(said).toHaveText(unconfirmed);
    await expect(
      page.getByText("Не вдалося прочитати збережений внесок", {
        exact: false,
      }),
    ).toHaveCount(0);
  });

  test("a kept order step's «not found» count is kept when Telegram reopens the app (owner decision, 2026-10-21)", async ({
    page,
  }) => {
    const order = randomUUID();
    // Two «not found» already counted on an earlier visit.
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/dispatch`,
        body: { command_id: randomUUID() },
        label: "Відправлено",
        orderId: order,
        ambiguous: true,
        misses: 2,
      }),
    });
    await serve(page);
    const dispatches: string[] = [];
    await on(page, `/orders/${order}/dispatch`, async (route, request) => {
      dispatches.push(request.postData() ?? "");
      await route.fulfill({
        status: 404,
        json: { code: "NOT_FOUND", message: "Refused" },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect.poll(() => dispatches.length).toBe(1);
    // Its own check on opening is the third in a row.
    await expect(
      // The alert, never the banner's heading of the same words.
      page
        .getByRole("alert")
        .filter({ hasText: /^Операцію «Відправлено» ще не підтверджено/ }),
    ).toHaveText(
      "Операцію «Відправлено» ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Зверніться до менеджера: нехай перевірить, чи записано.",
    );
    expect(dispatches[0]).not.toContain("misses");
    expect(
      await page.evaluate(
        (key) => JSON.parse(localStorage.getItem(key) ?? "{}") as unknown,
        orderKey,
      ),
    ).toMatchObject({ misses: 3 });
  });

  test("a kept payment answered that the server did not take the request (a 400) says so, as one answered with a 422 (owner decision, 2026-10-21)", async ({
    page,
  }) => {
    await seed(page, { [creditKey]: keptDebt("payment") });
    await serve(page);
    await on(page, `/credits/${ids.credit}/payments`, async (route) => {
      await route.fulfill({
        status: 400,
        json: { code: "BAD_REQUEST", message: "Refused", details: {} },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("alert").filter({ hasText: /^Внесок ще не підтверджено/ }),
    ).toHaveText(
      "Внесок ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі він не запишеться.",
    );
  });

  test("a kept payment on a phone whose person may take payments still turns to its screen, now «Продаж» › «Внесок» («Усе на бірці» task list, P0-3)", async ({
    page,
  }) => {
    await seed(page, { [creditKey]: keptDebt("payment") });
    await serve(page);
    await on(page, `/credits/${ids.credit}/payments`, async (route) => {
      await route.fulfill({
        status: 500,
        json: { code: "INTERNAL_ERROR", message: "Internal error" },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page
        .locator(".stub-notice .stub-kept")
        .getByRole("heading", { name: "Внесок ще не підтверджено" }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Продаж", exact: true }),
    ).toBeVisible();
    await expect(
      page.getByRole("button", { name: "Продаж", exact: true }),
    ).toHaveAttribute("aria-current", "page");
    await expect(
      tillWays(page).getByRole("button", { name: "Внесок", exact: true }),
    ).toHaveAttribute("aria-current", "page");
  });

  test("a kept write-off, never made at the till, turns to «Ще» › «Покупці» on a phone whose person may take payments, never to «Продаж» › «Внесок» (review, 2026-10-29; «Усе на бірці» task list, P0-4)", async ({
    page,
  }) => {
    await seed(page, { [creditKey]: keptDebt("write-off") });
    await serve(page);
    await on(page, `/credits/${ids.credit}/write-off`, async (route) => {
      await route.fulfill({
        status: 500,
        json: { code: "INTERNAL_ERROR", message: "Internal error" },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Списання ще не підтверджено" }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Покупці", exact: true }),
    ).toBeVisible();
    await expect(
      menu(page).getByRole("button", { name: /^Ще( — є що перевірити)?$/ }),
    ).toHaveAttribute("aria-current", "true");
    await expect(tillWays(page)).toHaveCount(0);
  });

  test("a kept payment on a phone whose person also reads orders turns to «Продаж» › «Внесок» all the same, the till's switch held till it is settled (navigation task list, P0-2; «Усе на бірці» task list, P0-3)", async ({
    page,
  }) => {
    await seed(page, { [creditKey]: keptDebt("payment") });
    await serve(page);
    await holding(page, ["sale:view"]);
    await on(page, `/credits/${ids.credit}/payments`, async (route) => {
      await route.fulfill({
        status: 500,
        json: { code: "INTERNAL_ERROR", message: "Internal error" },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByRole("heading", { name: "Внесок ще не підтверджено" }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Продаж", exact: true }),
    ).toBeVisible();
    const ways = tillWays(page);
    await expect(
      ways.getByRole("button", { name: "Внесок", exact: true }),
    ).toHaveAttribute("aria-current", "page");
    // Held as the row is, till the payment is settled.
    await expect(
      ways.getByRole("button", { name: "Продати", exact: true }),
    ).toBeDisabled();
    await expect(
      page.getByRole("button", { name: "Замовлення", exact: true }),
    ).toBeDisabled();
  });

  test("a kept return refused on resend, part of it returned meanwhile, says so in «Повернення»'s words", async ({
    page,
  }) => {
    await seed(page, { [returnKey]: keptReturn("CASH") });
    await serve(page);
    const sent = await returns(page, async (route) => {
      await route.fulfill({
        status: 409,
        json: {
          code: "REFUND_EXCEEDS_SOLD",
          message: "Refund exceeds the quantity originally sold",
          details: { recorded: false },
        },
      });
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await expect(
      page.getByText(
        "Повернення не записано. Частину цього товару вже повернули. Поверніться до списку: він покаже, що можна повернути тепер.",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Повернення ще не підтверджено" }),
    ).toHaveCount(0);
    expect(sent).toHaveLength(1);
    expect(
      await page.evaluate((key) => localStorage.getItem(key), returnKey),
    ).toBeNull();
  });
});

test.describe("11. the stub «Корінець»: every press says what became of it («Усе на бірці» task list, P0-2)", () => {
  /** `POST /sales` held until the returned call, then answered as usual. */
  function held(server: Server): () => void {
    let release: (() => void) | undefined;
    const answered = new Promise<void>((done) => {
      release = done;
    });
    server.sale = async (route, body) => {
      await answered;
      await route.fulfill({ status: 201, json: receiptOf(body) });
    };
    return () => release?.();
  }

  /** «Подільський», where this person also reads «Звіт»: «Ще» holds it. */
  async function withReport(page: Page): Promise<void> {
    await on(page, "/me", async (route) => {
      await route.fulfill({
        json: {
          ...me,
          stores: me.stores.map((store) => ({
            ...store,
            permissions: [...store.permissions, "report:view_financial"],
          })),
        },
      });
    });
  }

  test("a slow answer: the pressed way turns its ring, the other two step back, and past 3 s «Ще надсилаємо…» over the dock (spec §6.5)", async ({
    page,
  }) => {
    await page.clock.install();
    const server = await serve(page);
    const release = held(server);
    await openTill(page);
    await basket(page);
    // Held still from the press: a slow runner spends none of the 3 s.
    await page.clock.pauseAt(Date.now() + 60_000);
    await pay(page, "Картка").click();
    const card = pay(page, "Картка");
    await expect(card).toHaveClass(/\bpressed\b/);
    const ring = card.locator(".eyelet-spin");
    await expect(ring).toHaveCount(1);
    // A turn in 900 ms, and only on the button pressed.
    await expect(ring).toHaveCSS("animation-name", "eyelet-spin");
    await expect(ring).toHaveCSS("animation-duration", "0.9s");
    await expect(page.locator(".eyelet-spin")).toHaveCount(1);
    for (const way of ["Готівка", "Переказ"]) {
      await expect(pay(page, way)).toBeDisabled();
      await expect(pay(page, way)).toHaveClass(/\bstepped-back\b/);
    }
    // Nothing said before 3 s; then, so a slow answer is never taken for a
    // press that did nothing.
    await page.clock.runFor(2_900);
    await expect(page.getByText("Ще надсилаємо…")).toHaveCount(0);
    await page.clock.runFor(200);
    await expect(
      page.getByRole("status").filter({ hasText: "Ще надсилаємо…" }),
    ).toBeVisible();
    await page.clock.resume();
    release();
    await expect(
      page.getByRole("heading", { name: "Продаж записано" }),
    ).toBeVisible();
    await expect(page.locator(".sending-line")).toHaveCount(0);
    await expect(page.locator(".eyelet-spin")).toHaveCount(0);
    expect(server.sales).toHaveLength(1);
  });

  test("the receipt is its stub torn off, in view with «Новий продаж» at 360 × 640: the way's sticker, what to do, the sum large, the goods under the perforation (spec S11)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 360, height: 640 });
    await serve(page);
    await openTill(page);
    await basket(page);
    await pay(page, "Картка").click();
    await expect(
      page.getByRole("heading", { name: "Продаж записано" }),
    ).toBeVisible();
    const stub = page.locator(".receipt .stub");
    await expect(stub).toHaveClass(/\bstub-recorded\b/);
    await expect(stub.locator("> .eyelet")).toHaveClass(/\beyelet-filled\b/);
    await expectStub(page, {
      way: "Картка",
      say: "Проведіть на терміналі",
      sum: "3 000,00 грн",
    });
    // The way's glyph on its sticker; the sum never under 40 px.
    await expect(stub.locator(".way-pill svg")).toHaveCount(1);
    const size = await stub
      .locator(".stub-sum .sum")
      .evaluate((node) => parseFloat(getComputedStyle(node).fontSize));
    expect(size).toBeGreaterThanOrEqual(40);
    await expect(stub.locator(".perforation")).toHaveCount(1);
    await expect(stub.locator(".line")).toHaveCount(1);
    await expect(stub.locator(".line")).toContainText("1 × 3 000,00 грн");
    for (const part of [
      stub.locator(".way-pill"),
      stub.locator(".stub-sum"),
      page.getByRole("button", { name: "Новий продаж" }),
    ])
      await expect(part).toBeInViewport({ ratio: 1 });
    // Not under the dock, which stays over the page's bottom.
    const sum = await stub.locator(".stub-sum").boundingBox();
    const dock = await page.locator(".result-dock").boundingBox();
    if (!sum || !dock) throw new Error("not laid out");
    expect(sum.y + sum.height).toBeLessThanOrEqual(dock.y);
  });

  test("a kept sale is its stub still attached on the till and a banner over «Ще», its check line telling when it last asked; answered, it tears off (spec S12)", async ({
    page,
  }) => {
    await page.clock.install();
    const server = await serve(page);
    await withReport(page);
    await openTill(page);
    await basket(page);
    await soldWithNoAnswer(page, server);
    const kept = page.locator(".stub-notice .stub");
    await expect(kept).toHaveClass(/\bstub-kept\b/);
    await expect(kept.locator("> .eyelet")).toHaveClass(/\beyelet-dashed\b/);
    await expect(kept.locator(".stub-head")).toHaveText("Ще не підтверджено");
    await expect(
      kept.getByRole("heading", { name: "Продаж ще не підтверджено" }),
    ).toBeVisible();
    await expect(
      kept.getByRole("button", { name: "Перевірити результат продажу" }),
    ).toHaveClass(/\bquiet\b/);
    // Not asked yet: no last check to tell.
    const check = kept.locator(".check-line");
    await expect(check).toHaveText("Перевіряємо кожні 20 с");
    await page.clock.fastForward("00:10");
    await expect.poll(() => server.readies).toBe(1);
    const asked =
      /^Перевіряємо кожні 20 с · остання перевірка \d{2}:\d{2}:\d{2}$/;
    await expect(check).toHaveText(asked);
    const first = await check.innerText();
    await page.clock.runFor("00:20");
    await expect.poll(() => server.readies).toBe(2);
    await expect(check).toHaveText(asked);
    await expect(check).not.toHaveText(first);

    // Checked again by its button: the stub stays, the ring on its check
    // line; the dock says nothing — this is no first send.
    let answer: (() => void) | undefined;
    server.sale = async (route) => {
      await new Promise<void>((done) => {
        answer = done;
      });
      await route.abort("connectionreset");
    };
    await kept
      .getByRole("button", { name: "Перевірити результат продажу" })
      .click();
    await expect(kept.locator(".check-line .eyelet-spin")).toHaveCount(1);
    await expect(page.locator(".eyelet-spin")).toHaveCount(1);
    await expect(
      page.locator("button.pressed, button.stepped-back"),
    ).toHaveCount(0);
    await page.clock.runFor(3_100);
    await expect(page.locator(".sending-line")).toHaveCount(0);
    await expect.poll(() => server.sales.length).toBe(2);
    answer?.();
    await expect(kept.locator(".check-line .eyelet-spin")).toHaveCount(0);
    await expect(kept).toHaveClass(/\bstub-kept\b/);
    await expect(check).toHaveText(asked);

    // Over another screen, a banner with the same words; the button plain.
    // «Покупці» says who owes as «Ще» opens («Усе на бірці» task list, P1-5):
    // the server gone, its read gets no answer — any answer is the server
    // back (ADR-0013 §4.3).
    await on(page, "/credits/summary", async (route) => {
      if (server.ready === "ok")
        await route.fulfill({ json: { owed: "0.00", customers: 0, debts: 0 } });
      else await route.abort("connectionreset");
    });
    await more(page);
    const banner = page.locator("section.banner-kept");
    await expect(
      banner.getByRole("heading", { name: "Продаж ще не підтверджено" }),
    ).toBeVisible();
    await expect(banner.locator(".check-line")).toHaveText(asked);
    await expect(page.locator(".stub-kept")).toHaveCount(0);
    await expect(
      banner.getByRole("button", { name: "Перевірити результат продажу" }),
    ).not.toHaveClass(/\bquiet\b/);
    // The till is held while it waits, as before.
    const till = page
      .getByRole("navigation", { name: "Розділи" })
      .getByRole("button", { name: "Продаж", exact: true });
    await expect(till).toBeDisabled();

    // The server back: the same sale resent by itself, and the till opened
    // on its stub, torn off.
    server.ready = "ok";
    server.sale = async (route, body) => {
      await route.fulfill({ status: 201, json: receiptOf(body) });
    };
    await page.clock.runFor("00:20");
    await expect(till).toHaveAttribute("aria-current", "page");
    // «Сервер знову відповідає» stays; no banner for the sale.
    await expect(
      page.locator("section.banner-kept, section.banner-recorded"),
    ).toHaveCount(0);
    const settled = page.locator(".stub-notice .stub");
    await expect(
      settled.getByRole("heading", { name: "Продаж записано один раз" }),
    ).toBeVisible();
    await expect(settled).toHaveClass(/\bstub-recorded\b/);
    await expect(settled.locator("> .eyelet")).toHaveClass(/\beyelet-filled\b/);
    expect(server.sales).toHaveLength(3);
    for (const sale of server.sales)
      expect(sale.key).toBe(server.sales[0]?.key);
  });

  test("on the till a kept sale's stub stands under «Продаж» and its line, the paper's plate over both; over «Ще» a banner over its title; recorded, it stays under the title; over a sale's receipt it stands over the result, still (audit 2026-11-15, frame P2-9; review)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 360, height: 640 });
    const server = await serve(page);
    await withReport(page);
    await openTill(page);
    await basket(page);
    await soldWithNoAnswer(page, server);
    // S12: the paper's plate, then the title and the line, then the stub —
    // before the till's own blocks; it sways as it comes.
    const kept = await ownStub(page, "Продаж", "Продаж ще не підтверджено");
    const paper = page.locator("section.banner-paper");
    await expect(paper).toBeVisible();
    const plate = await paper.boundingBox();
    const title = await page
      .getByRole("heading", { level: 1, name: "Продаж", exact: true })
      .boundingBox();
    const segment = await page
      .locator(".under-header ~ section")
      .first()
      .boundingBox();
    const stub = await kept.boundingBox();
    if (!plate || !title || !segment || !stub) throw new Error("not laid out");
    expect(plate.y + plate.height).toBeLessThanOrEqual(title.y);
    expect(stub.y + stub.height).toBeLessThanOrEqual(segment.y);
    await expect(kept.locator(".stub")).toHaveCSS(
      "animation-name",
      "stub-sway",
    );
    await expect(kept.locator(".stub")).not.toHaveClass(/\bstub-still\b/);
    for (const theme of ["light", "dark"] as const) {
      await page.emulateMedia({ colorScheme: theme });
      await page.screenshot({
        path: `test-results/kept-sale-under-title-${theme}.png`,
      });
    }
    await page.emulateMedia({ colorScheme: "light" });

    // Over another screen, a banner over its title, as before; no place
    // under the title asked.
    await on(page, "/credits/summary", async (route) => {
      if (server.ready === "ok")
        await route.fulfill({ json: { owed: "0.00", customers: 0, debts: 0 } });
      else await route.abort("connectionreset");
    });
    await more(page);
    const banner = page.locator("section.banner-kept");
    await expect(
      banner.getByRole("heading", { name: "Продаж ще не підтверджено" }),
    ).toBeVisible();
    await expect(page.locator(".under-header")).toHaveCount(0);
    const over = await banner.boundingBox();
    const moreTitle = await page
      .getByRole("heading", { level: 1, name: "Ще", exact: true })
      .boundingBox();
    if (!over || !moreTitle) throw new Error("not laid out");
    expect(over.y + over.height).toBeLessThanOrEqual(moreTitle.y);

    // Checked with the server back: the till opens on its stub, torn off,
    // under the title still.
    server.ready = "ok";
    server.sale = async (route, body) => {
      await route.fulfill({ status: 201, json: receiptOf(body) });
    };
    await banner
      .getByRole("button", { name: "Перевірити результат продажу" })
      .click();
    const recorded = await ownStub(page, "Продаж", "Продаж записано один раз");
    await expect(recorded.locator(".stub")).toHaveClass(/\bstub-recorded\b/);
    await expect(recorded.locator(".stub")).not.toHaveClass(/\bstub-still\b/);
    await expect(recorded.locator(".stub")).toHaveCSS(
      "animation-name",
      "stub-tear",
    );

    // A sale made meanwhile: its receipt is a result, its title followed by
    // what it says — the stub stands over it, as before, and does not tear
    // again; «Новий продаж», and it is under «Продаж» again, still (review).
    await basket(page);
    await pay(page, "Готівка").click();
    const receipt = page.getByRole("heading", {
      level: 1,
      name: "Продаж записано",
      exact: true,
    });
    await expect(receipt).toBeVisible();
    await expect(page.locator(".under-header")).toHaveCount(0);
    const torn = page.locator(".stub-notice").filter({
      has: page.getByRole("heading", { name: "Продаж записано один раз" }),
    });
    await expect(torn.locator(".stub")).toHaveClass(/\bstub-still\b/);
    await expect(torn.locator(".stub")).toHaveCSS("animation-name", "none");
    const stubBox = await torn.boundingBox();
    const receiptBox = await receipt.boundingBox();
    if (!stubBox || !receiptBox) throw new Error("not laid out");
    expect(stubBox.y + stubBox.height).toBeLessThanOrEqual(receiptBox.y);
    await page.getByRole("button", { name: "Новий продаж" }).click();
    const again = await ownStub(page, "Продаж", "Продаж записано один раз");
    await expect(again.locator(".stub")).toHaveClass(/\bstub-still\b/);
  });

  test("where motion is reduced nothing turns or tears: the pressed way's ring stands still beside «Чекаємо на сервер», and the receipt comes as it is (spec §4)", async ({
    page,
  }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    const server = await serve(page);
    const release = held(server);
    await openTill(page);
    await basket(page);
    await pay(page, "Готівка").click();
    await expect(pay(page, "Готівка").locator(".eyelet-spin")).toHaveCSS(
      "animation-name",
      "none",
    );
    await expect(page.locator(".sending-line")).toHaveText("Чекаємо на сервер");
    await expect(page.getByText("Чекаємо на сервер")).toBeVisible();
    release();
    await expect(
      page.getByRole("heading", { name: "Продаж записано" }),
    ).toBeVisible();
    for (const still of [".stub-recorded", ".recorded-ring", ".recorded-tick"])
      await expect(page.locator(still).first()).toHaveCSS(
        "animation-name",
        "none",
      );
  });

  test("the eyelet's ring is the app's only spinner: no other style turns a whole turn (spec §1)", async ({
    page,
  }) => {
    await serve(page);
    await openTill(page);
    const turning = await page.evaluate(() => {
      const names: string[] = [];
      const walk = (rules: CSSRuleList): void => {
        for (const rule of Array.from(rules))
          if (rule instanceof CSSKeyframesRule) {
            if (/rotate\(-?(1turn|360deg)\)/.test(rule.cssText))
              names.push(rule.name);
          } else if (rule instanceof CSSGroupingRule) walk(rule.cssRules);
      };
      for (const sheet of Array.from(document.styleSheets))
        walk(sheet.cssRules);
      return names;
    });
    expect(turning).toEqual(["eyelet-spin"]);
  });

  for (const scheme of ["light", "dark"] as const)
    test(`in the ${scheme} theme the till a kept sale holds waits as drawn, never faded: its segment, the size's cells, the ways and the search in pencil, dashed, nothing moved; a cell with no room keeps its fade (spec S12 №7; audit 2026-11-15, sale P2-5)`, async ({
      page,
    }) => {
      await page.emulateMedia({ colorScheme: scheme });
      await page.setViewportSize({ width: 360, height: 640 });
      const server = await serve(page);
      await openTill(page);
      const segment = tillWays(page).getByRole("button");
      const cell = page
        .locator(`.size-cell[data-stock="${ids.variant}:${ids.size}"]`)
        .first();
      const ways = page
        .getByRole("group", { name: "Продати — як платить покупець" })
        .getByRole("button");
      const search = page.getByRole("searchbox", { name: "Знайти модель" });
      await basket(page);
      const boxes = async () => ({
        segment: await segment.first().boundingBox(),
        cell: await cell.boundingBox(),
        way: await ways.first().boundingBox(),
        search: await search.boundingBox(),
      });
      const before = await boxes();
      await soldWithNoAnswer(page, server);
      // The open way keeps its card; the others, the cell and the ways
      // to pay as a way stepped back.
      await expectHeldLook(
        tillWays(page).locator("button[aria-current='page']"),
        "chosen",
      );
      for (const way of await tillWays(page)
        .locator("button:not([aria-current='page'])")
        .all())
        await expectHeldLook(way, "stepped");
      await expectHeldLook(cell, "stepped");
      // Its count too, whatever colour the basket's cell had.
      await expect(cell.locator(".size-free")).toHaveCSS(
        "color",
        await tokenColour(page, "--pencil"),
      );
      for (const way of await ways.all()) await expectHeldLook(way, "stepped");
      await expect(search).toBeDisabled();
      const pencil = await tokenColour(page, "--pencil");
      await expect(search).toHaveCSS("color", pencil);
      expect(
        await search.evaluate(
          (node) => getComputedStyle(node, "::placeholder").color,
        ),
      ).toBe(pencil);
      // Nothing moved (±1 px).
      const after = await boxes();
      for (const part of ["segment", "cell", "way", "search"] as const) {
        const was = before[part];
        const now = after[part];
        if (!was || !now) throw new Error(`${part} not laid out`);
        expect(Math.abs(now.x - was.x), part).toBeLessThanOrEqual(1);
        expect(Math.abs(now.width - was.width), part).toBeLessThanOrEqual(1);
        expect(Math.abs(now.height - was.height), part).toBeLessThanOrEqual(1);
      }
      // A tap on the cell adds nothing: two frames later, its words and the
      // basket's are as they were.
      const said = await cell.getAttribute("aria-label");
      const tray = await page.locator(".tray-basket").innerText();
      await cell.click({ force: true });
      await page.evaluate(
        () =>
          new Promise((done) =>
            requestAnimationFrame(() => requestAnimationFrame(done)),
          ),
      );
      expect(await cell.getAttribute("aria-label")).toBe(said);
      expect(await page.locator(".tray-basket").innerText()).toBe(tray);
      await page.screenshot({ path: `test-results/till-held-${scheme}.png` });
      // A cell with no room keeps its fade (2026-10-30), on the held till
      // too.
      expect(
        await cell.evaluate((node) => {
          node.classList.add("no-room");
          const faded = getComputedStyle(node).opacity;
          node.classList.remove("no-room");
          return faded;
        }),
      ).toBe("0.45");
    });
});

test.describe("12. every journal's kept operation is the sale's stub (stage 2, orders task list, P0-1)", () => {
  const stocktake = randomUUID();

  /** The app opened from Telegram, every event it sends kept to read. */
  async function inTelegram(
    page: Page,
  ): Promise<(event: string) => Promise<unknown[]>> {
    await page.addInitScript(() => {
      const host = window as unknown as {
        TelegramWebviewProxy: {
          postEvent: (event: string, data: string) => void;
        };
        told: [string, unknown][];
      };
      host.told = [];
      host.TelegramWebviewProxy = {
        postEvent: (event, data) => {
          host.told.push([event, data ? (JSON.parse(data) as unknown) : null]);
        },
      };
    });
    return (event) =>
      page.evaluate(
        (wanted) =>
          (window as unknown as { told: [string, unknown][] }).told
            .filter(([name]) => name === wanted)
            .map(([, data]) => data),
        event,
      );
  }

  /** Whether Telegram asks before the app closes, as last told. */
  function asks(
    told: (event: string) => Promise<unknown[]>,
  ): () => Promise<unknown> {
    return async () =>
      (await told("web_app_setup_closing_behavior")).at(-1) ?? null;
  }

  /** As `contrast` in orders-new.spec.ts: the words against the first
   * ground under them. */
  async function contrast(element: Locator): Promise<number> {
    return element.evaluate((node) => {
      const rgb = (value: string): number[] =>
        (value.match(/[\d.]+/g) ?? []).map(Number);
      const luminance = ([r, g, b]: number[]): number => {
        const channel = (c: number): number => {
          const v = c / 255;
          return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
        };
        return (
          0.2126 * channel(r ?? 0) +
          0.7152 * channel(g ?? 0) +
          0.0722 * channel(b ?? 0)
        );
      };
      let ground: Element | null = node;
      let background = "rgba(0, 0, 0, 0)";
      while (ground) {
        background = getComputedStyle(ground).backgroundColor;
        const alpha = rgb(background)[3];
        if (alpha === undefined || alpha > 0) break;
        ground = ground.parentElement;
      }
      const fore = luminance(rgb(getComputedStyle(node).color));
      const back = luminance(rgb(background));
      return (Math.max(fore, back) + 0.05) / (Math.min(fore, back) + 0.05);
    });
  }

  for (const kept of [
    {
      name: "delivery",
      scope: "receipt-pending",
      path: "/inventory/receipts",
      rights: ["catalog:confirm", "inventory:receive", "inventory:view"],
      screen: "Прийшов товар",
      body: {
        location_id: ids.shared,
        notes: null,
        lines: [
          {
            product_variant_id: ids.variant,
            size_id: ids.size,
            quantity: 1,
            acquisition_type: "PURCHASE",
            unit_cost: "1000.00",
          },
        ],
      },
      title: "Приймання ще не підтверджено",
      check: "Перевірити результат приймання",
      answer: { id: randomUUID() },
      settled: "Приймання записано один раз",
      line: null,
    },
    {
      name: "stock correction",
      scope: "adjustment-pending",
      path: "/inventory/adjustments",
      rights: ["inventory:view", "inventory:adjust"],
      screen: "Залишки",
      body: {
        location_id: ids.shared,
        product_variant_id: ids.variant,
        size_id: ids.size,
        note: null,
        quantity_delta: -2,
        reason_code: "LOST",
        expected_quantity: null,
      },
      title: "Коригування ще не підтверджено",
      check: "Перевірити результат коригування",
      answer: { quantity_before: 3, quantity_after: 1 },
      settled: "Коригування записано один раз",
      line: "Облік 3 → 1.",
    },
    {
      name: "stocktake's count",
      scope: "stocktake-count-pending",
      path: `/stocktakes/${stocktake}/counts`,
      rights: ["inventory:view", "inventory:adjust"],
      screen: "Інвентаризація",
      body: {
        stocktake_id: stocktake,
        product_variant_id: ids.variant,
        size_id: ids.size,
        counted_quantity: 3,
        expected_quantity: 5,
      },
      title: "Підрахунок ще не підтверджено",
      check: "Перевірити результат підрахунку",
      answer: { quantity_before: 5, counted_quantity: 3, quantity_delta: -2 },
      settled: "Підрахунок записано один раз",
      line: "Облік 5 → 3.",
    },
  ])
    test(`a kept ${kept.name} is its stub on «${kept.screen}», a banner over «Ще», its title the same while checked; confirmed, torn off once, Telegram no longer asking`, async ({
      page,
    }) => {
      const told = await inTelegram(page);
      const key = `birka:${kept.scope}:${ids.organization}:${ids.user}:${ids.store}`;
      await seed(page, {
        [key]: JSON.stringify({
          key: randomUUID(),
          ambiguous: true,
          since: new Date(Date.now() - 30 * 60_000).toISOString(),
          body: { store_id: ids.store, command_id: randomUUID(), ...kept.body },
        }),
      });
      await serve(page);
      await on(page, "/me", async (route) => {
        await route.fulfill({
          json: {
            ...me,
            stores: me.stores.map((store) => ({
              ...store,
              permissions: kept.rights,
            })),
          },
        });
      });
      // The server gone from the first resend on: nothing answers, so
      // nothing reads as its return; `held`, a resend waits to be lost.
      let answer: "lost" | "held" | "ok" = "lost";
      let gone = false;
      let release: () => void = () => undefined;
      const sent: { key: string | null; body: string }[] = [];
      // Registered first, so the operation's own answer is heard before it.
      await page.route("**/api/v1/**", async (route) => {
        if (gone) await route.abort("connectionreset");
        else await route.fallback();
      });
      await on(page, kept.path, async (route, request) => {
        sent.push({
          key: await request.headerValue("Idempotency-Key"),
          body: request.postData() ?? "",
        });
        if (answer === "held")
          await new Promise<void>((done) => {
            release = done;
          });
        if (answer === "ok") {
          await route.fulfill({ status: 201, json: kept.answer });
          return;
        }
        gone = true;
        await route.abort("connectionreset");
      });
      const hash = launch().slice(2);
      await page.goto(`/#${hash}&tgWebAppVersion=9.1`);
      await openStore(page, /Подільський/);

      // On its own screen: the stub still attached, its sticker first, the
      // phone checking by itself.
      await expect(
        page.getByRole("heading", { name: kept.screen, exact: true }),
      ).toBeVisible();
      const stub = page.locator(".stub-notice .stub");
      await expect(stub).toHaveClass(/\bstub-kept\b/);
      await expect(stub.locator("> .eyelet")).toHaveClass(/\beyelet-dashed\b/);
      await expect(stub.locator(".stub-head")).toHaveText("Ще не підтверджено");
      await expect(stub.getByRole("heading")).toHaveText(kept.title);
      const check = stub.getByRole("button", { name: kept.check });
      await expect(check).toHaveClass(/\bquiet\b/);
      await expect(stub.locator(".check-line")).toHaveText(
        /^Перевіряємо кожні 20 с/,
      );
      await expect.poll(asks(told)).toEqual({ need_confirmation: true });
      // It reads at 4.5:1 at 360 × 640, in both themes, nothing wider than
      // the screen.
      await page.setViewportSize({ width: 360, height: 640 });
      for (const scheme of ["light", "dark"] as const) {
        await page.emulateMedia({ colorScheme: scheme });
        for (const part of [
          stub.getByRole("heading"),
          stub.locator(".stub-head .sticker"),
          stub.locator("p").first(),
          stub.locator(".check-line").getByText(/^Перевіряємо кожні 20 с/),
          check,
        ])
          expect(await contrast(part)).toBeGreaterThanOrEqual(4.5);
        expect(
          await page.evaluate(() => document.documentElement.scrollWidth),
        ).toBeLessThanOrEqual(360);
      }
      await page.emulateMedia({ colorScheme: "light" });
      // Its resend lost, no plate of its own says the paper's sentence
      // again: the stub says what became of it (audit 2026-11-15, frame
      // P1-2).
      await expect(
        page.getByRole("alert").filter({ hasText: "Продавайте на папері" }),
      ).toHaveCount(0);

      // Over «Ще», a banner with the same words; checked from it, its title
      // stands and the ring turns on its check line.
      await more(page);
      const banner = page.locator("section.banner-kept");
      await expect(banner.getByRole("heading")).toHaveText(kept.title);
      await expect(page.locator(".stub-kept")).toHaveCount(0);
      const again = banner.getByRole("button", { name: kept.check });
      await expect(again).not.toHaveClass(/\bquiet\b/);
      answer = "held";
      const before = sent.length;
      await again.click();
      await expect.poll(() => sent.length).toBe(before + 1);
      await expect(banner.locator(".check-line .eyelet-spin")).toHaveCount(1);
      await expect(banner.getByRole("heading")).toHaveText(kept.title);
      release();
      await expect(banner.locator(".check-line .eyelet-spin")).toHaveCount(0);
      await expect(banner.getByRole("heading")).toHaveText(kept.title);

      // Its own screen again, the server back: confirmed once, the stub torn
      // off, felt, and Telegram no longer asks.
      await page
        .getByRole("navigation", { name: "Ще" })
        .getByRole("button", { name: kept.screen, exact: true })
        .click();
      gone = false;
      answer = "ok";
      await stub.getByRole("button", { name: kept.check }).click();
      await expect(stub).toHaveClass(/\bstub-recorded\b/);
      await expect(stub.getByRole("heading")).toHaveText(kept.settled);
      if (kept.line)
        await expect(stub.getByText(kept.line, { exact: true })).toBeVisible();
      await expect(page.getByRole("heading", { name: kept.title })).toHaveCount(
        0,
      );
      // Felt once.
      const felt = (await told("web_app_trigger_haptic_feedback")) as {
        notification_type?: string;
      }[];
      expect(
        felt.filter((buzz) => buzz.notification_type === "success"),
      ).toHaveLength(1);
      await expect.poll(asks(told)).toEqual({ need_confirmation: false });
      // The identical attempt every time.
      for (const resend of sent) expect(resend).toEqual(sent[0]);
      expect(
        await page.evaluate((stored) => localStorage.getItem(stored), key),
      ).toBeNull();
    });

  test("a kept order step is its stub on «Замовлення» and a banner over «Ще»; refused on resend, recorded nowhere, a refusal's plate, Telegram no longer asking", async ({
    page,
  }) => {
    const told = await inTelegram(page);
    const order = randomUUID();
    await seed(page, {
      [orderKey]: JSON.stringify({
        path: `/orders/${order}/dispatch`,
        body: { command_id: randomUUID() },
        label: "Відправлено",
        orderId: order,
        ambiguous: true,
        since: new Date(Date.now() - 30 * 60_000).toISOString(),
      }),
    });
    await serve(page);
    await on(page, "/me", async (route) => {
      await route.fulfill({
        json: {
          ...me,
          stores: me.stores.map((store) => ({
            ...store,
            permissions: [...store.permissions, "sale:view"],
          })),
        },
      });
    });
    let refuse = false;
    let gone = false;
    const sent: string[] = [];
    await page.route("**/api/v1/**", async (route) => {
      if (gone) await route.abort("connectionreset");
      else await route.fallback();
    });
    await on(page, `/orders/${order}/dispatch`, async (route, request) => {
      sent.push(request.postData() ?? "");
      if (!refuse) {
        gone = true;
        await route.abort("connectionreset");
        return;
      }
      await route.fulfill({
        status: 422,
        json: {
          code: "VALIDATION_ERROR",
          message: "Invalid order transition",
          details: { status: "CANCELLED", action: "dispatch", recorded: false },
        },
      });
    });
    const hash = launch().slice(2);
    await page.goto(`/#${hash}&tgWebAppVersion=9.1`);
    await openStore(page, /Подільський/);
    const title = "Операцію «Відправлено» ще не підтверджено";
    const stub = page.locator(".stub-notice .stub");
    await expect(stub).toHaveClass(/\bstub-kept\b/);
    await expect(stub.locator(".stub-head")).toHaveText("Ще не підтверджено");
    await expect(stub.getByRole("heading")).toHaveText(title);
    await expect(stub.locator("p").first()).toHaveText(
      "Операція «Відправлено» — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні.",
    );
    await expect(stub.locator(".check-line")).toHaveText(
      /^Перевіряємо кожні 20 с/,
    );
    await expect(
      stub.getByRole("button", { name: "Перевірити результат замовлення" }),
    ).toHaveClass(/\bquiet\b/);
    await expect.poll(asks(told)).toEqual({ need_confirmation: true });

    await more(page);
    const banner = page.locator("section.banner-kept");
    await expect(banner.getByRole("heading")).toHaveText(title);
    gone = false;
    refuse = true;
    await banner
      .getByRole("button", { name: "Перевірити результат замовлення" })
      .click();
    const refused = page
      .getByRole("alert")
      .filter({ hasText: "Операцію «Відправлено» не записано" });
    await expect(refused).toHaveText(
      "Операцію «Відправлено» не записано: замовлення вже «Скасовано».",
    );
    await expectPlate(refused, "refused");
    await expect(banner).toHaveCount(0);
    await expect.poll(asks(told)).toEqual({ need_confirmation: false });
    for (const resend of sent) expect(resend).toBe(sent[0]);
  });
});

test.describe("12. a kept operation sent with no answer says the paper's sentence once, over the screen, and what became of it on its stub (audit 2026-11-15, frame P1-2)", () => {
  /** The paper's sentence once — the banner over the screen — and no
   * refusal's plate saying it again (В-ЗП1 (а)). */
  async function onceOverTheScreen(page: Page): Promise<void> {
    await expect(paperBanner(page)).toHaveText(UNREACHABLE);
    await expect(page.getByText(UNREACHABLE)).toHaveCount(1);
    await expect(
      page.getByRole("alert").filter({ hasText: "Продавайте на папері" }),
    ).toHaveCount(0);
  }

  test("a sale pressed with no answer: its stub over the till says not to type it from paper, and nothing says «внесіть продажі» beside it", async ({
    page,
  }) => {
    const server = await serve(page);
    await openTill(page);
    await basket(page);
    await soldWithNoAnswer(page, server);
    // Nothing answers from now: the banner stands while the till reads.
    await gone(page);
    await comeBack(page);
    await onceOverTheScreen(page);
    await expect(
      page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
    ).toBeVisible();
    await expect(
      page.getByText(/і не вносьте її з паперу: телефон перевірить її сам\./),
    ).toBeVisible();
    expect(
      await page.evaluate((key) => localStorage.getItem(key), saleKey),
    ).not.toBeNull();
  });

  const since = new Date(Date.now() - 30 * 60_000).toISOString();
  const order = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c1f";
  for (const kept of [
    {
      name: "a return",
      key: `birka:return-pending:${ids.organization}:${ids.user}:${ids.store}`,
      path: `/sales/${ids.sale}/refunds`,
      title: "Повернення ще не підтверджено",
      stored: {
        key: randomUUID(),
        ambiguous: true,
        since,
        body: {
          store_id: ids.store,
          sale_id: ids.sale,
          command_id: randomUUID(),
          lines: [
            {
              sale_item_id: "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c13",
              quantity: 1,
              restock: true,
              condition: "INTACT",
            },
          ],
          reason: null,
          payment_method: "CASH",
        },
      },
    },
    {
      name: "a debt's payment",
      key: creditKey,
      path: `/credits/${ids.credit}/payments`,
      title: "Внесок ще не підтверджено",
      stored: {
        key: randomUUID(),
        ambiguous: true,
        since,
        body: {
          kind: "payment",
          store_id: ids.store,
          credit_id: ids.credit,
          command_id: randomUUID(),
          amount: "500.00",
          payment_method: "CASH",
        },
      },
    },
    {
      name: "an order's step",
      key: orderKey,
      path: `/orders/${order}/dispatch`,
      title: "Операцію «Відправлено» ще не підтверджено",
      stored: {
        path: `/orders/${order}/dispatch`,
        body: { command_id: randomUUID() },
        label: "Відправлено",
        orderId: order,
        ambiguous: true,
        since,
      },
    },
  ])
    test(`${kept.name}, checked as the store opens and not answered: its stub, no refusal's plate`, async ({
      page,
    }) => {
      await seed(page, { [kept.key]: JSON.stringify(kept.stored) });
      await serve(page);
      let sent = 0;
      await on(page, kept.path, async (route) => {
        sent += 1;
        await route.abort("connectionreset");
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      // Checked by itself as the store opens — again as each read answers
      // and the server seems back.
      await expect.poll(() => sent).toBeGreaterThan(0);
      const stub = page.getByRole("heading", { name: kept.title });
      await expect(stub).toBeVisible();
      await gone(page);
      await comeBack(page);
      await onceOverTheScreen(page);
      await expect(stub).toBeVisible();
      expect(
        await page.evaluate((key) => localStorage.getItem(key), kept.key),
      ).not.toBeNull();
    });

  test("a sale the server answers with its own error keeps its plate: «ще не підтверджено: сервер не зміг відповісти»", async ({
    page,
  }) => {
    const server = await serve(page);
    await openTill(page);
    await basket(page);
    server.sale = async (route) => {
      await route.fulfill({
        status: 500,
        json: { code: "INTERNAL_ERROR", message: "Внутрішня помилка сервера." },
      });
    };
    await pay(page, "Готівка").click();
    await expect(
      page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
    ).toBeVisible();
    await expect(
      page.getByRole("alert").filter({
        hasText:
          "Продаж ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться.",
      }),
    ).toBeVisible();
  });

  test("a sale the phone could not keep keeps its plate: nothing sent, the refusal said where it was pressed; no stub says it is kept, nothing tries it again, and the basket sells once the memory is freed (2026-11-15)", async ({
    page,
  }) => {
    const server = await serve(page);
    await openTill(page);
    await basket(page);
    // The phone's memory refuses the sale's attempt until it is freed; each
    // try to write it down is counted.
    await page.evaluate(() => {
      const phone = window as unknown as { full: boolean; tried: number };
      phone.full = true;
      phone.tried = 0;
      const set = Reflect.get(Storage.prototype, "setItem");
      Storage.prototype.setItem = function (key: string, value: string) {
        if (key.startsWith("birka:sale-pending:") && phone.full) {
          phone.tried += 1;
          throw new DOMException("full", "QuotaExceededError");
        }
        set.call(this, key, value);
      };
    });
    const tried = (): Promise<number> =>
      page.evaluate(() => (window as unknown as { tried: number }).tried);
    await pay(page, "Готівка").click();
    await expect(page.getByRole("alert")).toHaveText(
      "Не вдалося виконати операцію. Спробуйте ще раз.",
    );
    expect(server.sales).toHaveLength(0);
    // Nothing is kept, and nothing says it is: no stub telling the seller
    // not to type it from paper (2026-11-15).
    await expect(page.locator(".stub")).toHaveCount(0);
    await expect(page.getByText(/Продаж ще не підтверджено/)).toHaveCount(0);
    expect(
      await page.evaluate((key) => localStorage.getItem(key), saleKey),
    ).toBeNull();
    // Nothing is tried again as the app comes back and the till reads anew.
    const reads = page.waitForResponse((response) =>
      response.url().includes("/api/v1/catalog/stock-options"),
    );
    await comeBack(page);
    await reads;
    await page.waitForTimeout(1500);
    expect(await tried()).toBe(1);
    expect(server.sales).toHaveLength(0);
    await expect(page.locator(".stub")).toHaveCount(0);
    // The basket is still the seller's: freed, it is sold once, as the
    // plate says.
    await page.evaluate(() => {
      (window as unknown as { full: boolean }).full = false;
    });
    await pay(page, "Готівка").click();
    await expect.poll(() => server.sales.length).toBe(1);
    expect(await tried()).toBe(1);
  });
});

test("a sale pressed after the session ended is kept on the phone, and the app is one screen in S02's words saying so, with nothing to press and nothing more asked (audit 2026-11-15, frame P1-1)", async ({
  page,
}) => {
  // Opened in Telegram, every event it is told kept to read.
  await page.addInitScript(() => {
    const host = window as unknown as {
      TelegramWebviewProxy: {
        postEvent: (event: string, data: string) => void;
      };
      told: [string, unknown][];
    };
    host.told = [];
    host.TelegramWebviewProxy = {
      postEvent: (event, data) => {
        host.told.push([event, data ? (JSON.parse(data) as unknown) : null]);
      },
    };
  });
  const asks = (): Promise<unknown> =>
    page.evaluate(
      () =>
        (window as unknown as { told: [string, unknown][] }).told
          .filter(([name]) => name === "web_app_setup_closing_behavior")
          .map(([, data]) => data)
          .at(-1) ?? null,
    );
  const server = await serve(page);
  await page.goto(`${launch()}&tgWebAppVersion=9.1`);
  await openStore(page, /Подільський/);
  await page.getByRole("button", { name: "Продаж", exact: true }).click();
  await basket(page);
  server.sale = async (route) => {
    await route.fulfill({
      status: 401,
      json: { code: "AUTHENTICATION_FAILED", message: "Authentication failed" },
    });
  };
  await pay(page, "Готівка").click();
  await expect(page.getByRole("alert")).toHaveText(
    "Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.",
  );
  await expect(
    page.getByRole("heading", { name: "Вхід через Telegram" }),
  ).toBeVisible();
  await expect(menu(page)).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: "Спробувати ще раз" }),
  ).toHaveCount(0);
  expect(
    await page.evaluate((key) => localStorage.getItem(key), saleKey),
  ).not.toBeNull();
  expect(server.sales).toHaveLength(1);
  // Telegram still asks before Бірка closes: the sale is kept (review).
  await expect.poll(asks).toEqual({ need_confirmation: true });
  const asked = await gone(page);
  await comeBack(page);
  await page.waitForTimeout(1000);
  expect(asked).toEqual([]);
  expect(await asks()).toEqual({ need_confirmation: true });
});

test("a sale kept since another day: its stub names the day — «з учора о 14:20», a week back its date — and one of today its time alone (audit 2026-11-20, frame P2-3)", async ({
  page,
}) => {
  // The phone's morning, at 09:05; the sale kept before it. Moments of the
  // phone's own zone, Kyiv's, whatever zone runs the journey (CI's is UTC).
  const moments = await page.evaluate(() => {
    const morning = new Date();
    morning.setHours(9, 5, 0, 0);
    const at = (days: number, hours: number, minutes: number): Date => {
      const moment = new Date(morning);
      moment.setDate(moment.getDate() - days);
      moment.setHours(hours, minutes, 0, 0);
      return moment;
    };
    return {
      morning: morning.toISOString(),
      yesterday: at(1, 14, 20).toISOString(),
      weekBack: at(7, 14, 20).toISOString(),
      weekBackDate: at(7, 14, 20).toLocaleDateString("uk-UA", {
        day: "2-digit",
        month: "2-digit",
      }),
      earlier: at(0, 8, 40).toISOString(),
    };
  });
  await page.clock.setFixedTime(new Date(moments.morning));
  const server = await serve(page);
  server.sale = async (route) => {
    await route.abort("connectionreset");
  };
  const banner = page.locator("section.notice", {
    has: page.getByRole("heading", { name: "Продаж ще не підтверджено" }),
  });
  for (const [since, said] of [
    [moments.yesterday, "з учора о 14:20"],
    [moments.weekBack, `з ${moments.weekBackDate} о 14:20`],
    [moments.earlier, "з 08:40"],
  ] as const) {
    const kept = JSON.parse(keptSale("CASH")) as Record<string, unknown>;
    await seed(page, {
      [saleKey]: JSON.stringify({ ...kept, since }),
    });
    await page.goto(launch());
    await openStore(page, /Подільський/);
    // The rest of its words as they were.
    await expect(banner).toContainText(
      `Чекає відповіді сервера ${said}. Запишіть цю операцію на папері з позначкою «у телефоні — ${person}» і не вносьте її з паперу: телефон перевірить її сам.`,
    );
  }
});

test.describe("13. a kept operation answered while its screen's first read is still on its way: the screen is read again (2026-12-23)", () => {
  const old = "До відповіді";
  const fresh = "Після відповіді";
  const one = "2c4e6a80-1b3d-4f5a-8c7e-9d0f1a2b3c14";
  const when = "2026-12-22T10:00:00Z";
  const price = "3000.00";

  const stock = (name: string): object => ({
    items: [{ ...stockItems[0], display_name: name }],
    has_more: false,
  });
  const line = {
    product_variant_id: ids.variant,
    size_id: ids.size,
    quantity: 1,
  };
  const supplierOf = (name: string): object => ({ id: one, name, phone: null });
  const debtOf = (name: string): object => ({
    id: ids.credit,
    sale_id: ids.sale,
    store_id: ids.store,
    store_name: "Подільський",
    store_state: "ACTIVE",
    customer_name: name,
    customer_phone: "+380 67 123 45 67",
    amount: price,
    currency_code: "UAH",
    status: "OPEN",
    paid: "1000.00",
    returned: "0.00",
    cash_back: "0.00",
    written_off: "0.00",
    owed: "2000.00",
    opened_at: when,
    last_payment_at: null,
    closed_at: null,
    goods: [coat],
    entries: [],
  });
  const orderOf = (name: string, status: string): object => ({
    id: one,
    store_id: ids.store,
    status,
    sale_id: null,
    currency_code: "UAH",
    total: price,
    created_at: when,
    items: [
      {
        ...line,
        id: randomUUID(),
        source_location_id: ids.shared,
        unit_price: price,
        discount_amount: "0.00",
        display_name: name,
        size_label: "M",
      },
    ],
    destination: "UKRAINE",
    carrier: "NOVA_POSHTA",
    waybill: null,
    abroad_note: null,
    payment_method: null,
    shipping_history: [],
    same_waybill: [],
  });
  const invoiceOf = (name: string): object => ({
    id: one,
    store_id: ids.store,
    store_name: "Подільський",
    store_state: "ACTIVE",
    supplier: supplierOf(name),
    amount: price,
    currency_code: "UAH",
    note: null,
    status: "OPEN",
    paid: "1000.00",
    set_off: "0.00",
    written_off: "0.00",
    owed: "2000.00",
    by: person,
    at: when,
    last_payment_at: when,
    closed_at: null,
    cancelled: null,
    entries: [],
  });
  const backOf = (name: string): object => ({
    id: one,
    store_id: ids.store,
    location_id: ids.shared,
    location_name: "Спільний",
    supplier: supplierOf(name),
    damaged_unit_id: null,
    note: null,
    by: person,
    at: when,
    lines: [{ ...line, display_name: coat, size: "M" }],
    cancelled: null,
    set_offs: [],
  });
  const decisionOf = (name: string, status: string): object => ({
    decision_id: one,
    store_id: ids.store,
    status,
    knowledge_revision: 1,
    resolved_variant_id: null,
    preview: {
      raw_text: name,
      candidates: [],
      review_reasons: [],
      truncated: false,
    },
    rejection: status === "REJECTED" ? { reason: "Не наш товар" } : null,
    creation: null,
  });
  const storeOf = (name: string, state: string): object => ({
    id: one,
    name,
    code: "RYN",
    kind: "SECONDARY",
    state,
    state_since: when,
    changes: [],
  });

  for (const kept of [
    {
      name: "sale, over the till's shelf",
      scope: "sale-pending",
      rights: ["sale:create"],
      path: "/sales",
      body: {
        lines: [
          {
            ...line,
            source_location_id: ids.shared,
            unit_price: price,
            discount_amount: "0.00",
          },
        ],
        found_in_store: [],
        missing_in_store: [],
        size_clarified: [],
        payment_method: "CASH",
      },
      answer: receiptOf({
        lines: [{ unit_price: price, quantity: 1 }],
        payment_method: "CASH",
      }),
      says: "Продаж записано один раз",
      list: "/catalog/stock-options",
      rows: stock,
    },
    {
      name: "delivery of whoever may no longer receive, over the till's shelf",
      scope: "receipt-pending",
      rights: ["sale:create"],
      path: "/inventory/receipts",
      body: {
        location_id: ids.shared,
        notes: null,
        lines: [
          { ...line, acquisition_type: "PURCHASE", unit_cost: "1000.00" },
        ],
      },
      answer: { id: one },
      says: "Приймання записано один раз",
      list: "/catalog/stock-options",
      rows: stock,
    },
    {
      name: "stock correction, over «Залишки»",
      scope: "adjustment-pending",
      rights: ["inventory:view", "inventory:adjust"],
      path: "/inventory/adjustments",
      body: {
        location_id: ids.shared,
        product_variant_id: ids.variant,
        size_id: ids.size,
        note: null,
        quantity_delta: -2,
        reason_code: "LOST",
        expected_quantity: null,
      },
      answer: { quantity_before: 3, quantity_after: 1 },
      says: "Коригування записано один раз",
      list: "/catalog/stock-options",
      rows: stock,
    },
    {
      name: "stocktake's count, over «Інвентаризація»",
      scope: "stocktake-count-pending",
      rights: ["inventory:view", "inventory:adjust"],
      path: `/stocktakes/${one}/counts`,
      body: {
        stocktake_id: one,
        product_variant_id: ids.variant,
        size_id: ids.size,
        counted_quantity: 3,
        expected_quantity: 5,
      },
      answer: { quantity_before: 5, counted_quantity: 3, quantity_delta: -2 },
      says: "Підрахунок записано один раз",
      list: "/stocktakes",
      rows: (name: string): object => ({
        items: [
          {
            id: one,
            location_id: ids.shared,
            location_name: "Спільний",
            store_id: ids.store,
            started_by: name,
            started_at: when,
            finished_by: null,
            finished_at: null,
            sums: {
              counted_positions: 1,
              unchecked_positions: 0,
              shortage_units: 2,
              shortage_positions: 1,
              surplus_units: 0,
              surplus_positions: 0,
            },
          },
        ],
        has_more: false,
      }),
    },
    {
      name: "write-off, over «Покупці»",
      scope: "credit-pending",
      rights: ["sale:credit"],
      path: `/credits/${ids.credit}/write-off`,
      body: { kind: "write-off", credit_id: ids.credit, reason: "Виїхала" },
      answer: {
        ...debtOf("Оксана Петренко"),
        status: "WRITTEN_OFF",
        written_off: "2000.00",
        owed: "0.00",
      },
      says: "Списання записано один раз",
      list: "/credits/customers",
      rows: (name: string): object => ({
        items: [
          {
            phone_digits: "0671234567",
            customer_name: name,
            customer_phone: "+380 67 123 45 67",
            owed: "2000.00",
            open_debts: 1,
            credits: [debtOf(name)],
          },
        ],
        has_more: false,
      }),
      also: {
        "/credits/summary": { owed: "2000.00", customers: 1, debts: 1 },
      },
    },
    {
      name: "return, over «Повернути»",
      scope: "return-pending",
      rights: ["sale:create", "sale:view", "sale:refund"],
      path: `/sales/${ids.sale}/refunds`,
      body: {
        sale_id: ids.sale,
        lines: [
          {
            sale_item_id: one,
            quantity: 1,
            restock: true,
            condition: "INTACT",
          },
        ],
        reason: null,
        payment_method: "CASH",
      },
      answer: {
        id: randomUUID(),
        sale_id: ids.sale,
        store_id: ids.store,
        taken_at_store_id: null,
        total_amount: price,
        items: [
          {
            sale_item_id: one,
            quantity: 1,
            amount: price,
            condition: "INTACT",
            destination_location_id: ids.shared,
            display_name: `${coat} · M`,
          },
        ],
        credit: null,
        payment_method: "CASH",
      },
      says: "Повернення записано один раз",
      list: "/sales",
      rows: (name: string): object => ({
        sales: [
          {
            id: ids.sale,
            store_id: ids.store,
            store_name: "Подільський",
            sold_at: when,
            currency_code: "UAH",
            total: price,
            paid_in_parts: false,
            items: [
              {
                id: one,
                display_name: name,
                size: "M",
                source_location_id: ids.shared,
                quantity: 2,
                final_unit_price: price,
                line_total: "6000.00",
                refunded: 0,
                back_to_sold_from: true,
              },
            ],
          },
        ],
        has_more: false,
      }),
    },
    {
      name: "order's step, over «Замовлення»",
      scope: "pending",
      rights: ["sale:create", "sale:view"],
      path: `/orders/${one}/dispatch`,
      saved: {
        path: `/orders/${one}/dispatch`,
        body: { command_id: randomUUID() },
        label: "Відправлено",
        orderId: one,
        ambiguous: true,
        since: when,
      },
      answer: orderOf(coat, "DISPATCHED"),
      says: "Операцію «Відправлено» записано один раз",
      list: "/orders",
      rows: (name: string): object => ({
        orders: [orderOf(name, "READY_TO_DISPATCH")],
        has_more: false,
      }),
      also: { [`/orders/${one}`]: orderOf(coat, "DISPATCHED") },
      // Its card opens; the list, left, is come back to.
      then: async (page: Page): Promise<void> => {
        await page.getByRole("button", { name: "До замовлень" }).click();
      },
    },
    {
      name: "invoice's payment, over «Накладні»",
      scope: "supplier-invoice-pending",
      rights: ["supplier:debt"],
      path: `/supplier-invoices/${one}/payments`,
      body: {
        kind: "payment",
        invoice_id: one,
        amount: "1000.00",
        note: null,
        paid_at: null,
      },
      answer: invoiceOf("Швейна майстерня"),
      says: "Оплату записано один раз",
      check: "Перевірити результат оплати",
      list: "/supplier-invoices",
      rows: (name: string): object => ({
        items: [invoiceOf(name)],
        has_more: false,
      }),
      also: {
        "/supplier-invoices/summary": {
          owed: "2000.00",
          invoices: 1,
          suppliers: [],
        },
        "/suppliers": [],
      },
    },
    {
      name: "return to a supplier, over «Постачальникам»",
      scope: "supplier-return-pending",
      rights: ["supplier:return"],
      path: "/supplier-returns",
      body: {
        location_id: ids.shared,
        supplier_id: one,
        lines: [line],
        note: null,
      },
      answer: backOf("Швейна майстерня"),
      says: "Повернення постачальнику записано один раз",
      check: "Перевірити результат повернення",
      list: "/supplier-returns",
      rows: (name: string): object => ({
        items: [backOf(name)],
        has_more: false,
      }),
      also: { "/suppliers": [] },
    },
    {
      name: "correction of the catalogue, over «Моделі»",
      scope: "catalog-correction-pending",
      rights: ["catalog:merge"],
      path: `/catalog/models/${ids.variant}/retire`,
      body: { kind: "retire", product_variant_id: ids.variant },
      answer: {
        correction_id: randomUUID(),
        kind: "RETIRE",
        product_variant_id: ids.variant,
        into_variant_id: null,
        name_before: coat,
        name_after: coat,
        status: "RETIRED",
        details: {},
      },
      says: "прибрано: залишок продають, нового не приймають.",
      list: "/catalog/models",
      rows: (name: string): object => ({
        items: [
          {
            product_variant_id: ids.variant,
            display_name: name,
            status: "ACTIVE",
          },
        ],
        has_more: false,
      }),
      // Its list is what is looked for.
      first: async (page: Page): Promise<void> => {
        await page
          .getByRole("searchbox", { name: "Знайти модель" })
          .fill("відповіді");
      },
    },
    {
      name: "store's state, over «Магазини»",
      scope: "store-state-pending",
      rights: ["sale:create"],
      organization: ["store:manage"],
      path: `/stores/${one}/state`,
      body: { target_id: one, state: "BLOCKED", reason: "Ремонт" },
      answer: storeOf("Ринок", "BLOCKED"),
      says: "«Ринок»: ",
      check: "Перевірити результат зміни",
      list: "/stores",
      rows: (name: string): object => [storeOf(name, "BLOCKED")],
    },
    {
      name: "catalogue's decision, over «Перевірка каталогу»",
      scope: "catalog-pending",
      rights: ["catalog:confirm"],
      path: `/catalog/match-decisions/${one}/reject`,
      saved: {
        path: `/catalog/match-decisions/${one}/reject`,
        body: { reason: "Не наш товар" },
        decisionId: one,
        ambiguous: true,
        since: when,
      },
      answer: decisionOf(coat, "REJECTED"),
      says: "відхилено",
      list: "/catalog/match-decisions",
      rows: (name: string): object => ({
        items: [decisionOf(name, "PENDING")],
        has_more: false,
      }),
      also: {
        [`/catalog/match-decisions/${one}`]: decisionOf(coat, "REJECTED"),
      },
      then: async (page: Page): Promise<void> => {
        await page.getByRole("button", { name: /^Назад до/ }).click();
      },
    },
  ] as {
    name: string;
    scope: string;
    rights: string[];
    organization?: string[];
    path: string;
    body?: object;
    /** Written down in a form of its own: an order's, the catalogue's. */
    saved?: object;
    answer: object;
    /** What the screen says of it once answered. */
    says: string;
    list: string;
    rows: (name: string) => object;
    also?: Record<string, object>;
    /** Checked at a press alone, never by the phone itself. */
    check?: string;
    first?: (page: Page) => Promise<void>;
    then?: (page: Page) => Promise<void>;
  }[])
    test(`a kept ${kept.name}`, async ({ page }) => {
      await seed(page, {
        [`birka:${kept.scope}:${ids.organization}:${ids.user}:${ids.store}`]:
          JSON.stringify(
            kept.saved ?? {
              key: randomUUID(),
              ambiguous: true,
              since: when,
              body: {
                store_id: ids.store,
                command_id: randomUUID(),
                ...kept.body,
              },
            },
          ),
      });
      await serve(page);
      await on(page, "/me", async (route) => {
        await route.fulfill({
          json: {
            ...me,
            organization_permissions: kept.organization ?? [],
            stores: me.stores.map((store) => ({
              ...store,
              permissions: kept.rights,
            })),
          },
        });
      });
      for (const [path, json] of Object.entries(kept.also ?? {}))
        await on(page, path, async (route) => {
          await route.fulfill({ json });
        });
      // Asked before the operation's answer, the list knows nothing of it,
      // and comes only once let; asked after, it does.
      let answered = false;
      let asked = 0;
      let release: () => void = () => undefined;
      const held = new Promise<void>((done) => {
        release = done;
      });
      await on(page, kept.list, async (route, request) => {
        if (request.method() !== "GET") {
          await route.fallback();
          return;
        }
        if (answered) {
          await route.fulfill({ json: kept.rows(fresh) });
          return;
        }
        asked += 1;
        await held;
        await route.fulfill({ json: kept.rows(old) });
      });
      await on(page, kept.path, async (route, request) => {
        if (request.method() !== "POST") {
          await route.fallback();
          return;
        }
        await expect.poll(() => asked).toBeGreaterThan(0);
        answered = true;
        await route.fulfill({ status: 201, json: kept.answer });
      });
      await page.goto(launch());
      await openStore(page, /Подільський/);
      await kept.first?.(page);
      if (kept.check !== undefined)
        await page
          .getByRole("button", { name: kept.check, exact: true })
          .click();
      await expect(page.getByText(kept.says).first()).toBeVisible();
      await kept.then?.(page);
      await expect(page.getByText(fresh).first()).toBeVisible();
      // Nor does the first read, come at last, take its place.
      const late = page.waitForResponse(
        (response) => new URL(response.url()).pathname === `/api/v1${kept.list}`,
      );
      release();
      await (await late).finished();
      await page.evaluate(
        () =>
          new Promise((done) =>
            requestAnimationFrame(() => requestAnimationFrame(done)),
          ),
      );
      await expect(page.getByText(fresh).first()).toBeVisible();
      await expect(page.getByText(old)).toHaveCount(0);
    });

  test("a proposal open and read again as its rejection is sent again: the older reading never takes the answer's place", async ({
    page,
  }) => {
    await serve(page);
    await on(page, "/me", async (route) => {
      await route.fulfill({
        json: {
          ...me,
          stores: me.stores.map((store) => ({
            ...store,
            permissions: ["catalog:confirm"],
          })),
        },
      });
    });
    let sent = 0;
    let status = "PENDING";
    let hold = false;
    let held = 0;
    let release: () => void = () => undefined;
    await on(page, "/catalog/match-decisions", async (route) => {
      await route.fulfill({
        json: { items: [decisionOf(old, status)], has_more: false },
      });
    });
    await on(page, `/catalog/match-decisions/${one}`, async (route) => {
      // Read as it was when asked, whenever it comes.
      const json = decisionOf(old, status);
      if (hold) {
        held += 1;
        await new Promise<void>((done) => {
          release = done;
        });
      }
      await route.fulfill({ json });
    });
    await on(
      page,
      `/catalog/match-decisions/${one}/reject`,
      async (route) => {
        sent += 1;
        if (sent === 1) {
          // Kept: whether it was recorded is not known.
          await route.fulfill({
            status: 500,
            json: { code: "INTERNAL_ERROR", message: "Internal error" },
          });
          return;
        }
        status = "REJECTED";
        await route.fulfill({ status: 201, json: decisionOf(old, status) });
      },
    );
    await page.goto(launch());
    await openStore(page, /Подільський/);
    await section(page, "Перевірка каталогу");
    await page.getByRole("button", { name: new RegExp(old) }).click();
    await page.getByRole("button", { name: "Відхилити", exact: true }).click();
    const sheet = page.getByRole("dialog", { name: "Відхилити пропозицію" });
    await expect(sheet).toHaveAttribute("data-ready", "");
    await sheet.getByRole("textbox").fill("Не наш товар");
    await sheet.getByRole("button", { name: "Відхилити", exact: true }).click();
    // Its sheet says why, until closed.
    await expect(
      sheet.getByRole("alert").filter({ hasText: "ще не підтверджено" }),
    ).toBeVisible();
    // The field it was typed in is shut: the cursor stays in the sheet, Tab
    // goes on inside it, and Escape closes it (2026-12-23).
    await expect(sheet.getByRole("textbox")).toBeDisabled();
    await expect(sheet).toBeFocused();
    await page.evaluate(() => {
      (document.activeElement as HTMLElement | null)?.blur();
    });
    await page.keyboard.press("Escape");
    await expect(sheet).toHaveCount(0);
    const again = page.getByRole("button", { name: /^Перевірити результат/ });
    await expect(again).toBeEnabled();
    // Back from the other app, the proposal is read again; its answer slow.
    hold = true;
    await comeBack(page);
    await expect.poll(() => held).toBe(1);
    hold = false;
    await again.click();
    await expect(page.getByText("Пропозицію відхилено.")).toBeVisible();
    const rejected = page.getByText("Причина відхилення: Не наш товар");
    await expect(rejected).toBeVisible();
    const late = page.waitForResponse(
      (response) =>
        new URL(response.url()).pathname ===
        `/api/v1/catalog/match-decisions/${one}`,
    );
    release();
    await (await late).finished();
    await page.evaluate(
      () =>
        new Promise((done) =>
          requestAnimationFrame(() => requestAnimationFrame(done)),
        ),
    );
    await expect(rejected).toBeVisible();
    await expect(
      page.getByRole("button", { name: "Відхилити", exact: true }),
    ).toHaveCount(0);
  });
});
