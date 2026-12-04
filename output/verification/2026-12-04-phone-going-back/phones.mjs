// Phones for a rehearsal: real pages of the app, kept open in a headless
// Chromium while the server beside them is updated and taken back.
//
// Each phone is its own browser context (its own localStorage, as each
// phone keeps its own), on a Pixel 7's screen, in Kyiv's time, through
// Caddy on this Mac's loopback. The app is opened as Telegram opens it:
// the signed sign-in in the URL's hash (`tgWebAppData`), signed afresh each
// time it is opened.
//
// It takes one command at a time, as JSON, on http://127.0.0.1:$PORT/, and
// answers {ok, value} or {ok: false, error}. The rehearsal's script drives
// it; nothing else is listening.
//
// Usage: FRONTEND=<repo>/frontend BASE=https://localhost:58443 BOT_TOKEN=…
//        PORT=58990 node phones.mjs

import http from "node:http";
import { createHmac } from "node:crypto";
import { createRequire } from "node:module";

const require = createRequire(`${process.env.FRONTEND}/package.json`);
const { chromium, devices } = require("@playwright/test");

const BASE = process.env.BASE;
const TOKEN = process.env.BOT_TOKEN;
const PORT = Number(process.env.PORT ?? 58990);

const browser = await chromium.launch({ headless: true });
// A page's own failure is the rehearsal's to read, not the end of the
// phones.
process.on("unhandledRejection", (error) => console.error("unhandled:", String(error).slice(0, 500)));
const phones = new Map();

function initData(id, name) {
  const fields = new URLSearchParams({
    auth_date: String(Math.floor(Date.now() / 1000)),
    user: JSON.stringify({ id, first_name: name }),
  });
  const check = [...fields]
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([k, v]) => `${k}=${v}`)
    .join("\n");
  const secret = createHmac("sha256", "WebAppData").update(TOKEN).digest();
  fields.set("hash", createHmac("sha256", secret).update(check).digest("hex"));
  return fields.toString();
}

// A name or text that starts with given words: {"starts": "…"}. The words
// are matched as written, never read as a pattern. (Until 2026-12-04's
// runs were done, this took a pattern, {"re": "^…"}; CodeQL refused a
// pattern built from a request, so the words are now escaped.)
const escaped = (words) => String(words).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

function value(v) {
  return v && typeof v === "object" && "starts" in v ? new RegExp(`^${escaped(v.starts)}`) : v;
}

function options(o = {}) {
  const out = {};
  for (const [k, v] of Object.entries(o)) out[k] = value(v);
  return out;
}

// A locator from steps: ["role", role, {name, exact}], ["label", text, opts],
// ["text", text, opts], ["css", selector], ["filter", {hasText}],
// ["first"], ["last"], ["nth", n]. A name or text is a string, or
// {"starts": "…"}.
function locate(page, steps = [["css", "body"]]) {
  let at = page;
  for (const [kind, a, b] of steps) {
    if (kind === "role") at = at.getByRole(a, options(b));
    else if (kind === "label") at = at.getByLabel(value(a), options(b));
    else if (kind === "text") at = at.getByText(value(a), options(b));
    else if (kind === "css") at = at.locator(a);
    else if (kind === "and") at = at.and(page.locator(a));
    else if (kind === "filter") at = at.filter(options(a));
    else if (kind === "first") at = at.first();
    else if (kind === "last") at = at.last();
    else if (kind === "nth") at = at.nth(a);
    else throw new Error(`no such step: ${kind}`);
  }
  return at;
}

async function open(phone) {
  // With a Telegram version the app is inside Telegram: a screen's one
  // action goes to Telegram's MainButton, which a page here has none of.
  // `version: null` (since the second-store screens' rehearsal, 2026-12-04)
  // opens it as a browser does, each action on the page.
  const hash = new URLSearchParams({ tgWebAppData: initData(phone.tg, phone.name) });
  if (phone.version !== null) hash.set("tgWebAppVersion", phone.version ?? "8.0");
  // Away first: a new hash alone on the same page is not a load, and the
  // app reopened from the bot is a page loaded afresh.
  await phone.page.goto("about:blank");
  await phone.page.goto(`${BASE}/#${hash}`, { waitUntil: "load" });
  return phone.page.evaluate(() =>
    [...document.scripts].map((s) => s.src.replace(location.origin, "")).filter(Boolean),
  );
}

