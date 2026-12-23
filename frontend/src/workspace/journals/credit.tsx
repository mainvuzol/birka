import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import { flushSync } from "react-dom";
import { isTillMethod } from "@/shared/payment";
import type { PaymentMethod, TillMethod } from "@/shared/payment";
import { keptText } from "@/shared/reach";
import { readAgain } from "@/shared/readAgain";
import { visible } from "@/shared/visible";
import { Kept, Settled, UnderStub } from "@/shared/Kept";
import { buzz } from "@/shared/telegram";
import { chargeOnce } from "@/orders/Collected";
import { money } from "@/orders/types";
import { peopleKey, readNamedAgain } from "@/sales/paperMark";
import type { PaperView } from "@/sales/paperMark";
import {
  loadCreditCommand,
  resolveCreditCommand,
  useCreditCommand,
} from "@/credits/commands";
import { erasedCustomer } from "@/credits/types";
import type { Credit } from "@/credits/types";
import { Paid } from "@/credits/Paid";
import { creditErrorText } from "@/cash/errors";
import { keptCreditText, paidOnPaper } from "@/workspace/keptTexts";
import { onStub } from "./at";
import type { JournalAt } from "./at";

/**
 * A debt's payment or write-off kept on the phone (`@/credits/commands`):
 * read from the phone, checked, and confirmed — with what to charge — or
 * refused on its stub.
 */
