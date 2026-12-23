/**
 * A tap presses what the finger came down on (2026-12-23).
 *
 * An answer that comes while a finger is down can move the page under it. A
 * phone then gives the tap to whatever stands there as the finger goes up:
 * on Android the button beside — another size, another warehouse —, on an
 * iPhone and under a mouse nothing at all. So the button the finger came
 * down on is remembered, and if the page has moved it away by the time the
 * finger is up, it is the one pressed, once, and no other.
 *
 * A finger that slid off or was held down long presses nothing on a page
 * that moved, neither. One that scrolled is the phone's to judge, and so is
 * a key.
 */

/** What a finger presses. */
const PRESSED =
  'button, a[href], summary, label, input, select, textarea, [role="button"]';
/** A finger that went further slid off (px). */
const SLID = 10;
/** A finger down longer holds, not taps: a phone gives no tap for it (ms). */
const HELD = 500;
/** How long after the finger is up the phone may still give its tap (ms). */
const STILL_COMING = 400;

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

function pressedOn(target: EventTarget | null): HTMLElement | null {
  return target instanceof Element
    ? target.closest<HTMLElement>(PRESSED)
    : null;
}

function nameOf(element: Element): string {
  return `${element.tagName} ${element.getAttribute("aria-label") ?? element.textContent}`;
}

/** The tap is the phone's to give: what was pressed is under it still, or
 * the page has not moved it. */
function stands(press: Press, here: EventTarget | null): boolean {
  const { on } = press;
  // Drawn anew in its place, it is the same button to a finger.
  if (!on.isConnected) {
    const now = pressedOn(here);
    return now !== null && nameOf(now) === press.name;
  }
  if (here instanceof Node && on.contains(here)) return true;
  const now = on.getBoundingClientRect();
  return (
    Math.abs(now.top - press.top) < 1 && Math.abs(now.left - press.left) < 1
  );
}

function give({ on, x, y }: Press): void {
  // Gone, hidden or held meanwhile: nothing is pressed, and no other is.
  if (
    !on.isConnected ||
    on.getClientRects().length === 0 ||
    on.matches(':disabled, [aria-disabled="true"]')
  )
    return;
  if (on.matches("select, textarea, input:not([type=checkbox], [type=radio])"))
    on.focus();
  else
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
      up = null;
      given = -Infinity;
      const on =
        event.isPrimary && event.button === 0 ? pressedOn(event.target) : null;
      if (on === null) {
        down = null;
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
  window.addEventListener("scroll", forget, { capture: true, passive: true });
  window.addEventListener(
    "pointerup",
    (event) => {
      const press = down;
      down = null;
      if (press === null || event.pointerId !== press.pointer) return;
      const spoilt =
        event.timeStamp - press.at > HELD ||
        Math.hypot(event.clientX - press.x, event.clientY - press.y) > SLID;
      if (
        stands(press, document.elementFromPoint(event.clientX, event.clientY))
      ) {
        up = { ...press, at: event.timeStamp, spoilt };
        return;
      }
      if (!spoilt) give(press);
      given = performance.now() + STILL_COMING;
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
      const moved =
        press !== null &&
        event.timeStamp - press.at < STILL_COMING &&
        !stands(press, event.target);
      if (!late && !moved) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      if (moved && !press.spoilt) give(press);
    },
    true,
  );
}
