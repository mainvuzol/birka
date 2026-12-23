import {
  test,
  expect,
  openStore,
  menu,
  listRow,
  more,
  openModel,
  section,
  tillWays,
  expectHeldLook,
  expectPressed,
  expectWarningPlate,
  expectTextLink,
  expectSignedLink,
  expectFieldLine,
  chevronTurn,
  NEXT,
} from "./fixtures";
import type { Page } from "@playwright/test";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";

/**
 * The design system of «Усе на бірці» (the frame's task list, P0-1): its
 * colours read in both themes, its one face ships with the app, Telegram's
 * header, background and bottom bar take the app's colours before it is
 * ready, and a sum keeps its «грн» on its line. Once ready, Telegram is
 * asked once for the whole height and to keep a downward swipe from
 * closing the app (P0-4).
 */

interface Fixture {
  telegram_user_id: string;
  network_owner_telegram_user_id: string;
}

const fixture = JSON.parse(
  readFileSync(
    process.env.BIRKA_E2E_FIXTURE ?? "/tmp/birka-orders-ui-fixture.json",
    "utf8",
  ),
) as Fixture;

function initData(id = fixture.telegram_user_id): string {
  const fields = new URLSearchParams({
    auth_date: String(Math.floor(Date.now() / 1000)),
    user: `{"id":${id},"first_name":"Оля"}`,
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

/** Opened from Telegram of `version`, its theme `theme`. */
function launch(version: string, theme: Record<string, string>): string {
  const hash = new URLSearchParams({
    tgWebAppData: initData(),
    tgWebAppVersion: version,
    tgWebAppThemeParams: JSON.stringify(theme),
  });
  return `/#${hash.toString()}`;
}

const light = { bg_color: "#ffffff", text_color: "#000000" };
const dark = { bg_color: "#17212b", text_color: "#f5f5f5" };

/** Everything the app tells Telegram, in order, with what it said. */
async function hearTelegram(page: Page): Promise<void> {
  await page.addInitScript(() => {
    const host = window as unknown as {
      TelegramWebviewProxy: {
        postEvent: (event: string, data: string) => void;
      };
      told: { event: string; data: unknown }[];
    };
    host.told = [];
    host.TelegramWebviewProxy = {
      postEvent: (event, data) => {
        host.told.push({ event, data: data ? JSON.parse(data) : null });
      },
    };
  });
}

async function told(page: Page): Promise<{ event: string; data: unknown }[]> {
  return page.evaluate(
    () =>
      (window as unknown as { told: { event: string; data: unknown }[] }).told,
  );
}

const colours = [
  "web_app_set_header_color",
  "web_app_set_background_color",
  "web_app_set_bottom_bar_color",
];

/** The colour events alone, as `event colour`. */
function painted(events: { event: string; data: unknown }[]): string[] {
  return events
    .filter(({ event }) => colours.includes(event))
    .map(
      ({ event, data }) =>
        `${event} ${(data as { color: string }).color.toLowerCase()}`,
    );
}

test("Telegram's header and background take the app's paper and its bottom bar the card, before it is ready and again when the theme changes (direction §6.1; «Усе на бірці» task list, P0-1)", async ({
  page,
}) => {
  await hearTelegram(page);
  await page.goto(launch("8.0", light));
  await expect
    .poll(async () => (await told(page)).map(({ event }) => event))
    .toContain("web_app_ready");
  const events = await told(page);
  const ready = events.findIndex(({ event }) => event === "web_app_ready");
  // All three before «ready», so Telegram shows the app in them at once.
  expect(painted(events.slice(0, ready))).toEqual([
    "web_app_set_header_color #ecede7",
    "web_app_set_background_color #ecede7",
    "web_app_set_bottom_bar_color #ffffff",
  ]);
  expect(painted(events.slice(ready))).toEqual([]);
  // Telegram turned dark: its strips with the app.
  await page.evaluate((theme_params) => {
    window.dispatchEvent(
      new MessageEvent("message", {
        data: JSON.stringify({
          eventType: "theme_changed",
          eventData: { theme_params },
        }),
        source: window.parent,
      }),
    );
  }, dark);
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  expect(painted((await told(page)).slice(events.length))).toEqual([
    "web_app_set_header_color #0d0e0a",
    "web_app_set_background_color #0d0e0a",
    "web_app_set_bottom_bar_color #181a14",
  ]);
});

test("a colour written short, as the build writes white, still reaches Telegram as #rrggbb (review of P0-1)", async ({
  page,
}) => {
  await hearTelegram(page);
  await page.goto(launch("8.0", light));
  await expect
    .poll(async () => (await told(page)).map(({ event }) => event))
    .toContain("web_app_ready");
  const before = (await told(page)).length;
  await page.addStyleTag({
    content: ":root { --paper: #ABC !important; --card: #FEF !important; }",
  });
  await page.evaluate((theme_params) => {
    window.dispatchEvent(
      new MessageEvent("message", {
        data: JSON.stringify({
          eventType: "theme_changed",
          eventData: { theme_params },
        }),
        source: window.parent,
      }),
    );
  }, light);
  await expect
    .poll(async () => painted((await told(page)).slice(before)))
    .toEqual([
      "web_app_set_header_color #aabbcc",
      "web_app_set_background_color #aabbcc",
      "web_app_set_bottom_bar_color #ffeeff",
    ]);
});

for (const [version, expected] of [
  ["6.0", []],
  ["6.1", ["web_app_set_background_color #0d0e0a"]],
  [
    "6.9",
    [
      "web_app_set_header_color #0d0e0a",
      "web_app_set_background_color #0d0e0a",
    ],
  ],
  [
    "7.10",
    [
      "web_app_set_header_color #0d0e0a",
      "web_app_set_background_color #0d0e0a",
      "web_app_set_bottom_bar_color #181a14",
    ],
  ],
] as const)
  test(`a Telegram of ${version} is asked only for the colours it knows (P0-1)`, async ({
    page,
  }) => {
    await hearTelegram(page);
    await page.goto(launch(version, dark));
    await expect
      .poll(async () => (await told(page)).map(({ event }) => event))
      .toContain("web_app_ready");
    expect(painted(await told(page))).toEqual(expected);
  });

test("outside Telegram nothing is painted, nor anything told (P0-1)", async ({
  page,
}) => {
  await hearTelegram(page);
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Вхід через Telegram" }),
  ).toBeVisible();
  expect(await told(page)).toEqual([]);
});

for (const [version, swipe] of [
  ["8.0", true],
  ["6.0", false],
] as const)
  test(`once ready, a Telegram of ${version} is asked once for the whole height${swipe ? " and to keep a downward swipe from closing the app" : ", and of the swipe nothing it does not know"} (direction §6.1; «Усе на бірці» task list, P0-4)`, async ({
    page,
  }) => {
    await hearTelegram(page);
    await page.goto(launch(version, light));
    await expect
      .poll(async () => (await told(page)).map(({ event }) => event))
      .toContain("web_app_ready");
    // Whatever else is said afterwards, a store opened, nothing is asked
    // twice.
    await openStore(page, "Основний MAIN");
    await expect(
      page.getByRole("navigation", { name: "Розділи" }),
    ).toBeVisible();
    const events = await told(page);
    const ready = events.findIndex(({ event }) => event === "web_app_ready");
    const asked = events.filter(({ event }) =>
      ["web_app_expand", "web_app_setup_swipe_behavior"].includes(event),
    );
    expect(asked).toEqual([
      { event: "web_app_expand", data: null },
      ...(swipe
        ? [
            {
              event: "web_app_setup_swipe_behavior",
              data: { allow_vertical_swipe: false },
            },
          ]
        : []),
    ]);
    for (const { event } of asked)
      expect(events.findIndex((told) => told.event === event)).toBeGreaterThan(
        ready,
      );
  });

/** The WCAG contrast of two `#rrggbb` colours. */
function ratio(a: string, b: string): number {
  const luminance = (hex: string): number => {
    const [r = 0, g = 0, b = 0] = [1, 3, 5].map((at) => {
      const v = parseInt(hex.slice(at, at + 2), 16) / 255;
      return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const [x, y] = [luminance(a), luminance(b)];
  return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
}

/** Text on its ground, each at 4.5:1 at least (direction §4, «Контраст»). */
const texts = [
  ["--ink", "--paper"],
  ["--ink", "--card"],
  ["--ink", "--fold"],
  ["--pencil", "--paper"],
  ["--pencil", "--card"],
  ["--pencil", "--fold"],
  ["--on-primary", "--primary"],
  ["--on-chosen", "--chosen"],
  ["--link", "--card"],
  ["--on-inverse", "--inverse"],
  ["--inverse-pencil", "--inverse"],
  ["--paid", "--paid-bg"],
  ["--owed", "--owed-bg"],
  ["--owed", "--card"],
  ["--warning", "--warning-bg"],
  ["--transit", "--transit-bg"],
  ["--online", "--online-bg"],
  ["--offline", "--offline-bg"],
  ["--damaged", "--damaged-bg"],
  ["--danger", "--danger-bg"],
  ["--on-owed", "--owed"],
  ["--on-warning", "--warning"],
  ["--on-danger", "--danger"],
] as const;

/** A field's or a quiet button's edge, and the focus ring, at 3:1. */
const edges = [
  ["--edge", "--card"],
  ["--edge", "--paper"],
  ["--focus", "--paper"],
  ["--focus", "--card"],
] as const;

/** Each name before «Усе на бірці» and the token it now is (task list,
 * P0-1, 1): screens not yet redrawn take the new colours as they are. */
const aliases = [
  ["--bg", "--paper"],
  ["--surface", "--card"],
  ["--field", "--fold"],
  ["--text", "--ink"],
  ["--text-2", "--pencil"],
  ["--line", "--hairline"],
  ["--line-strong", "--edge"],
  ["--accent", "--primary"],
  ["--on-accent", "--on-primary"],
  ["--accent-text", "--link"],
  ["--accent-soft", "--fold"],
  ["--debt", "--owed"],
  ["--debt-bg", "--owed-bg"],
  ["--warn", "--warning"],
  ["--warn-bg", "--warning-bg"],
  ["--warn-line", "--warning"],
  ["--dark-card", "--inverse"],
  ["--on-dark-card", "--on-inverse"],
  ["--dark-card-line", "--inverse-edge"],
] as const;

/** Every token of the page as it is drawn now, by name. */
async function tokensOf(page: Page): Promise<Record<string, string>> {
  return page.evaluate(() => {
    const style = getComputedStyle(document.documentElement);
    return Object.fromEntries(
      Array.from(style)
        .filter((name) => name.startsWith("--"))
        .map((name) => [name, style.getPropertyValue(name).trim()]),
    );
  });
}

for (const scheme of ["light", "dark"] as const)
  test(`every pair of the design reads in the ${scheme} theme: text at 4.5:1, an edge at 3:1 (direction §4; P0-1)`, async ({
    page,
  }) => {
    await page.goto("/");
    await expect(
      page.getByRole("heading", { name: "Вхід через Telegram" }),
    ).toBeVisible();
    await page.evaluate((theme) => {
      document.documentElement.dataset.theme = theme;
    }, scheme);
    const tokens = await tokensOf(page);
    const colour = (name: string): string => {
      const value = tokens[name];
      if (!value || !/^#[0-9a-f]{6}$/i.test(value))
        throw new Error(`${name} is not a colour: ${String(value)}`);
      return value;
    };
    for (const [fore, back] of texts)
      expect(
        ratio(colour(fore), colour(back)),
        `${fore} on ${back}`,
      ).toBeGreaterThanOrEqual(4.5);
    for (const [fore, back] of edges)
      expect(
        ratio(colour(fore), colour(back)),
        `${fore} against ${back}`,
      ).toBeGreaterThanOrEqual(3);
    // The names before «Усе на бірці» are the new tokens of their meaning.
    for (const [old, now] of aliases)
      expect(
        await page.evaluate(
          ([a, b]: readonly string[]) => {
            const probe = document.createElement("span");
            document.body.append(probe);
            probe.style.color = `var(${a ?? ""})`;
            const first = getComputedStyle(probe).color;
            probe.style.color = `var(${b ?? ""})`;
            const second = getComputedStyle(probe).color;
            probe.remove();
            return first === second;
          },
          [old, now],
        ),
        `${old} is ${now}`,
      ).toBe(true);
  });

test("outside Telegram the device's dark is the dark Telegram gets, and Telegram's light wins over a dark device (P0-1)", async ({
  page,
}) => {
  await page.emulateMedia({ colorScheme: "dark" });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Вхід через Telegram" }),
  ).toBeVisible();
  await expect(page.locator("html")).not.toHaveAttribute("data-theme");
  const device = await tokensOf(page);
  expect([device["--paper"], device["--card"]]).toEqual(["#0d0e0a", "#181a14"]);
  await page.evaluate(() => {
    document.documentElement.dataset.theme = "dark";
  });
  expect(await tokensOf(page)).toEqual(device);
  await page.evaluate(() => {
    document.documentElement.dataset.theme = "light";
  });
  const light = await tokensOf(page);
  expect([light["--paper"], light["--card"]]).toEqual(["#ecede7", "#ffffff"]);
  await page.emulateMedia({ colorScheme: "light" });
  await page.evaluate(() => {
    delete document.documentElement.dataset.theme;
  });
  expect(await tokensOf(page)).toEqual(light);
});

test("a heading is drawn in the display face, not in what stands after it, once the face is at hand (P0-1)", async ({
  page,
}) => {
  await page.goto("/");
  const heading = page.getByRole("heading", { name: "Вхід через Telegram" });
  await expect(heading).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  // `optional` lets a very first open keep the fallback; from then on the
  // face is at hand from the first paint.
  await page.reload();
  await expect(heading).toBeVisible();
  // The heading's word in its own face, and in the faces after it alone.
  const [drawn, fallback] = await heading.evaluate((node) => {
    const style = getComputedStyle(node);
    return [
      style.fontFamily,
      // Safari writes the name without its quotes.
      style.fontFamily.replace(/^"?Fira Sans Extra Condensed"?,\s*/, ""),
    ].map((family) => {
      const probe = document.createElement("span");
      probe.textContent = node.textContent;
      Object.assign(probe.style, {
        position: "absolute",
        whiteSpace: "nowrap",
        fontFamily: family,
        fontSize: style.fontSize,
        fontWeight: style.fontWeight,
        letterSpacing: style.letterSpacing,
      });
      document.body.append(probe);
      const width = probe.getBoundingClientRect().width;
      probe.remove();
      return width;
    });
  });
  const headingWidth = await heading.evaluate((node) => {
    const range = document.createRange();
    range.selectNodeContents(node.firstChild ?? node);
    return range.getBoundingClientRect().width;
  });
  expect(drawn).not.toBeCloseTo(fallback ?? 0, 0);
  expect(headingWidth).toBeCloseTo(drawn ?? 0, 0);
});

test("the display face is one file of the app's own, never from the network, and draws the headings (direction §4, «Шрифт»; P0-1)", async ({
  page,
}) => {
  // Each once: the development server lets nothing be kept, and Safari asks
  // it again for what the page had preloaded; the built app asks once.
  const fonts = new Set<string>();
  page.on("request", (request) => {
    if (request.resourceType() === "font") fonts.add(request.url());
  });
  await page.goto("/");
  const heading = page.getByRole("heading", { name: "Вхід через Telegram" });
  await expect(heading).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  expect(fonts.size).toBe(1);
  const [font = ""] = fonts;
  expect(new URL(font).origin).toBe(new URL(page.url()).origin);
  expect(new URL(font).pathname).toMatch(
    /fira-sans-extra-condensed-800(-[\w-]+)?\.woff2$/,
  );
  expect(
    await heading.evaluate((node) => getComputedStyle(node).fontFamily),
  ).toMatch(/^"?Fira Sans Extra Condensed"?,/);
  expect(
    await page.evaluate(() =>
      document.fonts.check('800 34px "Fira Sans Extra Condensed"', "Бірка ₴"),
    ),
  ).toBe(true);
});

test("a sum keeps «грн» on its line: no-break spaces between thousands and before «грн», every kopeck kept, a true minus (P0-1)", async ({
  page,
}) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Вхід через Telegram" }),
  ).toBeVisible();
  const written = await page.evaluate(async () => {
    const { money } = (await import("/src/orders/types.ts")) as {
      money: (value: string) => string;
    };
    const { signed } = (await import("/src/cash/format.ts")) as {
      signed: (value: string) => string;
    };
    return [
      money("1850.00"),
      money("0.07"),
      money("1234567890.99"),
      money("5"),
      money("пусто"),
      signed("-150.50"),
    ];
  });
  expect(written).toEqual([
    "1\u00a0850,00\u00a0грн",
    "0,07\u00a0грн",
    "1\u00a0234\u00a0567\u00a0890,99\u00a0грн",
    "5,00\u00a0грн",
    "—",
    "\u2212150,50\u00a0грн",
  ]);
});

/** Each section of the page, as the browser draws it: its fill, outline,
 * corner and inside. */
async function sectionsDrawn(page: Page): Promise<string[][]> {
  return page.locator("main > section").evaluateAll((all) =>
    all.map((node) => {
      const style = getComputedStyle(node);
      return [
        style.backgroundColor,
        style.borderTopWidth,
        style.borderTopLeftRadius,
        style.paddingLeft,
      ];
    }),
  );
}

/** A colour of the design, as the browser writes it. */
async function token(page: Page, name: string): Promise<string> {
  return page.evaluate((each) => {
    const probe = document.createElement("span");
    document.body.append(probe);
    probe.style.color = `var(${each})`;
    const colour = getComputedStyle(probe).color;
    probe.remove();
    return colour;
  }, name);
}

for (const width of [360, 390])
  test(`at ${String(width)} px every screen is the paper, never a card: no section has a fill, an outline, a corner or an inside of its own, the screen's gutter 16; «Ще»'s and «Гроші»'s rows on a white block, outlined in the light theme alone, its labels on the paper; a plate drawn as a section keeps its own box; a model's detail too (audit after stage 2, frame P0-1)`, async ({
    page,
  }) => {
    test.setTimeout(120_000);
    await page.setViewportSize({ width, height: 844 });
    await page.goto("about:blank");
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
    );
    await openStore(page, "Центр CENTRE");
    // Each screen: its heading, how it is reached, and — where the heading
    // is another's too — its own section, waited for.
    const screens: [string, () => Promise<void>, string?][] = [
      ["Сьогодні", () => Promise.resolve()],
      [
        "Продаж",
        () =>
          menu(page)
            .getByRole("button", { name: "Продаж", exact: true })
            .click(),
      ],
      [
        "Продаж",
        () =>
          tillWays(page)
            .getByRole("button", { name: "Повернути", exact: true })
            .click(),
        "main > section.returns",
      ],
      [
        "Продаж",
        () =>
          tillWays(page)
            .getByRole("button", { name: "Внесок", exact: true })
            .click(),
        "main > section.credits",
      ],
      ["Замовлення", () => section(page, "Замовлення")],
      [
        "Гроші",
        () =>
          menu(page)
            .getByRole("button", { name: "Гроші", exact: true })
            .click(),
      ],
      ["Каса", () => section(page, "Каса")],
      ["Звіт про продажі", () => section(page, "Звіт про продажі")],
      ["Покупці", () => section(page, "Покупці")],
      ["Ще", () => more(page)],
    ];
    for (const [title, go, own] of screens) {
      await go();
      await expect(
        page.getByRole("heading", { name: title, exact: true, level: 1 }),
      ).toBeVisible();
      if (own !== undefined) await expect(page.locator(own)).toBeVisible();
      await expect
        .poll(() => sectionsDrawn(page), { message: title })
        .not.toEqual([]);
      for (const drawn of await sectionsDrawn(page))
        expect(drawn, title).toEqual(["rgba(0, 0, 0, 0)", "0px", "0px", "0px"]);
      expect(
        await page
          .locator("main")
          .evaluate((node) => [
            getComputedStyle(node).paddingLeft,
            getComputedStyle(node).paddingRight,
          ]),
        title,
      ).toEqual(["16px", "16px"]);
      await expect(page.locator("html")).toHaveJSProperty("scrollWidth", width);
    }
    // «Ще»: a group's rows on the card's white, 4 round; its label on the
    // paper, nothing white under it.
    const card = await token(page, "--card");
    const blocks = page.locator(".more-group .list-block");
    await expect(blocks.first()).toBeVisible();
    for (const block of await blocks.all())
      expect(
        await block.evaluate((node) => [
          getComputedStyle(node).backgroundColor,
          getComputedStyle(node).borderTopLeftRadius,
        ]),
      ).toEqual([card, "4px"]);
    // Its rows by §6.8 (audit after stage 2, frame P2-2).
    await listRow(
      page,
      page.locator(".more-group .more-row").first(),
      ".more-label",
    );
    await listRow(
      page,
      page
        .locator(".more-group .list-block")
        .first()
        .locator(".more-row")
        .last(),
      ".more-label",
    );
    for (const label of await page.locator(".more-group h3").all())
      expect(
        await label.evaluate((node) => {
          let at: Element | null = node;
          while (at && at !== document.documentElement) {
            const fill = getComputedStyle(at).backgroundColor;
            if (fill !== "rgba(0, 0, 0, 0)") return fill;
            at = at.parentElement;
          }
          return "paper";
        }),
      ).toBe("paper");
    // A plate drawn as a section has a box of its own, the card's gone.
    expect(
      await page.evaluate(() => {
        const plate = document.createElement("section");
        plate.className = "notice";
        plate.textContent = "Пробна плашка";
        document.querySelector("main")?.append(plate);
        const style = getComputedStyle(plate);
        const drawn = [
          style.paddingTop,
          style.paddingLeft,
          style.borderTopWidth,
          style.borderTopStyle,
          style.borderTopLeftRadius,
        ];
        plate.remove();
        return drawn;
      }),
    ).toEqual(["12px", "16px", "1px", "solid", "4px"]);
    // «Гроші»'s rows on the same block; outlined by the hairline in the
    // light theme, by nothing in the dark, where its fill parts it from the
    // paper (spec §4, «Тени» 1).
    await menu(page)
      .getByRole("button", { name: "Гроші", exact: true })
      .click();
    const rows = page.locator(".money-rows .list-block");
    await expect(rows).toBeVisible();
    expect(
      await rows.evaluate((node) => [
        getComputedStyle(node).backgroundColor,
        getComputedStyle(node).borderTopLeftRadius,
        getComputedStyle(node).borderTopColor,
      ]),
    ).toEqual([card, "4px", await token(page, "--hairline")]);
    await page.emulateMedia({ colorScheme: "dark" });
    const dark = await token(page, "--card");
    expect(dark).not.toBe(card);
    expect(dark).not.toBe(await token(page, "--paper"));
    await expect(rows).toHaveCSS("background-color", dark);
    await expect(rows).toHaveCSS("border-top-color", "rgba(0, 0, 0, 0)");
    await page.emulateMedia({ colorScheme: "light" });
    // A model's detail (S23), at the main store.
    await page.goto("about:blank");
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData() }).toString()}`,
    );
    await openStore(page, "Основний MAIN");
    await openModel(page, "Лоран", /^Лоран шоколад 70(?:\.0)? см$/);
    await expect
      .poll(() => sectionsDrawn(page), { message: "S23" })
      .not.toEqual([]);
    for (const drawn of await sectionsDrawn(page))
      expect(drawn, "S23").toEqual(["rgba(0, 0, 0, 0)", "0px", "0px", "0px"]);
    await expect(page.locator("html")).toHaveJSProperty("scrollWidth", width);
  });

/** Opened from Telegram of 8.0 as the network's owner, its theme light. */
function ownerInTelegram(): string {
  const hash = new URLSearchParams({
    tgWebAppData: initData(fixture.network_owner_telegram_user_id),
    tgWebAppVersion: "8.0",
    tgWebAppThemeParams: JSON.stringify(light),
  });
  return `/#${hash.toString()}`;
}

