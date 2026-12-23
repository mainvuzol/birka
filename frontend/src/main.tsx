/**
 * Mini App entry point.
 *
 * Seller order flows share one in-memory server-state cache.
 * Telegram bindings stay behind `shared/telegram` so the rest of the app never
 * imports the SDK directly.
 *
 * A screen that breaks shows «Щось пішло не так» instead of a blank page, and
 * a short note of it goes to the server's log (owner decision, 2026-10-03).
 */
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

/*
 * A read never sits paused (ADR-0013 §4.1). TanStack's default network mode
 * holds a query silently while the phone says it is offline, and
 * «Повторити» then does nothing visible; with "always" it runs, fails, and
 * says the server does not answer. That mode turns reading again on
 * reconnection off unless it is written out: written, every stale read —
 * one that failed with nothing to show among them — is read again when the
 * phone is back online, the till's list and a failed sign-in too.
 */
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: false,
      refetchOnWindowFocus: true,
      networkMode: "always",
      refetchOnReconnect: true,
    },
  },
});

import { App } from "@/App";
import { CrashBoundary } from "@/shared/CrashScreen";
import { steadyPresses } from "@/shared/press";
import { noteUnhandledErrors } from "@/shared/report";
import { applyLaunchTheme } from "@/shared/telegram";

noteUnhandledErrors();
applyLaunchTheme();
steadyPresses();

const container = document.getElementById("root");
if (!container) {
  throw new Error("Root container is missing from index.html");
}

const root = createRoot(container);
const open = (): void => {
  root.render(
    <StrictMode>
      <CrashBoundary>
        <QueryClientProvider client={queryClient}>
          <App />
        </QueryClientProvider>
      </CrashBoundary>
    </StrictMode>,
  );
};

// The built page brings the styles for no screen, so that its own words are
// drawn meanwhile (vite.config.ts): put on here, the app never drawn without
// them. The development server has none in the page: it opens at once.
const styles = document.querySelector<HTMLLinkElement>(
  'link[rel="stylesheet"][media="not all"]',
);
const dressed = (): void => {
  if (styles) styles.media = "all";
  open();
};
/** Here already: a file that failed leaves a sheet too, but without a rule in
 * it, or shut. The page says that one itself, and the app stays closed. */
const came = (link: HTMLLinkElement): boolean => {
  try {
    return (link.sheet?.cssRules.length ?? 0) > 0;
  } catch {
    return false;
  }
};
// On a phone too old for it the page's own words stay (src/start.js): the app
// would open there and break at one screen or another.
if (!document.documentElement.dataset.start?.startsWith("old")) {
  if (styles === null || came(styles)) dressed();
  else styles.addEventListener("load", dressed, { once: true });
}
