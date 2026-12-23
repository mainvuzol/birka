import {
  test,
  expect,
  expectSumRole,
  listRow,
  menu,
  openStore,
  expectHeardWhole,
  shippedFace,
} from "./fixtures";
import type { Locator, Page, Route } from "@playwright/test";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";

/**
 * «Гроші» (spec S29; «Усе на бірці» sections task list, P0-7): the owner's
 * and managers' tab — where the money is now, a place a tag and a line a
 * store, and what came in over a period, the ways down and the stores
 * across. Every figure is the answer of its own stubbed read; none is ever
 * the sum of two stores or two places. The people and stores are the
 * seed's «Центр» and «Ринок».
 */

interface Fixture {
  network_owner_telegram_user_id: string;
  network_centre_manager_telegram_user_id: string;
  network_centre_cashier_telegram_user_id: string;
  network_centre_store_id: string;
  network_market_store_id: string;
  network_old_store_id: string;
}
const fixture = JSON.parse(
  readFileSync(
    process.env.BIRKA_E2E_FIXTURE ?? "/tmp/birka-orders-ui-fixture.json",
    "utf8",
  ),
) as Fixture;

const centre = fixture.network_centre_store_id;
const market = fixture.network_market_store_id;
const old = fixture.network_old_store_id;

/** Opened from Telegram, in a theme if one is given. */
function launch(
  who: string,
  name: string,
  theme?: Record<string, string>,
): string {
  const fields = new URLSearchParams({
    auth_date: String(Math.floor(Date.now() / 1000)),
    user: `{"id":${who},"first_name":"${name}"}`,
  });
  const check = [...fields]
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([key, value]) => `${key}=${value}`)
    .join("\n");
  const secret = createHmac("sha256", "WebAppData")
    .update("123456:TEST-TOKEN-not-a-real-secret")
    .digest();
  fields.set("hash", createHmac("sha256", secret).update(check).digest("hex"));
  const hash = new URLSearchParams({ tgWebAppData: fields.toString() });
  if (theme) hash.set("tgWebAppThemeParams", JSON.stringify(theme));
  return `/#${hash.toString()}`;
}

const owner = (theme?: Record<string, string>): string =>
  launch(fixture.network_owner_telegram_user_id, "Власник", theme);

// --- days and moments, as the phone counts them -----------------------------

const two = (n: number): string => String(n).padStart(2, "0");
function isoOf(at: Date): string {
  return `${String(at.getFullYear())}-${two(at.getMonth() + 1)}-${two(at.getDate())}`;
}

/** The drawer's day `days` ago, 06:00 to 06:00, as «Каса» counts it. */
function drawerDay(days: number): Date {
  const now = new Date();
  return new Date(
    now.getFullYear(),
    now.getMonth(),
    now.getDate() - (now.getHours() < 6 ? 1 : 0) - days,
    12,
  );
}

/** A moment of a drawer day, by the phone's clock: «20:06». */
function at(days: number, hours: number, minutes: number): string {
  const day = drawerDay(days);
  return new Date(
    day.getFullYear(),
    day.getMonth(),
    day.getDate(),
    hours,
    minutes,
  ).toISOString();
}

const today = isoOf(new Date());

// --- the reads, stubbed -----------------------------------------------------

interface Ways {
  cash: string;
  card: string;
  transfer: string;
  notStated?: string;
  money: string;
  debtPayments?: string;
  cod?: string;
  prepaid?: string;
}

function figures(ways: Ways): Record<string, unknown> {
  // What came in and went out are never the net, which alone is shown.
  const more = (net: string): string => (Number(net) + 75).toFixed(2);
  const sum = (net: string): Record<string, string> => ({
    came_in: more(net),
    corrected: "-75.00",
    net,
  });
  const way = (method: string, net: string): Record<string, string> => ({
    method,
    came_in: more(net),
    went_out: "75.00",
    corrected: "0.00",
    net,
  });
  return {
    sales: 3,
    units: 3,
    sold: ways.money,
    returns: 0,
    returned_units: 0,
    returned: "0.00",
    net: ways.money,
    paid_in_full: ways.money,
    debt_payments: ways.debtPayments ?? "0.00",
    paid_back: "0.00",
    corrected_into_till: "0.00",
    money: ways.money,
    ways: [
      way("CASH", ways.cash),
      way("CARD", ways.card),
      way("TRANSFER", ways.transfer),
      way("NOT_STATED", ways.notStated ?? "0.00"),
    ],
    off_till: {
      prepaid_transfer: sum(ways.prepaid ?? "0.00"),
      carrier_cod: sum(ways.cod ?? "0.00"),
    },
  };
}

/** S29's day: «Центр» 1 700 · 1 850 · 2 700, «Ринок» 3 900 · 1 200 · 0.
 * «Центр»'s «Разом» is the report's own, not its ways' 6 250: a sum made on
 * the phone would show. */
const centreDay: Ways = {
  cash: "1700.00",
  card: "1850.00",
  transfer: "2700.00",
  money: "6150.00",
  debtPayments: "500.00",
  cod: "1200.00",
};
const marketDay: Ways = {
  cash: "3900.00",
  card: "1200.00",
  transfer: "0.00",
  money: "5100.00",
};

type Days = Record<string, [string, string, Ways, string?][]>;

/** The report of a period's days, by its `date_from` — none, today — the
 * stores' figures as given; what was asked kept in `asked`. */
async function report(
  page: Page,
  days: Days,
  serverToday = today,
): Promise<string[]> {
  const asked: string[] = [];
  await page.route(/\/api\/v1\/reports\/sales(\?.*)?$/, async (route) => {
    const url = new URL(route.request().url());
    asked.push(url.search);
    const from = url.searchParams.get("date_from") ?? serverToday;
    const to = url.searchParams.get("date_to") ?? serverToday;
    const stores = days[from] ?? days.today ?? [];
    await route.fulfill({
      json: {
        date_from: from,
        date_to: to,
        today: serverToday,
        currency_code: "UAH",
        stores: stores.map(([id, name, ways, state]) => ({
          store_id: id,
          store_name: name,
          store_state: state ?? "ACTIVE",
          ...figures(ways),
        })),
        total: null,
      },
    });
  });
  return asked;
}

interface LastClose {
  id: string;
  days: number;
  closedAt: string;
  counted: string;
}

/** A drawer, its last close — or none yet — and whether it closed today;
 * the close itself read by its id, with what was to be there too, which
 * «Гроші» never shows (G13). */
async function drawer(
  page: Page,
  store: string,
  last: LastClose | null,
  closedToday = false,
): Promise<void> {
  const brief = last && {
    id: last.id,
    number: 7,
    business_day: isoOf(drawerDay(last.days)),
    closed_at: last.closedAt,
    closed_by: "Наталя",
    mine: false,
  };
  await page.route(`**/api/v1/cash/drawer?store_id=${store}`, async (route) => {
    await route.fulfill({
      json: {
        store_id: store,
        store_name: "",
        store_state: "ACTIVE",
        last_close: brief,
        next_is_opening: last === null,
        closed_today: closedToday,
        may_close: true,
        movement_kinds: [],
        may_correct: false,
        movements: [],
        unclosed_days: [],
        reason_owed: null,
      },
    });
  });
  if (!last || !brief) return;
  const ways = {
    came_in: "0.00",
    went_out: "0.00",
    corrected: "0.00",
    net: "0.00",
  };
  await page.route(`**/api/v1/cash/closes/${last.id}`, async (route) => {
    await route.fulfill({
      json: {
        ...brief,
        store_id: store,
        store_name: "",
        opening: false,
        since: null,
        counted: last.counted,
        expected: "9999.00",
        difference: "-4619.00",
        card: ways,
        transfer: ways,
        unclosed_days: [],
        reason: null,
        reason_by: null,
        reason_required: false,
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
      },
    });
  });
}

/** Cash taken out and put in during today's drawer day; one named for an
 * earlier close by its id, recorded late against it. */
async function movements(
  page: Page,
  store: string,
  items: [string, "OUT" | "IN", string, string, string?][],
): Promise<void> {
  await page.route(
    `**/api/v1/cash/movements?store_id=${store}`,
    async (route) => {
      await route.fulfill({
        json: {
          items: items.map(([kind, direction, amount, when, close], n) => ({
            id: `00000000-0000-4000-8000-${store.slice(0, 4)}${String(n).padStart(8, "0")}`,
            store_id: store,
            kind,
            direction,
            amount,
            note: null,
            at: when,
            by: "Наталя",
            for_close_id: close ?? null,
            for_day: close ? isoOf(drawerDay(1)) : null,
            moved_to_close: false,
          })),
        },
      });
    },
  );
}

