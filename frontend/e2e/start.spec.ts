import { expect, quiet, test } from "./fixtures";
import type { Page, Route } from "@playwright/test";

/**
 * The page before the app's own code (2026-12-23; src/start.js, index.html):
 * on a slow line it says that the app is still coming, and names the server
 * only when nothing comes any more; on a phone too old for the app it says
 * so. All of it on the built bundle (playwright.config.ts serves it on its
 * own port), whose files a phone waits for.
 */

const BUILT = "http://127.0.0.1:5179";
const LOADING = "Завантажуємо застосунок…";
const NOT_ARRIVED =
  "Застосунок не завантажився. Перевірте зв’язок і відкрийте його ще раз.";
const PAPER =
  "Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси.";

/** Every file asked for by `path`, kept from the page until let go — or 20
 * seconds, should the journey fail before. */
async function hold(page: Page, path: string): Promise<() => void> {
  let go = (): void => undefined;
  const held = new Promise<void>((resolve) => {
    go = resolve;
    setTimeout(resolve, 20_000);
  });
  await page.route(`${BUILT}${path}`, async (route) => {
    await held;
    await route.fallback();
  });
  return go;
}

const door = (page: Page) =>
  page.getByRole("heading", { name: "Вхід через Telegram" });

test("a slow line: the app is said to be coming, and the server is not blamed while its files still come; nothing for 20 s, and it is", async ({
  page,
}) => {
  await page.clock.install();
  const code = await hold(page, "/assets/index-*.js");
  const styles = await hold(page, "/assets/index-*.css");
  await page.goto(BUILT, { waitUntil: "commit" });
  // Its first seconds say nothing: a normal open never flashes it.
  await expect(page.getByText(LOADING)).toBeAttached();
  await expect(page.getByText(LOADING)).toBeHidden();
  await expect(page.getByText(LOADING)).toBeVisible({ timeout: 8_000 });
  await expect(page.getByText(NOT_ARRIVED)).toBeHidden();
  // The clock runs by itself too: about 18 s since the page opened.
  await page.clock.fastForward(14_000);
  await expect(page.getByText(NOT_ARRIVED)).toBeHidden();
  // A file came: the wait begins again.
  const came = page.waitForResponse("**/assets/index-*.css");
  styles();
  await (await came).finished();
  await expect
    .poll(() =>
      page.evaluate(
        () =>
          document.querySelector<HTMLLinkElement>('link[rel="stylesheet"]')
            ?.sheet?.cssRules.length ?? 0,
      ),
    )
    .toBeGreaterThan(0);
  await page.waitForTimeout(300);
  await page.clock.fastForward(18_000);
  await expect(page.getByText(NOT_ARRIVED)).toBeHidden();
  await expect(page.getByText(PAPER)).toBeHidden();
  await expect(page.getByText(LOADING)).toBeVisible();
  // Nothing for as long as the app itself waits for an answer.
  await page.clock.fastForward(3_000);
  await expect(page.getByText(NOT_ARRIVED)).toBeVisible();
  await expect(page.getByText(PAPER)).toBeVisible();
  await expect(page.getByText(LOADING)).toBeHidden();
  // Come after all, it opens.
  code();
  await expect(door(page)).toBeVisible();
  await expect(page.locator(".not-loaded")).toHaveCount(0);
});

for (const [what, file] of [
  ["its code", "vendor-*.js"],
  ["its styles", "index-*.css"],
] as const)
  test(`a file of the app that failed, ${what}, is said at once: nothing is on its way, and the app is never drawn without it`, async ({
    page,
  }) => {
    await page.route(`${BUILT}/assets/${file}`, (route: Route) =>
      route.abort("connectionreset"),
    );
    await page.goto(BUILT);
    await expect(page.getByText(NOT_ARRIVED)).toBeVisible({ timeout: 2_000 });
    await expect(page.getByText(PAPER)).toBeVisible();
    await expect(page.getByText(LOADING)).toBeHidden();
    await expect(door(page)).toHaveCount(0);
  });

