import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import { keptText } from "@/shared/reach";
import { Kept, Settled, UnderStub } from "@/shared/Kept";
import { buzz } from "@/shared/telegram";
import {
  loadAdjustment,
  resolveAdjustment,
  useAdjustmentCommand,
} from "@/inventory/adjustmentCommands";
import type { Adjustment } from "@/inventory/adjustmentTypes";
import { adjustmentErrorText } from "@/cash/errors";
import { onStub } from "./at";
import type { JournalAt } from "./at";

/**
 * A correction of a balance kept on the phone
 * (`@/inventory/adjustmentCommands`): read from the phone, checked, and
 * confirmed or refused on its stub.
 */
export function useAdjustmentJournal(at: JournalAt, stockListed: boolean) {
  const { me, store, token, cache, setTab, loadedFromDisk } = at;
  // Read, not watched, as `canReturnNow`: a kept correction turns to
  // «Залишки» only for whoever reads the stock with no till; anyone else's
  // banner stands over any tab («Усе на бірці» task list, P2-1). With the
  // till, a correction's is its search, which opens first anyway.
  const stockListedNow = useRef(stockListed);
  stockListedNow.current = stockListed;
  const key = `birka:adjustment-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const [settled, setSettled] = useState<Adjustment | null>(null);
  const command = useAdjustmentCommand();
  useEffect(() => {
    try {
      const saved = loadAdjustment(key);
      useAdjustmentCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      if (saved) {
        // Its balances are read again once it is settled.
        if (stockListedNow.current) setTab("stock");
        loadedFromDisk("adjustment");
      }
    } catch {
      setStorageError(true);
    }
  }, [key, loadedFromDisk]);
  function check(): void {
    const attempt = command.pending;
    if (!attempt) return;
    void resolveAdjustment(key, token, attempt).then((outcome) => {
      if (outcome.kind === "done") {
        buzz("success");
        setSettled(outcome.result);
        void cache.invalidateQueries({
          queryKey: ["inventory-stock"],
        });
        // The till's search too: a correction may be made from a model's
        // detail, a tap from it (review, 2026-11-01).
        void cache.invalidateQueries({ queryKey: ["sale-stock"] });
      } else if (outcome.kind === "refused") {
        // Proven to have recorded nothing — the balance moved since the
        // count, say: settled, and it says so rather than vanishing, with
        // the balances read again to count against (ADR-0013 §1).
        useAdjustmentCommand.setState({ error: outcome.error });
        void cache.invalidateQueries({
          queryKey: ["inventory-stock"],
        });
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

/** Its stub where a correction is made, a banner over any other screen. */
export function AdjustmentStubs({
  journal,
  own,
}: {
  journal: ReturnType<typeof useAdjustmentJournal>;
  own: boolean;
}): JSX.Element {
  const { command, settled, setSettled, check, person } = journal;
  return (
    <>
      {command.pending && (
        <Kept
          own={own}
          title="Коригування ще не підтверджено"
          busy={command.busy}
          check={{
            label: "Перевірити результат коригування",
            run: check,
          }}
        >
          <p>
            Невідомо, чи записано попереднє коригування залишку. Перевірте
            результат — те саме коригування не застосується двічі. Поки чекаємо,
            інші дії недоступні.
          </p>
          <p>{keptText(command.pending.since, person)}</p>
        </Kept>
      )}
      {settled && (
        <Settled own={own}>
          <h3>Коригування записано один раз</h3>
          <p>
            Облік {settled.quantity_before} → {settled.quantity_after}.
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
          <p role="alert">
            {adjustmentErrorText(command.error, command.misses)}
          </p>
        </UnderStub>
      )}
    </>
  );
}
