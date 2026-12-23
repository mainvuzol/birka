import {
  test,
  expect,
  basketSheet,
  newList,
  openStore,
  receiveModel,
  section,
  sellsFrom,
  toTill,
} from "./fixtures";
import type { Locator, Page } from "@playwright/test";
import { createHmac, randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";

/**
 * The page and the finger (2026-12-23). An answer that comes late must not
 * move what a finger is about to press; and where it does, the tap goes to
 * what the finger came down on (`src/shared/press.ts`), never to the button
 * that came under it: another size, another warehouse.
 */

interface Fixture {
  telegram_user_id: string;
  owner_telegram_user_id: string;
  store_id: string;
  location_id: string;
  opening_location_id: string;
  till_location_id: string;
}
const fixture = JSON.parse(
  readFileSync(
    process.env.BIRKA_E2E_FIXTURE ?? "/tmp/birka-orders-ui-fixture.json",
    "utf8",
  ),
) as Fixture;

function launch(who = fixture.telegram_user_id): string {
  const fields = new URLSearchParams({
    auth_date: String(Math.floor(Date.now() / 1000)),
    user: `{"id":${who},"first_name":"Оля"}`,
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

const names = ["Лоран шоколад", "Мілан графіт"];
const goods = names.map((display_name) => ({
  location_id: fixture.till_location_id,
  product_variant_id: randomUUID(),
  size_id: randomUUID(),
  display_name,
  size_label: "M",
  size_is_unknown: false,
  quantity: 5,
  reserved_quantity: 0,
  available_quantity: 5,
  suggested_price: "1850.00",
}));

/** The till, its search answered by two models, a cell each. */
async function onTheTill(page: Page): Promise<void> {
  // Tall enough for the basket's panel to come up under both, not over them.
  await page.setViewportSize({ width: 390, height: 844 });
  await page.route("**/api/v1/catalog/stock-options?**", async (route) => {
    await route.fulfill({ json: { items: goods, has_more: false } });
  });
  await sellsFrom(page, fixture.till_location_id);
  await page.goto(launch());
  await openStore(page, "Основний MAIN");
  await toTill(page);
  await expect(cell(page, "Мілан графіт")).toBeVisible();
}

function cell(page: Page, name: string): Locator {
  return page
    .getByRole("group", { name, exact: true })
    .locator("button.size-cell");
}

/** A finger down on `on`, `meanwhile`, and up where it came down: a real
 * touch in Chrome's engine, a mouse where the engine takes no touch. */
async function tapWhile(
  page: Page,
  on: Locator,
  meanwhile: () => Promise<void>,
  slide = 0,
): Promise<void> {
  const box = await on.boundingBox();
  if (box === null) throw new Error("Nothing to press");
  const x = box.x + box.width / 2;
  const y = box.y + box.height / 2;
  if (test.info().project.name === "mobile-chromium") {
    const phone = await page.context().newCDPSession(page);
    const touch = (type: string, points: object[]): Promise<unknown> =>
      phone.send("Input.dispatchTouchEvent", {
        type: type as "touchStart",
        touchPoints: points as { x: number; y: number }[],
      });
    await touch("touchStart", [{ x, y }]);
    await meanwhile();
    if (slide > 0) await touch("touchMove", [{ x: x + slide, y }]);
    await touch("touchEnd", []);
    await phone.detach();
    return;
  }
  await page.mouse.move(x, y);
  await page.mouse.down();
  await meanwhile();
  if (slide > 0) await page.mouse.move(x + slide, y);
  await page.mouse.up();
}

/** The page moved as a late answer moves it: something drawn above the
 * models, as tall as one of them, so that the first stands where the second
 * was. */
async function moved(page: Page): Promise<void> {
  const shifted = await page.evaluate(() => {
    const [first, second] = [
      ...document.querySelectorAll<HTMLElement>("button.size-cell"),
    ];
    if (!first || !second) throw new Error("Two models are expected");
    const by =
      second.getBoundingClientRect().top - first.getBoundingClientRect().top;
    const late = document.createElement("div");
    late.style.height = `${String(by)}px`;
    first.closest(".tags")?.prepend(late);
    return by;
  });
  expect(shifted).toBeGreaterThan(60);
}

const tray = (page: Page): Locator => page.locator(".till-tray .tray-basket");

test("the page moves under a finger: the size it came down on goes in the basket, once, never the one that came under it", async ({
  page,
}) => {
  await onTheTill(page);
  await tapWhile(page, cell(page, "Мілан графіт"), () => moved(page));
  await expect(cell(page, "Мілан графіт").locator(".size-in")).toHaveText("×1");
  await expect(cell(page, "Лоран шоколад").locator(".size-in")).toHaveCount(0);
  const lines = (await basketSheet(page)).locator(".line strong");
  await expect(lines).toHaveText(["Мілан графіт · M"]);
});

test("the size a finger came down on is gone as it goes up: nothing is pressed; the next tap is as any", async ({
  page,
}) => {
  await onTheTill(page);
  await tapWhile(page, cell(page, "Мілан графіт"), async () => {
    await moved(page);
    await page.evaluate(() => {
      [...document.querySelectorAll("button.size-cell")]
        .at(-1)
        ?.setAttribute("disabled", "");
    });
  });
  await expect(tray(page)).toHaveCount(0);
  await cell(page, "Лоран шоколад").tap();
  await expect(tray(page)).toHaveAccessibleName(
    "Кошик · 1 · Лоран шоколад · M",
  );
});

test("a finger that slid off, and one held down long, press nothing the page brought under them", async ({
  page,
}) => {
  await onTheTill(page);
  await tapWhile(page, cell(page, "Мілан графіт"), () => moved(page), 40);
  await expect(cell(page, "Мілан графіт").locator(".size-in")).toHaveCount(0);
  await page.evaluate(() => {
    document.querySelector(".tags > div[style]")?.remove();
  });
  await tapWhile(page, cell(page, "Мілан графіт"), async () => {
    await moved(page);
    // Longer than any tap: a phone gives none for it.
    await page.waitForTimeout(700);
  });
  await expect(cell(page, "Мілан графіт").locator(".size-in")).toHaveCount(0);
  await expect(tray(page)).toHaveCount(0);
});

test("a page that stands: a tap presses once, as before", async ({ page }) => {
  await onTheTill(page);
  await tapWhile(page, cell(page, "Лоран шоколад"), () => Promise.resolve());
  await expect(cell(page, "Лоран шоколад").locator(".size-in")).toHaveText("×1");
  await tapWhile(page, cell(page, "Лоран шоколад"), () => Promise.resolve());
  await expect(cell(page, "Лоран шоколад").locator(".size-in")).toHaveText("×2");
});

/** One answer held back, as a weak line holds it, once `hold` is called. */
async function late(
  page: Page,
  asked: RegExp,
): Promise<{ hold: () => void; free: () => void; held: () => number }> {
  let armed = false;
  let held = 0;
  let free = (): void => undefined;
  const freed = new Promise<void>((resolve) => {
    free = resolve;
  });
  await page.route(
    (url) => asked.test(url.pathname + url.search),
    async (route) => {
      if (armed && route.request().method() === "GET") {
        held += 1;
        await freed;
      }
      await route.fallback();
    },
  );
  return {
    hold: () => {
      armed = true;
    },
    free,
    held: () => held,
  };
}

/** The store's warehouses as `keep` leaves them. */
async function warehouses(
  page: Page,
  keep: (rows: Warehouse[]) => Warehouse[],
): Promise<void> {
  await page.route("**/api/v1/stock-locations?**", async (route) => {
    const response = await route.fetch();
    const rows = (await response.json()) as Warehouse[];
    await route.fulfill({ response, json: keep(rows) });
  });
}
interface Warehouse {
  id: string;
  name: string;
  awaiting_first_stock: boolean;
}
const only =
  (...ids: string[]) =>
  (rows: Warehouse[]): Warehouse[] =>
    rows.filter((row) => ids.includes(row.id));

/** What can be pressed on the page, by its name, and where it stands: not
 * the menu, which never moves, nor Telegram's own button drawn for a
 * browser. */
function standing(page: Page): Promise<Record<string, number>> {
  return page.evaluate(() => {
    const at: Record<string, number> = {};
    for (const on of document.querySelectorAll<HTMLElement>(
      "main button, main a[href], main input, main textarea",
    )) {
      const box = on.getBoundingClientRect();
      if (box.height === 0 || on.closest("nav, .main-mimic")) continue;
      const label =
        on instanceof HTMLInputElement || on instanceof HTMLTextAreaElement
          ? on.labels?.[0]?.textContent
          : on.textContent;
      const name = (on.getAttribute("aria-label") ?? label ?? "").trim();
      // Of several of one name, the first.
      at[name] ??= Math.round(box.top + window.scrollY);
    }
    return at;
  });
}

/** The answer come: all that could be pressed before it is where it was. */
async function stays(
  page: Page,
  answer: () => void,
  come: Locator,
  seen: readonly string[],
): Promise<void> {
  const before = await standing(page);
  for (const name of seen)
    expect(Object.keys(before), "pressed while it is read").toContain(name);
  answer();
  await expect(come).toBeVisible();
  const after = await standing(page);
  const moved = Object.entries(before).filter(
    ([name, top]) => name in after && Math.abs((after[name] ?? 0) - top) > 1,
  );
  expect(moved, "moved under a finger").toEqual([]);
  for (const name of seen) expect(Object.keys(after)).toContain(name);
}

const PAPER = "Вношу продаж з паперу";

for (const waits of [false, true])
  test(`the till: «${PAPER}» stands while the warehouses are read${waits ? ", one of them waiting for its first count" : ""}`, async ({
    page,
  }) => {
    await warehouses(page, (rows) =>
      only(
        fixture.till_location_id,
        fixture.location_id,
      )(rows).map((row) => ({
        ...row,
        awaiting_first_stock: waits && row.id === fixture.location_id,
      })),
    );
    const read = await late(page, /\/stock-locations/);
    await page.goto(launch());
    await openStore(page, "Основний MAIN");
    read.hold();
    await toTill(page);
    await expect(page.getByText("Завантажуємо склади…")).toHaveCount(1);
    await stays(
      page,
      read.free,
      page.getByRole("searchbox", { name: "Знайти модель" }),
      [PAPER],
    );
    await expect(page.getByText(/ще чекає початкових залишків/)).toHaveCount(
      waits ? 1 : 0,
    );
  });

const LINES = "Рядки списку — кожен товар з нового рядка, як написано";
const FORM = ["Вставити текст", "Завантажити файл", LINES, "Ще про список"];

for (const several of [false, true])
  test(`a new list: its form stands while ${several ? "two warehouses are" : "the one warehouse is"} read, and while it is read whether a list waits there`, async ({
    page,
  }) => {
    await warehouses(
      page,
      only(
        fixture.opening_location_id,
        ...(several ? [fixture.location_id] : []),
      ),
    );
    // None waits, whatever the journeys before left.
    await page.route("**/api/v1/snapshots?*status=IN_REVIEW*", (route) =>
      route.fulfill({ json: { items: [], has_more: false } }),
    );
    const places = await late(page, /\/stock-locations/);
    const waiting = await late(page, /\/snapshots\?.*status=IN_REVIEW/);
    await page.goto(launch(fixture.owner_telegram_user_id));
    await openStore(page, "Основний MAIN");
    places.hold();
    await section(page, "Початкові залишки");
    await newList(page);
    waiting.hold();
    await expect(page.getByText("Завантажуємо склади…")).toHaveCount(1);
    const chips = page.getByRole("group", { name: "Склад" }).locator(".chip");
    await stays(
      page,
      places.free,
      several ? chips.first() : page.locator(".opening-place"),
      FORM,
    );
    const asked = page.getByText("Перевіряємо, чи на складі не чекає список…");
    const before = await standing(page);
    if (several) await chips.first().click();
    // Its grey line in sight, no button moved for it.
    await expect(asked).toHaveCount(1);
    await expect(page.locator(".placeholder-line > .skeleton")).toBeVisible();
    expect(await standing(page)).toEqual(before);
    waiting.free();
    await expect(asked).toHaveCount(0);
    expect(await standing(page)).toEqual(before);
  });

test("a new list whose warehouses could not be read says so, its retry reads them", async ({
  page,
}) => {
  await warehouses(page, only(fixture.opening_location_id));
  let refused = true;
  await page.route("**/api/v1/stock-locations?**", async (route) => {
    if (refused) await route.fulfill({ status: 503, json: {} });
    else await route.fallback();
  });
  await page.goto(launch(fixture.owner_telegram_user_id));
  await openStore(page, "Основний MAIN");
  await section(page, "Початкові залишки");
  await newList(page);
  const form = page.getByRole("form", { name: "Новий список" });
  const again = form.getByRole("button", { name: "Спробувати ще раз" });
  await expect(again).toBeVisible();
  refused = false;
  await again.click();
  await expect(form.locator(".opening-place")).toBeVisible();
  await expect(again).toHaveCount(0);
});

test("a delivery: the sizes stand as the selling price comes, «Як надійшов» comes with the sizes", async ({
  page,
}) => {
  const price = await late(page, /\/catalog\/prices/);
  const sizes = await late(page, /\/catalog\/sizes/);
  await page.goto(launch());
  await openStore(page, "Основний MAIN");
  price.hold();
  sizes.hold();
  await section(page, "Приймання");
  // The seed's own model by its whole name: the catalogue's journeys leave
  // one named «Лоран» beside it (CI, #331).
  await receiveModel(page, "Лоран", /^Лоран шоколад 70(?:\.0)? см$/);
  const way = page.getByRole("button", { name: /^Як надійшов/ });
  await expect(page.getByText("Завантажуємо розміри…")).toHaveCount(1);
  await expect(way).toHaveCount(0);
  sizes.free();
  await expect(way).toBeVisible();
  await stays(page, price.free, page.locator(".receive .model-price"), [
    "Більше",
  ]);
});

test("a new order: «Куди» comes under the goods once they are read, and stays", async ({
  page,
}) => {
  const read = await late(page, /\/catalog\/stock-options/);
  await sellsFrom(page, fixture.till_location_id);
  await page.goto(launch());
  await openStore(page, "Основний MAIN");
  await section(page, "Замовлення");
  read.hold();
  await page.getByRole("button", { name: "Нове замовлення" }).first().click();
  await expect(
    page.getByRole("searchbox", { name: "Знайти модель" }),
  ).toBeVisible();
  const post = page.getByRole("button", { name: "Нова пошта" });
  await expect.poll(read.held).toBeGreaterThan(0);
  await expect(post).toHaveCount(0);
  await stays(page, read.free, post, []);
});

test("a stocktake: «Знайшли товар, якого немає в списку» comes once the earlier ones are read", async ({
  page,
}) => {
  await warehouses(page, only(fixture.location_id));
  const read = await late(page, /\/stocktakes\?/);
  await page.goto(launch());
  await openStore(page, "Основний MAIN");
  read.hold();
  await section(page, "Інвентаризація");
  await expect(page.getByText("Завантажуємо інвентаризації…")).toHaveCount(1);
  const found = page.getByRole("button", {
    name: "Знайшли товар, якого немає в списку",
  });
  await expect(found).toHaveCount(0);
  await stays(page, read.free, found, []);
});

test("a return to a supplier: «Примітка» comes under the goods once they are read", async ({
  page,
}) => {
  await warehouses(page, only(fixture.location_id));
  const read = await late(page, /\/catalog\/stock-options/);
  await page.goto(launch(fixture.owner_telegram_user_id));
  await openStore(page, "Основний MAIN");
  await section(page, "Постачальникам");
  read.hold();
  await page
    .getByRole("button", { name: "Повернути товар постачальнику" })
    .first()
    .click();
  await expect(page.getByText("Завантажуємо товари…")).toHaveCount(1);
  const note = page.getByLabel("Примітка (необов’язково)");
  await expect(note).toHaveCount(0);
  await stays(page, read.free, note, []);
});

test("a supplier chosen: «Новий постачальник» comes under the others once they are read", async ({
  page,
}) => {
  const read = await late(page, /\/suppliers\?/);
  await page.goto(launch(fixture.owner_telegram_user_id));
  await openStore(page, "Основний MAIN");
  read.hold();
  await section(page, "Постачальникам");
  await page
    .getByRole("button", { name: "Повернути товар постачальнику" })
    .first()
    .click();
  await page.locator(".supplier-picker").getByRole("button").click();
  const sheet = page.getByRole("dialog", { name: "Постачальник" });
  await expect(sheet.getByText("Завантажуємо постачальників…")).toHaveCount(1);
  const add = sheet.getByRole("button", { name: /Новий постачальник/ });
  await expect(add).toHaveCount(0);
  read.free();
  await expect(add).toBeVisible();
});

test("a warehouse being counted: «Знайшли товар, якого немає в списку» comes once its positions are read", async ({
  page,
}) => {
  await warehouses(page, only(fixture.location_id));
  // One begun, whatever the journeys before left.
  const begun = {
    id: randomUUID(),
    location_id: fixture.location_id,
    location_name: "Склад",
    store_id: fixture.store_id,
    started_by: "Оля",
    started_at: new Date().toISOString(),
    finished_by: null,
    finished_at: null,
    sums: {
      counted_positions: 0,
      unchecked_positions: 3,
      shortage_units: 0,
      shortage_positions: 0,
      surplus_units: 0,
      surplus_positions: 0,
    },
  };
  await page.route("**/api/v1/stocktakes?**", (route) =>
    route.fulfill({ json: { items: [begun], has_more: false } }),
  );
  await page.route("**/api/v1/stocktakes/*/positions?**", (route) =>
    route.fulfill({ json: { items: [], has_more: false } }),
  );
  const read = await late(page, /\/stocktakes\/[^/]+\/positions/);
  await page.goto(launch());
  await openStore(page, "Основний MAIN");
  await section(page, "Інвентаризація");
  read.hold();
  await page.getByRole("button", { name: /^Продовжити/ }).click();
  await expect(page.getByText("Завантажуємо позиції…")).toHaveCount(1);
  const found = page.getByRole("button", {
    name: "Знайшли товар, якого немає в списку",
  });
  await expect(found).toHaveCount(0);
  await stays(page, read.free, found, [
    "Не пораховані 3",
    "Пораховані 0",
  ]);
});
