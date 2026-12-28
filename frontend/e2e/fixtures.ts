import { expect, test as base } from "@playwright/test";
import type {
  APIRequest,
  BrowserContext,
  Locator,
  Page,
  Request,
  Route,
} from "@playwright/test";
import { randomUUID } from "node:crypto";
import { icons } from "../src/shared/icons";

/**
 * Playwright's `test`, except that:
 *
 * - a test's pages close only once the route handlers it installed have
 *   answered. The app keeps talking after a test's last assertion — a sale,
 *   once written down, reads the shelf again. A handler still busy with that
 *   request when the context closes finds its fetched response disposed, and
 *   the error lands on a test that passed. So the handlers are unrouted,
 *   waiting for any still running, before the context goes.
 * - an error the page did not catch fails the test, even when every assertion
 *   passed: on a seller's phone it would break the screen or be lost unseen.
 *   A journey that breaks a screen on purpose says so with
 *   `test.use({ pageErrorsExpected: true })`.
 * - a navigation Safari's engine lost of its own accord is asked for once
 *   more (`patient`).
 */
export const test = base.extend<{ pageErrorsExpected: boolean }>({
  pageErrorsExpected: [false, { option: true }],
  context: async ({ context, pageErrorsExpected }, use) => {
    const uncaught: string[] = [];
    const watch = (page: Page): void => {
      patient(page);
      onTheWay.set(page, asked(page));
      page.on("pageerror", (error) => {
        // Safari's engine alone names so a request cut by leaving the page.
        // With its name: the driver cuts the words at their first colon, the
        // address's own, and the message alone never matched (2026-12-25).
        const said = `${error.name}:${error.message}`;
        if (/^Fetch API cannot load \S+ due to access control/.test(said))
          return;
        uncaught.push(error.stack ?? error.message);
      });
    };
    context.pages().forEach(watch);
    context.on("page", watch);
    await use(context);
    await unrouted(context, ...context.pages());
    if (!pageErrorsExpected && uncaught.length > 0)
      throw new Error(
        `The page threw and nothing caught it:\n${uncaught.join("\n")}`,
      );
  },
});

export { expect } from "@playwright/test";

/**
 * A page that asks once more for a navigation Safari's engine lost of its
 * own accord. The engine says «WebKit encountered an internal error» now
 * and then, and the same address opens at the next asking. The night's run
 * tells a journey again when it fails; a day told in one piece (cash.spec.ts,
 * «Оля»'s day) cannot be told twice on one database, and one navigation
 * lost in it failed the night of 2026-12-27. Any other failure, and a
 * second loss, are the journey's.
 */
export function patient(page: Pick<Page, "goto">): void {
  const go = page.goto.bind(page);
  page.goto = async (url, options) => {
    try {
      return await go(url, options);
    } catch (error) {
      if (!/WebKit encountered an internal error/.test(String(error)))
        throw error;
      return go(url, options);
    }
  };
}

/**
 * Every route of theirs taken off, the reads still on their way waited for —
 * five seconds at most. In Safari's engine one the page let go is never
 * answered, and a journey that had passed ran into its own time limit
 * waiting for it (2026-12-23).
 *
 * One route of nobody's is put on at once: with none left, the first read
 * answered takes the driver's hand off the others, and theirs then failed
 * with «Route is already handled» — any journey ending on two reads could,
 * now and then (2026-12-25).
 */
export async function unrouted(
  ...routed: (Page | BrowserContext)[]
): Promise<void> {
  await Promise.race([
    Promise.all(
      routed.flatMap((each) => [
        each.unrouteAll({ behavior: "wait" }),
        each.route("**/nobody-asks-for-this", (route) => route.abort()),
      ]),
    ),
    new Promise((done) => setTimeout(done, 5_000)),
  ]);
}

/** What each page has asked for and not been answered yet. */
const onTheWay = new WeakMap<Page, Set<Request>>();

function asked(page: Page): Set<Request> {
  const going = new Set<Request>();
  page.on("request", (request) => {
    // Another page opened: what this one asked for is let go.
    if (request.isNavigationRequest() && request.frame() === page.mainFrame())
      going.clear();
    going.add(request);
  });
  const over = (request: Request): void => {
    going.delete(request);
  };
  page.on("requestfinished", over);
  page.on("requestfailed", over);
  return going;
}

/**
 * Nothing on its way, nor asked by what came: before a journey takes the
 * server away, or counts what is asked from then on. Never the page's own
 * «networkidle»: once idle, it is idle for good, and the wait is none (3 of
 * 30 failed on a busy laptop, 2026-12-23).
 */
export async function quiet(page: Page): Promise<void> {
  await still(() => onTheWay.get(page)?.size ?? 0, 10_000);
}

async function still(going: () => number, timeout: number): Promise<void> {
  await expect(async () => {
    expect(going()).toBe(0);
    await new Promise((done) => setTimeout(done, 150));
    expect(going()).toBe(0);
  }).toPass({ timeout });
}

/**
 * What `route` asks is the last thing on its way: to be lost after all else
 * was answered. An answer that comes after a loss is the server back, and
 * the phone takes away the words of the outage, or asks again by itself
 * (ADR-0013 §4.3), before the journey looks or presses (2026-12-25). What a
 * journey itself holds back is not waited for long.
 */
export async function alone(route: Route): Promise<void> {
  const own = route.request();
  const going = onTheWay.get(own.frame().page());
  await still(
    () => [...(going ?? [])].filter((each) => each !== own).length,
    3_000,
  ).catch(() => undefined);
}

/** The server did what `route` asks, and its answer was lost. */
export async function lose(route: Route): Promise<void> {
  await route.fetch();
  await alone(route);
  await route.abort("failed");
}

/** A tapped button takes the cursor everywhere but in Safari. */
export const TAP_TAKES_CURSOR = process.env.BIRKA_E2E_ENGINE !== "webkit";

/** The key that goes on to the next button: Safari's own Tab stops at the
 * fields alone, and Option's goes on, on a Mac. */
export const NEXT =
  !TAP_TAKES_CURSOR && process.platform === "darwin"
    ? "Alt+Tab"
    : "Tab";

/** What the app puts on the clipboard, written down as it goes: Safari never
 * lets a journey read it back, and Chrome lets it be written only once it is
 * told to. */
export async function watchClipboard(
  page: Page,
): Promise<() => Promise<string | null>> {
  if (TAP_TAKES_CURSOR)
    await page.context().grantPermissions(["clipboard-write"]);
  await page.addInitScript(() => {
    Object.assign(window, { copied: null });
    // None on the blank page before the app.
    if (typeof Clipboard === "undefined") return;
    const { value: write } = Object.getOwnPropertyDescriptor(
      Clipboard.prototype,
      "writeText",
    ) as { value: (this: Clipboard, text: string) => Promise<void> };
    Clipboard.prototype.writeText = async function (text: string) {
      await write.call(this, text);
      Object.assign(window, { copied: text });
    };
  });
  return () =>
    page.evaluate(() => (window as { copied?: string | null }).copied ?? null);
}

/**
 * `path`'s reads held from now until the answer returned is called — or ten
 * seconds, should the journey fail before it answers: no read is left
 * hanging as it ends (money task list after stage 2, P1-3).
 */
export async function holdReads(page: Page, path: string): Promise<() => void> {
  let answer = (): void => undefined;
  const held = new Promise<void>((resolve) => {
    answer = resolve;
    setTimeout(resolve, 10_000);
  });
  await page.route(`**/api/v1/${path}?**`, async (route) => {
    await held;
    await route.fallback();
  });
  return answer;
}

/** The words in `scope` drawn under 14 px — the floor for reading (spec §4;
 * money task list after stage 2, P2-4) — but the 13/700 capitals' labels,
 * a table's column heads and a large sum's own «,00» and «грн»; what is
 * not seen (a place while read, words for a reader alone) is not read. */
export async function under14(scope: Locator): Promise<string[]> {
  return scope.evaluate((root) => {
    const small: string[] = [];
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const text = node.textContent?.trim();
      const parent = node.parentElement;
      if (!text || !parent) continue;
      if (
        parent.closest(
          ".t-label, thead, .visually-hidden, .placeholder, .sum-kop, .sum-unit",
        )
      )
        continue;
      const style = getComputedStyle(parent);
      if (style.visibility === "hidden" || parent.getClientRects().length === 0)
        continue;
      const size = parseFloat(style.fontSize);
      if (size < 14) small.push(`${text} (${String(size)})`);
    }
    return small;
  });
}

/**
 * A result just shown lets its press's second half go for 0.7 s — a tap on
 * its dock or the menu, Telegram's MainButton (audit 2026-11-20, frame
 * P1-1). A click waits it out by itself: its target takes no tap meanwhile.
 * Telegram's MainButton, pressed by a message, is let go: waited out here.
 */
export async function resultTakesPresses(page: Page): Promise<void> {
  await expect(page.locator("html")).not.toHaveAttribute("data-carried");
}

/**
 * The 0.7 s a result lets its press's second half go, caught as it begins,
 * frame by frame — what follows comes within them, however slow the
 * machine. `at` given: a tap there lands on the result's dock or the menu.
 */
export async function resultJustStood(
  page: Page,
  at?: { x: number; y: number },
): Promise<void> {
  await page.waitForFunction(
    (point) =>
      document.documentElement.hasAttribute("data-carried") &&
      (point === null ||
        document
          .elementFromPoint(point.x, point.y)
          ?.closest(".result-dock, nav.tab-bar") != null),
    at ?? null,
    { polling: "raf" },
  );
}

/**
 * A kept command's `check` pressed — unless the phone, answered meanwhile by
 * another read, asked again by itself first (ADR-0013 §4.3): either way the
 * same attempt, and then `settled` is said. As `checked` in «Моделі»'s
 * journeys (CI, 2026-12-17).
 */
export async function checkKept(
  check: Locator,
  settled: Locator,
): Promise<void> {
  const pressed = check.click().catch(() => undefined);
  await Promise.race([pressed, settled.waitFor()]);
  await expect(settled).toBeVisible();
}

/** The banner of a command kept on the phone, under its `heading`, says
 * what waits for it, as the till's does (sale-slice TZ, P2-2). */
export async function waitsFor(page: Page, heading: RegExp): Promise<void> {
  await expect(
    page.locator("section.notice", {
      has: page.getByRole("heading", { name: heading }),
    }),
  ).toContainText("Поки чекаємо, інші дії недоступні.");
}

/** The count's question «Закрити касу: у касі …?» (spec S27; «Усе на
 * бірці» sections task list, P1-2), once it takes taps: a tap sooner than
 * 0.7 s after «Закрити касу» is let go as a double tap's second half. */
export async function closeSheet(page: Page): Promise<Locator> {
  const sheet = page.getByRole("dialog", { name: /^Закрити касу: у касі / });
  await expect(sheet).toHaveAttribute("data-ready", "");
  return sheet;
}

/** «Так, закрити», pressed as a person presses it: the sum read first in
 * the sheet «Закрити касу» opened — the sheet's own button, or Telegram's
 * MainButton where it is. */
export async function confirmClose(page: Page): Promise<void> {
  const sheet = await closeSheet(page);
  const yes = sheet.getByRole("button", { name: "Так, закрити" });
  if ((await yes.count()) > 0) {
    await yes.click();
    return;
  }
  // Inside Telegram, its MainButton: the sheet draws none of its own.
  await page.evaluate(() => {
    window.dispatchEvent(
      new MessageEvent("message", {
        data: JSON.stringify({ eventType: "main_button_pressed" }),
        source: window.parent,
      }),
    );
  });
}

/** «Видати з каси» or «Внести в касу», a sheet over «Каса» or the count
 * (spec §6.29; «Усе на бірці» sections task list, P1-1), once it takes
 * taps. */
export async function moveSheet(
  page: Page,
  title: "Видати з каси" | "Внести в касу",
): Promise<Locator> {
  const sheet = page.getByRole("dialog", { name: title });
  await expect(sheet).toHaveAttribute("data-ready", "");
  return sheet;
}

/** A sum of the server's, «1850.00», as the app writes it: «1 850,00 грн»,
 * thousands apart by a no-break space, and «грн» too (sale-slice TZ, P2-1;
 * «Усе на бірці» task list, P0-1). */
export function grn(sum: string): string {
  const [whole = "0", fraction = "00"] = sum.split(".");
  return `${whole.replace(/\B(?=(\d{3})+$)/g, "\u00a0")},${fraction.padEnd(2, "0")}\u00a0грн`;
}

/** The day's first word on «Сьогодні»'s line: «Четвер, 22 жовтня». */
const weekday = "(Неділя|Понеділок|Вівторок|Середа|Четвер|П’ятниця|Субота)";

/**
 * Into a store's workspace. A person with one store is taken into it as the
 * app opens (redesign P0-1); with two or more, the door asks «Де ви
 * сьогодні?» (spec S06; «Усе на бірці» task list, P1-4), and this presses
 * the store's tag, named by its name and code. It waits for whichever
 * comes: the door, the workspace's sections, or the blank tag of a store
 * that does not trade.
 */
