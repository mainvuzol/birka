import { createRequire } from "node:module"; import { createServer } from "node:http";
const require = createRequire(new URL("../../../frontend/package.json", import.meta.url)); const { chromium, webkit } = require("@playwright/test");
const s = createServer((q, r) => { if (q.url === "/") { r.writeHead(200, { "content-type": "text/html" }); r.end("x"); } else if (q.url === "/half") { r.writeHead(200, { "content-type": "application/json" }); r.write('{"a":'); } }); await new Promise((d) => s.listen(0, "127.0.0.1", d));
for (const e of [chromium, webkit]) { const b = await e.launch(); const p = await b.newPage(); await p.goto(`http://127.0.0.1:${s.address().port}/`);
  console.log(e.name(), b.version(), await p.evaluate(async () => { const out = {}; const say = (x) => `${x.name}: ${x.message}`;
    const l = AbortSignal.timeout(300); out.silent = await fetch("/never", { signal: l }).then(() => "ok", say); out.aborted = l.aborted; out.reason = say(l.reason);
    out.half = await fetch("/half", { signal: AbortSignal.timeout(300) }).then((r) => r.json()).then(() => "ok", say);
    const c = new AbortController(); setTimeout(() => c.abort(new DOMException("The operation timed out.", "TimeoutError")), 300); out.byHand = await fetch("/never", { signal: c.signal }).then(() => "ok", say); return out; })); await b.close(); } s.close(); s.closeAllConnections();
