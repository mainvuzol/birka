import {
  changeStore,
  test,
  expect,
  haptics,
  alone,
  listWay,
  loseOnce,
  openStore,
  rejectList,
  removePart,
  section,
  expectWarningPlate,
  unrouted,
  newList,
  warehouseChecked,
} from "./fixtures";
import type { Locator, Page, Request, Route } from "@playwright/test";
import { createHmac, randomInt, randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";

/**
 * «Початкові залишки» from a parser's file (owner decision, 2026-10-08;
 * ADR-0014): the shops photograph their notebooks, a parser reads them into
 * Birka's format, and each file joins the warehouse's one list. Every line is
 * still answered by a person: the parser's reading is shown beside it as a
 * hint, and only a split the line's own text shows is confirmed by a tap.
 *
 * Each journey has an empty warehouse of its own in the seed, and starts by
 * rejecting a list an earlier run left waiting there: the app offers no
 * second list for a warehouse whose list waits. The two that approve their
 * list open their warehouse, so they run once per seed.
 */
interface Fixture {
  telegram_user_id: string;
  store_id: string;
  second_store_id: string;
  file_location_id: string;
  file_removal_location_id: string;
  file_checks_location_id: string;
  file_slow_location_id: string;
  file_range_location_id: string;
  file_lost_location_id: string;
  file_narrow_location_id: string;
  file_late_location_id: string;
  file_later_location_id: string;
  shared_opening_location_id: string;
  network_owner_telegram_user_id: string;
  network_north_store_id: string;
  network_south_store_id: string;
  network_north_south_location_id: string;
  network_south_manager_telegram_user_id: string;
}
const fixture = JSON.parse(
  readFileSync(
    process.env.BIRKA_E2E_FIXTURE ?? "/tmp/birka-orders-ui-fixture.json",
    "utf8",
  ),
) as Fixture;

/** RIGHT-TO-LEFT OVERRIDE: makes «12 шт» read «шт 21» where it stands. */
const RLO = String.fromCodePoint(0x202e);
/** SOFT HYPHEN: prints nothing, and makes a text differ from its look. */
const SHY = String.fromCodePoint(0x00ad);
/** VARIATION SELECTOR-16: a part of an emoji after a pictograph, hidden after a letter. */
const VS16 = String.fromCodePoint(0xfe0f);
/** LINE SEPARATOR: a line break by Unicode's rules. */
const LINE_SEPARATOR = String.fromCodePoint(0x2028);
/** Emoji a person's name may hold: a heart, a family joined, a keycap. */
const HEART = `${String.fromCodePoint(0x2764)}${VS16}`;
const FAMILY = [0x1f468, 0x1f469, 0x1f467]
  .map((code) => String.fromCodePoint(code))
  .join(String.fromCodePoint(0x200d));
const KEYCAP_ONE = `1${VS16}${String.fromCodePoint(0x20e3)}`;
/** A JSON escape's backslash, written out: the file holds `\` + `u0078`. */
const BACKSLASH = String.fromCharCode(92);
const SLOW =
  "Сервер ще не відповів. Оновіть список і перевірте, чи це збережено; повторити безпечно.";
const LAST =
  "Це останній файл списку. Якщо він помилковий — відхиліть список: склад звільниться.";

function initData(telegramUserId = fixture.telegram_user_id): string {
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

async function token(
  page: Page,
  telegramUserId = fixture.telegram_user_id,
): Promise<string> {
  const auth = await page.request.post("/api/v1/auth/telegram", {
    data: { init_data: initData(telegramUserId) },
  });
  return ((await auth.json()) as { access_token: string }).access_token;
}

/** Each person signed in here, «{organization}:{user}», as the app keeps
 * their drafts on the phone. */
const people = new Map<string, string>();

/** Where the phone keeps a person's new list for a store (2026-12-15). */
async function draftKey(
  page: Page,
  store = fixture.store_id,
  telegramUserId = fixture.telegram_user_id,
): Promise<string> {
  let person = people.get(telegramUserId);
  if (person === undefined) {
    const me = await page.request.get("/api/v1/me", {
      headers: { Authorization: `Bearer ${await token(page, telegramUserId)}` },
    });
    expect(me.ok()).toBe(true);
    const { organization_id, user_id } = (await me.json()) as {
      organization_id: string;
      user_id: string;
    };
    person = `${organization_id}:${user_id}`;
    people.set(telegramUserId, person);
  }
  return `birka:stock-list-draft:${person}:${store}`;
}

/** A name with no digits in it: a digit could be read as a count. */
function word(): string {
  const letters = "абвгдежзиклмнопрстуфхцчшщ";
  return Array.from({ length: 8 }, () =>
    letters.charAt(randomInt(letters.length)),
  ).join("");
}

/** A model of this test's own, in sizes M and L, colour «сірий». */
async function model(page: Page): Promise<string> {
  const name = `Ліст ${word()}`;
  const created = await page.request.post("/api/v1/catalog/products", {
    headers: {
      Authorization: `Bearer ${await token(page)}`,
      "Idempotency-Key": randomUUID(),
    },
    data: {
      store_id: fixture.store_id,
      concept: name,
      variant: { color: "сірий" },
      sizes: [
        { system: "ALPHA", code: "M" },
        { system: "ALPHA", code: "L" },
      ],
    },
  });
  expect(created.status()).toBe(201);
  return name;
}

/** A model of this test's own in the sizes 42 and 44, colour «сірий». */
async function numericModel(page: Page): Promise<string> {
  const name = `Парка ${word()}`;
  const created = await page.request.post("/api/v1/catalog/products", {
    headers: {
      Authorization: `Bearer ${await token(page)}`,
      "Idempotency-Key": randomUUID(),
    },
    data: {
      store_id: fixture.store_id,
      concept: name,
      variant: { color: "сірий" },
      sizes: [
        { system: "NUMERIC_EU", code: "42" },
        { system: "NUMERIC_EU", code: "44" },
      ],
    },
  });
  expect(created.status()).toBe(201);
  return name;
}

/**
 * A size brought into the catalogue by a model in it, as anyone may while a
 * list is answered: a number no other journey's line counts.
 */
async function sizeMade(page: Page, code: string): Promise<void> {
  const created = await page.request.post("/api/v1/catalog/products", {
    headers: {
      Authorization: `Bearer ${await token(page)}`,
      "Idempotency-Key": randomUUID(),
    },
    data: {
      store_id: fixture.store_id,
      concept: `Мірка ${word()}`,
      variant: { color: "сірий" },
      sizes: [{ system: "NUMERIC_EU", code }],
    },
  });
  expect(created.status()).toBe(201);
}

/** A list an earlier run left waiting here is rejected first. */
async function noListWaits(page: Page, location: string): Promise<void> {
  const headers = { Authorization: `Bearer ${await token(page)}` };
  const lists = await page.request.get(
    `/api/v1/snapshots?store_id=${fixture.store_id}&location_id=${location}&status=IN_REVIEW&limit=100`,
    { headers },
  );
  const { items } = (await lists.json()) as {
    items: { snapshot_id: string }[];
  };
  for (const list of items) {
    const rejected = await page.request.post(
      `/api/v1/snapshots/${list.snapshot_id}/reject`,
      { headers, data: { reason: "лишився від іншого прогону" } },
    );
    expect(rejected.ok()).toBe(true);
  }
}

async function openings(page: Page): Promise<void> {
  await page.goto(
    `/#${new URLSearchParams({ tgWebAppData: initData() }).toString()}`,
  );
  await openStore(page, "Основний MAIN");
  await section(page, "Початкові залишки");
}

interface Line {
  text: string;
  photo: string;
  photo_line: number;
  model?: string;
  colours?: string[];
  sizes?: string[];
  size_counts?: { size: string; count: number }[];
  count?: number;
  price?: string;
  note?: string;
}

/** A parser's file, as a parser would write it: indented, `$schema` first. */
function stockFile(
  lines: Line[],
  envelope: Record<string, unknown> = {},
): Buffer {
  return Buffer.from(
    JSON.stringify(
      {
        $schema: "./birka-stock-list-v1.schema.json",
        format: "birka.stock-list",
        version: 1,
        parser: null,
        ...envelope,
        lines,
      },
      null,
      2,
    ),
  );
}

async function choose(
  scope: Locator,
  name: string,
  buffer: Buffer,
): Promise<void> {
  await scope
    .getByLabel("Файл від парсера (.json)")
    .setInputFiles({ name, mimeType: "application/json", buffer });
}

/** «Новий список» for this warehouse, from a file. */
/** The next command sent to `pattern` (never a read of it) refused once,
 * for a reason the screens do not name: its form (422) or a conflict
 * (409). */
async function refuseOnce(
  page: Page,
  pattern: string,
  status: 422 | 409,
): Promise<void> {
  let used = false;
  await page.route(pattern, async (route) => {
    if (used || route.request().method() === "GET") {
      await route.fallback();
      return;
    }
    used = true;
    await route.fulfill({
      status,
      json:
        status === 422
          ? {
              code: "VALIDATION_ERROR",
              message: "Request failed validation",
              details: {},
            }
          : { code: "CONFLICT", message: "Conflict", details: {} },
    });
  });
}

/**
 * «Ще про список» open, «Звідки список» and «Коли перелічено» under it
 * (goods task list after stage 2, P2-4): pressed unless it stands open — a
 * draft or a file that filled them opens it by itself.
 */
async function aboutList(scope: Page | Locator): Promise<void> {
  await warehouseChecked(scope);
  const about = scope.getByRole("button", { name: "Ще про список" });
  if ((await about.getAttribute("aria-expanded")) !== "true")
    await about.click();
  await expect(about).toHaveAttribute("aria-expanded", "true");
}

async function newFromFile(
  page: Page,
  location: string,
  /** The lists' read held back: their grey tags stay, nothing moves. */
  listsHeld = false,
): Promise<Locator> {
  if (listsHeld)
    await page.getByRole("button", { name: "Новий список" }).click();
  else await newList(page);
  const form = page.getByRole("form", { name: "Новий список" });
  await warehouse(page, location);
  await warehouseChecked(form);
  await form
    .getByRole("group", { name: "Як внести список" })
    .getByRole("button", { name: "Завантажити файл" })
    .click();
  return form;
}

function card(page: Page, line: number): Locator {
  return page.getByRole("article", {
    name: `Рядок ${String(line)}`,
    exact: true,
  });
}

/** A line's own screen, from its row (stage 2, goods task list, P0-5). */
async function answer(page: Page, line: number): Promise<Locator> {
  await card(page, line)
    .getByRole("button", { name: /^(Розібрати|Змінити відповідь)$/ })
    .click();
  return page.getByRole("form", { name: `Розбір рядка ${String(line)}` });
}

/** A warehouse of the store, by its id: its name, as its chip says it. */
async function placeName(page: Page, location: string): Promise<string> {
  const answer = await page.request.get(
    `/api/v1/stock-locations?store_id=${fixture.store_id}`,
    { headers: { Authorization: `Bearer ${await token(page)}` } },
  );
  const places = (await answer.json()) as { id: string; name: string }[];
  const name = places.find((place) => place.id === location)?.name;
  expect(name).toBeDefined();
  return name ?? "";
}

/** The new list's warehouse: a chip, or — the only one a list may start
 * at — said and taken (stage 2, goods task list, P0-6). */
async function chip(page: Page, name: string): Promise<void> {
  const form = page.getByRole("form", { name: "Новий список" });
  const button = form
    .getByRole("group", { name: "Склад" })
    .getByRole("button", { name, exact: true });
  const only = form.locator(".opening-place");
  await expect(button.or(only)).toBeVisible();
  if (await only.isVisible()) await expect(only).toHaveText(`Склад «${name}»`);
  else await button.click();
}

async function warehouse(page: Page, location: string): Promise<void> {
  await chip(page, await placeName(page, location));
}

/** The list's other lines, from ⋯'s sheet (P0-6): «Усі», «Не товар»,
 * «Прибрані». */
async function showLines(page: Page, which: string): Promise<void> {
  await page.getByRole("button", { name: /^Інші рядки/ }).click();
  // A tap is taken once the sheet has risen.
  const sheet = page.getByRole("dialog", { name: "Інші рядки" });
  await expect(sheet).toHaveAttribute("data-ready", "");
  await sheet.getByRole("button", { name: new RegExp(`^${which}`) }).click();
  await expect(page.getByRole("dialog")).toHaveCount(0);
}

/** A size of a line's model, a cell (P0-5). */
async function size(editor: Locator, code: string): Promise<void> {
  await editor
    .getByRole("radiogroup", { name: "Розмір" })
    .first()
    .getByRole("radio", { name: code, exact: true })
    .click();
}

/** Its MainButton, outside Telegram the dock's: «Зберегти й далі · …». */
function saving(editor: Locator): Locator {
  return editor.getByRole("button", { name: /^Зберегти/ });
}

/** Saved: the next line opens by itself, or the list; back on the list
 * either way. */
async function save(page: Page, editor: Locator): Promise<void> {
  await saving(editor).click();
  await expect(editor).toHaveCount(0);
  const another = page.getByRole("form", { name: /^Розбір рядка/ });
  if ((await another.count()) > 0)
    await page.getByRole("button", { name: "Назад до списку" }).click();
  await expect(another).toHaveCount(0);
}

/** «Затвердити · N шт.», then «Так, затвердити» in its sheet once the
 * sheet takes a tap (P0-6). */
async function approve(page: Page): Promise<void> {
  await page.getByRole("button", { name: /^Затвердити · / }).click();
  const sheet = page.getByRole("dialog");
  await expect(sheet).toHaveAttribute("data-ready", "");
  await sheet.getByRole("button", { name: "Так, затвердити" }).click();
}

/** The model is the person's choice: searched for, then picked. The search
 * is asked as it is typed, from two letters (stage 2, goods task list,
 * P0-1). */
async function pickModel(editor: Locator, name: string): Promise<void> {
  await editor.getByLabel("Пошук у каталозі").fill(name);
  await editor.getByRole("radio", { name: `${name} сірий` }).click();
}

/** Whether the phone holds the server for gone (ADR-0013 §4.2). */
async function down(page: Page): Promise<boolean> {
  return page.evaluate(async (path) => {
    const { useReach } = (await import(
      path
    )) as typeof import("../src/shared/reach");
    return useReach.getState().down;
  }, "/src/shared/reach.ts");
}

test("a file fills a new list: lines show their photo and reading, a split the line shows is confirmed by a tap, a second file joins, and the owner approves", async ({
  page,
}) => {
  const coat = await model(page);
  await noListWaits(page, fixture.file_location_id);
  await openings(page);
  const form = await newFromFile(page, fixture.file_location_id);
  const about = form.getByRole("button", { name: "Ще про список" });
  await expect(about).toHaveAttribute("aria-expanded", "false");
  const first = stockFile(
    [
      {
        text: `${coat} сірий M-1 L-2`,
        photo: "IMG_0001.jpg",
        photo_line: 1,
        model: coat,
        colours: ["сірий"],
        size_counts: [
          { size: "M", count: 1 },
          { size: "L", count: 2 },
        ],
      },
      {
        text: `${coat} сірий M 3 1200`,
        photo: "IMG_0001.jpg",
        photo_line: 2,
        model: coat,
        colours: ["сірий"],
        sizes: ["M"],
        count: 3,
        price: "1200",
      },
      {
        text: "Залишки на перше жовтня",
        photo: "IMG_0001.jpg",
        photo_line: 3,
        note: "заголовок",
      },
      {
        text: `Куртка ${RLO}абв${SHY} 1 шт`,
        photo: "IMG_0001.jpg",
        photo_line: 4,
      },
      {
        text: `${coat} сірий M-1 4XL-2`,
        photo: "IMG_0001.jpg",
        photo_line: 5,
        model: coat,
        size_counts: [
          { size: "M", count: 1 },
          { size: "4XL", count: 2 },
        ],
      },
    ],
    { source: "Зошит 1", price_kind: "purchase", counted_on: "жовтень" },
  );
  await choose(form, "зошит-1.json", first);
  // What is in it, and where it goes, before anything is sent.
  await expect(form.getByLabel("Що у файлі")).toHaveText(
    "Файл «зошит-1.json»: рядків 5, фото 1, ціни закупівельні. Піде до списку складу «Склад для файлу».",
  );
  // It warns of nothing: a line under the field, on nothing (audit
  // 2026-11-15, goods P2-1).
  await expect(form.getByLabel("Що у файлі")).toHaveClass("t-meta");
  await expect(form.getByLabel("Що у файлі")).toHaveCSS(
    "background-color",
    "rgba(0, 0, 0, 0)",
  );
  // What the file filled is seen before it is saved: «Ще про список»
  // opened by itself (P2-4).
  await expect(about).toHaveAttribute("aria-expanded", "true");
  await expect(form.getByLabel("Звідки список (необов’язково)")).toHaveValue(
    "Зошит 1",
  );
  await expect(form.getByLabel("Коли перелічено (необов’язково)")).toHaveValue(
    "жовтень",
  );
  // Closed, then a broken file, then one that fills nothing: «Ще про
  // список» opens by itself over what goes with it, the first's name and
  // date kept, as before. Then one with a name of its own: it replaces the
  // first's — the two between them change nothing; the first again, its
  // own (review).
  await about.click();
  await expect(about).toHaveAttribute("aria-expanded", "false");
  await choose(form, "зламаний.json", Buffer.from("{"));
  await expect(form.getByLabel("Що у файлі")).toHaveCount(0);
  await expect(about).toHaveAttribute("aria-expanded", "false");
  await choose(
    form,
    "без-назви.json",
    stockFile([
      { text: `${coat} сірий 2 шт`, photo: "IMG_0003.jpg", photo_line: 1 },
    ]),
  );
  await expect(about).toHaveAttribute("aria-expanded", "true");
  await expect(form.getByLabel("Звідки список (необов’язково)")).toHaveValue(
    "Зошит 1",
  );
  await about.click();
  await choose(
    form,
    "зошит-2.json",
    stockFile(
      [{ text: `${coat} сірий 1 шт`, photo: "IMG_0002.jpg", photo_line: 1 }],
      {
        source: "Зошит 2",
      },
    ),
  );
  await expect(about).toHaveAttribute("aria-expanded", "true");
  await expect(form.getByLabel("Звідки список (необов’язково)")).toHaveValue(
    "Зошит 2",
  );
  await expect(form.getByLabel("Коли перелічено (необов’язково)")).toHaveValue(
    "жовтень",
  );
  await about.click();
  await choose(form, "зошит-1.json", first);
  await expect(about).toHaveAttribute("aria-expanded", "true");
  await expect(form.getByLabel("Звідки список (необов’язково)")).toHaveValue(
    "Зошит 1",
  );
  await expect(form.getByLabel("Що у файлі")).toHaveText(
    "Файл «зошит-1.json»: рядків 5, фото 1, ціни закупівельні. Піде до списку складу «Склад для файлу».",
  );
  // The draft kept on the phone holds the file's name, nothing of its
  // content: the name and date it filled in come back with the file.
  const kept = await page.evaluate(
    (key) => window.localStorage.getItem(key),
    await draftKey(page),
  );
  expect(kept).toContain("зошит-1.json");
  expect(kept).not.toContain("Зошит 1");
  expect(kept).not.toContain("жовтень");
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(page.getByRole("heading", { name: "Зошит 1" })).toBeVisible();
  // The room left, as the server measures it: no cap is the phone's own.
  const waiting = await page.request.get(
    `/api/v1/snapshots?store_id=${fixture.store_id}&location_id=${fixture.file_location_id}&status=IN_REVIEW&limit=1`,
    { headers: { Authorization: `Bearer ${await token(page)}` } },
  );
  const { limits } = (
    (await waiting.json()) as {
      items: { summary: { limits: { lines: number; allocations: number } } }[];
    }
  ).items[0]?.summary ?? { limits: { lines: -1, allocations: -1 } };
  // On «Файли списку», the tag's ⋯ (goods task list after stage 2, P0-1).
  await listWay(page, "Файли списку · 1");
  await expect(
    page.getByRole("heading", { name: "Файли списку" }),
  ).toBeFocused();
  await expect(
    page.getByText(
      `Місце у списку: рядків 5 з ${limits.lines.toLocaleString("uk-UA")} · відповідей 0 з ${limits.allocations.toLocaleString("uk-UA")}`,
    ),
  ).toBeVisible();
  await page.getByRole("button", { name: "Назад до «Зошит 1»" }).click();
  await expect(
    page.getByRole("button", { name: "Дії зі списком" }),
  ).toBeFocused();
  await expect(page.getByText(/^Місце у списку/)).toHaveCount(0);
  await showLines(page, "Усі");

  // A line's row: its text, and what the list says of its count.
  await expect(card(page, 1)).toContainText(
    "у рядку по розмірах: M × 1, L × 2",
  );
  // What reorders the line, or prints nothing, is shown as a mark, and the
  // line kept as is.
  const reordered = card(page, 4).locator(".catalog-raw");
  await expect(reordered).toHaveText("4. Куртка ⟦U+202E⟧абв⟦U+00AD⟧ 1 шт");
  expect(await card(page, 4).innerText()).not.toContain(RLO);
  expect(await card(page, 4).innerText()).not.toContain(SHY);

  // On its own screen, its photo and what the parser read, as a hint; the
  // split the line shows offered, and taken only by a tap (stage 2, goods
  // task list, P0-5).
  let editor = await answer(page, 1);
  await expect(editor).toContainText("Фото: IMG_0001.jpg, рядок 1");
  await expect(editor).toContainText(
    `Прочитано: ${coat} · сірий · M × 1, L × 2`,
  );
  const bySize = editor.getByLabel("Як у рядку: M 1 · L 2");
  await expect(bySize).toBeVisible();
  await expect(bySize).not.toBeChecked();
  await expect(editor.getByRole("radio", { checked: true })).toHaveCount(0);
  await bySize.check();
  await expect(
    editor
      .getByRole("list", { name: "Розміри й кількість, як у рядку" })
      .getByRole("listitem"),
  ).toHaveText(["M × 1", "L × 2"]);
  await expect(editor.getByRole("radiogroup", { name: "Розмір" })).toHaveCount(
    0,
  );
  await expect(saving(editor)).toBeDisabled();
  await pickModel(editor, coat);
  await expect(saving(editor)).toHaveText("Зберегти й далі · M × 1, L × 2 шт.");
  await saving(editor).click();

  // The next line opens by itself. A number without «шт» is the parser's,
  // not the line's.
  editor = page.getByRole("form", { name: "Розбір рядка 2" });
  await expect(editor).toContainText("Парсер прочитав кількість: 3");
  await expect(editor).toContainText(
    "Парсер прочитав кількість, але в рядку вона не написана зі «шт» — це лише підказка. Вкажіть кількість і звідки вона відома.",
  );
  await expect(editor).toContainText("Ціна з зошита: 1200 (закупівельна)");
  // The count the parser read is never offered as stated, nor one piece;
  // the one size it read is chosen, dashed until touched (В-Г7 (а)).
  await expect(editor.getByLabel(/Як у списку/)).toHaveCount(0);
  await expect(editor.getByLabel(/Як у рядку/)).toHaveCount(0);
  await expect(
    editor.getByLabel("Рядок без кількості — одна штука"),
  ).toHaveCount(0);
  await expect(editor.locator(".opening-ways input:checked")).toHaveCount(0);
  const read = editor.getByRole("radio", { name: "M", exact: true });
  await expect(read).toHaveAttribute("aria-checked", "true");
  await expect(read).toHaveClass(/suggested/);
  await expect(read).toHaveAccessibleDescription(
    "Схоже на M — торкніться, щоб підтвердити",
  );
  await expect(editor).toContainText(
    "Схоже на M — торкніться, щоб підтвердити",
  );
  // The search starts from the model as read, never with its colour.
  await expect(editor.getByLabel("Пошук у каталозі")).toHaveValue(coat);
  await editor.getByLabel("Відомо інакше").check();
  await pickModel(editor, coat);
  await size(editor, "M");
  await expect(read).toHaveClass(/chosen/);
  await expect(editor).not.toContainText("Схоже на M");
  await editor.getByLabel("Кількість").fill("3");
  await expect(saving(editor)).toBeDisabled();
  await editor.getByLabel("Звідки це відомо").fill("на фото видно 3 шт");
  await saving(editor).click();

  editor = page.getByRole("form", { name: "Розбір рядка 3" });
  await expect(editor).toContainText("Примітка парсера: заголовок");
  for (const [line, why] of [
    [3, "заголовок сторінки"],
    [4, "не наша модель"],
  ] as const) {
    editor = page.getByRole("form", { name: `Розбір рядка ${String(line)}` });
    await editor.getByRole("button", { name: "Не товар" }).click();
    await editor.getByLabel("Чому це не товар").fill(why);
    await saving(editor).click();
  }

  // A size the catalogue lacks: no tap; the person creates it, or says how.
  editor = page.getByRole("form", { name: "Розбір рядка 5" });
  await expect(editor.getByLabel(/Як у рядку/)).toHaveCount(0);
  await expect(editor).toContainText(
    "Рядок показує кількість по розмірах (M × 1, 4XL × 2), але розміру «4XL» немає в каталозі.",
  );
  await editor.getByRole("button", { name: "Не товар" }).click();
  await editor.getByLabel("Чому це не товар").fill("розмір 4XL ще не заведено");
  // The last line: «Зберегти», back to the list.
  await expect(saving(editor)).toHaveText("Зберегти · не товар");
  await saving(editor).click();
  await expect(editor).toHaveCount(0);
  await expect(card(page, 1)).toContainText(
    "Звідки кількість: Як у рядку, по розмірах",
  );
  await expect(card(page, 1)).toContainText(`→ ${coat} сірий, M × 1`);
  await expect(card(page, 1)).toContainText(`→ ${coat} сірий, L × 2`);
  await expect(card(page, 2)).toContainText("Звідки кількість: Відомо інакше");
  for (const [line, why] of [
    [3, "заголовок сторінки"],
    [4, "не наша модель"],
    [5, "розмір 4XL ще не заведено"],
  ] as const)
    await expect(card(page, line)).toContainText(`Не товар: ${why}`);

  // A second file joins the same list.
  await listWay(page, "Додати файл");
  const adding = page.getByRole("form", { name: "Додати файл" });
  await choose(
    adding,
    "зошит-2.json",
    stockFile(
      [
        {
          text: `${coat} сірий L-1`,
          photo: "IMG_0002.jpg",
          photo_line: 1,
          model: coat,
          size_counts: [{ size: "L", count: 1 }],
        },
      ],
      { source: "Зошит 2" },
    ),
  );
  await expect(adding.getByLabel("Що у файлі")).toHaveText(
    "Файл «зошит-2.json»: рядків 1, фото 1. Піде до списку складу «Склад для файлу».",
  );
  // How much room the list has, where lines are added too (review).
  await expect(adding.getByText(/^Місце у списку: рядків 5 з /)).toBeVisible();
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  // Added: back on the list, read again first — no «Затвердити» of the
  // list before it, even for a moment (review); its files on their own
  // screen (P0-1).
  await expect(adding).toHaveCount(0);
  expect(await page.locator(".pay-panel.order-dock").count()).toBe(0);
  // Said on the list, from the write's answer (audit 2026-11-25, goods
  // P1-1); the check at 360 under it stands as before.
  await expect(
    page.getByRole("status").filter({ hasText: /^Файл додано: рядків 1\.$/ }),
  ).toBeVisible();

  // At 360 × 640, light and dark, a list in work of two files, a line
  // still waiting — no «Затвердити», even for the moment the list is read
  // again: the header, the tag and the switch over the menu, nothing between
  // the switch's row and the first line (P0-1, its first criterion). The
  // tag's line of what the waiting holds takes four lines at 360 px in the
  // words approved, so the first line itself begins a short scroll below —
  // said to the owner (batch 10's report).
  const size360 = page.viewportSize();
  await page.setViewportSize({ width: 360, height: 640 });
  for (const scheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: scheme });
    await page.evaluate(() => {
      window.scrollTo(0, 0);
    });
    await expect(page.locator(".pay-panel.order-dock")).toHaveCount(0);
    const room = await page.evaluate(() => {
      const menu = document.querySelector('nav[aria-label="Розділи"]');
      return Math.min(
        innerHeight,
        menu?.getBoundingClientRect().top ?? innerHeight,
      );
    });
    for (const seen of [
      page.locator(".screen-header h1"),
      page.locator(".opening-hero"),
      page.getByRole("group", { name: "Які рядки" }),
    ]) {
      const box = await seen.boundingBox();
      expect(box).not.toBeNull();
      expect((box?.y ?? 0) + (box?.height ?? 0)).toBeLessThanOrEqual(room);
    }
    const others = await page
      .getByRole("button", { name: /^Інші рядки/ })
      .boundingBox();
    const first = await page
      .getByRole("article", { name: /^Рядок \d+$/ })
      .first()
      .boundingBox();
    expect(others).not.toBeNull();
    expect(first).not.toBeNull();
    expect(
      (first?.y ?? 0) - (others?.y ?? 0) - (others?.height ?? 0),
    ).toBeLessThanOrEqual(16);
    expect(await fitsWidth(page)).toBe(true);
    await page.screenshot({
      path: `test-results/openings-two-files-360-${scheme}.png`,
    });
  }
  await page.emulateMedia({ colorScheme: "light" });
  if (size360) await page.setViewportSize(size360);

  await listWay(page, "Файли списку · 2");
  const second = page.getByRole("article", { name: "Файл 2" });
  await expect(second.locator(".today-tag-title")).toHaveText(
    "2. «зошит-2.json» · Звідки: Зошит 2",
  );
  await expect(second).toContainText("Рядки 6–6 · розібрано 0 з 1");
  await expect(second).toContainText(/Додано: Оля, /);

  // Its lines alone, «Показати рядки»: the list says whose, over the
  // switch — no `<select>` (P0-1); its one size with its count, by a tap.
  await second.getByRole("button", { name: "Показати рядки" }).click();
  const whose = page.locator(".opening-file-line p");
  await expect(whose).toHaveText("Рядки файлу «2. зошит-2.json»");
  await expect(whose).toBeFocused();
  await expect(page.locator("section.openings select")).toHaveCount(0);
  await expect(card(page, 6)).toBeVisible();
  await expect(card(page, 1)).toHaveCount(0);
  editor = await answer(page, 6);
  await expect(editor).toContainText("Файл: «зошит-2.json»");
  const oneSize = editor.getByLabel("Як у рядку: L 1");
  await expect(oneSize).not.toBeChecked();
  await oneSize.check();
  await pickModel(editor, coat);
  await save(page, editor);
  await expect(card(page, 6)).toContainText(`→ ${coat} сірий, L × 1`);
  // «Усі файли»: every file's lines again.
  await page.getByRole("button", { name: "Усі файли" }).click();
  await expect(whose).toHaveCount(0);
  await expect(card(page, 1)).toBeVisible();

  // The approval names what rests on the split the lines showed — in its
  // sheet, under the number; nothing of it on the list (P0-1).
  await expect(page.getByLabel("Затвердження списку")).toHaveCount(0);
  await page.getByRole("button", { name: /^Затвердити · / }).click();
  const confirm = page.getByRole("dialog", { name: "Затвердити «Зошит 1»?" });
  await expect(confirm).toHaveAttribute("data-ready", "");
  for (const said of [
    "Як у рядку, по розмірах: 2 рядки · 4 шт.",
    "Відомо інакше: 1 рядок · 3 шт.",
    "Файлів у списку: 2",
  ])
    await expect(
      confirm.locator(".opening-summary").getByText(said, { exact: true }),
    ).toBeVisible();
  await confirm.getByRole("button", { name: "Так, затвердити" }).click();
  await expect(
    page.getByText(
      "Затверджено: 7 шт. стали початковим залишком складу «Склад для файлу».",
    ),
  ).toBeVisible();
  // Decided, a line's screen opens no more: what was read of it is on its
  // row (review, 2026-11-08).
  await expect(card(page, 6)).toContainText("Фото: IMG_0002.jpg, рядок 1");
  await expect(card(page, 6).getByRole("button")).toHaveCount(0);

  // The line is kept as the file wrote it: the mark was only on the screen.
  const headers = { Authorization: `Bearer ${await token(page)}` };
  const lists = await page.request.get(
    `/api/v1/snapshots?store_id=${fixture.store_id}&location_id=${fixture.file_location_id}&limit=1`,
    { headers },
  );
  const [list] = ((await lists.json()) as { items: { snapshot_id: string }[] })
    .items;
  const lines = await page.request.get(
    `/api/v1/snapshots/${list?.snapshot_id ?? ""}/lines?limit=50`,
    { headers },
  );
  const { items } = (await lines.json()) as {
    items: { line_no: number; raw_text: string }[];
  };
  expect(items.find((line) => line.line_no === 4)?.raw_text).toBe(
    `Куртка ${RLO}абв${SHY} 1 шт`,
  );
});

