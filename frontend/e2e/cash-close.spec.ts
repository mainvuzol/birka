import {
  closeSheet,
  confirmClose,
  dockOnMenu,
  drawerFor,
  expectCaption,
  expectSheetCancel,
  test,
  expect,
  expectSignLink,
  menu,
  moveSheet,
  openStore,
  section,
  expectOneSticker,
  expectHeldLook,
  expectAsking,
  expectPressed,
  expectWarningLine,
  resultJustStood,
  resultTakesPresses,
  NEXT,
  deviceFace,
  expectWholeSum,
} from "./fixtures";
import type { Locator, Page, Request } from "@playwright/test";
import { createHmac, randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { icons } from "../src/shared/icons";
import type { IconName } from "../src/shared/icons";

/**
 * «Каса»'s close under the approved design (cash task list, P0-1..P0-3;
 * «Усе на бірці» sections task list, P1-1..P1-3): where the drawer stands in
 * one line and the count as an ink tag; the count a task's screen, the
 * app's keypad and «Закрити касу» in its dock, «Так, закрити» in a sheet;
 * the close's stub, every figure on it the server's. The drawer is stubbed,
 * so each state is the one each journey asks for.
 */

interface Fixture {
  network_cash_seller_telegram_user_id: string;
  network_owner_telegram_user_id: string;
  network_cash_store_id: string;
}
const fixture = JSON.parse(
  readFileSync(
    process.env.BIRKA_E2E_FIXTURE ?? "/tmp/birka-orders-ui-fixture.json",
    "utf8",
  ),
) as Fixture;
const store = fixture.network_cash_store_id;
const olya = fixture.network_cash_seller_telegram_user_id;
const owner = fixture.network_owner_telegram_user_id;

function initData(telegramUserId: string): string {
  const fields = new URLSearchParams({
    auth_date: String(Math.floor(Date.now() / 1000)),
    user: `{"id":${telegramUserId},"first_name":"Оля"}`,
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

function launch(
  telegramUserId: string,
  options: { theme?: Record<string, string>; version?: string } = {},
): string {
  const fields = new URLSearchParams({
    auth_date: String(Math.floor(Date.now() / 1000)),
    user: `{"id":${telegramUserId},"first_name":"Оля"}`,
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
  if (options.theme)
    hash.set("tgWebAppThemeParams", JSON.stringify(options.theme));
  if (options.version) hash.set("tgWebAppVersion", options.version);
  return `/#${hash.toString()}`;
}

const lastClose = {
  id: "7b1c2d3e-0000-4000-8000-00000000c101",
  number: 3,
  business_day: "2026-10-20",
  closed_at: "2026-10-20T17:14:00Z",
  closed_by: "Олена",
  mine: false,
};

type Drawer = Record<string, unknown>;

function drawer(over: Drawer = {}): Drawer {
  return {
    store_id: store,
    store_name: "Каса",
    store_state: "ACTIVE",
    last_close: lastClose,
    next_is_opening: false,
    closed_today: false,
    may_close: true,
    movement_kinds: ["EXPENSES", "SUPPLIER_COURIER"],
    may_correct: false,
    movements: [],
    unclosed_days: [],
    reason_owed: null,
    ...over,
  };
}

const zero = {
  came_in: "0.00",
  went_out: "0.00",
  corrected: "0.00",
  net: "0.00",
};

function closeOf(over: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    id: randomUUID(),
    number: 4,
    business_day: "2026-10-21",
    closed_at: new Date().toISOString(),
    closed_by: "Оля",
    mine: true,
    store_id: store,
    store_name: "Каса",
    opening: false,
    since: lastClose.closed_at,
    counted: "2000.00",
    expected: "2000.00",
    difference: "0.00",
    card: {
      came_in: "700.00",
      went_out: "0.00",
      corrected: "0.00",
      net: "700.00",
    },
    transfer: zero,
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
    ...over,
  };
}

/**
 * The drawer as the server would say it: `now` read on every GET, and a
 * close answered with `answer` — or refused, when it is a status. Returns
 * the closes sent and how many times the drawer was read.
 */
async function stubDrawer(
  page: Page,
  state: {
    now: Drawer;
    answer: Record<string, unknown> | number;
    /** The server out of reach for the drawer's reads. */
    lost?: boolean;
    /** The drawer's reads answered only once this settles. */
    hold?: Promise<void>;
  },
): Promise<{ closes: Request[]; reads: () => number }> {
  const closes: Request[] = [];
  let reads = 0;
  await page.route("**/api/v1/cash/drawer?**", async (route) => {
    reads += 1;
    if (state.lost) {
      await route.abort("connectionreset");
      return;
    }
    if (state.hold) await state.hold;
    await route.fulfill({ json: drawerFor(route, state.now) });
  });
  await page.route("**/api/v1/cash/closes?**", async (route, request) => {
    if (request.method() === "GET") {
      await route.fulfill({ json: { items: [], has_more: false } });
      return;
    }
    closes.push(request);
    if (typeof state.answer === "number") {
      await route.fulfill({
        status: state.answer,
        json: {
          code: "VALIDATION_ERROR",
          message: "Request failed validation",
          details: {
            reason: "ALREADY_CLOSED_TODAY",
            recorded: false,
            closed_at: new Date().toISOString(),
            closed_by: "Олена",
          },
        },
      });
      return;
    }
    const answered = state.answer;
    // Read again after the close: closed today, by this person.
    state.now = drawer({
      last_close: { ...lastClose, ...answered, mine: true },
      closed_today: true,
      reason_owed:
        answered.reason_required === true && answered.reason === null
          ? answered
          : null,
    });
    await route.fulfill({ status: 201, json: answered });
  });
  await page.route("**/api/v1/cash/closes/*", async (route) => {
    await route.fulfill({
      json: typeof state.answer === "number" ? {} : state.answer,
    });
  });
  return { closes, reads: () => reads };
}

async function cash(
  page: Page,
  who = olya,
  options: { theme?: Record<string, string>; version?: string } = {},
): Promise<void> {
  await page.goto("about:blank");
  await page.goto(launch(who, options));
  await openStore(page, /^Каса CASH/);
  await section(page, "Каса");
  await expect(
    page.getByRole("heading", { name: "Каса", exact: true }),
  ).toBeVisible();
}

/** Whether the one icon in `where` is the set's `name`, as the page reads
 * both. */
function drawn(where: Locator, name: IconName): Promise<boolean> {
  return where.locator(".icon").evaluate((svg, want) => {
    const probe = document.createElementNS(svg.namespaceURI, "svg");
    probe.innerHTML = want;
    return svg.innerHTML === probe.innerHTML;
  }, icons[name]);
}

/** A result's title as it is drawn: its size, line and weight, how many
 * lines its words take, and whether its eyelet stands beside the first. */
async function titleLook(title: Locator): Promise<{
  size: string;
  line: string;
  weight: string;
  lines: number;
  beside: boolean;
}> {
  return title.evaluate((node) => {
    const style = getComputedStyle(node);
    const words = [...node.childNodes].find(
      (child) => child.nodeType === Node.TEXT_NODE && child.textContent?.trim(),
    );
    if (words === undefined) throw new Error("no words");
    const range = document.createRange();
    range.selectNodeContents(words);
    const rects = [...range.getClientRects()];
    const first = rects[0];
    const eyelet = node.querySelector("svg")?.getBoundingClientRect();
    const middle = eyelet && (eyelet.top + eyelet.bottom) / 2;
    return {
      size: style.fontSize,
      line: style.lineHeight,
      weight: style.fontWeight,
      lines: new Set(rects.map((rect) => Math.round(rect.top))).size,
      // Before the words, its middle on their first line — never between
      // two lines, as a centred row would put it (review).
      beside:
        first !== undefined &&
        eyelet !== undefined &&
        middle !== undefined &&
        eyelet.right <= first.left + 1 &&
        middle >= first.top &&
        middle <= first.bottom,
    };
  });
}

function card(page: Page): Locator {
  return page.getByRole("button", { name: "Закрити касу", exact: true });
}

function field(page: Page): Locator {
  return page.getByLabel("Скільки готівки в касі зараз");
}

test("«Каса» says where the drawer stands in one line, the count as an ink tag, and the other tasks as rows with a chevron — nothing to read before the count", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await stubDrawer(page, { now: drawer(), answer: closeOf() });
  await cash(page);
  await expect(page.locator(".cash-context")).toHaveText(
    /^Каса відкрита · останнє закриття 20\.10, \d{2}:\d{2} · Олена$/,
  );
  await expect(card(page)).toHaveAccessibleDescription(
    "Скільки мало бути — покажемо після підрахунку",
  );
  // The seller's rows: cash out, and the way of their own operations.
  const rows = page.locator(".cash-row");
  await expect(rows).toHaveCount(2);
  await expect(
    page.getByRole("button", { name: "Видати з каси", exact: true }),
  ).toHaveAccessibleDescription("Витрати, кур’єру постачальника");
  await expect(
    page.getByRole("button", { name: "Змінити спосіб оплати", exact: true }),
  ).toHaveAccessibleDescription("Ваші операції до закриття");
  for (const gone of ["Внести в касу", "Закриття", "Оновити"])
    await expect(
      page.getByRole("button", { name: gone, exact: true }),
    ).toHaveCount(0);
  // Above the first row only the line and the card, the heading over them:
  // the reminders are on the count's screen (owner decision, 2026-10-21, В1
  // (а)).
  for (const reminder of [
    /Поки рахуєте/,
    /Перед підрахунком/,
    /Якщо сервер не відповідав/,
    /на іншому телефоні/,
  ])
    await expect(page.getByText(reminder)).toHaveCount(0);
  const above = await page.locator("section.cash").evaluate((section) => {
    const first = section.querySelector(".cash-row");
    if (!first) return [];
    const top = first.getBoundingClientRect().top;
    return [...section.children]
      .filter((child) => child.getBoundingClientRect().bottom <= top + 1)
      .map((child) => child.tagName.toLowerCase() + "." + child.className);
  });
  expect(above).toEqual(["p.cash-context", "button.cash-card tag-row"]);
  // The ink tag (spec §6.11): 112 high at least, the rows 64 with their
  // chevron.
  expect((await card(page).boundingBox())?.height ?? 0).toBeGreaterThanOrEqual(
    112,
  );
  for (const row of await rows.all()) {
    expect((await row.boundingBox())?.height ?? 0).toBeGreaterThanOrEqual(64);
    await expect(row.locator(".icon")).toHaveCount(1);
  }
  // The heading over the card, on the page (spec §6.2; «Усе на бірці» task
  // list, P0-4).
  const heading = await page
    .getByRole("heading", { name: "Каса", exact: true, level: 1 })
    .boundingBox();
  const screen = await page.locator("section.cash").boundingBox();
  expect((heading?.y ?? 0) + (heading?.height ?? 0)).toBeLessThan(
    screen?.y ?? 0,
  );
  // Blind: no sum is said before the count (G32).
  await expect(page.getByText(/Мало бути|грн/)).toHaveCount(0);
});

test("the count: the card reads the drawer again, a task's screen with the app's keypad, an empty sum sends nothing, and «Скасувати» keeps the sum («Усе на бірці» sections task list, P1-2)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  const state = { now: drawer(), answer: closeOf() };
  const server = await stubDrawer(page, state);
  await cash(page);
  // «Каса»'s own read come: only the card's is counted after it.
  await expect(card(page)).toBeVisible();
  // A close made meanwhile elsewhere: the card's read names it.
  const newer = { ...lastClose, id: randomUUID(), number: 4 };
  state.now = drawer({ last_close: newer });
  const before = server.reads();
  await card(page).click();
  await expect.poll(server.reads).toBeGreaterThan(before);
  // The tag that opened it gone, the cursor on its title (review,
  // 2026-11-03).
  await expect(
    page.getByRole("heading", { name: "Підрахунок каси" }),
  ).toBeFocused();
  // A task's screen: the menu steps aside, whose count it is and when.
  await expect(menu(page)).toBeHidden();
  await expect(page.locator(".store-line .t-meta")).toHaveText(
    /^Каса · Оля · \d{2}:\d{2}$/,
  );
  // The app's keypad: the phone's keyboard never opens over the dock.
  await expect(field(page)).toHaveAttribute("inputmode", "none");
  await expect(page.getByRole("button", { name: "Кома" })).toBeVisible();
  // The reminders the owner kept, here (В1 (а)).
  for (const text of [
    "Спершу запишіть видане з каси",
    "Поки рахуєте, не продавайте.",
    "Спершу внесіть усе з паперу й перевірте, чи нічого не чекає на інших телефонах.",
  ])
    await expect(page.getByText(text, { exact: true })).toBeVisible();
  // The first reminder's way on the set's chevron, never a typed «›» (audit
  // 2026-11-13, orders-cash P2-1); told by its signs, never underlined
  // (audit 2026-11-18, frame P2-1) — the way of its sentence the other
  // ways of a sentence took (audit 2026-11-22, money P2-2, orders-cash
  // P2-2).
  await expectSignLink(
    page.getByRole("button", {
      name: "Спершу запишіть видане з каси",
      exact: true,
    }),
    "Спершу запишіть видане з каси",
  );
  const close = page.getByRole("button", { name: "Закрити касу", exact: true });
  const panel = page.locator(".pay-panel");
  // At 360×640: the reminders, then the sum, the keypad and the dock,
  // nothing scrolled and nothing under the dock.
  const reminder = await page
    .getByText(
      "Спершу внесіть усе з паперу й перевірте, чи нічого не чекає на інших телефонах.",
    )
    .boundingBox();
  const room = await panel.boundingBox();
  const sum = await field(page).boundingBox();
  const button = await close.boundingBox();
  if (!reminder || !room || !sum || !button) throw new Error("not laid out");
  expect(reminder.y).toBeGreaterThanOrEqual(0);
  expect(reminder.y + reminder.height).toBeLessThanOrEqual(room.y);
  expect(sum.y).toBeGreaterThan(room.y);
  expect(room.y + room.height).toBeLessThanOrEqual(640);
  // The dock's one button, the main one's 52 and corner 8 (spec S26 №9;
  // orders and «Каса» task list after stage 2, P2-4).
  expect(button.height).toBe(52);
  await expect(close).toHaveCSS("border-top-left-radius", "8px");
  expect(await page.evaluate(() => window.scrollY)).toBe(0);
  for (const key of await page.locator(".keypad-key").all())
    expect((await key.boundingBox())?.height ?? 0).toBeGreaterThanOrEqual(44);
  // Not yet to be pressed: the main as Telegram greys its MainButton, its
  // words in pencil on the hairline, never faded (spec §6.4, S26 №9; audit
  // 2026-11-15, frame P2-7).
  await expectHeldLook(close, "main");
  // A key that would make it not money does nothing: never «Вкажіть суму
  // з точністю до копійок.» here.
  await field(page).fill("2000,555");
  await expect(field(page)).toHaveValue("");
  await expect(close).toBeDisabled();
  await expect(
    page.getByText("Вкажіть суму з точністю до копійок."),
  ).toHaveCount(0);
  // A separator just typed is a sum still being typed, never wrong.
  await field(page).fill("2000,");
  await expect(close).toBeEnabled();
  // An empty drawer is a sum.
  await field(page).fill("0");
  await expect(close).toBeEnabled();
  await page.getByRole("button", { name: "Стерти" }).click();
  await expect(close).toBeDisabled();
  for (const key of ["2", "0", "0", "0"])
    await page.getByRole("button", { name: key, exact: true }).click();
  await expect(field(page)).toHaveValue("2\u00a0000");
  await close.click();
  // The sum confirmed as large as it was typed, in a sheet; the focus on
  // «Так, закрити».
  const sheet = await closeSheet(page);
  await expect(sheet).toHaveAccessibleName(
    /^Закрити касу: у касі 2\s000,00\sгрн\?$/,
  );
  await expect(sheet.locator(".count-ask .sum")).toHaveCSS("font-size", "56px");
  await expect(sheet).toContainText("Змінити потім не можна.");
  await expect(
    sheet.getByRole("button", { name: "Так, закрити" }),
  ).toBeFocused();
  // Its «not now» a text button under the main (frame P2-4).
  await expectSheetCancel(sheet.getByRole("button", { name: "Скасувати" }));
  await sheet.getByRole("button", { name: "Скасувати" }).click();
  await expect(sheet).toHaveCount(0);
  await expect(field(page)).toHaveValue("2\u00a0000");
  await expect(close).toBeFocused();
  // Tapped as in Safari, where a tapped button takes no cursor: back on it
  // all the same (2026-12-23).
  await close.evaluate((node: HTMLButtonElement) => {
    node.blur();
    node.click();
  });
  await expect(sheet).toHaveAttribute("data-ready", "");
  await page.keyboard.press("Escape");
  await expect(sheet).toHaveCount(0);
  await expect(close).toBeFocused();
  // Escape, as «Назад», keeps it too.
  await close.click();
  await closeSheet(page);
  await page.keyboard.press("Escape");
  await expect(sheet).toHaveCount(0);
  await expect(field(page)).toHaveValue("2\u00a0000");
  expect(server.closes).toHaveLength(0);
  await close.click();
  await confirmClose(page);
  await expect.poll(() => server.closes.length).toBe(1);
  const sent = server.closes[0]?.postDataJSON() as Record<string, unknown>;
  expect(Object.keys(sent).sort()).toEqual([
    "after_close_id",
    "command_id",
    "counted",
    "counted_at",
    "store_id",
  ]);
  expect(sent).toMatchObject({ counted: "2000.00", after_close_id: newer.id });
  expect(server.closes[0]?.url()).toMatch(/\?age=\d+$/);
  // The result's screen: the menu is back.
  await expect(
    page.getByRole("heading", { name: "Касу закрито" }),
  ).toBeVisible();
  await expect(menu(page)).toBeVisible();
});

for (const [name, theme, scheme] of [
  ["light", { bg_color: "#ffffff", text_color: "#000000" }, "light"],
  ["dark", { bg_color: "#17212b", text_color: "#f5f5f5" }, "dark"],
] as const)
  for (const opening of [false, true]) {
    const title = opening ? "Перший підрахунок" : "Закрити касу";
    test(`in the ${name} theme «${title}», pressed, keeps its look while the drawer is read again — its eyelet the turning ring, a second press no second read; where motion is reduced, the ring dashed (audit 2026-11-25, orders-cash P2-1)`, async ({
      page,
    }) => {
      await page.setViewportSize({ width: 360, height: 640 });
      const state: {
        now: Drawer;
        answer: Record<string, unknown>;
        hold?: Promise<void>;
      } = {
        now: opening
          ? drawer({ last_close: null, next_is_opening: true })
          : drawer(),
        answer: closeOf(),
      };
      const server = await stubDrawer(page, state);
      await cash(page, olya, { theme });
      expect(
        await page.evaluate(() => document.documentElement.dataset.theme),
      ).toBe(scheme);
      const tag = page.getByRole("button", { name: title, exact: true });
      await expect(tag).toBeEnabled();
      const eyelet = tag.locator(".cash-card-eyelet");
      await expect(eyelet).toHaveCSS("animation-name", "none");
      // What the tokens paint, read as the tag's are.
      const tokens = await page.evaluate(() => {
        const probe = document.createElement("div");
        probe.style.background = "var(--inverse)";
        probe.style.color = "var(--thread)";
        probe.style.borderTop = "1.5px solid var(--inverse-pencil)";
        document.body.append(probe);
        const own = getComputedStyle(probe);
        const said = {
          face: own.backgroundColor,
          thread: own.color,
          rim: own.borderTopColor,
        };
        probe.remove();
        return said;
      });
      // Its read answered only when let go: a slow network.
      let answer: () => void = () => undefined;
      state.hold = new Promise<void>((resolve) => {
        answer = resolve;
      });
      const before = server.reads();
      await tag.click();
      await expect.poll(server.reads).toBe(before + 1);
      // A second press asks nothing more.
      await tag.click({ force: true });
      // Read: the tag as it was, never faded; its eyelet turning, the rim
      // in pencil, the running part the title's lime.
      await expect(tag).toBeDisabled();
      await expect(tag).toHaveCSS("opacity", "1");
      await expect(tag.locator(".cash-card-face")).toHaveCSS(
        "background-color",
        tokens.face,
      );
      await expect(tag.locator(".cash-card-title")).toHaveCSS(
        "color",
        tokens.thread,
      );
      await expect(eyelet).toHaveCSS("animation-name", "eyelet-spin");
      await expect(eyelet).toHaveCSS("animation-duration", "0.9s");
      await expect(eyelet).toHaveCSS("border-left-color", tokens.rim);
      await expect(eyelet).toHaveCSS("border-top-color", tokens.thread);
      expect(
        await eyelet.evaluate((node) =>
          node.getAnimations().some((run) => run.playState === "running"),
        ),
      ).toBe(true);
      // Its hint as it was; «Чекаємо на сервер» nowhere.
      const hint = tag.locator(".cash-card-hint");
      const words = opening
        ? "Запишемо, скільки в касі зараз"
        : "Скільки мало бути — покажемо після підрахунку";
      const waiting = page.getByText("Чекаємо на сервер", { exact: true });
      await expect(hint).toHaveText(words);
      await expect(waiting).toHaveCount(0);
      const tall = (await tag.boundingBox())?.height ?? 0;
      await page.screenshot({
        path: `test-results/cash-card-reading-${name}-${opening ? "opening" : "close"}.png`,
      });
      // Where motion is reduced: still, a dashed ring, and «Чекаємо на
      // сервер» in the hint's place — once on the screen; its title, the
      // tag's name, kept, the tag as tall (audit 2026-11-28, frame P2-1).
      await page.emulateMedia({ reducedMotion: "reduce" });
      await expect(eyelet).toHaveCSS("animation-name", "none");
      await expect(eyelet).toHaveCSS("border-top-style", "dashed");
      await expect(waiting).toBeVisible();
      await expect(hint.getByText("Чекаємо на сервер")).toBeVisible();
      expect(
        (await hint.locator(".asking-words").boundingBox())?.width ?? 9,
      ).toBeLessThanOrEqual(1);
      await expect(tag).toHaveAccessibleName(title);
      await expect(tag.locator(".cash-card-title")).toHaveText(title);
      expect(
        Math.abs(((await tag.boundingBox())?.height ?? 0) - tall),
      ).toBeLessThanOrEqual(1);
      await page.screenshot({
        path: `test-results/cash-card-reading-still-${name}-${opening ? "opening" : "close"}.png`,
      });
      await page.emulateMedia({ reducedMotion: "no-preference" });
      await expect(waiting).toHaveCount(0);
      await expect(hint).toHaveText(words);
      answer();
      await expect(
        page.getByRole("heading", { name: "Підрахунок каси" }),
      ).toBeFocused();
      expect(server.reads()).toBe(before + 1);
    });
  }

for (const [name, theme] of [
  ["light", { bg_color: "#ffffff", text_color: "#000000" }],
  ["dark", { bg_color: "#17212b", text_color: "#f5f5f5" }],
] as const)
  test(`in the ${name} theme the drawer read again and failed: the plate's «Спробувати ще раз», pressed, keeps its look, its ring turning, while it is read — a second press no second read; answered, the ink tag as it was (audit 2026-11-28, orders-cash P2-1)`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 360, height: 640 });
    const state: {
      now: Drawer;
      answer: Record<string, unknown>;
      lost?: boolean;
      hold?: Promise<void>;
    } = { now: drawer(), answer: closeOf() };
    const server = await stubDrawer(page, state);
    await cash(page, olya, { theme });
    const tag = page.getByRole("button", { name: "Закрити касу", exact: true });
    await expect(tag).toBeEnabled();
    // Read again by its tag, and the server out of reach: the plate.
    state.lost = true;
    await tag.click();
    const plate = page.locator(".notice.read-failure");
    await expect(plate.locator("p").first()).toHaveText(
      "Сервер не відповідає.",
    );
    await expect(tag).toHaveCount(0);
    // Back, but slow: pressed, the plate keeps it as asked.
    state.lost = false;
    let answer = (): void => undefined;
    state.hold = new Promise<void>((done) => {
      answer = done;
    });
    const before = server.reads();
    const retry = plate.getByRole("button", { name: "Спробувати ще раз" });
    await retry.click();
    await expectPressed(retry, "--ink");
    expect(
      await retry
        .locator(".eyelet-spin")
        .evaluate((node) =>
          node.getAnimations().some((run) => run.playState === "running"),
        ),
    ).toBe(true);
    await expect.poll(server.reads).toBe(before + 1);
    await retry.click({ force: true });
    await expectAsking(retry, "Спробувати ще раз");
    await page.screenshot({
      path: `test-results/cash-plate-reading-${name}.png`,
    });
    answer();
    await expect(plate).toHaveCount(0);
    await expect(tag).toBeEnabled();
    await expect(tag).toHaveCSS("opacity", "1");
    await expect(page.locator(".eyelet-spin")).toHaveCount(0);
    await expect(tag.locator(".cash-card-eyelet")).toHaveCSS(
      "animation-name",
      "none",
    );
    expect(server.reads()).toBe(before + 1);
  });