async function debts(
  page: Page,
  store: string,
  owed: string,
  customers: number,
): Promise<void> {
  await page.route(
    `**/api/v1/credits/summary?store_id=${store}`,
    async (route) => {
      await route.fulfill({ json: { owed, customers, debts: customers } });
    },
  );
}

async function suppliers(
  page: Page,
  store: string,
  owed: string,
  invoices: number,
): Promise<void> {
  await page.route(
    `**/api/v1/supplier-invoices/summary?store_id=${store}`,
    async (route) => {
      await route.fulfill({ json: { owed, invoices, suppliers: [] } });
    },
  );
}

const centreClose = "33333333-3333-4333-8333-333333333331";
const marketClose = "33333333-3333-4333-8333-333333333332";

/** S29 at 11:40: both drawers counted last night, cash taken out at
 * «Ринок» this morning, what customers and suppliers are owed. */
async function s29(page: Page): Promise<string[]> {
  const asked = await report(page, {
    today: [
      [centre, "Центр", centreDay],
      [market, "Ринок", marketDay],
    ],
  });
  await drawer(page, centre, {
    id: centreClose,
    days: 1,
    closedAt: at(1, 20, 6),
    counted: "5380.00",
  });
  await drawer(page, market, {
    id: marketClose,
    days: 1,
    closedAt: at(1, 20, 2),
    counted: "2450.00",
  });
  await movements(page, centre, [["CHANGE", "IN", "200.00", at(0, 9, 0)]]);
  // The courier at 11:30; and 300 taken out last night, recorded this
  // morning against last night's close.
  await movements(page, market, [
    ["SUPPLIER_COURIER", "OUT", "1040.00", at(0, 11, 30)],
    ["SUPPLIER_COURIER", "OUT", "300.00", at(0, 10, 0), marketClose],
  ]);
  await debts(page, centre, "8400.00", 4);
  await debts(page, market, "2600.00", 2);
  await suppliers(page, centre, "38000.00", 3);
  await suppliers(page, market, "9500.00", 1);
  return asked;
}

interface MeStore {
  id: string;
  state: string;
  permissions: string[];
}

/** `/me` with «Центр» and «Ринок» alone — and «Старий», archived, where a
 * journey asks for it: the seed gives its owner more stores, for other
 * journeys. `edit` changes a store where a journey needs it. */
async function me(
  page: Page,
  {
    withOld = false,
    edit = () => undefined,
  }: {
    withOld?: boolean;
    edit?: (store: MeStore) => void;
  } = {},
): Promise<void> {
  const network = [centre, market, ...(withOld ? [old] : [])];
  await page.route("**/api/v1/me", async (route) => {
    const response = await route.fetch();
    const body = (await response.json()) as { stores: MeStore[] };
    body.stores = body.stores.filter((store) => network.includes(store.id));
    body.stores.forEach(edit);
    await route.fulfill({ response, json: body });
  });
}