test("a file added by mistake is removed with its answers, the last file is not, and a removed file comes back as a new one", async ({
  page,
}) => {
  const coat = await model(page);
  await noListWaits(page, fixture.file_removal_location_id);
  await openings(page);
  const first = stockFile(
    [{ text: `${coat} сірий M 2 шт`, photo: "P1.jpg", photo_line: 1 }],
    { source: "Зошит прибирання" },
  );
  const wrong = stockFile([
    { text: `${coat} сірий L 1 шт`, photo: "P2.jpg", photo_line: 1 },
    { text: "Разом по сторінці", photo: "P2.jpg", photo_line: 2 },
  ]);
  const form = await newFromFile(page, fixture.file_removal_location_id);
  await choose(form, "a.json", first);
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(
    page.getByRole("heading", { name: "Зошит прибирання" }),
  ).toBeVisible();

  // The one file of a list is not removed: the list is rejected instead.
  // The files, ⋯'s screen of their own (goods task list after stage 2,
  // P0-1).
  const back = page.getByRole("button", {
    name: "Назад до «Зошит прибирання»",
  });
  await listWay(page, "Файли списку · 1");
  const one = page.getByRole("article", { name: "Файл 1" });
  await expect(
    one.getByRole("button", { name: "Прибрати файл" }),
  ).toBeDisabled();
  await expect(one).toContainText(LAST);
  await back.click();

  await listWay(page, "Додати файл");
  const adding = page.getByRole("form", { name: "Додати файл" });
  await expect(
    page.getByRole("heading", { name: "Додати файл" }),
  ).toBeFocused();
  await choose(adding, "b.json", wrong);
  // Refused for a reason the screen does not name: a file's words, never
  // an order's (review, 2026-10-24) — what was not done, then the step
  // (owner, В-П1 (б), 2026-11-11).
  await refuseOnce(page, "**/api/v1/snapshots/*/parts?**", 422);
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding.getByRole("alert")).toHaveText(
    "Файл не додано. Перевірте його.",
  );
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding).toHaveCount(0);
  await listWay(page, "Файли списку · 2");
  const two = page.getByRole("article", { name: "Файл 2" });
  await expect(two).toContainText("Рядки 2–3 · розібрано 0 з 2");
  await expect(
    one.getByRole("button", { name: "Прибрати файл" }),
  ).toBeEnabled();
  await expect(one).not.toContainText(LAST);
  await back.click();

  // One of its lines answered, then the file goes, with that answer.
  await showLines(page, "Усі");
  let editor = await answer(page, 2);
  await expect(editor.getByLabel("Як у списку: 1 шт.")).toBeChecked();
  await pickModel(editor, coat);
  await size(editor, "L");
  await save(page, editor);
  await expect(page.locator(".opening-progress")).toContainText(
    "Розібрано 1 з 3",
  );
  await listWay(page, "Файли списку · 2");
  await expect(two).toContainText("розібрано 1 з 2");
  // Its lines shown, then its files' screen again: the file whose lines
  // the list shows is the one removed below.
  await two.getByRole("button", { name: "Показати рядки" }).click();
  const whose = page.locator(".opening-file-line p");
  await expect(whose).toHaveText("Рядки файлу «2. b.json»");
  await listWay(page, "Файли списку · 2");

  // Asked in a sheet, the same words; «Так, прибрати», no «Скасувати».
  await two.getByRole("button", { name: "Прибрати файл" }).click();
  const asking = page.getByRole("dialog", { name: "Прибрати файл?" });
  await expect(asking.locator(".opening-asked")).toHaveText(
    "Прибрати файл «b.json»? Рядки цього файлу (2) не увійдуть до затвердження, а відповіді на них (1) зникнуть; рядки буде видно як прибрані. Інші файли лишаться.",
  );
  await expect(asking.getByRole("button", { name: "Скасувати" })).toHaveCount(
    0,
  );
  await page.keyboard.press("Escape");
  await expect(asking).toHaveCount(0);
  await expect(
    two.getByRole("button", { name: "Прибрати файл" }),
  ).toBeFocused();
  await refuseOnce(page, "**/api/v1/snapshots/*/parts/*/remove?**", 409);
  await removePart(page, two, "Прибрати файл");
  await expect(asking).toHaveCount(0);
  await expect(
    page.getByText(
      "Файл не прибрано. Поки ви працювали, список змінився — перегляньте його.",
      { exact: true },
    ),
  ).toBeVisible();
  await removePart(page, two, "Прибрати файл");
  await expect(two).toContainText(/Прибрано: Оля, /);
  await expect(two).not.toContainText(/Додано: /);
  await expect(two).toHaveClass(/part-removed/);
  // The one left is the last again.
  await expect(
    one.getByRole("button", { name: "Прибрати файл" }),
  ).toBeDisabled();
  await expect(one).toContainText(LAST);
  await expect(two.getByRole("button", { name: "Прибрати файл" })).toHaveCount(
    0,
  );
  await back.click();
  await expect(page.locator(".opening-progress")).toContainText(
    "Розібрано 0 з 1",
  );
  // The line over the switch names the file as it now is (review).
  await expect(whose).toHaveText("Рядки файлу «2. b.json» (прибрано)");
  await page.getByRole("button", { name: "Усі файли" }).click();
  await expect(whose).toHaveCount(0);

  // Its lines stay readable, as removed, and take no answer.
  await showLines(page, "Прибрані");
  await expect(card(page, 2)).toContainText("Прибрано");
  await expect(card(page, 3)).toContainText("Прибрано");
  await expect(
    card(page, 2).getByRole("button", { name: /Розібрати|Змінити/ }),
  ).toHaveCount(0);

  // Added again, it is a new file, whose lines wait to be answered.
  await listWay(page, "Додати файл");
  await choose(adding, "b.json", wrong);
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding).toHaveCount(0);
  await listWay(page, "Файли списку · 2");
  const three = page.getByRole("article", { name: "Файл 3" });
  await expect(three).toContainText("Рядки 4–5 · розібрано 0 з 2");
  await back.click();
  await showLines(page, "Усі");
  await expect(card(page, 4)).toContainText(/Чекає|Потребує уваги/);

  editor = await answer(page, 1);
  await pickModel(editor, coat);
  await size(editor, "M");
  await save(page, editor);
  await expect(card(page, 1)).toContainText("Розібрано");
  editor = await answer(page, 4);
  await pickModel(editor, coat);
  await size(editor, "L");
  await save(page, editor);
  await expect(card(page, 4)).toContainText("Розібрано");
  editor = await answer(page, 5);
  await editor.getByRole("button", { name: "Не товар" }).click();
  await editor.getByLabel("Чому це не товар").fill("підсумок сторінки");
  await save(page, editor);
  await expect(card(page, 5)).toContainText("Не товар: підсумок сторінки");

  // Two files left of three: the sheet counts the two (P0-1).
  await page.getByRole("button", { name: /^Затвердити · / }).click();
  const confirm = page.getByRole("dialog", {
    name: "Затвердити «Зошит прибирання»?",
  });
  await expect(confirm).toHaveAttribute("data-ready", "");
  await expect(
    confirm.getByText("Файлів у списку: 2", { exact: true }),
  ).toBeVisible();
  await confirm.getByRole("button", { name: "Так, затвердити" }).click();
  await expect(
    page.getByText(
      "Затверджено: 3 шт. стали початковим залишком складу «Склад, де прибирають файл».",
    ),
  ).toBeVisible();
});