test("cash taken out is recorded from the count in a sheet over it, the count's sum kept («Усе на бірці» sections task list, P1-1)", async ({
  page,
}) => {
  const state: {
    now: Drawer;
    answer: Record<string, unknown> | number;
    lost?: boolean;
  } = { now: drawer(), answer: closeOf() };
  const server = await stubDrawer(page, state);
  await page.route("**/api/v1/cash/movements", async (route, request) => {
    const body = request.postDataJSON() as Record<string, string>;
    await route.fulfill({
      status: 201,
      json: {
        id: randomUUID(),
        store_id: store,
        kind: body.kind,
        direction: "OUT",
        amount: body.amount,
        note: body.note ?? null,
        at: new Date().toISOString(),
        by: "Оля",
        for_close_id: null,
        for_day: null,
        moved_to_close: false,
      },
    });
  });
  await cash(page);
  await card(page).click();
  await field(page).fill("1850");
  const first = page.getByRole("button", {
    name: "Спершу запишіть видане з каси",
    exact: true,
  });
  // Closed by «Назад» (Escape here), the count's sum stays.
  await first.click();
  await moveSheet(page, "Видати з каси");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(field(page)).toHaveValue("1\u00a0850");
  await expect(first).toBeFocused();
  // The drawer's read as the sheet opens fails: the count waits behind it
  // with its sum, and is left only if the sheet goes on a drawer still
  // unread (review, 2026-11-03).
  state.lost = true;
  const before = server.reads();
  await first.click();
  const sheet = await moveSheet(page, "Видати з каси");
  await expect.poll(server.reads).toBeGreaterThan(before);
  state.lost = false;
  await page.evaluate(
    () =>
      new Promise((done) => {
        requestAnimationFrame(() => requestAnimationFrame(done));
      }),
  );
  // Over the count, which stands behind it.
  await expect(
    page.getByRole("heading", { name: "Підрахунок каси" }),
  ).toBeAttached();
  await sheet
    .getByRole("group", { name: "Кому чи на що" })
    .getByRole("button", { name: "Витрати", exact: true })
    .click();
  await sheet.getByLabel("Сума, грн", { exact: true }).fill("150");
  await sheet.getByRole("button", { name: "Видати 150,00 грн" }).click();
  await expect(sheet).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Підрахунок каси" }),
  ).toBeVisible();
  await expect(page.getByText("Записано: Витрати, 150,00 грн.")).toBeVisible();
  await expect(field(page)).toHaveValue("1\u00a0850");
  // Left for «Каса», the sum is not kept: a count is of its moment (G31).
  await page.getByRole("button", { name: "Назад до каси" }).click();
  await card(page).click();
  await expect(field(page)).toHaveValue("");
});