/** How many mains a screen shows: its own `.primary`, the MainButton's
 * place outside Telegram, and Telegram's MainButton when last told shown. */
async function mainsShown(page: Page): Promise<number> {
  // The till's three ways, the primary each, are one main together.
  const own = await page
    .locator(
      "button.primary:visible, .main-mimic:visible, .till-tray .pay-ways:visible, .till-dock .pay-ways:visible",
    )
    .count();
  const last = (await told(page))
    .filter(({ event }) => event === "web_app_setup_main_button")
    .at(-1);
  const telegram =
    (last?.data as { is_visible?: boolean } | null | undefined)?.is_visible ===
    true
      ? 1
      : 0;
  return own + telegram;
}

/** The screens that say what could not be read when every list fails;
 * «Ще» draws no plate — «Сьогодні» does, its places never read (audit
 * 2026-11-13, frame P1-1). */
const PLATES = ["Сьогодні", "Продаж", "Замовлення", "Гроші", "Каса", "Покупці"];

for (const failing of [false, true])
  test(`one main a screen at most — its own or Telegram's — on «Сьогодні», «Ще», «Продаж», «Замовлення», «Покупці», «Каса» and «Гроші»${failing ? ", with what could not be read said on it, its «Спробувати ще раз» the secondary button" : ""} (spec S04, S07, S08, S16, S19, S25, S29; audit after stage 2, frame P1-1${failing ? ", P1-2" : ""})`, async ({
    page,
  }) => {
    test.setTimeout(120_000);
    await hearTelegram(page);
    if (failing)
      // Every list refused: what is shown says so. From the door on, where
      // the day is read already (2026-12-23).
      await page.route("**/api/v1/**", async (route) => {
        const { pathname } = new URL(route.request().url());
        if (
          route.request().method() !== "GET" ||
          /\/api\/v1\/(?:me|stores|auth)\b/.test(pathname)
        ) {
          await route.fallback();
          return;
        }
        await route.fulfill({ status: 500, json: { code: "INTERNAL" } });
      });
    await page.goto(ownerInTelegram());
    await openStore(page, "Центр CENTRE");
    const screens: [string, () => Promise<void>][] = [
      ["Сьогодні", () => Promise.resolve()],
      [
        "Продаж",
        () =>
          menu(page)
            .getByRole("button", { name: "Продаж", exact: true })
            .click(),
      ],
      ["Замовлення", () => section(page, "Замовлення")],
      [
        "Гроші",
        () =>
          menu(page)
            .getByRole("button", { name: "Гроші", exact: true })
            .click(),
      ],
      ["Каса", () => section(page, "Каса")],
      ["Покупці", () => section(page, "Покупці")],
      ["Ще", () => more(page)],
    ];
    const plates: string[] = [];
    for (const [title, go] of screens) {
      await go();
      await expect(
        page.getByRole("heading", { name: title, exact: true, level: 1 }),
      ).toBeVisible();
      if (failing) {
        // Said once the screen's reads have failed — waited for, not
        // glanced at.
        const plate = page.locator(".read-failure").first();
        if (
          await plate.waitFor({ state: "visible", timeout: 4_000 }).then(
            () => true,
            () => false,
          )
        ) {
          plates.push(title);
          const retry = plate.getByRole("button", {
            name: "Спробувати ще раз",
          });
          await expect(retry).toHaveCSS(
            "background-color",
            await token(page, "--card"),
          );
          await expect(retry).not.toHaveClass(/\bprimary\b/);
        }
      }
      // Settled: the screen's reads answered, Telegram told.
      await page.waitForTimeout(300);
      expect(await mainsShown(page), title).toBeLessThanOrEqual(1);
    }
    if (failing) expect(plates).toEqual(PLATES);
  });