test("a file not in Birka's format is refused before it is sent, and the same file twice is refused by the server", async ({
  page,
}) => {
  await noListWaits(page, fixture.file_checks_location_id);
  const sent: string[] = [];
  page.on("request", (request) => {
    if (
      request.method() === "POST" &&
      request.url().includes("/api/v1/snapshots")
    )
      sent.push(request.url());
  });
  await openings(page);
  const form = await newFromFile(page, fixture.file_checks_location_id);
  const refused = form.getByRole("alert");
  const line = {
    text: "Куртка 1 шт",
    photo: "IMG_0001.jpg",
    photo_line: 1,
  };
  // Birka reads a concept here («лоран»), the parser a model («Лоран»).
  const read = {
    text: "Лоран шоколад M 3 1200",
    photo: "IMG_0001.jpg",
    photo_line: 2,
    model: "Лоран",
    colours: ["шоколад"],
    count: 3,
  };
  const valid = JSON.stringify(stockFile([line, read]).toString());
  const refusals: [string, Buffer, string][] = [
    [
      "bytes.json",
      Buffer.from([0x7b, 0x22, 0xff, 0xfe, 0x22, 0x7d]),
      "Файл не в кодуванні UTF-8. Збережіть його як UTF-8.",
    ],
    [
      "text.json",
      Buffer.from("format: birka.stock-list"),
      "Це не JSON-файл, або він пошкоджений.",
    ],
    [
      "other.json",
      Buffer.from(JSON.stringify({ format: "other", version: 1, lines: [] })),
      "Це не файл формату Бірки («birka.stock-list»).",
    ],
    [
      "v2.json",
      stockFile([line], { version: 2 }),
      "Версія формату 2 не підтримується: застосунок читає версію 1.",
    ],
    [
      "twice.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1,"lines":[{"text":"А 1 шт","photo":"a.jpg","photo_line":1},{"text":"Б 1 шт","photo":"a.jpg","te${BACKSLASH}u0078t":"В 1 шт","photo_line":2}]}`,
      ),
      "Рядок 2 файлу: ключ «text» повторюється.",
    ],
    // A key that runs on is named by its first sixty characters (review,
    // 2026-10-09).
    [
      "runs-on.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1,"lines":[{"text":"А 1 шт","photo":"a.jpg","photo_line":1,"${"к".repeat(90)}":1,"${"к".repeat(90)}":2}]}`,
      ),
      `Рядок 1 файлу: ключ «${"к".repeat(60)}…» повторюється.`,
    ],
    [
      "float.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1,"lines":[{"text":"А 3 шт","photo":"a.jpg","photo_line":1,"count":3.0}]}`,
      ),
      "Рядок 1 файлу: «count» має бути цілим числом, а записано 3.0.",
    ],
    [
      "split.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1,"lines":[{"text":"А 1 шт","photo":"a.jpg","photo_line":1},{"text":"Б M-2","photo":"a.jpg","photo_line":2,"size_counts":[{"size":"M","count":2e0}]}]}`,
      ),
      "Рядок 2 файлу: «count» має бути цілим числом, а записано 2e0.",
    ],
    [
      "version.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1.0,"lines":[{"text":"А 1 шт","photo":"a.jpg","photo_line":1}]}`,
      ),
      "Файл: «version» має бути цілим числом, а записано 1.0.",
    ],
    // A number too large to read is Infinity to the phone, then null, then
    // left out: refused wherever it stands, as the validator refuses it.
    [
      "model.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1,"lines":[{"text":"А 1 шт","photo":"a.jpg","photo_line":1,"model":1e400}]}`,
      ),
      "Рядок 1 файлу: у «model» записано 1e400 — завелике число, застосунок його не прочитає.",
    ],
    [
      "price.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1,"lines":[{"text":"А 1 шт","photo":"a.jpg","photo_line":1},{"text":"Б 1 шт","photo":"a.jpg","photo_line":2,"price":-1e999}]}`,
      ),
      "Рядок 2 файлу: у «price» записано -1e999 — завелике число, застосунок його не прочитає.",
    ],
    [
      "counts.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1,"lines":[{"text":"А M-1","photo":"a.jpg","photo_line":1,"size_counts":1e400}]}`,
      ),
      "Рядок 1 файлу: у «size_counts» записано 1e400 — завелике число, застосунок його не прочитає.",
    ],
    [
      "note.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1,"lines":[{"text":"А 1 шт","photo":"a.jpg","photo_line":1,"note":2e308}]}`,
      ),
      "Рядок 1 файлу: у «note» записано 2e308 — завелике число, застосунок його не прочитає.",
    ],
    [
      "digits.json",
      Buffer.from(
        `{"format":"birka.stock-list","version":1,"lines":[{"text":"А 1 шт","photo":"a.jpg","photo_line":1${"0".repeat(400)}}]}`,
      ),
      `Рядок 1 файлу: у «photo_line» записано 1${"0".repeat(19)}… — завелике число, застосунок його не прочитає.`,
    ],
    [
      "long.json",
      stockFile(
        Array.from({ length: 1001 }, (_, index) => ({
          ...line,
          photo_line: index + 1,
        })),
      ),
      "Рядків у файлі: 1001, а один файл бере не більше 1000. Розділіть його.",
    ],
    [
      "large.json",
      stockFile(
        Array.from({ length: 1000 }, (_, index) => ({
          text: "ж".repeat(500),
          photo: "IMG_0001.jpg",
          photo_line: index + 1,
        })),
      ),
      "Файл завеликий — розділіть його на два.",
    ],
  ];
  for (const [name, bytes, said] of refusals) {
    await choose(form, name, bytes);
    await expect(refused).toContainText(`Файл «${name}» не прийнято:`);
    await expect(refused).toContainText(said);
    await expect(
      form.getByRole("button", { name: "Зберегти список" }),
    ).toBeDisabled();
  }
  expect(sent).toEqual([]);

  // A valid file, a BOM before it, makes the list.
  const checked = Buffer.concat([
    Buffer.from([0xef, 0xbb, 0xbf]),
    Buffer.from(JSON.parse(valid) as string),
  ]);
  await choose(form, "перевірка.json", checked);
  await expect(form.getByLabel("Що у файлі")).toContainText(
    "Файл «перевірка.json»: рядків 2, фото 1.",
  );
  await aboutList(form);
  await form.getByLabel("Звідки список (необов’язково)").fill("Перевірка");
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(page.getByRole("heading", { name: "Перевірка" })).toBeVisible();
  expect(sent).toHaveLength(1);

  // The search starts from the model the parser read: not Birka's own
  // reading of the concept, and never with the colour.
  await showLines(page, "Усі");
  const editor = await answer(page, 2);
  await expect(editor.getByLabel("Пошук у каталозі")).toHaveValue("Лоран");
  await page.getByRole("button", { name: "Назад до списку" }).click();

  // The same file again is the server's to refuse, naming the file.
  await listWay(page, "Додати файл");
  const adding = page.getByRole("form", { name: "Додати файл" });
  await choose(adding, "перевірка-2.json", checked);
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding.getByRole("alert")).toHaveText(
    "Цей файл уже є в списку: «перевірка.json». Двічі його не додають.",
  );

  // What only the server checks is named by its line, from the server; a
  // key that runs on is named by its first sixty characters (review,
  // 2026-10-09).
  const runsOn = "з".repeat(80);
  await choose(
    adding,
    "службові.json",
    Buffer.from(
      `{"format":"birka.stock-list","version":1,"lines":[{"text":"А 1 шт","photo":"b.jpg","photo_line":1},{"text":"Б\\t2 шт","photo":"b.jpg","photo_line":2},{"text":"В 1 шт","photo":"b.jpg","photo_line":3,"colour":"сірий"},{"text":"Г 1 шт","photo":"b.jpg","photo_line":4,"${runsOn}":1}]}`,
    ),
  );
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding.getByRole("alert").getByRole("listitem")).toHaveText([
    "Рядок 2 файлу: у полі «текст» є службовий символ (перенесення рядка чи табуляція).",
    "Рядок 3 файлу: невідоме поле «colour».",
    `Рядок 4 файлу: невідоме поле «${"з".repeat(60)}…».`,
  ]);

  // A refusal that names no line in its context is placed by its index;
  // those the server counted without listing them are counted too.
  await page.route("**/api/v1/snapshots/*/parts?*", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    await route.fulfill({
      status: 422,
      json: {
        detail: [
          {
            type: "missing",
            loc: ["body", "file", "lines", 4, "photo"],
            msg: "Field required",
          },
          {
            type: "string_too_long",
            loc: ["body", "file", "lines", 4, "size_counts", 0, "size"],
            msg: "String should have at most 20 characters",
          },
        ],
        detail_truncated: 3,
      },
    });
  });
  await choose(
    adding,
    "п’ятий.json",
    stockFile(
      Array.from({ length: 5 }, (_, index) => ({
        ...line,
        photo: "c.jpg",
        photo_line: index + 1,
      })),
    ),
  );
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding.getByRole("alert").getByRole("listitem")).toHaveText([
    "Рядок 5 файлу: поле «фото» відсутнє.",
    "Рядок 5 файлу: поле «розмір» задовге.",
    "…і ще 3",
  ]);
  await unrouted(page);

  // A file larger than the server takes is not sent: said by the phone. The
  // file as the server measures it — compact, its nulls left out — may be
  // 950 000 bytes, and not one more.
  const before = sent.length;
  const near = { ...line, photo: "d.jpg" };
  const base = Buffer.byteLength(
    JSON.stringify({
      format: "birka.stock-list",
      version: 1,
      parser: "",
      lines: [near],
    }),
  );
  const padded = (bytes: number): Buffer =>
    stockFile([near], {
      $schema: undefined,
      parser: "x".repeat(bytes - base),
    });
  await choose(adding, "межа.json", padded(950_000));
  await expect(adding.getByLabel("Що у файлі")).toBeVisible();
  await expect(
    adding.getByRole("button", { name: "Додати до списку" }),
  ).toBeEnabled();
  await choose(adding, "за-межею.json", padded(950_001));
  await expect(adding.getByRole("alert")).toContainText(
    "Файл «за-межею.json» не прийнято:",
  );
  await expect(adding.getByRole("alert")).toContainText(
    "Файл завеликий — розділіть його на два.",
  );
  await expect(
    adding.getByRole("button", { name: "Додати до списку" }),
  ).toBeDisabled();
  expect(sent).toHaveLength(before);
});

