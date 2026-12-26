import { defineConfig } from "vite";
import type { Plugin } from "vite";
import react from "@vitejs/plugin-react";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { fileURLToPath, URL } from "node:url";

/**
 * The page as it opens on a slow line (2026-12-23).
 *
 * `src/start.js`, which speaks before the app's code, is copied beside the
 * bundle as it stands, under a name of its content: a phone keeps it as it
 * keeps the rest, and a later open asks for nothing but the page.
 *
 * The app's styles come for no screen at first (`media`): meant for this one
 * they hold everything drawn until they are here, and a slow line showed an
 * empty screen for seconds. The app puts them on before it draws itself
 * (src/main.tsx).
 *
 * The app's own script and styles stand at the page's end, after `start.js`
 * (2026-12-26). The build puts them in the head; there `start.js` had to come
 * before them to hear them fail, and so before the page's own words, which
 * then waited for it: a cold open on a slow line stood white. Asked for from
 * the head all the same (`preload`), so neither comes later than it did.
 */
function slowLine(): Plugin {
  const source = readFileSync(new URL("./src/start.js", import.meta.url));
  const hash = createHash("sha256").update(source).digest("hex").slice(0, 8);
  const start = `assets/start-${hash}.js`;
  return {
    name: "birka-slow-line",
    apply: "build",
    generateBundle() {
      this.emitFile({ type: "asset", fileName: start, source });
    },
    transformIndexHtml: {
      order: "post",
      handler(html) {
        const own: string[] = [];
        const asked: string[] = [];
        const page = html
          .replace(
            /^[ \t]*<link rel="stylesheet"[^>]*href="([^"]+)"[^>]*>\n/m,
            (tag: string, href: string) => {
              own.push(tag);
              asked.push(
                `    <link rel="preload" as="style" crossorigin href="${href}">\n`,
              );
              return "";
            },
          )
          .replace(
            /^[ \t]*<script type="module"[^>]*src="([^"]+)"[^>]*><\/script>\n/m,
            (tag: string, src: string) => {
              own.push(tag);
              asked.push(
                `    <link rel="modulepreload" crossorigin href="${src}">\n`,
              );
              return "";
            },
          );
        if (own.length !== 2)
          throw new Error("the built page's own script or styles not found");
        return page
          .replace("  </head>", `${asked.join("")}  </head>`)
          .replace("  </body>", `${own.join("")}  </body>`)
          .replace("/src/start.js", `/${start}`)
          .replace('<link rel="stylesheet"', '$& media="not all"');
      },
    },
  };
}

export default defineConfig({
  plugins: [react(), slowLine()],
  // The build's version, passed to the image build as `BIRKA_RELEASE` (the
  // git commit). Declared in src/release.d.ts.
  define: {
    __BIRKA_RELEASE__: JSON.stringify(process.env.BIRKA_RELEASE ?? "dev"),
  },
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
  },
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: process.env.BIRKA_DEV_API_URL ?? "http://127.0.0.1:8000",
      },
    },
  },
  build: {
    outDir: "dist",
    // The oldest phones served: every iPhone Telegram runs on, once updated
    // (a 6s stops at iOS 15.8), and Android from 5 with its WebView. Vite's
    // own default is iOS 16.4 and Chrome 111. `src/start.js` tells an
    // older one why it stays closed.
    target: ["ios15.4", "safari15.4", "chrome93"],
    // No source maps: served from the public domain they would hand anyone
    // the app's whole source with its comments, and no error tracker reads
    // them.
    sourcemap: false,
    rolldownOptions: {
      output: {
        // The libraries (React, TanStack Query, zustand, the Telegram SDK)
        // in a file of their own, so the app's code alone stays under the
        // 500 kB warning, the icon set («Усе на бірці», P0-1) in another,
        // and the design's parts every screen draws (P0-2) in a third —
        // each of them importing nothing of the app's, so no file waits on
        // another in a circle. Rolldown puts its own small runtime in a
        // fifth.
        // The page names all of them and they load at start, as one file
        // did: no screen loads later, so none can fail to load on its own.
        // The image keeps every file the page names for a month after it is
        // replaced (frontend/Dockerfile).
        codeSplitting: {
          groups: [
            { name: "vendor", test: /[\\/]node_modules[\\/]/ },
            { name: "icons", test: /[\\/]src[\\/]shared[\\/]icons\.ts$/ },
            {
              name: "parts",
              test: /[\\/]src[\\/]shared[\\/](Banner|Eyelet|Icon|Sending|Sum)\.tsx$/,
            },
          ],
        },
      },
    },
  },
});
