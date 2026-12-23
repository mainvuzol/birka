import {
  test,
  expect,
  expectListMore,
  expectEmpty,
  expectSumRole,
  holdReads,
  menu,
  openStore,
  section,
  expectHeardWhole,
  shippedFace,
} from "./fixtures";
import type { Locator, Page, Request, Route } from "@playwright/test";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";

/**
 * «Сьогодні» («Усе на бірці» task list, P0-6, part 1; spec S04–S05): the
 * first tab for whoever reads the report, the day-tag of every store they
 * read it in — the total, the money's line, a column a store with its
 * drawer and its debts, the parcels' line — every figure a field the
 * server answered. The reads are stubbed; the people and stores are the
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

/** Opened from Telegram; `version` as its launch data names it, if at all. */
function launch(who: string, name: string, version?: string): string {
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
  if (version) hash.set("tgWebAppVersion", version);
  return `/#${hash.toString()}`;
}

const owner = (): string =>
  launch(fixture.network_owner_telegram_user_id, "Власник");

// --- the reads, stubbed -----------------------------------------------------

interface Day {
  sold: string;
  units: number;
  returned_units?: number;
  money?: string;
  cod?: string;
  prepaid?: string;
}

function figures(day: Day): Record<string, unknown> {
  const way = (net: string): Record<string, string> => ({
    came_in: net,
    corrected: "0.00",
    net,
  });
  return {
    sales: day.units,
    units: day.units,
    sold: day.sold,
    returns: day.returned_units ? 1 : 0,
    returned_units: day.returned_units ?? 0,
    returned: day.returned_units ? "1850.00" : "0.00",
    net: day.sold,
    paid_in_full: day.money ?? day.sold,
    debt_payments: "0.00",
    paid_back: "0.00",
    corrected_into_till: "0.00",
    money: day.money ?? day.sold,
    ways: ["CASH", "CARD", "TRANSFER", "NOT_STATED"].map((method) => ({
      method,
      came_in: method === "CASH" ? (day.money ?? day.sold) : "0.00",
      went_out: "0.00",
      corrected: "0.00",
      net: method === "CASH" ? (day.money ?? day.sold) : "0.00",
    })),
    off_till: {
      prepaid_transfer: way(day.prepaid ?? "0.00"),
      carrier_cod: way(day.cod ?? "0.00"),
    },
  };
}

const today = new Date();
const two = (n: number): string => String(n).padStart(2, "0");
const iso = `${String(today.getFullYear())}-${two(today.getMonth() + 1)}-${two(today.getDate())}`;

/** The day of «Центр» and «Ринок» as S04 draws it: 12 050,00 грн, six
 * coats, one back; 10 850,00 грн through the tills, 1 200,00 грн by cash
 * on delivery. */
const centreDay: Day = { sold: "6950.00", units: 4, money: "6350.00" };
const marketDay: Day = {
  sold: "5100.00",
  units: 2,
  returned_units: 1,
  money: "4500.00",
};
const totalDay: Day = {
  sold: "12050.00",
  units: 6,
  returned_units: 1,
  money: "10850.00",
  cod: "1200.00",
};

async function report(
  page: Page,
  stores: [string, string, Day][],
  total: Day | null,
): Promise<void> {
  await page.route("**/api/v1/reports/sales", async (route) => {
    await route.fulfill({
      json: {
        date_from: iso,
        date_to: iso,
        today: iso,
        currency_code: "UAH",
        stores: stores.map(([id, name, day]) => ({
          store_id: id,
          store_name: name,
          store_state: "ACTIVE",
          ...figures(day),
        })),
        total: total ? figures(total) : null,
      },
    });
  });
}