test("a record that may be a size with its count or a range of sizes is asked about, and the split is taken by a tap only once it is read as a size with its count", async ({
  page,
}) => {
  const parka = await numericModel(page);
  const coat = await model(page);
  // Counts no size of the catalogue is written as, until this journey
  // makes one: four digits, no other journey's.
  const [early, late] = [1000, 5000].map((from) =>
    String(from + randomInt(4000)),
  ) as [string, string];
  await noListWaits(page, fixture.file_range_location_id);
  const answers: Record<string, unknown>[] = [];
  page.on("request", (request) => {
    if (request.method() === "PUT" && request.url().includes("/lines/"))
      answers.push(request.postDataJSON() as Record<string, unknown>);
  });
  await openings(page);
  const form = await newFromFile(page, fixture.file_range_location_id);
  await choose(
    form,
    "діапазони.json",
    stockFile(
      [
        {
          text: `${parka} сірий 42-44`,
          photo: "R.jpg",
          photo_line: 1,
          model: parka,
          size_counts: [{ size: "42", count: 44 }],
        },
        {
          text: `${parka} сірий 42 – 44`,
          photo: "R.jpg",
          photo_line: 2,
          model: parka,
          size_counts: [{ size: "42", count: 44 }],
        },
        {
          text: `${coat} сірий M-${early}`,
          photo: "R.jpg",
          photo_line: 3,
          model: coat,
          size_counts: [{ size: "M", count: Number(early) }],
        },
        {
          text: `${coat} сірий M-${late}`,
          photo: "R.jpg",
          photo_line: 4,
          model: coat,
          size_counts: [{ size: "M", count: Number(late) }],
        },
      ],
      { source: "Зошит діапазонів" },
    ),
  );
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(
    page.getByRole("heading", { name: "Зошит діапазонів" }),
  ).toBeVisible();
  await showLines(page, "Усі");

  // 44 is a size too: the record may be read either way, and the line's
  // screen asks it first, nothing answered for the person; the split as
  // the line shows it waits for the answer.
  let editor = await answer(page, 1);
  const question = editor.getByRole("group", { name: "Запис «42-44» — це:" });
  await expect(question).toBeVisible();
  await expect(editor.getByLabel(/Як у рядку/)).toHaveCount(0);
  await expect(editor.locator("input[type=radio]:checked")).toHaveCount(0);
  await question.getByLabel("Розмір 42 — 44 шт.").check();
  const bySize = editor.getByLabel("Як у рядку: 42 44");
  await expect(bySize).toBeVisible();
  await expect(bySize).not.toBeChecked();
  // Read as a range after all: the tap goes, and the choice made with it.
  await bySize.check();
  await question.getByLabel("Діапазон розмірів 42–44").check();
  await expect(editor.getByLabel(/Як у рядку/)).toHaveCount(0);
  await expect(editor).toContainText(
    "Діапазон не каже, скільки якого розміру: вкажіть розміри й кількість і звідки вони відомі.",
  );
  await question.getByLabel("Розмір 42 — 44 шт.").check();
  await expect(bySize).not.toBeChecked();
  await bySize.check();
  await pickModel(editor, parka);
  await save(page, editor);
  await expect(card(page, 1)).toContainText(
    "Звідки кількість: Як у рядку, по розмірах",
  );
  await expect(card(page, 1)).toContainText(`→ ${parka} сірий, 42 × 44`);
  expect(answers).toHaveLength(1);
  expect(answers[0]).toMatchObject({
    quantity_basis: "STATED_BY_SIZE",
    split_read_as: "SIZE_WITH_COUNT",
  });
  // The person's word names the records it was said of: those asked about,
  // as the line writes them (review, third round, 2026-10-09).
  expect(answers[0]?.split_read_records).toEqual(["42-44"]);

  // Read as a range, as the text writes it: answered as any line, with a note.
  editor = await answer(page, 2);
  const asWritten = editor.getByRole("group", {
    name: "Запис «42 – 44» — це:",
  });
  await asWritten.getByLabel("Діапазон розмірів 42–44").check();
  await expect(editor.getByLabel(/Як у рядку/)).toHaveCount(0);
  await editor.getByLabel("Відомо інакше").check();
  await pickModel(editor, parka);
  await size(editor, "42");
  await editor.getByLabel("Кількість").fill("1");
  await editor
    .getByLabel("Звідки це відомо")
    .fill("діапазон 42–44: на полиці одна 42");
  await save(page, editor);
  await expect(card(page, 2)).toContainText("Звідки кількість: Відомо інакше");
  expect(answers).toHaveLength(2);
  expect(answers[1]).toMatchObject({ quantity_basis: "OWNER_KNOWLEDGE" });
  expect(answers[1]).not.toHaveProperty("split_read_as");
  expect(answers[1]).not.toHaveProperty("split_read_records");

  // A size created while the editor is open makes a record a possible range
  // (review, fourth round, 2026-10-09). The line read again as the phone
  // comes back to the app asks about it, «Як у рядку» waits for the answer,
  // and only the record answered is named.
  editor = await answer(page, 3);
  const asShown = editor.getByLabel(`Як у рядку: M ${early}`);
  await expect(editor.getByRole("group", { name: /^Запис/ })).toHaveCount(0);
  await asShown.check();
  await pickModel(editor, coat);
  const saveButton = saving(editor);
  await expect(saveButton).toBeEnabled();
  await sizeMade(page, early);
  await page.evaluate(() => {
    window.dispatchEvent(new Event("visibilitychange"));
  });
  const madeRange = editor.getByRole("group", {
    name: `Запис «M-${early}» — це:`,
  });
  await expect(madeRange).toBeVisible();
  await expect(editor.getByLabel(/Як у рядку/)).toHaveCount(0);
  await expect(saveButton).toBeDisabled();
  expect(answers).toHaveLength(2);
  await madeRange.getByLabel(`Розмір M — ${early} шт`).check();
  await expect(asShown).toBeChecked();
  await save(page, editor);
  await expect(card(page, 3)).toContainText(
    "Звідки кількість: Як у рядку, по розмірах",
  );
  expect(answers).toHaveLength(3);
  expect(answers[2]).toMatchObject({
    quantity_basis: "STATED_BY_SIZE",
    split_read_as: "SIZE_WITH_COUNT",
    split_read_records: [`M-${early}`],
  });

  // A size created after the editor read the line and before the answer
  // arrives: the server refuses the answer naming the record, the line is
  // read again, and the record is asked about here.
  editor = await answer(page, 4);
  await editor.getByLabel(`Як у рядку: M ${late}`).check();
  await pickModel(editor, coat);
  await sizeMade(page, late);
  await saving(editor).click();
  await expect(editor.getByRole("alert")).toHaveText(
    `Запис «M-${late}» тепер може означати й діапазон розмірів. Рядок прочитано знову: вкажіть нижче, що він означає, і збережіть відповідь ще раз.`,
  );
  const askedNow = editor.getByRole("group", {
    name: `Запис «M-${late}» — це:`,
  });
  await expect(askedNow).toBeVisible();
  await expect(saving(editor)).toBeDisabled();
  await askedNow.getByLabel(`Розмір M — ${late} шт`).check();
  await save(page, editor);
  await expect(card(page, 4)).toContainText(
    "Звідки кількість: Як у рядку, по розмірах",
  );
  expect(answers).toHaveLength(5);
  expect(answers[3]).not.toHaveProperty("split_read_records");
  expect(answers[4]).toMatchObject({
    quantity_basis: "STATED_BY_SIZE",
    split_read_as: "SIZE_WITH_COUNT",
    split_read_records: [`M-${late}`],
  });

  // A size created since may make a record answered by size a range after
  // all: the approval names the lines to answer again (owner decision,
  // 2026-10-09). The server's refusal, as it words it.
  const refusals = [
    { count: 1, line_nos: [1] },
    { count: 3, line_nos: [1, 2] },
  ];
  await page.route("**/api/v1/snapshots/*/approve?*", async (route) => {
    await route.fulfill({
      status: 409,
      json: {
        code: "SNAPSHOT_CONFLICT",
        message: "Some lines answered by size may now be read as ranges",
        details: { reason: "SPLIT_MAY_BE_RANGE", ...refusals.shift() },
      },
    });
  });
  // Refused, said under the tag (goods task list after stage 2, P0-1).
  const refused = page.locator(".opening-said");
  for (const said of [
    "Рядок 1 треба розібрати ще раз: запис у ньому тепер може бути діапазоном розмірів.",
    "Рядки 1, 2 і ще 1 треба розібрати ще раз: запис у них тепер може бути діапазоном розмірів.",
  ]) {
    await approve(page);
    await expect(refused).toHaveText(said);
  }
  await unrouted(page);
});

test("the shared warehouse's list is seen and filled from the other store, and no second list is offered for it", async ({
  page,
}) => {
  const coat = await model(page);
  const name = `Спільний зошит ${word()}`;
  await noListWaits(page, fixture.shared_opening_location_id);
  await openings(page);
  const form = await newFromFile(page, fixture.shared_opening_location_id);
  await choose(
    form,
    "спільний-1.json",
    stockFile(
      [{ text: `${coat} сірий M 1 шт`, photo: "S1.jpg", photo_line: 1 }],
      { source: name },
    ),
  );
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(page.getByRole("heading", { name })).toBeVisible();
  await expect(page.getByText("Веде магазин «Основний»")).toHaveCount(0);

  // The other store sees it, through itself.
  const asked: string[] = [];
  page.on("request", (request) => {
    if (/\/api\/v1\/snapshots\/[^/?]+/.test(request.url()))
      asked.push(request.url());
  });
  await changeStore(page);
  await openStore(page, "Другий SECOND");
  await section(page, "Початкові залишки");
  const listed = page.getByRole("article", { name: `Список ${name}` });
  await expect(listed).toContainText("Веде магазин «Основний»");
  await listed.getByRole("button", { name: "Відкрити" }).click();
  await expect(page.getByRole("heading", { name })).toBeVisible();
  await expect(page.getByText("Веде магазин «Основний»")).toBeVisible();

  await listWay(page, "Додати файл");
  await choose(
    page.getByRole("form", { name: "Додати файл" }),
    "спільний-2.json",
    stockFile([
      { text: `${coat} сірий L 2 шт`, photo: "S2.jpg", photo_line: 1 },
    ]),
  );
  await page.getByRole("button", { name: "Додати до списку" }).click();
  await listWay(page, "Файли списку · 2");
  await expect(page.getByRole("article", { name: "Файл 2" })).toContainText(
    "Рядки 2–2 · розібрано 0 з 1",
  );
  await page.getByRole("button", { name: `Назад до «${name}»` }).click();
  await showLines(page, "Усі");
  const editor = await answer(page, 2);
  await expect(editor.getByLabel("Як у списку: 2 шт.")).toBeChecked();
  await pickModel(editor, coat);
  await size(editor, "L");
  await save(page, editor);
  await expect(card(page, 2)).toContainText("Розібрано");
  // Every call on the list named the store it was made through.
  expect(asked.length).toBeGreaterThan(0);
  for (const url of asked)
    expect(new URL(url).searchParams.get("store_id")).toBe(
      fixture.second_store_id,
    );

  // No second list for the warehouse: its list is named, and opened.
  await page
    .getByRole("button", { name: "Назад до «Початкові залишки»" })
    .click();
  await newList(page);
  const another = page.getByRole("form", { name: "Новий список" });
  await chip(page, "Спільний новий склад");
  // A warning's plate said after an answer, led by its line (audit
  // 2026-11-15, goods P2-1; frame P2-8).
  const waits = another.locator(".warning-plate");
  await expect(waits).toHaveAttribute("role", "status");
  await expect(waits.locator(".notice-lead")).toHaveText(
    `На складі «Спільний новий склад» уже чекає список «${name}» (веде магазин «Основний»).`,
  );
  await expect(waits).toContainText(
    "Другий список для нього не створюють — додайте файл до наявного.",
  );
  await expectWarningPlate(waits);
  await expect(
    another.getByRole("button", { name: "Зберегти список" }),
  ).toHaveCount(0);
  await another.getByRole("button", { name: "Відкрити список" }).click();
  await expect(page.getByRole("heading", { name })).toBeVisible();
});

/** Put a store in a state through the API, whatever state a run left it in. */
async function settle(
  page: Page,
  store: string,
  state: "ACTIVE" | "BLOCKED",
): Promise<void> {
  const headers = {
    Authorization: `Bearer ${await token(page, fixture.network_owner_telegram_user_id)}`,
  };
  const stores = (await (
    await page.request.get("/api/v1/stores", { headers })
  ).json()) as { id: string; state: string }[];
  if (stores.find((s) => s.id === store)?.state === state) return;
  const changed = await page.request.post(`/api/v1/stores/${store}/state`, {
    headers,
    data: { command_id: randomUUID(), state, reason: "підготовка тесту" },
  });
  expect(changed.status()).toBe(200);
}

test("a new list's draft is its person's: another who may start lists in the store, on the same phone, opens an empty form and the first finds theirs again; what an older app kept by the store alone is opened by nobody", async ({
  page,
}) => {
  const south = fixture.network_south_store_id;
  const manager = fixture.network_south_manager_telegram_user_id;
  const owner = fixture.network_owner_telegram_user_id;
  const launch = (telegramUserId: string): string =>
    `/#${new URLSearchParams({ tgWebAppData: initData(telegramUserId) }).toString()}`;
  /** Signed in afresh on this phone, «Новий список» of «Південний» open. */
  const newListAs = async (telegramUserId: string): Promise<Locator> => {
    await page.goto("about:blank");
    await page.goto(launch(telegramUserId));
    await openStore(page, "Південний SOUTH");
    await section(page, "Початкові залишки");
    await newList(page);
    const form = page.getByRole("form", { name: "Новий список" });
    await aboutList(form);
    return form;
  };
  const lines = (form: Locator): Locator =>
    form.getByLabel("Рядки списку — кожен товар з нового рядка, як написано");
  const source = (form: Locator): Locator =>
    form.getByLabel("Звідки список (необов’язково)");
  const kept = (key: string): Promise<string | null> =>
    page.evaluate((name) => window.localStorage.getItem(name), key);

  // Someone's typing, kept by an older app by the store alone.
  const older = `birka:stock-list-draft:${south}`;
  await page.goto(launch(manager));
  await page.evaluate(
    ([name, value]) => {
      window.localStorage.setItem(name, value);
    },
    [
      older,
      JSON.stringify({
        command_id: randomUUID(),
        location_id: "",
        source: "Зошит, що лишився",
        captured: "",
        text: "Сукня синя 3 шт",
        unsettled: false,
      }),
    ] as const,
  );

  // «Ніна» manages «Південний»: nothing of it is hers, and it is gone.
  const hers = await newListAs(manager);
  await expect(source(hers)).toHaveValue("");
  await expect(lines(hers)).toHaveValue("");
  expect(await kept(older)).toBeNull();
  const notebook = `Зошит Ніни ${word()}`;
  await source(hers).fill(notebook);
  await lines(hers).fill("Пальто сіре 2 шт");
  const herKey = await draftKey(page, south, manager);
  await expect.poll(() => kept(herKey)).toContain(notebook);

  // The network's owner on the same phone: a form of their own, empty.
  const theirs = await newListAs(owner);
  await expect(source(theirs)).toHaveValue("");
  await expect(lines(theirs)).toHaveValue("");
  await source(theirs).fill("Зошит власника");
  await expect
    .poll(async () => kept(await draftKey(page, south, owner)))
    .toContain("Зошит власника");
  expect(await kept(herKey)).toContain(notebook);

  // «Ніна» again: hers as she left it, nothing of the owner's.
  const again = await newListAs(manager);
  await expect(source(again)).toHaveValue(notebook);
  await expect(lines(again)).toHaveValue("Пальто сіре 2 шт");
});

