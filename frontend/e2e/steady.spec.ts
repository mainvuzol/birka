import {
  test,
  expect,
  basketSheet,
  newList,
  openStore,
  pickSupplier,
  receiveModel,
  receiveWay,
  section,
  sellsFrom,
  supplierList,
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
  await tapAt(
    page,
    { x: box.x + box.width / 2, y: box.y + box.height / 2 },
    meanwhile,
    slide,
  );
}

async function tapAt(
  page: Page,
  { x, y }: { x: number; y: number },
  meanwhile: () => Promise<void> = () => Promise.resolve(),
  slide = 0,
): Promise<void> {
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

test("the app scrolls the page under a finger: the size it came down on is pressed", async ({
  page,
}) => {
  await onTheTill(page);
  // Room to scroll, and the page still as the finger comes down.
  await page.evaluate(() => {
    document.body.style.paddingBottom = "900px";
  });
  await tapWhile(page, cell(page, "Лоран шоколад"), async () => {
    await page.evaluate(() => {
      const [first, second] = [
        ...document.querySelectorAll<HTMLElement>("button.size-cell"),
      ];
      window.scrollBy(
        0,
        (second?.getBoundingClientRect().top ?? 0) -
          (first?.getBoundingClientRect().top ?? 0),
      );
    });
    await expect
      .poll(() => page.evaluate(() => window.scrollY))
      .toBeGreaterThan(60);
  });
  await expect(cell(page, "Лоран шоколад").locator(".size-in")).toHaveText(
    "×1",
  );
  await expect(cell(page, "Мілан графіт").locator(".size-in")).toHaveCount(0);
});

test("a finger that came down on nothing presses nothing, though a size comes under it", async ({
  page,
}) => {
  await onTheTill(page);
  const size = await cell(page, "Лоран шоколад").boundingBox();
  if (size === null) throw new Error("No size");
  await moved(page);
  await tapAt(
    page,
    { x: size.x + size.width / 2, y: size.y + 20 },
    async () => {
      await page.evaluate(() => {
        document.querySelector(".tags > div[style]")?.remove();
      });
    },
  );
  await expect(cell(page, "Лоран шоколад")).toBeVisible();
  await expect(tray(page)).toHaveCount(0);
  await expect(page.locator(".size-in")).toHaveCount(0);
  await cell(page, "Лоран шоколад").tap();
  await expect(cell(page, "Лоран шоколад").locator(".size-in")).toHaveText(
    "×1",
  );
});

test("a sheet opened under a finger: nothing behind it is pressed", async ({
  page,
}) => {
  await onTheTill(page);
  await tapWhile(page, cell(page, "Мілан графіт"), async () => {
    await moved(page);
    // As a sheet opened by an answer leaves the page (`Sheet.tsx`).
    await page.evaluate(() => {
      document.getElementById("root")?.setAttribute("inert", "");
    });
  });
  await page.evaluate(() => {
    document.getElementById("root")?.removeAttribute("inert");
  });
  await expect(cell(page, "Мілан графіт")).toBeVisible();
  await expect(tray(page)).toHaveCount(0);
});

test("a field pressed while the page moves keeps the cursor, never the button that came under the finger", async ({
  page,
}) => {
  await onTheTill(page);
  const search = page.getByRole("searchbox", { name: "Знайти модель" });
  await search.evaluate((field) => {
    (field as HTMLElement).blur();
  });
  await tapWhile(page, search, async () => {
    await page.evaluate(() => {
      const late = document.createElement("div");
      late.style.height = "80px";
      document.querySelector("main")?.prepend(late);
    });
  });
  // The phone's own mouse events, had they come.
  await page.waitForTimeout(100);
  await expect(search).toBeFocused();
});

test("the keyboard let go, the menu comes back over the size just pressed: it goes in the basket", async ({
  page,
}) => {
  await onTheTill(page);
  const menu = page.getByRole("navigation", { name: "Розділи" });
  const search = page.getByRole("searchbox", { name: "Знайти модель" });
  const place = await menu.boundingBox();
  if (place === null) throw new Error("No menu");
  await search.tap();
  // The keyboard comes up: what is seen of the screen is shorter.
  await page.evaluate(() => {
    const view = window.visualViewport;
    if (!view) return;
    Object.defineProperty(view, "height", {
      configurable: true,
      get: () => 400,
    });
    view.dispatchEvent(new Event("resize"));
  });
  await expect(menu).toHaveCount(0);
  // Room for the app to bring the search to the top, which it does once more
  // half a second later: a page that runs is the phone's to judge.
  await page.evaluate(() => {
    document.body.style.paddingBottom = "1200px";
  });
  await page.waitForTimeout(700);
  // The first size where the menu was.
  const size = cell(page, "Лоран шоколад");
  await size.evaluate((on, top) => {
    const late = document.createElement("div");
    late.style.height = `${String(top - on.getBoundingClientRect().top)}px`;
    on.closest(".tags")?.prepend(late);
  }, place.y);
  await page.waitForTimeout(200);
  const box = await size.boundingBox();
  const middle = (box?.y ?? 0) + (box?.height ?? 0) / 2;
  expect(middle).toBeGreaterThan(place.y);
  expect(middle).toBeLessThan(place.y + place.height);
  await tapWhile(page, size, () => Promise.resolve());
  await expect(size.locator(".size-in")).toHaveText("×1");
  await expect(menu).toBeVisible();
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

test("a delivery: «Як надійшов» comes under the models found once they are read, at every search", async ({
  page,
}) => {
  const read = await late(page, /\/catalog\/receivable-variants/);
  await page.goto(launch());
  await openStore(page, "Основний MAIN");
  await section(page, "Приймання");
  const way = page.getByRole("button", { name: /^Як надійшов/ });
  await expect(way).toBeVisible();
  await expect(page.getByText("Завантажуємо склади…")).toHaveCount(0);
  read.hold();
  await page.getByRole("searchbox", { name: "Пошук у каталозі" }).fill("Лоран");
  await expect.poll(read.held).toBe(1);
  await expect(way).toHaveCount(0);
  await stays(page, read.free, way, []);
  const model = page.getByRole("radio", {
    name: /^Лоран шоколад 70(?:\.0)? см$/,
  });
  await expect(model).toBeVisible();
});

test("the returns to suppliers: «Список постачальників» stands over them, under the supplier's field — there while they are read, and where it stood once they are and with another supplier chosen", async ({
  page,
}) => {
  const asked = /\/supplier-returns\?/;
  const over = "Список постачальників";
  // One supplier to choose, and nothing of theirs.
  const supplier = {
    id: randomUUID(),
    name: "Текстиль-Контакт, фабрика верхнього одягу",
    phone: null,
  };
  await page.route(
    (url) => url.pathname.endsWith("/api/v1/suppliers"),
    (route) =>
      route.request().method() === "GET"
        ? route.fulfill({ json: [supplier] })
        : route.fallback(),
  );
  await page.route(
    (url) =>
      asked.test(url.pathname + url.search) &&
      url.searchParams.has("supplier_id"),
    (route) => route.fulfill({ json: { items: [], has_more: false } }),
  );
  const first = await late(page, asked);
  await page.goto(launch(fixture.owner_telegram_user_id));
  await openStore(page, "Основний MAIN");
  first.hold();
  await section(page, "Постачальникам");
  await expect.poll(first.held).toBeGreaterThan(0);
  const reading = page.getByText("Завантажуємо повернення…");
  const way = page.getByRole("button", { name: over });
  const top = async (): Promise<number> => (await way.boundingBox())?.y ?? -1;
  // Not yet read: the ways are there, both, and take a finger.
  await expect(reading).toHaveCount(1);
  await expect(way).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Позичене й під реалізацію" }),
  ).toBeVisible();
  await way.click({ trial: true });
  const stood = await top();
  // The filter's own field, whatever a supplier is named.
  const filter = page.locator(".supplier-returns > .supplier-picker");
  expect(stood, "under the supplier's field").toBeGreaterThan(
    (await filter.boundingBox())?.y ?? Infinity,
  );
  // Read: where it stood, and over what was read.
  first.free();
  await expect(reading).toHaveCount(0);
  expect(Math.abs((await top()) - stood), "once read").toBeLessThanOrEqual(1);
  // Another supplier, read anew — the key of the read is the supplier, and
  // nothing of the old read is kept: there meanwhile, where it stood.
  const second = await late(page, /[?&]supplier_id=/);
  second.hold();
  await pickSupplier(page, supplier.name, { of: filter });
  await expect.poll(second.held).toBeGreaterThan(0);
  await expect(reading).toHaveCount(1);
  await expect(way).toBeVisible();
  expect(
    Math.abs((await top()) - stood),
    "while another supplier's are read",
  ).toBeLessThanOrEqual(1);
  second.free();
  await expect(reading).toHaveCount(0);
  expect(
    Math.abs((await top()) - stood),
    "with another supplier's read",
  ).toBeLessThanOrEqual(1);
  // Nothing of theirs: the blank mark's words, under the ways.
  const none = page.getByText(/цей магазин ще нічого не повертав\.$/);
  await expect(none).toBeVisible();
  expect((await none.boundingBox())?.y ?? -1, "over what is read").toBeGreaterThan(
    stood,
  );
  // And it leads where it says.
  await way.click();
  await expect(page.getByRole("heading", { name: over })).toBeVisible();
});

// «Накладні» keeps its way under the invoices: over them it would take the
// third tag off a 390 × 844 screen, where the total and three were decided
// to fit (2026-12-26; the place is the user's to choose).
test("the invoices: «Накладні магазинів, що не працюють» comes under them once they are read", async ({
  page,
}) => {
  const read = await late(page, /\/supplier-invoices\?/);
  await page.goto(launch(fixture.owner_telegram_user_id));
  await openStore(page, "Основний MAIN");
  read.hold();
  await section(page, "Накладні");
  await expect.poll(read.held).toBeGreaterThan(0);
  const way = page.getByRole("button", {
    name: "Накладні магазинів, що не працюють",
  });
  await expect(way).toHaveCount(0);
  await stays(page, read.free, way, []);
});

/** A sale as `GET /sales` lists it, `ago` minutes old, `back` of its one
 * coat come back already. */
const soldOnce = (name: string, ago: number, back = 0): object => ({
  id: randomUUID(),
  store_id: fixture.store_id,
  store_name: "Основний",
  sold_at: new Date(Date.now() - ago * 60_000).toISOString(),
  currency_code: "UAH",
  total: "3000.00",
  paid_in_parts: false,
  outage: null,
  items: [
    {
      id: randomUUID(),
      display_name: name,
      size: "M",
      source_location_id: fixture.till_location_id,
      quantity: 1,
      final_unit_price: "3000.00",
      line_total: "3000.00",
      refunded: back,
      back_to_sold_from: true,
    },
  ],
});

test("a return: «Шукати там» comes under the sales once they are read, at every search", async ({
  page,
}) => {
  // The store's sales are the journey's own, and the search finds the same
  // three: only the offer is new once it is read. By the server's own
  // lists the journey stood on what other files had sold that day — on a
  // fresh seed nothing, the offer inside the blank tag and no sale over it;
  // after a file that sold «Лоран», a sale at another place in the search's
  // answer, taken for a row the offer had moved (2026-12-26).
  const sales = [
    soldOnce("Лоран шоколад", 5),
    soldOnce("Лоран графіт", 25),
    // All come back: a row that is no button, the last over the offer.
    soldOnce("Лоран шоколад", 45, 1),
  ];
  await page.route(/\/api\/v1\/sales\?/, (route) =>
    route.request().method() === "GET"
      ? route.fulfill({ json: { sales, has_more: false } })
      : route.fallback(),
  );
  const read = await late(page, /\/sales\?.*q=/);
  await page.goto(launch());
  await openStore(page, "Основний MAIN");
  await toTill(page);
  await page.getByRole("button", { name: "Повернути", exact: true }).click();
  const pressed = page.getByRole("button", {
    name: /^Оформити повернення: Лоран /,
  });
  await expect(pressed).toHaveCount(2);
  const first = (await pressed.first().getAttribute("aria-label")) ?? "";
  read.hold();
  const there = page.getByRole("button", { name: "Шукати там" });
  await page.getByRole("searchbox", { name: "Що повертають?" }).fill("Лоран");
  await expect.poll(read.held).toBeGreaterThan(0);
  await expect(there).toHaveCount(0);
  // The sales stand while they are looked for, and where they stood after.
  await stays(page, read.free, there, [first]);
  await expect(pressed).toHaveCount(2);
  // Under the last of them.
  const last = await page.locator("main .sale-row").last().boundingBox();
  expect(last, "the sale all come back").not.toBeNull();
  expect((await there.boundingBox())?.y ?? -1).toBeGreaterThanOrEqual(
    (last?.y ?? 0) + (last?.height ?? 0) - 1,
  );
});

test("suppliers looked for: the search stands as they come and at every letter", async ({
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
  // Risen.
  await sheet.evaluate((on) =>
    Promise.all(on.getAnimations().map((each) => each.finished)),
  );
  const search = sheet.getByRole("searchbox", { name: "Пошук постачальника" });
  const top = async (): Promise<number> =>
    Math.round((await search.boundingBox())?.y ?? -1);
  const before = await top();
  read.free();
  await expect(
    sheet.getByRole("button", { name: /Новий постачальник/ }),
  ).toBeVisible();
  expect(await top(), "as they come").toBe(before);
  await search.fill("немає такого постачальника");
  await expect(sheet.getByText(/^Нічого не знайшли за/)).toBeVisible();
  expect(await top(), "as it is typed").toBe(before);
});

test("suppliers looked for in «Як надійшов», their list in place: that sheet at its full height too, the same with them found and with none", async ({
  page,
}) => {
  await page.goto(launch(fixture.owner_telegram_user_id));
  await openStore(page, "Основний MAIN");
  await section(page, "Приймання");
  const sheet = await receiveWay(page);
  const height = async (): Promise<number> =>
    Math.round((await sheet.boundingBox())?.height ?? -1);
  // Risen, and as high as what it holds.
  await sheet.evaluate((on) =>
    Promise.all(on.getAnimations().map((each) => each.finished)),
  );
  const own = await height();
  await sheet
    .getByRole("button", { name: "Під реалізацію", exact: true })
    .click();
  const list = await supplierList(page, { inside: sheet });
  const search = list.getByRole("searchbox", { name: "Пошук постачальника" });
  await expect(
    list.getByRole("button", { name: /Новий постачальник/ }),
  ).toBeVisible();
  // The sheet's most, 92 % of the screen: the list's own sheet stands so,
  // and this one did only by a rule an older Android web view dropped
  // (2026-12-26).
  const full = await sheet.evaluate(
    (on) => (on.parentElement?.getBoundingClientRect().height ?? 0) * 0.92,
  );
  const listed = await height();
  expect(listed).toBeGreaterThan(own);
  expect(Math.abs(listed - full)).toBeLessThanOrEqual(1);
  await search.fill("немає такого постачальника");
  await expect(list.getByText(/^Нічого не знайшли за/)).toBeVisible();
  expect(await height(), "as it is typed").toBe(listed);
  // The list shut again: the sheet as high as what it holds, as before.
  await sheet.getByRole("button", { name: /^Постачальник / }).click();
  await expect(list).toHaveCount(0);
  await expect.poll(height).toBeLessThan(listed);
});
