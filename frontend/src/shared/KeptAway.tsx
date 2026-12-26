import { useState } from "react";
import type { JSX } from "react";
import { lostText } from "@/cash/errors";
import { unreachable } from "./api";
import { Kept, Settled } from "./Kept";
import type { JournalOutcome } from "./journal";
import { keptCashText, useAutoCheck } from "./reach";
import { buzz } from "./telegram";

/**
 * A kept operation whose own screen this person may no longer open — the
 * right to it taken away while its answer was unknown: «Каса»'s, a
 * correction of the catalogue's, a store's state (decided 2026-12-01, as the
 * owner's rule of 2026-10-18 for a kept sale). Its banner stands over the
 * screen they are on, checked by itself as every kept operation is, and
 * what became of it is said there: «… записано один раз», or why it was not
 * — in the right's words when that was why. Its own screen, while it may be
 * opened, keeps saying it as before.
 */
export function KeptAway<Attempt extends { since?: string }>({
  attempt,
  what,
  label,
  line,
  busy,
  error,
  loaded,
  check,
  own = {},
  said,
  changed,
}: {
  /** The attempt kept, or null when none is. */
  attempt: Attempt | null;
  /** The operation as its stub's title names it: «Зміну каталогу». */
  what: (attempt: Attempt) => string;
  /** Its check's button: «Перевірити результат зміни». */
  label: (attempt: Attempt) => string;
  /** Which one and for how much, from the attempt alone, as its own screen
   * would say it: «Видача 150,00 грн · Витрати»; null when it holds no
   * more than its name. Its own screen shut, nothing else tells this person
   * which of their operations waits (2026-12-26). */
  line?: (attempt: Attempt) => string | null;
  busy: boolean;
  /** The journal's last refusal or failure while it is kept. */
  error: unknown;
  /** Read from the phone's storage as this store opened: checked once. */
  loaded: boolean;
  check: (attempt: Attempt) => Promise<JournalOutcome<unknown>>;
  /** The operation's own right in its own words, over the shared ones. */
  own?: Record<string, string>;
  /** Any other answer in the operation's own words. */
  said: (error: unknown, attempt: Attempt) => string;
  /** What it changed, read again once confirmed, as its own screen does. */
  changed?: () => void;
}): JSX.Element {
  // Said once it is no longer kept: confirmed, under its own name, or why
  // it was not recorded.
  const [done, setDone] = useState<string | null>(null);
  const [refused, setRefused] = useState<string | null>(null);
  function run(): void {
    if (attempt === null) return;
    const sent = attempt;
    setRefused(null);
    void check(sent).then((outcome) => {
      if (outcome.kind === "done") {
        buzz("success");
        setDone(what(sent));
        changed?.();
      } else if (outcome.kind === "refused")
        setRefused(
          lostText(outcome.error, what(sent), own) ?? said(outcome.error, sent),
        );
    });
  }
  useAutoCheck([{ pending: attempt !== null, busy, loaded, run }]);
  // Still kept: why, unless there was no answer at all — the banner says
  // since when it waits.
  const why =
    attempt !== null && error !== null && !unreachable(error)
      ? (lostText(error, what(attempt), own) ?? said(error, attempt))
      : null;
  const which = attempt === null ? null : (line?.(attempt) ?? null);
  return (
    <>
      {attempt !== null && (
        <Kept
          own={false}
          title={`${what(attempt)} ще не підтверджено`}
          busy={busy}
          check={{ label: label(attempt), run }}
        >
          <p>
            {which !== null && `${which}. `}
            Невідомо, чи записано цю операцію. Перевірте результат — двічі її не
            запишуть.
          </p>
          <p>{keptCashText(attempt.since)}</p>
        </Kept>
      )}
      {why !== null && <p role="alert">{why}</p>}
      {done !== null && (
        <Settled own={false}>
          <h3>{`${done} записано один раз`}</h3>
          <button
            type="button"
            onClick={() => {
              setDone(null);
            }}
          >
            Зрозуміло
          </button>
        </Settled>
      )}
      {refused !== null && (
        <div role="alert">
          <p>{refused}</p>
          <button
            type="button"
            onClick={() => {
              setRefused(null);
            }}
          >
            Зрозуміло
          </button>
        </div>
      )}
    </>
  );
}