for (const scheme of ["light", "dark"] as const)
  test(`in the ${scheme} theme a button is the secondary one — the card, an edge, ink, 15/600, 44 high, 8 round — unless it says it is the screen's main, primary 52 and 17/700; a field 8 round, typed 16/400, the card on the paper and the fold in a sheet; the focus ring 2 at 2; what is said under 14/500 in pencil; no weight but the roles' (audit after stage 2, frame P1-1)`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
    );
    await openStore(page, "Центр CENTRE");
    const [card, edge, ink, primary, onPrimary, pencil, fold] =
      await Promise.all(
        [
          "--card",
          "--edge",
          "--ink",
          "--primary",
          "--on-primary",
          "--pencil",
          "--fold",
        ].map((name) => token(page, name)),
      );
    const drawn = await page.evaluate(() => {
      const main = document.querySelector("main");
      if (!main) return null;
      const keys = [
        "background-color",
        "border-top-width",
        "border-top-color",
        "color",
        "border-top-left-radius",
        "min-height",
        "font-size",
        "font-weight",
      ];
      // Drawn on the paper for a moment, read, and gone.
      const read = (html: string, pick: string): string[] => {
        const box = document.createElement("div");
        box.innerHTML = html;
        main.append(box);
        const style = getComputedStyle(box.querySelector(pick) ?? box);
        const out = keys.map((key) => style.getPropertyValue(key));
        box.remove();
        return out;
      };
      return {
        base: read("<button>Зрозуміло</button>", "button"),
        main: read('<button class="primary">Новий продаж</button>', "button"),
        // In its label, whose 14/700 it never takes.
        field: read("<label>Ціна, грн<input></label>", "input"),
        inSheet: read(
          '<div class="sheet"><label>Ціна, грн<input></label></div>',
          "input",
        ),
        hint: read('<p class="hint">Під полем</p>', "p"),
        small: read("<small>Під полем</small>", "small"),
        meta: read('<span class="more-meta">2 чекають</span>', "span"),
        label: read("<label>Ціна, грн</label>", "label"),
        // A row that is a button reads in the body's 16.
        row: read('<button class="sale-row">Рядок</button>', "button"),
        // A field of its own look keeps it in a white block.
        keypad: read(
          '<div class="pay-panel"><input class="keypad-sum"></div>',
          "input",
        ),
        // A search in a sheet: the fold on its white (review).
        search: read(
          '<div class="sheet"><div class="search-field"><input type="search"></div></div>',
          "input",
        ),
      };
    });
    expect(drawn).not.toBeNull();
    if (!drawn) return;
    expect(drawn.base).toEqual([
      card,
      "1px",
      edge,
      ink,
      "8px",
      "44px",
      "15px",
      "600",
    ]);
    expect(drawn.main).toEqual([
      primary,
      "1px",
      "rgba(0, 0, 0, 0)",
      onPrimary,
      "8px",
      "52px",
      "17px",
      "700",
    ]);
    expect([
      drawn.field[0],
      drawn.field[4],
      drawn.field[6],
      drawn.field[7],
    ]).toEqual([card, "8px", "16px", "400"]);
    expect(drawn.inSheet[0]).toBe(fold);
    for (const said of [drawn.hint, drawn.small, drawn.meta])
      expect([said[3], said[6], said[7]]).toEqual([pencil, "14px", "500"]);
    expect([drawn.label[6], drawn.label[7]]).toEqual(["14px", "700"]);
    expect(drawn.row[6]).toBe("16px");
    expect(drawn.keypad[0]).toBe(card);
    expect(drawn.search[0]).toBe(fold);
    // A real button, reached by the keyboard: its ring 2, 2 away — never
    // one inside a tag or the menu, whose ring is drawn inward.
    for (let at = 0; at < 30; at += 1) {
      await page.keyboard.press(NEXT);
      if (
        await page.evaluate(() => {
          const node = document.activeElement;
          return (
            node instanceof HTMLButtonElement &&
            !node.matches(
              ".tab, .tag-row, .tag-hero, .order-row, .cash-card, .opening-hero-in",
            )
          );
        })
      )
        break;
    }
    expect(
      await page.evaluate(() => {
        const node = document.activeElement;
        if (!(node instanceof HTMLButtonElement)) return null;
        const style = getComputedStyle(node);
        return [
          node.matches(":focus-visible"),
          style.outlineStyle,
          style.outlineWidth,
          style.outlineOffset,
        ];
      }),
    ).toEqual([true, "solid", "2px", "2px"]);
    // No weight but the roles' — 400, 500, 600, 700, 800 — in the sheet.
    const css = readFileSync("src/styles.css", "utf8");
    expect(
      css
        .match(/font-weight:\s*\d+/g)
        ?.filter((w) => !/\b(?:400|500|600|700|800)$/.test(w)) ?? [],
    ).toEqual([]);
  });

