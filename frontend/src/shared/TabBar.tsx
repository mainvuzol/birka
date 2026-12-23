import { useId, useLayoutEffect, useRef } from "react";
import type { JSX, Ref } from "react";
import { Icon } from "./Icon";
import type { IconName } from "./icons";
import { useKeyboardUp } from "./keyboard";

/** A tab of the bottom menu, held by its own section's rule. */
export interface TabItem {
  key: string;
  label: string;
  icon: IconName;
  /** Its own screen («page»), or a screen opened from it («true»: «Ще»
   * over «Брак»). */
  current: boolean | "true";
  disabled: boolean;
  open: () => void;
  /** «Ще»'s, so the focus can come back to it from a row it opened. */
  ref?: Ref<HTMLButtonElement>;
  /** «Сьогодні»'s open tags, «9+» past nine (spec §6.3), and what they are
   * read as: the tab keeps its name. */
  badge?: string;
  badgeWords?: string;
  /** «Ще»'s: a dot in the warning's colour on its glyph, and these words
   * after its name — «Ще — є що перевірити» («Усе на бірці» task list,
   * P1-5). */
  attention?: string;
}

/** A tab: its glyph on its pill, its badge on the glyph — drawn, never
 * part of the tab's name or words — its word. What the badge says is read
 * as the tab's description; what a dot says, after its name. */
function TabButton({ tab }: { tab: TabItem }): JSX.Element {
  const words = useId();
  return (
    <>
      <button
        ref={tab.ref}
        type="button"
        className="tab"
        aria-current={
          tab.current === true ? "page" : tab.current || undefined
        }
        aria-describedby={tab.badge ? words : undefined}
        disabled={tab.disabled}
        onClick={tab.open}
      >
        <span
          className="tab-pill"
          aria-hidden="true"
          data-badge={tab.badge}
          data-attention={tab.attention === undefined ? undefined : ""}
        >
          <Icon name={tab.icon} />
        </span>
        <span className="t-tab tab-label">{tab.label}</span>
        {tab.attention !== undefined && (
          <span className="visually-hidden"> — {tab.attention}</span>
        )}
      </button>
      {tab.badge && (
        <span id={words} hidden>
          {tab.badgeWords}
        </span>
      )}
    </>
  );
}

/**
 * The bottom menu («Усе на бірці» task list, P0-4; spec §6.2): the tabs this
 * person may open here, each its glyph over its word, the open one on a
 * pill. Its height is the docks' floor (`--menu-h`), the iPhone's home
 * indicator its own. Out of the way while the keyboard is up, and on a
 * task's screen.
 */
export function TabBar({
  tabs,
  away,
}: {
  tabs: readonly TabItem[];
  /** A task's screen: the menu steps aside. */
  away: boolean;
}): JSX.Element | null {
  const keyboard = useKeyboardUp();
  const shown = !away && !keyboard && tabs.length > 0;
  const bar = useRef<HTMLElement>(null);
  // Before the paint: no dock is drawn under the menu for a frame (review,
  // 2026-10-29).
  useLayoutEffect(() => {
    const root = document.documentElement;
    const element = bar.current;
    const clear = (): void => {
      root.style.removeProperty("--menu-h");
      root.style.removeProperty("--dock-safe");
    };
    if (!shown || !element) {
      clear();
      return;
    }
    const keep = (): void => {
      root.style.setProperty("--menu-h", `${String(element.offsetHeight)}px`);
      root.style.setProperty("--dock-safe", "0px");
    };
    keep();
    const watch = new ResizeObserver(keep);
    watch.observe(element);
    return () => {
      watch.disconnect();
      clear();
    };
  }, [shown]);
  if (!shown) return null;
  return (
    <nav ref={bar} aria-label="Розділи" className="tab-bar">
      <div className="tab-row">
        {tabs.map((tab) => (
          <TabButton key={tab.key} tab={tab} />
        ))}
      </div>
    </nav>
  );
}