export async function openStore(
  page: Page,
  name: string | RegExp,
): Promise<void> {
  const choice = page.getByRole("button", { name });
  await expect(
    choice
      .or(page.getByRole("navigation", { name: "Розділи" }))
      // A store that does not trade: its blank tag, «Магазин …» its
      // title (stage 2, admin task list, P1-1) — not the door's or the
      // sign-in's «Спробувати ще раз» (review).
      .or(
        page
          .locator(".blank-tag")
          .filter({
            has: page.getByRole("heading", { name: /^Магазин /, level: 1 }),
          })
          .getByRole("button", { name: "Спробувати ще раз", exact: true }),
      )
      .first(),
  ).toBeVisible();
  if (!(await choice.isVisible())) return;
  // Asked at the door, whatever was chosen before (В6).
  await expect(
    page.getByRole("heading", { name: "Де ви сьогодні?", level: 1 }),
  ).toBeVisible();
  // The store chosen is the store opened: its name heads the line under
  // the screen's title, «{Магазин} · {Ім’я}» (redesign P1-6; «Усе на
  // бірці» task list, P0-4) — on «Сьогодні», the day of every store, the
  // day heads it (P0-6).
  const label = (await choice.innerText()).split("\n")[0]?.trim() ?? "";
  const named = label.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  await choice.click();
  // «Ще» itself names no store under its title (audit 2026-11-15, frame
  // P2-1): whoever has no other section opens on it, the store its row
  // «Змінити магазин»'s value.
  const row = page
    .getByRole("navigation", { name: "Ще" })
    .getByRole("button", { name: new RegExp(`^Змінити магазин ${named}`) });
  await expect(storeLine(page).or(row).first()).toBeVisible();
  if (await row.isVisible()) {
    await expect(storeLine(page)).toHaveCount(0);
    return;
  }
  await expect(storeLine(page)).toHaveText(
    new RegExp(`^(${named}|${weekday}, \\d+ \\S+) · `),
  );
}

/** The bottom menu's tabs, each for whoever may open it; every other place
 * is under «Ще» («Усе на бірці» task list, P0-4). «Повернення» is
 * «Продаж»'s other way (navigation task list, P0-1); «Каса» is a tab for
 * whoever reads no report, a row of «Гроші» for whoever does. */
const tabs = ["Продаж", "Замовлення", "Каса"];

/** The screens «Гроші» opens for whoever has it, by the way to each there
 * («Усе на бірці» sections task list, P0-7): «Каса · {магазин}», the report's
 * row, the open store's line of the suppliers' place. */
const fromMoney: Record<string, (page: Page) => Locator> = {
  Каса: (page) =>
    page
      .getByRole("navigation", { name: "Гроші" })
      .getByRole("button", { name: /^Каса · / }),
  "Звіт про продажі": (page) =>
    page
      .getByRole("navigation", { name: "Гроші" })
      .getByRole("button", { name: "Звіт про продажі" }),
  // The open store's line: «Накладні» read it alone (money task list after
  // stage 2, P1-2).
  Накладні: (page) =>
    page
      .getByRole("article", { name: "Ви винні постачальникам" })
      .getByRole("button", { name: /^Накладні магазину / }),
};

/** «Ще»'s rows by the screen they open, where a journey still calls it by
 * its old name: «Приймання» is «Прийшов товар» (sections task list,
 * P1-4). */
const rows: Record<string, string> = {
  Приймання: "Прийшов товар",
};

/** A row of «Ще» by its label: what waits there is read after it — «Брак
 * 2 очікують перевірки», «Покупці ніхто не винен» («Усе на бірці» task
 * list, P1-5). */
export function rowNamed(label: string): RegExp {
  return new RegExp(`^${label.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}( |$)`);
}

/** «Товар і каталог»'s screens: a list of their own for whoever has two of
 * them or more. */
const catalogue = ["Перевірка каталогу", "Моделі", "Початкові залишки"];

/** The line under a store's screen's title, «{Магазин} · {Ім’я}» (spec
 * §6.2; «Усе на бірці» task list, P0-4): the shown screen's — an order's
 * card is kept, hidden, under its step's screen. */
export function storeLine(page: Page): Locator {
  return page.locator(".store-line > p").filter({ visible: true });
}

/** Every press from now on: a finger's, typing not counted — a path's
 * taps, as the hot-path budget counts them. */
export async function countTaps(page: Page): Promise<() => Promise<number>> {
  await page.evaluate(() => {
    const host = window as unknown as { taps: number };
    host.taps = 0;
    document.addEventListener(
      "pointerdown",
      () => {
        host.taps += 1;
      },
      true,
    );
  });
  return () =>
    page.evaluate(() => (window as unknown as { taps: number }).taps);
}

/**
 * The till, as whoever reads the report reaches it as Бірка opens: on
 * «Сьогодні» first (owner decision, 2026-10-26, В3; «Усе на бірці» task
 * list, P0-6), then «Продаж». Whoever opened anywhere else stays there.
 */
export async function toTill(page: Page): Promise<void> {
  const today = page.getByRole("heading", { name: "Сьогодні", exact: true });
  await expect(today.or(menu(page)).first()).toBeVisible();
  // A kept operation turns to its own tab after the first frame: the screen
  // is read once it has.
  await page.evaluate(
    () =>
      new Promise((done) =>
        requestAnimationFrame(() => requestAnimationFrame(done)),
      ),
  );
  if (await today.isVisible())
    await menu(page)
      .getByRole("button", { name: "Продаж", exact: true })
      .click();
}

/**
 * A model's detail (spec S23; «Усе на бірці» sections task list, P0-6):
 * the till, its search settled on `query`, and the model's name on its
 * tag — «Показати ще» read until the tag is listed.
 */
export async function openModel(
  page: Page,
  query: string,
  name: string | RegExp,
): Promise<void> {
  await toTill(page);
  const answered = page.waitForResponse(
    (response) =>
      response.url().includes("/catalog/stock-options?") &&
      new URL(response.url()).searchParams.get("query") === query,
  );
  await page.getByRole("searchbox", { name: "Знайти модель" }).fill(query);
  await answered;
  const open = page
    .getByRole("group", { name, exact: typeof name === "string" })
    .locator("button.model-open")
    .first();
  const more = page.getByRole("button", { name: "Показати ще" });
  while (!(await open.isVisible()) && (await more.isVisible())) {
    await more.click();
    await expect(
      open.or(more.and(page.locator("button:enabled"))).first(),
    ).toBeVisible();
  }
  await open.click();
  await expect(
    page.getByRole("heading", {
      level: 1,
      name,
      exact: typeof name === "string",
    }),
  ).toBeVisible();
}

/** One cell of a model's grid: a size's units at a warehouse, «total» for
 * «Разом»; `held`, its row of «з них у резерві». */
export function gridCell(
  page: Page,
  locationId: string,
  sizeId: string,
  held = false,
): Locator {
  return page.locator(
    `table.size-grid tr[data-${held ? "held" : "location"}="${locationId}"] td[data-size="${sizeId}"]`,
  );
}

/** What a model's grid shows in a cell, «·» read as none. */
export async function units(cell: Locator): Promise<number> {
  return Number(/\d+/.exec((await cell.textContent()) ?? "")?.[0] ?? "0");
}

/** The bottom menu (spec §6.2; «Усе на бірці» task list, P0-4). */
export function menu(page: Page): Locator {
  return page.getByRole("navigation", { name: "Розділи" });
}

/** The workspace's sections (redesign P1-6): the menu, and «Ще»'s own
 * screen — or «Товар і каталог»'s — while it is open (navigation task
 * list, P0-4). */
export function sections(page: Page): Locator {
  return page.getByRole("navigation", {
    name: /^(Розділи|Ще|Товар і каталог)$/,
  });
}

/**
 * «Ще»'s screen opened, if it is not already: every section but the
 * counter's is on it, by groups. A section looked for while it is not open
 * is never found, so a journey that says one is absent, or disabled, opens
 * it first.
 */
export async function more(page: Page): Promise<void> {
  const screen = page.getByRole("heading", { name: "Ще", exact: true });
  if (!(await screen.isVisible()))
    await menu(page)
      .getByRole("button", { name: /^Ще( — є що перевірити)?$/ })
      .click();
  await expect(screen).toBeVisible();
}

/**
 * The app comes back to the screen — Telegram opened again, the phone
 * unlocked: every read that may be old is asked again. It is how a list is
 * read again, as no screen has «Оновити» by its title (audit 2026-11-13;
 * chosen in chat 2026-11-15).
 */
export async function comeBack(page: Page): Promise<void> {
  // As a browser fires it: on the document, bubbling to the window.
  await page.evaluate(() => {
    document.dispatchEvent(new Event("visibilitychange", { bubbles: true }));
  });
}

/** «Змінити магазин», on the workspace's line of any screen of a store
 * («Усе на бірці» task list, P0-4) but «Ще» itself, where it is a row
 * (audit 2026-11-15, frame P2-1). */
export async function changeStore(page: Page): Promise<void> {
  await page
    .locator(".store-line")
    .getByRole("button", { name: "Змінити магазин" })
    .click();
}

/**
 * The till's ways under its heading, «Продати · Повернути · Внесок», by
 * whichever of them this person has (navigation task list, P0-1; «Усе на
 * бірці» task list, P0-3): named for a reader by the ways it holds.
 */
export function tillWays(page: Page): Locator {
  return page.getByRole("group", {
    name: /^(Продаж|Повернення)(, повернення)? або (повернення|внесок)$/,
  });
}

/**
 * A section opened as a person opens it: a tab of the menu — and its way
 * under it — any other from «Ще», by its row, or «Товар і каталог»'s.
 */
export async function section(page: Page, name: string): Promise<void> {
  if (name === "Повернення") {
    // «Продаж», then «Повернути» — for whoever only takes returns,
    // «Продаж» opens them, with no switch.
    await sections(page)
      .getByRole("button", { name: "Продаж", exact: true })
      .click();
    await expect(
      page.getByRole("heading", { name: "Продаж", exact: true }),
    ).toBeVisible();
    const back = tillWays(page).getByRole("button", {
      name: "Повернути",
      exact: true,
    });
    if ((await back.count()) > 0) await back.click();
    // The till's heading stays; the field says the place («Усе на бірці»
    // task list, P1-3).
    await expect(
      page.getByRole("searchbox", { name: "Що повертають?" }),
    ).toBeVisible();
    return;
  }
  if (
    name === "Залишки" ||
    name === "Приймання" ||
    name === "Брак" ||
    name === "Інвентаризація"
  ) {
    // «Ще» › «Товар», then the row asked for (P0-4).
    await more(page);
    await page
      .getByRole("navigation", { name: "Ще" })
      .getByRole("button", { name: rowNamed(rows[name] ?? name) })
      .click();
    await expect(
      page.getByRole("heading", { name: rows[name] ?? name, exact: true }),
    ).toBeVisible();
    return;
  }
  if (name === "+ Нове замовлення") {
    // Beside «Замовлення»'s title, said in words (P0-2; stage 2, orders
    // task list, P1-4).
    await section(page, "Замовлення");
    await page
      .locator(".screen-title")
      .getByRole("button", { name: "Нове замовлення", exact: true })
      .click();
    return;
  }
  const tab = menu(page).getByRole("button", { name, exact: true });
  if (tabs.includes(name) && (await tab.count()) > 0) {
    await tab.click();
    return;
  }
  const money = menu(page).getByRole("button", { name: "Гроші", exact: true });
  const way = fromMoney[name];
  if (way && (await money.count()) > 0) {
    const title = page.getByRole("heading", { name: "Гроші", exact: true });
    if (!(await title.isVisible())) await money.click();
    // Its sums come as it opens and push the rows down: a tap sent at that
    // very moment lands beside the row, on a busy machine one in thirty.
    await expect(async () => {
      if (await title.isVisible()) await way(page).click({ timeout: 2_000 });
      await expect(title).toBeHidden({ timeout: 2_000 });
    }).toPass({ timeout: 15_000 });
    return;
  }
  await more(page);
  if (catalogue.includes(name)) {
    const group = page
      .getByRole("navigation", { name: "Ще" })
      .getByRole("button", { name: /^Товар і каталог/ });
    if ((await group.count()) > 0) await group.click();
  }
  await page
    .getByRole("navigation", { name: /^(Ще|Товар і каталог)$/ })
    .getByRole("button", { name: rowNamed(name) })
    .click();
}

/** The server's own failure's number, as `refuseOnce`'s 500 carries it:
 * a screen quotes its first eight characters. */
export const FAILED_REQUEST_ID = "3f9c2a7e-1b2c-4d5e-8f90-a1b2c3d4e5f6";

/**
 * The next command sent to `pattern` — never a read of it — refused once,
 * for a reason no screen names: its form (422), a conflict (409), a
 * request naming nothing (404), or the server's own failure (500, under
 * `FAILED_REQUEST_ID`); the shared words for those speak of an order or say
 * «спробуйте ще раз», and every screen says its own (owner decisions,
 * 2026-10-24, 2026-10-25 and 2026-11-11, В-П1 (б)). `details` as the
 * server would add them, e.g. `{ recorded: false }`.
 */
export async function refuseOnce(
  page: Page,
  pattern: string,
  status: 422 | 409 | 404 | 500,
  details: Record<string, unknown> = {},
): Promise<void> {
  let used = false;
  await page.route(pattern, async (route) => {
    if (used || route.request().method() === "GET") {
      await route.fallback();
      return;
    }
    used = true;
    if (status === 500) {
      await route.fulfill({
        status,
        headers: { "X-Request-ID": FAILED_REQUEST_ID },
        json: {
          code: "INTERNAL_ERROR",
          message: "Внутрішня помилка сервера.",
          details,
        },
      });
      return;
    }
    await route.fulfill({
      status,
      json:
        status === 422
          ? {
              code: "VALIDATION_ERROR",
              message: "Request failed validation",
              details,
            }
          : status === 404
            ? { code: "NOT_FOUND", message: "Not found", details }
            : { code: "CONFLICT", message: "Conflict", details },
    });
  });
}

/**
 * The next command sent to `pattern` — never a read of it — left without
 * an answer once: the network lost, or a gateway's 502, 503 or 504; after
 * the server recorded it, when `reached` (audit 2026-11-24, frame P2-1;
 * money P2-1). What is returned waits until it was: a function, since a
 * promise returned by an async one would be waited for at once.
 */
