/**
 * Beside each script and style of the bundle, the same packed by Brotli as
 * small as it goes: a phone's first open brings a fifth less than Caddy's own
 * gzip would send (2026-12-23). Too slow to do at every answer, so done once,
 * as the server's image is built (Dockerfile); Caddy sends the `.br` to
 * whoever takes it and packs by gzip for the rest (infra/Caddyfile).
 *
 * node scripts/pack.mjs dist
 */
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { brotliCompressSync, constants } from "node:zlib";
import process from "node:process";

const assets = join(process.argv[2] ?? "dist", "assets");
const files = readdirSync(assets).filter((name) => /\.(js|css)$/.test(name));
if (files.length === 0) throw new Error(`nothing to pack in ${assets}`);
for (const name of files) {
  const whole = readFileSync(join(assets, name));
  writeFileSync(
    join(assets, `${name}.br`),
    brotliCompressSync(whole, {
      params: {
        [constants.BROTLI_PARAM_QUALITY]: constants.BROTLI_MAX_QUALITY,
        [constants.BROTLI_PARAM_SIZE_HINT]: whole.length,
      },
    }),
  );
}