test("a shared list whose own store stopped trading is only rejected, from the other store, and its warehouse takes a new list there", async ({
  page,
}) => {
  const north = fixture.network_north_store_id;
  const south = fixture.network_south_store_id;
  const between = fixture.network_north_south_location_id;
  const headers = {
    Authorization: `Bearer ${await token(page, fixture.network_owner_telegram_user_id)}`,
  };
  const name = `Північний зошит ${word()}`;
  // What an earlier run left waiting is rejected, through the store that
  // trades, whatever state the store that started it is in.
  const waiting = await page.request.get(
    `/api/v1/snapshots?store_id=${south}&location_id=${between}&status=IN_REVIEW&limit=100`,
    { headers },
  );
  for (const list of (
    (await waiting.json()) as { items: { snapshot_id: string }[] }
  ).items) {
    const rejected = await page.request.post(
      `/api/v1/snapshots/${list.snapshot_id}/reject?store_id=${south}`,
      { headers, data: { reason: "лишився від іншого прогону" } },
    );
    expect(rejected.ok()).toBe(true);
  }
  await settle(page, north, "ACTIVE");
  try {
    // «Північний» starts the warehouse's list, then the owner blocks it.
    const started = await page.request.post("/api/v1/snapshots", {
      headers,
      data: {
        command_id: randomUUID(),
        store_id: north,
        location_id: between,
        source_document_ref: name,
        lines: ["Пальто сіре 2 шт"],
      },
    });
    expect(started.status()).toBe(201);
    await settle(page, north, "BLOCKED");

    // «Ніна» manages «Південний»: no second list, and the one waiting named.
    const asked: string[] = [];
    page.on("request", (request) => {
      if (/\/api\/v1\/snapshots\/[^/?]+/.test(request.url()))
        asked.push(request.url());
    });
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_south_manager_telegram_user_id) }).toString()}`,
    );
    await openStore(page, "Південний SOUTH");
    await section(page, "Початкові залишки");
    await newList(page);
    const form = page.getByRole("form", { name: "Новий список" });
    await chip(page, "Склад півночі й півдня");
    const waits = form.locator(".warning-plate");
    await expect(waits.locator(".notice-lead")).toHaveText(
      `На складі «Склад півночі й півдня» чекає список «${name}» магазину «Північний», який не працює.`,
    );
    await expect(waits).toContainText(
      "Відкрийте й відхиліть його — тоді можна почати новий список і додати до нього файли.",
    );
    await expectWarningPlate(waits);
    await expect(
      form.getByRole("button", { name: "Зберегти список" }),
    ).toHaveCount(0);
    await form.getByRole("button", { name: "Відкрити список" }).click();
    await expect(page.getByRole("heading", { name })).toBeVisible();
    await expect(
      page.getByText(
        "Магазин «Північний», що почав цей список, не працює: список можна лише відхилити, а файли додати до нового списку.",
      ),
    ).toBeVisible();
    // The store's state, not a warning: «Накладні»'s grey plate and its «і»
    // (audit 2026-11-15, goods P2-1).
    const state = page.locator(".banner-blocked", {
      hasText: "Магазин «Північний», що почав цей список, не працює",
    });
    await expect(state).toHaveAttribute("role", "status");
    await expect(state.locator(".banner-glyph .icon")).toHaveCount(1);
    await expect(state).not.toHaveClass(/\bwarning-plate\b/);
    // Nothing else is done to it: no approval, no file, no answer.
    await showLines(page, "Усі");
    await expect(card(page, 1)).toBeVisible();
    await expect(
      page.getByRole("button", { name: /^Затвердити · / }),
    ).toHaveCount(0);
    await expect(
      card(page, 1).getByRole("button", { name: "Розібрати", exact: true }),
    ).toHaveCount(0);
    // ⋯ offers its rejection alone: typed in one go, it has no files to
    // tell apart, and nothing is added to it (goods task list after stage
    // 2, P0-1).
    await page.getByRole("button", { name: "Дії зі списком" }).click();
    const ways = page.getByRole("dialog", { name });
    await expect(ways.getByRole("button")).toHaveText(["Відхилити список"]);
    await page.keyboard.press("Escape");
    await expect(ways).toHaveCount(0);

    // A manager rejects it, and the warehouse is released.
    await rejectList(page, "Північний не працює, файли — до нового списку");
    await expect(
      page.getByText(
        "Відхилено: Північний не працює, файли — до нового списку. Залишків цей список не змінив.",
      ),
    ).toBeVisible();
    expect(asked.length).toBeGreaterThan(0);
    for (const url of asked)
      expect(new URL(url).searchParams.get("store_id")).toBe(south);

    // Its warehouse takes a new list, started from «Південний».
    await page
      .getByRole("button", { name: "Назад до «Початкові залишки»" })
      .click();
    await newList(page);
    const fresh = page.getByRole("form", { name: "Новий список" });
    await chip(page, "Склад півночі й півдня");
    await warehouseChecked(fresh);
    await fresh
      .getByRole("group", { name: "Як внести список" })
      .getByRole("button", { name: "Завантажити файл" })
      .click();
    await choose(
      fresh,
      "заново.json",
      stockFile([{ text: "Пальто сіре 2 шт", photo: "N1.jpg", photo_line: 1 }]),
    );
    await expect(fresh.getByLabel("Що у файлі")).toBeVisible();
    await aboutList(fresh);
    await fresh
      .getByLabel("Звідки список (необов’язково)")
      .fill(`${name}, заново`);
    await fresh.getByRole("button", { name: "Зберегти список" }).click();
    await expect(
      page.getByRole("heading", { name: `${name}, заново` }),
    ).toBeVisible();
    await expect(page.getByText("Веде магазин «Північний»")).toHaveCount(0);
    await expect(
      page.getByRole("button", { name: /^Затвердити · / }),
    ).toHaveCount(0);
    // What may be done is ⋯'s: adding, the files, the rejection. Approving
    // is not theirs, and they are not asked to (review, 2026-10-09); the
    // tag says what the waiting holds, and nothing of what to do about it
    // (goods task list after stage 2, P0-1).
    await expect(page.locator(".opening-hold")).toHaveText(
      /не продають і не виправляють\.$/,
    );
    await expect(page.getByText(/Відхилити його можете й ви/)).toHaveCount(0);
    await expect(page.getByText(/право/)).toHaveCount(0);
    await expect(page.getByText(/Затвердіть або відхиліть його/)).toHaveCount(
      0,
    );
    await page.getByRole("button", { name: "Дії зі списком" }).click();
    const own = page.getByRole("dialog", { name: `${name}, заново` });
    await expect(own.getByRole("button")).toHaveText([
      "Додати файл",
      "Додати рядки вручну",
      "Файли списку · 1",
      "Відхилити список",
    ]);
    // Its one file is the last: a manager is told to reject the list
    // instead, and the way to is there.
    // Its taps once it has risen (a tap carried over is not one).
    await expect(own).toHaveAttribute("data-ready", "");
    await own.getByRole("button", { name: "Файли списку · 1" }).click();
    await expect(page.getByRole("article", { name: "Файл 1" })).toContainText(
      LAST,
    );
    await page
      .getByRole("button", { name: `Назад до «${name}, заново»` })
      .click();
    // A character that reorders a reason is shown as a mark, and so is a
    // line separator and a selector after a letter; an emoji's own
    // selector and joiner are not (review, 2026-10-09).
    await rejectList(
      page,
      `Не той файл ${RLO}12 ${HEART} ${FAMILY} ${KEYCAP_ONE}${LINE_SEPARATOR}M${VS16}`,
    );
    await expect(
      page.getByText(
        `Відхилено: Не той файл ⟦U+202E⟧12 ${HEART} ${FAMILY} ${KEYCAP_ONE}⟦U+2028⟧M⟦U+FE0F⟧. Залишків цей список не змінив.`,
      ),
    ).toBeVisible();
  } finally {
    await settle(page, north, "ACTIVE");
  }
});

/** Holds each matching request until released, or gives it no answer. */
function hold(
  page: Page,
  pattern: string,
): {
  held: () => number;
  mode: (next: "hold" | "abort" | "pass") => void;
  release: () => Promise<void>;
  ready: Promise<void>;
} {
  let count = 0;
  let current: "hold" | "abort" | "pass" = "hold";
  const waiting: Route[] = [];
  let free: () => void = () => undefined;
  const freed = new Promise<void>((resolve) => {
    free = resolve;
  });
  const ready = page.route(pattern, async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    if (current === "pass") return route.continue();
    if (current === "abort") return route.abort("connectionreset");
    count += 1;
    waiting.push(route);
    await freed;
    // The phone gave up on it long ago: nothing listens any more.
    await route.abort("failed").catch(() => undefined);
  });
  return {
    held: () => count,
    mode: (next) => {
      current = next;
    },
    release: async () => {
      free();
      await page.unroute(pattern);
    },
    ready,
  };
}

test("a slow answer is no outage: a file and an approval wait 60 s, say so, and the server is not marked gone; no answer at all still marks it", async ({
  page,
}) => {
  const coat = await model(page);
  await noListWaits(page, fixture.file_slow_location_id);
  const commands: string[] = [];
  page.on("request", (request) => {
    if (request.method() === "POST" && request.url().endsWith("/snapshots"))
      commands.push(
        (request.postDataJSON() as { command_id: string }).command_id,
      );
  });
  // Every read of the warehouse's waiting lists, and those not yet answered.
  let asked = 0;
  let reading = 0;
  const warehouseRead = (url: string): boolean =>
    url.includes("/api/v1/snapshots?") &&
    url.includes(`location_id=${fixture.file_slow_location_id}`);
  page.on("request", (request) => {
    if (!warehouseRead(request.url())) return;
    asked += 1;
    reading += 1;
  });
  const settled = (request: Request): void => {
    if (warehouseRead(request.url())) reading -= 1;
  };
  page.on("requestfinished", settled);
  page.on("requestfailed", settled);
  await page.clock.install();
  const create = hold(page, "**/api/v1/snapshots");
  await create.ready;
  try {
    await openings(page);
    const form = await newFromFile(page, fixture.file_slow_location_id);
    await choose(
      form,
      "повільний.json",
      stockFile(
        [{ text: `${coat} сірий M 1 шт`, photo: "Z.jpg", photo_line: 1 }],
        { source: "Повільний зошит" },
      ),
    );
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect.poll(() => create.held()).toBe(1);

    // Past the 20 s any other call waits, it still waits.
    await page.clock.fastForward("00:21");
    await page.waitForTimeout(300);
    await expect(form.getByRole("alert")).toHaveCount(0);
    expect(await down(page)).toBe(false);
    // Its own 60 s run out: said, and not an outage.
    await page.clock.fastForward("00:40");
    await expect(form.getByRole("alert")).toHaveText(SLOW);
    expect(await down(page)).toBe(false);

    // Another file picked meanwhile is the same command: whatever the
    // server made of the first, it makes no second list of this one. The
    // warehouse is read again on the way.
    const before = asked;
    await choose(
      form,
      "повільний-інший.json",
      stockFile(
        [{ text: `${coat} сірий M 1 шт`, photo: "Z0.jpg", photo_line: 1 }],
        { source: "Повільний зошит" },
      ),
    );
    await expect(form.getByLabel("Що у файлі")).toContainText(
      "Файл «повільний-інший.json»",
    );
    await expect.poll(() => asked).toBeGreaterThan(before);
    await expect.poll(() => reading).toBe(0);

    // No answer at all is still no answer.
    create.mode("abort");
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect(form.getByRole("alert")).toHaveText(
      "Невідомо, чи збережено список. Натисніть ще раз — той самий список не збережеться двічі.",
    );
    expect(await down(page)).toBe(true);

    // Sent again, the same list is made once.
    create.mode("pass");
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect(
      page.getByRole("heading", { name: "Повільний зошит" }),
    ).toBeVisible();
    expect(await down(page)).toBe(false);
    expect(commands).toHaveLength(3);
    expect(new Set(commands).size).toBe(1);
  } finally {
    await create.release();
  }

  const add = hold(page, "**/api/v1/snapshots/*/parts?*");
  await add.ready;
  try {
    await listWay(page, "Додати файл");
    const adding = page.getByRole("form", { name: "Додати файл" });
    await choose(
      adding,
      "повільний-2.json",
      stockFile([{ text: "Куртка 2 шт", photo: "Z2.jpg", photo_line: 1 }]),
    );
    await adding.getByRole("button", { name: "Додати до списку" }).click();
    await expect.poll(() => add.held()).toBe(1);
    await page.clock.fastForward("00:21");
    await page.waitForTimeout(300);
    await expect(adding.getByRole("alert")).toHaveCount(0);
    await page.clock.fastForward("00:40");
    await expect(adding.getByRole("alert")).toHaveText(SLOW);
    expect(await down(page)).toBe(false);
    await page
      .getByRole("button", { name: "Назад до «Повільний зошит»" })
      .click();
  } finally {
    await add.release();
  }

  await showLines(page, "Усі");
  const editor = await answer(page, 1);
  await expect(editor.getByLabel("Як у списку: 1 шт.")).toBeChecked();
  await pickModel(editor, coat);
  await size(editor, "M");
  await save(page, editor);
  await expect(card(page, 1)).toContainText("Розібрано");

  const held = hold(page, "**/api/v1/snapshots/*/approve?*");
  await held.ready;
  try {
    // Said under the tag (goods task list after stage 2, P0-1).
    const said = page.locator(".opening-said");
    await approve(page);
    await expect.poll(() => held.held()).toBe(1);
    await page.clock.fastForward("00:21");
    await page.waitForTimeout(300);
    await expect(said).toHaveCount(0);
    await page.clock.fastForward("00:40");
    await expect(said).toHaveText(SLOW);
    expect(await down(page)).toBe(false);
  } finally {
    await held.release();
  }
});

test("answers lost on their way back: a file removed since comes back as a new one, and lines changed before they are sent again go as new; lines removed since, the same text sent again, come back as new ones too (audit 2026-11-25, goods Н1)", async ({
  page,
}) => {
  const coat = await model(page);
  // A name of this run's own: the lists of runs before stay in the overview.
  const source = `Зошит загублених відповідей ${word()}`;
  await noListWaits(page, fixture.file_lost_location_id);
  // The server records the next `lose` additions, and their answers are
  // lost — after the next `spare` answered.
  const posted: string[] = [];
  let lose = 0;
  let spare = 0;
  await page.route("**/api/v1/snapshots/*/parts?*", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    posted.push(
      (route.request().postDataJSON() as { command_id: string }).command_id,
    );
    if (spare > 0) {
      spare -= 1;
      return route.continue();
    }
    if (lose === 0) return route.continue();
    lose -= 1;
    await route.fetch();
    await alone(route);
    await route.abort("failed");
  });
  await openings(page);
  const form = await newFromFile(page, fixture.file_lost_location_id);
  await choose(
    form,
    "перший.json",
    stockFile(
      [
        { text: `${coat} сірий M 2 шт`, photo: "L1.jpg", photo_line: 1 },
        // The split read is not the line's: «3+2» is no count of 3.
        {
          text: `${coat} сірий M-3+2`,
          photo: "L1.jpg",
          photo_line: 2,
          model: coat,
          size_counts: [{ size: "M", count: 3 }],
        },
      ],
      { source },
    ),
  );
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(page.getByRole("heading", { name: source })).toBeVisible();

  // A split the line does not show as the parser read it is offered no tap.
  await showLines(page, "Усі");
  const editor = await answer(page, 2);
  await expect(editor).toContainText(
    "Парсер прочитав кількість по розмірах, але рядок показує її не так або не лише її — одним натиском її не підтвердити. Вкажіть, звідки відома кількість.",
  );
  await expect(editor.getByLabel(/Як у рядку/)).toHaveCount(0);
  await page.getByRole("button", { name: "Назад до списку" }).click();

  // A file added, its answer lost: the person leaves it at that.
  const second = stockFile([
    { text: `${coat} сірий L 1 шт`, photo: "L2.jpg", photo_line: 1 },
  ]);
  lose = 1;
  await listWay(page, "Додати файл");
  let adding = page.getByRole("form", { name: "Додати файл" });
  await choose(adding, "другий.json", second);
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding.getByRole("alert")).toHaveText(
    "Невідомо, чи додано файл. Натисніть ще раз — той самий файл не додасться двічі.",
  );
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();

  // Read again, the list has it; it is removed as a mistake.
  await page
    .getByRole("button", { name: "Назад до «Початкові залишки»" })
    .click();
  await page
    .getByRole("article", { name: `Список ${source}` })
    .getByRole("button", { name: "Відкрити" })
    .click();
  await listWay(page, "Файли списку · 2");
  const two = page.getByRole("article", { name: "Файл 2" });
  await expect(two).toContainText("2. «другий.json»");
  await removePart(page, two, "Прибрати файл");
  await expect(two).toContainText(/Прибрано: Оля, /);
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();

  // On a kind its line is not under, «Розібрані».
  const modes = page.getByRole("group", { name: "Які рядки" });
  const pressed = modes.getByRole("button", { pressed: true });
  await modes.getByRole("button", { name: /^Розібрані/ }).click();
  await expect(pressed).toHaveText(/^Розібрані \d+$/);

  // Added again: the command kept for it names the removed file, so it is
  // sent once more as a new one, and a new file joins — the list where its
  // line waits, by the answer of the send that added it (audit 2026-11-28,
  // goods P2-1).
  await listWay(page, "Додати файл");
  adding = page.getByRole("form", { name: "Додати файл" });
  await choose(adding, "другий.json", second);
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding).toHaveCount(0);
  await expect(pressed).toHaveText(/^Потребують уваги \d+$/);
  await expect(card(page, 4)).toBeVisible();
  await listWay(page, "Файли списку · 2");
  await expect(page.getByRole("article", { name: "Файл 3" })).toContainText(
    "Рядки 4–4 · розібрано 0 з 1",
  );
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  expect(posted).toHaveLength(3);
  expect(posted[1]).toBe(posted[0]);
  expect(posted[2]).not.toBe(posted[0]);

  // Lines typed by hand, their answer lost; changed, then sent again.
  lose = 1;
  await listWay(page, "Додати рядки вручну");
  const typing = page.getByRole("form", { name: "Додати рядки вручну" });
  const text = typing.getByLabel(/Рядки — кожен товар/);
  await text.fill(`${coat} сірий M 1 шт`);
  await typing.getByRole("button", { name: "Додати рядки" }).click();
  await expect(typing.getByRole("alert")).toHaveText(
    "Невідомо, чи додано рядки. Натисніть ще раз — ті самі рядки не додадуться двічі.",
  );
  const changed = `${coat} сірий M 1 шт\n${coat} сірий L 3 шт`;
  await text.fill(changed);
  await typing.getByRole("button", { name: "Додати рядки" }).click();
  // What went first was added; the text is kept, and goes as new.
  await expect(typing.getByRole("alert")).toHaveText(
    "Рядки, надіслані перед цим, уже додано, а ці відрізняються від них. Натисніть «Додати рядки» ще раз — ці буде додано як нові, окремо від тих.",
  );
  await expect(text).toHaveValue(changed);
  await typing.getByRole("button", { name: "Додати рядки" }).click();
  await expect(typing).toHaveCount(0);
  await listWay(page, "Файли списку · 4");
  await expect(page.getByRole("article", { name: "Файл 4" })).toContainText(
    "4. Рядки, внесені вручну",
  );
  const typed = page.getByRole("article", { name: "Файл 5" });
  await expect(typed).toContainText("Рядки 6–7 · розібрано 0 з 2");
  // Typed lines are removed as typed lines, never called a file (review,
  // 2026-10-09).
  await expect(
    typed.getByRole("button", { name: "Прибрати файл" }),
  ).toHaveCount(0);
  await typed.getByRole("button", { name: "Прибрати рядки" }).click();
  const asking = page.getByRole("dialog", { name: "Прибрати рядки?" });
  await expect(asking.locator(".opening-asked")).toHaveText(
    "Прибрати рядки, внесені вручну? Ці рядки (2) не увійдуть до затвердження, а відповіді на них (0) зникнуть; їх буде видно як прибрані. Інші файли лишаться.",
  );
  await page.keyboard.press("Escape");
  await expect(asking).toHaveCount(0);
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  expect(posted).toHaveLength(6);
  expect(posted[4]).toBe(posted[3]);
  expect(posted[5]).not.toBe(posted[3]);

  // The same text twice in the list is said, with its count, on the
  // line's screen.
  await showLines(page, "Усі");
  const twice = await answer(page, 6);
  await expect(twice).toContainText(
    "Такий самий рядок у списку — 2 рази: це може бути по рядку на кожну одиницю, або помилка переписування.",
  );
  await page.getByRole("button", { name: "Назад до списку" }).click();

  // Lines typed by hand, their answer lost; removed in «Файли списку»
  // meanwhile; the same text sent again: its kept command names the removed
  // lines, so they go once more as new ones and join, said once — never
  // the screen closed on lines the list no longer has (audit 2026-11-25,
  // goods Н1).
  lose = 1;
  await listWay(page, "Додати рядки вручну");
  const retyping = page.getByRole("form", { name: "Додати рядки вручну" });
  const lost = `${coat} сірий S 2 шт`;
  await retyping.getByLabel(/Рядки — кожен товар/).fill(lost);
  await retyping.getByRole("button", { name: "Додати рядки" }).click();
  await expect(retyping.getByRole("alert")).toHaveText(
    "Невідомо, чи додано рядки. Натисніть ще раз — ті самі рядки не додадуться двічі.",
  );
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  // Read again, the list has them; they are removed.
  await page
    .getByRole("button", { name: "Назад до «Початкові залишки»" })
    .click();
  await page
    .getByRole("article", { name: `Список ${source}` })
    .getByRole("button", { name: "Відкрити" })
    .click();
  await listWay(page, "Файли списку · 5");
  const six = page.getByRole("article", { name: "Файл 6" });
  await expect(six).toContainText("6. Рядки, внесені вручну");
  await removePart(page, six, "Прибрати рядки");
  await expect(six).toContainText(/Прибрано: Оля, /);
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  await listWay(page, "Додати рядки вручну");
  // The text kept, as its command is. Sent again, the kept command answered
  // with the removed lines, the new one's answer lost too: the text and the
  // new command kept — pressed again, added once, never twice.
  await expect(retyping.getByLabel(/Рядки — кожен товар/)).toHaveValue(lost);
  spare = 1;
  lose = 1;
  await retyping.getByRole("button", { name: "Додати рядки" }).click();
  await expect(retyping.getByRole("alert")).toHaveText(
    "Невідомо, чи додано рядки. Натисніть ще раз — ті самі рядки не додадуться двічі.",
  );
  await expect(retyping.getByLabel(/Рядки — кожен товар/)).toHaveValue(lost);
  // Kept on the phone, not only on the screen: left and opened again, the
  // press repeats the new command (review).
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  await listWay(page, "Додати рядки вручну");
  await expect(retyping.getByLabel(/Рядки — кожен товар/)).toHaveValue(lost);
  await retyping.getByRole("button", { name: "Додати рядки" }).click();
  await expect(retyping).toHaveCount(0);
  await expect(
    page.getByRole("status").filter({ hasText: /^Рядки додано: 1\.$/ }),
  ).toBeVisible();
  expect(posted).toHaveLength(10);
  expect(posted[7]).toBe(posted[6]);
  expect(posted[8]).not.toBe(posted[6]);
  expect(posted[9]).toBe(posted[8]);
  await listWay(page, "Файли списку · 5");
  const seven = page.getByRole("article", { name: "Файл 7" });
  await expect(seven).toContainText("7. Рядки, внесені вручну");
  await expect(seven).toContainText("розібрано 0 з 1");
  await expect(seven).not.toContainText("Прибрано");
  // Sent again with nothing left to send: the draft is gone, a new one
  // empty.
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  await listWay(page, "Додати рядки вручну");
  await expect(retyping.getByLabel(/Рядки — кожен товар/)).toHaveValue("");
});

test("lines added, typed into while the list is read again, keep nothing on the phone: the next form empty, the answered command never sent again; lines changed while their answer is awaited keep the change, the answer lost, the lines removed since: the refusal says they were added, never that the list has them, and the next press adds them as new (review of audit 2026-11-25, goods Н1)", async ({
  page,
}) => {
  const coat = await model(page);
  // A name of this run's own: the lists of runs before stay in the overview.
  const source = `Зошит набраних рядків ${word()}`;
  await noListWaits(page, fixture.file_lost_location_id);
  // The server records the next `lose` additions, and their answers are
  // lost — once `stall` lets them go.
  const posted: string[] = [];
  let lose = 0;
  let stall = Promise.resolve();
  await page.route("**/api/v1/snapshots/*/parts?*", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    posted.push(
      (route.request().postDataJSON() as { command_id: string }).command_id,
    );
    if (lose === 0) return route.continue();
    lose -= 1;
    await route.fetch();
    await stall;
    await route.abort("failed");
  });
  // While `holding`, the list's reads wait until let go.
  let holding = false;
  let held = 0;
  let letGo: () => void = () => undefined;
  let gate = Promise.resolve();
  await page.route(
    (url) => url.pathname.startsWith("/api/v1/snapshots"),
    async (route) => {
      if (route.request().method() !== "GET" || !holding)
        return route.fallback();
      held += 1;
      await gate;
      await route.fallback();
    },
  );
  await openings(page);
  const form = await newFromFile(page, fixture.file_lost_location_id);
  await choose(
    form,
    "перший.json",
    stockFile(
      [{ text: `${coat} сірий M 2 шт`, photo: "L1.jpg", photo_line: 1 }],
      { source },
    ),
  );
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(page.getByRole("heading", { name: source })).toBeVisible();

  // Lines added; the list read again after them is held, and meanwhile a
  // letter typed and taken back — the text as it was sent.
  await listWay(page, "Додати рядки вручну");
  const typing = page.getByRole("form", { name: "Додати рядки вручну" });
  const text = typing.getByLabel(/Рядки — кожен товар/);
  const first = `${coat} сірий M 1 шт`;
  await text.fill(first);
  gate = new Promise<void>((resolve) => {
    letGo = resolve;
  });
  holding = true;
  await typing.getByRole("button", { name: "Додати рядки" }).click();
  await expect.poll(() => held).toBeGreaterThan(0);
  await text.press("End");
  await text.pressSequentially("x");
  await text.press("Backspace");
  await expect(text).toHaveValue(first);
  holding = false;
  letGo();
  await expect(typing).toHaveCount(0);
  await expect(
    page.getByRole("status").filter({ hasText: /^Рядки додано: 1\.$/ }),
  ).toBeVisible();
  // Nothing kept under the command answered: the next form is empty, and
  // what is typed there goes under a new command — never «Рядки додано»
  // again for the lines added before.
  await listWay(page, "Додати рядки вручну");
  await expect(text).toHaveValue("");

  // Lines typed and sent; changed while their answer is awaited — kept on
  // the phone with the command, as the answer may be lost; and it is.
  const lost = `${coat} сірий L 2 шт`;
  await text.fill(lost);
  lose = 1;
  let letLose: () => void = () => undefined;
  stall = new Promise<void>((resolve) => {
    letLose = resolve;
  });
  await typing.getByRole("button", { name: "Додати рядки" }).click();
  await expect.poll(() => posted.length).toBe(2);
  const changed = `${lost}\n${coat} сірий M 3 шт`;
  await text.press("End");
  await text.pressSequentially(`\n${coat} сірий M 3 шт`);
  await expect(text).toHaveValue(changed);
  letLose();
  await expect(typing.getByRole("alert")).toHaveText(
    "Невідомо, чи додано рядки. Натисніть ще раз — ті самі рядки не додадуться двічі.",
  );
  expect(posted).toHaveLength(2);
  expect(posted[1]).not.toBe(posted[0]);
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  // Read again, the list has the lines sent; they are removed.
  await page
    .getByRole("button", { name: "Назад до «Початкові залишки»" })
    .click();
  await page
    .getByRole("article", { name: `Список ${source}` })
    .getByRole("button", { name: "Відкрити" })
    .click();
  await listWay(page, "Файли списку · 3");
  const three = page.getByRole("article", { name: "Файл 3" });
  await expect(three).toContainText("3. Рядки, внесені вручну");
  await expect(three).toContainText("Рядки 3–3 · розібрано 0 з 1");
  await removePart(page, three, "Прибрати рядки");
  await expect(three).toContainText(/Прибрано: Оля, /);
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  // The text changed while the answer was awaited, kept on the phone;
  // sent again under the kept command.
  await listWay(page, "Додати рядки вручну");
  await expect(text).toHaveValue(changed);
  await typing.getByRole("button", { name: "Додати рядки" }).click();
  // The lines sent first are removed: the words say they were added, never
  // that the list has them.
  await expect(typing.getByRole("alert")).toHaveText(
    "Рядки, надіслані перед цим, уже додано, а ці відрізняються від них. Натисніть «Додати рядки» ще раз — ці буде додано як нові, окремо від тих.",
  );
  await expect(text).toHaveValue(changed);
  await typing.getByRole("button", { name: "Додати рядки" }).click();
  await expect(typing).toHaveCount(0);
  await expect(
    page.getByRole("status").filter({ hasText: /^Рядки додано: 2\.$/ }),
  ).toBeVisible();
  expect(posted).toHaveLength(4);
  expect(posted[2]).toBe(posted[1]);
  expect(posted[3]).not.toBe(posted[1]);
  await listWay(page, "Файли списку · 3");
  const four = page.getByRole("article", { name: "Файл 4" });
  await expect(four).toContainText("4. Рядки, внесені вручну");
  await expect(four).toContainText("Рядки 4–5 · розібрано 0 з 2");
  await expect(four).not.toContainText("Прибрано");
});

test("«Звідки» changed alone after a lost answer: what the command sent before with these lines is asked again — the lines in the list are never offered as new, the form empty, the words say how to change it; that ask lost, nothing is dropped; the lines removed since go as new with the «Звідки» typed now; a send that never reached the server, or was refused for what it sent, is never taken for what was recorded (review of audit 2026-11-25, goods Н1)", async ({
  page,
}) => {
  const coat = await model(page);
  // A name of this run's own: the lists of runs before stay in the overview.
  const source = `Зошит змінених приміток ${word()}`;
  await noListWaits(page, fixture.file_lost_location_id);
  // After `spare` additions answered, the next `lose` are lost: recorded by
  // the server first, unless `early` — lost on their way to it. Lines from
  // `refused` are refused for what they say, as the server refuses what it
  // cannot take, before it looks for the command.
  const posted: string[] = [];
  let lose = 0;
  let spare = 0;
  let early = false;
  const refused = "Зошит без сторінок";
  await page.route("**/api/v1/snapshots/*/parts?*", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    const sent = route.request().postDataJSON() as {
      command_id: string;
      source: string | null;
    };
    posted.push(sent.command_id);
    if (sent.source === refused)
      return route.fulfill({
        status: 422,
        json: {
          code: "VALIDATION_ERROR",
          message: "Request failed validation",
          details: {},
        },
      });
    if (lose === 0) return route.continue();
    if (spare > 0) {
      spare -= 1;
      return route.continue();
    }
    lose -= 1;
    if (!early) await route.fetch();
    await alone(route);
    await route.abort("failed");
  });
  await openings(page);
  const form = await newFromFile(page, fixture.file_lost_location_id);
  await choose(
    form,
    "перший.json",
    stockFile(
      [{ text: `${coat} сірий M 2 шт`, photo: "L1.jpg", photo_line: 1 }],
      { source },
    ),
  );
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(page.getByRole("heading", { name: source })).toBeVisible();
  const typing = page.getByRole("form", { name: "Додати рядки вручну" });
  const text = typing.getByLabel(/Рядки — кожен товар/);
  const from = typing.getByLabel(/Звідки ці рядки/);
  const press = (): Promise<void> =>
    typing.getByRole("button", { name: "Додати рядки" }).click();
  const back = (): Promise<void> =>
    page.getByRole("button", { name: `Назад до «${source}»` }).click();
  const unknown =
    "Невідомо, чи додано рядки. Натисніть ще раз — ті самі рядки не додадуться двічі.";
  const notesAlone =
    "Ці рядки вже додано — вдруге їх не додають. «Звідки ці рядки» і «Коли перелічено» лишилися такими, як їх надіслали першого разу. Щоб змінити «Звідки» чи «Коли», приберіть ці рядки у «Файлах списку» й додайте їх знову.";

  // Lines typed, their answer lost; the form left and opened again — what
  // was sent kept on the phone with its command; «Звідки» changed alone and
  // sent again: a conflict, and what was sent before asked again — that
  // answer lost too, nothing is dropped: not known, all kept. Pressed again:
  // the server holds them in the list — never offered as new (they would be
  // added twice), the form empty, and empty opened again.
  await listWay(page, "Додати рядки вручну");
  const once = `${coat} сірий M 4 шт`;
  await text.fill(once);
  lose = 1;
  await press();
  await expect(typing.getByRole("alert")).toHaveText(unknown);
  await back();
  await listWay(page, "Додати рядки вручну");
  await expect(text).toHaveValue(once);
  await from.fill("Зошит 3, сторінка 2");
  lose = 1;
  spare = 1;
  await press();
  await expect(typing.getByRole("alert")).toHaveText(unknown);
  await expect(text).toHaveValue(once);
  await expect(from).toHaveValue("Зошит 3, сторінка 2");
  await press();
  await expect(typing.getByRole("alert")).toHaveText(notesAlone);
  await expect(text).toHaveValue("");
  await expect(from).toHaveValue("");
  expect(posted).toHaveLength(5);
  for (const at of [1, 2, 3, 4]) expect(posted[at]).toBe(posted[0]);
  await back();
  await listWay(page, "Додати рядки вручну");
  await expect(text).toHaveValue("");
  await back();
  await listWay(page, "Файли списку · 2");
  const two = page.getByRole("article", { name: "Файл 2" });
  await expect(two).toContainText("Рядки 2–2 · розібрано 0 з 1");
  await expect(two).not.toContainText("Звідки");
  await expect(page.getByRole("article", { name: "Файл 3" })).toHaveCount(0);
  await back();

  // Lines typed, their answer lost; removed in «Файли списку» meanwhile;
  // «Звідки» changed alone and sent again: the server holds them removed,
  // so they go as new — once, with the «Звідки» typed now.
  await listWay(page, "Додати рядки вручну");
  const removedSince = `${coat} сірий L 2 шт`;
  await text.fill(removedSince);
  lose = 1;
  await press();
  await expect(typing.getByRole("alert")).toHaveText(unknown);
  await back();
  await page
    .getByRole("button", { name: "Назад до «Початкові залишки»" })
    .click();
  // The lists' answer takes the lost server's banner away, and the page
  // moves up by it: a tap in that instant falls beside (CI, 2026-12-23).
  await expect(page.getByText("Сервер не відповідає.")).toHaveCount(0);
  await page
    .getByRole("article", { name: `Список ${source}` })
    .getByRole("button", { name: "Відкрити" })
    .click();
  await listWay(page, "Файли списку · 3");
  const three = page.getByRole("article", { name: "Файл 3" });
  await expect(three).toContainText("Рядки 3–3 · розібрано 0 з 1");
  await removePart(page, three, "Прибрати рядки");
  await expect(three).toContainText(/Прибрано: Оля, /);
  await back();
  await listWay(page, "Додати рядки вручну");
  await expect(text).toHaveValue(removedSince);
  await from.fill("Зошит 3, сторінка 3");
  await press();
  await expect(typing).toHaveCount(0);
  await expect(
    page.getByRole("status").filter({ hasText: /^Рядки додано: 1\.$/ }),
  ).toBeVisible();
  expect(posted).toHaveLength(9);
  expect(posted[6]).toBe(posted[5]);
  expect(posted[7]).toBe(posted[5]);
  expect(posted[8]).not.toBe(posted[5]);
  await listWay(page, "Файли списку · 3");
  const four = page.getByRole("article", { name: "Файл 4" });
  await expect(four).toContainText("Рядки 4–4 · розібрано 0 з 1");
  await expect(four).toContainText("Звідки: Зошит 3, сторінка 3");
  await expect(four).not.toContainText("Прибрано");
  await back();

  // Lines refused for what they say — never what the command records, nor
  // asked again; the same lines with another «Звідки» lost on their way to
  // the server — nothing recorded; the lines changed and sent, recorded,
  // the answer lost; «Звідки» changed alone: told apart by what the server
  // recorded — never by what was refused, nor by what never reached it.
  await listWay(page, "Додати рядки вручну");
  const recorded = `${coat} сірий L 6 шт`;
  await text.fill(recorded);
  await from.fill(refused);
  await press();
  await expect(typing.getByRole("alert")).toContainText("Рядки не додано");
  await text.fill(`${coat} сірий L 5 шт`);
  await from.fill("Зошит 5");
  lose = 1;
  early = true;
  await press();
  await expect(typing.getByRole("alert")).toHaveText(unknown);
  early = false;
  await text.fill(recorded);
  lose = 1;
  await press();
  await expect(typing.getByRole("alert")).toHaveText(unknown);
  await from.fill("Зошит 6");
  await press();
  await expect(typing.getByRole("alert")).toHaveText(notesAlone);
  await expect(text).toHaveValue("");
  expect(posted).toHaveLength(14);
  for (const at of [10, 11, 12, 13]) expect(posted[at]).toBe(posted[9]);
  await back();
  await listWay(page, "Файли списку · 4");
  const five = page.getByRole("article", { name: "Файл 5" });
  await expect(five).toContainText("Рядки 5–5 · розібрано 0 з 1");
  await expect(five).toContainText("Звідки: Зошит 5");
  await expect(page.getByRole("article", { name: "Файл 6" })).toHaveCount(0);
});

test("lines added go where they wait: the list comes back on the kind the write's answer names, every file's lines, read before the form closes — never «Тут рядків немає.» under the toast, nor «Завантажуємо рядки…»; a form left, refused or unanswered leaves the kind and the file shown as they were (audit 2026-11-28, goods P2-1)", async ({
  page,
}) => {
  const coat = await model(page);
  const source = `Зошит на виду ${word()}`;
  const parts = "**/api/v1/snapshots/*/parts?**";
  await noListWaits(page, fixture.file_lost_location_id);
  // While `slow`, the lines of a kind that waits, every file's, are read
  // late: never read before the form closes, the list would wait for them.
  let slow = false;
  await page.route("**/api/v1/snapshots/*/lines?**", async (route) => {
    const url = new URL(route.request().url());
    const status = url.searchParams.get("status");
    if (
      slow &&
      (status === "NEEDS_REVIEW" || status === "PENDING") &&
      !url.searchParams.has("part_id")
    )
      await new Promise((resolve) => setTimeout(resolve, 800));
    await route.fallback();
  });
  await openings(page);
  const form = await newFromFile(page, fixture.file_lost_location_id);
  await choose(
    form,
    "перший.json",
    stockFile(
      [{ text: `${coat} сірий M 2 шт`, photo: "V1.jpg", photo_line: 1 }],
      { source },
    ),
  );
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(page.getByRole("heading", { name: source })).toBeVisible();

  const pressed = page
    .getByRole("group", { name: "Які рядки" })
    .getByRole("button", { pressed: true });
  const empty = page.getByText("Тут рядків немає.", { exact: true });
  const whose = page.locator(".opening-file-line p");
  const back = page.getByRole("button", { name: `Назад до «${source}»` });
  // «Завантажуємо рядки…» drawn at any moment since `unseen`.
  await page.evaluate(() => {
    const host = window as unknown as { flashed: boolean };
    host.flashed = false;
    new MutationObserver((records) => {
      for (const record of records)
        for (const node of record.addedNodes)
          if (node.textContent?.includes("Завантажуємо рядки…"))
            host.flashed = true;
    }).observe(document.body, { childList: true, subtree: true });
  });
  const unseen = (): Promise<void> =>
    page.evaluate(() => {
      (window as unknown as { flashed: boolean }).flashed = false;
    });
  const flashed = (): Promise<boolean> =>
    page.evaluate(() => (window as unknown as { flashed: boolean }).flashed);
  interface Added {
    first_line_no: number;
    progress: { needs_review: number; pending: number };
  }
  /** The next part the server adds, as its answer says it. */
  const answer = async (): Promise<Added> => {
    const response = await page.waitForResponse(
      (each) =>
        each.request().method() === "POST" &&
        /\/snapshots\/[^/]+\/parts$/.test(new URL(each.url()).pathname) &&
        each.ok(),
    );
    return ((await response.json()) as { part: Added }).part;
  };
  /** The kind its lines wait under: any of them needing attention, that. */
  const kindOf = (part: Added): RegExp =>
    part.progress.needs_review > 0 ? /^Потребують уваги \d+$/ : /^Чекають \d+$/;

  // One file's lines shown; «Додати файл» left unsent — as they were.
  await listWay(page, "Файли списку · 1");
  await page
    .getByRole("article", { name: "Файл 1" })
    .getByRole("button", { name: "Показати рядки" })
    .click();
  await expect(whose).toHaveText("Рядки файлу «1. перший.json»");
  await listWay(page, "Додати файл");
  const adding = page.getByRole("form", { name: "Додати файл" });
  await expect(adding).toBeVisible();
  await back.click();
  await expect(whose).toHaveText("Рядки файлу «1. перший.json»");

  // A file added: one line with the parser's note, one it reads whole —
  // one needs attention, one waits; the list on «Потребують уваги», every
  // file's lines, the first of the file in view.
  await listWay(page, "Додати файл");
  await choose(
    adding,
    "другий.json",
    stockFile([
      {
        text: "M 3 шт",
        photo: "V2.jpg",
        photo_line: 1,
        note: "Почерк нерозбірливий",
      },
      { text: "L 2 шт", photo: "V2.jpg", photo_line: 2 },
    ]),
  );
  await unseen();
  slow = true;
  const file = answer();
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  const second = await file;
  expect(second.progress.needs_review).toBeGreaterThan(0);
  expect(second.progress.pending).toBeGreaterThan(0);
  await expect(adding).toHaveCount(0);
  slow = false;
  await expect(
    page.getByRole("status").filter({ hasText: /^Файл додано: рядків 2\.$/ }),
  ).toBeVisible();
  await expect(whose).toHaveCount(0);
  await expect(pressed).toHaveText(/^Потребують уваги \d+$/);
  await expect(card(page, second.first_line_no)).toBeVisible();
  await expect(empty).toHaveCount(0);
  expect(await flashed()).toBe(false);

  // On a kind nothing is under: «Розібрані 0», said empty. Lines typed,
  // refused, lost on their way, a gateway's 503 — back, as they were.
  await page
    .getByRole("group", { name: "Які рядки" })
    .getByRole("button", { name: /^Розібрані/ })
    .click();
  await expect(pressed).toHaveText("Розібрані 0");
  await expect(empty).toBeVisible();
  await listWay(page, "Додати рядки вручну");
  const typing = page.getByRole("form", { name: "Додати рядки вручну" });
  const text = typing.getByLabel(/Рядки — кожен товар/);
  // Read whole by the parser: it waits.
  const typed = "L 1 шт";
  await text.fill(typed);
  await refuseOnce(page, parts, 422);
  await typing.getByRole("button", { name: "Додати рядки" }).click();
  await expect(
    typing.getByText("Рядки не додано. Перевірте їх.", { exact: true }),
  ).toBeVisible();
  await back.click();
  await expect(pressed).toHaveText("Розібрані 0");
  await expect(empty).toBeVisible();
  for (const how of ["network", 503] as const) {
    await listWay(page, "Додати рядки вручну");
    await expect(text).toHaveValue(typed);
    const lost = await loseOnce(page, parts, how);
    await typing.getByRole("button", { name: "Додати рядки" }).click();
    await lost();
    await expect(
      typing
        .getByText(/^(Невідомо, чи додано рядки|Сервер не відповідає)/)
        .first(),
    ).toBeVisible();
    await back.click();
    await expect(pressed).toHaveText("Розібрані 0");
    await expect(empty).toBeVisible();
  }

  // Added: the kind its answer names, the line in view, no «Тут рядків
  // немає.» under «Рядки додано».
  await listWay(page, "Додати рядки вручну");
  await expect(text).toHaveValue(typed);
  await unseen();
  slow = true;
  const lines = answer();
  await typing.getByRole("button", { name: "Додати рядки" }).click();
  const third = await lines;
  await expect(typing).toHaveCount(0);
  slow = false;
  await expect(
    page.getByRole("status").filter({ hasText: /^Рядки додано: 1\.$/ }),
  ).toBeVisible();
  expect(third.progress).toMatchObject({ needs_review: 0, pending: 1 });
  await expect(pressed).toHaveText(kindOf(third));
  await expect(card(page, third.first_line_no)).toBeVisible();
  await expect(empty).toHaveCount(0);
  expect(await flashed()).toBe(false);
});

/** Whether the page fits the phone's width: nothing scrolls it sideways. */
async function fitsWidth(page: Page): Promise<boolean> {
  return page.evaluate(
    () =>
      document.documentElement.scrollWidth <=
      document.documentElement.clientWidth,
  );
}

test("inside Telegram a file added is felt and said as the list's other records are: a kept command naming a file removed since, one success and one toast for its two sends; no answer — the network lost, a gateway's 503 — nothing; refused, an error; added, one success and «Файл додано: рядків 1.» on the list (audit 2026-11-25, goods P1-1)", async ({
  page,
}) => {
  const felt = await haptics(page);
  const coat = await model(page);
  const source = `Зошит у Telegram ${word()}`;
  const parts = "**/api/v1/snapshots/*/parts?**";
  const posted: string[] = [];
  page.on("request", (request) => {
    if (
      request.method() === "POST" &&
      /\/snapshots\/[^/]+\/parts$/.test(new URL(request.url()).pathname)
    )
      posted.push(request.url());
  });
  await noListWaits(page, fixture.file_lost_location_id);
  await openings(page);
  const form = await newFromFile(page, fixture.file_lost_location_id);
  await choose(
    form,
    "перший.json",
    stockFile(
      [{ text: `${coat} сірий M 2 шт`, photo: "T1.jpg", photo_line: 1 }],
      {
        source,
      },
    ),
  );
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(page.getByRole("heading", { name: source })).toBeVisible();
  // A file added, its answer lost after the server added it; removed since.
  const second = stockFile([
    { text: `${coat} сірий L 1 шт`, photo: "T2.jpg", photo_line: 1 },
  ]);
  await listWay(page, "Додати файл");
  let adding = page.getByRole("form", { name: "Додати файл" });
  await choose(adding, "другий.json", second);
  const lostAdded = await loseOnce(page, parts, "network", true);
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await lostAdded();
  await expect(adding.getByRole("alert")).toHaveText(
    "Невідомо, чи додано файл. Натисніть ще раз — той самий файл не додасться двічі.",
  );
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  const reopen = async (): Promise<void> => {
    await page
      .getByRole("button", { name: "Назад до «Початкові залишки»" })
      .click();
    await page
      .getByRole("article", { name: `Список ${source}` })
      .getByRole("button", { name: "Відкрити" })
      .click();
    await expect(page.getByRole("heading", { name: source })).toBeVisible();
  };
  await reopen();
  await listWay(page, "Файли списку · 2");
  const two = page.getByRole("article", { name: "Файл 2" });
  await removePart(page, two, "Прибрати файл");
  await expect(two).toContainText(/Прибрано: Оля, /);

  // Inside a Telegram that buzzes, the list opened again.
  await page.goto("about:blank");
  await page.goto(
    `/#${new URLSearchParams({ tgWebAppData: initData(), tgWebAppVersion: "8.0" }).toString()}`,
  );
  await openStore(page, "Основний MAIN");
  await section(page, "Початкові залишки");
  await page
    .getByRole("article", { name: `Список ${source}` })
    .getByRole("button", { name: "Відкрити" })
    .click();
  await expect(page.getByRole("heading", { name: source })).toBeVisible();
  const main = async (): Promise<unknown> =>
    (
      await page.evaluate(() =>
        (window as unknown as { told: [string, unknown][] }).told
          .filter(([name]) => name === "web_app_setup_main_button")
          .map(([, data]) => data),
      )
    ).at(-1) ?? null;
  // «Додати до списку» is its MainButton: pressed once it may be.
  const press = async (): Promise<void> => {
    await expect.poll(main).toMatchObject({
      text: "Додати до списку",
      is_visible: true,
      is_active: true,
    });
    await page.evaluate(() => {
      window.dispatchEvent(
        new MessageEvent("message", {
          data: JSON.stringify({ eventType: "main_button_pressed" }),
          source: window.parent,
        }),
      );
    });
  };
  const start = (await felt()).length;
  const since = async (): Promise<unknown[]> =>
    (await felt())
      .slice(start)
      .filter((each) => (each as { type: string }).type === "notification");
  const error = { type: "notification", notification_type: "error" };
  const success = { type: "notification", notification_type: "success" };
  const toast = page.getByRole("status").filter({ hasText: /^Файл додано:/ });

  // The same file again: its kept command names the removed file, so it
  // goes once more as new — two sends, one success, one toast.
  await listWay(page, "Додати файл");
  adding = page.getByRole("form", { name: "Додати файл" });
  await choose(adding, "другий.json", second);
  const sent = posted.length;
  await press();
  await expect(adding).toHaveCount(0);
  expect(posted.length).toBe(sent + 2);
  await expect(toast).toHaveText("Файл додано: рядків 1.");
  await expect.poll(since).toEqual([success]);

  // The list's toast is the list's: gone with it, never back with «←».
  await listWay(page, "Додати файл");
  await expect(toast).toHaveCount(0);
  await page.getByRole("button", { name: `Назад до «${source}»` }).click();
  await expect(page.getByRole("heading", { name: source })).toBeVisible();
  // Read at once: a toast come back would go by itself within a retry's
  // wait (review).
  expect(await toast.count()).toBe(0);

  // Another file: no answer, nothing; refused, an error.
  await listWay(page, "Додати файл");
  adding = page.getByRole("form", { name: "Додати файл" });
  const third = stockFile([
    { text: `${coat} сірий S 1 шт`, photo: "T3.jpg", photo_line: 1 },
  ]);
  await choose(adding, "третій.json", third);
  for (const how of ["network", 503] as const) {
    const lost = await loseOnce(page, parts, how);
    await press();
    await lost();
    await expect(
      page
        .getByText(/^(Невідомо, чи додано файл|Сервер не відповідає)/)
        .first(),
    ).toBeVisible();
  }
  expect(await since()).toEqual([success]);
  await refuseOnce(page, parts, 422);
  await press();
  await expect.poll(since).toEqual([success, error]);
  await expect(
    adding.getByText("Файл не додано. Перевірте його.", { exact: true }),
  ).toBeVisible();
  // Added: one success, said on the list.
  await choose(adding, "третій.json", third);
  await press();
  await expect(adding).toHaveCount(0);
  await expect(toast).toHaveText("Файл додано: рядків 1.");
  await expect.poll(since).toEqual([success, error, success]);
  await page.waitForTimeout(500);
  expect(await since()).toEqual([success, error, success]);
});