test("the page's own script lost too: the same two words, by time alone", async ({
  page,
}) => {
  await page.route(`${BUILT}/assets/start-*.js`, (route: Route) =>
    route.abort("connectionreset"),
  );
  const code = await hold(page, "/assets/index-*.js");
  await page.goto(BUILT, { waitUntil: "commit" });
  await expect(page.getByText(LOADING)).toBeAttached();
  /** The page as it stands so many seconds after it opened. */
  const after = (seconds: number): Promise<void> =>
    page.evaluate((ms) => {
      for (const drawn of document.getAnimations()) {
        drawn.pause();
        drawn.currentTime = ms;
      }
    }, seconds * 1000);
  await after(2);
  await expect(page.getByText(LOADING)).toBeHidden();
  await expect(page.getByText(NOT_ARRIVED)).toBeHidden();
  await after(19);
  await expect(page.getByText(LOADING)).toBeVisible();
  await expect(page.getByText(NOT_ARRIVED)).toBeHidden();
  await after(20.1);
  await expect(page.getByText(NOT_ARRIVED)).toBeVisible();
  await expect(page.getByText(PAPER)).toBeVisible();
  code();
  await expect(door(page)).toBeVisible();
});

test("the app is never drawn before its styles come, though they hold nothing else", async ({
  page,
}) => {
  const styles = await hold(page, "/assets/index-*.css");
  await page.goto(BUILT, { waitUntil: "commit" });
  await expect(page.getByText(LOADING)).toBeVisible({ timeout: 8_000 });
  await expect(door(page)).toHaveCount(0);
  styles();
  await expect(door(page)).toBeVisible();
  expect(
    await door(page).evaluate((node) => getComputedStyle(node).fontFamily),
  ).toContain("Fira Sans Extra Condensed");
});

for (const [phone, userAgent, says] of [
  [
    "an iPhone",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_8 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
    /^\s*Бірка не відкриється на цьому пристрої: його система застара\. Оновіть\s+її в параметрах: на айфоні потрібна iOS 15\.4 або новіша\./,
  ],
  [
    "an Android",
    "Mozilla/5.0 (Linux; Android 8.0.0; SM-G930F; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/80.0.3987.162 Mobile Safari/537.36",
    /^\s*Бірка не відкриється на цьому телефоні: його програми застарі\. Оновіть\s+у Google Play «Android System WebView» і Chrome/,
  ],
] as const)
  test.describe(`${phone} too old for the app`, () => {
    test.use({ userAgent, viewport: { width: 360, height: 640 } });

    test("says so at once, and what to update; the server is not blamed, and the app does not half-open", async ({
      page,
    }) => {
      const asked: string[] = [];
      page.on("request", (request) => {
        if (request.url().includes("/api/")) asked.push(request.url());
      });
      await page.addInitScript(() => {
        Reflect.deleteProperty(Object, "hasOwn");
      });
      for (const scheme of ["light", "dark"] as const) {
        await page.emulateMedia({ colorScheme: scheme });
        await page.goto(BUILT);
        const said = page.locator(".not-loaded p").filter({ visible: true });
        await expect(said).toHaveCount(1);
        await expect(said).toHaveText(says);
        await page.waitForTimeout(500);
        await expect(said).toHaveCount(1);
        await expect(door(page)).toHaveCount(0);
        expect(
          await page.evaluate(() => document.documentElement.scrollWidth),
        ).toBeLessThanOrEqual(360);
        await page.screenshot({
          path: `test-results/too-old-${phone.replace(" ", "-")}-${scheme}.png`,
        });
      }
      expect(asked).toEqual([]);
    });
  });