for (const scheme of ["light", "dark"] as const)
  test(`in the ${scheme} theme the mode switch is one look, as buttons and as radios — 44 high, the fold's track 8 round with 3 around, segments 6 round, the one open the card with its edge in ink 15/600, the others pencil 15/500, a tap reaching the track's edge; the menu's pill 8 round, its open word 13/700 and the others 13/600; no corner but the scale's, no rule left of what is gone (audit after stage 2, frame P1-1, part 2)`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
    );
    await openStore(page, "Центр CENTRE");
    await menu(page).getByRole("button", { name: "Продаж" }).click();
    await expect(tillWays(page)).toBeVisible();
    const [card, edge, ink, pencil, fold] = await Promise.all(
      ["--card", "--edge", "--ink", "--pencil", "--fold"].map((name) =>
        token(page, name),
      ),
    );
    const drawn = await page.evaluate(() => {
      const main = document.querySelector("main");
      const till = document.querySelector(".mode-switch");
      if (!main || !till) return null;
      const look = (node: Element): string[] => {
        const style = getComputedStyle(node);
        return [
          style.backgroundColor,
          style.borderTopLeftRadius,
          style.color,
          style.fontSize,
          style.fontWeight,
          style.boxShadow,
        ];
      };
      const track = (node: Element) => {
        const style = getComputedStyle(node);
        const box = node.getBoundingClientRect();
        return {
          high: Math.round(box.height),
          drawn: [
            style.backgroundColor,
            style.borderTopLeftRadius,
            style.paddingTop,
            style.paddingLeft,
          ],
          box,
        };
      };
      // What a tap 1 px inside the track's top and bottom edges lands on,
      // over a segment's middle.
      const reach = (box: DOMRect, segment: Element): [boolean, boolean] => {
        const own = segment.getBoundingClientRect();
        const x = own.left + own.width / 2;
        const lands = (y: number): boolean => {
          const hit = document.elementFromPoint(x, y);
          return hit !== null && segment.contains(hit);
        };
        return [lands(box.top + 1), lands(box.bottom - 1)];
      };
      const buttons = [...till.querySelectorAll("button")];
      const open = buttons.find((b) => b.getAttribute("aria-current"));
      const other = buttons.find((b) => !b.getAttribute("aria-current"));
      if (!open || !other) return null;
      const tillTrack = track(till);
      const asButtons = {
        track: tillTrack.high,
        trackLook: tillTrack.drawn,
        segment: Math.round(other.getBoundingClientRect().height),
        open: look(open),
        other: look(other),
        reach: reach(tillTrack.box, other),
      };
      // The returns' way, as `Returns.tsx` draws it: drawn for a moment.
      const box = document.createElement("div");
      box.innerHTML =
        '<fieldset class="way-switch"><legend>Як</legend>' +
        '<label><input type="radio" name="probe" checked><span>Готівка</span></label>' +
        '<label><input type="radio" name="probe"><span>Картка</span></label>' +
        '<label><input type="radio" name="probe"><span>Переказ</span></label>' +
        "</fieldset>";
      main.prepend(box);
      const way = box.querySelector(".way-switch");
      const spans = [...box.querySelectorAll(".way-switch span")];
      const labels = [...box.querySelectorAll(".way-switch label")];
      if (!way || spans.length !== 3 || !labels[1]) return null;
      way.querySelector("legend")?.setAttribute("class", "visually-hidden");
      const wayTrack = track(way);
      const asRadios = {
        track: wayTrack.high,
        trackLook: wayTrack.drawn,
        segment: Math.round(
          (spans[1] as Element).getBoundingClientRect().height,
        ),
        open: look(spans[0] as Element),
        other: look(spans[1] as Element),
        reach: reach(wayTrack.box, labels[1]),
      };
      box.remove();
      const tab = document.querySelector(".tab[aria-current]");
      const rest = document.querySelector(".tab:not([aria-current])");
      if (!tab || !rest) return null;
      const word = (node: Element | null): string[] => {
        if (!node) return [];
        const style = getComputedStyle(node);
        return [style.fontSize, style.fontWeight];
      };
      return {
        asButtons,
        asRadios,
        pill: getComputedStyle(tab.querySelector(".tab-pill") ?? tab)
          .borderTopLeftRadius,
        openWord: word(tab.querySelector(".tab-label")),
        otherWord: word(rest.querySelector(".tab-label")),
      };
    });
    expect(drawn).not.toBeNull();
    if (!drawn) return;
    for (const kind of [drawn.asButtons, drawn.asRadios]) {
      expect(kind.track).toBe(44);
      expect(kind.trackLook).toEqual([fold, "8px", "3px", "3px"]);
      expect(kind.segment).toBe(38);
      expect(kind.open.slice(0, 5)).toEqual([card, "6px", ink, "15px", "600"]);
      expect(kind.open[5]).toContain(edge);
      expect(kind.open[5]).toContain("1px inset");
      expect(kind.other.slice(0, 5)).toEqual([
        "rgba(0, 0, 0, 0)",
        "6px",
        pencil,
        "15px",
        "500",
      ]);
      expect(kind.reach).toEqual([true, true]);
    }
    expect(drawn.pill).toBe("8px");
    expect(drawn.openWord).toEqual(["13px", "700"]);
    expect(drawn.otherWord).toEqual(["13px", "600"]);
    // In the sheet: every corner one of the scale's tokens, or none — the
    // four «Замовлення» and «Каса» kept set right in their own task too
    // (orders and «Каса» task list after stage 2, P2-4).
    const css = readFileSync("src/styles.css", "utf8");
    const offScale: string[] = [];
    let rule = "";
    for (const line of css.split("\n")) {
      if (line.trimEnd().endsWith("{"))
        rule = line.trimEnd().slice(0, -1).trim();
      const corner = /border(?:-[a-z]+)*-radius:\s*([^;]+);/.exec(line);
      if (
        corner?.[1] !== undefined &&
        !/^(?:(?:var\(--r-[a-z]+\)|0)\s*)+$/.test(corner[1].trim())
      )
        offScale.push(rule);
    }
    expect(offScale).toEqual([]);
    // Nothing left of what no screen draws (P1-1, 9).
    for (const gone of [
      ".t-button",
      ".size-count",
      ".owed-mode",
      ".pay-amount",
      ".pay-confirm",
      ".order-status",
      ".order-sent-with",
      ".badge",
      ".till-search",
    ])
      expect(css).not.toContain(gone);
    expect(css).not.toMatch(/^\s*header(?:\s*>\s*span)?\s*\{/m);
    // «Внесок»'s and «Покупці»' own field gone with them: the shared one
    // draws every search (audit after stage 2, sale P1-1).
    expect(css).not.toMatch(/\.search(?![-\w])/);
  });