/** A drawer open since last night, or closed today at `closedAt`. */
async function drawer(
  page: Page,
  store: string,
  closedAt: string | null,
): Promise<void> {
  await page.route(`**/api/v1/cash/drawer?store_id=${store}`, async (route) => {
    const at = closedAt ?? new Date(Date.now() - 16 * 3600_000).toISOString();
    await route.fulfill({
      json: {
        store_id: store,
        store_name: "",
        store_state: "ACTIVE",
        last_close: {
          id: "33333333-3333-4333-8333-333333333333",
          number: 7,
          business_day: iso,
          closed_at: at,
          closed_by: "Наталя",
          mine: false,
        },
        next_is_opening: false,
        closed_today: closedAt !== null,
        may_close: true,
        movement_kinds: [],
        may_correct: false,
        movements: [],
        unclosed_days: [],
        reason_owed: null,
      },
    });
  });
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

async function orders(
  page: Page,
  store: string,
  counts: [number, number, number],
  hasMore = false,
): Promise<void> {
  const statuses = ["READY_TO_DISPATCH", "DISPATCHED", "ARRIVED"];
  await page.route(`**/api/v1/orders?store_id=${store}&**`, async (route) => {
    // The day-tag's read alone: «Замовлення»'s next pages are its own.
    const url = route.request().url();
    if (!url.includes("status=open") || url.includes("offset=")) {
      await route.fallback();
      return;
    }
    await route.fulfill({
      json: {
        orders: counts.flatMap((count, at) =>
          Array.from({ length: count }, (_, n) => ({
            id: `00000000-0000-4000-8000-${String(at)}${String(n).padStart(11, "0")}`,
            store_id: store,
            status: statuses[at],
            items: [],
            created_at: new Date().toISOString(),
          })),
        ),
        has_more: hasMore,
      },
    });
  });
}

/** A store's parcels to send, oldest first: each order's goods as «Замовлення»
 * gets them — a model and colour, a size, how many. */
async function parcels(
  page: Page,
  store: string,
  goods: [string, string, number][][],
  hasMore = false,
): Promise<void> {
  await page.route(`**/api/v1/orders?store_id=${store}&**`, async (route) => {
    const url = route.request().url();
    if (!url.includes("status=open") || url.includes("offset=")) {
      await route.fallback();
      return;
    }
    await route.fulfill({
      json: {
        // Newest first, as the server answers: the tag says the oldest
        // first.
        orders: goods
          .map((items, at) => ({
            id: `00000000-0000-4000-8000-9${String(at).padStart(11, "0")}`,
            store_id: store,
            status: "READY_TO_DISPATCH",
            created_at: new Date(Date.now() - (goods.length - at) * 60_000)
              .toISOString(),
            items: items.map(([display_name, size_label, quantity], n) => ({
              id: `00000000-0000-4000-8000-8${String(at)}${String(n).padStart(10, "0")}`,
              display_name,
              size_label,
              quantity,
            })),
          }))
          .reverse()
          .concat([
            {
              id: "00000000-0000-4000-8000-700000000000",
              store_id: store,
              status: "DISPATCHED",
              created_at: new Date().toISOString(),
              items: [
                {
                  id: "00000000-0000-4000-8000-710000000000",
                  display_name: "Вже в дорозі",
                  size_label: "M",
                  quantity: 1,
                },
              ],
            },
          ]),
        has_more: hasMore,
      },
    });
  });
}

/** A store's «Брак»: the units awaiting inspection, oldest first, and one
 * already being looked at, which waits on nobody here. */
async function damaged(
  page: Page,
  store: string,
  units: [string, string | null][],
): Promise<void> {
  const unit = (
    [name, size]: [string, string | null],
    at: number,
    status: string,
  ): Record<string, unknown> => ({
    id: `00000000-0000-4000-8000-6${String(at).padStart(11, "0")}`,
    display_name: name,
    size,
    status,
    returned_at: new Date(Date.now() - (units.length - at) * 86_400_000)
      .toISOString(),
    status_by: null,
    status_at: null,
    sold_from_location_id: "00000000-0000-4000-8000-500000000000",
    sold_from_location_name: "Основний",
    back_to_sold_from: true,
    note: null,
  });
  await page.route(
    `**/api/v1/damaged-units?store_id=${store}`,
    async (route) => {
      await route.fulfill({
        json: {
          units: [
            ...units.map((one, at) => unit(one, at, "AWAITING")).reverse(),
            unit(["Оглядають", "S"], 99, "INSPECTING"),
          ],
        },
      });
    },
  );
}

/** A store's lists of existing stock: those in review, each its lines —
 * ready to approve, unless `undecided` gives it lines with no answer yet
 * (none: nothing matched, nothing to put in stock); one approved, and one
 * of a warehouse it shares, kept by another store. */
async function lists(
  page: Page,
  store: string,
  inReview: number[],
  undecided: (number | null)[] = [],
  /** «Початкові залишки»' own read page by page: those in review past its
   * first page (audit 2026-11-20, goods Н2); «Сьогодні»'s, all at once. */
  paged = false,
): Promise<void> {
  const list = (
    at: number,
    status: string,
    lines: number,
    keeper = store,
    open: number | null = null,
  ): Record<string, unknown> => {
    const id = `00000000-0000-4000-8000-4${String(at).padStart(11, "0")}`;
    const basis = (n: number): Record<string, number> => ({
      STATED: n,
      STATED_BY_SIZE: 0,
      LINE_IMPLIES_ONE: 0,
      RECOUNTED: 0,
      OWNER_KNOWLEDGE: 0,
    });
    return {
      snapshot_id: id,
      command_id: id,
      store_id: keeper,
      store_name: "Центр",
      store_state: "ACTIVE",
      location_id: "00000000-0000-4000-8000-500000000000",
      status,
      source_document_ref: "Зошит",
      captured_at: null,
      review_revision: 1,
      created_at: new Date().toISOString(),
      rejection_reason: null,
      decided_at: null,
      summary: {
        lines,
        // Unmatched and in doubt, both of them undecided.
        pending: (open ?? 0) - Math.floor((open ?? 0) / 2),
        needs_review: Math.floor((open ?? 0) / 2),
        resolved: lines - (open ?? 0),
        skipped: 0,
        allocations: open === 0 ? 0 : lines - (open ?? 0),
        units: lines,
        lines_differing_from_source: 0,
        lines_by_basis: basis(lines),
        units_by_basis: basis(lines),
        parts: 1,
        parts_removed: 0,
        limits: { lines: 5000, allocations: 20000 },
      },
      ready_to_approve: open === null,
      application: null,
    };
  };
  await page.route(
    `**/api/v1/snapshots?store_id=${store}&**`,
    async (route, request) => {
      const reviewed = inReview.map((lines, at) =>
        list(at, "IN_REVIEW", lines, store, undecided[at] ?? null),
      );
      const others = [
        list(50, "APPLIED", 30),
        list(51, "IN_REVIEW", 7, "00000000-0000-4000-8000-300000000000"),
      ];
      const offset = new URL(request.url()).searchParams.get("offset");
      if (paged && offset !== null) {
        await route.fulfill({
          json:
            offset === "0"
              ? { items: others, has_more: true }
              : { items: reviewed, has_more: false },
        });
        return;
      }
      await route.fulfill({
        json: { items: [...reviewed, ...others], has_more: false },
      });
    },
  );
  // A list opened from its tag: no line or file read here.
  await page.route(
    `**/api/v1/snapshots/*/lines?store_id=${store}&**`,
    async (route) => {
      await route.fulfill({ json: { items: [], has_more: false } });
    },
  );
  await page.route(
    `**/api/v1/snapshots/*/parts?store_id=${store}`,
    async (route) => {
      await route.fulfill({ json: { items: [] } });
    },
  );
}

/** The night's copy, made today at 03:15. */
function night(ok: boolean): Record<string, unknown> {
  const at = new Date();
  at.setHours(3, 15, 0, 0);
  return {
    started_at: new Date(at.getTime() - 120_000).toISOString(),
    finished_at: at.toISOString(),
    ok,
    archive: ok ? "birka-2026.dump" : null,
    archive_bytes: ok ? 1_048_576 : null,
    drill_ok: ok ? true : null,
    restore_seconds: ok ? 4.2 : null,
    reasons: ok ? [] : ["Немає місця на диску"],
  };
}

/** The network's backups: in order by default; `edit` breaks them. */
async function backups(
  page: Page,
  edit: (body: Record<string, unknown>) => void = () => undefined,
): Promise<void> {
  await page.route("**/api/v1/backups", async (route) => {
    const good = night(true);
    const body: Record<string, unknown> = {
      state: "OK",
      checked_at: new Date().toISOString(),
      due_hours: 26,
      latest: good,
      last_good: good,
      nights: [good],
      your_last_message: null,
      server: { looked_at: new Date().toISOString(), open: [], recent: [] },
    };
    edit(body);
    await route.fulfill({ json: body });
  });
}

const way = (): Record<string, string> => ({
  came_in: "0.00",
  went_out: "0.00",
  corrected: "0.00",
  net: "0.00",
});

/** A close of a store's drawer, as `GET /cash/closes` answers it. */
interface Closing {
  store: string;
  name: string;
  /** The drawer's day it closed. */
  day: string;
  at: Date;
  by: string;
  /** None for a first count. */
  difference: string | null;
  reason: string | null;
}

/** The closes of every store this person reads the money of. */
async function closes(
  page: Page,
  items: readonly Closing[],
): Promise<void> {
  await page.route("**/api/v1/cash/closes?**", async (route) => {
    if (route.request().method() !== "GET") {
      await route.fallback();
      return;
    }
    await route.fulfill({
      json: {
        items: items.map((close, at) => ({
          id: `00000000-0000-4000-8000-7${String(at).padStart(11, "0")}`,
          number: at + 1,
          business_day: close.day,
          closed_at: close.at.toISOString(),
          closed_by: close.by,
          mine: false,
          store_id: close.store,
          store_name: close.name,
          opening: close.difference === null,
          since: null,
          counted: "1000.00",
          expected: close.difference === null ? null : "1000.00",
          difference: close.difference,
          card: way(),
          transfer: way(),
          unclosed_days: [],
          reason: close.reason,
          reason_by: close.reason === null ? null : close.by,
          reason_required:
            close.difference !== null &&
            Math.abs(Number(close.difference)) >= 1,
          opening_float: "0.00",
          cash_in: "0.00",
          cash_out: "0.00",
          taken_out: "0.00",
          put_in: "0.00",
          cash_corrected: "0.00",
          prepaid_transfer: "0.00",
          carrier_cod: "0.00",
          not_stated: way(),
          explained: "0.00",
          unexplained: close.difference,
          explanations: [],
        })),
        has_more: false,
      },
    });
  });
}

interface Warehouse {
  id: string;
  name: string;
  /** The store's «Брак». */
  damaged?: boolean;
  paused?: boolean;
  /** Nothing ever recorded in it: its opening list awaited. */
  empty?: boolean;
}

/** A store's warehouses. */
async function warehouses(
  page: Page,
  store: string,
  places: readonly Warehouse[],
  /** Answered this many ms late. */
  late = 0,
): Promise<void> {
  await page.route(
    `**/api/v1/stock-locations?store_id=${store}`,
    async (route) => {
      await new Promise((done) => setTimeout(done, late));
      await route.fulfill({
        json: places.map((place, at) => ({
          id: place.id,
          code: `W${String(at)}`,
          name: place.name,
          is_active: place.paused !== true,
          can_sell: place.damaged !== true,
          can_receive: true,
          damaged_returns: place.damaged === true,
          awaiting_first_stock: place.empty === true,
        })),
      });
    },
  );
}

/** A stocktake finished: by whom, when, and what it found. */
interface Finished {
  id: string;
  by: string;
  at: Date;
  shortage: number;
  surplus: number;
  /** The store it was taken in, when not the one read through. */
  keeper?: string;
}

/** A warehouse's stocktakes, read through a store; one open, which is not
 * news. */
async function stocktakes(
  page: Page,
  store: string,
  place: Warehouse,
  finished: readonly Finished[],
): Promise<void> {
  const sums = (shortage: number, surplus: number): Record<string, number> => ({
    counted_positions: 40,
    unchecked_positions: 0,
    shortage_units: shortage,
    shortage_positions: shortage === 0 ? 0 : 1,
    surplus_units: surplus,
    surplus_positions: surplus === 0 ? 0 : 1,
  });
  await page.route(
    `**/api/v1/stocktakes?store_id=${store}&location_id=${place.id}`,
    async (route) => {
      await route.fulfill({
        json: {
          items: [
            {
              id: `${place.id.slice(0, -4)}0099`,
              location_id: place.id,
              location_name: place.name,
              store_id: store,
              started_by: "Наталя",
              started_at: new Date().toISOString(),
              finished_by: null,
              finished_at: null,
              sums: sums(0, 0),
            },
            ...finished.map((one) => ({
              id: one.id,
              location_id: place.id,
              location_name: place.name,
              store_id: one.keeper ?? store,
              started_by: one.by,
              started_at: new Date(one.at.getTime() - 3_600_000).toISOString(),
              finished_by: one.by,
              finished_at: one.at.toISOString(),
              sums: sums(one.shortage, one.surplus),
            })),
          ],
        },
      });
    },
  );
}

// The warehouses' reads still on their way to the server as a journey ends:
// waited out before its page closes — one closed under a read mid-answer
// never tears down («Tearing down "context"», CI of #249).
let reading: Promise<void>[] = [];

// Nothing waits but what a journey says: «Брак» empty, no list to approve,
// no warehouse awaiting its stock, no close and no stocktake to tell of, the
// backups in order. A journey's own stubs, set later, come first.
test.beforeEach(async ({ page }) => {
  reading = [];
  await page.route("**/api/v1/damaged-units?**", async (route) => {
    await route.fulfill({ json: { units: [] } });
  });
  await page.route("**/api/v1/stock-locations?**", async (route) => {
    const read = (async () => {
      const response = await route.fetch();
      const places = (await response.json()) as Record<string, unknown>[];
      // A journey's clock run on lets the read go before it is answered.
      await route
        .fulfill({
          response,
          json: places.map((place) => ({
            ...place,
            awaiting_first_stock: false,
          })),
        })
        .catch(() => undefined);
    })();
    reading.push(read);
    await read;
  });
  await page.route("**/api/v1/snapshots?**", async (route) => {
    await route.fulfill({ json: { items: [], has_more: false } });
  });
  await closes(page, []);
  await page.route("**/api/v1/stocktakes?**", async (route) => {
    await route.fulfill({ json: { items: [] } });
  });
  await backups(page);
});

test.afterEach(async () => {
  await Promise.allSettled(reading);
});

/** «Центр» and «Ринок», S04's day: «Центр»'s drawer open, «Ринок»'s
 * closed at 20:06 tonight. */
async function twoStores(page: Page): Promise<string> {
  const closed = new Date();
  closed.setHours(20, 6, 0, 0);
  await report(
    page,
    [
      [centre, "Центр", centreDay],
      [market, "Ринок", marketDay],
    ],
    totalDay,
  );
  await drawer(page, centre, null);
  await drawer(page, market, closed.toISOString());
  await debts(page, centre, "8400.00", 4);
  await debts(page, market, "2600.00", 2);
  await orders(page, centre, [2, 1, 2]);
  await orders(page, market, [1, 1, 0]);
  return closed.toLocaleTimeString("uk-UA", {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function tab(page: Page, name: string): Locator {
  return menu(page).getByRole("button", { name, exact: true });
}

function dayTag(page: Page): Locator {
  return page.getByRole("group", { name: "Сьогодні досі" });
}

function column(page: Page, name: string): Locator {
  return dayTag(page).getByRole("group", { name, exact: true });
}

interface MeStore {
  id: string;
  state: string;
  permissions: string[];
}

/** `/me` with the seed's network alone — «Центр», «Ринок» and the archived
 * «Старий»: the seed gives its owner «Каса», «Північний» and «Південний»
 * too, for other journeys, and the day-tag would show them. `edit` changes
 * a store where a journey needs it. */
async function me(
  page: Page,
  edit: (store: MeStore) => void = () => undefined,
): Promise<void> {
  const network = [centre, market, fixture.network_old_store_id];
  await page.route("**/api/v1/me", async (route) => {
    const response = await route.fetch();
    const body = (await response.json()) as { stores: MeStore[] };
    body.stores = body.stores.filter((store) => network.includes(store.id));
    body.stores.forEach(edit);
    await route.fulfill({ response, json: body });
  });
}

async function onToday(
  page: Page,
  url = owner(),
  edit?: (store: MeStore) => void,
): Promise<void> {
  await me(page, edit);
  await page.goto(url);
  await openStore(page, "Центр");
  await expect(
    page.getByRole("heading", { name: "Сьогодні", exact: true }),
  ).toBeVisible();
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

// --- the day-tag ------------------------------------------------------------

test("whoever reads the report opens on «Сьогодні»: the day of «Центр» and «Ринок», each figure the server's", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  const closedAt = await twoStores(page);
  await onToday(page);
  // The first tab, open; the day and the person under the title, «Змінити
  // магазин» at the line's right.
  const tabs = menu(page).getByRole("button");
  await expect(tabs.first()).toHaveText("Сьогодні");
  await expect(tabs.first()).toHaveAttribute("aria-current", "page");
  const weekday = weekdays[today.getDay()] ?? "";
  const month = months[today.getMonth()] ?? "";
  await expect(page.locator(".store-line > p")).toHaveText(
    `${weekday}, ${String(today.getDate())} ${month} · Власник`,
  );
  await expect(
    page
      .locator(".store-line")
      .getByRole("button", { name: "Змінити магазин" }),
  ).toBeVisible();
  const tag = dayTag(page);
  await expect(tag.locator(".day-stamp")).toHaveText(/^наживо · \d\d:\d\d$/);
  // The total and its words: `total` of the report, the stores together.
  await expect(tag.locator(".day-total")).toHaveText(
    "12 050,00 грнпродано · 6 шт. · повернули 1 шт.",
  );
  await expect(tag.locator(".day-money")).toHaveText(
    "Гроші 10 850,00 грн · поза касою: накладений платіж 1 200,00 грн",
  );
  // A column a store: its own sale, drawer and debts — never the network's.
  await expect(column(page, "Центр")).toHaveText(
    "Центр4 шт.6 950,00 грнКаса відкритаВинні 8 400,00 грн · 4 людини",
  );
  await expect(column(page, "Ринок")).toHaveText(
    `Ринок2 шт.5 100,00 грнКасу закрито о ${closedAt}Винні 2 600,00 грн · 2 людини`,
  );
  await expect(tag.getByText(/^Винні /)).toHaveCount(2);
  await expect(tag.locator(".day-columns > *")).toHaveCount(2);
  // The parcels: open orders of both stores, by their state.
  await expect(tag.locator(".day-online")).toHaveText(
    "Онлайн: відправити 3 · в дорозі 2 · на пошті 2",
  );
  // Whole over the menu under the search (frame task list, P2-2); nothing
  // on the screen says «⚠».
  const box = await tag.boundingBox();
  const bar = await menu(page).boundingBox();
  const find = await page
    .getByRole("searchbox", { name: "Модель, покупець або ТТН" })
    .boundingBox();
  expect(
    box &&
      bar &&
      find &&
      find.y + find.height <= box.y &&
      box.y + box.height <= bar.y,
  ).toBe(true);
  await expect(page.locator(".screen-header")).not.toContainText("⚠");
  await expect(page.locator("section.today")).not.toContainText("⚠");
});

test("at 390 × 741, light and dark, the day-tag of «Центр + Ринок» by spec §6.10: a store's units in its name's row, its sum alone on one line, the tag's padding 28 16 16, the same height in both themes (audit after stage 2, frame P0-2)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  // In the app's face, as it is meant to be seen: measured only once it is
  // drawn (review).
  await shippedFace(page);
  await twoStores(page);
  const heights: number[] = [];
  for (const scheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: scheme });
    await onToday(page);
    const tag = dayTag(page);
    await expect(tag.locator(".day-online")).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    expect(
      await page.evaluate(() =>
        document.fonts.check(
          '800 32px "Fira Sans Extra Condensed"',
          "6 950,00 грн",
        ),
      ),
    ).toBe(true);
    expect(await tag.evaluate((node) => getComputedStyle(node).padding)).toBe(
      "28px 16px 16px",
    );
    await expectHeardWhole(tag);
    // «продано · N шт.» — `body`, 16/23 at 400 (spec S04 №5; audit
    // 2026-11-15, frame P2-3).
    expect(
      await tag.locator(".day-total-words").evaluate((node) => {
        const style = getComputedStyle(node);
        return [style.fontSize, style.fontWeight, style.lineHeight];
      }),
    ).toEqual(["16px", "400", "23px"]);
    // Nothing of its own between its rows: the money's line on the words',
    // the parcels' 44 reaching 12 into the padding.
    expect(
      await tag
        .locator(".day-money")
        .evaluate((node) => getComputedStyle(node).margin),
    ).toBe("0px");
    expect(
      await tag
        .locator("button.day-online")
        .evaluate((node) => getComputedStyle(node).margin),
    ).toBe("0px 0px -12px");
    for (const [name, count] of [
      ["Центр", "4 шт."],
      ["Ринок", "2 шт."],
    ] as const) {
      const store = column(page, name);
      const head = store.locator(".day-store-head");
      await expect(head).toHaveText(`${name}${count}`);
      const label = await head.getByRole("heading").boundingBox();
      const units = await head.getByText(count, { exact: true }).boundingBox();
      // Beside the name, at the column's right.
      expect(
        label &&
          units &&
          units.x >= label.x + label.width &&
          Math.abs(units.y + units.height - (label.y + label.height)) <= 4,
      ).toBe(true);
      // In `meta`, pencil.
      expect(
        await head.getByText(count, { exact: true }).evaluate((node) => {
          const probe = document.createElement("span");
          probe.style.color = "var(--pencil)";
          document.body.append(probe);
          const pencil = getComputedStyle(probe).color;
          probe.remove();
          return getComputedStyle(node).color === pencil;
        }),
      ).toBe(true);
      // The sum alone under them, on one line; 32 in the display face
      // (audit 2026-11-13, frame P2-8).
      const sum = store.locator(".day-store-sum");
      await expectSumRole(sum.locator(".sum"), "money-l");
      await expect(store.locator(".day-store-sold")).toHaveText(
        name === "Центр" ? "6 950,00 грн" : "5 100,00 грн",
      );
      // One line: under one and a half of its size high, where two would
      // be twice its line.
      expect(
        await sum.evaluate(
          (node) =>
            node.getBoundingClientRect().height <
            1.5 * Number.parseFloat(getComputedStyle(node).fontSize),
        ),
      ).toBe(true);
      const sumBox = await sum.boundingBox();
      expect(sumBox && units && sumBox.y >= units.y + units.height - 1).toBe(
        true,
      );
    }
    // Whole over the menu.
    const box = await tag.boundingBox();
    const bar = await menu(page).boundingBox();
    expect(box && bar && box.y + box.height <= bar.y).toBe(true);
    heights.push(box?.height ?? 0);
    await page.screenshot({
      path: `test-results/today-day-tag-390-${scheme}.png`,
    });
  }
  expect(Math.abs((heights[0] ?? 0) - (heights[1] ?? 0))).toBeLessThan(0.5);
});

test("under 700 px the day-tag is one line naming both stores with their sums, broken between its parts only, and opens in place (audit after stage 2, frame P0-2)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await twoStores(page);
  await onToday(page);
  const line = page.getByRole("button", { name: /^Сьогодні досі/ });
  // Spec §6.10: the day's sum, then each store's — the report's own, never
  // added here.
  await expect(line).toHaveText(
    "Сьогодні досі · 12 050,00 грн · «Центр» 6 950,00 грн · «Ринок» 5 100,00 грн",
  );
  await expect(line.locator(".day-part")).toHaveText([
    "Сьогодні досі",
    "12 050,00 грн",
    "«Центр» 6 950,00 грн",
    "«Ринок» 5 100,00 грн",
  ]);
  // Too long for 360: it breaks between its parts, never inside one — each
  // part a line high, the last on a line under the first.
  const parts = line.locator(".day-part");
  for (const part of await parts.all())
    expect(
      await part.evaluate(
        (node) =>
          node.getBoundingClientRect().height <
          1.8 * Number.parseFloat(getComputedStyle(node).fontSize),
      ),
    ).toBe(true);
  const first = await parts.first().boundingBox();
  const last = await parts.last().boundingBox();
  expect(first && last && last.y > first.y + first.height / 2).toBe(true);
  expect(
    await line.evaluate((node) => node.scrollWidth <= node.clientWidth),
  ).toBe(true);
  // Gone once pressed, the whole tag in its place: no «expanded» to say,
  // as «+ ще N» (audit 2026-11-15, frame P2-3).
  await expect(line).not.toHaveAttribute("aria-expanded");
  await expect(dayTag(page)).toHaveCount(0);
  await line.click();
  await expect(dayTag(page).locator(".day-total")).toContainText(
    "12 050,00 грн",
  );
  await expect(column(page, "Центр")).toBeVisible();
  // Narrower than 390, a store's sum at 20: `money-m`, never the condensed
  // face below 22 (audit 2026-11-13, frame P2-8).
  for (const name of ["Центр", "Ринок"])
    await expectSumRole(
      column(page, name).locator(".day-store-sum .sum"),
      "money-m",
    );
  // The cursor where the line stood: on the tag's heading.
  await expect(
    dayTag(page).getByRole("heading", { name: "Сьогодні досі" }),
  ).toBeFocused();
});