/** «Гроші» opened from the menu, «Центр» the store. */
async function onMoney(page: Page, url = owner()): Promise<void> {
  await page.goto(url);
  await openStore(page, "Центр");
  await menu(page).getByRole("button", { name: "Гроші", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Гроші", exact: true }),
  ).toBeVisible();
}

function place(page: Page, name: string): Locator {
  return page.getByRole("article", { name, exact: true });
}

function lines(page: Page, name: string): Locator {
  return place(page, name).locator(".money-line");
}

/** A place's stores, each a column or a row: the line itself, or the open
 * store's button in it. */
function cells(page: Page, name: string): Locator {
  return place(page, name).locator(".money-cell");
}

/** A place's figures, a store each, in its order. */
function placeSums(page: Page, name: string): Locator {
  return place(page, name).locator(".money-figure");
}

type Box = { x: number; y: number; width: number; height: number };

async function boxOf(element: Locator): Promise<Box> {
  const box = await element.boundingBox();
  expect(box).not.toBeNull();
  return box ?? { x: 0, y: 0, width: 0, height: 0 };
}

/** Two stores in a place: two columns side by side, a store's name, the
 * words before its figure, the figure, the words after, each under the
 * one before (audit 2026-11-13, money P1-1). */
async function expectColumns(page: Page, name: string): Promise<void> {
  const list = place(page, name).locator(".money-lines").first();
  await expect(list).toHaveClass(/\bmoney-store-columns\b/);
  // Under its title as any place's list, nothing of another's (review).
  await expect(list).toHaveCSS("margin-top", "0px");
  const all = await cells(page, name).all();
  expect(all).toHaveLength(2);
  const [left, right] = await Promise.all(all.map(boxOf));
  expect(right?.x ?? 0).toBeGreaterThanOrEqual(
    (left?.x ?? 0) + (left?.width ?? 0) + 15,
  );
  expect(Math.abs((right?.y ?? 0) - (left?.y ?? 0))).toBeLessThan(1);
  for (const cell of all) {
    const parts = [
      cell.locator(".money-store"),
      cell.locator(".money-before"),
      cell.locator(".money-figure, .money-said"),
      cell.locator(".money-after"),
    ];
    let above: Box | undefined;
    for (const part of parts) {
      if ((await part.count()) === 0) continue;
      const box = await boxOf(part);
      if (above)
        expect(box.y).toBeGreaterThanOrEqual(above.y + above.height - 1);
      above = box;
    }
  }
}

/** One store, or three and more: a row each — the name and its words at
 * the left, the figure at the right of them (audit 2026-11-13, money
 * P1-1). */
async function expectRows(page: Page, name: string): Promise<void> {
  const list = place(page, name).locator(".money-lines").first();
  await expect(list).toHaveClass(/\bmoney-store-rows\b/);
  // Under its title as any place's list, nothing of another's (review).
  await expect(list).toHaveCSS("margin-top", "0px");
  for (const cell of await cells(page, name).all()) {
    const row = await boxOf(cell);
    const store = await boxOf(cell.locator(".money-store"));
    const figure = await boxOf(cell.locator(".money-figure, .money-said"));
    expect(figure.x).toBeGreaterThanOrEqual(store.x + store.width);
    expect(figure.y).toBeGreaterThanOrEqual(row.y - 1);
    expect(figure.y + figure.height).toBeLessThanOrEqual(
      row.y + row.height + 1,
    );
    for (const words of await cell.locator(".money-before, .money-after").all())
      expect((await boxOf(words)).x + 1).toBeLessThan(figure.x);
  }
}

function table(page: Page): Locator {
  return page.locator(".money-table tr");
}

function period(page: Page, name: string): Locator {
  return page
    .getByRole("group", { name: "Період" })
    .getByRole("button", { name, exact: true });
}

function moneyRow(page: Page, name: string | RegExp): Locator {
  return page
    .getByRole("navigation", { name: "Гроші" })
    .getByRole("button", { name });
}

/** A token's colour in the theme drawn. */
async function token(page: Page, name: string): Promise<string> {
  return page.evaluate((name) => {
    const probe = document.createElement("span");
    probe.style.color = `var(${name})`;
    document.body.append(probe);
    const colour = getComputedStyle(probe).color;
    probe.remove();
    return colour;
  }, name);
}

async function colour(element: Locator): Promise<string> {
  return element.evaluate((node) => getComputedStyle(node).color);
}

/** A place's glyph, before its title. */
function glyph(page: Page, name: string): Locator {
  return place(page, name).locator(".money-place-title .icon").first();
}

const weekdays = [
  "Неділя",
  "Понеділок",
  "Вівторок",
  "Середа",
  "Четвер",
  "П’ятниця",
  "Субота",
];
const months = [
  "січня",
  "лютого",
  "березня",
  "квітня",
  "травня",
  "червня",
  "липня",
  "серпня",
  "вересня",
  "жовтня",
  "листопада",
  "грудня",
];

// --- where the money is now --------------------------------------------------

test("the owner's fourth tab is «Гроші»: each place on its own, a line a store, each figure its read's and never two added up; at 360 × 640 the title, the day and «У касах» without a scroll (S29 acceptance)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await me(page);
  await s29(page);
  await onMoney(page);
  await expect(menu(page).getByRole("button")).toHaveText([
    "Сьогодні",
    "Продаж",
    "Замовлення",
    "Гроші",
    /^Ще( — є що перевірити)?$/,
  ]);
  await expect(
    menu(page).getByRole("button", { name: "Гроші", exact: true }),
  ).toHaveAttribute("aria-current", "page");
  // The day and who, under the title; how old it is beside the label.
  const now = new Date();
  await expect(page.locator(".store-line > p")).toHaveText(
    `${weekdays[now.getDay()] ?? ""}, ${String(now.getDate())} ${months[now.getMonth()] ?? ""} · Власник`,
  );
  await expect(page.locator(".money-head .day-stamp").first()).toHaveText(
    /^наживо · \d\d:\d\d$/,
  );
  await expect(
    page.getByRole("heading", { name: "Гроші", exact: true }),
  ).toBeInViewport();
  await expect(page.locator(".store-line > p")).toBeInViewport();
  await expect(place(page, "У касах")).toBeInViewport({ ratio: 1 });
  // In the drawers: last night's counts, each its close's — never what was
  // to be there; out today, only what left today, not the late record of
  // last night's.
  await expect(lines(page, "У касах")).toHaveText([
    "«Центр»: учора порахували 5 380,00 грн о 20:06",
    "«Ринок»: учора порахували 2 450,00 грн о 20:02",
    "«Ринок» · Кур’єру постачальника 1 040,00 грн · 11:30",
  ]);
  await expect(place(page, "У касах").locator(".money-note")).toHaveText(
    "Сьогоднішня готівка — після вечірнього підрахунку.",
  );
  await expect(place(page, "У касах").locator(".money-subhead")).toHaveText(
    "Видано сьогодні",
  );
  await expect(page.getByText(/9\s999,00|4\s619,00/)).toHaveCount(0);
  // Change brought in is no cash taken out.
  await expect(page.getByText(/Розмін/)).toHaveCount(0);
  await expect(lines(page, "Картка сьогодні · звірте з чеком")).toHaveText([
    "«Центр»: 1 850,00 грн",
    "«Ринок»: 1 200,00 грн",
  ]);
  await expect(lines(page, "Перекази сьогодні")).toHaveText([
    "«Центр»: 2 700,00 грн",
    "«Ринок»: 0,00 грн",
  ]);
  await expect(lines(page, "Вам винні клієнти")).toHaveText([
    "«Центр»: Винні 8 400,00 грн · 4 людини",
    "«Ринок»: Винні 2 600,00 грн · 2 людини",
  ]);
  await expect(lines(page, "Ви винні постачальникам")).toHaveText([
    "«Центр»: 38 000,00 грн · 3 накладні",
    "«Ринок»: 9 500,00 грн · 1 накладна",
  ]);
  // Two stores: every place two columns, each figure its store's alone —
  // its name, the words before it, the figure, the words after, as the
  // day's tag lays a store (audit 2026-11-13, money P1-1).
  for (const [name, sums] of [
    ["У касах", ["5 380,00 грн", "2 450,00 грн"]],
    ["Картка сьогодні · звірте з чеком", ["1 850,00 грн", "1 200,00 грн"]],
    ["Перекази сьогодні", ["2 700,00 грн", "0,00 грн"]],
    ["Вам винні клієнти", ["8 400,00 грн", "2 600,00 грн"]],
    ["Ви винні постачальникам", ["38 000,00 грн", "9 500,00 грн"]],
  ] as const) {
    await expectColumns(page, name);
    await expect(placeSums(page, name)).toHaveText([...sums]);
    // Narrower than 390, `money-m`: never the condensed face below 22
    // (frame P2-8).
    for (const sum of await placeSums(page, name).locator(".sum").all())
      await expectSumRole(sum, "money-m");
  }
  await expect(
    cells(page, "У касах").first().locator(".money-before"),
  ).toHaveText("учора порахували");
  await expect(
    cells(page, "У касах").first().locator(".money-after"),
  ).toHaveText("о 20:06");
  await expect(
    cells(page, "Вам винні клієнти").locator(".money-before"),
  ).toHaveText(["Винні", "Винні"]);
  await expect(
    cells(page, "Вам винні клієнти").locator(".money-after"),
  ).toHaveText(["4 людини", "2 людини"]);
  await expect(
    cells(page, "Ви винні постачальникам").locator(".money-after"),
  ).toHaveText(["3 накладні", "1 накладна"]);
  await expect(
    cells(page, "Картка сьогодні · звірте з чеком").locator(
      ".money-before, .money-after",
    ),
  ).toHaveCount(0);
  // A store named as the day's tag names it, in ink; its words in pencil.
  const ink = await token(page, "--ink");
  const pencil = await token(page, "--pencil");
  for (const store of await place(page, "У касах")
    .locator(".money-cell .money-store")
    .all()) {
    await expect(store).toHaveClass(/\bt-label\b/);
    await expect(store).toHaveCSS("text-transform", "uppercase");
    expect(await colour(store)).toBe(ink);
  }
  for (const words of await page
    .locator(".money-cell :is(.money-before, .money-after)")
    .all())
    if (!(await words.evaluate((node) => node.closest(".money-owes"))))
      expect(await colour(words)).toBe(pencil);
    else if (await words.evaluate((node) => node.matches(".money-after")))
      expect(await colour(words)).toBe(pencil);
  // What customers owe in a debt's colour — «Винні» and its figure — and
  // the place's glyph; what is owed to suppliers in ink, its glyph too
  // (money task list after stage 2, P1-1).
  const owedColour = await token(page, "--owed");
  for (const cell of await cells(page, "Вам винні клієнти").all()) {
    expect(await colour(cell.locator(".money-before"))).toBe(owedColour);
    expect(await colour(cell.locator(".money-figure"))).toBe(owedColour);
    // Its kopecks and «грн» too, as a customer's card says a debt (review).
    expect(await colour(cell.locator(".sum-kop"))).toBe(owedColour);
    expect(await colour(cell.locator(".sum-unit"))).toBe(owedColour);
    expect(await colour(cell.locator(".money-store"))).toBe(ink);
  }
  // The colon and the joints for a reader alone, never seen (review).
  for (const hidden of await place(page, "Вам винні клієнти")
    .locator(".money-cell > .visually-hidden")
    .all()) {
    const box = await boxOf(hidden);
    expect(box.width * box.height).toBeLessThanOrEqual(1);
  }
  await expect(
    cells(page, "Вам винні клієнти")
      .first()
      .locator(":scope > .visually-hidden"),
  ).toHaveText([":", "·"]);
  expect(await colour(glyph(page, "Вам винні клієнти"))).toBe(owedColour);
  for (const sum of await placeSums(page, "Ви винні постачальникам").all())
    expect(await colour(sum)).toBe(ink);
  expect(await colour(glyph(page, "Ви винні постачальникам"))).toBe(ink);
  // «Накладні» read the open store alone: its line is the one way, the
  // place's title none (P1-2).
  const owing = place(page, "Ви винні постачальникам");
  const invoices = owing.getByRole("button");
  await expect(invoices).toHaveCount(1);
  await expect(invoices).toHaveAccessibleName(
    "Накладні магазину «Центр»: 38 000,00 грн · 3 накладні",
  );
  await expect(invoices.locator("svg.sale-open")).toHaveCount(1);
  await expect(invoices).not.toContainText("›");
  expect((await invoices.boundingBox())?.height).toBeGreaterThanOrEqual(44);
  // Its whole column the way, its chevron by the words after its figure
  // (audit 2026-11-13, money P1-1).
  expect(await boxOf(invoices)).toEqual(
    await boxOf(owing.locator(".money-line").first()),
  );
  await expect(invoices).toHaveClass(/\bmoney-cell\b/);
  const chevron = await boxOf(invoices.locator("svg.sale-open"));
  const after = await boxOf(invoices.locator(".money-after"));
  expect(chevron.y).toBeLessThan(after.y + after.height);
  expect(chevron.y + chevron.height).toBeGreaterThan(after.y);
  expect(chevron.x).toBeGreaterThanOrEqual(after.x);
  const column = await boxOf(invoices);
  expect(chevron.x + chevron.width).toBeCloseTo(column.x + column.width, 0);
  await expect(
    owing.locator(".money-line").nth(1).getByRole("button"),
  ).toHaveCount(0);
  await expect(page.locator(".money-rule")).toHaveText(
    "Кожне місце окремо — ніколи не складаємо в одну суму.",
  );
  // No sum of two stores, nor of two places, anywhere.
  const text = await page.locator("#root").innerText();
  for (const sum of [
    /7\s830,00/, // the two drawers
    /3\s050,00/, // the two terminals
    /11\s000,00/, // the two stores' customers
    /47\s500,00/, // the two stores' suppliers
    /11\s250,00/, // the two stores' «Разом»
    /6\s250,00/, // «Центр»'s ways
    /4\s550,00/, // «Центр»'s card and transfer
  ])
    expect(text).not.toMatch(sum);
  // What came in today: the ways down, the stores across, «грн» once.
  await expect(period(page, "Сьогодні")).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(table(page)).toHaveText([
    "грн«Центр»«Ринок»",
    "Готівка1 700,003 900,00",
    "Картка1 850,001 200,00",
    "Переказ2 700,000,00",
    "Разом6 150,005 100,00",
  ]);
  await expect(page.locator(".money-outside")).toHaveText([
    "Окремо від «Разом» — замовлення: переказ наперед 0,00 грн · накладений платіж 1 200,00 грн («Центр»)",
    "З них внески за борг: «Центр» 500,00 грн",
  ]);
  await expect(moneyRow(page, /./)).toHaveText([
    "Звіт про продажі",
    "Закриття · Центр",
    "Каса · Центр",
  ]);
  // Their chevron the set's 16 in pencil, never a «›» (audit after stage 2,
  // frame P2-2).
  await expect(moneyRow(page, /./).locator("svg.sale-open")).toHaveCount(3);
  // A list's row by §6.8, one line and still 64 (review's mutants).
  await listRow(page, moneyRow(page, /./).first(), ".more-label");
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(360);
  // Two stores: the table itself does not scroll either.
  expect(
    await page
      .locator(".money-table-wrap")
      .evaluate((node) => node.scrollWidth - node.clientWidth),
  ).toBeLessThanOrEqual(0);
  // Each period whole in its way.
  for (const way of await page
    .getByRole("group", { name: "Період" })
    .getByRole("button")
    .all())
    expect(
      await way.evaluate((node) => node.scrollWidth - node.clientWidth),
    ).toBeLessThanOrEqual(0);
  for (const cell of await page.locator(".money-table td").all())
    expect(
      await cell.evaluate((node) => node.scrollWidth - node.clientWidth),
    ).toBeLessThanOrEqual(0);
  await page.screenshot({ path: "test-results/money.png" });
  await page.screenshot({
    path: "test-results/money-full.png",
    fullPage: true,
  });
});

