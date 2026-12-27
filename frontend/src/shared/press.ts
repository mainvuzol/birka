/**
 * A tap presses what the finger came down on (2026-12-23; tried with real
 * touches on Android and an iPhone's simulator, 2026-12-25).
 *
 * An answer that comes while a finger is down can move the page under it. A
 * phone then gives the tap to whatever stands there as the finger goes up:
 * on Android the button beside — another size, another warehouse —, on an
 * iPhone and under a mouse nothing at all. So the button the finger came
 * down on is remembered, and if the page has moved it away by the time the
 * finger is up, it is the one pressed, once, and no other.
 *
 * Nor is a tap lost to what is drawn over the button meanwhile: on Android
 * the menu came back over it as the search let the keyboard go.
 * And a finger that came down on nothing presses nothing, whatever arrives
 * under it.
 *
 * A finger that slid off or was held down long presses nothing on a page
 * that moved, neither. One that scrolled is the phone's to judge, and so is
 * a key.
 */

/** What a finger presses. */
const PRESSED =
  'button, a[href], summary, label, input, select, textarea, [role="button"]';
/** What opens a list or a calendar of the phone's own. */
const PICKS = 'select, input:is([type="date"], [type="time"])';
/** A finger that went further slid off (px). */
const SLID = 10;
/** A finger down longer holds, not taps: a phone gives no tap for it (ms). */
const HELD = 500;
/** How long after the finger is up the phone may still give its tap (ms). */
const STILL_COMING = 400;
/** A page that scrolled this lately is running still: a finger stops it, and
 * presses nothing (ms). */
const RUNNING = 100;

interface Press {
  on: HTMLElement;
  name: string;
  pointer: number;
  x: number;
  y: number;
  top: number;
  left: number;
  at: number;
  /** Slid or held: no tap of its own. */
  spoilt: boolean;
}

let down: Press | null = null;
/** The finger up, its tap not come yet. */
let up: Press | null = null;
/** Pressed here already: the phone's own tap for it is let go until then. */
let given = -Infinity;
/** When a finger came down where there was nothing to press. */
let bare = -Infinity;
let scrolled = -Infinity;

function pressedOn(target: EventTarget | null): HTMLElement | null {
  return target instanceof Element
    ? target.closest<HTMLElement>(PRESSED)
    : null;
}

function nameOf(element: Element): string {
  return `${element.tagName} ${element.getAttribute("aria-label") ?? element.textContent}`;
}

interface Point {
  clientX: number;
  clientY: number;
}

function within(on: Element, { clientX: x, clientY: y }: Point): boolean {
  return [...on.getClientRects()].some(
    (box) => x >= box.left && x < box.right && y >= box.top && y < box.bottom,
  );
}

/** The tap is the phone's to give: what was pressed is under it still, or
 * the page has neither moved nor covered it. */
function stands(
  press: Press,
  here: EventTarget | null,
  finger: Point,
): boolean {
  const { on } = press;
  // Drawn anew in its place, it is the same button to a finger.
  if (!on.isConnected) {
    const now = pressedOn(here);
    return now !== null && nameOf(now) === press.name;
  }
  if (here instanceof Node && on.contains(here)) return true;
  const now = on.getBoundingClientRect();
  return (
    Math.abs(now.top - press.top) < 1 &&
    Math.abs(now.left - press.left) < 1 &&
    !within(on, finger)
  );
}

/** A button under a finger that came down on none: it was not there then. A
 * near miss is the phone's to judge, and may be the button beside. */
function arrived(event: MouseEvent): boolean {
  if (event.timeStamp - bare > HELD + STILL_COMING) return false;
  const on = pressedOn(event.target);
  return on !== null && within(on, event);
}

function give({ on, x, y }: Press): void {
  // Gone, hidden, held or behind a sheet meanwhile: nothing is pressed, and
  // no other is.
  if (
    !on.isConnected ||
    on.getClientRects().length === 0 ||
    on.matches(':disabled, [aria-disabled="true"]') ||
    on.closest("[inert]") !== null
  )
    return;
  if (
    on.matches("select, textarea, input:not([type=checkbox], [type=radio])")
  ) {
    on.focus();
    if (!on.matches(PICKS)) return;
    try {
      // eslint-disable-next-line no-restricted-properties -- asked by trying: the `catch` below is the phone that has none.
      (on as HTMLInputElement).showPicker();
    } catch {
      // An older phone cannot be asked: the next tap opens it.
    }
  } else
    on.dispatchEvent(
      new MouseEvent("click", {
        bubbles: true,
        cancelable: true,
        composed: true,
        view: window,
        // A finger's tap, not a key's press (0): the rules that let a
        // carried tap go see it as one.
        detail: 1,
        clientX: x,
        clientY: y,
      }),
    );
}

export function steadyPresses(): void {
  const forget = (): void => {
    down = null;
  };
  window.addEventListener(
    "pointerdown",
    (event) => {
      down = null;
      up = null;
      given = -Infinity;
      bare = -Infinity;
      if (
        !event.isPrimary ||
        event.button !== 0 ||
        event.timeStamp - scrolled < RUNNING
      )
        return;
      const on = pressedOn(event.target);
      if (on === null) {
        bare = event.timeStamp;
        return;
      }
      const { top, left } = on.getBoundingClientRect();
      down = {
        on,
        name: nameOf(on),
        pointer: event.pointerId,
        x: event.clientX,
        y: event.clientY,
        top,
        left,
        at: event.timeStamp,
        spoilt: false,
      };
    },
    true,
  );
  window.addEventListener("pointercancel", forget, true);
  // eslint-disable-next-line no-restricted-syntax -- a mouse's wheel, which an iPhone never sends: a finger's scroll is `pointercancel` above.
  window.addEventListener("wheel", forget, { capture: true, passive: true });
  // A finger's own scroll cancels its press: one that comes without that is
  // the app's, and moves the page as an answer does.
  window.addEventListener(
    "scroll",
    (event) => {
      scrolled = event.timeStamp;
    },
    { capture: true, passive: true },
  );
  window.addEventListener(
    "pointerup",
    (event) => {
      const press = down;
      down = null;
      if (press === null || event.pointerId !== press.pointer) return;
      const spoilt =
        event.timeStamp - press.at > HELD ||
        Math.hypot(event.clientX - press.x, event.clientY - press.y) > SLID;
      const here = document.elementFromPoint(event.clientX, event.clientY);
      if (stands(press, here, event)) {
        up = { ...press, at: event.timeStamp, spoilt };
        return;
      }
      if (!spoilt) give(press);
      given = performance.now() + STILL_COMING;
    },
    true,
  );
  // Before its tap the phone puts the cursor where the finger went up: in
  // the button beside, out of the field just pressed (seen on Android).
  window.addEventListener(
    "mousedown",
    (event) => {
      if (!event.isTrusted) return;
      if (
        performance.now() >= given &&
        (up === null || stands(up, event.target, event)) &&
        !arrived(event)
      )
        return;
      event.preventDefault();
      event.stopImmediatePropagation();
    },
    true,
  );
  window.addEventListener(
    "click",
    (event) => {
      if (!event.isTrusted || event.detail === 0) return;
      const press = up;
      up = null;
      const late = performance.now() < given;
      given = -Infinity;
      const came = arrived(event);
      bare = -Infinity;
      const moved =
        press !== null &&
        event.timeStamp - press.at < STILL_COMING &&
        !stands(press, event.target, event);
      if (!late && !moved && !came) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      if (moved && !press.spoilt) give(press);
    },
    true,
  );
}