test("under 700 px the folded line's sums are the report's own, never added on the phone; a store the report has no figures for leaves the line as before (audit after stage 2, frame P0-2; review)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await twoStores(page);
  // The report's day more than the two shown: its own sum stands.
  await report(
    page,
    [
      [centre, "Центр", centreDay],
      [market, "Ринок", marketDay],
    ],
    { ...totalDay, sold: "13050.00", units: 7 },
  );
  await onToday(page);
  const line = page.getByRole("button", { name: /^Сьогодні досі/ });
  await expect(line).toHaveText(
    "Сьогодні досі · 13 050,00 грн · «Центр» 6 950,00 грн · «Ринок» 5 100,00 грн",
  );
  // «Ринок» not in the report: the day's sum and its units, as before.
  await report(page, [[centre, "Центр", centreDay]], {
    ...totalDay,
    sold: "13050.00",
    units: 7,
  });
  // A launch link that differs only in its hash would not reload the app.
  await page.goto("about:blank");
  await onToday(page);
  await expect(line).toHaveText("Сьогодні досі · 13 050,00 грн · 7 шт.");
});

test("under 700 px an old day says so in its one line", async ({ page }) => {
  await page.clock.install();
  await page.setViewportSize({ width: 360, height: 640 });
  await twoStores(page);
  await onToday(page);
  const line = page.getByRole("button", { name: /^Сьогодні досі/ });
  // Live: the line alone.
  const said =
    "Сьогодні досі · 12 050,00 грн · «Центр» 6 950,00 грн · «Ринок» 5 100,00 грн";
  await expect(line).toHaveText(said);
  await page.clock.fastForward("06:00");
  await expect(line.locator(".day-stamp")).toHaveText(/^дані на \d\d:\d\d$/);
  await expect(line.locator(".day-stamp")).toHaveClass(/stale/);
  await expect(line).toContainText(said);
});

test("under 700 px nothing of the day read: its one line says «не вдалося прочитати», no stamp over it, one plate under it; «Спробувати ще раз» asks the day's reads again, and the line fills (audit 2026-11-13, frame P1-1)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await twoStores(page);
  let failing = true;
  const fail = async (route: Route): Promise<void> => {
    const url = new URL(route.request().url());
    // The day-tag's own reads alone: «Чекає на вас» reads orders too.
    if (
      !failing ||
      (url.pathname === "/api/v1/orders" &&
        url.searchParams.get("status") !== "open")
    ) {
      await route.fallback();
      return;
    }
    await route.fulfill({ status: 503, json: { code: "UNAVAILABLE" } });
  };
  await page.route("**/api/v1/reports/sales", fail);
  for (const store of [centre, market]) {
    await page.route(`**/api/v1/cash/drawer?store_id=${store}`, fail);
    await page.route(`**/api/v1/credits/summary?store_id=${store}`, fail);
    await page.route(`**/api/v1/orders?store_id=${store}&**`, fail);
  }
  await onToday(page);
  const line = page.getByRole("button", { name: /^Сьогодні досі/ });
  await expect(line).toHaveText("Сьогодні досі · не вдалося прочитати");
  // Nothing read at all: the plate says why, no stamp says it again.
  await expect(line.locator(".day-stamp")).toHaveCount(0);
  const plate = page.locator(".today > .read-failure");
  await expect(plate).toHaveText(/^Сервер не відповідає\.Спробувати ще раз$/);
  // One for the day; «Чекає на вас» reads the parcels by the same orders,
  // and its own place says so with its own plate.
  await expect(
    page.locator(".today").getByRole("button", { name: "Спробувати ще раз" }),
  ).toHaveCount(1);
  failing = false;
  await plate.getByRole("button", { name: "Спробувати ще раз" }).click();
  await expect(line).toHaveText(
    "Сьогодні досі · 12 050,00 грн · «Центр» 6 950,00 грн · «Ринок» 5 100,00 грн",
  );
  await expect(plate).toHaveCount(0);
});

test("the tag unfolded and nothing of the day read: «не вдалося прочитати» in every place — the total, each store's sum, drawer and debts, the orders' line —, no stamp over it, one plate; «Спробувати ще раз» asks them again, and they fill (audit 2026-11-13, frame P1-1)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  let failing = true;
  const fail = async (route: Route): Promise<void> => {
    const url = new URL(route.request().url());
    // The day-tag's own reads alone: «Чекає на вас» reads orders too.
    if (
      !failing ||
      (url.pathname === "/api/v1/orders" &&
        url.searchParams.get("status") !== "open")
    ) {
      await route.fallback();
      return;
    }
    await route.fulfill({ status: 503, json: { code: "UNAVAILABLE" } });
  };
  await page.route("**/api/v1/reports/sales", fail);
  for (const store of [centre, market]) {
    await page.route(`**/api/v1/cash/drawer?store_id=${store}`, fail);
    await page.route(`**/api/v1/credits/summary?store_id=${store}`, fail);
    await page.route(`**/api/v1/orders?store_id=${store}&**`, fail);
  }
  await onToday(page);
  const tag = dayTag(page);
  await expect(tag.locator(".day-total-unread")).toHaveText(
    "не вдалося прочитати",
  );
  for (const store of ["Центр", "Ринок"]) {
    const one = column(page, store);
    await expect(one.locator(".day-unread")).toHaveText("не вдалося прочитати");
    await expect(one.locator(".day-drawer")).toHaveText("не вдалося прочитати");
    await expect(one.locator(".day-owed")).toHaveText("не вдалося прочитати");
  }
  await expect(tag.locator(".day-online")).toHaveText("не вдалося прочитати");
  // Nothing grey left breathing, and nothing read: no stamp over the plate.
  await expect(tag.locator(".skeleton-line, .skeleton")).toHaveCount(0);
  await expect(tag.locator(".day-stamp")).toHaveCount(0);
  const plate = tag.getByRole("alert");
  await expect(plate).toHaveCount(1);
  await expect(plate.locator("p")).toHaveText("Сервер не відповідає.");
  failing = false;
  await plate.getByRole("button", { name: "Спробувати ще раз" }).click();
  await expect(tag.locator(".day-total")).toContainText("12 050,00 грн");
  await expect(tag.locator(".day-unread")).toHaveCount(0);
  await expect(tag.locator(".day-online")).toContainText("Онлайн:");
  await expect(tag.getByRole("alert")).toHaveCount(0);
  await expect(tag.locator(".day-stamp")).toHaveText(/^наживо · \d\d:\d\d$/);
});

test("a million in a store's day stays in its column, and the day's in the tag, whatever face draws them", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  const big: Day = { sold: "123456.00", units: 40 };
  const bigger: Day = { sold: "1234567.00", units: 300 };
  await report(
    page,
    [
      [centre, "Центр", big],
      [market, "Ринок", bigger],
    ],
    { sold: "1358023.00", units: 340 },
  );
  for (const store of [centre, market]) {
    await drawer(page, store, null);
    await debts(page, store, "0.00", 0);
    await orders(page, store, [0, 0, 0]);
  }
  await onToday(page);
  // Narrower than 390, a million keeps its 24 in the display face; the
  // other store's sum `money-m` (audit 2026-11-13, frame P2-8).
  await page.setViewportSize({ width: 360, height: 741 });
  const million = column(page, "Ринок").locator(".day-store-sum .sum");
  await expect(million).toHaveCSS("font-size", "24px");
  await expect(million).toHaveCSS("font-weight", "800");
  expect(
    await million.evaluate((node) => getComputedStyle(node).fontFamily),
  ).toContain("Fira Sans Extra Condensed");
  await expectSumRole(
    column(page, "Центр").locator(".day-store-sum .sum"),
    "money-m",
  );
  await page.setViewportSize({ width: 390, height: 741 });
  // The display face may come too late (`font-display: optional`), and the
  // device's is wider: the sums drawn in a wide one, Verdana here or DejaVu
  // Sans on CI's Linux.
  await page.addStyleTag({
    content: '.sum { font-family: Verdana, "DejaVu Sans", sans-serif; }',
  });
  await expect(column(page, "Ринок")).toContainText("1 234 567,00 грн");
  for (const width of [390, 360, 430]) {
    await page.setViewportSize({ width, height: 741 });
    const tag = await dayTag(page).boundingBox();
    const total = await dayTag(page)
      .locator(".day-total .t-money-hero strong")
      .boundingBox();
    expect(total && tag && total.x + total.width).toBeLessThanOrEqual(
      (tag?.x ?? 0) + (tag?.width ?? 0) + 0.5,
    );
    for (const name of ["Центр", "Ринок"]) {
      const store = await column(page, name).boundingBox();
      const sum = await column(page, name)
        .locator(".day-store-sum strong")
        .boundingBox();
      expect(sum && store && sum.x + sum.width).toBeLessThanOrEqual(
        (store?.x ?? 0) + (store?.width ?? 0) + 0.5,
      );
    }
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(width);
  }
});

test("one store: no columns, its drawer and debts in the tag", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  await report(page, [[centre, "Центр", centreDay]], null);
  await drawer(page, centre, null);
  await debts(page, centre, "0.00", 0);
  await orders(page, centre, [0, 0, 0]);
  await onToday(
    page,
    launch(fixture.network_centre_manager_telegram_user_id, "Марко"),
  );
  const tag = dayTag(page);
  await expect(tag.locator(".day-total")).toHaveText(
    "6 950,00 грнпродано · 4 шт.",
  );
  await expect(tag.locator(".day-columns, .day-rows")).toHaveCount(0);
  await expect(tag.locator(".day-drawer")).toHaveText("Каса відкрита");
  // Nobody owes it anything: said, in pencil, without the debt's arrow.
  await expect(tag.locator(".day-owed")).toHaveText("Ніхто не винен");
  await expect(tag.locator(".day-owed")).not.toHaveClass(/owes/);
  // No open order: no parcels' line.
  await expect(tag.locator(".day-online")).toHaveCount(0);
  // Under 700 px, one store's line as before: its sum and its units
  // (audit after stage 2, frame P0-2).
  await page.setViewportSize({ width: 360, height: 640 });
  await expect(page.getByRole("button", { name: /^Сьогодні досі/ })).toHaveText(
    "Сьогодні досі · 6 950,00 грн · 4 шт.",
  );
});

test("three stores: a row each, each with its own debts", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 741 });
  const old = fixture.network_old_store_id;
  await report(
    page,
    [
      [centre, "Центр", centreDay],
      [market, "Ринок", marketDay],
      [old, "Старий", { sold: "0.00", units: 0 }],
    ],
    totalDay,
  );
  for (const [store, owed, people] of [
    [centre, "8400.00", 4],
    [market, "2600.00", 2],
    [old, "500.00", 1],
  ] as const) {
    await drawer(page, store, null);
    await debts(page, store, owed, people);
    await orders(page, store, [0, 0, 0]);
  }
  // «Старий» trading again, for this journey alone.
  await onToday(page, owner(), (store) => {
    if (store.id === old) store.state = "ACTIVE";
  });
  const tag = dayTag(page);
  await expect(tag.locator(".day-rows > *")).toHaveCount(3);
  await expect(column(page, "Старий")).toHaveText(
    "Старий0 шт.0,00 грнКаса відкритаВинні 500,00 грн · 1 людина",
  );
  await expect(tag.getByText(/^Винні /)).toHaveCount(3);
  // A row's sum at 20: `money-m` (audit 2026-11-13, frame P2-8).
  for (const sum of await tag.locator(".day-rows .day-store-sum .sum").all())
    await expectSumRole(sum, "money-m");
  await expect(tag.locator(".day-rows .day-store-sum .sum")).toHaveCount(3);
  // Under 700 px, three stores' line as before: the day's sum and units
  // (audit after stage 2, frame P0-2).
  await page.setViewportSize({ width: 360, height: 640 });
  await expect(page.getByRole("button", { name: /^Сьогодні досі/ })).toHaveText(
    "Сьогодні досі · 12 050,00 грн · 6 шт.",
  );
});

test("one store trading beside one that does not: its lines named, in a row", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  await report(
    page,
    [
      [centre, "Центр", centreDay],
      [market, "Ринок", marketDay],
    ],
    totalDay,
  );
  await drawer(page, centre, null);
  await debts(page, centre, "8400.00", 4);
  await orders(page, centre, [0, 0, 0]);
  // «Ринок» blocked, for this journey alone: the total holds its day, so
  // the drawer and debts under it are said to be «Центр»'s.
  await onToday(page, owner(), (store) => {
    if (store.id === market) store.state = "BLOCKED";
  });
  const tag = dayTag(page);
  await expect(tag.locator(".day-rows > *")).toHaveCount(1);
  await expect(column(page, "Центр")).toHaveText(
    "Центр4 шт.6 950,00 грнКаса відкритаВинні 8 400,00 грн · 4 людини",
  );
  await expect(column(page, "Ринок")).toHaveCount(0);
});

test("a store that does not trade has no column; one without the debts' right, no debts; one without its stock's, no warehouses read", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  await report(
    page,
    [
      [centre, "Центр", centreDay],
      [market, "Ринок", marketDay],
      [fixture.network_old_store_id, "Старий", { sold: "0.00", units: 0 }],
    ],
    totalDay,
  );
  const urls = asked(page);
  await drawer(page, centre, null);
  await drawer(page, market, null);
  await debts(page, centre, "8400.00", 4);
  await orders(page, centre, [0, 0, 0]);
  await orders(page, market, [0, 0, 0]);
  await onToday(page, owner(), (store) => {
    if (store.id === market)
      store.permissions = store.permissions.filter(
        (right) => right !== "sale:credit" && right !== "inventory:view",
      );
  });
  const tag = dayTag(page);
  // «Старий» is archived: the report reads it, the tag does not show it.
  await expect(tag.locator(".day-columns > *")).toHaveCount(2);
  await expect(column(page, "Старий")).toHaveCount(0);
  await expect(column(page, "Ринок")).toHaveText(
    "Ринок2 шт.5 100,00 грнКаса відкрита",
  );
  await expect(column(page, "Центр")).toContainText("Винні 8 400,00 грн");
  // «Ринок»'s debts are never asked for; nothing of «Старий»'s is.
  await page.waitForTimeout(500);
  expect(dayReads(urls)).toEqual({
    report: 1,
    drawers: 2,
    debts: 1,
    orders: 2,
    damaged: 2,
    lists: 2,
    backups: 1,
    closes: 1,
    stocktakes: 1,
  });
  // «Ринок»'s warehouses are not this person's to read.
  expect(
    urls.filter((url) => url.startsWith("/api/v1/stock-locations?")),
  ).toEqual([`/api/v1/stock-locations?store_id=${centre}`]);
});