test("an iPhone on iOS 15, whose Safari has no `AbortSignal.timeout`: the app opens, and a silent server is still said after 20 s", async ({
  page,
}) => {
  // The clock first: it brings an `AbortSignal.timeout` of its own.
  await page.clock.install();
  await page.addInitScript(() => {
    Reflect.deleteProperty(AbortSignal, "timeout");
  });
  let silent = false;
  const held: Route[] = [];
  await page.route(`${BUILT}/api/v1/**`, async (route) => {
    const path = new URL(route.request().url()).pathname;
    if (path.endsWith("/auth/telegram")) {
      await route.fulfill({ json: { access_token: "stubbed-session" } });
      return;
    }
    if (silent) {
      // Never answered: the phone gives up by itself.
      held.push(route);
      return;
    }
    await route.fulfill({ status: 500, json: { code: "INTERNAL_ERROR" } });
  });
  const data = new URLSearchParams({
    auth_date: "1",
    user: `{"id":1,"first_name":"Олена"}`,
    hash: "0".repeat(64),
  }).toString();
  await page.goto(
    `${BUILT}/#${new URLSearchParams({ tgWebAppData: data }).toString()}`,
  );
  // The request left the phone, and the server's answer is what is said.
  const again = page.getByRole("button", { name: "Спробувати ще раз" });
  await expect(again).toBeVisible();
  await expect(page.getByText(/^Сервер не відповідає/)).toHaveCount(0);
  expect(await page.evaluate(() => "timeout" in AbortSignal)).toBe(false);
  silent = true;
  await again.click();
  await expect.poll(() => held.length).toBeGreaterThan(0);
  await page.clock.fastForward(19_000);
  await expect(page.getByText(/^Сервер не відповідає/)).toHaveCount(0);
  await page.clock.fastForward(1_500);
  await expect(page.getByText(/^Сервер не відповідає/).first()).toBeVisible();
  // No journey ends with a request in the air.
  await page.unroute(`${BUILT}/api/v1/**`);
  await Promise.all(held.map((route) => route.abort().catch(() => undefined)));
});

/** The page as it stands so many seconds after it opened: its words come by
 * its styles' own clocks. */
const stoodFor = (page: Page, seconds: number): Promise<void> =>
  page.evaluate((ms) => {
    for (const drawn of document.getAnimations()) {
      drawn.pause();
      drawn.currentTime = ms;
    }
  }, seconds * 1000);

test("the page's own script still on its way, not lost: the paper and the words never wait for it", async ({
  page,
}) => {
  // Neither answered nor refused, as on a slow line: a script the page
  // waited for held all of it, white and wordless, until it came
  // (2026-12-26).
  const script = await hold(page, "/assets/start-*.js");
  const code = await hold(page, "/assets/index-*.js");
  await page.goto(BUILT, { waitUntil: "commit" });
  await expect(page.getByText(LOADING)).toBeAttached();
  expect(
    await page.evaluate(() => [
      getComputedStyle(document.documentElement).backgroundColor,
      document.documentElement.dataset.start ?? null,
      document.documentElement.dataset.theme ?? null,
    ]),
  ).toEqual(["rgb(236, 237, 231)", null, null]);
  await stoodFor(page, 2);
  await expect(page.getByText(LOADING)).toBeHidden();
  await stoodFor(page, 19);
  await expect(page.getByText(LOADING)).toBeVisible();
  await expect(page.getByText(NOT_ARRIVED)).toBeHidden();
  await stoodFor(page, 20.1);
  await expect(page.getByText(NOT_ARRIVED)).toBeVisible();
  await expect(page.getByText(PAPER)).toBeVisible();
  script();
  code();
  await expect(door(page)).toBeVisible();
});

for (const [phone, telegram, bg, paper, ink, plate] of [
  [
    "light",
    "dark",
    "#1c1c1d",
    "rgb(13, 14, 10)",
    "rgb(241, 242, 234)",
    "rgb(51, 40, 10)",
  ],
  [
    "dark",
    "light",
    "#ffffff",
    "rgb(236, 237, 231)",
    "rgb(21, 23, 15)",
    "rgb(250, 238, 203)",
  ],
] as const)
  test(`a ${telegram} Telegram on a ${phone} phone, the app's code still coming: the page is Telegram's, its outage plate too, and stays so once the app is here`, async ({
    page,
  }) => {
    await page.emulateMedia({ colorScheme: phone });
    await page.route(`${BUILT}/api/v1/**`, (route) =>
      route.fulfill({ status: 500, json: { code: "INTERNAL_ERROR" } }),
    );
    const code = await hold(page, "/assets/index-*.js");
    const data = new URLSearchParams({
      auth_date: "1",
      user: `{"id":1,"first_name":"Олена"}`,
      hash: "0".repeat(64),
    }).toString();
    await page.goto(
      `${BUILT}/#${new URLSearchParams({
        tgWebAppData: data,
        tgWebAppThemeParams: JSON.stringify({ bg_color: bg }),
      }).toString()}`,
      { waitUntil: "commit" },
    );
    await expect(page.getByText(LOADING)).toBeAttached();
    const looks = (): Promise<(string | null)[]> =>
      page.evaluate(() => {
        const root = getComputedStyle(document.documentElement);
        const plate = document.querySelector(".not-loaded-paper");
        return [
          document.documentElement.dataset.theme ?? null,
          root.backgroundColor,
          root.color,
          plate && getComputedStyle(plate).backgroundColor,
        ];
      });
    await expect.poll(looks).toEqual([telegram, paper, ink, plate]);
    code();
    await expect(
      page.getByRole("button", { name: "Спробувати ще раз" }),
    ).toBeVisible();
    expect((await looks())[0]).toBe(telegram);
    await quiet(page);
  });