test("a reason owed that comes while «Видати з каси» is open waits for the sheet to go, then its result opens by itself (G12)", async ({
  page,
}) => {
  const owed = closeOf({
    expected: "2050.00",
    difference: "-50.00",
    reason_required: true,
  });
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    answer: owed,
  };
  await stubDrawer(page, state);
  await cash(page);
  // Closed meanwhile on their other phone: the sheet's read says so.
  state.now = drawer({
    last_close: { ...lastClose, ...owed, mine: true },
    closed_today: true,
    reason_owed: owed,
  });
  await page
    .getByRole("button", { name: "Видати з каси", exact: true })
    .click();
  const sheet = await moveSheet(page, "Видати з каси");
  // Read: «Каса» behind it says what is owed, and its own task is not
  // covered by the result.
  await expect(page.locator(".cash-owed")).toBeAttached();
  await page.evaluate(
    () =>
      new Promise((done) => {
        requestAnimationFrame(() => requestAnimationFrame(done));
      }),
  );
  await expect(sheet).toBeVisible();
  await expect(page.getByRole("heading", { name: "Касу закрито" })).toHaveCount(
    0,
  );
  await page.keyboard.press("Escape");
  await expect(sheet).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Касу закрито" }),
  ).toBeVisible();
});

test("«Мало бути» below nothing — cash given back from the seller's own purse — is said with its minus, large and in the day's line: the server's figure, never «—» (audit 2026-11-20, orders-cash Н1)", async ({
  page,
}) => {
  const below = closeOf({
    counted: "0.00",
    expected: "-1850.00",
    difference: "1850.00",
    reason_required: true,
  });
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    answer: below,
  };
  await stubDrawer(page, state);
  await cash(page);
  await card(page).click();
  await field(page).fill("0");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  await expect(
    page.getByRole("heading", { name: "Касу закрито" }),
  ).toBeVisible();
  const figures = page.getByRole("group", { name: "Закриття каси" });
  await expect(figures.locator(".cash-sum")).toHaveText([
    "−1 850,00 грн",
    "0,00 грн",
  ]);
  await expect(figures.locator(".cash-difference")).toHaveText(
    "Надлишок 1 850,00 грн",
  );
  // Its reason given, the day's close on «Каса» in one line, the same.
  state.now = drawer({
    last_close: {
      ...lastClose,
      ...below,
      reason: "Повернули покупцю з гаманця",
      reason_by: "Оля",
      mine: true,
    },
    closed_today: true,
    reason_owed: null,
  });
  await cash(page);
  await expect(
    page.getByRole("group", { name: "Закриття каси" }),
  ).toContainText(
    "Мало бути −1 850,00 грн · Порахували 0,00 грн · Надлишок 1 850,00 грн",
  );
});

