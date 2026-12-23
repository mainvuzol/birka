// The owner's «Сьогодні» on slow lines, over HTTP/2 as Caddy speaks it. The
// line is slowed byte by byte, both ways: Chrome's own throttling bills every
// small answer as a whole packet, and showed 38 of them two to three times
// slower than they are.
//
//   openssl req -x509 -newkey rsa:2048 -nodes -keyout h2.key -out h2.crt -days 2 -subj /CN=127.0.0.1
//   node day.mjs <built app> <telegram id of an owner of the test shop> <store's button> <seconds at the door>
//
// The test API listens on 58042 (backend/scripts/seed_orders_e2e.py).
import { createHmac } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { request } from "node:http";
import { createSecureServer } from "node:http2";
import { createRequire } from "node:module";
import net from "node:net";
import { extname, join } from "node:path";
import { brotliCompressSync, gzipSync } from "node:zlib";

const { chromium } = createRequire(new URL("../../../frontend/", import.meta.url))("@playwright/test");
const [dist, who, store, choosing = "2"] = process.argv.slice(2);
const lines = [["1.6 Mbit/s", 1600, 150], ["400 kbit/s", 400, 400], ["200 kbit/s", 200, 500], ["120 kbit/s", 120, 600]];
const types = { ".js": "text/javascript", ".css": "text/css", ".html": "text/html", ".svg": "image/svg+xml", ".woff2": "font/woff2" };

const server = createSecureServer({ key: readFileSync("h2.key"), cert: readFileSync("h2.crt") }, (q, r) => {
  const { pathname } = new URL(q.url, "http://x");
  if (pathname.startsWith("/api/")) {
    const headers = Object.fromEntries(Object.entries(q.headers).filter(([name]) => !name.startsWith(":")));
    q.pipe(request({ host: "127.0.0.1", port: 58042, path: q.url, method: q.method, headers }, (a) => {
      const parts = [];
      a.on("data", (d) => parts.push(d));
      a.on("end", () => {
        const body = gzipSync(Buffer.concat(parts));
        r.writeHead(a.statusCode, { "content-type": a.headers["content-type"] ?? "", "content-encoding": "gzip", "content-length": body.length });
        r.end(body);
      });
    }));
    return;
  }
  const file = join(dist, pathname === "/" ? "index.html" : pathname);
  if (!existsSync(file)) return void r.writeHead(404).end();
  r.writeHead(200, { "content-type": types[extname(file)] ?? "application/octet-stream", "content-encoding": "br", "cache-control": pathname.startsWith("/assets/") ? "public, max-age=31536000, immutable" : "no-cache" });
  r.end(brotliCompressSync(readFileSync(file)));
});
await new Promise((done) => server.listen(0, "127.0.0.1", done));

/** A line of so many kbit/s down, half of it up, and this round trip in ms. */
async function slowed(kbit, trip) {
  const sums = { up: 0, down: 0 };
  const way = (rate, name) => {
    let free = 0;
    const queue = [];
    return (data, give) => {
      for (let i = 0; i < data.length; i += 1400) {
        const piece = data.subarray(i, i + 1400), now = performance.now();
        free = Math.max(free, now) + piece.length / rate;
        sums[name] += piece.length;
        queue.push(() => give(piece));
        setTimeout(() => queue.shift()(), free - now + trip / 2);
      }
    };
  };
  const down = way(kbit / 8, "down"), up = way(kbit / 16, "up");
  const line = net.createServer({ noDelay: true }, (phone) => {
    const far = net.connect({ port: server.address().port, host: "127.0.0.1", noDelay: true });
    for (const end of [phone, far]) end.on("error", () => { phone.destroy(); far.destroy(); });
    phone.on("data", (d) => up(d, (piece) => far.writable && far.write(piece)));
    far.on("data", (d) => down(d, (piece) => phone.writable && phone.write(piece)));
    phone.on("close", () => far.destroy());
    far.on("close", () => phone.destroy());
  });
  await new Promise((done) => line.listen(0, "127.0.0.1", done));
  return { line, sums, port: line.address().port };
}

// Launch data signed with the test shop's token (ci.yml's own).
const fields = new URLSearchParams({ auth_date: String(Math.floor(Date.now() / 1000)), user: JSON.stringify({ id: Number(who), first_name: "Т" }) });
const signed = [...fields].sort(([a], [b]) => a.localeCompare(b)).map(([name, value]) => `${name}=${value}`).join("\n");
fields.set("hash", createHmac("sha256", createHmac("sha256", "WebAppData").update("123456:TEST-TOKEN-not-a-real-secret").digest()).update(signed).digest("hex"));

const browser = await chromium.launch();
const rows = await Promise.all(lines.map(async ([name, kbit, trip]) => {
  const { line, sums, port } = await slowed(kbit, trip);
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, ignoreHTTPSErrors: true });
  const page = await context.newPage();
  const url = `https://127.0.0.1:${port}/#${new URLSearchParams({ tgWebAppData: fields.toString() })}`;
  await page.goto(url);
  await page.getByRole("button", { name: store }).waitFor({ timeout: 90_000 });
  await page.waitForTimeout(3000);
  // Opened again, its files kept on the phone: every day but the first.
  let asked = 0, last = 0;
  page.on("request", (r) => { if (r.url().includes("/api/")) asked += 1; });
  page.on("requestfinished", (r) => { if (r.url().includes("/api/")) last = Date.now(); });
  await page.goto("about:blank");
  await page.goto(url);
  const door = page.getByRole("button", { name: store });
  await door.waitFor({ timeout: 90_000 });
  await page.waitForTimeout(Number(choosing) * 1000);
  const tapped = Date.now(), before = { ...sums };
  await door.click();
  for (let seen = -1; seen !== last;) { seen = last; await page.waitForTimeout(3000); }
  const row = { line: name, "last answer after the tap, s": Math.max(0, (last - tapped) / 1000).toFixed(1), "asked in all": asked, "kB after the tap, up/down": [sums.up - before.up, sums.down - before.down].map((n) => (n / 1024).toFixed(1)).join("/") };
  await context.close();
  line.close();
  return row;
}));
console.table(rows);
await browser.close();
server.close();