test("every place read is its shape in grey, the real element's size and corner: a list's row 64, a mark 40 round, a tag 76, a store's tag 96, a field 52 at 8, a size cell 60 at 6, a choice at 8 (audit after stage 2, frame P1-4; its corner P1-1, part 2)", async ({
  page,
}) => {
  await page.goto(
    `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
  );
  await openStore(page, "Центр CENTRE");
  // As `shared/Placeholder.tsx` draws each, beside the real one where a
  // screen has it: drawn on the paper for a moment, measured, and gone.
  const drawn = await page.evaluate(() => {
    const main = document.querySelector("main");
    if (!main) return null;
    const measure = (html: string, pick: string): [number, number, string] => {
      const box = document.createElement("div");
      box.innerHTML = html;
      main.append(box);
      const node = box.querySelector(pick) ?? box;
      const { width, height } = node.getBoundingClientRect();
      const out: [number, number, string] = [
        Math.round(width),
        Math.round(height),
        getComputedStyle(node).borderTopLeftRadius,
      ];
      box.remove();
      return out;
    };
    const lines =
      '<span class="sale-main"><span class="skeleton skeleton-name"></span><span class="skeleton skeleton-meta"></span></span>';
    const grey = (html: string, pick: string): string => {
      const box = document.createElement("div");
      box.innerHTML = html;
      main.append(box);
      const drawn = getComputedStyle(
        box.querySelector(pick) ?? box,
      ).backgroundColor;
      box.remove();
      return drawn;
    };
    return {
      greys: [
        grey('<span class="skeleton skeleton-name"></span>', "span"),
        grey('<span class="avatar skeleton"></span>', "span"),
        grey('<span class="chip skeleton"></span>', "span"),
        grey('<span class="size-cell skeleton"></span>', "span"),
      ],
      row: measure(
        `<div class="placeholder"><div class="sale-row">${lines}</div></div>`,
        ".sale-row",
      ),
      realRow: measure(
        '<div class="sale-row"><span class="sale-main"><span class="sale-goods">Сукня</span><span class="sale-meta">10:20 · Готівка</span></span></div>',
        ".sale-row",
      ),
      avatarRow: measure(
        `<div class="placeholder"><div class="sale-row"><span class="avatar skeleton"></span>${lines}</div></div>`,
        ".sale-row",
      ),
      avatar: measure(
        `<div class="placeholder"><div class="sale-row"><span class="avatar skeleton"></span>${lines}</div></div>`,
        ".avatar",
      ),
      lineTag: measure(
        '<div class="placeholder order-tags"><div class="order-tag tag-row tag-outline"><div class="order-tag-body"><span class="skeleton skeleton-name"></span><span class="skeleton skeleton-meta"></span></div></div></div>',
        ".tag-row",
      ),
      store: measure(
        '<div class="placeholder door stores-list"><div class="store-tag tag-hero tag-outline"><span class="store-tag-in"><span class="skeleton skeleton-name"></span><span class="skeleton skeleton-meta"></span></span></div></div>',
        ".store-tag",
      ),
      realStore: measure(
        '<div class="door stores-list"><button class="store-tag tag-hero tag-outline"><span class="store-tag-in"><span class="store-tag-name">Центр</span><span class="t-meta store-tag-code">CENTRE</span></span></button></div>',
        ".store-tag",
      ),
      field: measure(
        '<div class="placeholder"><span class="skeleton skeleton-label"></span><span class="skeleton skeleton-field"></span></div>',
        ".skeleton-field",
      ),
      realField: measure("<label>Ціна<input></label>", "input"),
      cell: measure(
        '<div class="placeholder cells"><span class="size-cell skeleton"></span></div>',
        ".size-cell",
      ),
      realCell: measure(
        '<div class="cells"><button class="size-cell"><span class="size-letter">M</span></button></div>',
        ".size-cell",
      ),
      chip: measure(
        '<div class="placeholder chips damaged-place"><span class="chip skeleton"></span></div>',
        ".chip",
      ),
      realChip: measure(
        '<div class="chips damaged-place"><button class="chip">Склад</button></div>',
        ".chip",
      ),
    };
  });
  expect(drawn).not.toBeNull();
  if (!drawn) return;
  // A row 64 at least, as tall as a row of a line and its meta, a mark
  // or none.
  expect(drawn.row[1]).toBeGreaterThanOrEqual(64);
  expect(Math.abs(drawn.row[1] - drawn.realRow[1])).toBeLessThanOrEqual(4);
  expect(drawn.avatarRow[1]).toBe(drawn.row[1]);
  // One grey for every shape, the mark's too — never its fold (review).
  expect(new Set(drawn.greys).size).toBe(1);
  expect(drawn.avatar).toEqual([40, 40, drawn.avatar[2]]);
  expect(["999px", "50%"]).toContain(drawn.avatar[2]);
  expect(drawn.lineTag[1]).toBe(76);
  expect(drawn.store[1]).toBe(96);
  expect(drawn.store[1]).toBe(drawn.realStore[1]);
  expect(drawn.field.slice(1)).toEqual([52, "8px"]);
  expect(drawn.field[2]).toBe(drawn.realField[2]);
  expect(drawn.cell).toEqual([60, 60, "6px"]);
  expect(drawn.cell[2]).toBe(drawn.realCell[2]);
  expect(drawn.chip.slice(1)).toEqual([44, "8px"]);
  expect(drawn.chip.slice(1)).toEqual(drawn.realChip.slice(1));
});

/** What the elements found are drawn in, and whether it is the text's
 * face: the `label` role's measure (spec §5.5). */
async function labelsDrawn(page: Page): Promise<string[][]> {
  return page
    .locator(".t-label:visible, .more-group h3:visible")
    .evaluateAll((all) => {
      const probe = document.createElement("span");
      probe.style.fontFamily = "var(--font-text)";
      document.body.append(probe);
      const text = getComputedStyle(probe).fontFamily;
      probe.remove();
      return all.map((node) => {
        const style = getComputedStyle(node);
        return [
          node.tagName,
          String(style.fontFamily === text),
          style.fontSize,
          style.fontWeight,
          style.letterSpacing,
          style.textTransform,
        ];
      });
    });
}

test("the `label` role is one, whatever carries it — an h2, an h3, a p, a span: the text's face, 13/700, 0.06em, in capitals, on «Сьогодні», «Гроші» and «Ще» (spec §5.5; audit 2026-11-15, frame P2-6)", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 844 });
  await page.goto(
    `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
  );
  await openStore(page, "Центр CENTRE");
  const carriers = new Set<string>();
  // Each screen, and what says its reads are drawn: the day's figures with
  // its stores' columns, the money's places, «Ще»'s groups.
  const screens: [string, () => Promise<void>, string][] = [
    ["Сьогодні", () => Promise.resolve(), ".day-tag .day-total"],
    [
      "Гроші",
      () =>
        menu(page).getByRole("button", { name: "Гроші", exact: true }).click(),
      ".money-lines",
    ],
    ["Ще", () => more(page), ".more-group h3"],
  ];
  for (const [title, go, read] of screens) {
    await go();
    await expect(
      page.getByRole("heading", { name: title, exact: true, level: 1 }),
    ).toBeVisible();
    await expect(page.locator(read).first()).toBeVisible();
    await page.screenshot({
      path: `test-results/label-role-${title === "Ще" ? "more" : title === "Гроші" ? "money" : "today"}-360.png`,
      fullPage: true,
    });
    for (const [tag = "", ...drawn] of await labelsDrawn(page)) {
      carriers.add(tag);
      expect(drawn, `${title}: ${tag}`).toEqual([
        "true",
        "13px",
        "700",
        "0.78px",
        "uppercase",
      ]);
    }
  }
  // A heading's rule brings the condensed face no more: the h2s and h3s
  // were the ones apart.
  expect([...carriers]).toEqual(expect.arrayContaining(["H2", "H3"]));
});

/** An element's fill and what it stands on, as `#rrggbb`: the first fill
 * met going up from its parent. */
