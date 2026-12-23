import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import { methodHow } from "@/shared/payment";
import { keptText } from "@/shared/reach";
import { readAgain } from "@/shared/readAgain";
import { Kept, Settled, UnderStub } from "@/shared/Kept";
import { OwedSum } from "@/shared/OwedSum";
import { buzz } from "@/shared/telegram";
import { chargeOnce } from "@/orders/Collected";
import { kopecks, money } from "@/orders/types";
import { loadSale, resolve, useSaleCommand } from "@/sales/commands";
import { readNamedAgain, sellersKey } from "@/sales/paperMark";
import { paidDuringOutage } from "@/sales/types";
import type { Sale as SaleReceipt } from "@/sales/types";
import { saleErrorText } from "@/cash/errors";
import { SettledSale, keptSaleText } from "@/workspace/keptTexts";
import { onStub } from "./at";
import type { JournalAt } from "./at";

/**
 * A sale kept on the phone (`@/sales/commands`), or the empty shelf its
 * basket turned out to be: read from the phone, checked, and confirmed or
 * refused on its stub. The orders' «Новий» shares its journal.
 */
export function useSaleJournal(at: JournalAt) {
  const { me, store, token, cache, setTab, loadedFromDisk } = at;
  const key = `birka:sale-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const command = useSaleCommand();
  const [settled, setSettled] = useState<SaleReceipt | null>(null);
  // A basket that turned out to have been recorded as an empty shelf.
  const [shelfSettled, setShelfSettled] = useState(false);
  // The refusal of a kept basket found empty on the shelf: said as a
  // shortage, never a sale, while it is the one shown (decided 2026-12-01).
  const [refusedShelf, setRefusedShelf] = useState<unknown>(null);
  // Bumped to remount the till after a settled sale, so its basket and its
  // `command_id` do not survive an operation that turned out to be complete.
  const [epoch, setEpoch] = useState(0);
  // Read, not watched, as `canReturnNow`: a kept sale turns to the till only
  // for whoever may sell there («Усе на бірці» task list, P2-1).
  const canSell = store.permissions.includes("sale:create");
  const canSellNow = useRef(canSell);
  canSellNow.current = canSell;
  useEffect(() => {
    try {
      const saved = loadSale(key);
      useSaleCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      if (saved) {
        if (canSellNow.current) setTab("sale");
        loadedFromDisk("sale");
      }
    } catch {
      setStorageError(true);
    }
  }, [key, loadedFromDisk]);
  /*
   * What its banner's button does, and what the phone does by itself when
   * the server is back or the app was reopened (ADR-0013 §4.3). The
   * identical attempt resent under its own key, never a new command.
   */
  function check(): void {
    const attempt = command.pending;
    if (!attempt) return;
    void resolve(key, token, attempt).then((outcome) => {
      // The till, rebuilt below, reads its shelf as it opens — but would only
      // wait for a first read begun before this answer.
      if (outcome.kind !== "unknown") void readAgain(cache, ["sale-stock"]);
      // Its words stand over any tab; the till is turned to only for
      // whoever may sell («Усе на бірці» task list, P2-1). Confirmed — a
      // sale or the shortage — felt once, as a delivery's is (audit
      // 2026-11-24, sale P2-1).
      if (outcome.kind === "sold") {
        buzz("success");
        setSettled(outcome.sale);
        setEpoch((epoch) => epoch + 1);
        if (canSellNow.current) setTab("sale");
      } else if (outcome.kind === "nothing-sold") {
        buzz("success");
        setShelfSettled(true);
        setEpoch((epoch) => epoch + 1);
        if (canSellNow.current) setTab("sale");
      } else if (outcome.kind === "refused") {
        // Proven to have recorded nothing (ADR-0013 §1): the basket is
        // the seller's again, and the refusal says why and what to do.
        setRefusedShelf(attempt.emptyShelf ? outcome.error : null);
        useSaleCommand.setState({ error: outcome.error });
        // Who sold, refused: who may be named is read again
        // (`readNamedAgain`).
        readNamedAgain(cache, sellersKey(key, store.id), outcome.error);
        setEpoch((epoch) => epoch + 1);
        if (canSellNow.current) setTab("sale");
      }
    });
  }
  // A first send is its dock's to say: an attempt is shown as kept only
  // once its answer is lost, or while it is checked again («Усе на бірці»
  // task list, P0-2).
  const kept = command.busy && command.firstSend ? null : command.pending;
  return {
    key,
    storageError,
    settled,
    setSettled,
    shelfSettled,
    setShelfSettled,
    refusedShelf,
    command,
    epoch,
    check,
    kept,
    person: me.display_name,
  };
}

/** Its stub on the till, a banner over any other screen («Усе на бірці»
 * task list, P0-2). */
export function SaleStubs({
  journal,
  own,
}: {
  journal: ReturnType<typeof useSaleJournal>;
  own: boolean;
}): JSX.Element {
  const {
    kept,
    command,
    settled,
    setSettled,
    shelfSettled,
    setShelfSettled,
    refusedShelf,
    check,
    person,
  } = journal;
  // A sale typed from paper and confirmed later shows the money line of
  // its receipt (ADR-0013 §5.6).
  const settledPaid =
    settled?.outage && settled.payment_method
      ? paidDuringOutage(
          settled.payment_method,
          settled.outage.first_days === true,
        )
      : null;
  return (
    <>
      {kept && (
        <Kept
          own={own}
          title={
            kept.emptyShelf
              ? "Запис нестачі ще не підтверджено"
              : "Продаж ще не підтверджено"
          }
          busy={command.busy}
          check={{ label: "Перевірити результат продажу", run: check }}
        >
          {/* Which customer it was: the attempt's own sum and way, never
              the server's total (redesign P1-4). */}
          <p>{keptSaleText(kept)}</p>
          <p>{keptText(kept.since, person)}</p>
        </Kept>
      )}
      {settled && (
        <Settled own={own}>
          <h3>Продаж записано один раз</h3>
          <SettledSale sale={settled} />
          {settled.credit && (
            <p>
              Оплата частинами: сплачено зараз {money(settled.credit.paid_now)}
              {settled.payment_method
                ? ` ${methodHow[settled.payment_method]}`
                : ""}
              {settledPaid !== null && ` — ${settledPaid}`}, покупець винен{" "}
              {/* What is left, with the debt's arrow, as everywhere a debt
                  is left; the sentence heard as it was (audit 2026-11-15,
                  sale P2-4). */}
              {(kopecks(settled.credit.owed) ?? 0n) > 0n ? (
                <OwedSum value={settled.credit.owed} />
              ) : (
                money(settled.credit.owed)
              )}
              .
              {settled.payment_method === "CARD" &&
                settledPaid === null &&
                ` ${chargeOnce(settled.credit.paid_now)}`}
            </p>
          )}
          <button
            onClick={() => {
              setSettled(null);
            }}
          >
            Зрозуміло
          </button>
        </Settled>
      )}
      {/* A kept shortage checked and found recorded, nothing sold: the same
          torn stub as «Продаж записано один раз», under «Продаж» on the
          till, a banner over any other screen (audit 2026-11-18, frame
          P2-3). */}
      {shelfSettled && (
        <Settled own={own}>
          <h3>Продажу не було</h3>
          <p>
            Нічого з кошика не було на полиці — нестачу записано. Повторно вона
            не запишеться.
          </p>
          <button
            onClick={() => {
              setShelfSettled(false);
            }}
          >
            Зрозуміло
          </button>
        </Settled>
      )}
      {command.error !== null && !onStub(kept, command.error) && (
        <UnderStub on={Boolean(kept) && own}>
          <p role="alert">
            {saleErrorText(
              command.error,
              command.misses,
              command.pending?.acknowledged === true,
              kept
                ? kept.emptyShelf === true
                : refusedShelf === command.error,
            )}
          </p>
        </UnderStub>
      )}
    </>
  );
}