export async function loseOnce(
  page: Page,
  pattern: string,
  how: "network" | 502 | 503 | 504,
  reached = false,
): Promise<() => Promise<void>> {
  let used = false;
  let lost: () => void = () => undefined;
  const done = new Promise<void>((resolve) => {
    lost = resolve;
  });
  await page.route(pattern, async (route) => {
    if (used || route.request().method() === "GET") {
      await route.fallback();
      return;
    }
    used = true;
    // Lost whatever the server did: a fetch that throws still leaves the
    // request answered as lost, never hanging, and says why.
    try {
      if (reached) await route.fetch();
      await alone(route);
    } finally {
      if (how === "network") await route.abort("failed");
      else
        await route.fulfill({
          status: how,
          contentType: "text/html",
          body: "<html><body>Bad Gateway</body></html>",
        });
      lost();
    }
  });
  return () => done;
}

/** «Прийшов товар»: the warehouse's chip, where two or more take
 * deliveries and none is chosen (sections task list, P1-4). */
export async function receiveInto(page: Page, name: string): Promise<void> {
  await page
    .getByRole("group", { name: "Склад", exact: true })
    .getByRole("button", { name, exact: true })
    .click();
}

/** «Прийшов товар»: a model from the catalogue, chosen. */
export async function receiveModel(
  page: Page,
  query: string,
  model: RegExp = new RegExp(query.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")),
): Promise<void> {
  await page.getByLabel("Пошук у каталозі").click();
  await page.getByLabel("Пошук у каталозі").fill(query);
  await page.getByRole("radio", { name: model }).click();
}

/** «Нова модель» (stage 2, goods task list, P0-1): the sheet over the
 * screen where the coat is in hand, once it takes taps. */
export async function newModelSheet(page: Page): Promise<Locator> {
  const sheet = page.getByRole("dialog", { name: "Нова модель" });
  await expect(sheet).toHaveAttribute("data-ready", "");
  return sheet;
}

/** «Нова пропозиція» in «Перевірка каталогу» (P1-1): the words as typed,
 * saved by «Далі», the catalogue's models offered, none chosen. */
export async function propose(page: Page, raw: string): Promise<Locator> {
  await page
    .getByRole("button", { name: "Нова пропозиція", exact: true })
    .click();
  const sheet = await newModelSheet(page);
  await sheet.getByLabel("Як записано").fill(raw);
  await sheet.getByRole("button", { name: "Далі", exact: true }).click();
  await expect(sheet.getByText("Може, це модель, що вже є?")).toBeVisible();
  return sheet;
}

/** «Нова модель»'s cell of a size the organisation has. */
export function sizeCell(sheet: Locator, code: string): Locator {
  return sheet
    .getByRole("group", { name: "Розміри" })
    .getByRole("button", { name: code, exact: true });
}

const systemWords = {
  ALPHA: "Літерна",
  NUMERIC_EU: "Числова EU",
  UNSPECIFIED: "Інша",
} as const;

/** «Іншого розміру немає — впишіть»: a size typed by hand, its system the
 * person's — unless the organisation has that size, which needs none
 * (ADR-0009 §2). */
export async function typeSize(
  sheet: Locator,
  code: string,
  system: keyof typeof systemWords,
): Promise<void> {
  await sheet.getByLabel("Іншого розміру немає — впишіть").fill(code);
  const systems = sheet.getByRole("group", { name: "Система розміру" });
  const add = sheet.getByRole("button", { name: "Додати розмір" });
  // The sizes read afresh may find it known as it is typed: the system is
  // asked until then.
  await expect(async () => {
    if (await systems.isVisible())
      await systems
        .getByRole("button", { name: systemWords[system], exact: true })
        .click({ timeout: 1000 });
    await expect(add).toBeEnabled({ timeout: 1000 });
  }).toPass();
  await add.click();
}

/** «Додати модель · N розмір(и/ів)»: the sheet's one button — «Додати
 * колір · …» for another colour of a model (audit 2026-11-23, goods P1-1). */
export function addModel(sheet: Locator): Locator {
  return sheet.getByRole("button", { name: /^Додати (модель|колір)/ });
}

/** «Нова модель» left by «Назад» (Escape here). */
export async function leaveNewModel(sheet: Locator): Promise<void> {
  await sheet.press("Escape");
  await expect(sheet).toHaveCount(0);
}

/** «Прийшов товар»: a size's stepper, «S − 2 +». */
export function receiveSize(page: Page, code: string): Locator {
  return page.getByRole("group", { name: `Розмір ${code}`, exact: true });
}

/** «Прийшов товар»: a size's units, typed. */
export async function receiveUnits(
  page: Page,
  code: string,
  units: number,
): Promise<void> {
  await receiveSize(page, code).getByLabel(`${code}, шт.`).fill(String(units));
}

/** «Прийшов товар»'s «Як надійшов», opened from its row: a tap in it is
 * taken once the one that opened it is let go. */
export async function receiveWay(page: Page): Promise<Locator> {
  await page.getByRole("button", { name: /^Як надійшов: / }).click();
  const sheet = page.getByRole("dialog", { name: "Як надійшов" });
  await expect(sheet).toHaveAttribute("data-ready", "");
  return sheet;
}

/** «Як надійшов» closed by «Готово», what it holds kept. */
export async function receiveWayDone(sheet: Locator): Promise<void> {
  await sheet.getByRole("button", { name: "Готово" }).click();
  await expect(sheet).toHaveCount(0);
}

/** Where a supplier's field stands: `of` a form, when a screen has two —
 * «Постачальникам»'s filter and its return's form — or `inside` another
 * sheet («Як надійшов»), where its list opens in place. */
export interface SupplierField {
  of?: Locator;
  inside?: Locator;
}

/** The supplier field (stage 2, money task list, P0-3) tapped: its sheet
 * «Постачальник», once it takes taps — or, inside another sheet, its list
 * opened in place under it. */
export async function supplierList(
  page: Page,
  { of, inside }: SupplierField = {},
): Promise<Locator> {
  const field = (inside ?? of ?? page).getByRole("button", {
    name: /^Постачальник /,
  });
  // In place, what opens in place says so: the set's chevron 16 in pencil,
  // turned a quarter while open; in a sheet, the way's 20 (audit
  // 2026-11-18, frame P2-4 (б)).
  const chevron = field.locator("svg.icon");
  if (inside) {
    await expect(chevron).toHaveClass(/\bfold-chevron\b/);
    await expect(chevron).toHaveAttribute("width", "16");
    await expect(chevron).toHaveCSS(
      "color",
      await tokenColour(page, "--pencil"),
    );
    await expect.poll(() => chevronTurn(field)).toBe(0);
  } else await expect(chevron).toHaveAttribute("width", "20");
  await field.click();
  if (inside) {
    const list = inside.locator(".supplier-in-place");
    await expect(list).toBeVisible();
    await expect(field).toHaveAttribute("aria-expanded", "true");
    await expect.poll(() => chevronTurn(field)).toBe(90);
    return list;
  }
  const sheet = page.getByRole("dialog", { name: "Постачальник" });
  await expect(sheet).toHaveAttribute("data-ready", "");
  return sheet;
}

/** A supplier on the network's list, picked: the field, its name typed in
 * the search, its row. */
export async function pickSupplier(
  page: Page,
  name: string,
  field: SupplierField = {},
): Promise<void> {
  const list = await supplierList(page, field);
  await list.getByRole("searchbox", { name: "Пошук постачальника" }).fill(name);
  await list
    .locator(".supplier-row")
    .filter({ has: page.getByText(name, { exact: true }) })
    .click();
  await expect(list).toHaveCount(0);
}

/** A supplier added from the field: «Новий постачальник», its name and
 * phone, «Додати постачальника». Added, or found on the list, it is picked
 * and its list is gone. */
export async function addSupplier(
  page: Page,
  name: string,
  phone: string | null = null,
  field: SupplierField = {},
): Promise<void> {
  const list = await supplierList(page, field);
  await list
    .getByRole("button", { name: "Новий постачальник", exact: true })
    .click();
  await list.getByLabel("Назва постачальника").fill(name);
  if (phone !== null)
    await list.getByLabel("Телефон (необов’язково)").fill(phone);
  const add = list.getByRole("button", { name: "Додати постачальника" });
  // Its own sheet's main; in another sheet, whose foot or MainButton is,
  // the secondary (audit after stage 2, frame P1-1; review).
  if (field.inside) await expect(add).not.toHaveClass(/\bprimary\b/);
  else await expect(add).toHaveClass(/\bprimary\b/);
  await add.click();
  await expect(list).toHaveCount(0);
}

/** «Записати прихід · N шт.», the dock's one button outside Telegram. */
export function recordReceipt(page: Page, units: number): Locator {
  return page.getByRole("button", {
    name: `Записати прихід · ${String(units)} шт.`,
    exact: true,
  });
}

/** How many times a path `path` matches was read (GET) from now on: a
 * screen reading again what it shows after a conflict (review,
 * 2026-10-25). */
export function readsOf(page: Page, path: RegExp): () => number {
  let count = 0;
  page.on("request", (request) => {
    if (
      request.method() === "GET" &&
      path.test(new URL(request.url()).pathname)
    )
      count += 1;
  });
  return () => count;
}

/**
 * The till of a store that sells from `locationId` alone («Усе на бірці»
 * task list, P0-5): the store the specs share sells from many, and the till
 * now lists every one at once, a cell each, with no warehouse to choose.
 * The warehouses as the server lists them, every other one marked not sold
 * from — what the till and a new order read of them, and nothing else
 * does. Before the till is opened.
 */
export async function sellsFrom(page: Page, locationId: string): Promise<void> {
  await page.route("**/api/v1/stock-locations?**", async (route) => {
    try {
      const response = await route.fetch();
      const rows = (await response.json()) as { id: string }[];
      await route.fulfill({
        response,
        json: rows.map((row) =>
          row.id === locationId ? row : { ...row, can_sell: false },
        ),
      });
    } catch (error) {
      // A reload while it was read let the read go: nothing is left to
      // answer (a journey that reloads the till, CI flake 2026-11-12).
      if (!String(error).includes("Route is already handled")) throw error;
    }
  });
}

/**
 * `locationId` has something recorded in it: at a warehouse that still awaits
 * its first stock the till offers paper alone, its search not shown (owner
 * decisions, 2026-10-02 and 2026-10-16). In a whole run the journeys before
 * received into the network's warehouses long since; in one of CI's parts,
 * on a fresh seed, one may still wait — then whoever `initData` signs in,
 * holding the catalogue's and the delivery's rights at `storeId`, receives a
 * coat of a model of their own into it. Nothing is done where it does not
 * wait, so a whole run is left as it was (CI in parts, 2026-12-13). Before
 * the file's first journey.
 */
export async function stockedOnce(
  request: APIRequest,
  baseURL: string,
  place: { initData: string; storeId: string; locationId: string },
): Promise<void> {
  const api = await request.newContext({ baseURL });
  try {
    const auth = await api.post("/api/v1/auth/telegram", {
      data: { init_data: place.initData },
    });
    expect(auth.status()).toBe(200);
    const { access_token } = (await auth.json()) as { access_token: string };
    const headers = { Authorization: `Bearer ${access_token}` };
    const read = await api.get(
      `/api/v1/stock-locations?store_id=${place.storeId}`,
      { headers },
    );
    expect(read.status()).toBe(200);
    const rows = (await read.json()) as {
      id: string;
      awaiting_first_stock: boolean;
    }[];
    const row = rows.find((one) => one.id === place.locationId);
    expect(row).toBeDefined();
    if (!row?.awaiting_first_stock) return;
    const created = await api.post("/api/v1/catalog/products", {
      headers: { ...headers, "Idempotency-Key": randomUUID() },
      data: {
        store_id: place.storeId,
        concept: `Перший приход ${randomUUID().slice(0, 8)}`,
        variant: { color: "графіт" },
        sizes: [{ system: "ALPHA", code: "M" }],
      },
    });
    expect(created.status()).toBe(201);
    const product = (await created.json()) as {
      product_variant_id: string;
      sizes: { size_id: string }[];
    };
    const receipt = await api.post("/api/v1/inventory/receipts", {
      headers: { ...headers, "Idempotency-Key": randomUUID() },
      data: {
        store_id: place.storeId,
        location_id: place.locationId,
        command_id: randomUUID(),
        lines: [
          {
            product_variant_id: product.product_variant_id,
            size_id: product.sizes[0]?.size_id ?? "",
            quantity: 1,
            acquisition_type: "PURCHASE",
            unit_cost: null,
          },
        ],
        notes: null,
      },
    });
    expect(receipt.status()).toBe(201);
  } finally {
    await api.dispose();
  }
}

/**
 * A coat into the till's basket as a seller puts it (redesign P0-3): a tap
 * on its size cell, under its model's tag — of `locationId`'s, when every
 * warehouse is listed (a new order's, orders task list, P0-5). «Показати ще»
 * is read until the cell is listed: a warehouse the specs share holds more
 * than a page.
 */
export async function tapSize(
  page: Page,
  variantId: string,
  sizeId: string,
  locationId?: string,
): Promise<void> {
  const chip = page.locator(
    `button.size-cell[data-stock="${variantId}:${sizeId}"]${locationId ? `[data-location="${locationId}"]` : ""}`,
  );
  const more = page.getByRole("button", { name: "Показати ще" });
  for (;;) {
    await expect(page.getByText("Завантажуємо товари…")).toHaveCount(0);
    if (await chip.isVisible()) break;
    if (!(await more.isVisible())) break;
    // A search typed just before is answered under it: the list before it
    // stays, «Показати ще» held, and the answer takes the button away — even
    // between two looks. Looked at again once it is not held, never waited
    // on for good.
    const held = await more.isDisabled({ timeout: 1000 }).catch(() => null);
    if (held !== false) {
      await expect(more.and(page.locator("button:disabled"))).toHaveCount(0);
      continue;
    }
    if (
      !(await more.click({ timeout: 2000 }).then(
        () => true,
        () => false,
      ))
    )
      continue;
    // The next page read: the chip, or «Показати ще» again.
    await expect(
      chip.or(more.and(page.locator("button:enabled"))).first(),
    ).toBeVisible();
  }
  await chip.click();
}

/**
 * The basket's sheet over the till (spec §6.16; «Усе на бірці» task list,
 * P0-5), opened from the tray's row unless it is open already — once it
 * takes taps: a tap carried from what opened it is let go for a moment.
 */
export async function basketSheet(page: Page): Promise<Locator> {
  const sheet = page.getByRole("dialog", { name: await trayOf(page) });
  if (!(await sheet.isVisible()))
    await page.locator(".till-tray .tray-basket").click();
  await expect(sheet).toHaveAttribute("data-ready", "");
  return sheet;
}

/**
 * The shelf's question over the till (spec §4.3; «Усе на бірці» task list,
 * P0-5), once it takes taps: a tap carried from the way pressed is let go
 * for a moment.
 */
export async function shortage(page: Page): Promise<Locator> {
  const sheet = page.getByRole("dialog", { name: "Залишку не вистачає" });
  await expect(sheet).toHaveAttribute("data-ready", "");
  return sheet;
}

/** The tray's sheet as it is named: the till's «Кошик», a new order's «У
 * замовленні» (stage 2, orders task list, P0-5). */
async function trayOf(page: Page): Promise<string> {
  return (await page.locator(".order-tray").count()) > 0
    ? "У замовленні"
    : "Кошик";
}

/** The basket's sheet closed by its «Готово», the tray under it again. */
export async function basketDone(page: Page): Promise<void> {
  const sheet = page.getByRole("dialog", { name: await trayOf(page) });
  if (await sheet.isVisible()) {
    await expect(sheet).toHaveAttribute("data-ready", "");
    await sheet.getByRole("button", { name: "Готово", exact: true }).click();
  }
  await expect(sheet).toHaveCount(0);
}

/**
 * The basket's last line, as the seller sets it (redesign P0-3): «Більше»
 * until it holds as many, and the price typed over the one it started from
 * — in the tray's sheet (P0-5), the till's or a new order's (stage 2, orders
 * task list, P0-5), closed again by «Готово».
 */
export async function fillLine(
  page: Page,
  { quantity = 1, price }: { quantity?: number; price?: string },
): Promise<void> {
  const till = (await page.locator(".till-tray").count()) > 0;
  const line = (till ? await basketSheet(page) : page).locator(".line").last();
  for (let held = 1; held < quantity; held += 1)
    await line.getByRole("button", { name: "Більше" }).click();
  await expect(line.locator("output")).toHaveText(String(quantity));
  if (price !== undefined) await line.getByLabel("Ціна, грн").fill(price);
  if (till) await basketDone(page);
}

/**
 * A return's units counted as a seller counts them (returns task list,
 * P0-3): «Цілі: більше» and «Пошкоджені: більше», tapped, never typed — in
 * the tag of `line` when the sale has more than one. Each count is checked
 * as it ends.
 */
export async function returnUnits(
  page: Page,
  {
    intact = 0,
    damaged = 0,
    line,
  }: { intact?: number; damaged?: number; line?: string },
): Promise<void> {
  const tag = line
    ? page.getByRole("group", { name: line, exact: true })
    : page.locator(".line-return");
  for (const [name, times] of [
    ["Цілі", intact],
    ["Пошкоджені", damaged],
  ] as const) {
    for (let tapped = 0; tapped < times; tapped += 1)
      await tag.getByRole("button", { name: `${name}: більше` }).click();
    if (times > 0)
      await expect(
        tag.locator(".return-step", { hasText: name }).locator(".return-count"),
      ).toHaveText(String(times));
  }
}

/**
 * The paper switch ticked, and the paper said to be an outage's — or, with
 * `firstDays`, the first days', «з паперу» (owner decision, 2026-10-16):
 * nothing typed from paper is sent until the series says which it is. Said
 * in «З паперу», which the switch opens while the series has said nothing
 * (stage 2, orders task list, P0-4), or its row once it has; `named`, who
 * sold or took it, in the same sheet; then «Готово».
 */
export async function fromPaper(
  page: Page,
  label = "Вношу продаж з паперу",
  firstDays = false,
  named?: string,
): Promise<void> {
  const toggle = page.getByLabel(label);
  const was = await toggle.isChecked();
  await toggle.check();
  // Turned on, «З паперу» is open from that tap, never by the row behind it
  // (review, 2026-11-05); already on, its row opens it.
  const sheet = page.getByRole("dialog", { name: "З паперу" });
  if (was) await paperSheet(page);
  else await expect(sheet).toHaveAttribute("data-ready", "");
  await sheet
    .getByRole("radio", {
      name: firstDays
        ? "Перші дні, до затвердження залишків"
        : "Сервер не відповідав",
    })
    .check();
  if (named !== undefined)
    await sheet.getByRole("radio", { name: named, exact: true }).check();
  await sheet.getByRole("button", { name: "Готово" }).click();
  await expect(sheet).toHaveCount(0);
}

/** «З паперу», open (stage 2, orders task list, P0-4): opened by the
 * switch, or else by the series' row; once it takes taps (`Sheet`). */
export async function paperSheet(page: Page): Promise<Locator> {
  const sheet = page.getByRole("dialog", { name: "З паперу" });
  if ((await sheet.count()) === 0)
    await page.locator(".paper-series").first().click();
  await expect(sheet).toHaveAttribute("data-ready", "");
  return sheet;
}

/** The series' row (stage 2, orders task list, P0-4): which paper, and who
 * is named under it — nobody named until the paper is said. */
export async function expectSeries(
  page: Page,
  title: string,
  meta: string | null,
): Promise<void> {
  const row = page.locator(".paper-series");
  await expect(row.locator(".paper-series-title")).toHaveText(title);
  if (meta === null) await expect(row.locator(".sale-meta")).toHaveCount(0);
  else await expect(row.locator(".sale-meta")).toHaveText(meta);
  // Its chevron the set's 16 in pencil, whatever is said, never a «›»
  // (audit after stage 2, frame P2-2; review).
  await expect(row).not.toContainText("›");
  const chevron = row.locator("svg.sale-open");
  await expect(chevron).toHaveCount(1);
  expect(
    await chevron.evaluate((node) => {
      const probe = document.createElement("span");
      probe.style.color = "var(--pencil)";
      document.body.append(probe);
      const pencil = getComputedStyle(probe).color;
      probe.remove();
      return getComputedStyle(node).color === pencil;
    }),
  ).toBe(true);
}

/** Who sold or took it, picked in «З паперу»; then «Готово». */
export async function namedFromPaper(page: Page, named: string): Promise<void> {
  const sheet = await paperSheet(page);
  await sheet.getByRole("radio", { name: named, exact: true }).check();
  await sheet.getByRole("button", { name: "Готово" }).click();
  await expect(sheet).toHaveCount(0);
}

/**
 * A result's stub as it reads (spec S11, S22; «Усе на бірці» task list,
 * P0-2): its way's sticker, what to do with the money, and the sum — with
 * «Зараз» before what is paid now in parts, «Разом» where the answer names
 * no way. `null`: not there at all.
 */
export async function expectStub(
  scope: Page | Locator,
  { way, say, sum }: { way: string | null; say: string | null; sum?: string },
): Promise<void> {
  const stub = scope.locator(".stub").first();
  await expect(stub).toBeVisible();
  if (way === null) await expect(stub.locator(".way-pill")).toHaveCount(0);
  else await expect(stub.locator(".way-pill")).toHaveText(way);
  if (say === null) await expect(stub.locator(".stub-say")).toHaveCount(0);
  else await expect(stub.locator(".stub-say")).toHaveText(say);
  if (sum !== undefined)
    await expect(stub.locator(".stub-sum")).toHaveText(sum);
}

/** A sticker's glyph beside its words and centred on them, 4 px apart
 * (stage 2, money task list, P2-1; review): never on the words' baseline,
 * never touching them. */
export async function expectGlyphBeside(sticker: Locator): Promise<void> {
  await expect(sticker.locator("svg.icon")).toHaveCount(1);
  const look = await sticker.evaluate((node) => {
    const icon = node.querySelector("svg.icon");
    if (icon === null) throw new Error("no glyph");
    const glyph = icon.getBoundingClientRect();
    const box = node.getBoundingClientRect();
    const words = document.createRange();
    const text = [...node.childNodes].find(
      (child) => child.nodeType === Node.TEXT_NODE && child.textContent?.trim(),
    );
    if (text === undefined) throw new Error("no words");
    words.selectNodeContents(text);
    const said = words.getBoundingClientRect();
    return {
      apart: said.left - glyph.right,
      off: Math.abs(glyph.top + glyph.height / 2 - (box.top + box.height / 2)),
    };
  });
  expect(look.apart).toBeGreaterThanOrEqual(3.5);
  expect(look.off).toBeLessThanOrEqual(1.5);
}

/**
 * Every sticker in `scope` the app's one sticker (spec §6.18; audit after
 * stage 2, frame P1-5): 28 high on one line (5 above and below a line of
 * 18, so a long one wraps a line of 18 more), the sticker's corner 3, a
 * word of 14/600, never shrunk — and every one with a meaning draws its
 * glyph of 16, so a colour is never all it says. At least one is there to
 * read. The height is the laid-out one: a stub's swing tilts its box.
 */
export async function expectOneSticker(scope: Page | Locator): Promise<void> {
  const stickers = scope.locator(".sticker:visible");
  await expect(stickers.first()).toBeVisible();
  for (const sticker of await stickers.all()) {
    const look = await sticker.evaluate((node) => {
      const style = getComputedStyle(node);
      const glyph = node.querySelector(":scope > svg.icon");
      const high = node instanceof HTMLElement ? node.offsetHeight : 0;
      return {
        words: `${node.textContent} (${String(high)})`,
        drawn: [
          high >= 28 && (high - 10) % 18 === 0,
          style.borderTopLeftRadius,
          style.fontSize,
          style.fontWeight,
        ],
        meaning: [...node.classList].some((name) =>
          /^tone-(?:debt|warn|kept|paid|match|transit|online)$/.test(name),
        ),
        glyph: glyph === null ? null : getComputedStyle(glyph).width,
      };
    });
    expect(look.drawn, look.words).toEqual([true, "3px", "14px", "600"]);
    if (look.meaning) expect(look.glyph, look.words).toBe("16px");
  }
}

/**
 * «Новий список», pressed once the lists stand: their grey tags give way to
 * them and the button moves. A finger down on it and up beside it presses
 * nothing — a few milliseconds on a busy runner, and the form never opened
 * (CI in Safari's engine, 2026-12-23).
 */
export async function newList(page: Page): Promise<void> {
  const button = page.getByRole("button", { name: "Новий список" });
  await expect(button).toBeVisible();
  await expect(page.getByText("Завантажуємо списки…")).toHaveCount(0);
  await button.click();
}

/** The warehouse chosen for a new list checked: its line «Перевіряємо…»
 * gone, and all under it where it stays — a way or a field pressed as the
 * line goes is not pressed, as in `newList`. */
export async function warehouseChecked(scope: Page | Locator): Promise<void> {
  await expect(
    scope.getByText("Перевіряємо, чи на складі не чекає список…"),
  ).toHaveCount(0);
}

/**
 * The display face drawn from the first paint, for a journey that measures
 * what fits in it. The app's face is `optional` (styles.css): a till never
 * redraws its sum when the face comes late, so on a busy runner a page may
 * keep the fallback for good — CI's frame of #166 drew «КОКОН ГРАФІТ» and
 * the grid in it. The same file, added by the page as `block`, is the one
 * drawn; the journey waits for `document.fonts.ready` before it measures.
 * Not on `about:blank`, which a journey may open first: the file has no
 * address there, and its refusal would be the page's (review).
 */
export async function shippedFace(page: Page): Promise<void> {
  await page.addInitScript(() => {
    if (location.origin === "null") return;
    const face = new FontFace(
      "Fira Sans Extra Condensed",
      'url("/src/assets/fonts/fira-sans-extra-condensed-800.woff2") format("woff2")',
      { weight: "800", style: "normal", display: "block" },
    );
    document.fonts.add(face);
    void face.load();
  });
}

/** The device's own face in the display one's place, as a phone draws every
 * sum for good where that never came or came late (`font-display:
 * optional`). */
export async function deviceFace(page: Page): Promise<void> {
  await page.addInitScript(() => {
    document.addEventListener("DOMContentLoaded", () => {
      document.documentElement.style.setProperty(
        "--font-display",
        "system-ui, sans-serif",
      );
    });
  });
}

/** A big sum on two lines where one is too narrow: its kopecks and its
 * «грн» each whole, all inside the screen; and in the line of its
 * figures, for a box of its own puts a space before «,00» where the sum is
 * heard in a name (2026-12-23). */
export async function expectWholeSum(sum: Locator): Promise<void> {
  await expect(sum).toBeVisible();
  const look = await sum.evaluate((node) => {
    // The words' own boxes: a part's one box says nothing of its lines.
    const boxes = (part: Element): DOMRect[] => {
      const range = document.createRange();
      range.selectNodeContents(part);
      return [...range.getClientRects()].filter((box) => box.width > 0);
    };
    return {
      parts: [...node.querySelectorAll(".sum-kop, .sum-unit")].map(
        (part) =>
          new Set(boxes(part).map((box) => Math.round(box.top))).size,
      ),
      displays: [...node.querySelectorAll(".sum-kop, .sum-unit")].map(
        (part) => getComputedStyle(part).display,
      ),
      right: Math.max(...boxes(node).map((box) => Math.floor(box.right))),
      screen: window.innerWidth,
      face: getComputedStyle(node).fontFamily,
    };
  });
  expect(look.face).not.toContain("Fira Sans Extra Condensed");
  expect(look.parts).toEqual([1, 1]);
  expect(look.right).toBeLessThanOrEqual(look.screen);
  expect(look.displays).toEqual(["inline", "inline"]);
}

/** The sums of `scope` as they are heard, «2 000,00 грн»: a part drawn in a
 * box of its own is heard apart, «2 000 ,00 грн» (2026-12-23). */
export async function expectHeardWhole(scope: Locator): Promise<void> {
  const heard = await scope.ariaSnapshot();
  expect(heard).toMatch(/\d,\d\d\sгрн/);
  expect(heard).not.toMatch(/\d\s,\d/);
}

/**
 * A plate said at once, as drawn (stage 2, orders task list, P0-2): a
 * refusal in the error's colours with the crossed circle, what could not be
 * read in the warning's with the triangle — never a debt's, which is a
 * customer's debt alone. Its words at 4.5:1 and its glyph at 3:1, in
 * `theme` — its tokens proven to be that theme's — and the glyph beside the
 * first line of its words.
 */
export async function expectPlate(
  plate: Locator,
  kind: "refused" | "unread",
  theme: "light" | "dark" = "light",
): Promise<void> {
  const look = await plate.evaluate((node) => {
    const resolved = (value: string): string => {
      const probe = document.createElement("i");
      probe.style.color = value;
      document.body.append(probe);
      const colour = getComputedStyle(probe).color;
      probe.remove();
      return colour;
    };
    const luminance = (colour: string): number => {
      const [r, g, b] = (colour.match(/[\d.]+/g) ?? []).map((c) => {
        const v = Number(c) / 255;
        return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
      });
      return 0.2126 * (r ?? 0) + 0.7152 * (g ?? 0) + 0.0722 * (b ?? 0);
    };
    const ratio = (fore: string, back: string): number => {
      const [a, b] = [luminance(fore), luminance(back)];
      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    };
    const own = getComputedStyle(node);
    const glyph = getComputedStyle(node, "::before");
    // The first line of its words, where the glyph stands beside it.
    const words = document
      .createTreeWalker(node, NodeFilter.SHOW_TEXT, {
        acceptNode: (text) =>
          text.textContent?.trim()
            ? NodeFilter.FILTER_ACCEPT
            : NodeFilter.FILTER_REJECT,
      })
      .nextNode();
    const range = document.createRange();
    if (words) range.selectNodeContents(words);
    const line = range.getClientRects()[0];
    const middle =
      node.getBoundingClientRect().top +
      parseFloat(glyph.top) +
      parseFloat(glyph.height) / 2;
    return {
      ground: own.backgroundColor,
      words: own.color,
      glyph: glyph.backgroundColor,
      mask:
        glyph.getPropertyValue("mask-image") ||
        glyph.getPropertyValue("-webkit-mask-image"),
      size: [glyph.width, glyph.height],
      // Drawn at all: a glyph with no content is styled but never painted.
      drawn: glyph.content !== "none" && glyph.content !== "normal",
      owed: resolved("var(--owed)"),
      owedGround: resolved("var(--owed-bg)"),
      danger: resolved("var(--danger)"),
      dangerGround: resolved("var(--danger-bg)"),
      warning: resolved("var(--warning)"),
      warningGround: resolved("var(--warning-bg)"),
      text: ratio(own.color, own.backgroundColor),
      mark: ratio(glyph.backgroundColor, own.backgroundColor),
      beside: line !== undefined && middle >= line.top && middle <= line.bottom,
    };
  });
  // The error's own red of the theme asked for: light #b42318, dark
  // #ff8b80.
  expect(look.danger).toBe(
    theme === "dark" ? "rgb(255, 139, 128)" : "rgb(180, 35, 24)",
  );
  expect(look.beside).toBe(true);
  expect(look.ground).not.toBe(look.owedGround);
  expect(look.words).not.toBe(look.owed);
  expect(look.drawn).toBe(true);
  expect(look.size).toEqual(["20px", "20px"]);
  if (kind === "refused") {
    expect(look.ground).toBe(look.dangerGround);
    expect(look.words).toBe(look.danger);
    expect(look.glyph).toBe(look.danger);
    expect(look.mask).toContain("circle");
  } else {
    expect(look.ground).toBe(look.warningGround);
    expect(look.glyph).toBe(look.warning);
    expect(look.mask).toContain("M10.27");
  }
  expect(look.text).toBeGreaterThanOrEqual(4.5);
  expect(look.mark).toBeGreaterThanOrEqual(3);
}

/**
 * A warning's plate by its class, whatever its role — said at once, after
 * an answer, or standing from the screen's opening (direction §4; spec
 * §6.23; audit 2026-11-15, frame P2-8): as a warning said at once, its
 * edge of 1 in the warning's line, its corner 4, 42 at the left for its
 * triangle.
 */
export async function expectWarningPlate(
  plate: Locator,
  theme: "light" | "dark" = "light",
): Promise<void> {
  await expectPlate(plate, "unread", theme);
  await expect(plate).toHaveCSS("border-top-width", "1px");
  await expect(plate).toHaveCSS("border-top-style", "solid");
  await expect(plate).toHaveCSS(
    "border-top-color",
    await tokenColour(plate.page(), "--warn-line"),
  );
  await expect(plate).toHaveCSS("border-top-left-radius", "4px");
  await expect(plate).toHaveCSS("padding-left", "42px");
}

/**
 * «Обраний склад більше не доступний.», said after an answer (audit
 * 2026-11-18, goods P2-5 (а)): a warning's plate led by its line, what to
 * do under it — at 360, in both themes, the viewport given back.
 */
export async function expectGoneWarehouse(page: Page): Promise<void> {
  const plate = page
    .getByRole("status")
    .filter({ hasText: "Обраний склад більше не доступний." });
  await expect(plate).toHaveClass(/(?:^|\s)warning-plate(?:\s|$)/);
  await expect(plate.locator(":scope > p")).toHaveText([
    "Обраний склад більше не доступний.",
    "Оберіть інший склад.",
  ]);
  await expect(plate.locator(":scope > .notice-lead")).toHaveText(
    "Обраний склад більше не доступний.",
  );
  // 12 between it and what follows, never flush on the choices (review).
  expect(
    await plate.evaluate((node) => {
      const next = node.nextElementSibling;
      return next
        ? next.getBoundingClientRect().top - node.getBoundingClientRect().bottom
        : null;
    }),
  ).toBeGreaterThanOrEqual(11.5);
  const size = page.viewportSize();
  await page.setViewportSize({ width: 360, height: 640 });
  for (const scheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: scheme });
    await expectWarningPlate(plate, scheme);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth > innerWidth,
      ),
    ).toBe(false);
  }
  await page.emulateMedia({ colorScheme: "light" });
  if (size) await page.setViewportSize(size);
}