test("«Ще» › «Гроші» keeps only the suppliers' — «Постачальникам», «Позичене й під реалізацію» — for whoever has the tab: «Каса», the report and «Накладні» are opened from «Гроші»", async ({
  page,
}) => {
  await me(page);
  await s29(page);
  await onMoney(page);
  await menu(page)
    .getByRole("button", { name: /^Ще( — є що перевірити)?$/ })
    .click();
  const more = page.getByRole("navigation", { name: "Ще" });
  await expect(more.locator(".more-group h3")).toContainText(["Гроші"]);
  const group = more
    .locator(".more-group")
    .filter({ has: page.getByRole("heading", { name: "Гроші" }) });
  await expect(group.getByRole("button")).toHaveText([
    /^Постачальникам/,
    /^Позичене й під реалізацію/,
  ]);
  for (const gone of ["Каса", "Звіт про продажі", "Накладні"])
    await expect(
      more.getByRole("button", { name: gone, exact: true }),
    ).toHaveCount(0);
});

test("each way from «Гроші» comes back with «← Гроші»: «Покупці», «Накладні» from the open store's line, «Каса · Центр», «Закриття · Центр» — the tab marked on each", async ({
  page,
}) => {
  await me(page);
  await s29(page);
  await onMoney(page);
  const tab = menu(page).getByRole("button", { name: "Гроші", exact: true });
  const back = page.getByRole("button", { name: "Назад до «Гроші»" });
  for (const [open, heading] of [
    [
      place(page, "Вам винні клієнти").getByRole("button", {
        name: "Вам винні клієнти",
      }),
      "Покупці",
    ],
    [
      place(page, "Ви винні постачальникам").getByRole("button", {
        name: /^Накладні магазину «Центр»/,
      }),
      "Накладні",
    ],
    [moneyRow(page, "Каса · Центр"), "Каса"],
    [moneyRow(page, "Закриття · Центр"), "Закриття"],
  ] as const) {
    await open.click();
    await expect(
      page.getByRole("heading", { name: heading, exact: true }),
    ).toBeVisible();
    await expect(tab).toHaveAttribute("aria-current", "page");
    await expect(back).toHaveText("← Гроші");
    await back.click();
    await expect(
      page.getByRole("heading", { name: "Гроші", exact: true }),
    ).toBeVisible();
    await expect(tab).toBeFocused();
  }
});

test("from «Ринок», «Ви винні постачальникам» keeps the report's order, as every place: «Центр»'s column a line without a way, «Ринок»'s after it the one way, to its own «Накладні»; «Закриття · Ринок» opens «Ринок»'s closes; a manager of one store is two taps from «Накладні» (money task list after stage 2, P1-2; audit 2026-11-15, money P1-1)", async ({
  page,
}) => {
  await me(page);
  await s29(page);
  await page.goto(owner());
  await openStore(page, "Ринок");
  await menu(page).getByRole("button", { name: "Гроші", exact: true }).click();
  const owing = place(page, "Ви винні постачальникам");
  // Each store's column where it stands in every other place: «Центр»,
  // then «Ринок» — never moved for the open store (audit 2026-11-15, money
  // P1-1).
  await expect(owing.locator(".money-line")).toHaveText([
    "«Центр»: 38 000,00 грн · 3 накладні",
    "«Ринок»: 9 500,00 грн · 1 накладна",
  ]);
  await expect(lines(page, "Вам винні клієнти")).toHaveText([
    /^«Центр»: /,
    /^«Ринок»: /,
  ]);
  await expect(owing.getByRole("button")).toHaveCount(1);
  await expect(
    owing.locator(".money-line").nth(1).getByRole("button"),
  ).toHaveAccessibleName(
    "Накладні магазину «Ринок»: 9 500,00 грн · 1 накладна",
  );
  await expect(
    owing.locator(".money-line").first().getByRole("button"),
  ).toHaveCount(0);
  // The way as tall as the column beside it.
  const [centreLine, marketLine] = await owing.locator(".money-line").all();
  if (!centreLine || !marketLine) throw new Error("two stores");
  expect((await boxOf(marketLine)).height).toBeCloseTo(
    (await boxOf(centreLine)).height,
    0,
  );
  await expect(moneyRow(page, /./)).toHaveText([
    "Звіт про продажі",
    "Закриття · Ринок",
    "Каса · Ринок",
  ]);
  const read = (path: string) =>
    page.waitForRequest((request) => {
      const url = new URL(request.url());
      return url.pathname === path;
    });
  const invoices = read("/api/v1/supplier-invoices");
  await owing.getByRole("button").click();
  await expect(
    page.getByRole("heading", { name: "Накладні", exact: true }),
  ).toBeVisible();
  expect(new URL((await invoices).url()).searchParams.get("store_id")).toBe(
    market,
  );
  await page.getByRole("button", { name: "Назад до «Гроші»" }).click();
  const closes = read("/api/v1/cash/closes");
  await moneyRow(page, "Закриття · Ринок").click();
  await expect(
    page.getByRole("heading", { name: "Закриття", exact: true }),
  ).toBeVisible();
  expect(new URL((await closes).url()).searchParams.get("store_id")).toBe(
    market,
  );

  // A manager of one store: the tab and the line, as the tab and the title
  // were.
  await page.goto("about:blank");
  await onMoney(
    page,
    launch(fixture.network_centre_manager_telegram_user_id, "Марко"),
  );
  // Counted from another tab: the tab, then the line.
  await menu(page)
    .getByRole("button", { name: "Сьогодні", exact: true })
    .click();
  await page.evaluate(() => {
    const host = window as unknown as { taps: number };
    host.taps = 0;
    document.addEventListener(
      "click",
      (event) => {
        if ((event.target as Element).closest("button")) host.taps += 1;
      },
      true,
    );
  });
  await menu(page).getByRole("button", { name: "Гроші", exact: true }).click();
  await expect(lines(page, "Ви винні постачальникам")).toHaveText([
    "«Центр»: 38 000,00 грн · 3 накладні",
  ]);
  await place(page, "Ви винні постачальникам")
    .getByRole("button", { name: /^Накладні магазину «Центр»/ })
    .click();
  await expect(
    page.getByRole("heading", { name: "Накладні", exact: true }),
  ).toBeVisible();
  expect(
    await page.evaluate(() => (window as unknown as { taps: number }).taps),
  ).toBe(2);
});

test("nobody owing in any store: each line «Ніхто не винен» in pencil, the place's glyph in ink — a debt's colour only where one is (money task list after stage 2, P1-1)", async ({
  page,
}) => {
  await me(page);
  await s29(page);
  await debts(page, centre, "0.00", 0);
  await debts(page, market, "0.00", 0);
  await onMoney(page);
  await expect(lines(page, "Вам винні клієнти")).toHaveText([
    "«Центр»: Ніхто не винен",
    "«Ринок»: Ніхто не винен",
  ]);
  const pencil = await token(page, "--pencil");
  for (const cell of await cells(page, "Вам винні клієнти").all())
    expect(await colour(cell.locator(".money-said"))).toBe(pencil);
  // One line where the figure would be, no figure (audit 2026-11-13, money
  // P1-1).
  await expect(placeSums(page, "Вам винні клієнти")).toHaveCount(0);
  await expectColumns(page, "Вам винні клієнти");
  expect(await colour(glyph(page, "Вам винні клієнти"))).toBe(
    await token(page, "--ink"),
  );
  await expect(page.locator(".money-owes")).toHaveCount(0);
});