test("the close's figures are the server's: «Мало бути» and «Порахували» large, a shortage or a surplus a warning, to the kopeck the accent", async ({
  page,
}) => {
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    // Not what the phone could sum: what the server says.
    answer: closeOf({
      counted: "2000.00",
      expected: "1999.50",
      difference: "0.50",
      card: {
        came_in: "700.00",
        went_out: "100.00",
        corrected: "0.00",
        net: "600.00",
      },
    }),
  };
  await stubDrawer(page, state);
  await cash(page);
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  await expect(
    page.getByRole("heading", { name: "Касу закрито" }),
  ).toBeFocused();
  const figures = page.getByRole("group", { name: "Закриття каси" });
  await expect(figures.locator(".cash-sum")).toHaveText([
    "1 999,50 грн",
    "2 000,00 грн",
  ]);
  // Which close, in the screen's one line: its store, who counted, its
  // day — no second line under the title (orders and «Каса» task list
  // after stage 2, P2-1).
  await expect(page.locator(".store-line p")).toHaveText(
    "Каса · Оля · закриття 21.10",
  );
  await expect(page.locator(".cash-closed .cash-context")).toHaveCount(0);
  // A seller's close holds none of the period's figures (G27).
  await expect(page.getByLabel("Готівка за період")).toHaveCount(0);
  const difference = figures.locator(".cash-difference");
  await expect(difference).toHaveText("Надлишок 0,50 грн");
  await expect(difference).toHaveClass(/\bwarn\b/);
  // The close's stub (spec S28): the check over it, the difference a
  // sticker with its triangle, a perforation before the slip; knotted, as
  // nothing is left to do.
  await expect(page.locator(".result-title .recorded-mark")).toHaveCount(1);
  await expect(difference).toHaveClass(/\bsticker\b/);
  expect(await drawn(difference, "warning")).toBe(true);
  await expectOneSticker(figures);
  const stub = page.locator(".stub");
  await expect(stub).toHaveClass(/\bstub-settled\b/);
  await expect(stub.locator(".perforation")).toHaveCount(1);
  await expect(
    stub.getByRole("list", { name: "Картка й переказ" }),
  ).toBeVisible();
  const slip = page
    .getByRole("list", { name: "Картка й переказ" })
    .getByRole("listitem");
  await expect(slip.first().locator(".history-meta")).toHaveText(
    "оплати 700,00 грн · повернення 100,00 грн · звірте з чеком терміналу",
  );
  await expect(slip.first().locator(".history-sum")).toHaveText("600,00 грн");
  // No reason owed: «Готово», and the day's close compact on «Каса».
  await expect(
    page.getByLabel("Чому не збігається? (обов’язково)"),
  ).toHaveCount(0);
  // «Готово» the screen's main, in its dock at the menu's top, as every
  // result's (audit 2026-11-13, frame P2-9).
  const dock = await dockOnMenu(page, { scrolls: true });
  await expect(dock.getByRole("button")).toHaveText("Готово");
  await expect(dock.getByRole("button")).toHaveClass(/\bprimary\b/);
  await page.getByRole("button", { name: "Готово" }).click();
  await expect(page.locator(".cash-context")).toHaveText(
    /^Сьогодні закрито о \d{2}:\d{2} · Оля$/,
  );
  await expect(
    page.getByRole("group", { name: "Закриття каси" }),
  ).toContainText(
    "Мало бути 1 999,50 грн · Порахували 2 000,00 грн · Надлишок 0,50 грн",
  );
  // In a line, its sign before its words, the warning's triangle, in the
  // warning's colour, 700 — never the colour alone (P1-4).
  const said = page
    .getByRole("group", { name: "Закриття каси" })
    .locator(".cash-difference");
  expect(await drawn(said, "warning")).toBe(true);
  expect(
    await said.evaluate((node) => {
      const probe = document.createElement("span");
      probe.style.color = "var(--warn)";
      document.body.append(probe);
      const warn = getComputedStyle(probe).color;
      probe.remove();
      const sign = node.querySelector(".difference-sign");
      return [
        getComputedStyle(node).color === warn,
        getComputedStyle(node).fontWeight,
        sign?.getBoundingClientRect().width,
        sign ? getComputedStyle(sign).color === warn : false,
      ];
    }),
  ).toEqual([true, "700", 16, true]);
  await expect(card(page)).toHaveCount(0);
});

test("to the kopeck is the till's match with its knot, and the first count is one figure (orders and «Каса» task list after stage 2, P1-4)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    answer: closeOf(),
  };
  await stubDrawer(page, state);
  await cash(page);
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  const difference = page
    .getByRole("group", { name: "Закриття каси" })
    .locator(".cash-difference");
  await expect(difference).toHaveText("Збіглося до копійки");
  await expect(difference).toHaveClass(/\bmatch\b/);
  // Its knot, not the triangle (spec S28), in the till's own match — not
  // the paid's green (P1-4).
  expect(await drawn(difference, "eyelet-knot")).toBe(true);
  await expect(difference).toHaveClass(/\btone-match\b/);
  await expect(difference).not.toHaveClass(/\btone-paid\b/);
  await expectOneSticker(page.getByRole("group", { name: "Закриття каси" }));

  // Never counted: «Перший підрахунок», one figure.
  state.now = drawer({ last_close: null, next_is_opening: true });
  state.answer = closeOf({
    opening: true,
    expected: null,
    difference: null,
    counted: "320.00",
  });
  await cash(page);
  await expect(page.locator(".cash-context")).toHaveText(
    "Каса ще не рахувалась",
  );
  await expect(
    page.getByRole("button", { name: "Перший підрахунок", exact: true }),
  ).toHaveAccessibleDescription("Запишемо, скільки в касі зараз");
  await page
    .getByRole("button", { name: "Перший підрахунок", exact: true })
    .click();
  await field(page).fill("320");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  const recorded = page.getByRole("heading", {
    name: "Перший підрахунок записано",
  });
  await expect(recorded).toBeVisible();
  // A result's 24, two lines at most at 360, its eyelet by the first
  // (audit 2026-11-18, orders-cash P2-2).
  const look = await titleLook(recorded);
  expect(look).toMatchObject({
    size: "24px",
    line: "26px",
    weight: "800",
    beside: true,
  });
  expect(look.lines).toBeLessThanOrEqual(2);
  const first = page.getByRole("group", { name: "Підрахунок" });
  await expect(first.locator(".cash-sum")).toHaveText("320,00 грн");
  await expect(first).toContainText("З цієї суми почнемо наступного разу.");
  await expect(page.getByText("Мало бути")).toHaveCount(0);
});

test("a difference owes its reason under the thumb, the figures read first, and «Готово» once it is written", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  const owed = closeOf({
    expected: "2050.00",
    difference: "-50.00",
    reason_required: true,
  });
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    answer: owed,
  };
  await stubDrawer(page, state);
  await page.route("**/api/v1/cash/closes/*/reason", async (route, request) => {
    const { reason } = request.postDataJSON() as { reason: string };
    const written = { ...owed, reason, reason_by: "Оля" };
    state.answer = written;
    state.now = drawer({
      last_close: { ...lastClose, ...written, mine: true },
      closed_today: true,
    });
    await route.fulfill({ json: written });
  });
  await cash(page);
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  const difference = page
    .getByRole("group", { name: "Закриття каси" })
    .locator(".cash-difference");
  await expect(difference).toHaveText("Нестача 50,00 грн");
  await expect(difference).toHaveClass(/\bwarn\b/);
  const reason = page.getByLabel("Чому не збігається? (обов’язково)");
  // The figures are read first: the cursor is not put in the field.
  await expect(reason).not.toBeFocused();
  // Its stub filled while the reason is owed (spec §6.30).
  await expect(page.locator(".stub")).toHaveClass(/\bstub-recorded\b/);
  // At 360×640 the figures, the sticker and «Записати причину» are seen
  // unscrolled.
  const sticker = await difference.boundingBox();
  const dock = await page.locator(".pay-panel").boundingBox();
  if (!sticker || !dock) throw new Error("not laid out");
  expect(await page.evaluate(() => window.scrollY)).toBe(0);
  expect(sticker.y + sticker.height).toBeLessThanOrEqual(dock.y);
  expect(dock.y + dock.height).toBeLessThanOrEqual(640);
  const write = page.getByRole("button", { name: "Записати причину" });
  await expect(write).toBeDisabled();
  // The dock's one button, the main one's 52 and corner 8 (orders and
  // «Каса» task list after stage 2, P2-4).
  expect((await write.boundingBox())?.height).toBe(52);
  await expect(write).toHaveCSS("border-top-left-radius", "8px");
  await expect(page.locator(".pay-panel")).toContainText(
    "Поки причину не записано, інші розділи недоступні.",
  );
  // A warning standing, never said: in its colour, its triangle before the
  // words, no plate — never a field's grey hint (audit 2026-11-20,
  // orders-cash P2-2); the dock's button 4 under it, as before.
  const holds = page
    .locator(".pay-panel")
    .getByText("Поки причину не записано, інші розділи недоступні.");
  await expectWarningLine(holds);
  const [line, under] = await Promise.all([
    holds.boundingBox(),
    write.boundingBox(),
  ]);
  if (!line || !under) throw new Error("not laid out");
  expect(Math.abs(under.y - (line.y + line.height) - 4)).toBeLessThanOrEqual(1);
  await expect(page.getByRole("button", { name: "Готово" })).toHaveCount(0);
  // Owed, it holds the other tabs, never «Каса»'s own tasks (G12): back to
  // «Каса», its rows there, the close waiting for its reason.
  await page.getByRole("button", { name: "Назад до каси" }).click();
  await expect(
    page.getByRole("button", { name: "Видати з каси", exact: true }),
  ).toBeEnabled();
  await expect(
    page.getByRole("group", { name: "Закриття каси" }),
  ).toContainText("Нестача 50,00 грн");
  // «Записати причину» on «Каса» too: 52, corner 8 (P2-4).
  const fromCash = page.locator(".cash-owed").getByRole("button", {
    name: "Записати причину",
  });
  expect((await fromCash.boundingBox())?.height).toBe(52);
  await expect(fromCash).toHaveCSS("border-top-left-radius", "8px");
  // Over it the same warning, as the reason's form says it (audit
  // 2026-11-20, orders-cash P2-2).
  await expectWarningLine(
    page
      .locator(".cash-owed")
      .getByText("Поки причину не записано, інші розділи недоступні."),
  );
  await page.getByRole("button", { name: "Записати причину" }).click();
  await expect(reason).toBeVisible();
  const chip = page.getByRole("button", { name: "Продаж під час збою" });
  await chip.click();
  await expect(reason).toHaveValue("Продаж під час збою");
  // The chip pressed is the one in the field.
  await expect(chip).toHaveAttribute("aria-pressed", "true");
  await reason.fill("Продаж під час збою, 6 жовтня");
  await expect(chip).toHaveAttribute("aria-pressed", "false");
  await chip.click();
  await write.click();
  await expect(
    page.getByText("Причину записано. Власник отримає повідомлення."),
  ).toBeVisible();
  // Written: the stub knotted.
  await expect(page.locator(".stub")).toHaveClass(/\bstub-settled\b/);
  await expect(page.locator(".cash-reason")).toHaveText(
    "Причина: «Продаж під час збою» · Оля",
  );
  await expect(reason).toHaveCount(0);
  await page.getByRole("button", { name: "Готово" }).click();
  await expect(page.locator(".cash-context")).toHaveText(
    /^Сьогодні закрито о \d{2}:\d{2} · Оля$/,
  );
});