/**
 * A row taking no tap (audit 2026-11-13, frame P2-4): nothing faded over
 * it, its title in pencil — whatever the title's class.
 */
export async function expectHeldRow(
  row: Locator,
  title: Locator,
): Promise<void> {
  await expect(row).toBeDisabled();
  await expect(row).toHaveCSS("opacity", "1");
  const pencil = await title.evaluate((node) => {
    const probe = document.createElement("span");
    probe.style.color = "var(--pencil)";
    document.body.append(probe);
    const want = getComputedStyle(probe).color;
    probe.remove();
    return getComputedStyle(node).color === want;
  });
  expect(pencil).toBe(true);
}

/**
 * Telegram's host, stubbed before the page opens: what the app has it feel,
 * in order (`web_app_trigger_haptic_feedback`). The page is launched with a
 * version that buzzes, e.g. `tgWebAppVersion=8.0`.
 */
export async function haptics(page: Page): Promise<() => Promise<unknown[]>> {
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
  return () =>
    page.evaluate(() =>
      (window as unknown as { told: [string, unknown][] }).told
        .filter(([name]) => name === "web_app_trigger_haptic_feedback")
        .map(([, data]) => data),
    );
}

/** What `act` is felt as, and nothing more (audit 2026-11-15, goods P2-3):
 * felt at the tap, or once an answer comes. */