test("a file whose lines repeat another file's photo and line says so at once: «Файл додано: рядків 1, повторів 1.» in two lines at 360, its «Файли списку» showing the file's own warning, where it is removed (audit 2026-11-25, goods P1-1, Д5)", async ({
  page,
}) => {
  const coat = await model(page);
  const source = `Зошит з повтором ${word()}`;
  await noListWaits(page, fixture.file_lost_location_id);
  await openings(page);
  const form = await newFromFile(page, fixture.file_lost_location_id);
  const line = {
    text: `${coat} сірий M 2 шт`,
    photo: "IMG_0001.jpg",
    photo_line: 1,
  };
  await choose(form, "перший.json", stockFile([line], { source }));
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(page.getByRole("heading", { name: source })).toBeVisible();
  await listWay(page, "Додати файл");
  const adding = page.getByRole("form", { name: "Додати файл" });
  // The same photo and its line, read otherwise: a file in its own right,
  // repeating the first.
  await choose(
    adding,
    "повтор.json",
    stockFile([{ ...line, text: `${coat} сірий L 1 шт` }]),
  );
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding).toHaveCount(0);
  const toast = page.getByRole("status").filter({ hasText: /^Файл додано:/ });
  await expect(toast.locator(".toast-text")).toHaveText(
    "Файл додано: рядків 1, повторів 1.",
  );
  // Held while the cursor is in it: measured, it is still there to tap
  // (review).
  await toast.getByRole("button", { name: "Файли списку" }).focus();
  // At 360, light and dark: within the screen, two lines at most.
  const size360 = page.viewportSize();
  await page.setViewportSize({ width: 360, height: 640 });
  for (const scheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: scheme });
    const box = await toast.boundingBox();
    expect(box).not.toBeNull();
    expect((box?.x ?? -1) >= 0).toBe(true);
    expect((box?.x ?? 0) + (box?.width ?? 0)).toBeLessThanOrEqual(360);
    // The words' line boxes, as the inline text lays them out.
    const lines = await toast.locator(".toast-text").evaluate((text) => {
      const range = document.createRange();
      range.selectNodeContents(text);
      return new Set(
        [...range.getClientRects()].map((rect) => Math.round(rect.top)),
      ).size;
    });
    expect(lines).toBeGreaterThan(0);
    expect(lines).toBeLessThanOrEqual(2);
    expect(await fitsWidth(page)).toBe(true);
    await page.screenshot({
      path: `test-results/openings-file-repeat-toast-360-${scheme}.png`,
    });
  }
  await page.emulateMedia({ colorScheme: "light" });
  if (size360) await page.setViewportSize(size360);
  // A tap carried from the press is let go for a moment.
  await page.waitForTimeout(800);
  await toast.getByRole("button", { name: "Файли списку" }).click();
  const two = page.getByRole("article", { name: "Файл 2" });
  await expect(two).toContainText(
    "Рядків цього файлу, що вже є в інших файлах списку (те саме фото й рядок): 1. Якщо файл додано помилково, приберіть його.",
  );
  await removePart(page, two, "Прибрати файл");
  await expect(two).toContainText(/Прибрано: Оля, /);
});