/** «Центр» and «Ринок»'s drawers as given, nothing taken out today. */
async function drawers(
  page: Page,
  centreLast: LastClose | null,
  marketLast: LastClose | null,
  closedToday: [boolean, boolean],
): Promise<void> {
  await me(page);
  await report(page, {
    today: [
      [centre, "Центр", centreDay],
      [market, "Ринок", marketDay],
    ],
  });
  await drawer(page, centre, centreLast, closedToday[0]);
  await drawer(page, market, marketLast, closedToday[1]);
  await movements(page, centre, []);
  await movements(page, market, []);
}

test("a count of today says «сьогодні», an older one its day; a drawer still open today, the line about tonight's count", async ({
  page,
}) => {
  await drawers(
    page,
    { id: centreClose, days: 0, closedAt: at(0, 20, 6), counted: "6100.00" },
    { id: marketClose, days: 3, closedAt: at(3, 19, 55), counted: "800.00" },
    [true, false],
  );
  await onMoney(page);
  const day = drawerDay(3);
  await expect(lines(page, "У касах")).toHaveText([
    "«Центр»: сьогодні порахували 6 100,00 грн о 20:06",
    `«Ринок»: ${two(day.getDate())}.${two(day.getMonth() + 1)} порахували 800,00 грн о 19:55`,
  ]);
  // «Ринок» is still open today: its cash of today is not counted yet.
  await expect(place(page, "У касах").locator(".money-note")).toBeVisible();
  await expect(place(page, "У касах").locator(".money-subhead")).toHaveCount(0);
});

test("a drawer never counted says «Каса ще не рахувалась»", async ({
  page,
}) => {
  await drawers(
    page,
    { id: centreClose, days: 0, closedAt: at(0, 20, 6), counted: "6100.00" },
    null,
    [true, false],
  );
  await onMoney(page);
  await expect(lines(page, "У касах")).toHaveText([
    "«Центр»: сьогодні порахували 6 100,00 грн о 20:06",
    "«Ринок»: Каса ще не рахувалась",
  ]);
  await expect(place(page, "У касах").locator(".money-note")).toBeVisible();
});

test("every drawer counted today: no line about tonight's count", async ({
  page,
}) => {
  await drawers(
    page,
    { id: centreClose, days: 0, closedAt: at(0, 20, 6), counted: "100.00" },
    { id: marketClose, days: 0, closedAt: at(0, 20, 1), counted: "200.00" },
    [true, true],
  );
  await onMoney(page);
  await expect(lines(page, "У касах")).toHaveText([
    "«Центр»: сьогодні порахували 100,00 грн о 20:06",
    "«Ринок»: сьогодні порахували 200,00 грн о 20:01",
  ]);
  await expect(place(page, "У касах").locator(".money-note")).toHaveCount(0);
});

test("a place that cannot be read keeps its plate with «Спробувати ще раз», the others stand; read again, it fills", async ({
  page,
}) => {
  await me(page);
  await s29(page);
  let failing = true;
  await page.route(
    `**/api/v1/supplier-invoices/summary?store_id=${centre}`,
    async (route: Route) => {
      if (failing) {
        await route.fulfill({
          status: 500,
          json: { code: "INTERNAL", message: "boom" },
        });
        return;
      }
      await route.fulfill({
        json: { owed: "38000.00", invoices: 3, suppliers: [] },
      });
    },
  );
  await onMoney(page);
  const owing = place(page, "Ви винні постачальникам");
  await expect(owing.locator(".money-line")).toHaveText([
    "«Центр»: не вдалося прочитати",
    "«Ринок»: 9 500,00 грн · 1 накладна",
  ]);
  // In pencil, in the figure's place (audit 2026-11-13, money P1-1).
  const unreadLine = owing
    .locator(".money-line")
    .first()
    .locator(".money-said");
  await expect(unreadLine).toHaveClass(/\bmoney-unread\b/);
  expect(await colour(unreadLine)).toBe(await token(page, "--pencil"));
  // The way stays, saying what it shows.
  await expect(
    owing.getByRole("button", {
      name: "Накладні магазину «Центр»: не вдалося прочитати",
      exact: true,
    }),
  ).toBeEnabled();
  const retry = owing.getByRole("button", { name: "Спробувати ще раз" });
  await expect(retry).toBeVisible();
  // The others stand, each with its own figures.
  await expect(lines(page, "Вам винні клієнти")).toHaveText([
    "«Центр»: Винні 8 400,00 грн · 4 людини",
    "«Ринок»: Винні 2 600,00 грн · 2 людини",
  ]);
  await expect(lines(page, "Картка сьогодні · звірте з чеком")).toHaveCount(2);
  await expect(
    page.getByRole("button", { name: "Спробувати ще раз" }),
  ).toHaveCount(1);
  failing = false;
  await retry.click();
  await expect(owing.locator(".money-line")).toHaveText([
    "«Центр»: 38 000,00 грн · 3 накладні",
    "«Ринок»: 9 500,00 грн · 1 накладна",
  ]);
  await expect(retry).toHaveCount(0);
});

test("a place read before whose asking again fails keeps its figures, «дані на …» on it alone", async ({
  page,
}) => {
  await page.clock.install();
  await me(page);
  await s29(page);
  await onMoney(page);
  const owing = place(page, "Ви винні постачальникам");
  const owed = "«Центр»: 38 000,00 грн · 3 накладні";
  await expect(owing.locator(".money-line").first()).toHaveText(owed);
  await expect(owing.locator(".day-stamp")).toHaveCount(0);
  // Away for two minutes; meanwhile «Центр»'s invoices cannot be read.
  await menu(page).getByRole("button", { name: "Продаж", exact: true }).click();
  await page.route(
    `**/api/v1/supplier-invoices/summary?store_id=${centre}`,
    async (route: Route) => {
      await route.fulfill({
        status: 500,
        json: { code: "INTERNAL", message: "boom" },
      });
    },
  );
  await page.clock.fastForward("02:00");
  await menu(page).getByRole("button", { name: "Гроші", exact: true }).click();
  await expect(owing.locator(".day-stamp")).toHaveText(/^дані на \d\d:\d\d/);
  await expect(owing.locator(".money-line").first()).toHaveText(owed);
  await expect(
    owing.getByRole("button", { name: "Спробувати ще раз" }),
  ).toHaveCount(0);
  await expect(
    place(page, "Вам винні клієнти").locator(".day-stamp"),
  ).toHaveCount(0);
});

// --- what came in -----------------------------------------------------------

test("«Вчора», «Тиждень» and «Місяць» ask from the server's own today; «Не вказано» only where a store has any; the report opens on the period chosen, «← Гроші» back to it", async ({
  page,
}) => {
  await me(page);
  await s29(page);
  // The server's today is a Thursday, whatever the phone's is.
  const asked = await report(
    page,
    {
      "2026-10-22": [
        [centre, "Центр", centreDay],
        [market, "Ринок", marketDay],
      ],
      "2026-10-21": [
        [centre, "Центр", { ...centreDay, cash: "4300.00", money: "9400.00" }],
        [market, "Ринок", marketDay],
      ],
      "2026-10-19": [
        [
          centre,
          "Центр",
          {
            cash: "13100.00",
            card: "13650.00",
            transfer: "8150.00",
            money: "34900.00",
          },
        ],
        [
          market,
          "Ринок",
          {
            cash: "9400.00",
            card: "7650.00",
            transfer: "2700.00",
            notStated: "150.00",
            money: "19900.00",
          },
        ],
      ],
      "2026-10-01": [
        [
          centre,
          "Центр",
          {
            cash: "58400.00",
            card: "61900.00",
            transfer: "33350.00",
            money: "153650.00",
          },
        ],
        [
          market,
          "Ринок",
          {
            cash: "33200.00",
            card: "29100.00",
            transfer: "12600.00",
            money: "74900.00",
          },
        ],
      ],
    },
    "2026-10-22",
  );
  await onMoney(page);
  await expect(table(page).nth(1)).toHaveText("Готівка1 700,003 900,00");
  await period(page, "Вчора").click();
  await expect(period(page, "Вчора")).toHaveAttribute("aria-pressed", "true");
  await expect(table(page).nth(1)).toHaveText("Готівка4 300,003 900,00");
  await period(page, "Тиждень").click();
  await expect(table(page)).toHaveText([
    "грн«Центр»«Ринок»",
    "Готівка13 100,009 400,00",
    "Картка13 650,007 650,00",
    "Переказ8 150,002 700,00",
    "Не вказано0,00150,00",
    "Разом34 900,0019 900,00",
  ]);
  await period(page, "Місяць").click();
  await expect(table(page).last()).toHaveText("Разом153 650,0074 900,00");
  // The places of now stay today's, whatever the period.
  await expect(lines(page, "Картка сьогодні · звірте з чеком")).toHaveText([
    "«Центр»: 1 850,00 грн",
    "«Ринок»: 1 200,00 грн",
  ]);
  // Nothing orders brought in this month, and no debt paid: no lines.
  await expect(page.locator(".money-outside")).toHaveCount(0);

  await moneyRow(page, "Звіт про продажі").click();
  await expect(
    page.getByRole("heading", { name: "Звіт про продажі", exact: true }),
  ).toBeVisible();
  // «Гроші»'s periods are the report's (stage 2, money task list, P1-1).
  await expect(
    page
      .getByRole("group", { name: "Період", exact: true })
      .getByRole("button", { name: "Місяць", exact: true }),
  ).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator(".store-line > p")).toContainText(
    "Місяць · 01.10 – 22.10 · ",
  );
  await expect(
    menu(page).getByRole("button", { name: "Гроші", exact: true }),
  ).toHaveAttribute("aria-current", "page");
  await page.getByRole("button", { name: "Назад до «Гроші»" }).click();
  await expect(period(page, "Місяць")).toHaveAttribute("aria-pressed", "true");
  await expect(table(page).last()).toHaveText("Разом153 650,0074 900,00");
  // Only the server's days were asked, here and by the report: none of the
  // phone's own clock.
  expect(
    new Set(
      asked.map((search) => {
        const query = new URLSearchParams(search);
        return `${query.get("date_from") ?? "—"}…${query.get("date_to") ?? "—"}`;
      }),
    ),
  ).toEqual(
    new Set([
      "—…—",
      "2026-10-21…2026-10-21",
      "2026-10-19…2026-10-22",
      "2026-10-01…2026-10-22",
    ]),
  );
});