test("the phone's own scheme outside Telegram: a launch without Telegram's data names no theme", async ({
  page,
}) => {
  await page.emulateMedia({ colorScheme: "dark" });
  const code = await hold(page, "/assets/index-*.js");
  await page.goto(
    `${BUILT}/#${new URLSearchParams({
      tgWebAppThemeParams: JSON.stringify({ bg_color: "#ffffff" }),
    }).toString()}`,
    { waitUntil: "commit" },
  );
  await expect(page.getByText(LOADING)).toBeAttached();
  await expect
    .poll(() => page.evaluate(() => document.documentElement.dataset.start))
    .toBe("wait");
  expect(
    await page.evaluate(() => [
      document.documentElement.dataset.theme ?? null,
      getComputedStyle(document.documentElement).backgroundColor,
    ]),
  ).toEqual([null, "rgb(13, 14, 10)"]);
  code();
  await expect(door(page)).toBeVisible();
});

test("every rule of the built styles is one the oldest web view served can read (Chrome 93, Safari 15.4): no `:has()`, no container, layer, nesting or newer colour, a newer unit only as the stand-in for Telegram's own height", async ({
  request,
}) => {
  const html = await (await request.get(BUILT)).text();
  const href = /<link rel="stylesheet"[^>]*href="([^"]+\.css)"/.exec(html);
  expect(href, "the page names its styles").not.toBeNull();
  const css = await (await request.get(`${BUILT}${href?.[1] ?? ""}`)).text();
  expect(css.length).toBeGreaterThan(50_000);
  // A selector an engine does not know drops its whole rule: an Android
  // web view before 105 lost four layouts to `:has()` (2026-12-26).
  for (const [newer, since] of [
    [/:has\(/, "`:has()`: Chrome 105"],
    [/@container\b/, "container queries: Chrome 105, Safari 16"],
    [/@layer\b/, "layers: Chrome 99"],
    [/@scope\b|@starting-style\b/, "Chrome 117 and later"],
    [/[{;]\s*&/, "nesting: Chrome 112, Safari 16.5"],
    [/\b(color-mix|light-dark|oklch|oklab|lch|lab)\(/, "newer colours"],
    [/@media[^{]*[<>]/, "ranges in a media query: Chrome 104, Safari 16.4"],
    [/[;{](translate|rotate|scale):/, "transforms by themselves: Chrome 104"],
    [/\d(cq[whib]|cqmin|cqmax|r?lh)\b/, "container and line units"],
    [/text-wrap:|overflow(-[xy])?:clip|subgrid/, "Safari 16 and later"],
  ] as const)
    expect(newer.exec(css)?.[0] ?? null, since).toBeNull();
  // The small, large and dynamic heights (Chrome 108): only where Telegram's
  // own height stands before them, which Telegram always gives.
  for (const use of css.match(/[^;{}]*\d[dsl]v[hw]\b[^;{}]*/g) ?? [])
    expect(use).toMatch(
      /^[^;{}]*var\(--tg-viewport-stable-height,\s*100dvh\)[^;{}]*$/,
    );
  // A mask and a selection kept from the finger, with Safari's own names
  // beside the plain ones.
  expect(css.match(/-webkit-mask:/g)?.length ?? 0).toBeGreaterThanOrEqual(
    css.match(/[;{]mask:/g)?.length ?? 0,
  );
  expect(css).toMatch(/-webkit-user-select:/);
});
