import { useEffect, useId, useRef, useState } from "react";
import type { JSX, PointerEvent, ReactNode, RefObject } from "react";
import { createPortal } from "react-dom";
import { cursorAt } from "./cursor";
import { CARRIED_TAP } from "./panel";
import { TallSheet } from "./tallSheet";
import { addBackWay, showBack } from "./telegram";
import type { BackWay } from "./telegram";

/** How far down the handle is pulled before the sheet closes. */
const PULLED = 80;

/** The sheets open now, the one on top last: a key is that one's alone. */
const open: HTMLElement[] = [];

/** Whether the engine knows `inert`. An Android web view before 102 and
 * iOS 15.4, both served, take the attribute and do nothing by it: on a web
 * view of 95 one Tab from the basket's price put the cursor on the menu
 * behind the sheet (2026-12-26). Read once, before anything is drawn. */
const INERT = "inert" in HTMLElement.prototype;

/**
 * A sheet over the screen (spec §6.29; «Усе на бірці» task list, P0-5): the
 * card rising from the bottom with its handle, the scrim behind, at most
 * 92 % of Telegram's stable height, its inside scrolling. Telegram's
 * «Назад», Escape, a tap on the scrim and the handle pulled down close it,
 * as its own button does; what it shows is kept by the screen, never lost.
 * The screen behind is out of reach while it is open, on an engine without
 * `inert` too. The cursor goes into it, and back where it was once it
 * closes — or to `fallback` when that is gone. Inside, a field shut under
 * it leaves it on the sheet, and Escape is
 * heard wherever it is. `foot` stands under its scrolling inside, always in
 * view; `said`, the id of what it is about, is read with its title. `held`
 * while its send is on its way or kept: Telegram's «Назад» is hidden, as a
 * held «←»'s is. At its full height, whatever is found in it, while what
 * stands inside asks for that (`useTallSheet`).
 */