test("a seller has no «Сьогодні»: the till opens first", async ({ page }) => {
  await page.goto(
    launch(fixture.network_centre_cashier_telegram_user_id, "Ліда"),
  );
  await expect(menu(page).getByRole("button").first()).toHaveText("Продаж");
  await expect(
    menu(page).getByRole("button", { name: "Сьогодні" }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Продаж", exact: true }),
  ).toBeVisible();
});

test("the parcels' line opens «Замовлення», with «+» when a store holds more than its hundred", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  await page.unroute(`**/api/v1/orders?store_id=${market}&**`);
  await orders(page, market, [1, 0, 0], true);
  const urls = asked(page);
  const settled = answered(page);
  await onToday(page);
  const line = dayTag(page).getByRole("button", { name: /^Онлайн:/ });
  await expect(line).toHaveText(
    "Онлайн: відправити 3+ · в дорозі 1+ · на пошті 2+",
  );
  await line.click();
  await expect(
    page.getByRole("heading", { name: "Замовлення", exact: true }),
  ).toBeVisible();
  // Ended once every read asked is answered: «Замовлення»'s own, asked as
  // it opens, may still be on their routes as the page lets go of them,
  // which holds the teardown (CI, #177; as #176).
  await expect.poll(() => unanswered(urls, settled)).toEqual([]);
});

// --- what waits -------------------------------------------------------------

function waiting(page: Page): Locator {
  return page.getByRole("region", { name: /^Чекає на вас/ });
}

function tags(page: Page): Locator {
  return waiting(page).locator(".today-tag");
}

/** The backups failed last night, and the disk is filling now. */
async function failedBackups(page: Page): Promise<void> {
  await backups(page, (body) => {
    const bad = night(false);
    body.state = "FAILED";
    body.latest = bad;
    body.nights = [bad];
    body.server = {
      looked_at: new Date().toISOString(),
      open: [
        {
          kind: "DISK_LOW",
          reason: "Вільно 3 %",
          started_at: new Date().toISOString(),
          told_at: null,
        },
      ],
      recent: [],
    };
  });
}

test("what waits: a tag a kind and a store, in the frame's order, each from its read, the badge its count", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  await failedBackups(page);
  await parcels(page, centre, [
    [["Лоран шоколад", "M", 1]],
    [
      ["Кокон графіт", "S", 2],
      ["Мишка чорний", "L", 1],
    ],
    [["Лагуна персик", "XL", 1]],
  ]);
  await parcels(page, market, [[["Мишка чорний", "S", 1]]]);
  await damaged(page, centre, [
    ["Кокон графіт", "M"],
    ["Лагуна персик", "L"],
    ["Марсель молочний", null],
  ]);
  await lists(page, centre, [412]);
  await lists(page, market, [12, 30]);
  await onToday(page);
  await expect(
    page.getByRole("heading", { name: "Чекає на вас · 6", exact: true }),
  ).toBeVisible();
  // The backups first, the network's; then each kind, «Центр», open, first.
  await expect(tags(page).locator("h3")).toHaveText([
    "Остання нічна копія не вдалася",
    "Відправити 3 посилки",
    "Відправити 1 посилку",
    "У «Браку» «Центр» 3 речі очікують перевірки",
    "Затвердьте початкові залишки",
    "Затвердьте початкові залишки",
  ]);
  await expect(tags(page).locator(".today-tag-meta")).toHaveText([
    "Закінчується місце на диску",
    // Its goods oldest first, three of them and how many more.
    "Центр · Лоран шоколад M · Кокон графіт S × 2 · Мишка чорний L · + ще 1",
    "Ринок · Мишка чорний S",
    // Two of the three, oldest first; the one looked at waits on nobody.
    "Кокон графіт M · Лагуна персик L",
    // A list kept by another store is not this one's to approve.
    "Центр · 412 рядків",
    "Ринок · 2 списки",
  ]);
  // A verb where it is done from here: «Ринок»'s are done there.
  await expect(tags(page).locator(".today-verb")).toHaveText([
    "Переглянути",
    "Зібрати й відправити",
    "Оглянути",
    "Переглянути й затвердити",
  ]);
  await expect(tags(page).nth(2).getByRole("button")).toHaveCount(0);
  await expect(tags(page).nth(5).getByRole("button")).toHaveCount(0);
  // The badge counts them: drawn on the glyph, said as the tab's
  // description, the tab's name its own.
  await expect(tab(page, "Сьогодні")).toHaveAccessibleDescription(
    "Чекає на вас: 6",
  );
  await expect(tab(page, "Сьогодні").locator(".tab-pill")).toHaveAttribute(
    "data-badge",
    "6",
  );
  // Something is wrong: no line saying the copies are in order, and no
  // «⚠» anywhere — the menu's «Ще» has a dot (P1-5).
  await expect(page.locator(".today-backups")).toHaveCount(0);
  await expect(waiting(page)).not.toContainText("⚠");
  await expect(
    page.getByRole("navigation", { name: "Розділи" }),
  ).not.toContainText("⚠");
  await expect(
    page
      .getByRole("navigation", { name: "Розділи" })
      .getByRole("button", { name: "Ще — є що перевірити" }),
  ).toBeVisible();
});

test("opened at «Ринок»: its tags first of their kind, with the verbs; «Центр»'s say what waits there; trouble on the server with the copies in order", async ({
  page,
}) => {
  await twoStores(page);
  await backups(page, (body) => {
    body.server = {
      looked_at: new Date().toISOString(),
      open: [
        {
          kind: "NOT_ANSWERING",
          reason: "Не відповідає 3 хв",
          started_at: new Date().toISOString(),
          told_at: null,
        },
      ],
      recent: [],
    };
  });
  await parcels(page, centre, [[["Лоран шоколад", "M", 1]]]);
  await parcels(page, market, [[["Мишка чорний", "S", 1]]]);
  await me(page);
  await page.goto(owner());
  await openStore(page, "Ринок");
  await expect(
    page.getByRole("heading", { name: "Сьогодні", exact: true }),
  ).toBeVisible();
  await expect(tags(page).locator("h3")).toHaveText([
    "Проблема на сервері",
    "Відправити 1 посилку",
    "Відправити 1 посилку",
  ]);
  await expect(tags(page).locator(".today-tag-meta")).toHaveText([
    "Сервер не відповідає",
    "Ринок · Мишка чорний S",
    "Центр · Лоран шоколад M",
  ]);
  await expect(tags(page).locator(".today-verb")).toHaveText([
    "Переглянути",
    "Зібрати й відправити",
  ]);
  await expect(page.locator(".today-backups")).toHaveCount(0);
});

test("each verb opens its section, and its «←» comes back to «Сьогодні»", async ({
  page,
}) => {
  await twoStores(page);
  await failedBackups(page);
  await parcels(page, centre, [[["Лоран шоколад", "M", 1]]]);
  await damaged(page, centre, [["Кокон графіт", "M"]]);
  await lists(page, centre, [5]);
  await onToday(page);
  // The lists' tag bears «Товар і каталог»'s mark, never the paper mode's
  // (stage 2, goods task list, P2-3).
  const listsMark = await tags(page)
    .filter({ hasText: "Переглянути й затвердити" })
    .locator(".today-tag-title svg.icon")
    .innerHTML();
  await menu(page).getByRole("button", { name: /^Ще/ }).click();
  const goods = page
    .getByRole("navigation", { name: "Ще" })
    .getByRole("button", { name: /^Товар і каталог/ });
  expect(await goods.locator("svg.icon:not(.sale-open)").innerHTML()).toBe(
    listsMark,
  );
  await expect(
    page
      .getByRole("navigation", { name: "Ще" })
      .getByRole("switch", { name: /^Вношу продаж з паперу/ })
      .locator("svg.icon"),
  ).not.toHaveJSProperty("innerHTML", listsMark);
  await tab(page, "Сьогодні").click();
  const back = page.getByRole("button", { name: "Назад до «Сьогодні»" });
  for (const [verb, heading] of [
    ["Переглянути", "Резервні копії"],
    ["Оглянути", "Брак"],
  ] as const) {
    await waiting(page).getByRole("button", { name: verb, exact: true }).click();
    await expect(
      page.getByRole("heading", { name: heading, exact: true }),
    ).toBeVisible();
    // The cursor on «Сьогодні», never lost with the verb, as a row of «Ще»
    // leaves it on «Ще».
    await expect(tab(page, "Сьогодні")).toBeFocused();
    await expect(back).toHaveText("← Сьогодні");
    await back.click();
    await expect(
      page.getByRole("heading", { name: "Сьогодні", exact: true }),
    ).toBeVisible();
    await expect(tab(page, "Сьогодні")).toBeFocused();
  }
  // The one list waiting for approval: the verb opens it, not the lists
  // (stage 2, goods task list, P0-6). A step back are the lists, and from
  // them «← Сьогодні». Read slowly, the list's big tag over its lines in
  // grey, never the lists' tags (goods task list after stage 2, P2-2;
  // review).
  const listRead = await holdReads(page, "snapshots");
  await waiting(page)
    .getByRole("button", { name: "Переглянути й затвердити", exact: true })
    .click();
  const awaited = page.locator(".openings .placeholder");
  await expect(awaited.locator(".opening-hero")).toHaveCount(1);
  await expect(awaited.locator(".tags.opening-lines > .today-tag")).toHaveCount(
    3,
  );
  await expect(awaited.locator(".tags.opening-lists")).toHaveCount(0);
  await expect(
    page.getByRole("status").filter({ hasText: "Завантажуємо список…" }),
  ).toHaveClass(/visually-hidden/);
  listRead();
  await expect(
    page.getByRole("heading", { name: "Зошит", exact: true }),
  ).toBeVisible();
  // «← Початкові залишки» over the title (goods task list after stage 2,
  // P0-1).
  await page
    .getByRole("button", { name: "Назад до «Початкові залишки»" })
    .click();
  await expect(
    page.getByRole("heading", { name: "Початкові залишки", exact: true }),
  ).toBeVisible();
  await expect(back).toHaveText("← Сьогодні");
  await back.click();
  await expect(
    page.getByRole("heading", { name: "Сьогодні", exact: true }),
  ).toBeVisible();
  // Opened again from «Ще», the lists: the tag's list is the tag's only.
  await section(page, "Початкові залишки");
  await expect(
    page.getByRole("heading", { name: "Початкові залишки", exact: true }),
  ).toBeVisible();
  await tab(page, "Сьогодні").click();
  // Left by the menu, the section a tag opened is opened afresh from «Ще»:
  // «← Ще», as before.
  await waiting(page).getByRole("button", { name: "Оглянути" }).click();
  await expect(back).toBeVisible();
  // «Чекають», what the tag counts (stage 2, goods task list, P0-4); its
  // order, the oldest on top, is «Брак»'s own journey's.
  await expect(
    page
      .getByRole("group", { name: "Які речі" })
      .getByRole("button", { name: "Чекають 1", exact: true }),
  ).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator(".damaged-unit .order-tag-title")).toHaveText([
    "Кокон графіт · M",
  ]);
  await tab(page, "Продаж").click();
  await section(page, "Брак");
  await expect(
    page.getByRole("button", { name: "Назад до «Ще»" }),
  ).toHaveText("← Ще");
  await tab(page, "Сьогодні").click();
  await waiting(page)
    .getByRole("button", { name: "Зібрати й відправити", exact: true })
    .click();
  await expect(tab(page, "Замовлення")).toHaveAttribute("aria-current", "page");
  await expect(tab(page, "Замовлення")).toBeFocused();
});

test("at 360 × 640, «Сьогодні» scrolled to its foot, a tag's verb opens its screen at the top, its heading whole in view; «←» brings «Сьогодні» back at its top (audit after stage 2, frame P1-3)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await twoStores(page);
  await failedBackups(page);
  for (const store of [centre, market]) {
    await parcels(page, store, [[["Лоран шоколад", "M", 1]]]);
    await damaged(page, store, [["Кокон графіт", "M"]]);
  }
  await lists(page, centre, [5]);
  await onToday(page);
  const top = (): Promise<number> => page.evaluate(() => window.scrollY);
  const back = page.getByRole("button", { name: "Назад до «Сьогодні»" });
  for (const [verb, heading] of [
    ["Оглянути", "Брак"],
    ["Переглянути", "Резервні копії"],
  ] as const) {
    await expect(
      waiting(page).getByRole("button", { name: verb, exact: true }),
    ).toBeVisible();
    await page.evaluate(() => {
      window.scrollTo(0, document.documentElement.scrollHeight);
    });
    expect(await top()).toBeGreaterThan(0);
    await waiting(page)
      .getByRole("button", { name: verb, exact: true })
      .click();
    await expect(
      page.getByRole("heading", { level: 1, name: heading, exact: true }),
    ).toBeInViewport({ ratio: 1 });
    expect(await top()).toBe(0);
    await back.click();
    await expect(
      page.getByRole("heading", { name: "Сьогодні", exact: true }),
    ).toBeInViewport({ ratio: 1 });
    expect(await top()).toBe(0);
  }
});