export async function feels(
  felt: () => Promise<unknown[]>,
  act: () => Promise<unknown>,
  want: unknown[],
): Promise<void> {
  const at = (await felt()).length;
  await act();
  await expect.poll(async () => (await felt()).slice(at)).toEqual(want);
}

/**
 * A row on its list's white block by spec §6.8: 64 high at least, sides of
 * 16, a hairline under it from its text's edge — 68 past two letters, 16
 * else — and none under its block's last. Whatever it does when tapped:
 * radios and rows with a button of their own too (audit 2026-11-15, goods
 * P2-2).
 */
export async function blockRow(row: Locator): Promise<void> {
  expect((await row.boundingBox())?.height ?? 0).toBeGreaterThanOrEqual(64);
  expect(
    await row.evaluate((node) => [
      node.closest(".list-block") !== null,
      getComputedStyle(node).paddingLeft,
      getComputedStyle(node).paddingRight,
    ]),
  ).toEqual([true, "16px", "16px"]);
  expect(
    await row.evaluate((node) => {
      const block = node.closest(".list-block");
      const last = block?.lastElementChild?.contains(node) ?? false;
      const inset = node.querySelector(":scope > .debt-mark") ? 68 : 16;
      const style = getComputedStyle(node);
      return last
        ? style.backgroundImage === "none"
        : style.backgroundImage.startsWith("linear-gradient") &&
            style.backgroundPositionX === `${String(inset)}px` &&
            style.backgroundSize === `calc(100% - ${String(inset)}px) 1px`;
    }),
  ).toBe(true);
}

/** A row's title by spec §6.8: 17/600 in ink. */
export async function rowTitle(title: Locator): Promise<void> {
  expect(
    await title.evaluate((node) => {
      const probe = document.createElement("span");
      probe.style.color = "var(--ink)";
      document.body.append(probe);
      const ink = getComputedStyle(probe).color;
      probe.remove();
      const style = getComputedStyle(node);
      return [style.fontSize, style.fontWeight, style.color === ink];
    }),
  ).toEqual(["17px", "600", true]);
}

/**
 * A row in a sheet, white already (audit 2026-11-15, goods P2-2): 64 high
 * at least, on no block of its own, the line's hairline under it.
 */
export async function sheetRow(row: Locator): Promise<void> {
  expect((await row.boundingBox())?.height ?? 0).toBeGreaterThanOrEqual(64);
  expect(
    await row.evaluate((node) => {
      const probe = document.createElement("span");
      probe.style.color = "var(--line)";
      document.body.append(probe);
      const line = getComputedStyle(probe).color;
      probe.remove();
      const style = getComputedStyle(node);
      return [
        node.closest(".list-block") !== null,
        node.closest('[role="dialog"]') !== null,
        style.borderBottomWidth,
        style.borderBottomColor === line,
      ];
    }),
  ).toEqual([false, true, "1px", true]);
}

/**
 * A list's row by spec §6.8 (audit after stage 2, frame P2-2): 64 high at
 * least, on its list's white block with sides of 16; its title 17/600 in
 * ink; its chevron the set's 16 in pencil, never a «›»; pressed, the fold
 * under it. `title` finds the row's title inside it.
 */
export async function listRow(
  page: Page,
  row: Locator,
  title: string,
): Promise<void> {
  const tokens = await page.evaluate(() => {
    const probe = document.createElement("span");
    document.body.append(probe);
    const read = (name: string): string => {
      probe.style.color = `var(${name})`;
      return getComputedStyle(probe).color;
    };
    const said = { ink: read("--ink"), pencil: read("--pencil") };
    probe.style.backgroundColor = "var(--fold)";
    const fold = getComputedStyle(probe).backgroundColor;
    probe.remove();
    return { ...said, fold };
  });
  await blockRow(row);
  expect(
    await row
      .locator(title)
      .first()
      .evaluate((node) => {
        const style = getComputedStyle(node);
        return [style.fontSize, style.fontWeight, style.color];
      }),
  ).toEqual(["17px", "600", tokens.ink]);
  await expect(row).not.toContainText("›");
  const chevron = row.locator("svg.sale-open");
  await expect(chevron).toHaveCount(1);
  expect(
    await chevron.evaluate((node) => [
      node.getBoundingClientRect().width,
      getComputedStyle(node).color,
    ]),
  ).toEqual([16, tokens.pencil]);
  // Pressed: the fold under it; let go elsewhere, nothing opens.
  await row.hover();
  await page.mouse.down();
  expect(
    await row.evaluate((node) => getComputedStyle(node).backgroundColor),
  ).toBe(tokens.fold);
  await page.mouse.move(1, 1);
  await page.mouse.up();
  await expect(row).toBeVisible();
}

/**
 * A list on its white block (spec §6.8; audit after stage 2, frame P0-1;
 * audit 2026-11-13, orders-cash P1-2, frame P2-4, money P2-4): the card's
 * white, 4 round, a hairline round it in the light theme and none in the
 * dark; nothing wider than the screen; its rows 64 high at least, sides
 * 16, a hairline under each from 16, none under the last; a row's chevron
 * the set's 16 in pencil. `rows`, top to bottom, are every row of the
 * block — whatever their kind.
 */
