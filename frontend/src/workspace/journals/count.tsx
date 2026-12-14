import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import { keptText } from "@/shared/reach";
import { Kept, Settled, UnderStub } from "@/shared/Kept";
import { buzz } from "@/shared/telegram";
import {
  loadCount,
  resolveCount,
  useCountCommand,
} from "@/inventory/stocktakeCommands";
import type { CountResult } from "@/inventory/stocktakeTypes";
import { countErrorText } from "@/inventory/Stocktake";
import { onStub } from "./at";
import type { JournalAt } from "./at";

/**
 * A stocktake's count kept on the phone (ADR-0022): «Інвентаризація»'s own,
 * as a correction — read from the phone, checked, and confirmed or refused
 * on its stub.
 */
export function useCountJournal(
  at: JournalAt,
  canStocktake: boolean,
  stockListed: boolean,
) {
  const { me, store, token, cache, setTab, loadedFromDisk } = at;
  // Read, not watched, as `canReturnNow`: a kept count turns to its screen
  // only for whoever may open it; anyone else's banner stands over any tab
  // («Усе на бірці» task list, P2-1).
  const canStocktakeNow = useRef(canStocktake);
  canStocktakeNow.current = canStocktake;
  const stockListedNow = useRef(stockListed);
  stockListedNow.current = stockListed;
  const key = `birka:stocktake-count-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const [settled, setSettled] = useState<CountResult | null>(null);
  const command = useCountCommand();
  useEffect(() => {
    try {
      const saved = loadCount(key);
      useCountCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      if (saved) {
        if (canStocktakeNow.current) setTab("stocktaking");
        else if (stockListedNow.current) setTab("stock");
        loadedFromDisk("count");
      }
    } catch {
      setStorageError(true);
    }
  }, [key, loadedFromDisk]);
  function check(): void {
    const attempt = command.pending;
    if (!attempt) return;
    void resolveCount(key, token, attempt).then((outcome) => {
      if (outcome.kind === "done") {
        buzz("success");
        setSettled(outcome.result);
      } else if (outcome.kind === "refused") {
        // Proven to have recorded nothing — the balance moved since the
        // count, or the stocktake was finished: settled, and it says so,
        // with the positions read again (ADR-0013 §1).
        useCountCommand.setState({ error: outcome.error });
      }
      if (outcome.kind !== "unknown") {
        void cache.invalidateQueries({ queryKey: ["stocktake"] });
        void cache.invalidateQueries({ queryKey: ["stocktake-positions"] });
        void cache.invalidateQueries({ queryKey: ["stocktakes"] });
        void cache.invalidateQueries({ queryKey: ["inventory-stock"] });
        void cache.invalidateQueries({ queryKey: ["sale-stock"] });
      }
    });
  }
  return {
    key,
    storageError,
    settled,
    setSettled,
    command,
    check,
    person: me.display_name,
  };
}

/** Its stub on «Інвентаризація», a banner over any other screen. */
export function CountStubs({
  journal,
  own,
}: {
  journal: ReturnType<typeof useCountJournal>;
  own: boolean;
}): JSX.Element {
  const { command, settled, setSettled, check, person } = journal;
  return (
    <>
      {command.pending && (
        <Kept
          own={own}
          title="Підрахунок ще не підтверджено"
          busy={command.busy}
          check={{ label: "Перевірити результат підрахунку", run: check }}
        >
          <p>
            Невідомо, чи записано попередній підрахунок інвентаризації.
            Перевірте результат — той самий підрахунок не застосується двічі.
            Поки чекаємо, інші дії недоступні.
          </p>
          <p>{keptText(command.pending.since, person)}</p>
        </Kept>
      )}
      {settled && (
        <Settled own={own}>
          <h3>Підрахунок записано один раз</h3>
          <p>
            {settled.quantity_delta === 0
              ? `Збігається з обліком (${String(settled.counted_quantity)}).`
              : `Облік ${String(settled.quantity_before)} → ${String(settled.counted_quantity)}.`}
          </p>
          <button
            onClick={() => {
              setSettled(null);
            }}
          >
            Зрозуміло
          </button>
        </Settled>
      )}
      {command.error !== null && !onStub(command.pending, command.error) && (
        <UnderStub on={Boolean(command.pending) && own}>
          <p role="alert">{countErrorText(command.error, command.misses)}</p>
        </UnderStub>
      )}
    </>
  );
}