test("a list ready to approve is three taps from «Сьогодні», with no scrolling: the tag's verb, «Затвердити · 5 шт.», «Так, затвердити» (stage 2, goods task list, P0-6)", async ({
  page,
}) => {
  await twoStores(page);
  // Nothing else waits: the lists' tag is the first.
  await orders(page, centre, [0, 0, 0]);
  await orders(page, market, [0, 0, 0]);
  await lists(page, centre, [5]);
  const sent: unknown[] = [];
  await page.route("**/api/v1/snapshots/*/approve?**", async (route) => {
    sent.push(route.request().postDataJSON());
    await route.fulfill({ json: {} });
  });
  const urls = asked(page);
  const settled = answered(page);
  const places = (): number =>
    urls.filter((url) => url.startsWith("/api/v1/stock-locations")).length;
  await onToday(page);
  const verb = waiting(page).getByRole("button", {
    name: "Переглянути й затвердити",
    exact: true,
  });
  await expect(verb).toBeInViewport();
  await verb.click();
  const main = page.getByRole("button", { name: "Затвердити · 5 шт." });
  await expect(main).toBeInViewport();
  await main.click();
  const sheet = page.getByRole("dialog", { name: "Затвердити «Зошит»?" });
  await expect(sheet).toHaveAttribute("data-ready", "");
  await expect(sheet.locator(".opening-units")).toHaveText("5 шт.");
  await expect(sheet).toContainText("Скасувати це потім не можна.");
  const yes = sheet.getByRole("button", { name: "Так, затвердити" });
  await expect(yes).toBeInViewport();
  const before = places();
  await yes.click();
  await expect.poll(() => sent).toEqual([{ expected_review_revision: 1 }]);
  await expect(sheet).toHaveCount(0);
  // Ended once every read asked is answered: approved, the warehouses are
  // read again through a route that asks the real server, and one still on
  // its way as the page lets go of its routes holds the teardown (CI, #181;
  // as #176, #177).
  await expect.poll(places).toBeGreaterThan(before);
  await expect.poll(() => unanswered(urls, settled)).toEqual([]);
});

test("a list ready to approve past the lists' first page opens from «Сьогодні» all the same: the lists read on to it, its big tag's place meanwhile (audit 2026-11-20, goods Н2)", async ({
  page,
}) => {
  await twoStores(page);
  await orders(page, centre, [0, 0, 0]);
  await orders(page, market, [0, 0, 0]);
  await lists(page, centre, [5], [], true);
  const urls = asked(page);
  const settled = answered(page);
  const pages = (): string[] =>
    urls.filter((url) =>
      url.startsWith(`/api/v1/snapshots?store_id=${centre}&limit=100&offset=`),
    );
  await onToday(page);
  await waiting(page)
    .getByRole("button", { name: "Переглянути й затвердити", exact: true })
    .click();
  await expect(
    page.getByRole("button", { name: "Затвердити · 5 шт." }),
  ).toBeVisible();
  expect(pages()).toEqual([
    `/api/v1/snapshots?store_id=${centre}&limit=100&offset=0`,
    `/api/v1/snapshots?store_id=${centre}&limit=100&offset=100`,
  ]);
  await expect.poll(() => unanswered(urls, settled)).toEqual([]);
});

test("the lists past their first page: «Показати ще» under the tags brings the next, the cursor on its first «Відкрити»; a page that could not be read, its retry alone where «Показати ще» stood (audit 2026-11-20, goods Н2)", async ({
  page,
}) => {
  await twoStores(page);
  await orders(page, centre, [0, 0, 0]);
  await orders(page, market, [0, 0, 0]);
  await lists(page, centre, [5, 7], [], true);
  let refuse = true;
  await page.route(
    `**/api/v1/snapshots?store_id=${centre}&**`,
    async (route, request) => {
      if (refuse && new URL(request.url()).searchParams.get("offset") === "100") {
        refuse = false;
        await route.fulfill({
          status: 500,
          json: { code: "INTERNAL_ERROR", message: "Internal error" },
        });
        return;
      }
      await route.fallback();
    },
  );
  const urls = asked(page);
  const settled = answered(page);
  await onToday(page);
  await waiting(page)
    .getByRole("button", { name: "Переглянути й затвердити", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Початкові залишки", exact: true }),
  ).toBeVisible();
  const tags = page.getByRole("article", { name: "Список Зошит" });
  await expect(tags).toHaveCount(2);
  const more = page.getByRole("button", { name: "Показати ще" });
  // One word and one look under every list (audit 2026-11-20, frame P2-1).
  await expectListMore(more, page.locator(".opening-lists"));
  await more.click();
  const plate = page.locator(".openings .notice.read-failure");
  await expect(plate).toHaveCount(1);
  await expect(more).toHaveCount(0);
  await expect(tags).toHaveCount(2);
  await plate.getByRole("button", { name: "Спробувати ще раз" }).click();
  await expect(tags).toHaveCount(4);
  await expect(plate).toHaveCount(0);
  await expect(more).toHaveCount(0);
  await expect(
    tags.nth(2).getByRole("button", { name: "Відкрити" }),
  ).toBeFocused();
  await expect.poll(() => unanswered(urls, settled)).toEqual([]);
});

test("two lists ready to approve: the tag's verb opens the lists (stage 2, goods task list, P0-6)", async ({
  page,
}) => {
  await twoStores(page);
  await orders(page, centre, [0, 0, 0]);
  await orders(page, market, [0, 0, 0]);
  await lists(page, centre, [5, 7]);
  await onToday(page);
  await waiting(page)
    .getByRole("button", { name: "Переглянути й затвердити", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Початкові залишки", exact: true }),
  ).toBeVisible();
  // The lists read — the two ready, the one approved and another store's —
  // not the first opened.
  await expect(page.getByRole("article", { name: "Список Зошит" })).toHaveCount(
    4,
  );
  await expect(page.locator(".opening-hero-in")).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: "Назад до «Сьогодні»" }),
  ).toHaveText("← Сьогодні");
});

test("a tag goes by itself once its work is done, at the next read, and the badge with it", async ({
  page,
}) => {
  await page.clock.install();
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 0, 0]);
  let units: [string, string | null][] = [["Кокон графіт", "M"]];
  await page.route(
    `**/api/v1/damaged-units?store_id=${centre}`,
    async (route) => {
      await route.fulfill({
        json: {
          units: units.map(([display_name, size], at) => ({
            id: `00000000-0000-4000-8000-6${String(at).padStart(11, "0")}`,
            display_name,
            size,
            status: "AWAITING",
            returned_at: new Date().toISOString(),
            status_by: null,
            status_at: null,
            sold_from_location_id: "00000000-0000-4000-8000-500000000000",
            sold_from_location_name: "Основний",
            back_to_sold_from: true,
            note: null,
          })),
        },
      });
    },
  );
  await onToday(page);
  await expect(tags(page)).toHaveText([/У «Браку» «Центр» 1 річ очікує/]);
  await expect(tab(page, "Сьогодні")).toHaveAccessibleDescription(
    "Чекає на вас: 1",
  );
  // Inspected meanwhile: a minute on, back on the tab, it is read again.
  units = [];
  await tab(page, "Продаж").click();
  await page.clock.fastForward("01:01");
  await tab(page, "Сьогодні").click();
  await expect(
    page.getByRole("heading", { name: "Вас нічого не чекає.", exact: true }),
  ).toBeVisible();
  await expect(tags(page)).toHaveCount(0);
  await expect(tab(page, "Сьогодні")).toHaveAccessibleDescription("");
  await expect(
    tab(page, "Сьогодні").locator(".tab-pill"),
  ).not.toHaveAttribute("data-badge");
});

test("past seven, «+ ще N»: tapped, the rest, the cursor on the first of them; the badge «9+» past nine", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  const old = fixture.network_old_store_id;
  await report(
    page,
    [
      [centre, "Центр", centreDay],
      [market, "Ринок", marketDay],
      [old, "Старий", { sold: "0.00", units: 0 }],
    ],
    totalDay,
  );
  for (const store of [centre, market, old]) {
    await drawer(page, store, null);
    await debts(page, store, "0.00", 0);
    await parcels(page, store, [[["Лоран шоколад", "M", 1]]]);
    await damaged(page, store, [["Кокон графіт", "M"]]);
    await lists(page, store, [3]);
  }
  await failedBackups(page);
  await onToday(page, owner(), (store) => {
    if (store.id === old) store.state = "ACTIVE";
  });
  await expect(
    page.getByRole("heading", { name: "Чекає на вас · 10", exact: true }),
  ).toBeVisible();
  await expect(tags(page)).toHaveCount(7);
  await expect(tab(page, "Сьогодні").locator(".tab-pill")).toHaveAttribute(
    "data-badge",
    "9+",
  );
  await expect(tab(page, "Сьогодні")).toHaveAccessibleDescription(
    "Чекає на вас: 10",
  );
  // As every list's (audit 2026-11-18, frame P2-4).
  await expectListMore(
    waiting(page).getByRole("button", { name: "+ ще 3" }),
    waiting(page).locator("ul").first(),
  );
  await waiting(page).getByRole("button", { name: "+ ще 3" }).click();
  await expect(tags(page)).toHaveCount(10);
  await expect(waiting(page).getByRole("button", { name: /^\+ ще/ })).toHaveCount(
    0,
  );
  // The first that was folded: «Центр»'s list, the lists last of all.
  await expect(tags(page).nth(7)).toBeFocused();
  await expect(tags(page).nth(7).locator("h3")).toHaveText(
    "Затвердьте початкові залишки",
  );
  await expect(tags(page).nth(7).locator(".today-tag-meta")).toHaveText(
    "Центр · 3 рядки",
  );
});

test("nothing waiting: «Вас нічого не чекає.», no count, and the copies in order under it", async ({
  page,
}) => {
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 0, 0]);
  await onToday(page);
  await expect(
    page.getByRole("heading", { name: "Вас нічого не чекає.", exact: true }),
  ).toBeVisible();
  await expect(page.getByText(/^Чекає на вас/)).toHaveCount(0);
  await expect(page.locator(".today-backups")).toHaveText(
    "Копії в порядку · сьогодні о 03:15",
  );
  await expect(
    tab(page, "Сьогодні").locator(".tab-pill"),
  ).not.toHaveAttribute("data-badge");
});

test("a read that fails holds its tag's place with the plate: nothing is said to be done, and the rest stands; «Спробувати ще раз» asks it alone again (audit 2026-11-13, frame P1-1)", async ({
  page,
}) => {
  // Tall enough for the tag unfolded, on any phone.
  await page.setViewportSize({ width: 412, height: 839 });
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 0, 0]);
  let failing = true;
  await page.route(
    `**/api/v1/damaged-units?store_id=${market}`,
    async (route) => {
      if (failing) {
        await route.fulfill({ status: 500, json: { code: "INTERNAL" } });
        return;
      }
      await route.fulfill({ json: { units: [] } });
    },
  );
  const urls = asked(page);
  await onToday(page);
  // The plate in the grey tag's place, the grey gone.
  const place = waiting(page).locator(".today-tag-failed");
  await expect(place.getByRole("alert")).toBeVisible();
  await expect(waiting(page).locator(".today-tag-wait")).toHaveCount(0);
  await expect(waiting(page).locator(".skeleton-line")).toHaveCount(0);
  await expect(tags(page)).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Вас нічого не чекає.", exact: true }),
  ).toHaveCount(0);
  // The day-tag and the copies' line stand.
  await expect(dayTag(page).locator(".day-total")).toContainText(
    "12 050,00 грн",
  );
  await expect(page.locator(".today-backups")).toBeVisible();
  await expect(dayTag(page).getByRole("alert")).toHaveCount(0);
  const before = urls.length;
  failing = false;
  await place.getByRole("button", { name: "Спробувати ще раз" }).click();
  await expect(
    page.getByRole("heading", { name: "Вас нічого не чекає.", exact: true }),
  ).toBeVisible();
  await expect(place).toHaveCount(0);
  expect(urls.slice(before)).toEqual([
    `/api/v1/damaged-units?store_id=${market}`,
  ]);
});

test("a read that fails again: what waits says how old it is by its heading, its tags as they were", async ({
  page,
}) => {
  await page.clock.install();
  await twoStores(page);
  await parcels(page, centre, [[["Лоран шоколад", "M", 1]]]);
  await orders(page, market, [0, 0, 0]);
  const urls = asked(page);
  const settled = answered(page);
  await onToday(page);
  await expect(tags(page)).toHaveText([/^Відправити 1 посилку/]);
  const stamp = page.locator(".today-waiting-head .day-stamp");
  await expect(stamp).toHaveCount(0);
  // The parcels' read fails a minute on: the tag stays as it was, and the
  // block says how old.
  await page.route(`**/api/v1/orders?store_id=${centre}&**`, async (route) => {
    const url = route.request().url();
    if (!url.includes("status=open") || url.includes("offset=")) {
      await route.fallback();
      return;
    }
    await route.fulfill({ status: 500, json: { code: "INTERNAL" } });
  });
  await tab(page, "Продаж").click();
  await page.clock.fastForward("01:01");
  await tab(page, "Сьогодні").click();
  await expect(stamp).toHaveText(/^дані на \d\d:\d\d$/);
  await expect(tags(page)).toHaveText([/^Відправити 1 посилку/]);
  // Ended once every read asked is answered: «Продаж»'s, asked as the clock
  // runs on, may still be on their routes as the page lets go of them,
  // which holds the teardown (batch 9's full run; as #176, #177).
  await expect.poll(() => unanswered(urls, settled)).toEqual([]);
});

test("«Вас нічого не чекає.» from a read that has failed since says how old", async ({
  page,
}) => {
  await page.clock.install();
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 0, 0]);
  const urls = asked(page);
  const settled = answered(page);
  await onToday(page);
  const empty = page.locator(".today-empty");
  await expect(empty).toContainText("Вас нічого не чекає.");
  // The shared empty place, as «Накладні»'s (audit after stage 2, frame
  // P2-1).
  await expectEmpty(empty, "Вас нічого не чекає.");
  await expect(empty.locator(".day-stamp")).toHaveCount(0);
  await page.route(
    `**/api/v1/damaged-units?store_id=${market}`,
    async (route) => {
      await route.fulfill({ status: 500, json: { code: "INTERNAL" } });
    },
  );
  await tab(page, "Продаж").click();
  await page.clock.fastForward("01:01");
  await tab(page, "Сьогодні").click();
  await expect(empty.locator(".day-stamp")).toHaveText(
    /^дані на \d\d:\d\d$/,
  );
  // Ended once every read asked is answered: «Продаж»'s, asked as the clock
  // runs on, may still be on their routes as the page lets go of them,
  // which holds the teardown (batch 9's full run; as #176, #177).
  await expect.poll(() => unanswered(urls, settled)).toEqual([]);
});