export async function expectListBlock(
  block: Locator,
  rows: Locator,
  /** A row that is a button carries the set's one chevron (review) — but
   * where a screen's rows were drawn without one. */
  chevron = true,
): Promise<void> {
  const tokens = await block.evaluate(() => {
    const probe = document.createElement("span");
    document.body.append(probe);
    const read = (name: string): string => {
      probe.style.color = `var(${name})`;
      return getComputedStyle(probe).color;
    };
    const said = {
      card: read("--card"),
      outline: read("--block-outline"),
      pencil: read("--pencil"),
    };
    probe.remove();
    return said;
  });
  expect(
    await block.evaluate((node) => [
      getComputedStyle(node).backgroundColor,
      getComputedStyle(node).borderTopLeftRadius,
      getComputedStyle(node).borderTopColor,
      node.getBoundingClientRect().right <= innerWidth,
    ]),
  ).toEqual([tokens.card, "4px", tokens.outline, true]);
  const all = await rows.all();
  expect(all.length).toBeGreaterThan(0);
  for (const [n, row] of all.entries()) {
    const look = await row.evaluate((node, want) => {
      const style = getComputedStyle(node);
      // The set's chevron as the browser writes it (review).
      const probe = document.createElementNS(
        "http://www.w3.org/2000/svg",
        "svg",
      );
      probe.innerHTML = want;
      return {
        button: node.tagName === "BUTTON",
        tall: node.getBoundingClientRect().height >= 64,
        sides: [style.paddingLeft, style.paddingRight],
        line:
          style.backgroundImage === "none"
            ? "none"
            : `${style.backgroundPositionX} ${style.backgroundSize}`,
        chevrons: [...node.querySelectorAll("svg")]
          .filter((svg) => svg.innerHTML === probe.innerHTML)
          .map(
            (svg) =>
              `${String(svg.getBoundingClientRect().width)} ${getComputedStyle(svg).color}`,
          ),
      };
    }, icons["chevron-right"]);
    // A row that opens says so by the set's one chevron (review).
    expect(look).toEqual({
      button: look.button,
      tall: true,
      sides: ["16px", "16px"],
      line: n === all.length - 1 ? "none" : "16px calc(100% - 16px) 1px",
      chevrons:
        look.button && chevron
          ? [`16 ${tokens.pencil}`]
          : look.chevrons.map(() => `16 ${tokens.pencil}`),
    });
  }
}

/** A warning said at once (audit 2026-11-13, goods P2-5): its plate — the
 * warning's ground and edge — led by its first line in the warning's colour,
 * 600, never a heading; nothing in it a heading. */
export async function expectNoticeLead(
  plate: Locator,
  lead: Locator,
): Promise<void> {
  await expect(plate.getByRole("heading")).toHaveCount(0);
  const drawn = await lead.evaluate((node) => {
    const probe = document.createElement("span");
    probe.style.color = "var(--warn)";
    probe.style.backgroundColor = "var(--warn-bg)";
    document.body.append(probe);
    const said = {
      warn: getComputedStyle(probe).color,
      ground: getComputedStyle(probe).backgroundColor,
    };
    probe.remove();
    const plate = node.closest(".notice");
    return {
      // A line, the plate's first (review).
      first: node.tagName === "P" && plate?.firstElementChild === node,
      colour: getComputedStyle(node).color === said.warn,
      // Its own room under it, in any sheet (review).
      under: getComputedStyle(node).marginBottom,
      weight: getComputedStyle(node).fontWeight,
      ground:
        plate !== null &&
        getComputedStyle(plate).backgroundColor === said.ground,
    };
  });
  expect(drawn).toEqual({
    first: true,
    colour: true,
    under: "6px",
    weight: "600",
    ground: true,
  });
}

/** A sum's face, size and weight as drawn: `money-m` — 20/24 in the text
 * face, 600, its figures even, never the condensed face below 22 (spec
 * §5.5; audit 2026-11-13, frame P2-8) — or `money-l`, 32/34 in the display
 * face, 800. */
export async function expectSumRole(
  sum: Locator,
  role: "money-m" | "money-l",
): Promise<void> {
  const drawn = await sum.evaluate((node) => {
    const style = getComputedStyle(node);
    return {
      condensed: style.fontFamily.includes("Fira Sans Extra Condensed"),
      size: style.fontSize,
      line: style.lineHeight,
      weight: style.fontWeight,
      figures: style.fontVariantNumeric,
    };
  });
  expect(drawn).toEqual(
    role === "money-m"
      ? {
          condensed: false,
          size: "20px",
          line: "24px",
          weight: "600",
          figures: "tabular-nums",
        }
      : {
          condensed: true,
          size: "32px",
          line: "34px",
          weight: "800",
          figures: drawn.figures,
        },
  );
}

/** A token's colour as the page computes it: `rgb(…)`. */
export function tokenColour(page: Page, name: string): Promise<string> {
  return page.evaluate((token) => {
    const probe = document.createElement("span");
    probe.style.color = `var(${token})`;
    document.body.append(probe);
    const colour = getComputedStyle(probe).color;
    probe.remove();
    return colour;
  }, name);
}

/**
 * A button taking no tap, drawn so and never faded (spec §6.4, §6.5, S12
 * №7; audit 2026-11-15, frame P2-7, sale P2-5). A way stepped back — the
 * secondary, a quiet one, a chip, a segment, the till held — on the fold,
 * its words in pencil, its edge dashed; one chosen keeps its fill and its
 * words, its edge dashed; the main as Telegram greys its MainButton, its
 * words in pencil on the hairline; a text button in pencil on nothing. Read
 * as it settles.
 */
export async function expectHeldLook(
  button: Locator,
  look: "stepped" | "chosen" | "main" | "text",
): Promise<void> {
  const page = button.page();
  await expect(button).toBeDisabled();
  await expect(button).toHaveCSS("opacity", "1");
  if (look !== "chosen")
    await expect(button).toHaveCSS(
      "color",
      await tokenColour(page, "--pencil"),
    );
  if (look === "stepped" || look === "chosen") {
    await expect(button).toHaveCSS("border-top-style", "dashed");
    await expect(button).toHaveCSS(
      "border-top-color",
      await tokenColour(page, "--edge"),
    );
  }
  if (look === "stepped")
    await expect(button).toHaveCSS(
      "background-color",
      await tokenColour(page, "--fold"),
    );
  else if (look === "main")
    await expect(button).toHaveCSS(
      "background-color",
      await tokenColour(page, "--hairline"),
    );
  else if (look === "text")
    await expect(button).toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
}

/** A confirming sheet's «not now» — «Скасувати», «Не скасовувати» — as
 * every one is drawn (spec S27 №4; audit 2026-11-15, frame P2-4): a text
 * button, no edge and nothing under it, 15/600 in the link's colour, its
 * target 44 high at least. */
export async function expectSheetCancel(button: Locator): Promise<void> {
  await expect(button).toBeVisible();
  await expect(button).toBeEnabled();
  expect(
    await button.evaluate((node) => {
      const probe = document.createElement("span");
      document.body.append(probe);
      // The link's colour, whatever the theme; in the light one it is the
      // ink's too, so the dark one is read as well — set and put back here,
      // with nothing drawn between.
      const linked = (): boolean => {
        probe.style.color = "var(--link)";
        return getComputedStyle(node).color === getComputedStyle(probe).color;
      };
      const root = document.documentElement;
      const was = root.dataset.theme;
      const here = linked();
      root.dataset.theme = "dark";
      const dark = linked();
      if (was === undefined) delete root.dataset.theme;
      else root.dataset.theme = was;
      probe.remove();
      const style = getComputedStyle(node);
      return {
        edge: style.borderTopWidth,
        fill: style.backgroundColor,
        size: style.fontSize,
        weight: style.fontWeight,
        link: here && dark,
        tall: node.getBoundingClientRect().height >= 44,
      };
    }),
  ).toEqual({
    edge: "0px",
    fill: "rgba(0, 0, 0, 0)",
    size: "15px",
    weight: "600",
    link: true,
    tall: true,
  });
  // Underlined, as every text button (audit 2026-11-18, frame P2-1).
  await expectTextLink(button);
}

/**
 * A text button, as every one is drawn (spec §5.5 `button-s`, the `link`
 * token «underlined»; audit 2026-11-18, frame P2-1): its words in the
 * link's colour in both themes, underlined 1 at 3 in their own colour, on
 * nothing, 15/600. `size: null` for one that keeps its line's face — «+ ще
 * N» in a line of goods, a phone; `pencil` for «Пізніше», in pencil.
 */
export async function expectTextLink(
  button: Locator,
  {
    size = "15px",
    pencil = false,
  }: { size?: string | null; pencil?: boolean } = {},
): Promise<void> {
  await expect(button).toBeVisible();
  const look = await button.evaluate(
    (node, [inPencil, sized]) => {
      const probe = document.createElement("span");
      document.body.append(probe);
      // Its colour whatever the theme: in the light one the link is the
      // ink's too, so the dark one is read as well — set and put back here,
      // with nothing drawn between.
      const ours = (): boolean => {
        probe.style.color = inPencil ? "var(--pencil)" : "var(--link)";
        return getComputedStyle(node).color === getComputedStyle(probe).color;
      };
      const root = document.documentElement;
      const was = root.dataset.theme;
      const here = ours();
      root.dataset.theme = "dark";
      const dark = ours();
      if (was === undefined) delete root.dataset.theme;
      else root.dataset.theme = was;
      probe.remove();
      const style = getComputedStyle(node);
      return {
        colour: here && dark,
        line: style.textDecorationLine,
        thickness: style.textDecorationThickness,
        offset: style.textUnderlineOffset,
        lineColour: style.textDecorationColor === style.color,
        // No edge seen: none, or one of nothing («Інші дні» keeps the
        // button's 1, transparent).
        edge:
          style.borderTopWidth === "0px" ||
          style.borderTopColor === "rgba(0, 0, 0, 0)",
        fill: style.backgroundColor,
        ...(sized ? { size: style.fontSize, weight: style.fontWeight } : {}),
      };
    },
    [pencil, size !== null] as const,
  );
  expect(look).toEqual({
    colour: true,
    line: "underline",
    thickness: "1px",
    offset: "3px",
    lineColour: true,
    edge: true,
    fill: "rgba(0, 0, 0, 0)",
    ...(size !== null ? { size, weight: "600" } : {}),
  });
}

/**
 * A link of its sentence on a line of its own, under its question (audit
 * 2026-11-18, frame P2-1 (б); audit 2026-11-20, sale P2-1): drawn as every
 * text button, 44 high at least, its name its own words alone, read with
 * its question, under it; `centredIn`, centred with a blank tag (±1).
 */
export async function expectAskedLink(
  link: Locator,
  question: string,
  { centredIn }: { centredIn?: Locator } = {},
): Promise<void> {
  await expectTextLink(link);
  await expect(link).toHaveAccessibleDescription(question);
  const asked = link.locator("xpath=..").getByText(question, { exact: true });
  const [over, under, tag] = await Promise.all([
    asked.boundingBox(),
    link.boundingBox(),
    centredIn?.boundingBox() ?? Promise.resolve(null),
  ]);
  if (!over || !under) throw new Error("not laid out");
  expect(under.height).toBeGreaterThanOrEqual(44);
  expect(under.y).toBeGreaterThanOrEqual(over.y + over.height - 1);
  if (centredIn) {
    if (!tag) throw new Error("not laid out");
    // At its words' width, never stretched across: one that filled the
    // tag would be centred too.
    expect(under.width).toBeLessThan(tag.width);
    expect(
      Math.abs(under.x + under.width / 2 - (tag.x + tag.width / 2)),
    ).toBeLessThanOrEqual(1);
  }
}

/**
 * A warning standing on its screen, never said (spec S28 №10 `meta`
 * `warning`; design-direction §4; audit 2026-11-20, orders-cash P2-2):
 * 14/500/19 in the warning's colour in both themes, the set's triangle 16
 * before the words, hidden from a reader, nothing round it, no role.
 */
export async function expectWarningLine(line: Locator): Promise<void> {
  await expect(line).toBeVisible();
  const look = await line.evaluate((node, triangle) => {
    const probe = document.createElement("span");
    document.body.append(probe);
    // Its colour whatever the theme, as a text button's is read.
    const ours = (): boolean => {
      probe.style.color = "var(--warning)";
      return getComputedStyle(node).color === getComputedStyle(probe).color;
    };
    const root = document.documentElement;
    const was = root.dataset.theme;
    const here = ours();
    root.dataset.theme = "dark";
    const dark = ours();
    if (was === undefined) delete root.dataset.theme;
    else root.dataset.theme = was;
    probe.remove();
    const style = getComputedStyle(node);
    const first = node.firstElementChild;
    const glyph = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    glyph.innerHTML = triangle;
    const box = first?.getBoundingClientRect();
    return {
      colour: here && dark,
      face: [style.fontSize, style.fontWeight, style.lineHeight],
      fill: style.backgroundColor,
      side: style.paddingLeft,
      triangle:
        first?.tagName.toLowerCase() === "svg" &&
        first.innerHTML === glyph.innerHTML,
      size: box ? [box.width, box.height] : null,
      hidden: first?.getAttribute("aria-hidden") ?? null,
      role: node.getAttribute("role"),
    };
  }, icons.warning);
  expect(look).toEqual({
    colour: true,
    face: ["14px", "500", "19px"],
    fill: "rgba(0, 0, 0, 0)",
    side: "0px",
    triangle: true,
    size: [16, 16],
    hidden: "true",
    role: null,
  });
}

/**
 * A field said wrong, under it (audit 2026-11-15, money P2-3; 2026-11-18,
 * frame P2-2): a line, never a refusal's plate — the crossed circle 16 by
 * its first line, 14/600/19 in the error's colour, nothing round it; read
 * out as an alert, as before.
 */
export async function expectFieldLine(
  line: Locator,
  { alert = true }: { alert?: boolean } = {},
): Promise<void> {
  await expect(line).toBeVisible();
  // One kept in sight after it was heard has no alert of its own (audit
  // 2026-11-20, goods P2-1 (а)): the same look.
  if (alert) await expect(line).toHaveAttribute("role", "alert");
  else await expect(line).not.toHaveAttribute("role");
  const look = await line.evaluate((node) => {
    const style = getComputedStyle(node);
    const mark = getComputedStyle(node, "::before");
    const probe = document.createElement("span");
    probe.style.color = "var(--danger)";
    document.body.append(probe);
    const danger = getComputedStyle(probe).color;
    probe.remove();
    return {
      fill: style.backgroundColor,
      padding: style.padding,
      corner: style.borderTopLeftRadius,
      size: style.fontSize,
      weight: style.fontWeight,
      line: style.lineHeight,
      colour: style.color === danger,
      mark: [mark.width, mark.height, mark.left, mark.top].join(" "),
    };
  });
  expect(look).toEqual({
    fill: "rgba(0, 0, 0, 0)",
    padding: "0px 0px 0px 22px",
    corner: "0px",
    size: "14px",
    weight: "600",
    line: "19px",
    colour: true,
    mark: "16px 16px 0px 1.5px",
  });
}