const ops = {
  async new({ phone, tg, name, version }) {
    const context = await browser.newContext({
      ...devices["Pixel 7"],
      locale: "uk-UA",
      timezoneId: "Europe/Kyiv",
      ignoreHTTPSErrors: true,
    });
    const page = await context.newPage();
    const p = { context, page, tg, name, version, calls: [], lose: null, console: [] };
    page.on("response", (r) => {
      const u = new URL(r.url());
      if (u.pathname.startsWith("/api/"))
        p.calls.push(`${r.request().method()} ${u.pathname} ${r.status()}`);
    });
    page.on("requestfailed", (r) => {
      const u = new URL(r.url());
      if (u.pathname.startsWith("/api/"))
        p.calls.push(`${r.method()} ${u.pathname} failed (${r.failure()?.errorText})`);
    });
    page.on("console", (m) => {
      if (m.type() === "error") p.console.push(m.text().slice(0, 300));
    });
    page.on("dialog", (d) => d.accept());
    phones.set(phone, p);
    return true;
  },
  // The app opened from the bot: a fresh load, the phone's storage kept.
  async open({ phone }) {
    return open(phones.get(phone));
  },
  async click({ phone, loc, timeout = 15000 }) {
    await locate(phones.get(phone).page, loc).click({ timeout });
    return true;
  },
  async check({ phone, loc, timeout = 15000 }) {
    await locate(phones.get(phone).page, loc).check({ timeout });
    return true;
  },
  async fill({ phone, loc, text, timeout = 15000 }) {
    await locate(phones.get(phone).page, loc).fill(text, { timeout });
    return true;
  },
  async press({ phone, loc, key, timeout = 15000 }) {
    await locate(phones.get(phone).page, loc).press(key, { timeout });
    return true;
  },
  // Waits until it is visible; false once `timeout` passes.
  async visible({ phone, loc, timeout = 15000 }) {
    return locate(phones.get(phone).page, loc)
      .first()
      .waitFor({ state: "visible", timeout })
      .then(() => true, () => false);
  },
  async gone({ phone, loc, timeout = 15000 }) {
    return locate(phones.get(phone).page, loc)
      .first()
      .waitFor({ state: "hidden", timeout })
      .then(() => true, () => false);
  },
  async count({ phone, loc }) {
    return locate(phones.get(phone).page, loc).count();
  },
  async aria({ phone, loc }) {
    return locate(phones.get(phone).page, loc).first().ariaSnapshot();
  },
  async text({ phone, loc }) {
    return locate(phones.get(phone).page, loc).first().innerText();
  },
  async attr({ phone, loc, name }) {
    return locate(phones.get(phone).page, loc).first().getAttribute(name);
  },
  async offline({ phone, on }) {
    await phones.get(phone).context.setOffline(Boolean(on));
    return true;
  },
  // What the phone keeps: its localStorage, the app's keys.
  async storage({ phone }) {
    return phones.get(phone).page.evaluate(() =>
      Object.fromEntries(
        Object.keys(localStorage)
          .filter((k) => k.startsWith("birka:"))
          .map((k) => [k, localStorage.getItem(k)]),
      ),
    );
  },
  // The API calls since the last time asked.
  async calls({ phone }) {
    const p = phones.get(phone);
    return p.calls.splice(0);
  },
  async errors({ phone }) {
    return phones.get(phone).console.splice(0);
  },
  // The next request matching `path` (a POST) reaches the server, and its
  // answer is lost on the way back, as on a phone whose network drops.
  async lose({ phone, path }) {
    const p = phones.get(phone);
    p.lost = null;
    let armed = true;
    await p.page.route(`**${path}`, async (route) => {
      if (!armed || route.request().method() !== "POST") return route.fallback();
      armed = false;
      try {
        const answer = await route.fetch();
        p.lost = { status: answer.status(), body: (await answer.text()).slice(0, 400) };
        await route.abort("internetdisconnected");
      } catch (error) {
        p.lost = { error: String(error).slice(0, 400) };
      }
    });
    return true;
  },
  async lost({ phone }) {
    return phones.get(phone).lost ?? null;
  },
  async eval({ phone, js }) {
    return phones.get(phone).page.evaluate(js);
  },
  async quit() {
    setTimeout(async () => {
      await browser.close();
      process.exit(0);
    }, 50);
    return true;
  },
};

http
  .createServer((req, res) => {
    let body = "";
    req.on("data", (c) => (body += c));
    req.on("end", async () => {
      let answer;
      try {
        const command = JSON.parse(body);
        const op = ops[command.op];
        if (!op) throw new Error(`no such op: ${command.op}`);
        answer = { ok: true, value: await op(command) };
      } catch (error) {
        // The error's message alone, never its stack.
        const said = error instanceof Error ? error.message : "the op failed";
        answer = { ok: false, error: said.slice(0, 2000) };
      }
      res.setHeader("content-type", "application/json");
      res.end(JSON.stringify(answer));
    });
  })
  .listen(PORT, "127.0.0.1", () => console.log(`phones on ${PORT}`));