test("on a narrow phone a file's long name breaks, never pushes the page sideways; an answer the list has no room for says so", async ({
  page,
}) => {
  await page.setViewportSize({ width: 375, height: 812 });
  const coat = await model(page);
  await noListWaits(page, fixture.file_narrow_location_id);
  // A camera's name, one word of sixty characters.
  const long = `${"IMG_20261008_123456_".repeat(3).slice(0, 55)}.json`;
  const other = `${"SCAN_20261009_654321_".repeat(3).slice(0, 55)}.json`;
  expect(long).toHaveLength(60);
  await openings(page);
  const form = await newFromFile(page, fixture.file_narrow_location_id);
  await choose(form, long, Buffer.from("не JSON"));
  await expect(form.getByRole("alert")).toContainText(
    `Файл «${long}» не прийнято:`,
  );
  expect(await fitsWidth(page)).toBe(true);
  // Its date, one word of forty wide characters, fills the list's (review,
  // 2026-10-09).
  const date = `30.09.2026_${"Ш".repeat(29)}`;
  expect(date).toHaveLength(40);
  await choose(
    form,
    long,
    stockFile([{ text: `${coat} сірий M 1 шт`, photo: long, photo_line: 1 }], {
      source: "Вузький зошит",
      counted_on: date,
    }),
  );
  await expect(form.getByLabel("Що у файлі")).toContainText(`Файл «${long}»`);
  expect(await fitsWidth(page)).toBe(true);
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(
    page.getByRole("heading", { name: "Вузький зошит" }),
  ).toBeVisible();
  await expect(page.getByText(`перелічено ${date}`)).toBeVisible();
  expect(await fitsWidth(page)).toBe(true);
  const back = page.getByRole("button", { name: "Назад до «Вузький зошит»" });
  await listWay(page, "Файли списку · 1");
  await expect(page.getByRole("article", { name: "Файл 1" })).toContainText(
    long,
  );
  expect(await fitsWidth(page)).toBe(true);
  await back.click();

  // A second file, and the question before one is removed, name it whole.
  await listWay(page, "Додати файл");
  const adding = page.getByRole("form", { name: "Додати файл" });
  await choose(
    adding,
    other,
    stockFile([{ text: `${coat} сірий L 1 шт`, photo: other, photo_line: 1 }]),
  );
  expect(await fitsWidth(page)).toBe(true);
  // A list with no room for another part says what a part is: a file or
  // lines typed by hand, removed ones counted (review, fourth round,
  // 2026-10-09). The server's refusal, as it words it.
  await page.route(
    "**/api/v1/snapshots/*/parts?*",
    async (route) => {
      await route.fulfill({
        status: 409,
        json: {
          code: "SNAPSHOT_CONFLICT",
          message: "This stock list has no room for this part",
          details: {
            reason: "LIST_FULL",
            what: "parts",
            limit: 1000,
            now: 1000,
            adding: 1,
          },
        },
      });
    },
    { times: 1 },
  );
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding.getByRole("alert")).toHaveText(
    "Список повний: не більше 1 000 частин — файлів і рядків, внесених вручну, — разом із прибраними.",
  );
  await unrouted(page);
  await adding.getByRole("button", { name: "Додати до списку" }).click();
  await expect(adding).toHaveCount(0);
  await listWay(page, "Файли списку · 2");
  const two = page.getByRole("article", { name: "Файл 2" });
  await two.getByRole("button", { name: "Прибрати файл" }).click();
  const asking = page.getByRole("dialog", { name: "Прибрати файл?" });
  await expect(asking.locator(".opening-asked")).toContainText(
    `Прибрати файл «${other}»?`,
  );
  expect(await fitsWidth(page)).toBe(true);
  await page.keyboard.press("Escape");
  await expect(asking).toHaveCount(0);
  await back.click();

  // The line's editor names the file and the photo.
  await showLines(page, "Усі");
  const editor = await answer(page, 1);
  await expect(editor).toContainText(`Файл: «${long}»`);
  await expect(editor).toContainText(`Фото: ${long}, рядок 1`);
  expect(await fitsWidth(page)).toBe(true);

  // The list has no room for another answer, or its store may no longer
  // receive goods there: each said as the server says it.
  const refusals = [
    {
      status: 422,
      json: {
        code: "VALIDATION_ERROR",
        message: "A stock list takes at most 5000 allocations in all",
        details: {
          reason: "LIST_FULL",
          what: "allocations",
          limit: 5000,
          now: 5000,
          adding: 1,
        },
      },
    },
    {
      status: 409,
      json: {
        code: "SNAPSHOT_CONFLICT",
        message: "The store that started this list can no longer receive",
        details: {
          reason: "LIST_STORE_CANNOT_RECEIVE",
          store_id: fixture.store_id,
          location_id: fixture.file_narrow_location_id,
        },
      },
    },
  ];
  await page.route("**/api/v1/snapshots/*/lines/*", async (route) => {
    if (route.request().method() !== "PUT") return route.continue();
    await route.fulfill(refusals.shift() ?? { status: 500 });
  });
  await expect(editor.getByLabel("Як у списку: 1 шт.")).toBeChecked();
  await pickModel(editor, coat);
  await size(editor, "M");
  const saveButton = saving(editor);
  await saveButton.click();
  await expect(editor.getByRole("alert")).toHaveText(
    "У списку вже 5 000 відповідей — більше він не вміщує, тож цю відповідь не збережено. Рядок із кількома розмірами бере відповідь на кожен розмір. Звільнити місце можна, прибравши файл.",
  );
  await saveButton.click();
  await expect(editor.getByRole("alert")).toHaveText(
    "Магазин «Основний», що почав цей список, більше не може приймати товар на цей склад: список можна лише відхилити.",
  );
  await unrouted(page);
  await page.getByRole("button", { name: "Назад до списку" }).click();

  // A reason given as one long word, a link, breaks too (review,
  // 2026-10-09).
  const link = `https://example.com/${"zoshyt_2_storinky_1-4_".repeat(4)}`;
  await rejectList(page, link);
  await expect(page.getByText(`Відхилено: ${link}.`)).toBeVisible();
  expect(await fitsWidth(page)).toBe(true);
});

