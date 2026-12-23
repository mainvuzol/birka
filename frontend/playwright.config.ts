import { defineConfig, devices } from "@playwright/test";
import { shardMatch } from "./e2e/sharding";

// BIRKA_E2E_SHARD=I/N: only the spec files of part I of N (e2e/sharding.ts),
// as each of CI's e2e jobs runs them.
const shard = process.env.BIRKA_E2E_SHARD;

// BIRKA_E2E_ENGINE=webkit: the journeys as an iPhone runs them, in Safari's
// engine — Telegram's on an iPhone and on a Mac. Chrome's by default, as on
// Android and in Telegram on Windows.
const iphone = process.env.BIRKA_E2E_ENGINE === "webkit";

export default defineConfig({
  testDir: "./e2e",
  ...(shard ? { testMatch: shardMatch(shard) } : {}),
  workers: 1,
  timeout: 30000,
  use: { baseURL: "http://127.0.0.1:5178", trace: "retain-on-failure" },
  projects: [
    iphone
      ? { name: "mobile-webkit", use: { ...devices["iPhone 15"] } }
      : { name: "mobile-chromium", use: { ...devices["Pixel 7"] } },
  ],
  webServer: [
    {
      command: "npm run dev -- --host 127.0.0.1 --port 5178 --strictPort",
      url: "http://127.0.0.1:5178",
      reuseExistingServer: false,
      env: { BIRKA_DEV_API_URL: "http://127.0.0.1:58042" },
    },
    {
      // The bundle as the server's image builds it, for the journey that
      // loads it under the server's own policy (e2e/csp.spec.ts). The
      // preview sends `/api` where the development server does.
      command:
        "npx vite build --logLevel warn && npx vite preview --host 127.0.0.1 --port 5179 --strictPort",
      url: "http://127.0.0.1:5179",
      reuseExistingServer: false,
      env: { BIRKA_DEV_API_URL: "http://127.0.0.1:58042" },
    },
  ],
});