async function fillAndGround(
  node: import("@playwright/test").Locator,
): Promise<[string, string]> {
  return node.evaluate((element) => {
    const hex = (colour: string): string => {
      const [r = 0, g = 0, b = 0] = (colour.match(/\d+(\.\d+)?/g) ?? []).map(
        Number,
      );
      return `#${[r, g, b]
        .map((v) => Math.round(v).toString(16).padStart(2, "0"))
        .join("")}`;
    };
    let at: Element | null = element.parentElement;
    let ground = "";
    while (at) {
      const fill = getComputedStyle(at).backgroundColor;
      if (fill !== "rgba(0, 0, 0, 0)") {
        ground = fill;
        break;
      }
      at = at.parentElement;
    }
    if (ground === "") ground = getComputedStyle(document.body).backgroundColor;
    return [hex(getComputedStyle(element).backgroundColor), hex(ground)];
  });
}

for (const scheme of ["light", "dark"] as const)
  test(`in the ${scheme} theme a switch off is the controls' edge, at 3:1 to the till's paper and to «Ще»'s card, its knob the card; on, the primary; taking no tap, its words in pencil and the switch dimmed, the till's and «Ще»'s alike (spec §5.10; audit 2026-11-15, frame P2-2)`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.setViewportSize({ width: 360, height: 844 });
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
    );
    await openStore(page, "Центр CENTRE");
    const edge = await token(page, "--edge");
    const card = await token(page, "--card");
    const primary = await token(page, "--primary");
    const pencil = await token(page, "--pencil");
    // «Ще» › «Цей телефон»: on the group's white block.
    await more(page);
    const row = page
      .getByRole("navigation", { name: "Ще" })
      .getByRole("switch", { name: /^Вношу продаж з паперу/ });
    await expect(row).toHaveAttribute("aria-checked", "false");
    // Read as they settle: a row drawn again between two reads is read
    // again, never a detached node's empty colour (CI 2026-11-16).
    const track = row.locator(".switch-track");
    const knob = track.locator(".switch-knob");
    await expect(track).toHaveCSS("background-color", edge);
    await expect(knob).toHaveCSS("background-color", card);
    await expect
      .poll(async () => ratio(...(await fillAndGround(track))), {
        message: "«Ще»: the track on the card",
      })
      .toBeGreaterThanOrEqual(3);
    // The knob on its track.
    await expect
      .poll(
        async () => {
          const [onTrack] = await fillAndGround(knob);
          const [onCard] = await fillAndGround(track);
          return ratio(onTrack, onCard);
        },
        { message: "«Ще»: the knob on the track" },
      )
      .toBeGreaterThanOrEqual(3);
    // On: the primary, as before — once its 120 ms have passed.
    await row.click();
    await expect(row).toHaveAttribute("aria-checked", "true");
    await expect(track).toHaveCSS("background-color", primary);
    await page.screenshot({
      path: `test-results/switch-on-more-${scheme}.png`,
    });
    await row.click();
    await expect(row).toHaveAttribute("aria-checked", "false");
    await expect(track).toHaveCSS("background-color", edge);
    await page.screenshot({
      path: `test-results/switch-off-more-${scheme}.png`,
    });
    // Held — by hand here: a kept operation holds «Ще»'s rows — its words
    // in pencil, the switch at 45 %, as the till's.
    await row.evaluate((node) => {
      (node as HTMLButtonElement).disabled = true;
    });
    expect(
      await row.evaluate((node) => [
        getComputedStyle(node).opacity,
        getComputedStyle(node).color,
        getComputedStyle(node.querySelector(".switch-track") ?? node).opacity,
      ]),
    ).toEqual(["1", pencil, "0.45"]);
    await row.evaluate((node) => {
      (node as HTMLButtonElement).disabled = false;
    });
    // At the till, under the search, on the paper.
    await menu(page)
      .getByRole("button", { name: "Продаж", exact: true })
      .click();
    const till = page.locator("label.switch-row", {
      hasText: "Вношу продаж з паперу",
    });
    await expect(till).toBeVisible();
    const tillTrack = till.locator(".switch-track");
    await expect(tillTrack).toHaveCSS("background-color", edge);
    await expect
      .poll(async () => ratio(...(await fillAndGround(tillTrack))), {
        message: "the till: the track on the paper",
      })
      .toBeGreaterThanOrEqual(3);
    await page.screenshot({
      path: `test-results/switch-off-till-${scheme}.png`,
    });
  });

/** Its words' colour and the fill under them — its own, or the nearest
 * one under it — as `#rrggbb`. */
async function wordsAndGround(
  node: import("@playwright/test").Locator,
): Promise<[string, string]> {
  return node.evaluate((element) => {
    const hex = (colour: string): string => {
      const [r = 0, g = 0, b = 0] = (colour.match(/\d+(\.\d+)?/g) ?? []).map(
        Number,
      );
      return `#${[r, g, b]
        .map((v) => Math.round(v).toString(16).padStart(2, "0"))
        .join("")}`;
    };
    let at: Element | null = element;
    let ground = "";
    while (at) {
      const fill = getComputedStyle(at).backgroundColor;
      if (fill !== "rgba(0, 0, 0, 0)") {
        ground = fill;
        break;
      }
      at = at.parentElement;
    }
    return [hex(getComputedStyle(element).color), hex(ground)];
  });
}

/** One of each kind of button, under the app's own styles, on «Сьогодні»'s
 * paper: as each is drawn wherever it stands. */
const kinds = `
  <button type="button" data-kind="secondary">Звичайна</button>
  <button type="button" class="quiet" data-kind="quiet">Тиха</button>
  <div class="chips">
    <button type="button" class="chip" data-kind="chip">Чип</button>
    <button type="button" class="chip" aria-pressed="true" data-kind="chosen">Обраний</button>
  </div>
  <div class="new-model-candidates">
    <button type="button" aria-pressed="true" data-kind="candidate">Лоран шоколад 70 см</button>
  </div>
  <div class="fix-ways">
    <button type="button" aria-pressed="true" data-kind="fixway">Картка</button>
  </div>
  <div class="mode-switch" role="group" aria-label="Перемикач">
    <button type="button" aria-current="page" data-kind="segment-open">Одна</button>
    <button type="button" data-kind="segment">Друга</button>
  </div>
  <button type="button" class="primary" data-kind="main">Головна</button>
  <button type="button" class="sheet-done main-mimic" data-kind="mimic">Готово</button>
  <button type="button" class="text-button" data-kind="text">Спробувати ще раз</button>
  <button type="button" class="sheet-cancel" data-kind="cancel">Скасувати</button>
  <div class="store-line">
    <p class="t-meta">Центр · Оля</p>
    <button type="button" class="quiet" data-kind="line">Змінити магазин</button>
  </div>
  <div class="screen-header">
    <button type="button" class="quiet back" data-kind="back">← Ще</button>
  </div>
  <button type="button" class="model-open" data-kind="model">Лоран шоколад</button>
  <div class="return-step damaged">
    <div class="stepper">
      <button type="button" data-kind="damaged">−</button>
    </div>
  </div>
  <fieldset class="way-switch" data-kind="ways">
    <legend class="visually-hidden">Як повертаємо гроші</legend>
    <label><input type="radio" name="probe-way" checked /><span>Готівкою</span></label>
    <label><input type="radio" name="probe-way" /><span>Карткою</span></label>
  </fieldset>
  <button type="button" class="sale-row" data-kind="row"><span class="sale-main">Ряд</span></button>
  <button type="button" class="size-cell" data-kind="cell"><span class="size-letter">M</span></button>
  <button type="button" class="primary pressed" data-kind="pressed">Надсилаємо</button>
`;

