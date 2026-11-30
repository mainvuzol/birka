import { useSyncExternalStore } from "react";
import type { JSX, ReactNode } from "react";

/**
 * The tag's eyelet (spec §1.4, §6.0; «Усе на бірці» task list, P0-2): what
 * became of a record, told by its shape as well as its colour. Filled — the
 * server recorded it once; dashed — kept on the phone, its answer lost; a
 * knot — nothing is left to check; a ring turning — the server is being
 * asked, the app's only spinner. Where motion is reduced the ring stands
 * still, dashed, and words say so: `Waiting` beside it, or a press's own
 * in place of its words (`Asking`).
 */
export type EyeletState = "filled" | "dashed" | "knot" | "spin";

export function Eyelet({
  state,
  size = 12,
}: {
  state: EyeletState;
  size?: 8 | 12 | 20;
}): JSX.Element {
  return (
    <span
      className={`eyelet eyelet-${state} eyelet-${String(size)}`}
      aria-hidden="true"
    >
      {state === "knot" && (
        // The thread's loop, drawn to the right of the hole: tied in 300 ms.
        <svg className="eyelet-loop" viewBox="0 0 14 12" focusable="false">
          <path pathLength={1} d="M1 6c3-5 9-5 9-1.5S5 9 5.5 6 10 2.5 13 6" />
        </svg>
      )}
    </span>
  );
}

/**
 * «Чекаємо на сервер», seen only where motion is reduced: there the ring
 * does not turn, and the words say what it would.
 */
export function Waiting(): JSX.Element {
  return <span className="waiting-words">Чекаємо на сервер</span>;
}

const STILL = "(prefers-reduced-motion: reduce)";

function hearStill(changed: () => void): () => void {
  const query = window.matchMedia(STILL);
  query.addEventListener("change", changed);
  return () => {
    query.removeEventListener("change", changed);
  };
}

function isStill(): boolean {
  return window.matchMedia(STILL).matches;
}

/** Whether motion is reduced, as the styles' own query says it. */
export function useStill(): boolean {
  return useSyncExternalStore(hearStill, isStill);
}

/**
 * A press's words while it asks the server. Where motion is reduced,
 * «Чекаємо на сервер» stands in their place — the ring that does not turn
 * never left to look like «kept on the phone» (spec §5.8; audit 2026-11-28,
 * frame P2-1) — and the words stay its name, unseen; in one line, the
 * press's height. Otherwise its words, as they were, and nothing more on
 * the page.
 */
export function AskingWords({
  asking,
  children,
}: {
  asking: boolean;
  children: ReactNode;
}): JSX.Element {
  const still = useStill();
  if (!asking) return <>{children}</>;
  return (
    <>
      <span className="asking-words">{children}</span>
      {still && (
        <span className="waiting-words" aria-hidden="true">
          Чекаємо на сервер
        </span>
      )}
    </>
  );
}

/**
 * A press that waits for the server where no line says so beside it — a
 * plate's «Спробувати ще раз», «Показати ще», a tag's verb: the ring
 * turning before its words, which `AskingWords` trades for «Чекаємо на
 * сервер» where motion is reduced. A press with `SendingLine` over it, or
 * the kept command's check, says it there: never twice on a screen.
 */
export function Asking({
  asking,
  children,
}: {
  asking: boolean;
  children: ReactNode;
}): JSX.Element {
  return (
    <>
      {asking && <Eyelet state="spin" size={20} />}
      <AskingWords asking={asking}>{children}</AskingWords>
    </>
  );
}

/**
 * The check in its eyelet over a result (spec §6.30): the ring closes, then
 * the tick is drawn; still where motion is reduced.
 */
export function RecordedMark(): JSX.Element {
  return (
    <svg
      className="recorded-mark"
      viewBox="0 0 28 28"
      aria-hidden="true"
      focusable="false"
    >
      <circle className="recorded-ring" cx="14" cy="14" r="12.25" />
      <path className="recorded-tick" d="M8.5 14.5l3.75 3.75L19.5 10.5" />
    </svg>
  );
}