test("a manager of one store: no backups, a list ready to approve the owner's, «Брак» and the parcels by their rights (stage 2, admin task list, P0-1)", async ({
  page,
}) => {
  await report(page, [[centre, "Центр", centreDay]], null);
  await drawer(page, centre, null);
  await debts(page, centre, "0.00", 0);
  await parcels(page, centre, [[["Лоран шоколад", "M", 1]]]);
  await damaged(page, centre, [["Кокон графіт", "M"]]);
  await lists(page, centre, [5]);
  const urls = asked(page);
  await onToday(
    page,
    launch(fixture.network_centre_manager_telegram_user_id, "Марко"),
  );
  // One store: its tags unnamed.
  await expect(tags(page).locator("h3")).toHaveText([
    "Відправити 1 посилку",
    "У «Браку» «Центр» 1 річ очікує перевірки",
  ]);
  await expect(tags(page).first().locator(".today-tag-meta")).toHaveText(
    "Лоран шоколад M",
  );
  await expect(page.locator(".today-backups")).toHaveCount(0);
  // The lists read, to tell one still to finish: this one is ready, and
  // waits on whoever approves (В-А1 (а)).
  expect(urls.filter((url) => /\/backups/.test(url))).toEqual([]);
  expect(
    urls.filter((url) => /\/snapshots\?/.test(url)).length,
  ).toBeGreaterThan(0);
  await expect(tags(page).filter({ hasText: /початкові залишки/ })).toHaveCount(
    0,
  );
});

test("the lists by readiness: «Затвердьте» only those ready, «Доробіть» those with lines to decide, said how many — each where its right is (stage 2, admin task list, P0-1)", async ({
  page,
}) => {
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 0, 0]);
  // «Центр»: one ready, two with lines no one answered yet; «Ринок»: one
  // where nothing matched, nothing to put in stock.
  await lists(page, centre, [412, 9, 6], [null, 3, 2]);
  await lists(page, market, [12], [0]);
  await onToday(page);
  await expect(
    page.getByRole("heading", { name: "Чекає на вас · 3", exact: true }),
  ).toBeVisible();
  await expect(tags(page).locator("h3")).toHaveText([
    "Затвердьте початкові залишки",
    "Доробіть початкові залишки",
    "Доробіть початкові залишки",
  ]);
  await expect(tags(page).locator(".today-tag-meta")).toHaveText([
    "Центр · 412 рядків",
    // The two lists' lines with no answer, summed.
    "Центр · 5 рядків чекають рішення",
    "Ринок · 12 рядків",
  ]);
  // Done from here in the open store; «Ринок»'s there.
  await expect(tags(page).nth(0).getByRole("button")).toHaveText(
    "Переглянути й затвердити",
  );
  await expect(tags(page).nth(1).getByRole("button")).toHaveText("Доробити");
  await expect(tags(page).nth(2).getByRole("button")).toHaveCount(0);
  await tags(page).nth(1).getByRole("button", { name: "Доробити" }).click();
  await expect(
    page.getByRole("heading", { name: "Початкові залишки", exact: true }),
  ).toBeVisible();
});

test("a manager is told of a list to finish, not of one to approve: «1 рядок чекає рішення», «Доробити» (stage 2, admin task list, P0-1; В-А1 (а))", async ({
  page,
}) => {
  await report(page, [[centre, "Центр", centreDay]], null);
  await drawer(page, centre, null);
  await debts(page, centre, "0.00", 0);
  await orders(page, centre, [0, 0, 0]);
  await lists(page, centre, [5, 9], [null, 1]);
  await onToday(
    page,
    launch(fixture.network_centre_manager_telegram_user_id, "Марко"),
  );
  await expect(tags(page).locator("h3")).toHaveText([
    "Доробіть початкові залишки",
  ]);
  // One store: unnamed.
  await expect(tags(page).locator(".today-tag-meta")).toHaveText(
    "1 рядок чекає рішення",
  );
  await expect(tags(page).getByRole("button")).toHaveText("Доробити");
});

test("a warehouse nothing was ever recorded in is a tag for whoever makes the lists: named, or counted with their names, «Внести залишки» in the open store; a shared one once, told when every store has answered, «Брак», a paused one and one with a list begun never (stage 2, admin task list, P0-2; review, 2026-11-05)", async ({
  page,
}) => {
  // Every heading the page ever showed, however briefly.
  await page.addInitScript(() => {
    const host = window as unknown as { headings: string[] };
    host.headings = [];
    new MutationObserver(() => {
      for (const heading of document.querySelectorAll("h3")) {
        const text = heading.textContent;
        if (!host.headings.includes(text)) host.headings.push(text);
      }
    }).observe(document, {
      childList: true,
      subtree: true,
      characterData: true,
    });
  });
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 0, 0]);
  const shared = "00000000-0000-4000-8000-600000000001";
  // The warehouse a list in review is typed for (`lists`).
  const begun = "00000000-0000-4000-8000-500000000000";
  await warehouses(page, centre, [
    { id: "00000000-0000-4000-8000-600000000000", name: "Основний" },
    { id: shared, name: "Новий", empty: true },
    { id: begun, name: "Зошит", empty: true },
    {
      id: "00000000-0000-4000-8000-600000000002",
      name: "Брак",
      damaged: true,
      empty: true,
    },
    {
      id: "00000000-0000-4000-8000-600000000003",
      name: "Зимовий",
      paused: true,
      empty: true,
    },
  ]);
  await warehouses(page, market, [
    { id: shared, name: "Новий", empty: true },
    { id: "00000000-0000-4000-8000-600000000004", name: "Північ", empty: true },
    {
      id: "00000000-0000-4000-8000-600000000005",
      name: "Південь",
      empty: true,
    },
  ]);
  await lists(page, centre, [7], [2]);
  // «Центр»'s lists answer only after «Ринок»'s reads have: the shared
  // warehouse is never told under «Ринок» meanwhile, to move after.
  let answer = (): void => undefined;
  const held = new Promise<void>((done) => {
    answer = done;
  });
  await page.route(
    `**/api/v1/snapshots?store_id=${centre}&**`,
    async (route) => {
      await held;
      await route.fallback();
    },
  );
  const marketRead = Promise.all([
    page.waitForResponse((response) =>
      response.url().includes(`/api/v1/snapshots?store_id=${market}&`),
    ),
    page.waitForResponse((response) =>
      response.url().endsWith(`/api/v1/stock-locations?store_id=${market}`),
    ),
  ]);
  await onToday(page);
  await marketRead;
  await page.waitForTimeout(500);
  answer();
  await expect(tags(page).locator("h3")).toHaveText([
    "Доробіть початкові залишки",
    "Склад «Новий» ще чекає початкових залишків",
    "2 склади ще чекають початкових залишків",
  ]);
  expect(
    await page.evaluate(
      () => (window as unknown as { headings: string[] }).headings,
    ),
  ).not.toContain("3 склади ще чекають початкових залишків");
  await expect(tags(page).locator(".today-tag-meta")).toHaveText([
    "Центр · 2 рядки чекають рішення",
    "Центр · Поки їх немає, продажі тут — на папері",
    "Ринок · Північ, Південь · Поки їх немає, продажі тут — на папері",
  ]);
  await expect(tags(page).nth(1).getByRole("button")).toHaveText(
    "Внести залишки",
  );
  await expect(tags(page).nth(2).getByRole("button")).toHaveCount(0);
  // The catalogue's mark, the ink's tone, as the lists' own tags.
  expect(await tags(page).nth(1).locator("svg.icon").innerHTML()).toBe(
    await tags(page).nth(0).locator("svg.icon").innerHTML(),
  );
  await tags(page)
    .nth(1)
    .getByRole("button", { name: "Внести залишки" })
    .click();
  await expect(
    page.getByRole("heading", { name: "Початкові залишки", exact: true }),
  ).toBeVisible();
});

test("where no one may make the lists, no warehouse awaiting its stock is said, though the lists are read to approve (stage 2, admin task list, P0-2)", async ({
  page,
}) => {
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 0, 0]);
  await warehouses(page, market, [
    { id: "00000000-0000-4000-8000-600000000004", name: "Північ", empty: true },
  ]);
  const urls = asked(page);
  // «Ринок»'s lists only approved there: read, and no warehouse said.
  await onToday(page, owner(), (store) => {
    if (store.id === market)
      store.permissions = store.permissions.filter(
        (right) => right !== "snapshot:import",
      );
  });
  await expect(
    page.getByRole("heading", { name: "Вас нічого не чекає.", exact: true }),
  ).toBeVisible();
  await expect(page.getByText(/чекає початкових залишків/)).toHaveCount(0);
  expect(
    urls.filter((url) => url.startsWith(`/api/v1/snapshots?store_id=${market}`))
      .length,
  ).toBeGreaterThan(0);
});

// --- news: what someone else did --------------------------------------------

/** Today at noon, the phone's: «учора» and «сьогодні» are the same whenever
 * a journey runs, and the drawer's day is the calendar's. */
function noon(): Date {
  const at = new Date();
  at.setHours(12, 0, 0, 0);
  return at;
}

/** `days` before today, at that time, by the phone. */
function daysBack(days: number, hours: number, minutes: number): Date {
  const at = noon();
  at.setDate(at.getDate() - days);
  at.setHours(hours, minutes, 0, 0);
  return at;
}

/** «2026-10-30»: the day `days` before today. */
function dayBack(days: number): string {
  const at = daysBack(days, 12, 0);
  return `${String(at.getFullYear())}-${two(at.getMonth() + 1)}-${two(at.getDate())}`;
}

const main: Warehouse = {
  id: "00000000-0000-4000-8000-510000000000",
  name: "Основний",
};
const own: Warehouse = {
  id: "00000000-0000-4000-8000-520000000000",
  name: "Свій",
};
const broken: Warehouse = {
  id: "00000000-0000-4000-8000-530000000000",
  name: "Брак",
  damaged: true,
};
const shut: Warehouse = {
  id: "00000000-0000-4000-8000-540000000000",
  name: "Закритий",
  paused: true,
};

/** «Центр»'s drawer short by 120,00 грн at yesterday's close. */
const shortYesterday: Closing = {
  store: centre,
  name: "Центр",
  day: dayBack(1),
  at: daysBack(1, 20, 6),
  by: "Наталя",
  difference: "-120.00",
  reason: "Помилилася зі здачею",
};

function toast(page: Page): Locator {
  return page.getByRole("status").filter({ hasText: "Бірку сховано." });
}

/** What this phone keeps of what was seen, under each person's key. */
async function kept(page: Page): Promise<Record<string, number>[]> {
  return page.evaluate(() =>
    Object.keys(localStorage)
      .filter((key) => key.startsWith("birka:seen:"))
      .map(
        (key) =>
          JSON.parse(localStorage.getItem(key) ?? "{}") as Record<
            string,
            number
          >,
      ),
  );
}

test("news: a drawer's difference of yesterday or today and a stocktake finished, each a tag with «Бачу», in the store it was of, after the work", async ({
  page,
}) => {
  await page.clock.install({ time: noon() });
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  await parcels(page, centre, [[["Лоран шоколад", "M", 1]]]);
  await orders(page, market, [0, 1, 0]);
  await closes(page, [
    {
      store: market,
      name: "Ринок",
      day: dayBack(0),
      at: daysBack(0, 11, 40),
      by: "Тетяна",
      difference: "50.00",
      reason: null,
    },
    shortYesterday,
    // Under a hryvnia, and a first count: nothing to tell.
    {
      store: centre,
      name: "Центр",
      day: dayBack(0),
      at: daysBack(0, 9, 0),
      by: "Наталя",
      difference: "0.50",
      reason: null,
    },
    {
      store: market,
      name: "Ринок",
      day: dayBack(1),
      at: daysBack(1, 19, 0),
      by: "Тетяна",
      difference: null,
      reason: null,
    },
    // A store's two in its kind: the older first.
    {
      store: market,
      name: "Ринок",
      day: dayBack(1),
      at: daysBack(1, 21, 0),
      by: "Тетяна",
      difference: "-30.00",
      reason: "Видала решту двічі",
    },
  ]);
  // «Основний» is both stores', its stocktakes taken in «Ринок» and in
  // «Старий», which no longer trades; «Брак» and a paused warehouse are
  // never counted. «Центр»'s answer comes last, and «Основний» is still
  // read through it, the open store.
  await warehouses(page, centre, [main, broken], 400);
  await warehouses(page, market, [main, own, shut]);
  await stocktakes(page, centre, main, [
    {
      id: "00000000-0000-4000-8000-800000000001",
      by: "Тетяна",
      at: daysBack(1, 18, 30),
      shortage: 2,
      surplus: 1,
      keeper: market,
    },
    {
      id: "00000000-0000-4000-8000-800000000004",
      by: "Ліда",
      at: daysBack(0, 8, 0),
      shortage: 0,
      surplus: 3,
      keeper: fixture.network_old_store_id,
    },
  ]);
  await stocktakes(page, market, own, [
    {
      id: "00000000-0000-4000-8000-800000000002",
      by: "Ліда",
      at: daysBack(0, 10, 15),
      shortage: 0,
      surplus: 0,
    },
    // The day before yesterday: not news any more.
    {
      id: "00000000-0000-4000-8000-800000000003",
      by: "Ліда",
      at: daysBack(2, 10, 15),
      shortage: 1,
      surplus: 0,
    },
  ]);
  const urls = asked(page);
  await onToday(page);
  // In the frame's order: the drawer's after the backups, the stocktakes
  // last; in each kind, the open store's first, a store not of the day
  // last, and the oldest first in each.
  await expect(tags(page).locator("h3")).toHaveText([
    "У касі «Центр» учора нестача 120,00 грн",
    "У касі «Ринок» учора нестача 30,00 грн",
    "У касі «Ринок» сьогодні надлишок 50,00 грн",
    "Відправити 1 посилку",
    "Склад «Основний»: інвентаризацію завершено — нестача 2 шт., надлишок 1 шт.",
    "Склад «Свій»: інвентаризацію завершено — розбіжностей немає",
    "Склад «Основний»: інвентаризацію завершено — надлишок 3 шт.",
  ]);
  await expect(tags(page).locator(".today-tag-meta")).toHaveText([
    "Наталя · о 20:06 · причина: «Помилилася зі здачею»",
    "Тетяна · о 21:00 · причина: «Видала решту двічі»",
    "Тетяна · о 11:40 · причину не вказано",
    "Центр · Лоран шоколад M",
    "Ринок · Тетяна · учора о 18:30",
    "Ринок · Ліда · сьогодні о 10:15",
    "Старий · Ліда · сьогодні о 08:00",
  ]);
  // «Бачу» on each piece of news, «Ринок»'s too: it changes nothing there,
  // it is only what this phone keeps.
  await expect(tags(page).locator(".today-verb")).toHaveText([
    "Бачу",
    "Бачу",
    "Бачу",
    "Зібрати й відправити",
    "Бачу",
    "Бачу",
    "Бачу",
  ]);
  // A stocktake is news of what someone else did: its eyelet a ring.
  await expect(tags(page).nth(4)).toHaveClass(/\bring\b/);
  await expect(tags(page).nth(0)).not.toHaveClass(/\bring\b/);
  await expect(tab(page, "Сьогодні").locator(".tab-pill")).toHaveAttribute(
    "data-badge",
    "7",
  );
  // The warehouse two stores share read once, «Брак» and the paused one
  // never.
  expect(
    urls.filter((url) => url.startsWith("/api/v1/stocktakes?")).sort(),
  ).toEqual(
    [
      `/api/v1/stocktakes?store_id=${centre}&location_id=${main.id}`,
      `/api/v1/stocktakes?store_id=${market}&location_id=${own.id}`,
    ].sort(),
  );
});