export function useCreditJournal(
  at: JournalAt,
  canSeeCredits: boolean,
  canDeposit: boolean,
) {
  const { me, store, token, cache, setTab, loadedFromDisk } = at;
  // Read, not watched, as `canReturnNow` (credits task list, P2-1).
  const canSeeCreditsNow = useRef(canSeeCredits);
  canSeeCreditsNow.current = canSeeCredits;
  const canDepositNow = useRef(canDeposit);
  canDepositNow.current = canDeposit;
  const key = `birka:credit-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const command = useCreditCommand();
  // A payment or write-off whose outcome was unknown, settled; a payment
  // with its sum and way as sent, so a card is still charged on the
  // terminal — never the debt's paid in all in its place.
  const [settled, setSettled] = useState<
    | {
        kind: "payment";
        credit: Credit;
        amount: string;
        way: PaymentMethod | null;
        // Typed from paper: the card was charged during the outage
        // (ADR-0021), or before the app, from the first days' paper (owner,
        // 2026-10-16); the mark as sent, its taker by id alone.
        paper: PaperView | null;
      }
    | { kind: "write-off"; credit: Credit }
    | null
  >(null);
  // Which command a resent attempt refused as recording nothing was, and
  // how a payment was pressed: what to give back says it (ADR-0013 §8).
  const [refused, setRefused] = useState<{
    kind: "payment" | "write-off";
    way: TillMethod | null;
  }>({ kind: "payment", way: null });
  // Bumped to remount «Покупці» once such a command settles, so no screen
  // keeps showing the debt as it was before it.
  const [epoch, setEpoch] = useState(0);
  useEffect(() => {
    try {
      const saved = loadCreditCommand(key);
      useCreditCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      if (saved) {
        // Its banner shows over any tab; «Продаж» › «Внесок» is turned to
        // only for whoever may take payments, never to say they may not
        // (credits task list, P2-1; «Усе на бірці» task list, P0-3) — a
        // payment's; a write-off, never made at the till, and a payment in
        // a store that does not trade, «Покупці».
        if (saved.body.kind === "payment" && canDepositNow.current)
          setTab("deposit");
        else if (canSeeCreditsNow.current) setTab("credits");
        loadedFromDisk("credit");
      }
    } catch {
      setStorageError(true);
    }
  }, [key, loadedFromDisk]);
  function check(): void {
    const attempt = command.pending;
    if (!attempt) return;
    void resolveCreditCommand(key, token, attempt).then((outcome) => {
      if (outcome.kind === "done") {
        // A payment or a write-off confirmed, felt once (audit 2026-11-24,
        // sale P2-1).
        buzz("success");
        const body = attempt.body;
        setSettled(
          body.kind === "payment"
            ? {
                kind: "payment",
                credit: outcome.result,
                amount: body.amount,
                way: body.payment_method ?? null,
                paper: body.outage
                  ? {
                      by_user_id: body.outage.by_user_id,
                      by: null,
                      at: body.outage.at,
                      first_days: body.outage.first_days === true,
                    }
                  : null,
              }
            : { kind: "write-off", credit: outcome.result },
        );
        setEpoch((epoch) => epoch + 1);
        void readAgain(cache, ["credits", store.id]);
      } else if (outcome.kind === "refused") {
        // Proven to have recorded nothing: settled, and said, with what to
        // do with money already taken. Which command it was is drawn before
        // its words: the store's error renders first, and a write-off read
        // as «Внесок не записано» for a moment, aloud (review, 2026-10-18).
        flushSync(() => {
          setRefused({
            kind: attempt.body.kind,
            way:
              attempt.body.kind === "payment"
                ? (attempt.body.payment_method ?? null)
                : null,
          });
        });
        useCreditCommand.setState({ error: outcome.error });
        // Who took it, refused: who may be named is read again, the debt's
        // screen staying as it was (`readNamedAgain`).
        readNamedAgain(
          cache,
          peopleKey("credit", key, store.id),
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
    refused,
    command,
    epoch,
    check,
    kept,
    person: me.display_name,
  };
}

/**
 * Its stub on «Покупці», and a payment's at the till's «Внесок»; a banner
 * over any other screen. `own` says, for a payment or a write-off, whether
 * the screen open is its own.
 */
export function CreditStubs({
  journal,
  own,
}: {
  journal: ReturnType<typeof useCreditJournal>;
  own: (kind: string) => boolean;
}): JSX.Element {
  const { kept, command, settled, setSettled, refused, check, person } =
    journal;
  return (
    <>
      {kept && (
        <Kept
          own={own(kept.body.kind)}
          title={
            kept.body.kind === "payment"
              ? "Внесок ще не підтверджено"
              : "Списання ще не підтверджено"
          }
          busy={command.busy}
          check={{
            label:
              kept.body.kind === "payment"
                ? "Перевірити результат внеску"
                : "Перевірити результат списання",
            run: check,
          }}
        >
          {/* Which payment: its sum, way and goods, as the attempt kept them
              (credits task list, P1-2). */}
          <p>{keptCreditText(kept.body)}</p>
          <p>{keptText(kept.since, person)}</p>
        </Kept>
      )}
      {settled && (
        <Settled own={own(settled.kind)}>
          {/* The payment's result, compact (credits task list, P1-2): a card
              is charged only if nobody did while the server did not answer
              (owner decision, 2026-10-07). */}
          {settled.kind === "payment" ? (
            <Paid
              kind="payment"
              amount={settled.amount}
              way={isTillMethod(settled.way) ? settled.way : null}
              paper={settled.paper}
              credit={settled.credit}
              kept
              said={`${visible(settled.credit.customer_name ?? erasedCustomer)}: залишок боргу ${money(settled.credit.owed)}.${
                settled.paper
                  ? paidOnPaper(settled.way, settled.paper.first_days === true)
                  : settled.way === "CARD"
                    ? ` ${chargeOnce(settled.amount)}`
                    : ""
              }`}
            />
          ) : (
            <Paid
              kind="write-off"
              amount={settled.credit.written_off}
              way={null}
              paper={null}
              credit={settled.credit}
              kept
              said={`${visible(settled.credit.customer_name ?? erasedCustomer)}: залишок боргу ${money(settled.credit.owed)}.`}
            />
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
      {command.error !== null && !onStub(kept, command.error) && (
        <UnderStub on={kept !== null && own(kept.body.kind)}>
          <p role="alert">
            {creditErrorText(
              command.error,
              // Still kept: its own kind; settled as refused: the one it was.
              command.pending?.body.kind ?? refused.kind,
              refused.way,
              command.misses,
            )}
          </p>
        </UnderStub>
      )}
    </>
  );
}