test("«Надійшло»'s periods wait for the server's today; meanwhile the table's place holds the rows it comes with but «Не вказано» — the corner, three ways, «Разом» — in their own heights (audit 2026-11-13, money P2-1)", async ({
  page,
}) => {
  await me(page);
  await s29(page);
  let release = (): void => undefined;
  const held = new Promise<void>((done) => {
    release = done;
  });
  const early: string[] = [];
  await page.route(/\/api\/v1\/reports\/sales(\?.*)?$/, async (route) => {
    early.push(new URL(route.request().url()).search);
    await held;
    await route.fallback();
  });
  await page.goto(owner());
  await openStore(page, "Центр");
  await menu(page).getByRole("button", { name: "Гроші", exact: true }).click();
  for (const name of ["Сьогодні", "Вчора", "Тиждень", "Місяць"])
    await expect(period(page, name)).toBeDisabled();
  // No figure yet: the table's place in grey, as many rows as it comes
  // with, nothing said in sight.
  const wait = page.locator(".table-wait");
  await expect(wait.locator("tr")).toHaveCount(5);
  await expect(wait.locator("table")).toHaveAttribute("aria-hidden", "true");
  await expect(page.locator(".money-table-wrap:not(.table-wait)")).toHaveCount(
    0,
  );
  await expect(wait.getByText("Готівка", { exact: true })).toBeHidden();
  const tall = (await wait.boundingBox())?.height ?? Number.NaN;
  // Nothing dated is asked before the server has said its today.
  expect(early.length).toBeGreaterThan(0);
  expect(early.filter((search) => search.includes("date_"))).toEqual([]);
  release();
  await expect(period(page, "Тиждень")).toBeEnabled();
  await expect(table(page)).toHaveCount(5);
  await expect(wait).toHaveCount(0);
  // The table as tall as its place was: nothing under it jumps.
  expect(
    Math.abs(
      ((await page.locator(".money-table-wrap").boundingBox())?.height ??
        Number.NaN) - tall,
    ),
  ).toBeLessThanOrEqual(1);
});

