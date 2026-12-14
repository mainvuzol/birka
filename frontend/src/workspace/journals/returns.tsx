import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import { keptText } from "@/shared/reach";
import { Kept, Settled, UnderStub } from "@/shared/Kept";
import { buzz } from "@/shared/telegram";
import { peopleKey, readNamedAgain } from "@/sales/paperMark";
import { Result as ReturnResult, keptReturnText } from "@/returns/Result";
import type { Refund, ReturnPart } from "@/returns/types";
import {
  loadReturn,
  resolveReturn,
  useReturnCommand,
} from "@/returns/commands";
import { returnErrorText } from "@/cash/errors";
import { onStub } from "./at";
import type { JournalAt } from "./at";

/**
 * A customer's return kept on the phone (`@/returns/commands`): read from
 * the phone, checked, and confirmed — with what to give back — or refused
 * on its stub.
 */
export function useReturnJournal(at: JournalAt, canReturn: boolean) {
  const { me, store, token, cache, setTab, loadedFromDisk } = at;
  const key = `birka:return-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const command = useReturnCommand();
  // Read, not watched: a right changed later (a store blocked and opened
  // again) loads nothing again, nor wipes what is said (review, 2026-10-18).
  const canReturnNow = useRef(canReturn);
  canReturnNow.current = canReturn;
  useEffect(() => {
    try {
      const saved = loadReturn(key);
      useReturnCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      if (saved) {
        // Its banner shows over any tab; «Повернення» is turned to only for
        // whoever may take returns, never to say they may not (returns task
        // list, P2-1).
        if (canReturnNow.current) setTab("returns");
        loadedFromDisk("return");
      }
    } catch {
      setStorageError(true);
    }
  }, [key, loadedFromDisk]);
  // A return whose outcome was unknown, settled: what to give back, unless
  // it was given back while the server did not answer; and the lines its
  // attempt sent, which say where the seller put intact goods.
  const [settled, setSettled] = useState<{
    refund: Refund;
    sent: ReturnPart[];
  } | null>(null);
  // «Повернення» is mounted afresh once a kept return settles, as the till is
  // after a kept sale: its form would otherwise keep that return's command,
  // and pressed again would answer it once more without saying it may have
  // been paid out already.
  const [epoch, setEpoch] = useState(0);
  function check(): void {
    const attempt = command.pending;
    if (!attempt) return;
    void resolveReturn(key, token, attempt).then((outcome) => {
      if (outcome.kind === "done") {
        // Confirmed, felt once (audit 2026-11-24, sale P2-1).
        buzz("success");
        // The attempt's own lines, as the phone kept them: the form that
        // chose a warehouse is gone after a reopen.
        setSettled({ refund: outcome.result, sent: attempt.body.lines });
        setEpoch((epoch) => epoch + 1);
        // What a live return reads again: the sales, debts, stock and «Брак».
        void cache.invalidateQueries({
          queryKey: ["store-sales", store.id],
        });
        void cache.invalidateQueries({
          queryKey: ["credits", store.id],
        });
        void cache.invalidateQueries({ queryKey: ["inventory-stock"] });
        void cache.invalidateQueries({
          queryKey: ["damaged-units", store.id],
        });
      } else if (outcome.kind === "refused") {
        // Proven to have recorded nothing — an attempt saved before the
        // way was asked, say: settled, and it says so rather than
        // vanishing (ADR-0012, B12).
        useReturnCommand.setState({ error: outcome.error });
        setEpoch((epoch) => epoch + 1);
        // Who took it, refused: who may be named is read again, before the
        // return is typed again (`readNamedAgain`).
        readNamedAgain(
          cache,
          peopleKey("refund", key, store.id),
          outcome.error,
        );
      }
    });
  }
  // A first send is its dock's to say («Усе на бірці» task list, P0-2).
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
    store,
    token,
  };
}

/** Its stub on «Повернення», a banner over any other screen. */
export function ReturnStubs({
  journal,
  own,
}: {
  journal: ReturnType<typeof useReturnJournal>;
  own: boolean;
}): JSX.Element {
  const { kept, command, settled, setSettled, check, person, store, token } =
    journal;
  return (
    <>
      {kept && (
        <Kept
          own={own}
          title="Повернення ще не підтверджено"
          busy={command.busy}
          check={{ label: "Перевірити результат повернення", run: check }}
        >
          {/* Which customer it was: the goods and the sum the attempt kept
              beside its body, never the server's (returns task list, P1-2). */}
          <p>{keptReturnText(kept.body)}</p>
          <p>{keptText(kept.since, person)}</p>
        </Kept>
      )}
      {settled && (
        <Settled own={own}>
          <ReturnResult
            store={store}
            token={token}
            refund={settled.refund}
            sent={settled.sent}
            kept
          />
          <button
            onClick={() => {
              setSettled(null);
            }}
          >
            Зрозуміло
          </button>
        </Settled>
      )}
      {command.error !== null && !onStub(kept, command.error) && (
        <UnderStub on={Boolean(kept) && own}>
          <p role="alert">{returnErrorText(command.error, command.misses)}</p>
        </UnderStub>
      )}
    </>
  );
}
