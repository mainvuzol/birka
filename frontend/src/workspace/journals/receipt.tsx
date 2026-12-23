import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import { keptText } from "@/shared/reach";
import { readAgain } from "@/shared/readAgain";
import { Kept, Settled, UnderStub } from "@/shared/Kept";
import { buzz } from "@/shared/telegram";
import {
  loadReceipt,
  resolveReceipt,
  useReceiptCommand,
} from "@/inventory/receiptCommands";
import { receiptErrorText } from "@/cash/errors";
import { onStub } from "./at";
import type { JournalAt } from "./at";

/**
 * A delivery kept on the phone (`@/inventory/receiptCommands`): read from
 * the phone, checked, and confirmed or refused on its stub.
 */
export function useReceiptJournal(at: JournalAt, canReceive: boolean) {
  const { me, store, token, cache, setTab, loadedFromDisk } = at;
  // Read, not watched, as `canReturnNow`: a kept delivery turns to its
  // screen only for whoever may open it; anyone else's banner stands over
  // any tab («Усе на бірці» task list, P2-1).
  const canReceiveNow = useRef(canReceive);
  canReceiveNow.current = canReceive;
  const key = `birka:receipt-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  // A kept delivery confirmed: «Приймання записано один раз» until
  // «Зрозуміло» (stage 2, orders task list, P0-1; В-ЗП2 (а)).
  const [settled, setSettled] = useState(false);
  const command = useReceiptCommand();
  useEffect(() => {
    try {
      const saved = loadReceipt(key);
      useReceiptCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      if (saved) {
        if (canReceiveNow.current) setTab("receive");
        loadedFromDisk("receipt");
      }
    } catch {
      setStorageError(true);
    }
  }, [key, loadedFromDisk]);
  // A kept delivery proven recorded: «Прийшов товар» afresh, its list gone
  // with it — edited, it would be recorded again (review, 2026-11-03).
  const [epoch, setEpoch] = useState(0);
  function check(): void {
    const attempt = command.pending;
    if (!attempt) return;
    void resolveReceipt(key, token, attempt).then((outcome) => {
      // Proven to have recorded nothing (a model merged or retired since,
      // an opening list now waiting, the store blocked or the warehouse
      // closed while the resend ran): say it was not taken, and why. A
      // store blocked, or a warehouse closed, before the resend is refused
      // before the lookup, without `recorded: false`: the phone keeps the
      // attempt, and that store's screens wait, until it trades again or
      // the warehouse reopens (owner, 2026-10-08).
      if (outcome.kind === "refused")
        useReceiptCommand.setState({ error: outcome.error });
      else if (outcome.kind === "done") {
        // Confirmed: its stub torn off, felt as the till's is (stage 2,
        // orders task list, P0-1).
        buzz("success");
        setSettled(true);
        setEpoch((epoch) => epoch + 1);
        // The stock read before the delivery is gone, as when the form
        // itself is told (goods task list after stage 2, P2-3; review).
        void cache.resetQueries({ queryKey: ["inventory-stock"] });
        void readAgain(cache, ["sale-stock"]);
      }
    });
  }
  // A first send is its dock's to say: an attempt is shown as kept only
  // once its answer is lost, or while it is checked again («Усе на бірці»
  // task list, P0-2). A delivery's press turns its own ring (stage 2,
  // orders task list, P0-1).
  const kept = command.busy && command.firstSend ? null : command.pending;
  return {
    key,
    storageError,
    settled,
    setSettled,
    command,
    epoch,
    check,
    kept,
    person: me.display_name,
  };
}

/** Its stub on «Прийшов товар», a banner over any other screen. */
export function ReceiptStubs({
  journal,
  own,
}: {
  journal: ReturnType<typeof useReceiptJournal>;
  own: boolean;
}): JSX.Element {
  const { kept, command, settled, setSettled, check, person } = journal;
  return (
    <>
      {kept && (
        <Kept
          own={own}
          title="Приймання ще не підтверджено"
          busy={command.busy}
          check={{ label: "Перевірити результат приймання", run: check }}
        >
          <p>
            Невідомо, чи записано попередню поставку. Перевірте результат — та
            сама поставка не буде прийнята двічі. Поки чекаємо, інші дії
            недоступні.
          </p>
          <p>{keptText(kept.since, person)}</p>
        </Kept>
      )}
      {settled && (
        <Settled own={own}>
          <h3>Приймання записано один раз</h3>
          <button
            onClick={() => {
              setSettled(false);
            }}
          >
            Зрозуміло
          </button>
        </Settled>
      )}
      {command.error !== null && !onStub(kept, command.error) && (
        <UnderStub on={Boolean(kept) && own}>
          <p role="alert">{receiptErrorText(command.error, command.misses)}</p>
        </UnderStub>
      )}
    </>
  );
}
