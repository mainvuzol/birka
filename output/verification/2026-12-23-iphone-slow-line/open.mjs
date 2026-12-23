// node open.mjs <dist> <plain|br> [cached]: opens the built app on slow lines, as Chrome throttles them.
import { createServer } from "node:http"; import { readFileSync, existsSync } from "node:fs"; import { extname, join } from "node:path"; import { gzipSync, brotliCompressSync } from "node:zlib"; import { createRequire } from "node:module";
const require = createRequire(new URL("../../../frontend/package.json", import.meta.url)); const { chromium, devices } = require("@playwright/test");
const [dist, how] = process.argv.slice(2); const br = how === "br";
const types = { ".js": "text/javascript", ".css": "text/css", ".html": "text/html; charset=utf-8", ".woff2": "font/woff2" }; const packed = new Map(); let sent = 0;
const server = createServer((req, res) => { const path = new URL(req.url, "http://x").pathname;
  if (path.startsWith("/api/")) { res.writeHead(401, { "content-type": "application/json" }); res.end("{}"); return; }
  const file = path === "/" ? "/index.html" : path; const full = join(dist, file); if (!existsSync(full)) { res.writeHead(404); res.end(); return; }
  if (!packed.has(file)) { const raw = readFileSync(full); const e = extname(file); packed.set(file, e === ".woff2" ? [raw, null] : br && e !== ".html" ? [brotliCompressSync(raw), "br"] : [gzipSync(raw, { level: 5 }), "gzip"]); }
  const [body, enc] = packed.get(file); sent += body.length;
  res.writeHead(200, { "content-type": types[extname(file)], ...(enc ? { "content-encoding": enc } : {}), "content-length": body.length, "cache-control": file.startsWith("/assets/") ? "public, max-age=31536000, immutable" : "no-cache" }); res.end(body); });
await new Promise((d) => server.listen(0, "127.0.0.1", d)); const url = `http://127.0.0.1:${server.address().port}/`;
for (const f of ["/", ...readFileSync(join(dist, "index.html"), "utf8").match(/\/assets\/[^"]+/g)]) await fetch(url + f.slice(1));
const lines = [["4G 9 Mbit/s", 9e6, 60], ["3G 1.6 Mbit/s", 1.6e6, 150], ["weak 3G 400 kbit/s", 400e3, 400], ["EDGE 200 kbit/s", 200e3, 500], ["EDGE 120 kbit/s", 120e3, 600]];
const one = async ([name, bits, rtt]) => { const browser = await chromium.launch(); const context = await browser.newContext({ ...devices["Pixel 7"] }); const page = await context.newPage(); const cdp = await context.newCDPSession(page);
  await cdp.send("Network.enable"); await cdp.send("Network.emulateNetworkConditions", { offline: false, latency: rtt, downloadThroughput: bits / 8, uploadThroughput: bits / 16 }); await cdp.send("Emulation.setCPUThrottlingRate", { rate: 4 });
  await page.addInitScript(() => { const at = {}; window.at = at; const look = () => { const now = Math.round(performance.now()); const box = document.querySelector(".not-loaded"); const root = document.getElementById("root");
      const seen = (q) => { const n = document.querySelector(q); return n && n.getClientRects().length > 0 && getComputedStyle(n).visibility === "visible"; };
      if (root && box) { if (seen(".loading") && !at.loading) at.loading = now; if (seen(".not-loaded-paper") && !at.alarm) at.alarm = now; }
      if (root && !box && root.childElementCount > 0) { at.app = now; return; } requestAnimationFrame(look); }; requestAnimationFrame(look); });
  const t = Date.now(); await page.goto(url, { waitUntil: "commit", timeout: 120000 }); await page.waitForFunction(() => window.at?.app, null, { timeout: 120000 });
  const first = await page.evaluate(() => ({ ...window.at, paint: Math.round(performance.getEntriesByName("first-contentful-paint")[0]?.startTime ?? -1), kb: Math.round(performance.getEntriesByType("resource").reduce((n, r) => n + r.transferSize, 0) / 1000) }));
  await page.goto("about:blank"); await page.goto(url, { waitUntil: "commit" }); await page.waitForFunction(() => window.at?.app, null, { timeout: 120000 }); const again = await page.evaluate(() => window.at.app);
  await browser.close(); return { line: name, "app drawn, s": first.app / 1000, "«server» words, s": first.alarm ? first.alarm / 1000 : "—", "«loading», s": first.loading ? first.loading / 1000 : "—", kB: first.kb, "second open, s": again / 1000 }; };
const out = []; for (const line of lines) out.push(await one(line)); console.table(out); server.close();