test("«Бачу»: the tag goes, «Бірку сховано.» with «Повернути» for five seconds; seen, it stays gone and stands in «Зроблено сьогодні»", async ({
  page,
}) => {
  await page.clock.install({ time: noon() });
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 1, 0]);
  await closes(page, [shortYesterday]);
  await warehouses(page, centre, [main]);
  await warehouses(page, market, [own]);
  await stocktakes(page, centre, main, [
    {
      id: "00000000-0000-4000-8000-800000000001",
      by: "Тетяна",
      at: daysBack(0, 10, 15),
      shortage: 0,
      surplus: 0,
    },
  ]);
  await onToday(page);
  const short = "У касі «Центр» учора нестача 120,00 грн";
  const counted =
    "Склад «Основний»: інвентаризацію завершено — розбіжностей немає";
  await expect(tags(page).locator("h3")).toHaveText([short, counted]);
  const badge = tab(page, "Сьогодні").locator(".tab-pill");
  await expect(badge).toHaveAttribute("data-badge", "2");
  // Seen: it goes, the cursor on the tag after it, the badge one less.
  await tags(page).first().getByRole("button", { name: "Бачу" }).click();
  await expect(tags(page).locator("h3")).toHaveText([counted]);
  await expect(tags(page).first()).toBeFocused();
  await expect(badge).toHaveAttribute("data-badge", "1");
  await expect(toast(page)).toBeVisible();
  // «Повернути», a moment on: back in its place, the cursor on it.
  await page.clock.fastForward(1_000);
  await toast(page).getByRole("button", { name: "Повернути" }).click();
  await expect(tags(page).locator("h3")).toHaveText([short, counted]);
  await expect(tags(page).first()).toBeFocused();
  await expect(toast(page)).toHaveCount(0);
  await expect(badge).toHaveAttribute("data-badge", "2");
  // Seen, then searched while its toast stands: «Повернути» brings it back
  // unseen, the cursor by the search, not lost with the tags (review,
  // 2026-11-04).
  await tags(page).first().getByRole("button", { name: "Бачу" }).click();
  const find = page.getByRole("searchbox", {
    name: "Модель, покупець або ТТН",
  });
  await find.fill("кокон");
  await expect(page.locator(".today-waiting")).toBeHidden();
  // Past the moment in which a tap on it is let go, as above.
  await page.clock.fastForward(1_000);
  await toast(page).getByRole("button", { name: "Повернути" }).click();
  await expect(find).toBeFocused();
  await expect(toast(page)).toHaveCount(0);
  await expect(badge).toHaveAttribute("data-badge", "2");
  await find.fill("");
  await expect(tags(page).locator("h3")).toHaveText([short, counted]);
  // Seen again: held while the cursor is in it, and five seconds after it
  // leaves, the toast goes, the tag for good.
  await tags(page).first().getByRole("button", { name: "Бачу" }).click();
  await toast(page).getByRole("button", { name: "Повернути" }).focus();
  await page.clock.fastForward(6_000);
  await expect(toast(page)).toBeVisible();
  await tags(page).first().focus();
  await page.clock.fastForward(5_000);
  await expect(toast(page)).toHaveCount(0);
  await expect(tags(page).locator("h3")).toHaveText([counted]);
  // «Зроблено сьогодні · 1»: what was seen today, tied off, and when; its
  // chevron the set's 16 in pencil, never a «›» (audit after stage 2, frame
  // P2-2).
  const done = waiting(page).getByRole("button", {
    name: "Зроблено сьогодні · 1",
    exact: true,
  });
  await expect(done).not.toContainText("›");
  await expect(done.locator("svg.icon")).toHaveCount(1);
  await done.click();
  const sheet = page.getByRole("dialog", { name: "Зроблено сьогодні" });
  await expect(sheet.locator(".today-done-row .t-row")).toHaveText([short]);
  await expect(sheet.locator(".today-done-row .t-meta")).toHaveText([
    /^Побачили о 12:0\d$/,
  ]);
  await expect(sheet.locator(".today-done-row .eyelet-knot")).toHaveCount(1);
  await page.keyboard.press("Escape");
  await expect(sheet).toHaveCount(0);
  await expect(done).toBeFocused();
  // Opened again: still seen.
  await page.reload();
  await openStore(page, "Центр");
  await expect(tags(page).locator("h3")).toHaveText([counted]);
  await expect(badge).toHaveAttribute("data-badge", "1");
  // The last one seen: «Вас нічого не чекає.», the cursor on it, and what
  // was seen under it.
  await tags(page).first().getByRole("button", { name: "Бачу" }).click();
  const empty = page.getByRole("heading", {
    name: "Вас нічого не чекає.",
    exact: true,
  });
  await expect(empty).toBeFocused();
  // «Зроблено сьогодні · 2» the section's gap of 8 under it, no more (audit
  // after stage 2, frame P2-1; review).
  const [line, link] = await Promise.all([
    empty.boundingBox(),
    page
      .getByRole("button", { name: "Зроблено сьогодні · 2", exact: true })
      .boundingBox(),
  ]);
  expect(
    Math.round((link?.y ?? 0) - (line?.y ?? 0) - (line?.height ?? 0)),
  ).toBe(8);
  await expect(badge).not.toHaveAttribute("data-badge");
  // Opened while its toast stands: the toast goes, the sheet over it would
  // hold it out of reach; the latest seen first.
  await expect(toast(page)).toBeVisible();
  await page
    .getByRole("button", { name: "Зроблено сьогодні · 2", exact: true })
    .click();
  await expect(toast(page)).toHaveCount(0);
  await expect(sheet.locator(".today-done-row .t-row")).toHaveText([
    counted,
    short,
  ]);
});

test("in Telegram, «Бачу» is felt as a choice and a tag's verb as a light tap; «Сьогодні» opening, nothing (spec S04; «Усе на бірці» task list, P1-2)", async ({
  page,
}) => {
  await page.addInitScript(() => {
    const host = window as unknown as {
      TelegramWebviewProxy: {
        postEvent: (event: string, data: string) => void;
      };
      buzzes: string[];
    };
    host.buzzes = [];
    host.TelegramWebviewProxy = {
      postEvent: (event, data) => {
        if (event === "web_app_trigger_haptic_feedback") host.buzzes.push(data);
      },
    };
  });
  const buzzes = async (): Promise<unknown[]> =>
    (
      await page.evaluate(
        () => (window as unknown as { buzzes: string[] }).buzzes,
      )
    ).map((data) => JSON.parse(data) as unknown);
  await page.clock.install({ time: noon() });
  await twoStores(page);
  await failedBackups(page);
  await closes(page, [shortYesterday]);
  await onToday(
    page,
    launch(fixture.network_owner_telegram_user_id, "Власник", "9.1"),
  );
  const short = tags(page).filter({ hasText: "нестача" });
  await expect(short).toBeVisible();
  // The store chosen at its door: a choice. The screen opening: nothing.
  const choice = { type: "selection_change" };
  expect(await buzzes()).toEqual([choice]);
  await short.getByRole("button", { name: "Бачу" }).click();
  await expect(short).toHaveCount(0);
  expect(await buzzes()).toEqual([choice, choice]);
  await waiting(page)
    .getByRole("button", { name: "Переглянути", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Резервні копії", exact: true }),
  ).toBeVisible();
  expect(await buzzes()).toEqual([
    choice,
    choice,
    { type: "impact", impact_style: "light" },
  ]);
});

test("a double tap on «Бачу» sees one tag: its second half is let go, on the tag risen under the finger or on the toast", async ({
  page,
}) => {
  await page.clock.install({ time: noon() });
  // The search's 64 px over the tags given back (frame task list, P2-2):
  // the tag the cursor goes to stays whole on the screen, unscrolled, in
  // CI's wider face too.
  await page.setViewportSize({ width: 390, height: 844 + 64 });
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 1, 0]);
  // Two tags of one height: the second's «Бачу» rises where the first's was.
  await closes(page, [
    shortYesterday,
    { ...shortYesterday, day: dayBack(0), at: daysBack(0, 9, 6) },
  ]);
  await onToday(page);
  const today = "У касі «Центр» сьогодні нестача 120,00 грн";
  await expect(tags(page).locator("h3")).toHaveText([
    "У касі «Центр» учора нестача 120,00 грн",
    today,
  ]);
  const first = tags(page).first().getByRole("button", { name: "Бачу" });
  const second = tags(page).nth(1).getByRole("button", { name: "Бачу" });
  const [was, rises] = await Promise.all([
    first.boundingBox(),
    second.boundingBox(),
  ]);
  await first.dblclick();
  await expect(tags(page).locator("h3")).toHaveText([today]);
  // It did rise under the finger.
  expect((await tags(page).first().getByRole("button").boundingBox())?.y).toBe(
    was?.y,
  );
  expect(rises?.y).not.toBe(was?.y);
  await expect(tab(page, "Сьогодні").locator(".tab-pill")).toHaveAttribute(
    "data-badge",
    "1",
  );
  await expect(toast(page)).toBeVisible();
  await page.clock.fastForward(1_000);
  await toast(page).getByRole("button", { name: "Повернути" }).click();
  await expect(tags(page)).toHaveCount(2);
  // Lower, the toast rises where «Бачу» was: the second half lands on
  // «Повернути», and is let go too — the search's 64 px over the tags
  // (frame task list, P2-2).
  await page.setViewportSize({ width: 390, height: 741 + 64 });
  await first.scrollIntoViewIfNeeded();
  await expect(toast(page)).toHaveCount(0);
  const tapped = await first.boundingBox();
  await first.dblclick();
  await expect(tags(page).locator("h3")).toHaveText([today]);
  await expect(toast(page)).toBeVisible();
  const action = await toast(page).getByRole("button").boundingBox();
  expect(
    tapped !== null &&
      action !== null &&
      tapped.y + tapped.height / 2 >= action.y &&
      tapped.y + tapped.height / 2 <= action.y + action.height,
  ).toBe(true);
});

test("before six the drawer's day is still the day before: last night's close is today's, and only the drawer's two days are told", async ({
  page,
}) => {
  const night = noon();
  night.setHours(3, 0, 0, 0);
  await page.clock.install({ time: night });
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 1, 0]);
  await closes(page, [
    // The drawer's today, the calendar's yesterday.
    { ...shortYesterday, at: daysBack(1, 22, 10) },
    {
      store: market,
      name: "Ринок",
      day: dayBack(2),
      at: daysBack(2, 20, 0),
      by: "Тетяна",
      difference: "50.00",
      reason: null,
    },
    // Three drawer's days back: no longer news.
    { ...shortYesterday, day: dayBack(3), at: daysBack(3, 20, 6) },
  ]);
  const urls = asked(page);
  await onToday(page);
  await expect(tags(page).locator("h3")).toHaveText([
    "У касі «Центр» сьогодні нестача 120,00 грн",
    "У касі «Ринок» учора надлишок 50,00 грн",
  ]);
  await expect(tags(page).locator(".today-tag-meta")).toHaveText([
    "Наталя · о 22:10 · причина: «Помилилася зі здачею»",
    "Тетяна · о 20:00 · причину не вказано",
  ]);
  expect(
    urls.filter((url) => url.startsWith("/api/v1/cash/closes?")),
  ).toEqual([
    `/api/v1/cash/closes?date_from=${dayBack(2)}&date_to=${dayBack(1)}&limit=100`,
  ]);
});

test("what was seen is kept on this phone a week, by its id alone, under the organisation and person, then forgotten", async ({
  page,
}) => {
  await page.clock.install({ time: noon() });
  await twoStores(page);
  await orders(page, centre, [0, 1, 0]);
  await orders(page, market, [0, 1, 0]);
  await closes(page, [shortYesterday]);
  const whose = page.waitForResponse("**/api/v1/me");
  await onToday(page);
  const { organization_id, user_id } = (await (await whose).json()) as {
    organization_id: string;
    user_id: string;
  };
  await tags(page).first().getByRole("button", { name: "Бачу" }).click();
  await expect(tags(page)).toHaveCount(0);
  const key = `birka:seen:${organization_id}:${user_id}`;
  expect(
    await page.evaluate(() =>
      Object.keys(localStorage).filter((one) => one.startsWith("birka:seen")),
    ),
  ).toEqual([key]);
  const seenOnce = await kept(page);
  const id = "close:00000000-0000-4000-8000-700000000000";
  expect(seenOnce.map((seen) => Object.keys(seen))).toEqual([[id]]);
  // Its id and when, never what it said: the key its id alone, the value a
  // moment — a number, whose digits are no words (a moment's digits held
  // «120» on 2026-11-10).
  expect(JSON.stringify(seenOnce.map((seen) => Object.keys(seen)))).not.toMatch(
    /Центр|нестача|120/,
  );
  expect(
    seenOnce.flatMap((seen) => Object.values(seen).map((when) => typeof when)),
  ).toEqual(["number"]);
  // One seen six days ago, one seven: the seventh day's is forgotten as
  // Бірка opens again. The drawer's, seen just before midnight: still
  // gone, but not done today.
  const at = seenOnce[0]?.[id] ?? 0;
  await page.evaluate(
    ([where, close, seenAt, week]) => {
      const seen = JSON.parse(localStorage.getItem(where) ?? "{}") as Record<
        string,
        number
      >;
      seen[close] = new Date(seenAt).setHours(0, 0, 0, 0) - 60_000;
      seen["stocktake:six-days"] = seenAt - (week / 7) * 6;
      seen["stocktake:a-week"] = seenAt - week - 60_000;
      localStorage.setItem(where, JSON.stringify(seen));
    },
    [key, id, at, 7 * 24 * 60 * 60_000] as const,
  );
  await page.reload();
  await openStore(page, "Центр");
  await expect(
    page.getByRole("heading", { name: "Вас нічого не чекає.", exact: true }),
  ).toBeVisible();
  expect((await kept(page)).map((seen) => Object.keys(seen).sort())).toEqual([
    [id, "stocktake:six-days"].sort(),
  ]);
  await expect(tags(page)).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: /^Зроблено сьогодні/ }),
  ).toHaveCount(0);
});