for (const scheme of ["light", "dark"] as const)
  test(`in the ${scheme} theme a button taking no tap is drawn so, never faded, nothing moved: the secondary, a quiet one, a chip and a segment on the fold with a dashed edge, one chosen keeping its fill; the main on the hairline; a text button on nothing — each in pencil at 4.5:1; a row, a size's cell and a press on its way as before (spec §6.4, §6.5, S12 №7; audit 2026-11-15, frame P2-7)`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.setViewportSize({ width: 360, height: 844 });
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
    );
    await openStore(page, "Центр CENTRE");
    await page.evaluate((html) => {
      // Over the screen, so nothing read under it moves it.
      const probe = document.createElement("section");
      probe.id = "held-probe";
      probe.style.cssText =
        "position:fixed;inset:0;z-index:1000;overflow:auto;padding:16px;background:var(--paper)";
      probe.innerHTML = html;
      document.body.append(probe);
    }, kinds);
    const probe = page.locator("#held-probe");
    const looks = {
      secondary: "stepped",
      quiet: "stepped",
      chip: "stepped",
      chosen: "chosen",
      candidate: "chosen",
      fixway: "chosen",
      "segment-open": "chosen",
      segment: "stepped",
      main: "main",
      mimic: "main",
      text: "text",
      cancel: "text",
      line: "text",
      back: "text",
      model: "text",
      damaged: "stepped",
    } as const;
    const fills: Record<string, string> = {};
    for (const kind of Object.keys(looks))
      fills[kind] = await probe
        .locator(`[data-kind="${kind}"]`)
        .evaluate((node) => getComputedStyle(node).backgroundColor);
    for (const [kind, look] of Object.entries(looks)) {
      const button = probe.locator(`[data-kind="${kind}"]`);
      const was = await button.boundingBox();
      await button.evaluate((node) => {
        (node as HTMLButtonElement).disabled = true;
      });
      await expectHeldLook(button, look);
      const now = await button.boundingBox();
      if (!was || !now) throw new Error(`${kind} not laid out`);
      for (const side of ["x", "y", "width", "height"] as const)
        expect(
          Math.abs(now[side] - was[side]),
          `${kind}: ${side}`,
        ).toBeLessThanOrEqual(1);
      expect(
        ratio(...(await wordsAndGround(button))),
        `${kind}: its words`,
      ).toBeGreaterThanOrEqual(4.5);
      // One chosen keeps its fill.
      if (look === "chosen")
        await expect(button).toHaveCSS("background-color", fills[kind] ?? "");
    }
    // «Повернути»'s way switch held by its fieldset: the chosen keeps its
    // card, its ring gone, its words in pencil; each edge dashed, nothing
    // moved (review).
    const switcher = probe.locator('[data-kind="ways"]');
    const chosenWay = switcher.locator("input:checked + span");
    const otherWay = switcher.locator("input:not(:checked) + span");
    const card = await chosenWay.evaluate(
      (node) => getComputedStyle(node).backgroundColor,
    );
    const wayWas = await chosenWay.boundingBox();
    await switcher.evaluate((node) => {
      (node as HTMLFieldSetElement).disabled = true;
    });
    for (const span of [chosenWay, otherWay]) {
      await expect(span).toHaveCSS("border-top-style", "dashed");
      await expect(span).toHaveCSS("box-shadow", "none");
      await expect(span).toHaveCSS("opacity", "1");
      await expect(span).toHaveCSS("color", await token(page, "--pencil"));
      expect(ratio(...(await wordsAndGround(span)))).toBeGreaterThanOrEqual(
        4.5,
      );
    }
    await expect(chosenWay).toHaveCSS("background-color", card);
    const wayNow = await chosenWay.boundingBox();
    if (!wayWas || !wayNow) throw new Error("the way switch not laid out");
    for (const side of ["x", "y", "width", "height"] as const)
      expect(Math.abs(wayNow[side] - wayWas[side])).toBeLessThanOrEqual(1);
    // As before: a row's words in pencil, nothing faded; a size's cell
    // faded; a press on its way the primary still.
    const row = probe.locator('[data-kind="row"]');
    await row.evaluate((node) => {
      (node as HTMLButtonElement).disabled = true;
    });
    await expect(row).toHaveCSS("opacity", "1");
    await expect(row).toHaveCSS("color", await token(page, "--pencil"));
    await expect(row).toHaveCSS("border-bottom-style", "solid");
    const cell = probe.locator('[data-kind="cell"]');
    await cell.evaluate((node) => {
      (node as HTMLButtonElement).disabled = true;
    });
    await expect(cell).toHaveCSS("opacity", "0.45");
    const pressed = probe.locator('[data-kind="pressed"]');
    await pressed.evaluate((node) => {
      (node as HTMLButtonElement).disabled = true;
    });
    await expect(pressed).toHaveCSS("opacity", "1");
    await expect(pressed).toHaveCSS(
      "background-color",
      await token(page, "--primary"),
    );
    await probe.scrollIntoViewIfNeeded();
    await probe.screenshot({ path: `test-results/held-kinds-${scheme}.png` });
  });

/** A press on its way of each kind a read is asked by: «Показати ще», a
 * plate's «Спробувати ще раз», and a text button's before a store. */
const pressedKinds = `
  <button type="button" class="list-more" data-kind="more">Показати ще</button>
  <div class="notice read-failure">
    <p>Сервер не відповідає.</p>
    <button type="button" data-kind="retry">Спробувати ще раз</button>
  </div>
  <div class="blank-tag">
    <button type="button" class="text-button" data-kind="text">Спробувати ще раз</button>
  </div>
`;

for (const scheme of ["light", "dark"] as const)
  test(`in the ${scheme} theme a read asked by a press keeps the press's look while it is answered — «Показати ще» and a plate's «Спробувати ще раз» on their edge in ink, a text button's in the link's colour, the eyelet's ring turning before the words at 4.5:1, nothing moved; where motion is reduced the ring stands, dashed (audit 2026-11-22, frame P2-2)`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.setViewportSize({ width: 360, height: 844 });
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
    );
    await openStore(page, "Центр CENTRE");
    await page.evaluate((html) => {
      const probe = document.createElement("section");
      probe.id = "pressed-probe";
      probe.style.cssText =
        "position:fixed;inset:0;z-index:1000;overflow:auto;padding:16px;background:var(--paper)";
      probe.innerHTML = html;
      document.body.append(probe);
    }, pressedKinds);
    const probe = page.locator("#pressed-probe");
    for (const [kind, words] of [
      ["more", "--ink"],
      ["retry", "--ink"],
      ["text", "--link"],
    ] as const) {
      const button = probe.locator(`[data-kind="${kind}"]`);
      const was = await button.boundingBox();
      const edge = await button.evaluate(
        (node) => getComputedStyle(node).borderTopStyle,
      );
      const fill = await button.evaluate(
        (node) => getComputedStyle(node).backgroundColor,
      );
      // Pressed as the app presses it (`Asking`): the class, the ring
      // before the words, no tap; «Чекаємо на сервер» after them, as drawn
      // where motion is reduced.
      await button.evaluate((node) => {
        const ring = document.createElement("span");
        ring.className = "eyelet eyelet-spin eyelet-20";
        ring.setAttribute("aria-hidden", "true");
        const words = document.createElement("span");
        words.className = "asking-words";
        words.textContent = node.textContent;
        const waiting = document.createElement("span");
        waiting.className = "waiting-words";
        waiting.setAttribute("aria-hidden", "true");
        waiting.textContent = "Чекаємо на сервер";
        node.replaceChildren(ring, words, waiting);
        node.classList.add("pressed");
        (node as HTMLButtonElement).disabled = true;
      });
      await expect(
        button.getByText("Чекаємо на сервер", { exact: true }),
      ).toBeHidden();
      await expectPressed(button, words);
      await expect(button).toHaveCSS("border-top-style", edge);
      await expect(button).toHaveCSS("background-color", fill);
      expect(
        ratio(...(await wordsAndGround(button))),
        `${kind}: its words`,
      ).toBeGreaterThanOrEqual(4.5);
      const ring = await button.locator(".eyelet-spin").boundingBox();
      const now = await button.boundingBox();
      if (!was || !now || !ring) throw new Error(`${kind} not laid out`);
      // The ring inside, before the words.
      expect(ring.x).toBeGreaterThanOrEqual(now.x);
      expect(ring.x + ring.width).toBeLessThanOrEqual(now.x + now.width / 2);
      // Nothing moved: its height kept, the strip its width; a button at its
      // words' width takes the ring's room.
      expect(Math.abs(now.height - was.height), kind).toBeLessThanOrEqual(1);
      if (kind === "more")
        expect(Math.abs(now.width - was.width), kind).toBeLessThanOrEqual(1);
    }
    await probe.screenshot({
      path: `test-results/pressed-kinds-${scheme}.png`,
    });
    // Where motion is reduced, the ring stands, dashed in the words'
    // colour, and «Чекаємо на сервер» stands in the words' place: one line,
    // its height, the strip its width, its name still its words (audit
    // 2026-11-28, frame P2-1).
    const before = new Map<string, { width: number; height: number }>();
    for (const kind of ["more", "retry", "text"]) {
      const at = await probe.locator(`[data-kind="${kind}"]`).boundingBox();
      if (!at) throw new Error(`${kind} not laid out`);
      before.set(kind, at);
    }
    await page.emulateMedia({ reducedMotion: "reduce" });
    for (const [kind, name] of [
      ["more", "Показати ще"],
      ["retry", "Спробувати ще раз"],
      ["text", "Спробувати ще раз"],
    ] as const) {
      const button = probe.locator(`[data-kind="${kind}"]`);
      const ring = button.locator(".eyelet-spin");
      await expect(ring).toHaveCSS("animation-name", "none");
      await expect(ring).toHaveCSS("border-top-style", "dashed");
      const waiting = button.getByText("Чекаємо на сервер", { exact: true });
      await expect(waiting).toBeVisible();
      await expect(button).toHaveAccessibleName(name);
      expect(
        (await button.locator(".asking-words").boundingBox())?.width ?? 9,
        kind,
      ).toBeLessThanOrEqual(1);
      expect(
        await waiting.evaluate((node) => node.getClientRects().length),
        kind,
      ).toBe(1);
      expect(
        ratio(...(await wordsAndGround(button))),
        `${kind}: «Чекаємо на сервер»`,
      ).toBeGreaterThanOrEqual(4.5);
      const now = await button.boundingBox();
      const was = before.get(kind);
      if (!now || !was) throw new Error(`${kind} not laid out`);
      expect(Math.abs(now.height - was.height), kind).toBeLessThanOrEqual(1);
      if (kind === "more")
        expect(Math.abs(now.width - was.width), kind).toBeLessThanOrEqual(1);
    }
    await probe.screenshot({
      path: `test-results/pressed-kinds-still-${scheme}.png`,
    });
    await page.emulateMedia({ reducedMotion: "no-preference" });
  });