test("«Записати причину» tapped twice, the server quick: «Причину записано» stays where «Готово» comes, «Готово» taking taps a moment on (audit 2026-11-20, frame P1-1; review)", async ({
  page,
}) => {
  const owed = closeOf({
    expected: "2050.00",
    difference: "-50.00",
    reason_required: true,
  });
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    answer: owed,
  };
  await stubDrawer(page, state);
  const reasons: string[] = [];
  await page.route("**/api/v1/cash/closes/*/reason", async (route, request) => {
    const { reason } = request.postDataJSON() as { reason: string };
    reasons.push(reason);
    const written = { ...owed, reason, reason_by: "Оля" };
    state.answer = written;
    state.now = drawer({
      last_close: { ...lastClose, ...written, mine: true },
      closed_today: true,
    });
    await route.fulfill({ json: written });
  });
  await cash(page);
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  await page.getByRole("button", { name: "Продаж під час збою" }).click();
  const write = page.getByRole("button", { name: "Записати причину" });
  await expect(write).toBeEnabled();
  // Past the close's own 0.7 s: the press is the reason's.
  await resultTakesPresses(page);
  const box = await write.boundingBox();
  if (box === null) throw new Error("no «Записати причину»");
  const x = box.x + box.width / 2;
  const y = box.y + box.height / 2;
  await page.mouse.click(x, y);
  // «Готово» comes where «Записати причину» was: the second half lands on
  // its dock.
  await resultJustStood(page, { x, y });
  await page.mouse.click(x, y);
  await expect(page.locator("html")).not.toHaveAttribute("data-carried");
  await expect(
    page.getByText("Причину записано. Власник отримає повідомлення."),
  ).toBeVisible();
  expect(reasons).toEqual(["Продаж під час збою"]);
  // A moment on, «Готово» as ever.
  await page.getByRole("button", { name: "Готово" }).click();
  await expect(page.locator(".cash-context")).toHaveText(
    /^Сьогодні закрито о \d{2}:\d{2} · Оля$/,
  );
});

test("a close owed a reason, opened by itself while it is read: its place the stub's shape — torn top, two figures of 32, the sticker's place, the perforation, the slip — and the reason's field under it moves no more than 8 px when the stub comes (audit 2026-11-18, orders-cash P2-2)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  const owed = closeOf({
    expected: "2050.00",
    difference: "-50.00",
    reason_required: true,
  });
  await stubDrawer(page, {
    now: drawer({
      last_close: { ...lastClose, ...owed, mine: true },
      closed_today: true,
      reason_owed: owed,
    }),
    answer: owed,
  });
  let release = (): void => undefined;
  const held = new Promise<void>((done) => {
    release = done;
  });
  await page.route(
    `**/api/v1/cash/closes/${String(owed.id)}`,
    async (route) => {
      await held;
      await route.fallback();
    },
  );
  await page.goto("about:blank");
  await page.goto(launch(olya));
  await openStore(page, /^Каса CASH/);
  // Owed from before: «Каса» opens its result by itself, the close read.
  const place = page.locator(".cash-closed .close-stub-place");
  await expect(place).toBeVisible();
  await expect(page.getByText("Завантажуємо закриття…")).toBeAttached();
  await expect(place).toHaveAttribute("aria-hidden", "true");
  // The stub's torn top, never its tear: nothing has come yet.
  expect(
    await place.evaluate((node) => {
      const style = getComputedStyle(node);
      return {
        torn: style.clipPath.startsWith("polygon("),
        moves: style.animationName,
      };
    }),
  ).toEqual({ torn: true, moves: "none" });
  await expect(place.locator(".cash-figure")).toHaveCount(2);
  for (const sum of await place.locator(".cash-sum .sum").all()) {
    await expect(sum).toHaveCSS("font-size", "32px");
    await expect(sum).toHaveCSS("line-height", "34px");
  }
  await expect(place.locator(".sticker")).toHaveCount(1);
  // Its grey sticker breathes as every grey line, and keeps still where
  // motion is reduced (review).
  await expect(place.locator(".sticker")).toHaveCSS(
    "animation-name",
    "skeleton-breathe",
  );
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(place.locator(".sticker")).toHaveCSS("animation-name", "none");
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await expect(place.locator(".perforation")).toHaveCount(1);
  await expect(place.locator(".history-row")).toHaveCount(2);
  // What sizes it is never seen.
  await expect(place.getByText("Мало бути")).toBeHidden();
  await expect(place.getByText(/Нестача/)).toBeHidden();
  // A result's title while it is read too: 24, no pushed screen's 28.
  const title = page.getByRole("heading", { name: "Касу закрито" });
  await expect(title).toHaveCSS("font-size", "24px");
  await expect(title).toHaveCSS("line-height", "26px");
  // Not a pushed screen's, though «← Каса» stands over it: no 28's room
  // under it.
  await expect(title).not.toHaveClass(/\bt-title-l\b/);
  const reason = page.getByLabel("Чому не збігається? (обов’язково)");
  await expect(reason).toBeVisible();
  const before = await reason.boundingBox();
  await page.screenshot({ path: "test-results/cash-close-place-360.png" });
  release();
  const stub = page.locator(".cash-closed .stub");
  await expect(stub).toHaveClass(/\bstub-recorded\b/);
  await expect(place).toHaveCount(0);
  await expect(
    page.getByRole("group", { name: "Закриття каси" }).locator(".cash-sum"),
  ).toHaveText(["2 050,00 грн", "2 000,00 грн"]);
  await stub.evaluate((node) =>
    Promise.all(node.getAnimations().map((motion) => motion.finished)),
  );
  const after = await reason.boundingBox();
  if (!before || !after) throw new Error("not laid out");
  expect(Math.abs(after.y - before.y)).toBeLessThanOrEqual(8);
  expect(await page.evaluate(() => window.scrollY)).toBe(0);
  await page.screenshot({ path: "test-results/cash-close-owed-360.png" });
});

// Telegram's web version sends the page messages, as the journeys do; on a
// phone it calls the page by these names, and hears nothing if they are
// missing (2026-12-23).
for (const [phone, hook] of [
  ["an iPhone", "window.TelegramGameProxy.receiveEvent"],
  ["Android", "window.Telegram.WebView.receiveEvent"],
] as const)
  test(`Telegram on ${phone} reaches the app by the name it calls: its height, its «Назад» out of the count, its MainButton's «Так, закрити» closes the drawer`, async ({
    page,
  }) => {
    await page.addInitScript(() => {
      Object.assign(window, {
        TelegramWebviewProxy: { postEvent: () => undefined },
      });
    });
    const say = (event: string, data?: Record<string, unknown>) =>
      page.evaluate(
        `${hook}(${JSON.stringify(event)}, ${JSON.stringify(data ?? null)})`,
      );
    const { closes } = await stubDrawer(page, {
      now: drawer(),
      answer: closeOf(),
    });
    await cash(page, olya, { version: "8.0" });
    await say("viewport_changed", {
      height: 512,
      is_expanded: true,
      is_state_stable: true,
    });
    expect(
      await page.evaluate(() =>
        document.documentElement.style.getPropertyValue(
          "--tg-viewport-stable-height",
        ),
      ),
    ).toBe("512px");
    const count = page.getByRole("heading", { name: "Підрахунок каси" });
    await card(page).click();
    await expect(count).toBeVisible();
    await say("back_button_pressed");
    await expect(count).toHaveCount(0);
    await card(page).click();
    await field(page).fill("2000");
    await page
      .getByRole("button", { name: "Закрити касу", exact: true })
      .click();
    await expect(
      page.getByRole("dialog", { name: /^Закрити касу: у касі / }),
    ).toBeVisible();
    // The sheet lets go of a press carried from «Закрити касу».
    await expect(async () => {
      await say("main_button_pressed");
      await expect(
        page.getByRole("heading", { name: "Касу закрито" }),
      ).toBeVisible({ timeout: 500 });
    }).toPass({ timeout: 10_000 });
    expect(closes).toHaveLength(1);
  });