export function Sheet({
  title,
  close,
  fallback,
  foot,
  said,
  held = false,
  children,
}: {
  /** Its name; the confirmation's carries its sum large («Закрити касу: у
   * касі 5 260,00 грн?», spec S27). */
  title: ReactNode;
  close: () => void;
  fallback?: RefObject<HTMLElement | null>;
  foot?: ReactNode;
  said?: string;
  /** A send on its way, or an operation kept: no way out. */
  held?: boolean;
  children: ReactNode;
}): JSX.Element {
  const titleId = useId();
  const sheet = useRef<HTMLDivElement>(null);
  const [tall, setTall] = useState(false);
  const shut = useRef(close);
  shut.current = close;
  const holds = useRef(held);
  holds.current = held;
  // Telegram's «Назад» closes it while it is open: over the screen's way,
  // whenever that came. Held, it is hidden (review).
  useEffect(() => {
    const way: BackWay = {
      go: () => {
        shut.current();
      },
      get held() {
        return holds.current;
      },
      drawn: () => true,
      over: true,
    };
    return addBackWay(way);
  }, []);
  useEffect(() => {
    showBack();
  }, [held]);
  // No tab, tap or reader gets behind it. Before the cursor's way back
  // below: the screen takes the cursor again only once it is in reach.
  useEffect(() => {
    const node = sheet.current;
    if (node === null) return;
    const root = document.getElementById("root");
    // eslint-disable-next-line no-restricted-syntax -- `INERT` asked above: what follows stands in where an engine takes it and does nothing.
    root?.setAttribute("inert", "");
    open.push(node);
    // Where `inert` does nothing: the reader is kept off the screen by
    // `aria-hidden`, and a cursor that got there — a keyboard's Tab, the
    // «next field» key over a phone's keyboard — is taken back by the sheet
    // on top, as a field shut under it leaves it. A finger is kept off by
    // the scrim and by the tap rule, which goes by the attribute.
    const behind = (event: FocusEvent): void => {
      if (
        open.at(-1) === node &&
        event.target instanceof Node &&
        root?.contains(event.target)
      )
        node.focus({ preventScroll: true });
    };
    if (!INERT) {
      root?.setAttribute("aria-hidden", "true");
      document.addEventListener("focusin", behind);
    }
    // Heard by the page, not by the sheet: the cursor may be nowhere (a
    // send on its way shuts the field it was in), and Escape did nothing
    // then (2026-12-23).
    const escape = (event: KeyboardEvent): void => {
      if (event.key !== "Escape" || open.at(-1) !== node) return;
      event.stopPropagation();
      shut.current();
    };
    document.addEventListener("keydown", escape);
    // Lost with a field shut or a step gone: on the sheet, so the next Tab
    // goes on inside it, never from the page's start.
    const kept = new MutationObserver(() => {
      const at = document.activeElement;
      const lost =
        at === null ||
        at === document.body ||
        (node.contains(at) && at.matches(":disabled"));
      if (lost && open.at(-1) === node) node.focus({ preventScroll: true });
    });
    kept.observe(node, {
      attributeFilter: ["disabled"],
      childList: true,
      subtree: true,
    });
    return () => {
      kept.disconnect();
      document.removeEventListener("keydown", escape);
      document.removeEventListener("focusin", behind);
      open.splice(open.indexOf(node), 1);
      if (open.length === 0) {
        root?.removeAttribute("inert");
        if (!INERT) root?.removeAttribute("aria-hidden");
      }
    };
  }, []);
  // Where the cursor was as it opened, read once: on iOS, where a tapped
  // button takes none, the button tapped.
  const [before] = useState(cursorAt);
  useEffect(() => {
    const node = sheet.current;
    // A field inside may have taken the cursor already.
    if (!node?.contains(document.activeElement))
      node?.focus({ preventScroll: true });
    return () => {
      // Still on the page: not closed, only mounted again (React's
      // StrictMode), the cursor left where it is.
      if (node?.isConnected) return;
      // Scrolled to: a cell tapped as the tray came is under it now, and the
      // page's scroll padding keeps it clear. A way pressed waits while its
      // answer is sent, and takes no cursor: `fallback` then. A button on
      // what sticks — the tray, a dock — is where it stood: focused in place,
      // never scrolled to where it would stand unstuck, which moved the page
      // under a long list (audit 2026-11-13, sale P1-3).
      const back =
        before?.isConnected && !before.matches(":disabled")
          ? before
          : fallback?.current;
      if (back?.isConnected) back.focus({ preventScroll: stuck(back) });
    };
  }, [before, fallback]);
  // The second tap of the one that opened it lands on what rose under the
  // finger — the scrim, a button: let go for a moment, as the order's steps
  // let theirs (review, 2026-10-24). A key's press is never one.
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const wait = window.setTimeout(() => {
      setReady(true);
    }, CARRIED_TAP);
    return () => {
      window.clearTimeout(wait);
    };
  }, []);
  // The handle pulled: the sheet follows the finger down, never up. Where
  // the finger came down is kept apart from what is drawn, and the finger's
  // last place decides: a quick pull is not drawn to its end before it is
  // let go.
  const from = useRef<number | null>(null);
  const [pulled, setPulled] = useState(0);
  const grab = (event: PointerEvent<HTMLDivElement>): void => {
    event.currentTarget.setPointerCapture(event.pointerId);
    from.current = event.clientY;
    setPulled(0);
  };
  const drag = (event: PointerEvent<HTMLDivElement>): void => {
    if (from.current !== null)
      setPulled(Math.max(0, event.clientY - from.current));
  };
  const drop = (event: PointerEvent<HTMLDivElement>): void => {
    const start = from.current;
    from.current = null;
    setPulled(0);
    if (start !== null && event.clientY - start > PULLED) close();
  };
  return createPortal(
    <div
      className="sheet-layer"
      onClickCapture={(event) => {
        if (ready || event.detail === 0) return;
        event.preventDefault();
        event.stopPropagation();
      }}
    >
      <div className="sheet-scrim" aria-hidden="true" onClick={close} />
      <div
        ref={sheet}
        className={tall ? "sheet sheet-tall" : "sheet"}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        aria-describedby={said}
        tabIndex={-1}
        data-ready={ready ? "" : undefined}
        style={
          pulled > 0 ? { transform: `translateY(${String(pulled)}px)` } : {}
        }
      >
        <div
          className="sheet-grip"
          aria-hidden="true"
          onPointerDown={grab}
          onPointerMove={drag}
          onPointerUp={drop}
          onPointerCancel={() => {
            from.current = null;
            setPulled(0);
          }}
        >
          <span className="sheet-handle" />
        </div>
        <h2 id={titleId} className="sheet-title">
          {title}
        </h2>
        <div className="sheet-body">
          <TallSheet.Provider value={setTall}>{children}</TallSheet.Provider>
        </div>
        {foot !== undefined && <div className="sheet-foot">{foot}</div>}
      </div>
    </div>,
    document.body,
  );
}

/** On something that sticks or is fixed: in view wherever the page is. */
function stuck(node: Element): boolean {
  for (let at: Element | null = node; at; at = at.parentElement) {
    const { position } = getComputedStyle(at);
    if (position === "sticky" || position === "fixed") return true;
  }
  return false;
}