for (const scheme of ["light", "dark"] as const)
  test(`in the ${scheme} theme a warning's plate is drawn by its class, whatever its role — standing, or said after an answer: its edge, its corner 4, its triangle beside its lead line, words at 4.5:1 (direction §4; spec §6.23; audit 2026-11-15, frame P2-8)`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.setViewportSize({ width: 360, height: 844 });
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
    );
    await openStore(page, "Центр CENTRE");
    await page.evaluate(() => {
      const probe = document.createElement("section");
      probe.id = "plate-probe";
      probe.style.cssText =
        "position:fixed;inset:0;z-index:1000;overflow:auto;padding:16px;background:var(--paper)";
      probe.innerHTML = `
        <div class="notice warning-plate" data-role="none">
          <p class="notice-lead">Список кандидатів обмежено.</p>
          <p>Не обирайте товар лише через схожість назви.</p>
        </div>
        <div class="notice warning-plate" role="status" data-role="status">
          <p class="notice-lead">Список уже збережено.</p>
          <p>Відкрийте його.</p>
        </div>`;
      document.body.append(probe);
    });
    for (const role of ["none", "status"]) {
      const plate = page.locator(`#plate-probe [data-role="${role}"]`);
      await expectWarningPlate(plate, scheme);
      // Its lead line in the warning's colour, 600.
      const lead = plate.locator(".notice-lead");
      await expect(lead).toHaveCSS("color", await token(page, "--warn"));
      await expect(lead).toHaveCSS("font-weight", "600");
    }
    await page.locator("#plate-probe").scrollIntoViewIfNeeded();
    await page
      .locator("#plate-probe")
      .screenshot({ path: `test-results/warning-plates-${scheme}.png` });
  });

/** Every text button, every field's line and every «+ ще N» under a list,
 * under the app's own styles, as each is drawn wherever it stands (audit
 * 2026-11-18, frame P2-1, P2-2, P2-4). */
const hands = `
  <button type="button" class="text-button" data-link="text">Спробувати ще раз</button>
  <button type="button" class="sheet-cancel" data-link="cancel">Скасувати</button>
  <div class="store-line">
    <p class="t-meta">Центр · Оля</p>
    <button type="button" class="quiet" data-link="line">Змінити магазин</button>
  </div>
  <button type="button" class="quiet report-days" data-link="days">Інші дні</button>
  <p class="hint return-offer">Помилилися з товаром чи ціною?
    <button type="button" class="text-button" data-link="offer">Оформити повернення</button>
  </p>
  <p class="hint elsewhere-offer"><span>Купили в іншому магазині мережі?</span>
    <button type="button" class="text-button" data-link="there">Шукати там</button>
  </p>
  <section class="notice banner banner-back" aria-label="Сервер знову відповідає">
    <span class="banner-glyph"></span>
    <div class="banner-body">
      <p>Сервер знову відповідає: продажі з паперу можна вносити.</p>
      <div class="actions">
        <button type="button" class="text-button" data-link="paper">Вношу продаж з паперу</button>
        <button type="button" class="text-button later" data-later="later">Пізніше</button>
      </div>
    </div>
  </section>
  <p class="debt-goods" data-goods="line">Лоран шоколад · M
    <button type="button" class="more-goods" data-goods="more">+ ще 2</button>
  </p>
  <p class="hint"><a href="tel:+380501234567" data-goods="phone">+380 50 123 45 67</a></p>
  <div class="screen-title wraps">
    <h1>Постачальники</h1>
    <button type="button" class="head-add" data-sign="add">+ Новий</button>
  </div>
  <div class="screen-header">
    <button type="button" class="quiet back" data-sign="back">← Ще</button>
  </div>
  <div class="search-field">
    <input type="search" aria-label="Пошук" />
    <button type="button" class="search-clear" data-sign="clear">×</button>
  </div>
  <button type="button" class="sign-link" data-sign="first">ⓘ Спершу запишіть видане з каси ›</button>
  <p class="field-wrong" role="alert" data-field="wrong">Оберіть період від одного дня до року.</p>
  <p class="pay-over" role="alert" data-field="over">Це більше, ніж винні: 2 000,00 грн.</p>
  <p role="alert" data-field="plate">Список не збережено.</p>
  <ul class="history" data-list="list"><li>Один</li><li>Два</li></ul>
  <button type="button" class="list-more" data-list="more">+ ще 3</button>
  <div class="pick-field">
    <button type="button" class="pick-value" aria-expanded="true" data-pick="open">
      <span class="pick-shown">Постачальник 1</span>
      <svg class="icon fold-chevron" viewBox="0 0 24 24" width="16" height="16"></svg>
    </button>
  </div>
`;

for (const scheme of ["light", "dark"] as const)
  test(`in the ${scheme} theme a text button is one look — the link's colour, underlined 1 at 3 in its own colour, on nothing, «Пізніше» in pencil, a banner's two side by side; one with a sign never underlined; taking no tap, its words and line in pencil; a field said wrong is a line under it, its circle 16 and no plate, a refusal still the plate; «+ ще N» under a list the list's width, 44, its edge; the in-place picker's chevron in pencil, turned a quarter while open (audit 2026-11-18, frame P2-1, P2-2, P2-4)`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.setViewportSize({ width: 360, height: 844 });
    await page.goto(
      `/#${new URLSearchParams({ tgWebAppData: initData(fixture.network_owner_telegram_user_id) }).toString()}`,
    );
    await openStore(page, "Центр CENTRE");
    await page.evaluate((html) => {
      // Over the screen, so nothing read under it moves it.
      const probe = document.createElement("section");
      probe.id = "hand-probe";
      probe.style.cssText =
        "position:fixed;inset:0;z-index:1000;overflow:auto;padding:16px;background:var(--paper)";
      probe.innerHTML = html;
      document.body.append(probe);
    }, hands);
    const probe = page.locator("#hand-probe");
    // P2-1: one look, in both themes, at 4.5:1 to its ground.
    for (const kind of [
      "text",
      "cancel",
      "line",
      "days",
      "offer",
      "there",
      "paper",
    ]) {
      const button = probe.locator(`[data-link="${kind}"]`);
      await expectTextLink(button);
      expect(
        ratio(...(await wordsAndGround(button))),
        `${kind}: its words`,
      ).toBeGreaterThanOrEqual(4.5);
    }
    const later = probe.locator('[data-later="later"]');
    await expectTextLink(later, { pencil: true });
    // «+ ще N» in a line of goods keeps the line's face; a phone its own.
    const goods = probe.locator('[data-goods="more"]');
    await expectTextLink(goods, { size: null });
    await expect(goods).toHaveCSS(
      "font-size",
      await probe
        .locator('[data-goods="line"]')
        .evaluate((node) => getComputedStyle(node).fontSize),
    );
    await expectTextLink(probe.locator('[data-goods="phone"]'), {
      size: null,
    });
    // A banner's two side by side at their words' width, at 360 too.
    const paper = probe.locator('[data-link="paper"]');
    const [one, two, body] = await Promise.all([
      paper.boundingBox(),
      later.boundingBox(),
      probe.locator(".banner-body").boundingBox(),
    ]);
    if (!one || !two || !body) throw new Error("the banner not laid out");
    expect(Math.abs(one.y - two.y)).toBeLessThanOrEqual(1);
    expect(two.x).toBeGreaterThan(one.x + one.width);
    expect(two.x + two.width).toBeLessThanOrEqual(body.x + body.width + 1);
    // With a sign, never underlined.
    for (const kind of ["add", "back", "clear", "first"])
      await expectSignedLink(probe.locator(`[data-sign="${kind}"]`));
    // Taking no tap: its words and its line in pencil, nothing round them.
    for (const kind of ["text", "cancel", "line", "paper"]) {
      const button = probe.locator(`[data-link="${kind}"]`);
      await button.evaluate((node) => {
        (node as HTMLButtonElement).disabled = true;
      });
      await expectHeldLook(button, "text");
      await expect(button).toHaveCSS("text-decoration-line", "underline");
      await expect(button).toHaveCSS(
        "text-decoration-color",
        await token(page, "--pencil"),
      );
    }
    // P2-2: a field's line, never the plate; a refusal still the plate.
    await expectFieldLine(probe.locator('[data-field="wrong"]'));
    await expectFieldLine(probe.locator('[data-field="over"]'));
    const plate = probe.locator('[data-field="plate"]');
    const danger = await page.evaluate(() => {
      const each = document.createElement("span");
      each.style.backgroundColor = "var(--danger-bg)";
      document.body.append(each);
      const fill = getComputedStyle(each).backgroundColor;
      each.remove();
      return fill;
    });
    await expect(plate).toHaveCSS("background-color", danger);
    await expect(plate).toHaveCSS("padding", "12px 12px 12px 42px");
    expect(
      await plate.evaluate((node) => getComputedStyle(node, "::before").width),
    ).toBe("20px");
    // P2-4: «+ ще N» under a list, the list's width, 44 high, its edge, ink
    // 15/600 on nothing.
    const listMore = probe.locator('[data-list="more"]');
    const [list, more] = await Promise.all([
      probe.locator('[data-list="list"]').boundingBox(),
      listMore.boundingBox(),
    ]);
    if (!list || !more) throw new Error("the list not laid out");
    expect(Math.abs(more.width - list.width)).toBeLessThanOrEqual(1);
    expect(more.height).toBeGreaterThanOrEqual(44);
    await expect(listMore).toHaveCSS("border-top-width", "1px");
    await expect(listMore).toHaveCSS(
      "border-top-color",
      await token(page, "--edge"),
    );
    await expect(listMore).toHaveCSS("color", await token(page, "--ink"));
    await expect(listMore).toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
    await expect(listMore).toHaveCSS("font-size", "15px");
    await expect(listMore).toHaveCSS("font-weight", "600");
    // P2-4 (б): the in-place picker's chevron, a fold's, in both themes.
    const pick = probe.locator('[data-pick="open"]');
    await expect(pick.locator("svg")).toHaveCSS(
      "color",
      await token(page, "--pencil"),
    );
    await expect.poll(() => chevronTurn(pick)).toBe(90);
    await probe.evaluate((node) => {
      node.scrollTop = 0;
    });
    await probe.screenshot({ path: `test-results/one-hand-${scheme}.png` });
  });