test("a list saved while the screen's first read of the lists is still on its way is opened: that read, which knows nothing of it, is let go and the lists read again", async ({
  page,
}) => {
  const coat = await model(page);
  await noListWaits(page, fixture.file_narrow_location_id);
  // The screen's first read of every list, read before the list is saved
  // and answered only once it is — as «Сьогодні»'s reads at entry can
  // keep it (CI, 2026-10-31). «Сьогодні» reads the same, first: only the
  // screen's is held.
  let saved = (): void => undefined;
  const save = new Promise<void>((resolve) => {
    saved = resolve;
  });
  let armed = false;
  let first = true;
  await page.route(
    (url) =>
      url.pathname === "/api/v1/snapshots" &&
      url.searchParams.get("limit") === "100" &&
      !url.searchParams.has("location_id") &&
      !url.searchParams.has("status"),
    async (route) => {
      if (!armed || !first) {
        await route.fallback();
        return;
      }
      first = false;
      const response = await route.fetch();
      await save;
      await route.fulfill({ response }).catch(() => undefined);
    },
  );
  page.on("response", (response) => {
    if (
      response.request().method() === "POST" &&
      new URL(response.url()).pathname === "/api/v1/snapshots" &&
      response.status() === 201
    )
      saved();
  });
  await page.goto(
    `/#${new URLSearchParams({ tgWebAppData: initData() }).toString()}`,
  );
  await openStore(page, "Основний MAIN");
  armed = true;
  await section(page, "Початкові залишки");
  // The lists' tags in grey while read; the words to a reader alone
  // (goods task list after stage 2, P2-2).
  await expect(
    page.getByRole("status").filter({ hasText: "Завантажуємо списки…" }),
  ).toHaveClass(/visually-hidden/);
  const form = await newFromFile(
    page,
    fixture.file_narrow_location_id,
    true,
  );
  await choose(
    form,
    "поперед-списків.json",
    stockFile(
      [{ text: `${coat} сірий M 1 шт`, photo: "P.jpg", photo_line: 1 }],
      {
        source: "Зошит поперед списків",
      },
    ),
  );
  await expect(form.getByLabel("Що у файлі")).toContainText(
    "Файл «поперед-списків.json»",
  );
  await form.getByRole("button", { name: "Зберегти список" }).click();
  await expect(
    page.getByRole("heading", { name: "Зошит поперед списків" }),
  ).toBeVisible();
  expect(first).toBe(false);
  await unrouted(page);
  await noListWaits(page, fixture.file_narrow_location_id);
});

test("an answer too slow to wait for, its list made meanwhile: another file picked keeps the command, and the list made is opened, never a second", async ({
  page,
}) => {
  const coat = await model(page);
  await noListWaits(page, fixture.file_late_location_id);
  await page.clock.install();
  // The server makes the list; its answer never reaches the phone.
  const commands: string[] = [];
  let free: () => void = () => undefined;
  const freed = new Promise<void>((resolve) => {
    free = resolve;
  });
  await page.route("**/api/v1/snapshots", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    commands.push(
      (route.request().postDataJSON() as { command_id: string }).command_id,
    );
    await route.fetch();
    await freed;
    await route.abort("failed").catch(() => undefined);
  });
  try {
    await openings(page);
    const form = await newFromFile(page, fixture.file_late_location_id);
    await choose(
      form,
      "пізній.json",
      stockFile(
        [{ text: `${coat} сірий M 1 шт`, photo: "T1.jpg", photo_line: 1 }],
        { source: "Пізній зошит" },
      ),
    );
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect.poll(() => commands.length).toBe(1);
    // The list is made before the phone stops waiting.
    await expect
      .poll(async () => {
        const lists = await page.request.get(
          `/api/v1/snapshots?store_id=${fixture.store_id}&location_id=${fixture.file_late_location_id}&status=IN_REVIEW&limit=5`,
          { headers: { Authorization: `Bearer ${await token(page)}` } },
        );
        return ((await lists.json()) as { items: unknown[] }).items.length;
      })
      .toBe(1);
    await page.clock.fastForward("01:01");
    await expect(form.getByRole("alert")).toHaveText(SLOW);

    // The warehouse read again: the list made is named, and opened.
    const made = form.getByRole("status");
    await expect(made.locator(".notice-lead")).toHaveText(
      "Список «Пізній зошит» уже збережено, хоч відповідь сервера й не дійшла вчасно.",
    );
    await expect(made).toContainText(
      "Відкрийте його — інші файли чи рядки додайте вже до нього.",
    );
    await expectWarningPlate(made);
    await expect(
      form.getByRole("button", { name: "Зберегти список" }),
    ).toHaveCount(0);
    // Another file picked keeps the command the list was made by.
    await choose(
      form,
      "пізній-2.json",
      stockFile([
        { text: `${coat} сірий L 1 шт`, photo: "T2.jpg", photo_line: 1 },
      ]),
    );
    const draft = await page.evaluate(
      (key) => window.localStorage.getItem(key),
      await draftKey(page),
    );
    expect(
      (JSON.parse(draft ?? "{}") as { command_id?: string }).command_id,
    ).toBe(commands[0]);
    await made.getByRole("button", { name: "Відкрити список" }).click();
    await expect(
      page.getByRole("heading", { name: "Пізній зошит" }),
    ).toBeVisible();
    expect(commands).toHaveLength(1);
  } finally {
    free();
    await unrouted(page);
  }
  // One list waits there, and the phone keeps no draft of it.
  const lists = await page.request.get(
    `/api/v1/snapshots?store_id=${fixture.store_id}&location_id=${fixture.file_late_location_id}&status=IN_REVIEW&limit=5`,
    { headers: { Authorization: `Bearer ${await token(page)}` } },
  );
  expect(((await lists.json()) as { items: unknown[] }).items).toHaveLength(1);
  expect(
    await page.evaluate(
      (key) => window.localStorage.getItem(key),
      await draftKey(page),
    ),
  ).toBeNull();
});

test("an answer too slow to wait for, its list made only after: no new list is offered meanwhile, and saving again opens the one list", async ({
  page,
}) => {
  const coat = await model(page);
  await noListWaits(page, fixture.file_later_location_id);
  await page.clock.install();
  // The phone's request never reaches the server; the same request does,
  // after the phone stopped waiting and read the warehouse again.
  const sent: { command_id: string }[] = [];
  let free: () => void = () => undefined;
  const freed = new Promise<void>((resolve) => {
    free = resolve;
  });
  await page.route("**/api/v1/snapshots", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    sent.push(route.request().postDataJSON() as { command_id: string });
    // The second send is refused for its form, as a server would refuse a
    // body it cannot read: an answer about this request, not the first.
    if (sent.length === 2)
      return route.fulfill({
        status: 422,
        json: {
          code: "VALIDATION_ERROR",
          message: "Request failed validation",
          details: { reason: "SOMETHING_ELSE" },
        },
      });
    if (sent.length > 1) return route.continue();
    await freed;
    await route.abort("failed").catch(() => undefined);
  });
  const listed = async (): Promise<number> => {
    const lists = await page.request.get(
      `/api/v1/snapshots?store_id=${fixture.store_id}&location_id=${fixture.file_later_location_id}&status=IN_REVIEW&limit=5`,
      { headers: { Authorization: `Bearer ${await token(page)}` } },
    );
    return ((await lists.json()) as { items: unknown[] }).items.length;
  };
  try {
    await openings(page);
    const form = await newFromFile(page, fixture.file_later_location_id);
    await choose(
      form,
      "пізніший.json",
      stockFile(
        [{ text: `${coat} сірий M 1 шт`, photo: "U1.jpg", photo_line: 1 }],
        { source: "Пізніший зошит" },
      ),
    );
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect.poll(() => sent.length).toBe(1);
    await page.clock.fastForward("01:01");
    await expect(form.getByRole("alert")).toHaveText(SLOW);
    // Read again, the warehouse holds no list yet; still the send is
    // unsettled, so no new list is offered beside it (review, 2026-10-09).
    await expect(
      form.getByRole("button", { name: "Зберегти список" }),
    ).toBeEnabled();
    await expect(
      form.getByRole("button", { name: "Почати як новий список" }),
    ).toHaveCount(0);

    // Sent again, the request is refused for its form: an answer about this
    // send, which says nothing of the first. The send stays unsettled, and
    // no new list is offered (review, third round, 2026-10-09).
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect.poll(() => sent.length).toBe(2);
    // In the list's words, never an order's; and never «не збережено»,
    // since the send before it may still have made the list (review,
    // 2026-10-24).
    await expect(form.getByRole("alert")).toHaveText(
      "Сервер не прийняв цей запит, а чи збережено список попередньою спробою — ще невідомо. Перевірте файл і натисніть ще раз — двічі список не збережеться.",
    );
    await expect(
      form.getByRole("button", { name: "Зберегти список" }),
    ).toBeEnabled();
    await expect(
      form.getByRole("button", { name: "Почати як новий список" }),
    ).toHaveCount(0);
    const kept = await page.evaluate(
      (key) => window.localStorage.getItem(key),
      await draftKey(page),
    );
    expect(
      (JSON.parse(kept ?? "{}") as { unsettled?: boolean }).unsettled,
    ).toBe(true);

    // The server takes the same request in, late.
    const late = await page.request.post("/api/v1/snapshots", {
      data: sent[0],
      headers: { Authorization: `Bearer ${await token(page)}` },
    });
    expect(late.status()).toBe(201);
    expect(await listed()).toBe(1);

    // Saved again, the same command answers with the list made.
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect(
      page.getByRole("heading", { name: "Пізніший зошит" }),
    ).toBeVisible();
    expect(sent.map((body) => body.command_id)).toEqual([
      sent[0]?.command_id,
      sent[0]?.command_id,
      sent[0]?.command_id,
    ]);
  } finally {
    free();
    await unrouted(page);
  }
  expect(await listed()).toBe(1);
  expect(
    await page.evaluate(
      (key) => window.localStorage.getItem(key),
      await draftKey(page),
    ),
  ).toBeNull();
});

test("a send refused as the same command in another form settles the draft: whatever became of the list it made, a new list is offered, and a list a lost send made, opened from the overview, ends the draft", async ({
  page,
}) => {
  const coat = await model(page);
  const location = fixture.file_later_location_id;
  // The lists' names, this run's own: the overview shows every list.
  const tag = word();
  await noListWaits(page, location);
  // The server takes each send in; while `lost` names how, its answer
  // never reaches the phone: a gateway's own 504, or none at all.
  const sent: { command_id: string }[] = [];
  let lost: "gateway" | "nothing" | null = "gateway";
  await page.route("**/api/v1/snapshots", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    sent.push(route.request().postDataJSON() as { command_id: string });
    if (lost === null) return route.continue();
    const made = await route.fetch();
    expect(made.status()).toBe(201);
    if (lost === "gateway")
      return route.fulfill({ status: 504, body: "Gateway Timeout" });
    return route.abort("failed");
  });
  const draft = async (): Promise<{
    command_id?: string;
    unsettled?: boolean;
  } | null> =>
    JSON.parse(
      (await page.evaluate(
        (key) => window.localStorage.getItem(key),
        await draftKey(page),
      )) ?? "null",
    ) as { command_id?: string; unsettled?: boolean } | null;
  const unknown =
    "Невідомо, чи збережено список. Натисніть ще раз — той самий список не збережеться двічі.";
  const newList = (form: Locator): Locator =>
    form.getByRole("button", { name: "Почати як новий список" });
  try {
    await openings(page);
    let form = await newFromFile(page, location);
    await choose(
      form,
      "загублений.json",
      stockFile(
        [{ text: `${coat} сірий M 1 шт`, photo: "V1.jpg", photo_line: 1 }],
        { source: `Загублений зошит ${tag}` },
      ),
    );
    // A gateway gave up while the server went on and made the list: the
    // outcome is unknown, so no new list is offered (review, fourth round,
    // 2026-10-09).
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect(form.getByRole("alert")).toHaveText(unknown);
    await expect(newList(form)).toHaveCount(0);
    expect((await draft())?.unsettled).toBe(true);

    // Meanwhile someone rejects the list made: the file was wrong.
    await noListWaits(page, location);
    await page
      .getByRole("button", { name: "Назад до «Початкові залишки»" })
      .click();

    // Later, a corrected file: the same command, as the draft is
    // unsettled, refused as sent before in another form. That settles it:
    // the command made a list, so no send of it makes another, and a new
    // list is offered, though no list of it waits at the warehouse.
    lost = null;
    form = await newFromFile(page, location);
    await choose(
      form,
      "виправлений.json",
      stockFile(
        [{ text: `${coat} сірий L 2 шт`, photo: "V2.jpg", photo_line: 1 }],
        { source: `Виправлений зошит ${tag}` },
      ),
    );
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect(form.getByRole("alert")).toHaveText(
      "Цей список уже збережено, але в іншому вигляді. Знайдіть його в переліку, або почніть новий.",
    );
    expect(sent.map((body) => body.command_id)).toEqual([
      sent[0]?.command_id,
      sent[0]?.command_id,
    ]);
    expect((await draft())?.unsettled).toBe(false);
    await newList(form).click();
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect(
      page.getByRole("heading", { name: `Виправлений зошит ${tag}` }),
    ).toBeVisible();
    expect(sent).toHaveLength(3);
    expect(sent[2]?.command_id).not.toBe(sent[0]?.command_id);
    expect(await draft()).toBeNull();

    // A send whose answer never came, its list then opened from the
    // overview: the list is made, and the draft is done.
    await noListWaits(page, location);
    await page
      .getByRole("button", { name: "Назад до «Початкові залишки»" })
      .click();
    lost = "nothing";
    form = await newFromFile(page, location);
    await choose(
      form,
      "без-відповіді.json",
      stockFile(
        [{ text: `${coat} сірий M 3 шт`, photo: "V3.jpg", photo_line: 1 }],
        { source: `Зошит без відповіді ${tag}` },
      ),
    );
    await form.getByRole("button", { name: "Зберегти список" }).click();
    await expect(form.getByRole("alert")).toHaveText(unknown);
    expect((await draft())?.command_id).toBe(sent[3]?.command_id);
    await page
      .getByRole("button", { name: "Назад до «Початкові залишки»" })
      .click();
    // «Назад» read the lists again: the one a lost send made among them
    // (no «Оновити» by the title, audit 2026-11-13; review).
    lost = null;
    await page
      .getByRole("article", { name: `Список Зошит без відповіді ${tag}` })
      .getByRole("button", { name: "Відкрити" })
      .click();
    await expect(
      page.getByRole("heading", { name: `Зошит без відповіді ${tag}` }),
    ).toBeVisible();
    expect(await draft()).toBeNull();
  } finally {
    await unrouted(page);
  }
});