test("inside Telegram the count is a task's screen — kept upright, closing asked while a sum is typed — «Так, закрити» and «Записати причину» are its MainButton, a press carried from «Закрити касу» let go («Усе на бірці» sections task list, P1-2, P1-3)", async ({
  page,
}) => {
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
  const told = (event: string): Promise<unknown[]> =>
    page.evaluate(
      (wanted) =>
        (window as unknown as { told: [string, unknown][] }).told
          .filter(([name]) => name === wanted)
          .map(([, data]) => data),
      event,
    );
  const main = async (): Promise<unknown> =>
    (await told("web_app_setup_main_button")).at(-1) ?? null;
  const pressMain = (): Promise<void> =>
    page.evaluate(() => {
      window.dispatchEvent(
        new MessageEvent("message", {
          data: JSON.stringify({ eventType: "main_button_pressed" }),
          source: window.parent,
        }),
      );
    });
  const owed = closeOf({
    expected: "2050.00",
    difference: "-50.00",
    reason_required: true,
  });
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    answer: owed,
  };
  const server = await stubDrawer(page, state);
  // The close's answer held a moment: the MainButton turns meanwhile.
  await page.route("**/api/v1/cash/closes?**", async (route, request) => {
    if (request.method() === "POST")
      await new Promise((done) => {
        setTimeout(done, 600);
      });
    await route.fallback();
  });
  const reasons: string[] = [];
  await page.route("**/api/v1/cash/closes/*/reason", async (route, request) => {
    const { reason } = request.postDataJSON() as { reason: string };
    reasons.push(reason);
    const written = { ...owed, reason, reason_by: "Оля" };
    state.answer = written;
    state.now = drawer({
      last_close: { ...lastClose, ...written, mine: true },
      closed_today: true,
    });
    await route.fulfill({ json: written });
  });
  await cash(page, olya, { version: "8.0" });
  await card(page).click();
  await expect(
    page.getByRole("heading", { name: "Підрахунок каси" }),
  ).toBeVisible();
  // Kept upright while it stands; asked before closing once a sum is typed.
  await expect
    .poll(async () => (await told("web_app_toggle_orientation_lock")).at(-1))
    .toEqual({ locked: true });
  expect((await told("web_app_setup_closing_behavior")).at(-1)).not.toEqual({
    need_confirmation: true,
  });
  await field(page).fill("2000");
  await expect
    .poll(async () => (await told("web_app_setup_closing_behavior")).at(-1))
    .toEqual({ need_confirmation: true });
  // Telegram's «Назад» over cash taken out closes the sheet only: the
  // count's sum stays (the sections task list's P1-1 acceptance).
  await page
    .getByRole("button", { name: "Спершу запишіть видане з каси", exact: true })
    .click();
  await moveSheet(page, "Видати з каси");
  await page.evaluate(() => {
    window.dispatchEvent(
      new MessageEvent("message", {
        data: JSON.stringify({ eventType: "back_button_pressed" }),
        source: window.parent,
      }),
    );
  });
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Підрахунок каси" }),
  ).toBeVisible();
  await expect(field(page)).toHaveValue("2\u00a0000");
  // «Закрити касу» is the dock's: no MainButton on the count itself.
  expect(
    ((await main()) as { is_visible?: boolean } | null)?.is_visible,
  ).not.toBe(true);
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  const sheet = page.getByRole("dialog", { name: /^Закрити касу: у касі / });
  await expect(sheet).toBeVisible();
  await expect.poll(main).toMatchObject({
    is_visible: true,
    is_active: true,
    text: "Так, закрити",
  });
  // Telegram's button, not the sheet's own.
  await expect(sheet.getByRole("button", { name: "Так, закрити" })).toHaveCount(
    0,
  );
  // A press carried from «Закрити касу» is let go.
  await pressMain();
  await expect(sheet).toHaveAttribute("data-ready", "");
  expect(server.closes).toHaveLength(0);
  await pressMain();
  await expect
    .poll(main)
    .toMatchObject({ is_visible: true, is_progress_visible: true });
  await expect(
    page.getByRole("heading", { name: "Касу закрито" }),
  ).toBeVisible();
  expect(server.closes).toHaveLength(1);
  await expect
    .poll(async () => (await told("web_app_toggle_orientation_lock")).at(-1))
    .toEqual({ locked: false });
  await expect
    .poll(async () => (await told("web_app_setup_closing_behavior")).at(-1))
    .toEqual({ need_confirmation: false });
  // The reason: Telegram's «Записати причину», held while nothing is
  // written; the line stands with no dock under it.
  await expect.poll(main).toMatchObject({
    is_visible: true,
    is_active: false,
    text: "Записати причину",
  });
  await expect(page.locator(".pay-panel")).toHaveCount(0);
  // A warning standing, never said, in Telegram too (audit 2026-11-20,
  // orders-cash P2-2).
  await expectWarningLine(
    page.getByText("Поки причину не записано, інші розділи недоступні."),
  );
  // Its field's key makes a new line (audit 2026-11-13, orders-cash P2-3).
  await expect(page.locator(".cash-reason-form textarea")).toHaveAttribute(
    "enterkeyhint",
    "enter",
  );
  await page.getByRole("button", { name: "Продаж під час збою" }).click();
  // Chosen again, nothing more is felt: a choice is felt as it changes
  // (audit 2026-11-13, orders-cash P2-3).
  await page.getByRole("button", { name: "Продаж під час збою" }).click();
  await expect
    .poll(main)
    .toMatchObject({ is_active: true, text: "Записати причину" });
  // The close's result stands where «Так, закрити» was: a press within its
  // 0.7 s is let go (audit 2026-11-20, frame P1-1).
  await resultTakesPresses(page);
  await pressMain();
  await expect(
    page.getByText("Причину записано. Власник отримає повідомлення."),
  ).toBeVisible();
  expect(reasons).toEqual(["Продаж під час збою"]);
  await expect(page.locator(".stub")).toHaveClass(/\bstub-settled\b/);
  // The reason's chip felt as a choice, once (audit 2026-11-13,
  // orders-cash P2-3).
  expect(await told("web_app_trigger_haptic_feedback")).toEqual([
    { type: "notification", notification_type: "warning" },
    { type: "selection_change" },
    { type: "notification", notification_type: "success" },
  ]);
  await expect.poll(main).toMatchObject({ is_visible: false });
  // Cash taken out moves money: its sheet's own button, never Telegram's.
  await page.getByRole("button", { name: "Готово" }).click();
  await page
    .getByRole("button", { name: "Видати з каси", exact: true })
    .click();
  const out = await moveSheet(page, "Видати з каси");
  await expect(out.locator(".cash-move-button")).toHaveText("Видати");
  expect(((await main()) as { is_visible?: boolean } | null)?.is_visible).toBe(
    false,
  );
});

test("Telegram buzzes once when the close is recorded and once when it is refused, said in the dock", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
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
  const buzzes = (): Promise<string[]> =>
    page.evaluate(() => (window as unknown as { buzzes: string[] }).buzzes);
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    answer: 422,
  };
  await stubDrawer(page, state);
  await cash(page, olya, { version: "6.1" });
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  // Refused at its press: the sheet goes, why over the dock; the sum still
  // there.
  await expect(page.getByRole("alert")).toHaveText(
    /^Касу сьогодні вже закрито о \d{2}:\d{2} · Олена\. Наступне закриття — завтра\.$/,
  );
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(field(page)).toHaveValue("2\u00a0000");
  // Over the keypad, never under the dock at 360 × 640; the cursor on
  // «Закрити касу», or on the title while the drawer is read again (review,
  // 2026-11-03).
  await expect(page.locator(".count-dock").getByRole("alert")).toBeInViewport({
    ratio: 1,
  });
  await expect
    .poll(() =>
      page.evaluate(
        () =>
          document.activeElement?.matches("h1, .cash-panel-button") === true,
      ),
    )
    .toBe(true);
  expect((await buzzes()).map((data) => JSON.parse(data) as object)).toEqual([
    { type: "notification", notification_type: "error" },
  ]);
  state.answer = closeOf();
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  await expect(
    page.getByRole("heading", { name: "Касу закрито" }),
  ).toBeVisible();
  expect((await buzzes()).map((data) => JSON.parse(data) as object)).toEqual([
    { type: "notification", notification_type: "error" },
    { type: "notification", notification_type: "success" },
  ]);
});

test("«Так, закрити» on its way hides Telegram's «Назад», and neither it, Escape nor the scrim closes the sheet; refused, «Назад» is the count's again (audit 2026-11-13, orders-cash P2-3)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  // What the app tells Telegram of its «Назад», shown or not.
  await page.addInitScript(() => {
    const host = window as unknown as {
      TelegramWebviewProxy: {
        postEvent: (event: string, data: string) => void;
      };
      backs: boolean[];
    };
    host.backs = [];
    host.TelegramWebviewProxy = {
      postEvent: (event, data) => {
        if (event === "web_app_setup_back_button")
          host.backs.push(
            (JSON.parse(data) as { is_visible: boolean }).is_visible,
          );
      },
    };
  });
  const back = (): Promise<boolean | undefined> =>
    page.evaluate(() =>
      (window as unknown as { backs: boolean[] }).backs.at(-1),
    );
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    answer: 422,
  };
  await stubDrawer(page, state);
  // The close's answer held until it is let go.
  let posted = 0;
  let answer = (): void => undefined;
  const held = new Promise<void>((done) => {
    answer = done;
  });
  await page.route("**/api/v1/cash/closes?**", async (route, request) => {
    if (request.method() === "POST") {
      posted += 1;
      await held;
    }
    await route.fallback();
  });
  await cash(page, olya, { version: "6.1" });
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  const sheet = await closeSheet(page);
  await expect.poll(back).toBe(true);
  await confirmClose(page);
  await expect.poll(() => posted).toBe(1);
  await expect.poll(back).toBe(false);
  // Pressed anyway, Escape and the scrim: the sheet stays.
  await page.evaluate(() => {
    window.dispatchEvent(
      new MessageEvent("message", {
        data: JSON.stringify({ eventType: "back_button_pressed" }),
        source: window.parent,
      }),
    );
  });
  await sheet.focus();
  await page.keyboard.press("Escape");
  await page.mouse.click(180, 20);
  await expect(sheet).toBeVisible();
  expect(posted).toBe(1);
  // Refused: the sheet goes, why over the dock, «Назад» the count's again.
  answer();
  await expect(page.getByRole("alert")).toHaveText(
    /^Касу сьогодні вже закрито о \d{2}:\d{2} · Олена\./,
  );
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect.poll(back).toBe(true);
});