for (const [name, theme] of [
  ["light", { bg_color: "#ffffff", text_color: "#000000" }],
  ["dark", { bg_color: "#17212b", text_color: "#f5f5f5" }],
] as const)
  test(`in the ${name} theme at 360 and 390 a place read slowly waits in the shape it comes with — grey words before, its figure as tall as it will be, words after — and is not one pixel taller once read; a line with no figure and «Видано сьогодні» in \`meta\` 14/19 (audit 2026-11-15, money P2-5)`, async ({
    page,
  }) => {
    await me(page);
    await s29(page);
    // «Ринок»'s customers owe nothing: a line with no figure.
    await debts(page, market, "0.00", 0);
    let gate: Promise<void> = Promise.resolve();
    let release = (): void => undefined;
    const hold = async (route: Route): Promise<void> => {
      await gate;
      await route.fallback();
    };
    // Every place's figure held: the drawers' last counts, the day's
    // report, what customers owe and what is owed to suppliers.
    await page.route(/\/api\/v1\/cash\/closes\//, hold);
    await page.route(/\/api\/v1\/reports\/sales$/, hold);
    await page.route(/\/api\/v1\/credits\/summary\?/, hold);
    await page.route(/\/api\/v1\/supplier-invoices\/summary\?/, hold);
    // «Ринок»'s drawer itself held too: one drawer waits for its drawer,
    // the other for its last count — each in the same shape.
    await page.route(`**/api/v1/cash/drawer?store_id=${market}`, hold);
    const names = [
      "У касах",
      "Картка сьогодні · звірте з чеком",
      "Перекази сьогодні",
      "Вам винні клієнти",
      "Ви винні постачальникам",
    ];
    for (const width of [360, 390]) {
      gate = new Promise<void>((done) => {
        release = done;
      });
      await page.setViewportSize({ width, height: 900 });
      await page.goto("about:blank");
      await onMoney(page, owner(theme));
      // Held: each store's parts grey in their own sizes, no figure, and
      // nothing of them heard.
      for (const one of names)
        await expect(
          place(page, one).locator(".skeleton-line").first(),
        ).toBeVisible();
      await expect(page.locator(".money .money-figure .sum")).toHaveCount(0);
      for (const grey of await page
        .locator(".money .money-cell .skeleton-line")
        .all())
        await expect(
          grey.locator("xpath=ancestor::*[@aria-hidden='true'][1]"),
        ).toHaveCount(1);
      // A drawer's: the words before, the figure, the words after.
      await expect(cells(page, "У касах")).toHaveCount(2);
      for (const drawer of await cells(page, "У касах").all())
        for (const part of [".money-before", ".money-figure", ".money-after"])
          await expect(drawer.locator(`${part} .skeleton-line`)).toHaveCount(1);
      // A way's: its figure alone.
      await expect(
        cells(page, "Картка сьогодні · звірте з чеком")
          .first()
          .locator(".money-before, .money-after"),
      ).toHaveCount(0);
      // «Видано сьогодні» is not held: read before the places are measured.
      await expect(
        place(page, "У касах").locator(".money-out .money-line").first(),
      ).toBeVisible();
      const tall: number[] = [];
      for (const one of names)
        tall.push((await boxOf(place(page, one))).height);
      await page.screenshot({
        path: `test-results/money-waiting-${String(width)}-${name}.png`,
      });
      release();
      await expect(
        placeSums(page, "Ви винні постачальникам").first(),
      ).toHaveText("38 000,00 грн");
      await expect(page.locator(".money .skeleton-line")).toHaveCount(0);
      // Read: every place as tall as it waited.
      for (const [at, one] of names.entries())
        expect(
          Math.abs((await boxOf(place(page, one))).height - (tall[at] ?? 0)),
        ).toBeLessThanOrEqual(2);
      await page.screenshot({
        path: `test-results/money-read-${String(width)}-${name}.png`,
      });
    }
    // A line with no figure, and «Видано сьогодні»'s, in `meta` 14/19: the
    // nothing in pencil, what was taken out in ink, as before.
    const none = place(page, "Вам винні клієнти").locator(".money-said");
    await expect(none).toHaveText("Ніхто не винен");
    const out = place(page, "У касах").locator(".money-out .money-line");
    await expect(out.first()).toBeVisible();
    for (const line of [none, out.first()]) {
      await expect(line).toHaveCSS("font-size", "14px");
      await expect(line).toHaveCSS("line-height", "19px");
    }
    expect(await colour(none)).toBe(await token(page, "--pencil"));
    expect(await colour(out.first())).toBe(await token(page, "--ink"));
  });

test("a period kept while today's report was forgotten, and it cannot be read again: «Надійшло» says so with «Спробувати ще раз», never waits without end", async ({
  page,
}) => {
  await page.clock.install();
  await me(page);
  await s29(page);
  await onMoney(page);
  await period(page, "Тиждень").click();
  await expect(period(page, "Тиждень")).toHaveAttribute("aria-pressed", "true");
  await expect(table(page)).toHaveCount(5);
  // At the till for longer than a read is kept, the server gone meanwhile.
  await menu(page).getByRole("button", { name: "Продаж", exact: true }).click();
  let failing = true;
  await page.route(/\/api\/v1\/reports\/sales(\?.*)?$/, async (route) => {
    if (failing) {
      await route.fulfill({
        status: 500,
        json: { code: "INTERNAL", message: "boom" },
      });
      return;
    }
    await route.fallback();
  });
  await page.clock.fastForward("31:00");
  await menu(page).getByRole("button", { name: "Гроші", exact: true }).click();
  const came = page.getByRole("region", { name: "Надійшло", exact: true });
  const retry = came.getByRole("button", { name: "Спробувати ще раз" });
  await expect(retry).toBeVisible();
  await expect(period(page, "Тиждень")).toHaveAttribute("aria-pressed", "true");
  failing = false;
  await retry.click();
  await expect(table(page)).toHaveCount(5);
  await expect(retry).toHaveCount(0);
});

// --- who sees what ----------------------------------------------------------

test("a store that does not trade is the report's column with its mark, and a line of each place it is read in; three wide columns at 360 scroll in the table alone", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await me(page, { withOld: true });
  await s29(page);
  await report(page, {
    today: [
      [
        centre,
        "Центр",
        {
          cash: "1311125400.00",
          card: "1311118650.00",
          transfer: "1310996300.00",
          money: "3933240350.00",
        },
      ],
      [
        market,
        "Ринок",
        {
          cash: "1311088900.00",
          card: "1311104200.00",
          transfer: "1310851750.00",
          money: "3933044850.00",
        },
      ],
      [
        old,
        "Старий",
        { cash: "0.00", card: "0.00", transfer: "0.00", money: "0.00" },
        "ARCHIVED",
      ],
    ],
  });
  // «Центр» and «Ринок» counted today; «Старий» never will be: no line
  // about tonight's count.
  await drawer(
    page,
    centre,
    { id: centreClose, days: 0, closedAt: at(0, 20, 6), counted: "100.00" },
    true,
  );
  await drawer(
    page,
    market,
    { id: marketClose, days: 0, closedAt: at(0, 20, 1), counted: "200.00" },
    true,
  );
  await drawer(page, old, null);
  await movements(page, old, []);
  await debts(page, old, "0.00", 0);
  await suppliers(page, old, "0.00", 0);
  await onMoney(page);
  await expect(table(page).first()).toHaveText(
    "грн«Центр»«Ринок»«Старий» в архіві",
  );
  await expect(lines(page, "У касах").nth(2)).toHaveText(
    "«Старий» в архіві: Каса ще не рахувалась",
  );
  await expect(place(page, "У касах").locator(".money-note")).toHaveCount(0);
  await expect(lines(page, "Вам винні клієнти").nth(2)).toHaveText(
    "«Старий» в архіві: Ніхто не винен",
  );
  // Nobody owing, in pencil, as «Сьогодні» says it (money task list after
  // stage 2, P1-1).
  expect(
    await colour(
      lines(page, "Вам винні клієнти").nth(2).locator(".money-said"),
    ),
  ).toBe(await token(page, "--pencil"));
  // Three stores: a row each, the figure at the right in `money-m`, the
  // store that does not trade with its mark (audit 2026-11-13, money P1-1,
  // frame P2-8).
  for (const name of [
    "У касах",
    "Картка сьогодні · звірте з чеком",
    "Перекази сьогодні",
    "Вам винні клієнти",
    "Ви винні постачальникам",
  ])
    await expectRows(page, name);
  await expect(placeSums(page, "Картка сьогодні · звірте з чеком")).toHaveText([
    "1 311 118 650,00 грн",
    "1 311 104 200,00 грн",
    "0,00 грн",
  ]);
  for (const sum of await page
    .locator(".money-store-rows .money-figure .sum")
    .all())
    await expectSumRole(sum, "money-m");
  await expect(
    cells(page, "У касах").nth(2).locator(".money-store .sticker"),
  ).toHaveText("в архіві");
  await expect(
    cells(page, "У касах").nth(2).locator(".money-store .sticker"),
  ).toHaveCSS("text-transform", "none");
  // The open store's row, the way: its parts in the middle of it (review).
  const way = place(page, "Ви винні постачальникам").getByRole("button");
  const wayBox = await boxOf(way);
  const wayChevron = await boxOf(way.locator("svg.sale-open"));
  expect(
    Math.abs(
      wayChevron.y + wayChevron.height / 2 - (wayBox.y + wayBox.height / 2),
    ),
  ).toBeLessThanOrEqual(2);
  await page.screenshot({
    path: "test-results/money-rows-360.png",
    fullPage: true,
  });
  await expect(lines(page, "Ви винні постачальникам").nth(2)).toHaveText(
    "«Старий» в архіві: Нічого не винні",
  );
  // Three wide stores — wider than the phone in any font: the table alone
  // scrolls, the page never; scrolled, its last store comes whole into
  // sight.
  const wrap = page.locator(".money-table-wrap");
  expect(
    await wrap.evaluate((node) => node.scrollWidth - node.clientWidth),
  ).toBeGreaterThan(0);
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(360);
  const last = page.locator(".money-table thead th").last();
  await wrap.scrollIntoViewIfNeeded();
  await expect(last).not.toBeInViewport({ ratio: 0.99 });
  await wrap.evaluate((node) => {
    node.scrollLeft = node.scrollWidth;
  });
  // Whole but for a part of a pixel.
  await expect(last).toBeInViewport({ ratio: 0.99 });
});

test("a store of `/me` where this person does not read the report has no line in any place", async ({
  page,
}) => {
  await me(page, {
    edit: (store) => {
      if (store.id === market)
        store.permissions = store.permissions.filter(
          (permission) => permission !== "report:view_financial",
        );
    },
  });
  await s29(page);
  await report(page, { today: [[centre, "Центр", centreDay]] });
  await onMoney(page);
  for (const name of [
    "У касах",
    "Картка сьогодні · звірте з чеком",
    "Перекази сьогодні",
    "Вам винні клієнти",
    "Ви винні постачальникам",
  ])
    await expect(lines(page, name)).toHaveText([/^«Центр»: /]);
  await expect(page.getByText(/«Ринок»/)).toHaveCount(0);
});

test("a manager of one store: one column, and no suppliers' place without «supplier:debt»; a cashier has no «Гроші», «Каса» a tab of their own", async ({
  page,
}) => {
  await me(page, {
    edit: (store) => {
      store.permissions = store.permissions.filter(
        (permission) => permission !== "supplier:debt",
      );
    },
  });
  await s29(page);
  await report(page, { today: [[centre, "Центр", centreDay]] });
  await onMoney(
    page,
    launch(fixture.network_centre_manager_telegram_user_id, "Марко"),
  );
  await expect(table(page).first()).toHaveText("грн«Центр»");
  await expect(lines(page, "У касах")).toHaveText([
    "«Центр»: учора порахували 5 380,00 грн о 20:06",
  ]);
  // One store: a row, its figure at the right (audit 2026-11-13, money
  // P1-1).
  await expectRows(page, "У касах");
  await expectRows(page, "Вам винні клієнти");
  await expect(place(page, "Ви винні постачальникам")).toHaveCount(0);
  await expect(page.getByText(/«Ринок»/)).toHaveCount(0);

  await page.goto("about:blank");
  await page.goto(
    launch(fixture.network_centre_cashier_telegram_user_id, "Ліда"),
  );
  await expect(menu(page).getByRole("button").first()).toHaveText("Продаж");
  await expect(
    menu(page).getByRole("button", { name: "Гроші", exact: true }),
  ).toHaveCount(0);
  await expect(
    menu(page).getByRole("button", { name: "Каса", exact: true }),
  ).toBeVisible();
});

test("the open store owing its suppliers nothing beside one that owes: its column still the whole way, as tall as the other's, its chevron by «Нічого не винні» (audit 2026-11-13, money P1-1; review)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await me(page);
  await s29(page);
  await suppliers(page, centre, "0.00", 0);
  await onMoney(page);
  await expectColumns(page, "Ви винні постачальникам");
  const owing = place(page, "Ви винні постачальникам");
  const way = owing.getByRole("button");
  await expect(way).toHaveAccessibleName(
    "Накладні магазину «Центр»: Нічого не винні",
  );
  const [mine, other] = await owing.locator(".money-line").all();
  if (!mine || !other) throw new Error("two stores");
  // The other's column is the taller — its figure and its words after —
  // and the way is as tall.
  const otherBox = await boxOf(other);
  expect(otherBox.height).toBeGreaterThan(
    (await boxOf(way.locator(".money-said"))).height +
      (await boxOf(way.locator(".money-store"))).height +
      8,
  );
  expect(await boxOf(way)).toEqual(await boxOf(mine));
  expect((await boxOf(way)).height).toBeCloseTo(otherBox.height, 0);
  // Nothing after its line: the chevron beside the line itself.
  const chevron = await boxOf(way.locator("svg.sale-open"));
  const line = await boxOf(way.locator(".money-said"));
  expect(chevron.y).toBeLessThan(line.y + line.height);
  expect(chevron.y + chevron.height).toBeGreaterThan(line.y);
});