/**
 * A field and the line said wrong under it (audit 2026-11-20, frame P2-2):
 * the line, never the plate; the field marked wrong, read with the line, its
 * edge in the error's colour.
 */
export async function expectFieldSaidWrong(
  field: Locator,
  line: Locator,
): Promise<void> {
  await expectFieldLine(line);
  await expect(field).toHaveAttribute("aria-invalid", "true");
  const id = await line.getAttribute("id");
  expect(id, "the line's id").toBeTruthy();
  expect(
    (await field.getAttribute("aria-describedby"))?.split(" ") ?? [],
    "the field read with its line",
  ).toContain(id);
  await expect(field).toHaveCSS(
    "border-top-color",
    await tokenColour(field.page(), "--danger"),
  );
}

/** «+ ще N» and «Показати ще» under a list, one look wherever it stands
 * (spec §6.10; audit 2026-11-18, frame P2-4): the list's width, from its
 * side, 44 high at least, its edge, 15/600 in ink on nothing. */
export async function expectListMore(
  button: Locator,
  list: Locator,
): Promise<void> {
  await expect(button).toBeVisible();
  // The strip itself, wherever its parent would stretch a quiet button to
  // the same width (review of audit 2026-11-20, batch 3).
  await expect(button).toHaveClass(/\blist-more\b/);
  const page = button.page();
  const [box, of] = [await button.boundingBox(), await list.boundingBox()];
  if (!box || !of) throw new Error("the list or its «+ ще» not laid out");
  expect(Math.abs(box.x - of.x), "from the list's side").toBeLessThanOrEqual(1);
  expect(
    Math.abs(box.width - of.width),
    "the list's width",
  ).toBeLessThanOrEqual(1);
  expect(box.height).toBeGreaterThanOrEqual(44);
  await expect(button).toHaveCSS("border-top-width", "1px");
  await expect(button).toHaveCSS(
    "border-top-color",
    await tokenColour(page, "--edge"),
  );
  await expect(button).toHaveCSS("color", await tokenColour(page, "--ink"));
  await expect(button).toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
  await expect(button).toHaveCSS("font-size", "15px");
  await expect(button).toHaveCSS("font-weight", "600");
}

/** A press on its way — «Показати ще», «Спробувати ще раз» — keeps its own
 * look, never the dashed «not now»: its words in `words`, the eyelet's ring
 * turning before them, and no second tap (audit 2026-11-22, frame P2-2). */
export async function expectPressed(
  button: Locator,
  words: "--ink" | "--link",
): Promise<void> {
  await expect(button).toHaveClass(/\bpressed\b/);
  await expect(button).toBeDisabled();
  const ring = button.locator(":scope > .eyelet-spin:first-child");
  await expect(ring).toBeVisible();
  await expect(ring).not.toHaveCSS("animation-name", "none");
  await expect(button).not.toHaveCSS("border-top-style", "dashed");
  await expect(button).toHaveCSS(
    "color",
    await tokenColour(button.page(), words),
  );
  await expect(button).toHaveCSS("opacity", "1");
}

/** What a screen read, read again as the app comes back and failed: its
 * plate over it, under `where`. Asked again by the plate's «Спробувати ще
 * раз» while the server is slow, the press keeps its look, its ring
 * turning, and a second press asks nothing more; answered, the plate goes
 * (audit 2026-11-28, orders-cash P2-1). `url` is the read's route, the
 * screen's own stub answering it otherwise. */
export async function heldReread(
  page: Page,
  url: string,
  where: Locator,
): Promise<void> {
  let mode: "fail" | "hold" = "fail";
  let asked = 0;
  let answer = (): void => undefined;
  const held = new Promise<void>((done) => {
    answer = done;
  });
  const reread = async (route: Route): Promise<void> => {
    if (mode === "fail") {
      await route.fulfill({
        status: 500,
        json: { code: "INTERNAL_ERROR", message: "Internal error" },
      });
      return;
    }
    asked += 1;
    await held;
    await route.fallback();
  };
  await page.route(url, reread);
  const plate = where.locator(".read-failure");
  const retry = plate.getByRole("button", { name: "Спробувати ще раз" });
  await expect(async () => {
    await comeBack(page);
    await expect(retry).toBeVisible({ timeout: 1_000 });
  }).toPass();
  mode = "hold";
  await retry.click();
  await expectPressed(retry, "--ink");
  await expect.poll(() => asked).toBe(1);
  await retry.click({ force: true });
  answer();
  await expect(plate).toHaveCount(0);
  await page.unroute(url, reread);
  expect(asked).toBe(1);
}

/** A press asking the server where no line says so beside it (`Asking`):
 * its own words, «Чекаємо на сервер» unseen; where motion is reduced its
 * ring stands, dashed, and «Чекаємо на сервер» stands in its words' place —
 * one line, its height (and `around`'s) kept, a strip its width — its name
 * still its words (audit 2026-11-28, frame P2-1). Motion is left not
 * reduced. */
export async function expectAsking(
  button: Locator,
  name: string,
  { strip = false, around }: { strip?: boolean; around?: Locator } = {},
): Promise<void> {
  const page = button.page();
  const waiting = button.getByText("Чекаємо на сервер", { exact: true });
  const words = button.locator(".asking-words");
  type Box = NonNullable<Awaited<ReturnType<Locator["boundingBox"]>>>;
  const box = async (of: Locator): Promise<Box> => {
    const at = await of.boundingBox();
    if (!at) throw new Error("not laid out");
    return at;
  };
  await expect(button).toHaveAccessibleName(name);
  await expect(words).toHaveText(name);
  await expect(waiting).toBeHidden();
  expect((await box(words)).width).toBeGreaterThan(1);
  const was = await box(button);
  const wasAround = around ? await box(around) : null;
  await page.emulateMedia({ reducedMotion: "reduce" });
  try {
    await expect(waiting).toBeVisible();
    await expect(button).toHaveAccessibleName(name);
    expect((await box(words)).width).toBeLessThanOrEqual(1);
    expect(await waiting.evaluate((node) => node.getClientRects().length)).toBe(
      1,
    );
    const now = await box(button);
    expect(Math.abs(now.height - was.height)).toBeLessThanOrEqual(1);
    if (strip) expect(Math.abs(now.width - was.width)).toBeLessThanOrEqual(1);
    if (around && wasAround)
      expect(
        Math.abs((await box(around)).height - wasAround.height),
      ).toBeLessThanOrEqual(1);
    const ring = button.locator(":scope > .eyelet-spin:first-child");
    await expect(ring).toHaveCSS("animation-name", "none");
    await expect(ring).toHaveCSS("border-top-style", "dashed");
  } finally {
    await page.emulateMedia({ reducedMotion: "no-preference" });
  }
  await expect(waiting).toBeHidden();
}

/** A text button with a sign — «←», «+», «×», «ⓘ … ›» — told by its sign,
 * never underlined (audit 2026-11-18, frame P2-1). */
export async function expectSignedLink(button: Locator): Promise<void> {
  await expect(button).toBeVisible();
  await expect(button).toHaveCSS("text-decoration-line", "none");
}

/**
 * A way on from its sentence, told by its sign (spec §5.5 `button-s`, the
 * `link` token; audit 2026-11-22, money P2-2, orders-cash P2-2), as «Спершу
 * запишіть видане з каси ›» is drawn: nothing round it — no edge, no fill —
 * its words in the link's colour in both themes, 15/600, never underlined,
 * 44 high at least, its words' width at its block's left edge, the set's
 * chevron 16 in pencil after them. `held`: taking no tap, its words in
 * pencil, still nothing round it — never the dashed «not now».
 */
export async function expectSignLink(
  button: Locator,
  name: string,
  { held = false }: { held?: boolean } = {},
): Promise<void> {
  await expectLinkChevron(button, name);
  if (held) await expect(button).toBeDisabled();
  else await expect(button).toBeEnabled();
  const look = await button.evaluate((node, inPencil) => {
    const probe = document.createElement("span");
    document.body.append(probe);
    // Its colour whatever the theme: in the light one the link is the
    // ink's too, so the dark one is read as well — set and put back here,
    // with nothing drawn between.
    const ours = (): boolean => {
      probe.style.color = inPencil ? "var(--pencil)" : "var(--link)";
      return getComputedStyle(node).color === getComputedStyle(probe).color;
    };
    const root = document.documentElement;
    const was = root.dataset.theme;
    const here = ours();
    root.dataset.theme = "dark";
    const dark = ours();
    if (was === undefined) delete root.dataset.theme;
    else root.dataset.theme = was;
    probe.remove();
    const style = getComputedStyle(node);
    const block = node.parentElement;
    if (block === null) throw new Error("no block");
    // As laid out, never as drawn: a stub turned 1.5° widens every box.
    if (!(node instanceof HTMLElement)) throw new Error("not an element");
    const from =
      node.offsetParent === block
        ? node.offsetLeft
        : node.offsetLeft - block.offsetLeft - block.clientLeft;
    const width = node.style.width;
    node.style.width = "max-content";
    const words = node.offsetWidth;
    node.style.width = width;
    return {
      colour: here && dark,
      edge: [
        style.borderTopWidth,
        style.borderRightWidth,
        style.borderBottomWidth,
        style.borderLeftWidth,
      ],
      fill: style.backgroundColor,
      size: style.fontSize,
      weight: style.fontWeight,
      line: style.textDecorationLine,
      opacity: style.opacity,
      tall: node.offsetHeight >= 44,
      atLeft:
        Math.abs(from - parseFloat(getComputedStyle(block).paddingLeft)) <= 1,
      snug: Math.abs(words - node.offsetWidth) <= 1,
    };
  }, held);
  expect(look).toEqual({
    colour: true,
    edge: ["0px", "0px", "0px", "0px"],
    fill: "rgba(0, 0, 0, 0)",
    size: "15px",
    weight: "600",
    line: "none",
    opacity: "1",
    tall: true,
    atLeft: true,
    snug: true,
  });
}

/** The shared empty place (spec §6.28; audit after stage 2, frame P2-1):
 * the blank tag 64 square in the edge, its one line 17/600 in ink — one
 * markup wherever nothing is yet. */
export async function expectEmpty(
  empty: Locator,
  line: string | RegExp,
): Promise<void> {
  await expect(empty).toHaveClass(/(?:^|\s)orders-empty(?:\s|$)/);
  const mark = empty.locator(":scope > svg.orders-empty-mark");
  await expect(mark).toBeVisible();
  const box = await mark.boundingBox();
  expect([box?.width, box?.height]).toEqual([64, 64]);
  const said = await empty.evaluate(() => {
    const probe = document.createElement("span");
    document.body.append(probe);
    const read = (name: string): string => {
      probe.style.color = `var(${name})`;
      return getComputedStyle(probe).color;
    };
    const colours = { edge: read("--edge"), ink: read("--ink") };
    probe.remove();
    return colours;
  });
  await expect(mark).toHaveCSS("color", said.edge);
  const title = empty.locator(":scope > .t-row");
  await expect(title).toHaveText(line);
  await expect(title).toHaveCSS("font-size", "17px");
  await expect(title).toHaveCSS("font-weight", "600");
  await expect(title).toHaveCSS("color", said.ink);
}

/** Found nothing on a screen (audit 2026-11-18, goods P2-4): the shared
 * empty place, its line heard as it comes. */
export async function nothingFound(
  where: Page | Locator,
  line: string,
): Promise<Locator> {
  const none = where.locator(".orders-empty").filter({ hasText: line });
  await expectEmpty(none, line);
  await expect(
    where.getByRole("status").filter({ hasText: "Нічого не знайшли" }),
  ).toHaveText(line);
  return none;
}

/* «Початкові залишки»' list (goods task list after stage 2, P0-1). */

/** A way of the list's tag's ⋯, once its sheet takes a tap (goods task
 * list after stage 2, P0-1): «Додати файл», «Додати рядки вручну»,
 * «Файли списку · N», «Відхилити список». */
export async function listWay(page: Page, way: string | RegExp): Promise<void> {
  await page.getByRole("button", { name: "Дії зі списком" }).click();
  const sheet = page.getByRole("dialog");
  await expect(sheet).toHaveAttribute("data-ready", "");
  await sheet.getByRole("button", { name: way }).click();
}

/** «Відхилити список», ⋯'s: why, then «Так, відхилити» in its sheet. */
export async function rejectList(page: Page, reason: string): Promise<void> {
  await listWay(page, "Відхилити список");
  const sheet = page.getByRole("dialog", { name: /^Відхилити «/ });
  await expect(sheet).toHaveAttribute("data-ready", "");
  await sheet.getByLabel("Чому відхиляємо").fill(reason);
  await sheet.getByRole("button", { name: "Так, відхилити" }).click();
  await expect(sheet).toHaveCount(0);
}

/** A part removed on «Файли списку»: its question's sheet, «Так,
 * прибрати» (P0-1). */
export async function removePart(
  page: Page,
  part: Locator,
  button: string,
): Promise<Locator> {
  await part.getByRole("button", { name: button }).click();
  const sheet = page.getByRole("dialog", { name: `${button}?` });
  await expect(sheet).toHaveAttribute("data-ready", "");
  await sheet.getByRole("button", { name: "Так, прибрати" }).click();
  return sheet;
}

/**
 * A result's main under the thumb (spec §6.5; audit 2026-11-13, frame P2-9,
 * sale P1-2): its dock's bottom on the menu's top (±1 px) — or on the
 * screen's foot where the menu stands aside — as the result is first seen,
 * and a result the screen holds whole never scrolls. Its one button the
 * screen's main.
 */