test("a close short or over, by any sum, is felt as a warning, not a success — under a hryvnia too, which wants no reason (spec §4.4; «Усе на бірці» task list, P1-2)", async ({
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
  const state: { now: Drawer; answer: Record<string, unknown> | number } = {
    now: drawer(),
    answer: closeOf({
      expected: "2000.50",
      difference: "-0.50",
      reason_required: false,
    }),
  };
  await stubDrawer(page, state);
  await cash(page, olya, { version: "6.1" });
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  await expect(
    page
      .getByRole("group", { name: "Закриття каси" })
      .locator(".cash-difference"),
  ).toHaveText("Нестача 0,50 грн");
  const buzzes = await page.evaluate(
    () => (window as unknown as { buzzes: string[] }).buzzes,
  );
  // The door's choice before it, if «Оля» chose a store.
  expect(
    buzzes
      .map((data) => JSON.parse(data) as { type: string })
      .filter((buzz) => buzz.type === "notification"),
  ).toEqual([{ type: "notification", notification_type: "warning" }]);
});

/** The WCAG relative luminance of a computed `rgb(…)` colour. */
function luminance(color: string): number {
  const [r = 0, g = 0, b = 0] = (color.match(/[\d.]+/g) ?? []).map(Number);
  const channel = (c: number): number => {
    const v = c / 255;
    return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b);
}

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
  test(`in the ${name} theme the card, the count and the close's figures read at 4.5:1`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 360, height: 640 });
    const state: { now: Drawer; answer: Record<string, unknown> | number } = {
      now: drawer({
        movements: [
          {
            id: randomUUID(),
            store_id: store,
            kind: "EXPENSES",
            direction: "OUT",
            amount: "150.00",
            note: "пакети",
            at: new Date().toISOString(),
            by: "Оля",
            for_close_id: null,
            for_day: null,
            moved_to_close: false,
          },
        ],
      }),
      answer: closeOf({
        expected: "2050.00",
        difference: "-50.00",
      }),
    };
    await stubDrawer(page, state);
    await cash(page, olya, { theme });
    expect(
      await page.evaluate(() => document.documentElement.dataset.theme),
    ).toBe(scheme);
    // Where the drawer stands, `meta` as the screen's line (audit
    // 2026-11-18, orders-cash P2-1).
    await expect(page.locator(".cash-context")).toHaveCSS("font-size", "14px");
    await expect(page.locator(".cash-context")).toHaveCSS("font-weight", "500");
    await expect(page.locator(".cash-context")).toHaveCSS(
      "line-height",
      "19px",
    );
    for (const part of [
      page.locator(".cash-card-title"),
      page.locator(".cash-card-hint"),
      page.locator(".cash-context"),
      page.locator(".cash-row-title").first(),
      page.locator(".cash-row .sale-meta").first(),
      page.locator(".cash-moves .timeline-day").first(),
      page.locator(".cash-moves .timeline-what").first(),
      page.locator(".cash-moves .timeline-meta").first(),
      page.locator(".cash-moves .timeline-sum").first(),
      page.locator(".cash-subhead"),
    ])
      expect(await contrast(part)).toBeGreaterThanOrEqual(4.5);
    // The list's caption the section's, on one line at 360 (audit
    // 2026-11-13, orders-cash P2-2).
    await expectCaption(page.locator(".cash-subhead"));
    expect((await page.locator(".cash-subhead").boundingBox())?.height).toBe(
      16,
    );
    // The ink tag stays dark in either theme (owner decision, 2026-10-21;
    // spec §6.11), its own 1 px edge setting it off the dark background:
    // the cut shape filled with the edge, the face 1 px inside it.
    const look = await card(page).evaluate((node) => {
      const face = node.querySelector(".cash-card-face");
      // What the tokens paint, read as the tag's are.
      const probe = document.createElement("div");
      probe.style.background = "var(--inverse)";
      probe.style.borderTop = "1px solid var(--inverse-edge)";
      document.body.append(probe);
      const own = getComputedStyle(probe);
      const tokens = { face: own.backgroundColor, edge: own.borderTopColor };
      probe.remove();
      return {
        face: face ? getComputedStyle(face).backgroundColor : "",
        edge: getComputedStyle(node).backgroundColor,
        inset: getComputedStyle(node).paddingTop,
        tokens,
        page: getComputedStyle(document.documentElement).backgroundColor,
      };
    });
    expect(luminance(look.face)).toBeLessThan(0.05);
    expect(look.face).toBe(look.tokens.face);
    expect(look.edge).toBe(look.tokens.edge);
    expect(look.inset).toBe("1px");
    if (scheme === "dark") {
      expect(look.edge).not.toBe(look.face);
      expect(look.face).not.toBe(look.page);
    }
    // Its focus ring drawn over the face, at 3:1 on it: the face would
    // paint over the tag's own, and ink is lost on ink (review, 2026-11-03).
    await page.getByRole("heading", { name: "Каса", exact: true }).focus();
    await page.keyboard.press(NEXT);
    await expect(card(page)).toBeFocused();
    const ring = await card(page).evaluate((node) => {
      const drawn = getComputedStyle(node, "::after");
      return {
        style: drawn.outlineStyle,
        width: drawn.outlineWidth,
        color: drawn.outlineColor,
        own: getComputedStyle(node).outlineStyle,
      };
    });
    // The ring 2, inside the ink tag (audit after stage 2, frame P1-1).
    expect(ring).toMatchObject({ style: "solid", width: "2px", own: "none" });
    expect(
      (luminance(ring.color) + 0.05) / (luminance(look.face) + 0.05),
    ).toBeGreaterThanOrEqual(3);
    await page.screenshot({ path: `test-results/cash-main-${name}.png` });
    await card(page).click();
    await field(page).fill("2000");
    for (const part of [field(page), page.locator(".keypad-key").first()])
      expect(await contrast(part)).toBeGreaterThanOrEqual(4.5);
    await page.screenshot({ path: `test-results/cash-count-${name}.png` });
    await page
      .getByRole("button", { name: "Закрити касу", exact: true })
      .click();
    await confirmClose(page);
    const figures = page.getByRole("group", { name: "Закриття каси" });
    for (const part of [
      figures.locator(".cash-sum").first(),
      figures.locator(".owed-what").first(),
      figures.locator(".cash-difference"),
    ])
      expect(await contrast(part)).toBeGreaterThanOrEqual(4.5);
    // Its figures money-l, its title a result's 24 on one line at 360 with
    // the check in its eyelet beside it (spec S28 №1–3; audit 2026-11-18,
    // orders-cash P2-1, P2-2).
    for (const sum of await figures.locator(".cash-sum .sum").all()) {
      await expect(sum).toHaveCSS("font-size", "32px");
      await expect(sum).toHaveCSS("line-height", "34px");
    }
    expect(
      await titleLook(page.getByRole("heading", { name: "Касу закрито" })),
    ).toEqual({
      size: "24px",
      line: "26px",
      weight: "800",
      lines: 1,
      beside: true,
    });
    await page.screenshot({ path: `test-results/cash-closed-${name}.png` });
  });

for (const [name, theme, scheme] of [
  ["light", { bg_color: "#ffffff", text_color: "#000000" }, "light"],
  ["dark", { bg_color: "#17212b", text_color: "#f5f5f5" }, "dark"],
] as const)
  test(`in the ${name} theme a close to the kopeck is the till's own match — the thread on ink in the light, ink on the thread in the dark — at 4.5:1 with its knot; «Каса»'s own line says it with the knot, in the accent (orders and «Каса» task list after stage 2, P1-4)`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 360, height: 640 });
    await stubDrawer(page, { now: drawer(), answer: closeOf() });
    await cash(page, olya, { theme });
    expect(
      await page.evaluate(() => document.documentElement.dataset.theme),
    ).toBe(scheme);
    await card(page).click();
    await field(page).fill("2000");
    await page
      .getByRole("button", { name: "Закрити касу", exact: true })
      .click();
    await confirmClose(page);
    const sticker = page
      .getByRole("group", { name: "Закриття каси" })
      .locator(".cash-difference");
    await expect(sticker).toHaveText("Збіглося до копійки");
    const look = await sticker.evaluate((node) => {
      const probe = document.createElement("span");
      document.body.append(probe);
      const read = (name: string): string => {
        probe.style.color = `var(${name})`;
        return getComputedStyle(probe).color;
      };
      const tokens = {
        thread: read("--thread"),
        onThread: read("--on-thread"),
        inverse: read("--inverse"),
      };
      probe.remove();
      const glyph = node.querySelector(":scope > svg.icon");
      return {
        ground: getComputedStyle(node).backgroundColor,
        ink: getComputedStyle(node).color,
        glyph: glyph ? getComputedStyle(glyph).color : "",
        tokens,
      };
    });
    expect([look.ground, look.ink, look.glyph]).toEqual(
      scheme === "light"
        ? [look.tokens.inverse, look.tokens.thread, look.tokens.thread]
        : [look.tokens.thread, look.tokens.onThread, look.tokens.onThread],
    );
    expect(await contrast(sticker)).toBeGreaterThanOrEqual(4.5);
    expect(await drawn(sticker, "eyelet-knot")).toBe(true);
    await page.screenshot({ path: `test-results/cash-match-${name}.png` });
    // «Каса»'s own line of today: «Збіглося до копійки» in the accent, 700,
    // the knot before it, at 4.5:1.
    await page.getByRole("button", { name: "Готово" }).click();
    const said = page
      .getByRole("group", { name: "Закриття каси" })
      .locator(".cash-difference");
    await expect(said).toHaveText("Збіглося до копійки");
    expect(await drawn(said, "eyelet-knot")).toBe(true);
    expect(
      await said.evaluate((node) => {
        const probe = document.createElement("span");
        probe.style.color = "var(--paid)";
        document.body.append(probe);
        const paid = getComputedStyle(probe).color;
        probe.remove();
        return [
          getComputedStyle(node).color === paid,
          getComputedStyle(node).fontWeight,
        ];
      }),
    ).toEqual([true, "700"]);
    expect(await contrast(said)).toBeGreaterThanOrEqual(4.5);
  });