// --- its age, its failures, its reads ---------------------------------------

test("the report unread: «не вдалося прочитати» in the total's place and each store's sum's, never a grey line; one plate in the tag, whose «Спробувати ще раз» asks the report alone again; each store's drawer and debts stand (audit 2026-11-13, frame P1-1)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  let failing = true;
  await page.route("**/api/v1/reports/sales", async (route: Route) => {
    if (failing) {
      await route.fulfill({ status: 503, json: { code: "UNAVAILABLE" } });
      return;
    }
    await route.fallback();
  });
  const urls = asked(page);
  const settled = answered(page);
  await onToday(page);
  const tag = dayTag(page);
  await expect(column(page, "Центр")).toContainText(
    "Каса відкритаВинні 8 400,00 грн",
  );
  await expect(column(page, "Ринок")).toContainText("Касу закрито о");
  // Said in each figure's place: the total's, each store's sum's.
  await expect(tag.locator(".day-total-unread")).toHaveText(
    "не вдалося прочитати",
  );
  for (const store of ["Центр", "Ринок"])
    await expect(column(page, store).locator(".day-unread")).toHaveText(
      "не вдалося прочитати",
    );
  // Nothing grey is left breathing once it failed.
  await expect(tag.locator(".skeleton-line, .skeleton")).toHaveCount(0);
  await expect(tag.locator(".day-online")).toContainText("Онлайн:");
  await expect(tag.locator(".day-stamp")).toHaveText(
    /^дані на \d\d:\d\d — сервер не відповідає$/,
  );
  // One plate for the tag: the server silent, its own words alone.
  const plate = tag.getByRole("alert");
  await expect(plate).toHaveCount(1);
  await expect(plate.locator("p")).toHaveText("Сервер не відповідає.");
  const retry = plate.getByRole("button", {
    name: "Спробувати ще раз",
    exact: true,
  });
  await expect(
    page.getByRole("button", { name: "Спробувати ще раз" }),
  ).toHaveCount(1);
  const before = urls.length;
  failing = false;
  await retry.click();
  await expect(tag.locator(".day-total")).toContainText("12 050,00 грн");
  await expect(column(page, "Ринок").locator(".day-store-sold")).toContainText(
    "5 100,00 грн",
  );
  await expect(tag.getByRole("alert")).toHaveCount(0);
  await expect(tag.locator(".day-unread")).toHaveCount(0);
  // Only what failed was asked again: the report, once.
  const again = urls.slice(before);
  expect(
    again.filter((url) => url.startsWith("/api/v1/reports/sales")),
  ).toHaveLength(1);
  expect(
    again.filter((url) =>
      /^\/api\/v1\/(cash\/drawer|credits\/summary|orders)\?/.test(url),
    ),
  ).toEqual([]);
  // Ended once every read asked is answered: one still on its route as the
  // page lets go of it holds the teardown (CI, #230; as #176, #177).
  await expect.poll(() => unanswered(urls, settled)).toEqual([]);
});

test("the stamp says how old the figures are, and when the server is silent", async ({
  page,
}) => {
  await page.clock.install();
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  await onToday(page);
  const stamp = dayTag(page).locator(".day-stamp");
  await expect(stamp).toHaveText(/^наживо · \d\d:\d\d$/);
  const at = ((await stamp.innerText()).split(" · ")[1] ?? "").trim();
  // Six minutes on «Сьогодні», nothing read again: the figures are old.
  await page.clock.fastForward("06:00");
  await expect(stamp).toHaveText(`дані на ${at}`);
  await expect(stamp).toHaveClass(/stale/);
  // Back to the app with the server silent: what was read stands, and the
  // stamp says why it is old.
  await page.route("**/api/v1/reports/sales", async (route) => {
    await route.abort("connectionrefused");
  });
  await page.evaluate(() => {
    window.dispatchEvent(new Event("visibilitychange"));
  });
  await expect(stamp).toHaveText(`дані на ${at} — сервер не відповідає`);
  await expect(dayTag(page).locator(".day-total")).toContainText(
    "12 050,00 грн",
  );
  // Read before, it failed since: its figures and the stamp, never the
  // plate of what was never read (audit 2026-11-13, frame P1-1).
  await expect(dayTag(page).getByRole("alert")).toHaveCount(0);
});

test("a read that fails hides nothing else: its line says so in its place, one plate in the tag (audit 2026-11-13, frame P1-1)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  await page.unroute(`**/api/v1/credits/summary?store_id=${market}`);
  await page.route(
    `**/api/v1/credits/summary?store_id=${market}`,
    async (route: Route) => {
      await route.fulfill({ status: 503, json: { code: "UNAVAILABLE" } });
    },
  );
  await onToday(page);
  await expect(column(page, "Центр")).toContainText("Винні 8 400,00 грн");
  await expect(column(page, "Ринок")).toContainText("Касу закрито о");
  await expect(column(page, "Ринок").locator(".day-owed")).toHaveText(
    "не вдалося прочитати",
  );
  await expect(column(page, "Ринок").locator(".day-owed")).not.toHaveClass(
    /owes/,
  );
  await expect(dayTag(page).getByRole("alert")).toHaveCount(1);
  await expect(dayTag(page).locator(".day-total")).toContainText(
    "12 050,00 грн",
  );
  await expect(dayTag(page).locator(".day-stamp")).toHaveText(
    /^дані на \d\d:\d\d — сервер не відповідає$/,
  );
});

test("at 360 px, light and dark, a store's drawer unread: «не вдалося прочитати» in its column, two lines at most as its debts' line, the other column as it was, one plate in the tag; read again, its line comes (audit 2026-11-13, frame P1-1)", async ({
  page,
}) => {
  // Tall enough for the tag unfolded: its columns ≈ 158 px each.
  await page.setViewportSize({ width: 360, height: 800 });
  const closedAt = await twoStores(page);
  let failing = true;
  await page.route(
    `**/api/v1/cash/drawer?store_id=${market}`,
    async (route: Route) => {
      if (failing) {
        await route.fulfill({
          status: 500,
          json: { code: "INTERNAL", message: "boom" },
        });
        return;
      }
      await route.fallback();
    },
  );
  const urls = asked(page);
  await onToday(page);
  const tag = dayTag(page);
  const unread = column(page, "Ринок").locator(".day-drawer");
  await expect(unread).toHaveText("не вдалося прочитати");
  // «Ринок»'s debts and sum, and «Центр» whole, as they were.
  await expect(column(page, "Ринок")).toContainText("5 100,00 грн");
  await expect(column(page, "Ринок")).toContainText("Винні 2 600,00 грн");
  await expect(column(page, "Центр")).toContainText(
    "Каса відкритаВинні 8 400,00 грн",
  );
  await expect(tag.getByRole("alert")).toHaveCount(1);
  await expect(
    tag.getByRole("alert").getByRole("button", { name: "Спробувати ще раз" }),
  ).toBeVisible();
  for (const scheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: scheme });
    await page.screenshot({
      path: `test-results/today-drawer-unread-360-${scheme}.png`,
    });
    // In its column, as its debts' line: two lines at most at 360 (19
    // each), never wider than the column, nothing past the screen's width.
    const box = await unread.boundingBox();
    expect(box && box.height < 45).toBe(true);
    expect(
      await unread.evaluate((node) => node.scrollWidth <= node.clientWidth),
    ).toBe(true);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth,
      ),
    ).toBe(true);
  }
  const before = urls.length;
  failing = false;
  await tag.getByRole("button", { name: "Спробувати ще раз" }).click();
  await expect(unread).toHaveText(`Касу закрито о ${closedAt}`);
  await expect(tag.getByRole("alert")).toHaveCount(0);
  expect(urls.slice(before)).toEqual([
    `/api/v1/cash/drawer?store_id=${market}`,
  ]);
});

/** Every read from now on, by the path and query it asked. */
function asked(page: Page): string[] {
  const urls: string[] = [];
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (request.method() === "GET" && url.pathname.startsWith("/api/v1/"))
      urls.push(`${url.pathname}${url.search}`);
  });
  return urls;
}

/** The API reads the page has had answered, or given up on, as `asked`
 * counts them. */
function answered(page: Page): string[] {
  const urls: string[] = [];
  const done = (request: Request): void => {
    const url = new URL(request.url());
    if (request.method() === "GET" && url.pathname.startsWith("/api/v1/"))
      urls.push(`${url.pathname}${url.search}`);
  };
  page.on("requestfinished", done);
  page.on("requestfailed", done);
  return urls;
}

/** The reads asked and not yet answered: each as many times as it was
 * asked, less as many times as it was answered. Counted by read, not in
 * all: one answered more often than asked never stands in for another
 * (2026-11-07: «Замовлення» opened, 20 answers came to 19 reads asked, and
 * the counts never met). */
function unanswered(
  urls: readonly string[],
  settled: readonly string[],
): string[] {
  const left = [...settled];
  return urls.filter((url) => {
    const at = left.indexOf(url);
    if (at === -1) return true;
    left.splice(at, 1);
    return false;
  });
}

/** How many of «Сьогодні»'s own reads were asked: the report, each
 * store's drawer, debts and open orders; its «Брак» and lists to approve;
 * the network's backups. */
function dayReads(urls: readonly string[]): Record<string, number> {
  const count = (pattern: RegExp): number =>
    urls.filter((url) => pattern.test(url)).length;
  return {
    report: count(/^\/api\/v1\/reports\/sales$/),
    drawers: count(/^\/api\/v1\/cash\/drawer\?/),
    debts: count(/^\/api\/v1\/credits\/summary\?/),
    orders: count(/^\/api\/v1\/orders\?.*status=open/),
    damaged: count(/^\/api\/v1\/damaged-units\?/),
    lists: count(/^\/api\/v1\/snapshots\?/),
    backups: count(/^\/api\/v1\/backups$/),
    closes: count(/^\/api\/v1\/cash\/closes\?/),
    stocktakes: count(/^\/api\/v1\/stocktakes\?/),
  };
}

test("at most twenty reads as it opens, all of the day's while the store is still being chosen, none again within a minute, each again after it", async ({
  page,
}) => {
  await page.clock.install();
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  const urls = asked(page);
  const settled = answered(page);
  await me(page);
  await page.goto(owner());
  await expect(
    page.getByRole("heading", { name: "Де ви сьогодні?" }),
  ).toBeVisible();
  const once = {
    report: 1,
    drawers: 2,
    debts: 2,
    orders: 2,
    damaged: 2,
    lists: 2,
    backups: 1,
    closes: 1,
    // The seed's one warehouse, both stores': read once.
    stocktakes: 1,
  };
  // The day is of every store, whichever is chosen: read at the door, so a
  // slow line's answers come meanwhile (2026-12-23).
  await expect.poll(() => dayReads(urls)).toEqual(once);
  await expect.poll(() => unanswered(urls, settled)).toEqual([]);
  await openStore(page, "Центр");
  await expect(dayTag(page).locator(".day-online")).toBeVisible();
  await expect(dayTag(page).getByText(/^Винні /)).toHaveCount(2);
  // The whole app's, as Бірка opens on «Сьогодні», once its reads have
  // settled; a drawer the app reads for its own store is the day-tag's read
  // too.
  await page.waitForTimeout(500);
  expect(urls.length).toBeLessThanOrEqual(20);
  expect(dayReads(urls)).toEqual(once);
  // Each store's warehouses: the till reads its own too, so counted here,
  // before it opens.
  expect(
    urls.filter((url) => url.startsWith("/api/v1/stock-locations?")),
  ).toHaveLength(2);
  // To the till and back, and the app left and come back to: within the
  // minute, nothing is read again.
  await tab(page, "Продаж").click();
  await tab(page, "Сьогодні").click();
  await page.evaluate(() => {
    window.dispatchEvent(new Event("visibilitychange"));
  });
  await expect(dayTag(page)).toBeVisible();
  await page.waitForTimeout(500);
  expect(dayReads(urls)).toEqual(once);
  // A minute later, back on the tab: each once more.
  await tab(page, "Продаж").click();
  await page.clock.fastForward("01:01");
  await tab(page, "Сьогодні").click();
  await expect
    .poll(() => dayReads(urls))
    .toEqual({
      report: 2,
      drawers: 4,
      debts: 4,
      orders: 4,
      damaged: 4,
      lists: 4,
      backups: 2,
      closes: 2,
      stocktakes: 2,
    });
  // Ended once every read asked is answered: a route still fetching as the
  // page lets go of its routes would hold the teardown (CI, #176).
  await expect.poll(() => unanswered(urls, settled)).toEqual([]);
});

test("in Telegram's dark theme the day-tag's debts and an old stamp read at 4.5:1", async ({
  page,
}) => {
  await page.clock.install();
  await page.emulateMedia({ colorScheme: "dark" });
  await page.setViewportSize({ width: 390, height: 741 });
  await twoStores(page);
  await onToday(page);
  const owed = column(page, "Центр").locator(".day-owed");
  await expect(owed).toHaveClass(/owes/);
  expect(await contrast(owed)).toBeGreaterThanOrEqual(4.5);
  await page.clock.fastForward("06:00");
  const stamp = dayTag(page).locator(".day-stamp");
  await expect(stamp).toHaveClass(/stale/);
  expect(await contrast(stamp)).toBeGreaterThanOrEqual(4.5);
  const words = dayTag(page).locator(".day-money");
  expect(await contrast(words)).toBeGreaterThanOrEqual(4.5);
});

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