export async function dockOnMenu(
  page: Page,
  { scrolls = false }: { scrolls?: boolean } = {},
): Promise<Locator> {
  const dock = page.locator(".result-screen > .result-dock");
  await expect(dock).toHaveCount(1);
  await expect(dock).toBeInViewport({ ratio: 1 });
  const [bottom, floor, page_, seen] = await dock.evaluate((node) => {
    const menu = document.querySelector("nav.tab-bar");
    return [
      node.getBoundingClientRect().bottom,
      menu ? menu.getBoundingClientRect().top : window.innerHeight,
      document.documentElement.scrollHeight,
      window.innerHeight,
    ];
  });
  expect(Math.abs(bottom - floor)).toBeLessThanOrEqual(1);
  if (!scrolls) expect(page_).toBeLessThanOrEqual(seen);
  return dock;
}

/**
 * What is still owed, as a list's row says it (spec §4; audit 2026-11-13,
 * sale P2-3): the sum in the debt's colour, its minus arrow before it — one
 * such in `scope`; on one line, and at 4.5:1 on the ground it stands on
 * (audit 2026-11-15, sale P2-4, orders-cash P2-1), whatever the theme —
 * `theme` named, its own debt colour proven to be that theme's (light
 * #a1380e, dark #ff9d6e).
 */
export async function expectOwed(
  scope: Locator,
  sum: string,
  theme?: "light" | "dark",
): Promise<void> {
  const left = scope.locator(".owed-left");
  await expect(left).toHaveText(sum);
  await expect(left.locator("svg.icon")).toHaveCount(1);
  const [colour, owed, ratio, rows] = await left.evaluate((node) => {
    const probe = document.createElement("i");
    probe.style.color = "var(--owed)";
    node.append(probe);
    const want = getComputedStyle(probe).color;
    probe.remove();
    const channels = (value: string): number[] =>
      (value.match(/[\d.]+/g) ?? []).map(Number);
    // The first ground with no see-through, from the sum outwards.
    let ground = "rgb(255, 255, 255)";
    for (let at: Element | null = node; at; at = at.parentElement) {
      const back = getComputedStyle(at).backgroundColor;
      const [, , , alpha = 1] = channels(back);
      if (alpha >= 1) {
        ground = back;
        break;
      }
    }
    const luminance = (value: string): number => {
      const [r, g, b] = channels(value).map((c) => {
        const v = c / 255;
        return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
      });
      return 0.2126 * (r ?? 0) + 0.7152 * (g ?? 0) + 0.0722 * (b ?? 0);
    };
    const [a, b] = [luminance(want), luminance(ground)];
    // Its rows: the words' boxes, one top for one line.
    const tops = new Set(
      [...node.getClientRects()].map((rect) => Math.round(rect.top)),
    );
    return [
      getComputedStyle(node).color,
      want,
      (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05),
      tops.size,
    ] as const;
  });
  expect(colour).toBe(owed);
  if (theme)
    expect(owed).toBe(
      theme === "dark" ? "rgb(255, 157, 110)" : "rgb(161, 56, 14)",
    );
  expect(ratio).toBeGreaterThanOrEqual(4.5);
  expect(rows).toBe(1);
}

/**
 * A link's way on (audit 2026-11-13, orders-cash P2-1): never a typed «›»,
 * the set's chevron 16 in pencil after its words and on their line, hidden
 * from a reader — the link's name its words alone, as before. A fold's
 * chevron the same (frame P2-3).
 */
export async function expectLinkChevron(
  link: Locator,
  name: string | RegExp,
): Promise<void> {
  await expect(link).toBeVisible();
  await expect(link).not.toContainText("›");
  await expect(link).toHaveAccessibleName(name);
  await expect(link.locator(CHEVRON)).toHaveCount(1);
  const look = await link.evaluate(
    (button, [want, chevronOf]) => {
      const chevron = button.querySelector(chevronOf);
      if (chevron === null) throw new Error("no chevron");
      const probe = document.createElementNS(chevron.namespaceURI, "svg");
      probe.innerHTML = want;
      const pencil = document.createElement("span");
      pencil.style.color = "var(--pencil)";
      document.body.append(pencil);
      const colour = getComputedStyle(pencil).color;
      pencil.remove();
      const texts = [...button.childNodes].filter(
        (child) =>
          child.nodeType === Node.TEXT_NODE && child.textContent?.trim(),
      );
      const first = texts[0];
      const last = texts.at(-1);
      if (first === undefined || last === undefined)
        throw new Error("no words");
      const range = document.createRange();
      range.setStartBefore(first);
      range.setEndAfter(last);
      const words = range.getBoundingClientRect();
      const box = chevron.getBoundingClientRect();
      const middle = box.top + box.height / 2;
      // Its size as laid out: a stub turned 1.5° widens every box drawn.
      const laid = getComputedStyle(chevron);
      return {
        set: chevron.innerHTML === probe.innerHTML,
        size: [parseFloat(laid.width), parseFloat(laid.height)],
        pencil: getComputedStyle(chevron).color === colour,
        after: box.left >= words.right,
        line: middle >= words.top && middle <= words.bottom,
        hidden: chevron.getAttribute("aria-hidden"),
      };
    },
    [icons["chevron-right"], CHEVRON] as const,
  );
  expect(look).toEqual({
    set: true,
    size: [16, 16],
    pencil: true,
    after: true,
    line: true,
    hidden: "true",
  });
}

/** A link's chevron, or a fold's. */
const CHEVRON = "svg:is(.link-chevron, .fold-chevron)";

/** How far a link's chevron is turned, in degrees: 0 unturned. */
export async function chevronTurn(link: Locator): Promise<number> {
  return link.locator(CHEVRON).evaluate((node) => {
    const { transform } = getComputedStyle(node);
    if (transform === "none") return 0;
    const matrix = new DOMMatrix(transform);
    return Math.round((Math.atan2(matrix.b, matrix.a) * 180) / Math.PI);
  });
}

/**
 * What opens in place (audit 2026-11-13, frame P2-3): one look and one say
 * — a quiet button of a finger's height, its words, the set's chevron 16
 * in pencil after them, unturned while shut and pointing at nothing; open,
 * turned a quarter and pointing at what stands under it. Left open.
 */
export async function expectFold(
  fold: Locator,
  name: string | RegExp,
  opened: Locator,
): Promise<void> {
  await expectLinkChevron(fold, name);
  expect((await fold.boundingBox())?.height ?? 0).toBeGreaterThanOrEqual(44);
  await expect(fold).toHaveAttribute("aria-expanded", "false");
  await expect(fold).not.toHaveAttribute("aria-controls");
  expect(await chevronTurn(fold)).toBe(0);
  await expect(opened).toHaveCount(0);
  await fold.click();
  await expect(fold).toHaveAttribute("aria-expanded", "true");
  await expect(opened).toBeVisible();
  const id = (await opened.getAttribute("id")) ?? "";
  expect(id).not.toBe("");
  await expect(fold).toHaveAttribute("aria-controls", id);
  await expect.poll(() => chevronTurn(fold)).toBe(90);
}

/**
 * A result's heading (spec §6.30): `t-sheet` 24/26, 800, in the display
 * face, on one line unless its words may wrap, its check 28 before the
 * words (audit 2026-11-13, money P2-2 (а)).
 */
export async function expectResultHeading(
  title: Locator,
  { wraps = false }: { wraps?: boolean } = {},
): Promise<void> {
  await expect(title).toBeVisible();
  const look = await title.evaluate((node) => {
    const style = getComputedStyle(node);
    const probe = document.createElement("span");
    probe.style.fontFamily = "var(--font-display)";
    document.body.append(probe);
    const display = getComputedStyle(probe).fontFamily;
    probe.remove();
    const words = [...node.childNodes].find(
      (child) => child.nodeType === Node.TEXT_NODE && child.textContent?.trim(),
    );
    if (words === undefined) throw new Error("no words");
    const range = document.createRange();
    range.selectNodeContents(words);
    const check = node.querySelector(":scope > svg.recorded-mark");
    return {
      size: style.fontSize,
      weight: style.fontWeight,
      line: style.lineHeight,
      display: style.fontFamily === display,
      lines: range.getClientRects().length,
      check: check?.getBoundingClientRect().width,
    };
  });
  expect(look).toEqual({
    size: "24px",
    weight: "800",
    line: "26px",
    display: true,
    lines: wraps ? look.lines : 1,
    check: 28,
  });
}

/**
 * A section's caption (spec §4, «підпис розділу»; audit 2026-11-13,
 * orders-cash P2-2): `t-label` — 13/700 on a line of 16, in capitals by
 * the style, tracked 0.06 em, in pencil, in the text face whatever its
 * heading's level — as the card's «У посилці».
 */
export async function expectCaption(caption: Locator): Promise<void> {
  await expect(caption).toBeVisible();
  await expect(caption).toHaveClass(/(?:^|\s)t-label(?:\s|$)/);
  const look = await caption.evaluate((node) => {
    const style = getComputedStyle(node);
    const pencil = document.createElement("span");
    pencil.style.color = "var(--pencil)";
    document.body.append(pencil);
    const colour = getComputedStyle(pencil).color;
    pencil.remove();
    const text = document.createElement("span");
    text.style.fontFamily = "var(--font-text)";
    document.body.append(text);
    const face = getComputedStyle(text).fontFamily;
    text.remove();
    return {
      case: style.textTransform,
      size: style.fontSize,
      weight: style.fontWeight,
      line: style.lineHeight,
      tracking: style.letterSpacing,
      pencil: style.color === colour,
      text: style.fontFamily === face,
    };
  });
  expect(look).toEqual({
    case: "uppercase",
    size: "13px",
    weight: "700",
    line: "16px",
    tracking: "0.78px",
    pencil: true,
    text: true,
  });
}

/**
 * A kept operation's stub on its own screen, as S12 draws it (audit
 * 2026-11-15, frame P2-9): in the place the screen's header gives, right
 * after it — under the title and the line — and over the screen's own
 * blocks; the title is `title` — none where the screen's name is on its
 * own tag under the line, as a model's. Measured once it has come to
 * rest. A result's screen, or one hidden under another, gives no place
 * (review).
 */
export async function ownStub(
  page: Page,
  title: string | RegExp | null,
  heading: string | RegExp,
): Promise<Locator> {
  const stub = page
    .locator("header.screen-header + .under-header > .stub-notice")
    .filter({ has: page.getByRole("heading", { name: heading }) });
  await expect(stub).toHaveCount(1);
  // The stub's own sway or tear; never its check line's ring, which turns
  // while it is asked (review).
  await stub
    .locator(":scope > .stub")
    .evaluate((node) =>
      Promise.all(
        node
          .getAnimations()
          .map((each) => each.finished.catch(() => undefined)),
      ),
    );
  // Its place no box of its own: the stub is the screen's next block.
  await expect(stub.locator("xpath=..")).toHaveCSS("display", "contents");
  const header =
    title === null
      ? page.locator("header.screen-header")
      : page.locator("header.screen-header").filter({
          has: page.getByRole("heading", { level: 1, name: title }),
        });
  await expect(header).toHaveCount(1);
  const top = await header.boundingBox();
  const box = await stub.boundingBox();
  if (!top || !box) throw new Error("not laid out");
  expect(top.y + top.height).toBeLessThanOrEqual(box.y + 0.5);
  return stub;
}

/**
 * A total's line — «Разом», «Зараз … · винен …», a return's — as one rule
 * (spec §6.15; audit 2026-11-18, frame P2-5, orders-cash P2-1): its words
 * `meta` 14/500/19 in pencil, each sum in it money-l 32/34, 800, in ink.
 */
export async function expectTotal(
  page: Page,
  total: Locator,
  sums = 1,
): Promise<void> {
  const pencil = await tokenColour(page, "--pencil");
  const ink = await tokenColour(page, "--ink");
  await expect(total).toHaveCSS("font-size", "14px");
  await expect(total).toHaveCSS("font-weight", "500");
  await expect(total).toHaveCSS("line-height", "19px");
  await expect(total).toHaveCSS("color", pencil);
  const figures = total.locator(".sum");
  await expect(figures).toHaveCount(sums);
  for (const sum of await figures.all()) {
    await expect(sum).toHaveCSS("font-size", "32px");
    await expect(sum).toHaveCSS("line-height", "34px");
    await expect(sum).toHaveCSS("font-weight", "800");
    await expect(sum).toHaveCSS("color", ink);
  }
}

/** A drawer's stand-in, as the store asked for has it: the journey's own as
 * given; another store's never counted. One close answered for two stores
 * is one read asked twice, and the console warns of it as if the app did. */
export function drawerFor(
  route: Route,
  own: Record<string, unknown>,
): Record<string, unknown> {
  const asked = new URL(route.request().url()).searchParams.get("store_id");
  return asked === own.store_id
    ? own
    : {
        ...own,
        store_id: asked,
        last_close: null,
        next_is_opening: true,
        reason_owed: null,
      };
}

/** The phone's keyboard, as Telegram on an iPhone brings it (its own source,
 * 2026-12-23): the page cut to what is left, told so as its steady height,
 * then scrolled until the field stands just above the keyboard. */
export async function keyboardUp(page: Page, left: number): Promise<void> {
  const width = page.viewportSize()?.width ?? 0;
  await tellHeight(page, left);
  await page.setViewportSize({ width, height: left });
  await page.evaluate(() => {
    const field = document.activeElement;
    if (!field) throw new Error("no field");
    const { top } = field.getBoundingClientRect();
    window.scrollTo(0, window.scrollY + top + 60 - window.innerHeight);
  });
}

/** Telegram says how high its window for the app is now. */
export function tellHeight(page: Page, height: number): Promise<void> {
  return page.evaluate((height) => {
    window.dispatchEvent(
      new MessageEvent("message", {
        data: JSON.stringify({
          eventType: "viewport_changed",
          eventData: {
            height,
            width: window.innerWidth,
            is_expanded: true,
            is_state_stable: true,
          },
        }),
        source: window.parent,
      }),
    );
  }, height);
}