// --- a place's stores, by width (audit 2026-11-13, money P1-1) -------------

for (const [name, theme] of [
  ["light", { bg_color: "#ffffff", text_color: "#000000" }],
  ["dark", { bg_color: "#17212b", text_color: "#f5f5f5" }],
] as const)
  test(`in the ${name} theme two stores are two columns: at 360 every figure \`money-m\` and «38 000,00 грн» on one line; at 390 32 in the display face, a million at 24 on one line, nothing wider than the phone (audit 2026-11-13, money P1-1, frame P2-8)`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 360, height: 640 });
    // In the app's face, as it is meant to be seen.
    await shippedFace(page);
    await me(page);
    await s29(page);
    await onMoney(page, owner(theme));
    await page.evaluate(() => document.fonts.ready);
    const owing = placeSums(page, "Ви винні постачальникам");
    await expect(owing.first()).toHaveText("38 000,00 грн");
    await expectHeardWhole(page.locator("section.money").first());
    for (const sum of await page.locator(".money-figure .sum").all())
      await expectSumRole(sum, "money-m");
    // One line, in its column.
    for (const figure of await page.locator(".money-figure").all()) {
      const box = await boxOf(figure);
      expect(box.height).toBeLessThanOrEqual(24.5);
      const cell = await boxOf(
        figure.locator("xpath=ancestor::*[contains(@class,'money-cell')][1]"),
      );
      expect(box.x + box.width).toBeLessThanOrEqual(cell.x + cell.width + 0.5);
    }
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(360);
    await page.screenshot({
      path: `test-results/money-columns-360-${name}.png`,
    });

    // From 390, 32 in the display face; a million at 24.
    await suppliers(page, centre, "1250000.00", 3);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("about:blank");
    await onMoney(page, owner(theme));
    await expect(owing.first()).toHaveText("1 250 000,00 грн");
    await page.evaluate(() => document.fonts.ready);
    expect(
      await page.evaluate(() =>
        document.fonts.check(
          '800 32px "Fira Sans Extra Condensed"',
          "5 380,00 грн",
        ),
      ),
    ).toBe(true);
    for (const sum of await page
      .locator(".money-store-columns .money-figure:not(.long) .sum")
      .all())
      await expectSumRole(sum, "money-l");
    await expect(page.locator(".money-figure.long")).toHaveCount(1);
    await expect(owing.first()).toHaveClass(/\blong\b/);
    await expect(owing.first()).toHaveCSS("font-size", "24px");
    await expect(owing.first().locator(".sum")).toHaveCSS("font-weight", "800");
    // One line: under one and a half of its line, where two would be twice
    // it.
    const million = await boxOf(owing.first());
    expect(million.height).toBeLessThan(1.5 * 34);
    const column = await boxOf(cells(page, "Ви винні постачальникам").first());
    expect(million.x + million.width).toBeLessThanOrEqual(
      column.x + column.width + 0.5,
    );
    for (const figure of await page
      .locator(".money-store-columns .money-figure:not(.long)")
      .all())
      expect((await boxOf(figure)).height).toBeLessThan(1.5 * 34);
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(390);
    // Narrower than 390, a million keeps its 24 in the display face, as the
    // day's tag's; the rest `money-m`, nothing wider than the phone.
    await page.setViewportSize({ width: 360, height: 640 });
    await expect(owing.first()).toHaveCSS("font-size", "24px");
    await expect(owing.first()).toHaveCSS("line-height", "34px");
    await expect(owing.first().locator(".sum")).toHaveCSS("font-weight", "800");
    await expect(placeSums(page, "Ви винні постачальникам").nth(1)).toHaveCSS(
      "font-size",
      "20px",
    );
    const narrow = await boxOf(owing.first());
    const narrowColumn = await boxOf(
      cells(page, "Ви винні постачальникам").first(),
    );
    expect(narrow.x + narrow.width).toBeLessThanOrEqual(
      narrowColumn.x + narrowColumn.width + 0.5,
    );
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(360);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.screenshot({
      path: `test-results/money-columns-390-${name}.png`,
      fullPage: true,
    });
  });

// --- both themes ------------------------------------------------------------

/** The WCAG contrast of an element's text against what it is drawn on. */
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

for (const [name, theme, scheme] of [
  ["light", { bg_color: "#ffffff", text_color: "#000000" }, "light"],
  ["dark", { bg_color: "#17212b", text_color: "#f5f5f5" }, "dark"],
] as const)
  test(`in the ${name} theme at 360 × 640 every place, the table and the rows read at 4.5:1`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 360, height: 640 });
    await me(page);
    await s29(page);
    await onMoney(page, owner(theme));
    expect(
      await page.evaluate(() => document.documentElement.dataset.theme),
    ).toBe(scheme);
    await expect(table(page)).toHaveCount(5);
    // What customers owe in this theme's debt colour, the place's glyph
    // too (money task list after stage 2, P1-1; review).
    const owedColour = await token(page, "--owed");
    const owing = lines(page, "Вам винні клієнти").first();
    await expect(owing).toHaveClass(/\bmoney-owes\b/);
    expect(await colour(owing.locator(".money-figure"))).toBe(owedColour);
    expect(await colour(owing.locator(".money-before"))).toBe(owedColour);
    expect(await colour(glyph(page, "Вам винні клієнти"))).toBe(owedColour);
    expect(owedColour).toBe(
      scheme === "dark" ? "rgb(255, 157, 110)" : "rgb(161, 56, 14)",
    );
    // A place's row, its chevron the set's 16, never a «›» (audit after
    // stage 2, frame P2-2).
    await expect(
      page.locator(".money-place-open").first().locator("svg.sale-open"),
    ).toHaveCount(1);
    await expect(page.locator(".money-place-open").first()).not.toContainText(
      "›",
    );
    for (const part of [
      page.locator(".money-head h2").first(),
      page.locator(".money-head .day-stamp").first(),
      page.locator(".money-place-title").first(),
      page.locator(".money-place-open").first(),
      page.locator(".money-line .money-store").first(),
      page.locator(".money-line .money-before").first(),
      page.locator(".money-line .money-figure").first(),
      page.locator(".money-line .money-after").first(),
      page.locator(".money-note"),
      page.locator(".money-subhead"),
      page.locator(".money-rule"),
      period(page, "Сьогодні"),
      period(page, "Тиждень"),
      page.locator(".money-table thead th").nth(1),
      page.locator(".money-table tbody th").first(),
      page.locator(".money-table tbody td").first(),
      page.locator(".money-total td").first(),
      page.locator(".money-outside").first(),
      moneyRow(page, "Закриття · Центр"),
      // A debt's colour, and the open store's way (money task list after
      // stage 2, P1-1, P1-2).
      lines(page, "Вам винні клієнти").first().locator(".money-store"),
      lines(page, "Вам винні клієнти").first().locator(".money-before"),
      lines(page, "Вам винні клієнти").first().locator(".money-figure"),
      lines(page, "Вам винні клієнти").first().locator(".money-after"),
      page.locator(".money-line-open .money-store"),
      page.locator(".money-line-open .money-figure"),
      page.locator(".money-line-open .money-after"),
    ])
      expect(await contrast(part)).toBeGreaterThanOrEqual(4.5);
    // «Надійшло»'s rows parted by a divider's hairline, never a control's
    // edge (money task list after stage 2, P2-4).
    const hairline = await token(page, "--hairline");
    expect(hairline).not.toBe(await token(page, "--edge"));
    for (const row of await page.locator(".money-table tbody tr").all())
      await expect(row).toHaveCSS("border-top-color", hairline);
    // Its rows' names and «грн» `meta` 14/19 500 in pencil, as the report's
    // table — no text 15 that is not a button (audit 2026-11-18, money P2-4
    // (б)); «Разом» the total's 700 in ink.
    const pencil = await token(page, "--pencil");
    for (const cell of [
      ...(await page
        .locator(".money-table tbody tr:not(.money-total) th")
        .all()),
      page.locator(".money-table .money-unit"),
    ]) {
      await expect(cell).toHaveCSS("font-size", "14px");
      await expect(cell).toHaveCSS("line-height", "19px");
      await expect(cell).toHaveCSS("font-weight", "500");
      expect(await colour(cell)).toBe(pencil);
    }
    const total = page.locator(".money-total th");
    await expect(total).toHaveCSS("font-size", "14px");
    await expect(total).toHaveCSS("font-weight", "700");
    expect(await colour(total)).toBe(await token(page, "--ink"));
    await page.screenshot({
      path: `test-results/money-${name}.png`,
      fullPage: true,
    });
  });
