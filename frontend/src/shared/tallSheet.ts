import { createContext, useContext, useLayoutEffect } from "react";

/** How what stands inside a sheet tells it to keep its full height. */
export const TallSheet = createContext<((on: boolean) => void) | null>(null);

/**
 * The sheet this stands in, at its full height for as long as this is
 * drawn: a list that is looked through neither grows as its rows come nor
 * shrinks with every letter typed. Said to the sheet, which takes a class
 * for it (`.sheet-tall`), whichever sheet that is — the list's own, or
 * another's it opens in place in. The styles found it by `:has()` before,
 * and an Android web view older than 105 dropped that rule whole
 * (2026-12-26). Outside a sheet it says nothing. Before the first paint:
 * the sheet never rises at one height and jumps to the other.
 */
export function useTallSheet(): void {
  const tell = useContext(TallSheet);
  useLayoutEffect(() => {
    if (tell === null) return undefined;
    tell(true);
    return () => {
      tell(false);
    };
  }, [tell]);
}
