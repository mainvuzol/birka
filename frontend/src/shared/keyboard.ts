import { useSyncExternalStore } from "react";

/** A field the phone's keyboard opens for. The app's keypad does not. */
export function typing(element: Element | null): boolean {
  if (element instanceof HTMLTextAreaElement) return true;
  if (!(element instanceof HTMLInputElement)) return false;
  if (element.inputMode === "none") return false;
  return !["checkbox", "radio", "button", "submit", "reset", "range"].includes(
    element.type,
  );
}

/** How much shorter than the screen the visible part must be before the
 * keyboard is taken to be up: more than a browser's own bars, less than any
 * phone's keyboard. */
const KEYBOARD = 150;

let watching = false;
let up = false;
/** The height with no keyboard, and the width it was measured at. */
let free = 0;
let width = 0;
/** What Telegram last said its window for the app is: on an iPhone it says
 * so as the keyboard starts, and cuts the page 0.4 s later. */
let said = Infinity;
/** Told as the keyboard comes and goes. */
const listeners = new Set<() => void>();

function seen(): number {
  const view = window.visualViewport;
  return Math.min(said, view ? view.height * view.scale : window.innerHeight);
}

/**
 * The phone's keyboard is up: a field it opens for has the focus, and the
 * visible part of the screen, unzoomed, is shorter by a keyboard's height
 * than it was while no such field had the focus — measured afresh each
 * time none has, so a window made shorter, or turned, is the new measure. A
 * cursor put in the till's search as it opens, with no keyboard, keeps the
 * menu (spec §6.2; review, 2026-10-29).
 */
function check(event?: Event | "said"): void {
  const now = seen();
  const typed = typing(document.activeElement);
  if (window.innerWidth !== width) {
    // Turned: while typing, no height to go by but the screen's own.
    width = window.innerWidth;
    free = typed ? Math.max(now, window.innerHeight) : now;
  } else if (!typed && (event === "said" || event?.type === "resize")) {
    // A window made shorter, or the keyboard gone: the new measure.
    free = now;
  } else if (!typed) {
    // The focus let go while the keyboard is still closing.
    free = Math.max(free, now);
  }
  const was = up;
  up = typed && free - now > KEYBOARD;
  if (up !== was) for (const tell of [...listeners]) tell();
  settle(now);
}

/** The field last shown over the keyboard, and the height it was shown in. */
let shown: Element | null = null;
let shownIn = 0;
let late: number | undefined;
/** A finger has scrolled since: the page is left to it. */
let moved = false;
/** Where the page stood as the keyboard came. */
let pageAt = 0;

/**
 * What is typed stays in sight (2026-12-23). Telegram on an iPhone cuts the
 * page by the keyboard and leaves the field just above it: a search with its
 * answers under the keyboard, another field under the screen's dock; and in
 * a sheet it scrolls the page behind instead. So as the keyboard comes, or
 * the cursor goes to another field, the page brings the field in sight
 * itself, and a search once more as its answers make the page longer: until
 * then a short page has nowhere to scroll — never against a finger that has
 * scrolled since.
 */
function settle(now: number): void {
  const field = document.activeElement;
  if (!up || !field) {
    shown = null;
    window.clearTimeout(late);
    return;
  }
  if (field === shown && now === shownIn) return;
  if (shown === null) pageAt = window.scrollY;
  shown = field;
  shownIn = now;
  moved = false;
  show(field);
  // Telegram's own scroll to the field ends after the page is cut.
  window.clearTimeout(late);
  late = window.setTimeout(() => {
    if (moved || field !== shown) return;
    // A sheet's page stays where it was left.
    if (field.closest("[role=dialog]"))
      window.scrollTo({ top: pageAt, behavior: "instant" });
    show(field);
  }, 500);
}

/** A page's own search: what it finds is drawn under it. */
function searching(field: Element): boolean {
  return (
    field instanceof HTMLInputElement &&
    field.type === "search" &&
    !field.closest("[role=dialog]")
  );
}

function show(field: Element): void {
  if (searching(field)) {
    // To the top: what is found comes under it. The till's sticks there, so
    // its place is read off what follows it, and said whole: Telegram's own
    // scroll may be under way.
    const held = field.closest(".find.sticky");
    const after = held?.nextElementSibling;
    const top =
      held && after
        ? after.getBoundingClientRect().top - held.getBoundingClientRect().height
        : field.getBoundingClientRect().top - 8;
    window.scrollTo({ top: window.scrollY + top, behavior: "instant" });
  } else
    (field.closest("label") ?? field).scrollIntoView({
      block: "nearest",
      behavior: "instant",
    });
}

function watch(): void {
  if (watching) return;
  watching = true;
  width = window.innerWidth;
  free = seen();
  window.visualViewport?.addEventListener("resize", check);
  window.addEventListener("resize", check);
  document.addEventListener("focusin", check);
  document.addEventListener("focusout", check);
  document.addEventListener(
    "touchmove",
    () => {
      moved = true;
    },
    { passive: true },
  );
  new ResizeObserver(() => {
    if (shown && !moved && searching(shown)) show(shown);
  }).observe(document.body);
}

function listen(tell: () => void): () => void {
  watch();
  listeners.add(tell);
  return () => {
    listeners.delete(tell);
  };
}

export function useKeyboardUp(): boolean {
  return useSyncExternalStore(listen, () => up);
}

/** Telegram's window for the app is this high now. Answers whether that is
 * the keyboard's doing: Telegram calls it steady all the same. */
export function telegramHeight(height: number): boolean {
  watch();
  said = height;
  check("said");
  return up;
}