test("the owner's «Каса»: every task as a row, «Закриття» among them", async ({
  page,
}) => {
  await stubDrawer(page, {
    now: drawer({
      movement_kinds: ["OWNER", "EXPENSES", "SUPPLIER_COURIER", "CHANGE"],
      may_correct: true,
      movements: [
        {
          id: randomUUID(),
          store_id: store,
          kind: "CHANGE",
          direction: "IN",
          amount: "100.00",
          note: null,
          at: "2026-10-20T08:05:00Z",
          by: "Марко",
          for_close_id: null,
          for_day: null,
          moved_to_close: false,
        },
      ],
    }),
    answer: closeOf(),
  });
  await cash(page, owner);
  await expect(
    page.getByRole("button", { name: "Видати з каси", exact: true }),
  ).toHaveAccessibleDescription("Власнику, на витрати, кур’єру");
  await expect(
    page.getByRole("button", { name: "Внести в касу", exact: true }),
  ).toHaveAccessibleDescription("Розмін");
  await expect(
    page.getByRole("button", { name: "Змінити спосіб оплати", exact: true }),
  ).toHaveAccessibleDescription("Будь-яка операція, будь-який день");
  await expect(
    page.getByRole("button", { name: "Закриття", exact: true }),
  ).toHaveAccessibleDescription("Усі закриття й різниці");
  // Put in, an earlier day: its date, «+».
  const row = page
    .getByRole("list", { name: "Видано й внесено" })
    .getByRole("listitem");
  // On the history's thread: a day before today at its left, its time
  // with who under what it was (orders and «Каса» task list after stage 2,
  // P2-2).
  await expect(row.locator(".timeline-day")).toHaveText("20.10");
  await expect(row.locator(".timeline-what")).toHaveText("Внесено · розмін");
  await expect(row.locator(".timeline-meta")).toHaveText(
    /^\d{2}:\d{2} · Марко$/,
  );
  await expect(row.locator(".timeline-sum")).toHaveText("+100,00 грн");
  // The thread itself: the day at the row's left, the eyelet after it, a
  // line of 1.5 down through it, what it was after the eyelet, the sum at
  // the right.
  expect(
    await row.evaluate((item) => {
      const box = item.getBoundingClientRect();
      const at = (name: string): DOMRect | undefined =>
        item.querySelector(name)?.getBoundingClientRect();
      const day = at(".timeline-day");
      const node = at(".timeline-node");
      const what = at(".timeline-what");
      const sum = at(".timeline-sum");
      if (!day || !node || !what || !sum) return null;
      return {
        day: day.left - box.left,
        node: node.left >= day.right && node.right <= what.left,
        sum: Math.round(box.right - sum.right),
        line: getComputedStyle(item, "::before").width,
      };
    }),
  ).toEqual({ day: 0, node: true, sum: 0, line: "1.5px" });
});

test("in the device's face a count of 120 000 at 360: its kopecks and «грн» never broken inside as it is confirmed (2026-12-23)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await deviceFace(page);
  await stubDrawer(page, { now: drawer(), answer: closeOf() });
  await cash(page);
  await card(page).click();
  await field(page).fill("120000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  const ask = (await closeSheet(page)).locator(".count-ask .sum");
  await expect(ask).toHaveText(/^120\s000,00\sгрн$/);
  await expectWholeSum(ask);
  await page.screenshot({ path: "test-results/count-ask-large.png" });
});

test("the count is four taps and the sum: «Каса», the card, «Закрити касу», «Так, закрити»", async ({
  page,
}) => {
  const state = { now: drawer(), answer: closeOf() };
  const server = await stubDrawer(page, state);
  await page.goto("about:blank");
  await page.goto(launch(olya));
  await openStore(page, /^Каса CASH/);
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
  await section(page, "Каса");
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  await expect.poll(() => server.closes.length).toBe(1);
  expect(
    await page.evaluate(() => (window as unknown as { taps: number }).taps),
  ).toBe(4);
});

test("a double tap on «Закрити касу» never closes the drawer: its second half on «Так, закрити» is let go; pressed once the sum is read, it closes («Усе на бірці» sections task list, P1-2)", async ({
  page,
}) => {
  const state = { now: drawer(), answer: closeOf() };
  const server = await stubDrawer(page, state);
  await cash(page);
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  // The second half lands on «Так, закрити»: where «Закрити касу» stood
  // when the question fits one line, lower when a wider font wraps it.
  const box = await page
    .getByRole("button", { name: "Так, закрити" })
    .boundingBox();
  if (!box) throw new Error("not laid out");
  await page.evaluate(
    () =>
      new Promise((done) => {
        setTimeout(done, 100);
      }),
  );
  await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
  await page.evaluate(
    () =>
      new Promise((done) => {
        setTimeout(done, 300);
      }),
  );
  expect(server.closes).toHaveLength(0);
  // The question still stands, the sum to be read.
  await closeSheet(page);
  // Pressed as meant, once the sum is read: taken, once.
  await confirmClose(page);
  await expect(
    page.getByRole("heading", { name: "Касу закрито" }),
  ).toBeVisible();
  expect(server.closes).toHaveLength(1);
});

test("Enter held on «Закрити касу» never closes the drawer: its repeats on «Так, закрити» are let go; pressed afresh, it closes («Усе на бірці» sections task list, P1-2)", async ({
  page,
}) => {
  const state = { now: drawer(), answer: closeOf() };
  const server = await stubDrawer(page, state);
  await cash(page);
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).focus();
  await page.keyboard.down("Enter");
  await expect(
    page.getByRole("button", { name: "Так, закрити" }),
  ).toBeFocused();
  // Held past 0.7 s: the key repeats onto «Так, закрити».
  await page.evaluate(
    () =>
      new Promise((done) => {
        setTimeout(done, 800);
      }),
  );
  await page.keyboard.down("Enter");
  await page.keyboard.down("Enter");
  await page.evaluate(
    () =>
      new Promise((done) => {
        setTimeout(done, 300);
      }),
  );
  expect(server.closes).toHaveLength(0);
  await page.keyboard.up("Enter");
  await page.keyboard.press("Enter");
  await expect(
    page.getByRole("heading", { name: "Касу закрито" }),
  ).toBeVisible();
  expect(server.closes).toHaveLength(1);
});

test("with the server out of reach, the card never opens the count: «Каса» says to count for yourself and close later (G26)", async ({
  page,
}) => {
  const state: {
    now: Drawer;
    answer: Record<string, unknown> | number;
    lost?: boolean;
  } = { now: drawer(), answer: closeOf() };
  const server = await stubDrawer(page, state);
  await cash(page);
  await expect(card(page)).toBeVisible();
  state.lost = true;
  await card(page).click();
  await expect(page.getByRole("alert")).toContainText(
    "Касу зараз не закрити: сервер не відповідає.",
  );
  await expect(
    page.getByRole("heading", { name: "Підрахунок каси" }),
  ).toHaveCount(0);
  expect(server.closes).toHaveLength(0);
});

for (const { felt, counted, difference } of [
  { felt: "success", counted: "2000.00", difference: "0.00" },
  { felt: "warning", counted: "1999.50", difference: "-0.50" },
] as const) {
  test(`a close kept on the phone and confirmed later shows its result, felt once: ${felt} (stage 2, orders task list, P0-1)`, async ({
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
          if (event === "web_app_trigger_haptic_feedback")
            host.buzzes.push(data);
        },
      };
    });
    const state = {
      now: drawer(),
      answer: closeOf({ expected: "2000.00", counted, difference }),
    };
    const server = await stubDrawer(page, state);
    // Where this person's drawer commands are kept on the phone.
    const auth = await page.request.post("/api/v1/auth/telegram", {
      data: { init_data: initData(olya) },
    });
    const { access_token } = (await auth.json()) as { access_token: string };
    const me = (await (
      await page.request.get("/api/v1/me", {
        headers: { Authorization: `Bearer ${access_token}` },
      })
    ).json()) as { organization_id: string; user_id: string };
    const key = `birka:cash-pending:${me.organization_id}:${me.user_id}:${store}`;
    await page.goto("/");
    await page.evaluate(
      ([name, saved]) => {
        localStorage.setItem(name, saved);
      },
      [
        key,
        JSON.stringify({
          key: randomUUID(),
          ambiguous: true,
          body: {
            command: "close",
            store_id: store,
            command_id: randomUUID(),
            counted,
            counted_at: new Date().toISOString(),
            after_close_id: lastClose.id,
          },
        }),
      ] as const,
    );
    await page.goto("about:blank");
    await page.goto(launch(olya, { version: "6.1" }));
    await openStore(page, /^Каса CASH/);
    await expect.poll(() => server.closes.length).toBe(1);
    await expect(
      page.getByRole("heading", { name: "Касу закрито" }),
    ).toBeVisible();
    // Felt once, as when the server answers at once: a difference a
    // warning, as its colour is.
    const buzzes = await page.evaluate(
      () => (window as unknown as { buzzes: string[] }).buzzes,
    );
    expect(buzzes.map((data) => JSON.parse(data) as unknown)).toEqual([
      { type: "notification", notification_type: felt },
    ]);
  });
}

test("the owner's close holds the period's figures (G27)", async ({ page }) => {
  await stubDrawer(page, {
    now: drawer({
      movement_kinds: ["OWNER", "EXPENSES", "SUPPLIER_COURIER", "CHANGE"],
      may_correct: true,
    }),
    answer: closeOf({
      opening_float: "1000.00",
      cash_in: "500.00",
      cash_out: "0.00",
      taken_out: "150.00",
      put_in: "100.00",
      cash_corrected: "0.00",
    }),
  });
  await cash(page, owner);
  await card(page).click();
  await field(page).fill("2000");
  await page.getByRole("button", { name: "Закрити касу", exact: true }).click();
  await confirmClose(page);
  const period = page.getByLabel("Готівка за період");
  await expect(period).toContainText("Готівкою отримано");
  await expect(period).toContainText("500,00 грн");
});
