import {
  Fragment,
  useEffect,
  useId,
  useLayoutEffect,
  useRef,
  useState,
} from "react";
import type { JSX } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ApiError,
  CONFLICT_TEXT,
  INVALID_TEXT,
  api,
  errorText,
  failedWrite,
  inOwnWords,
  isConflict,
} from "@/shared/api";
import { Fold } from "@/shared/Fold";
import { NoCustomerData } from "@/shared/NoCustomerData";
import { visible } from "@/shared/visible";
import { decimal, kopecks, money, typedKopecks } from "@/orders/types";
import type { Store } from "@/orders/types";
import { asInput } from "@/prices/SuggestedPrice";
import { number } from "@/openings/types";
import {
  isTillMethod,
  methodHow,
  methodLabels,
  notStated,
  refundHow,
  tillMethods,
} from "@/shared/payment";
import type { TillMethod } from "@/shared/payment";
import { usePanelRoom } from "@/shared/panel";
import {
  askPopup,
  buzz,
  buzzRefusal,
  popupHere,
  useAskBeforeClosing,
  useMainButton,
} from "@/shared/telegram";
import { Sum } from "@/shared/Sum";
import { Eyelet } from "@/shared/Eyelet";
import { Banner } from "@/shared/Banner";
import { Icon } from "@/shared/Icon";
import { Keypad } from "@/shared/Keypad";
import { SendingLine } from "@/shared/Sending";
import { Back } from "@/shared/Back";
import { Sheet } from "@/shared/Sheet";
import { ScreenHeader } from "@/shared/ScreenHeader";
import { Sticker } from "@/shared/Sticker";
import {
  PaperBanner,
  PaperFields,
  paperRefusal,
  paperText,
  takenBy,
  usePaperMark,
} from "@/sales/paperMark";
import type { PaperBody } from "@/sales/paperMark";
import { paidDuringOutage } from "@/sales/types";
import { submitCreditCommand, useCreditCommand } from "./commands";
import { goodsOf, shortDay, shortWhen } from "./format";
import { Paid } from "./Paid";
import { askForPhone, erasedCustomer, statusLabels } from "./types";
import type { Credit, CreditEntry, CustomerPage, Erasure } from "./types";

/**
 * What the owner's erasure did: how many closed debts lost the customer, and
 * how many open ones keep them. Those are erased by their own term once
 * closed, or by the owner again (owner decision, 2026-10-09; ADR-0015 §5).
 */
export function erasedText(result: Erasure): string {
  const open =
    result.still_open > 0
      ? ` Відкритих боргів цього покупця: ${String(result.still_open)}. З них дані не стирають; коли їх закриють, стерти можна так само.`
      : "";
  return result.erased > 0
    ? `Дані покупця стерто із закритих боргів${result.network ? "" : " цього магазину"}: ${String(result.erased)}.${open}`
    : `Дані покупця вже стерто.${open}`;
}

/**
 * What a history line was, and how money moved (ADR-0012 §B12): «Внесок ·
 * готівка»; «Повернення товару»; «Списано». A payment recorded before the
 * way was asked reads «не вказано», and is never guessed (owner decision,
 * 2026-10-04).
 */
export function entryWhat(entry: CreditEntry): string {
  if (entry.kind === "PAYMENT")
    return `Внесок · ${
      entry.payment_method
        ? methodLabels[entry.payment_method].toLowerCase()
        : notStated
    }${entry.corrected ? " (виправлено)" : ""}`;
  return entry.kind === "RETURN" ? "Повернення товару" : "Списано";
}

/**
 * When, and who: «01.10, 13:00 · Оля», then where another store took it, a
 * payment from paper's mark, and the money a return handed back. The mark
 * is a warning's (credits task list, P2-4).
 */
export function entryMeta(
  entry: CreditEntry,
  when = true,
): { text: string; paper?: true }[] {
  const parts: { text: string; paper?: true }[] = when
    ? [{ text: shortWhen(entry.at) }]
    : [];
  if (entry.outage)
    parts.push(
      { text: paperText("payment", entry.outage), paper: true },
      { text: `внесено: ${visible(entry.by)}` },
    );
  else parts.push({ text: visible(entry.by) });
  // The store took it: never a verb of the person before it.
  if (entry.taken_at)
    parts.push({ text: `прийняв магазин «${visible(entry.taken_at)}»` });
  if (entry.kind === "RETURN" && (kopecks(entry.cash_back) ?? 0n) > 0n)
    parts.push({
      text: `повернено ${money(entry.cash_back)}${
        isTillMethod(entry.payment_method)
          ? ` ${refundHow[entry.payment_method]}`
          : ""
      }${entry.corrected ? ", виправлено" : ""}`,
    });
  return parts;
}

/** The debt's history, a line an entry, the newest first (spec §6.21), as
 * the customer's card and an invoice's «Історія» say it (audit 2026-11-22,
 * money P2-3's twin, forwarded): the server answers the oldest first, so
 * its order is turned; nothing is counted. */
function History({ credit, id }: { credit: Credit; id?: string }): JSX.Element {
  return (
    <ul id={id} className="history" aria-label="Історія боргу">
      {credit.entries
        .map((entry, index) => ({ entry, index }))
        .reverse()
        .map(({ entry, index }) => (
          <li className="history-row" key={`${entry.at}:${String(index)}`}>
            <span className="history-main">
              <span className="history-what">{entryWhat(entry)}</span>
              <span className="history-meta">
                {entryMeta(entry).map((part, at) => (
                  <Fragment key={at}>
                    {at > 0 && " · "}
                    {part.paper ? (
                      <span className="paper-meta">{part.text}</span>
                    ) : (
                      part.text
                    )}
                  </Fragment>
                ))}
              </span>
              {entry.note && (
                <span className="history-meta">{visible(entry.note)}</span>
              )}
              {entry.kind === "WRITE_OFF" && entry.note === null && (
                <span className="history-meta">
                  причину стерто разом з даними покупця
                </span>
              )}
            </span>
            <span className="history-sum">{money(entry.amount)}</span>
          </li>
        ))}
    </ul>
  );
}

/** A sum that is not one to the kopeck. */
const sumUnread = "Вкажіть суму внеску з точністю до копійок.";

/**
 * «Сплачено 1 000,00 грн з 3 000,00 грн», and what came back or was written
 * off, when anything did: every sum the server's.
 */
export function paidText(credit: Credit): string {
  const parts = [`Сплачено ${money(credit.paid)} з ${money(credit.amount)}`];
  if ((kopecks(credit.returned) ?? 0n) > 0n)
    parts.push(
      `повернено товару на ${money(credit.returned)}${
        (kopecks(credit.cash_back) ?? 0n) > 0n
          ? `, з них грошима ${money(credit.cash_back)}`
          : ""
      }`,
    );
  if ((kopecks(credit.written_off) ?? 0n) > 0n)
    parts.push(`списано ${money(credit.written_off)}`);
  return parts.join(" · ");
}

/** «· останній внесок 19.10», after what is paid (spec S21). */
function lastPaid(credit: Credit): string {
  return credit.last_payment_at
    ? ` · останній внесок ${shortDay(credit.last_payment_at)}`
    : "";
}

/** How much of the debt is closed, for the bar under what is owed: a look,
 * never a number to read (credits task list, P0-3). */
export function closedShare(credit: Credit): number {
  const amount = kopecks(credit.amount) ?? 0n;
  const owed = kopecks(credit.owed) ?? 0n;
  if (amount <= 0n) return 0;
  return Number(((amount - owed) * 100n) / amount);
}

/**
 * One debt (credits task list, P0-3, P0-4): who, what they took and since
 * when in one line; what they owe, large, and how much of it is paid; the
 * history a line an entry; writing off and erasing, the owner's, behind its
 * ⋯. Its payment is taken on S21, by Telegram's MainButton «Внесок» — the
 * dock's one button outside Telegram («Усе на бірці» sections task list,
 * P0-5); opened from the till, it is S21 itself.
 */
export function Debt({
  store,
  token,
  journalKey,
  blocked,
  readOnly,
  networkOwner,
  mayErase,
  credit,
  changed,
  back,
  backTo = "До боргів",
  till,
  deposit,
  takenAt,
}: {
  store: Store;
  token: string;
  journalKey: string;
  blocked: boolean;
  readOnly: boolean;
  networkOwner: boolean;
  mayErase: boolean;
  credit: Credit;
  changed: (credit: Credit) => void;
  back: () => void;
  /** Where «←» leads: the list, or the customer's card it was opened from. */
  backTo?: string;
  /**
   * Opened from the till's «Внесок» (spec S21; «Усе на бірці» task list,
   * P0-3): the payment alone, its sum on the app's own keypad; writing off
   * and erasing stay on the debt opened from «Ще» › «Покупці». `task` is told while
   * the payment's form stands, so the menu steps aside.
   */
  till?: { task: (shown: boolean) => void };
  /** «Внесок»: S21 on this debt, from «Покупці». */
  deposit?: () => void;
  /** Another store's debt, read here: the store that takes its payments
   * («Усе на бірці» sections task list, P0-5). */
  takenAt?: string;
}): JSX.Element {
  const { busy, pending, firstSend } = useCreditCommand();
  const [commandId, setCommandId] = useState(() => crypto.randomUUID());
  const [amount, setAmount] = useState("");
  const [problem, setProblem] = useState<string | null>(null);
  const [done, setDone] = useState<string | null>(null);
  // A payment or a write-off recorded: its result, in place of the form
  // (P0-5), until the seller goes on.
  const [paid, setPaid] = useState<Omit<
    Parameters<typeof Paid>[0],
    "next"
  > | null>(null);
  // Every good of the debt, on a tap (owner decision, 2026-10-18).
  const [allGoods, setAllGoods] = useState(false);
  // An erasure asked of the server: «←» waits for its answer.
  const [erasing, setErasing] = useState(false);
  // The ⋯'s sheet over the debt: «Внесок» steps aside.
  const [acting, setActing] = useState(false);
  const cache = useQueryClient();
  // Another store's debt, paid here because that one does not trade.
  const elsewhere = credit.store_id !== store.id;
  const owed = kopecks(credit.owed) ?? 0n;
  const working = busy || pending !== null;
  // What is sent for the first time (spec §6.5; «Усе на бірці» task list,
  // P0-2): the payment's way turns its ring, the others step back. A kept
  // one checked again is its stub's to say, not the dock's.
  const sending = busy && firstSend ? pending : null;
  const pressing =
    sending?.body.kind === "payment" ? sending.body.payment_method : null;
  // Paper mode: the till's switch (`@/sales/paper`); the paper's time is
  // this payment's own (owner decision, 2026-10-10; ADR-0021).
  const paperMark = usePaperMark(store, token, journalKey, "credit");
  // A payment is taken here on a debt still owed, in a store that trades.
  const takes = credit.status === "OPEN" && !readOnly;
  // «Внесок» from «Покупці»: Telegram's MainButton, or outside it the
  // dock's one button, while the debt is owed here and no result stands.
  const main = useMainButton(
    "Внесок",
    () => {
      deposit?.();
    },
    {
      shown:
        !till && takes && deposit !== undefined && paid === null && !acting,
      active: !blocked && !working,
    },
  );
  const panelRef = useRef<HTMLDivElement>(null);
  // Room for the panel while it stands: the result unmounts it, and
  // «Відкрити борг» brings a new one, measured again (review, 2026-10-18).
  usePanelRoom(
    panelRef,
    takes &&
      paid === null &&
      (till !== undefined || (deposit !== undefined && !main)),
  );
  // Opened from a row far down a list or a card: the debt begins at its
  // top.
  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);
  // Back from the result to the debt: the eye and a screen reader begin
  // again at its name, not at the page's top.
  const name = useRef<HTMLHeadingElement>(null);
  const reopened = useRef(false);
  useEffect(() => {
    if (paid !== null || !reopened.current) return;
    reopened.current = false;
    name.current?.focus();
  }, [paid]);
  // Every good, once opened, is where focus goes: the tapped «+ ще N» is
  // gone.
  const goodsList = useRef<HTMLUListElement>(null);
  useEffect(() => {
    if (allGoods) goodsList.current?.focus();
  }, [allGoods]);
  // «1500,» is a sum still being typed: read as 1500, so the ways and the
  // line over the keys never blink under the finger, as an invoice's
  // payment (audit 2026-11-18, sale P2-1); what is sent is the sum shown.
  const cents = typedKopecks(amount);
  const typed = cents !== null && cents > 0n;
  // A sum typed and not yet taken: Telegram asks before Бірка closes (spec
  // §4.4; «Усе на бірці» task list, P1-2).
  useAskBeforeClosing(takes && paid === null && amount.trim() !== "");
  // The till's: more than the debt shown is never pressed (spec S21; G9,
  // which the server still checks). The ways are dark, and the line says
  // why, with no request.
  const over = till !== undefined && cents !== null && cents > owed;
  // A refusal of the sum pressed says it all, the debt read again under it:
  // the line waits until the sum is changed, which clears the refusal.
  const overSaid = over && problem === null;
  const overLine = useId();
  const [history, setHistory] = useState(false);
  const historyList = useId();
  // The menu steps aside while the payment's form stands (spec S21), and is
  // back before the result is painted: its dock on the menu from the first
  // frame (audit 2026-11-13, sale P1-2).
  const task = till?.task;
  const tasking = takes && paid === null;
  useLayoutEffect(() => {
    task?.(tasking);
  }, [task, tasking]);
  useEffect(
    () => () => {
      task?.(false);
    },
    [task],
  );
  // What the customer owes this store in all once a payment is recorded,
  // read again by their phone (spec S22): its place held until it is read.
  // Another store's debt taken here is that store's, and says nothing.
  const [recorded, setRecorded] = useState(0);
  const phone = credit.customer_phone?.replace(/\D/g, "") ?? "";
  const inAll = useQuery({
    queryKey: ["credits", store.id, "owed-in-all", credit.id, recorded],
    queryFn: () =>
      api<CustomerPage>(
        `/credits/customers?store_id=${store.id}&limit=5&query=${phone}`,
        token,
      ),
    enabled:
      till !== undefined &&
      paid?.kind === "payment" &&
      !elsewhere &&
      phone !== "",
    retry: false,
  });
  const whole = inAll.data?.items.find((each) =>
    each.credits.some((debt) => debt.id === credit.id),
  );
  // A refusal, or what was done, is seen where it is said, above the panel
  // (P0-4) — each time it is said, the same words again included.
  const said = useRef<HTMLParagraphElement>(null);
  const [told, setTold] = useState(0);
  function tell(text: string): void {
    setProblem(text);
    setTold((n) => n + 1);
  }
  useEffect(() => {
    if (told > 0) said.current?.scrollIntoView({ block: "nearest" });
  }, [told]);
  const result = useRef<HTMLParagraphElement>(null);
  useEffect(() => {
    if (done !== null) result.current?.scrollIntoView({ block: "nearest" });
  }, [done]);

  async function send(body: {
    kind: "payment";
    amount: string;
    payment_method: TillMethod;
    elsewhere?: boolean;
    outage?: PaperBody;
    goods?: string[];
  }): Promise<void> {
    setProblem(null);
    setDone(null);
    const outcome = await submitCreditCommand(journalKey, token, {
      // A new transport key per attempt; the payment's identity is
      // `command_id`, which is what makes a late retry safe.
      key: crypto.randomUUID(),
      body: {
        ...body,
        store_id: store.id,
        credit_id: credit.id,
        command_id: commandId,
      },
    });
    // A buzz in the hand once the server answers, as at the till and in
    // «Повернення» (P0-5); a lost answer is its journal's warning (spec
    // §4.4; «Усе на бірці» task list, P1-2); one confirmed later, a success
    // once, felt where it is confirmed (`checkCredit`; audit 2026-11-24,
    // sale P2-1).
    if (outcome.kind === "done") {
      buzz("success");
      setRecorded((count) => count + 1);
      setCommandId(crypto.randomUUID());
      setAmount("");
      setPaid({
        kind: "payment",
        amount: body.amount,
        way: body.payment_method,
        // The mark as sent, named as it was chosen: the paper's pill as the
        // history says it (credits task list, P0-5).
        paper: body.outage
          ? {
              by_user_id: body.outage.by_user_id,
              by: paperMark.named?.display_name ?? null,
              at: body.outage.at,
              first_days: body.outage.first_days === true,
            }
          : null,
        credit: outcome.result,
        said: `${paymentTaken(body.amount, body.payment_method, !!body.outage, body.outage?.first_days === true)} ${
          outcome.result.status === "SETTLED"
            ? "Борг сплачено повністю."
            : `Залишок боргу ${money(outcome.result.owed)}.`
        }`,
      });
      if (body.outage) paperMark.forgetTime();
      changed(outcome.result);
    } else if (outcome.kind === "refused") {
      buzz("error");
      setCommandId(crypto.randomUUID());
      tell(pressRefusalText(outcome.error, "payment", body.payment_method));
      paperMark.refused(outcome.error);
      // Refused because the debt moved on — another payment, a return: show
      // it as it is now, and the refusal brought over the dock again, as an
      // invoice's payment does: what is owed may take another line (review
      // of audit 2026-11-28, money P2-1 (б)).
      try {
        changed(
          await api<Credit>(
            `/credits/${credit.id}${elsewhere ? `?store_id=${store.id}` : ""}`,
            token,
          ),
        );
        setTold((n) => n + 1);
      } catch {
        // What was shown stays; the refusal says what to do.
      }
    }
  }

  function pay(way: TillMethod): void {
    // From paper, nothing is sent until the series says which paper it is
    // (owner decision, 2026-10-16): the buttons wait, and so does this.
    if (!paperMark.ready) return;
    if (cents === null || cents <= 0n) {
      tell(sumUnread);
      return;
    }
    if (cents > owed) {
      // The same words as the server's refusal: a sum typed from paper may
      // have been taken already (owner decision, 2026-10-07). Never pressed:
      // S21 is the till's, whose ways are dark over the debt (`over`), so
      // nothing is felt here (audit 2026-11-28, frame P2-2).
      tell(moreThanOwed(credit.owed, way));
      return;
    }
    const outage = paperMark.body();
    void send({
      kind: "payment",
      amount: decimal(cents),
      payment_method: way,
      ...(elsewhere ? { elsewhere: true } : {}),
      ...(outage ? { outage } : {}),
      // Kept beside the attempt for its banner, never sent (P1-2).
      goods: credit.goods,
    });
  }

  const [firstGood, ...moreGoods] = credit.goods.map(visible);
  const goodsOpener = moreGoods.length > 0 && !allGoods && (
    <>
      {" "}
      <button
        type="button"
        className="more-goods"
        onClick={() => {
          setAllGoods(true);
        }}
      >
        + ще {moreGoods.length}
      </button>
    </>
  );
  const goods = allGoods && moreGoods.length > 0 && (
    <ul
      ref={goodsList}
      className="debt-goods"
      aria-label="Товари боргу"
      tabIndex={-1}
    >
      {[firstGood, ...moreGoods].map((good, index) => (
        <li key={index}>{good}</li>
      ))}
    </ul>
  );
  const customerName = visible(credit.customer_name ?? erasedCustomer);
  const paidResult = paid && (
    <Paid
      {...paid}
      {...(till && paid.kind === "payment" && !elsewhere && phone !== ""
        ? {
            total:
              inAll.isPending && inAll.fetchStatus !== "idle" ? (
                // Its place while it is read, so nothing moves when it
                // comes.
                <p className="paid-total" aria-hidden="true">
                  <span className="skeleton-line">
                    <span>Усього винні 0 000,00 грн</span>
                  </span>
                </p>
              ) : whole && (kopecks(whole.owed) ?? 0n) > 0n ? (
                <p className="paid-total">
                  Усього винні магазину «{visible(store.name)}»{" "}
                  {money(whole.owed)}
                </p>
              ) : null,
          }
        : {})}
      next={{
        back,
        backTo,
        debt: () => {
          reopened.current = true;
          setPaid(null);
        },
      }}
    />
  );

  // Recorded: its own result's screen, in place of the debt's — no «←»,
  // nothing of the form (spec S22; audit 2026-11-13, sale P1-1).
  if (paidResult) return paidResult;

  if (till)
    // The till's payment (spec S21): what they took for a title, who and
    // where under it; what is owed large; the history on a tap; the sum on
    // the app's keypad and the three ways under the thumb.
    return (
      <>
        <ScreenHeader
          ref={name}
          focusable
          className="debt-title"
          title={
            <>
              {firstGood ?? customerName}
              {goodsOpener}
            </>
          }
          back={
            <Back go={back} held={working}>
              <span aria-hidden="true">← </span>
              {backTo}
            </Back>
          }
          // Who and where, the screen's one line of context (spec S21;
          // audit after stage 2, sale P1-3): in the store's and the
          // person's place, the debt's store named in it.
          context={`${customerName} · «${visible(credit.store_name)}» · з ${shortDay(credit.opened_at)}`}
        />
        <section
          className={
            // Held whenever its keypad is — a kept operation of another
            // journal's, or its own payment kept and sent, waiting or lost
            // (audit 2026-11-15, sale P2-5).
            blocked || working
              ? "credits debt-detail debt-till till-held"
              : "credits debt-detail debt-till"
          }
        >
          {/* From paper: its banner at the top, as the till's (stage 2,
              orders task list, P0-4). */}
          {takes && <PaperBanner mark={paperMark} what="payment" />}
          {goods}
          {credit.status === "OPEN" ? (
            <div className="owed-card" role="group" aria-label="Скільки винні">
              <p className="owed-what">
                <Icon name="owed" size={20} />
                Винні
              </p>
              <p className="owed-sum">
                <Sum value={money(credit.owed)} />
              </p>
              <div className="debt-bar" aria-hidden="true">
                <span style={{ width: `${String(closedShare(credit))}%` }} />
              </div>
              <p className="owed-count">
                {paidText(credit)}
                {lastPaid(credit)}
              </p>
            </div>
          ) : (
            <div className="debt-closed">
              <p>
                <Sticker
                  tone={credit.status === "WRITTEN_OFF" ? "offline" : "paid"}
                >
                  {statusLabels[credit.status]}
                </Sticker>
                {credit.closed_at && ` Закрито ${shortDay(credit.closed_at)}`}
              </p>
              <p className="hint">{paidText(credit)}</p>
            </div>
          )}
          {credit.entries.length > 0 && (
            // In place, on a tap: it never pushes the ways down (spec
            // S21).
            <Fold
              open={history}
              toggle={() => {
                setHistory(!history);
              }}
              controls={historyList}
              className="history-toggle"
            >
              Історія · {number(credit.entries.length)}
            </Fold>
          )}
          {history && <History credit={credit} id={historyList} />}
          {takes && (
            // From paper, over the keypad, as on the debt.
            <fieldset className="pay-in" disabled={blocked || working}>
              <legend className="visually-hidden">Внесок з паперу</legend>
              <PaperFields mark={paperMark} what="payment" storeId={store.id} />
            </fieldset>
          )}
          {problem && (
            <p role="alert" ref={said}>
              {problem}
            </p>
          )}
          {elsewhere && (
            // The store's state, as «Накладні» say it: the grey plate and its
            // «і» (audit 2026-11-15, goods' observation; frame P2-8). Under
            // what is owed, last over the keypad: over «Винні» it pushed the
            // sum under the dock on a short phone — «Внесок приймаєте ви»
            // over what takes it (audit 2026-11-28, sale P2-2; one order with
            // an invoice's payment, money P2-1).
            <Banner kind="blocked" as="div">
              <p>
                Продано в «{visible(credit.store_name)}» (
                {credit.store_state === "ARCHIVED" ? "закрито" : "заблоковано"}
                ). Внесок приймаєте ви, борг — за «{visible(credit.store_name)}».
              </p>
            </Banner>
          )}
          {takes && (
            <div
              className="pay-panel till-dock"
              role="group"
              aria-label="Внесок"
              ref={panelRef}
            >
              <Keypad
                label="Сума, грн"
                value={amount}
                change={(sum) => {
                  setAmount(sum);
                  setProblem(null);
                }}
                disabled={blocked || working}
                invalid={over}
                {...(overSaid ? { describedBy: overLine } : {})}
                aside={
                  <button
                    type="button"
                    className="quiet keypad-all"
                    disabled={blocked || working}
                    onClick={() => {
                      setAmount(asInput(credit.owed));
                      setProblem(null);
                    }}
                  >
                    Увесь залишок {money(credit.owed)}
                  </button>
                }
              />
              {overSaid && (
                <p id={overLine} className="pay-over" role="alert">
                  {overText(credit.owed)}
                </p>
              )}
              <SendingLine busy={pressing !== null} />
              <div className="pay-ways">
                {tillMethods.map((way) => (
                  <button
                    key={way}
                    type="button"
                    className={
                      pressing === null
                        ? undefined
                        : pressing === way
                          ? "pressed"
                          : "stepped-back"
                    }
                    disabled={
                      blocked || working || !paperMark.ready || !typed || over
                    }
                    onClick={() => {
                      pay(way);
                    }}
                  >
                    {pressing === way && <Eyelet state="spin" size={20} />}
                    {paperMark.paper
                      ? `З паперу · ${methodLabels[way]}`
                      : methodLabels[way]}
                  </button>
                ))}
              </div>
              {paperMark.paper && (
                <p className="pay-seller">{takenBy(paperMark)}</p>
              )}
            </div>
          )}
        </section>
      </>
    );

  // The owner's, behind the ⋯ beside the name (spec S20; «Усе на бірці»
  // sections task list, P0-5).
  const rights = debtRights(store, credit, {
    readOnly,
    networkOwner,
    mayErase,
  });
  return (
    <>
      <ScreenHeader
        ref={name}
        focusable
        title={customerName}
        back={
          <Back go={back} held={working || erasing}>
            <span aria-hidden="true">← </span>
            {backTo}
          </Back>
        }
        aside={
          <DebtActions
            store={store}
            token={token}
            journalKey={journalKey}
            blocked={blocked}
            credit={credit}
            {...rights}
            changed={changed}
            holding={setErasing}
            written={(result) => {
              setDone(null);
              setProblem(null);
              setPaid({
                kind: "write-off",
                amount: result.written_off,
                way: null,
                paper: null,
                credit: result,
                said: `Борг списано: ${money(result.written_off)}.`,
              });
              changed(result);
            }}
            erased={(result) => {
              setProblem(null);
              setDone(erasedText(result));
              changed(result.credit);
              // The customer is erased in every store of the network.
              void cache.invalidateQueries({ queryKey: ["credits"] });
            }}
            refused={(text) => {
              setDone(null);
              tell(text);
            }}
            opened={setActing}
          />
        }
      />
      <section className="credits debt-detail">
        {credit.customer_phone === null && credit.customer_erased_at && (
          <p className="hint">
            Ім’я й телефон стерто {shortDay(credit.customer_erased_at)}. Суми
            лишаються.
          </p>
        )}
        {/* Who, what they took, since when: one line (P0-3). */}
        <p className="hint debt-context">
          {credit.customer_phone && (
            <>
              <a
                className="debt-phone"
                href={`tel:${credit.customer_phone.replace(/[^\d+]/g, "")}`}
              >
                {visible(credit.customer_phone)}
              </a>
              {" · "}
            </>
          )}
          {firstGood && (
            <>
              {firstGood}
              {goodsOpener}
              {" · "}
            </>
          )}
          з {shortDay(credit.opened_at)}
        </p>
        {goods}
        {elsewhere && (
          <Banner kind="blocked" as="div">
            <p>
              Продано в «{visible(credit.store_name)}» (
              {credit.store_state === "ARCHIVED" ? "закрито" : "заблоковано"}).
              Внесок приймаєте ви, борг — за «{visible(credit.store_name)}».
            </p>
          </Banner>
        )}
        {credit.status === "OPEN" ? (
          // What they owe, first and large (P0-3): «скільки я ще винна?».
          <div className="owed-card" role="group" aria-label="Скільки винні">
            {/* As S21's: the debt's glyph and word (audit 2026-11-13, sale
                P2-4). */}
            <p className="owed-what">
              <Icon name="owed" size={20} />
              Винні
            </p>
            <p className="owed-sum">
              <Sum value={money(credit.owed)} />
            </p>
            <div className="debt-bar" aria-hidden="true">
              <span style={{ width: `${String(closedShare(credit))}%` }} />
            </div>
            <p className="owed-count">{paidText(credit)}</p>
          </div>
        ) : (
          <div className="debt-closed">
            <p>
              <Sticker
                tone={credit.status === "WRITTEN_OFF" ? "offline" : "paid"}
              >
                {statusLabels[credit.status]}
              </Sticker>
              {credit.closed_at && ` Закрито ${shortDay(credit.closed_at)}`}
            </p>
            <p className="hint">{paidText(credit)}</p>
          </div>
        )}
        {credit.status === "OPEN" && takenAt !== undefined && (
          // Another store's debt: paid where it was sold (spec S20).
          <p className="hint">Внесок приймає «{visible(takenAt)}»</p>
        )}
        {/* An erasure from Telegram's popup on its way: past 3 s «Ще
            надсилаємо…» where its answer will stand (audit 2026-11-28, sale
            P2-1 (а)); its sheet's own line outside Telegram. */}
        <SendingLine busy={erasing && popupHere()} inline />
        {done && (
          <p role="status" ref={result}>
            {done}
          </p>
        )}
        {problem && (
          <p role="alert" ref={said}>
            {problem}
          </p>
        )}
        {/* The section's caption, as on S20 (audit 2026-11-13, sale P2-4). */}
        <h3 className="t-label customer-history-title">Історія</h3>
        <History credit={credit} />
        {takes && deposit && !main && (
          // Outside Telegram, its MainButton as the dock's one button.
          <div className="pay-panel order-dock" ref={panelRef}>
            <button
              type="button"
              className="main-mimic"
              disabled={blocked || working}
              onClick={deposit}
            >
              Внесок
            </button>
          </div>
        )}
      </section>
    </>
  );
}

/**
 * Who may do what to a debt behind its ⋯: the owner writes off; for a
 * store that does not trade, the network's. A store's owner erases in their
 * store, while it trades (owner, 2026-10-09); the network's owner anywhere.
 */
export function debtRights(
  store: Store,
  credit: Credit,
  {
    readOnly,
    networkOwner,
    mayErase,
  }: { readOnly: boolean; networkOwner: boolean; mayErase: boolean },
): { writeOff: boolean; erase: "network" | "store" | null } {
  const mayWriteOff =
    credit.store_state === "ACTIVE"
      ? !readOnly && store.permissions.includes("credit:write_off")
      : networkOwner;
  const erasesHere =
    !readOnly &&
    credit.store_id === store.id &&
    store.permissions.includes("credit:erase_customer");
  return {
    writeOff: credit.status === "OPEN" && mayWriteOff,
    erase:
      credit.status !== "OPEN" && credit.customer_erased_at === null
        ? mayErase
          ? "network"
          : erasesHere
            ? "store"
            : null
        : null,
  };
}

/**
 * What the owner does to one debt, behind its ⋯ (spec S20; «Усе на бірці»
 * sections task list, P0-5): rare, so first a sheet that names the debt and
 * holds what may be done. «Списати борг» on one still owed: a sheet that
 * says what closes, asks why, and «Так, списати …» (owner decision,
 * 2026-10-01). «Стерти дані покупця» on a closed one: asked in Telegram's
 * own popup, its yes the destructive one, or outside Telegram in the sheet
 * (owner decision, 2026-10-09; ADR-0015). Nothing for whoever may do
 * neither.
 */
export function DebtActions({
  store,
  token,
  journalKey,
  blocked,
  credit,
  writeOff,
  erase,
  changed,
  holding,
  written,
  erased,
  refused,
  opened,
}: {
  store: Store;
  token: string;
  journalKey: string;
  blocked: boolean;
  credit: Credit;
  /** This person writes this debt off now. */
  writeOff: boolean;
  /** Its customer erased from the network's closed debts, or this store's. */
  erase: "network" | "store" | null;
  /** The debt as it is now, read again after a refusal. */
  changed: (credit: Credit) => void;
  /** An erasure asked: whatever leaves the screen waits for its answer. */
  holding: (held: boolean) => void;
  written: (credit: Credit) => void;
  erased: (result: Erasure) => void;
  /** A refusal, said on the screen: the sheet is gone. */
  refused: (text: string) => void;
  /** A sheet of its own is over the screen: its MainButton steps aside. */
  opened?: (open: boolean) => void;
}): JSX.Element | null {
  const { busy, pending, firstSend } = useCreditCommand();
  const working = busy || pending !== null;
  const writingOff = busy && firstSend && pending?.body.kind === "write-off";
  const [view, setView] = useState<"menu" | "write-off" | "erase" | null>(null);
  const [reason, setReason] = useState("");
  const [commandId, setCommandId] = useState(() => crypto.randomUUID());
  const [erasing, setErasing] = useState(false);
  const opener = useRef<HTMLButtonElement>(null);
  const why = useRef<HTMLTextAreaElement>(null);
  const hint = useId();
  useEffect(() => {
    if (view === "write-off") why.current?.focus();
  }, [view]);
  const open = view !== null;
  useEffect(() => {
    opened?.(open);
    // Gone with its sheet open — the debt read again into rows — it is
    // closed: the card's MainButton comes back.
    return () => {
      if (open) opened?.(false);
    };
  }, [opened, open]);
  if (!writeOff && erase === null) return null;
  const elsewhere = credit.store_id !== store.id;
  const close = (): void => {
    setView(null);
  };
  async function readAgain(): Promise<void> {
    try {
      changed(
        await api<Credit>(
          `/credits/${credit.id}${elsewhere ? `?store_id=${store.id}` : ""}`,
          token,
        ),
      );
    } catch {
      // What was shown stays; the refusal says what to do.
    }
  }
  async function sendWriteOff(): Promise<void> {
    const outcome = await submitCreditCommand(journalKey, token, {
      // A new transport key per attempt; the write-off's identity is
      // `command_id`, which is what makes a late retry safe.
      key: crypto.randomUUID(),
      body: {
        kind: "write-off",
        store_id: store.id,
        credit_id: credit.id,
        command_id: commandId,
        reason: reason.trim(),
      },
    });
    // A buzz in the hand once the server answers (spec §4.4); a lost
    // answer is its journal's, kept over every screen.
    if (outcome.kind === "done") {
      buzz("success");
      setCommandId(crypto.randomUUID());
      setReason("");
      setView(null);
      written(outcome.result);
    } else if (outcome.kind === "refused") {
      buzz("error");
      setCommandId(crypto.randomUUID());
      setView(null);
      refused(pressRefusalText(outcome.error, "write-off"));
      // Refused because the debt moved on: shown as it is now.
      await readAgain();
    } else setView(null);
  }
  async function sendErase(): Promise<void> {
    setErasing(true);
    holding(true);
    try {
      // A body makes it a POST; the command takes nothing in it. Not a money
      // command, and the same whenever repeated, so it is sent directly
      // rather than through the journal.
      const result = await api<Erasure>(
        `/credits/${credit.id}/erase-customer`,
        token,
        {},
      );
      // Felt once the server has erased, as «Списати борг» beside it; a
      // refusal the server said, an error; no answer, nothing — the words
      // say to press again (audit 2026-11-25, sale P2-1 (б)).
      buzz("success");
      setView(null);
      erased(result);
    } catch (error) {
      buzzRefusal(error);
      setView(null);
      // What was not done, then the step — never «спробуйте ще раз» on a
      // write; the server's own failure, pressed again, which is safe
      // (owner, 2026-11-11, В-П1 (б); audit after stage 2, sale P2-5).
      const said = refusalText(error);
      refused(
        failedWrite(error, said, "Дані покупця не стерто.") ??
          inOwnWords(
            said,
            "Дані покупця не стерто.",
            "Дані покупця не стерто: борг щойно змінився — перегляньте його.",
          ),
      );
      // The wait ends with the answer: the debt read again after it is the
      // page's own, never the press's — no «Ще надсилаємо…» by the refusal,
      // no ring on the ⋯ the sheet asked from (review).
      setErasing(false);
      holding(false);
      // Changed in a way it does not name: the debt shown as it is now.
      if (isConflict(error)) await readAgain();
    } finally {
      setErasing(false);
      holding(false);
    }
  }
  const eraseWords = `Ім’я й телефон покупця зникнуть з усіх закритих боргів ${
    erase === "network" ? "мережі" : "цього магазину"
  } з цим телефоном. Суми лишаються. Скасувати це не можна.`;
  return (
    <>
      {/* Its erasure asked from Telegram's popup, no sheet of its own: it
          is the press, drawn so — the eyelet's ring in its icon's place, in
          ink (spec §6.5; audit 2026-11-28, sale P2-1 (а)). */}
      <button
        type="button"
        className={erasing && view === null ? "debt-more pressed" : "debt-more"}
        ref={opener}
        aria-label="Дії з боргом"
        aria-haspopup="dialog"
        disabled={working || erasing}
        onClick={() => {
          setView("menu");
        }}
      >
        {erasing && view === null ? (
          <Eyelet state="spin" size={20} />
        ) : (
          <Icon name="tab-more" />
        )}
      </button>
      {view === "menu" && (
        <Sheet title={goodsOf(credit)} close={close} fallback={opener}>
          <div className="debt-more-ways">
            {writeOff && (
              <button
                type="button"
                className="sheet-way"
                disabled={blocked || working}
                onClick={() => {
                  setView("write-off");
                }}
              >
                Списати борг
              </button>
            )}
            {erase !== null && (
              <button
                type="button"
                className="sheet-way danger-way"
                disabled={working || erasing}
                onClick={() => {
                  if (popupHere()) {
                    setView(null);
                    void askPopup("Стерти дані покупця?", eraseWords, [
                      { id: "keep", text: "Скасувати" },
                      {
                        id: "erase",
                        text: "Так, стерти дані покупця",
                        destructive: true,
                      },
                    ]).then((pressed) => {
                      if (pressed === "erase") void sendErase();
                    });
                    return;
                  }
                  setView("erase");
                }}
              >
                Стерти дані покупця
              </button>
            )}
          </div>
        </Sheet>
      )}
      {view === "write-off" && (
        <Sheet
          title="Списати борг"
          close={close}
          fallback={opener}
          foot={
            <>
              <SendingLine busy={writingOff} />
              <div className="actions confirm-foot">
                <button
                  type="button"
                  className={writingOff ? "primary pressed" : "primary"}
                  disabled={reason.trim() === "" || blocked || working}
                  onClick={() => {
                    void sendWriteOff();
                  }}
                >
                  {writingOff && <Eyelet state="spin" size={20} />}
                  Так, списати {money(credit.owed)}
                </button>
                <button
                  type="button"
                  className="sheet-cancel"
                  disabled={writingOff}
                  onClick={close}
                >
                  Скасувати
                </button>
              </div>
            </>
          }
        >
          <p>
            Борг {money(credit.owed)} закриється без оплати. Скасувати це потім
            не можна.
          </p>
          <label className="write-off-why">
            Чому списуємо
            <textarea
              ref={why}
              enterKeyHint="enter"
              value={reason}
              maxLength={1000}
              aria-describedby={hint}
              disabled={writingOff}
              onChange={(event) => {
                setReason(event.target.value);
              }}
            />
            <NoCustomerData id={hint} />
          </label>
        </Sheet>
      )}
      {view === "erase" && (
        <Sheet
          title="Стерти дані покупця?"
          close={close}
          fallback={opener}
          // Pressed, it waits as «Списати борг» does: drawn, never greyed,
          // «Ще надсилаємо…» over it past 3 s (audit 2026-11-28, sale P2-1
          // (б)).
          foot={
            <>
              <SendingLine busy={erasing} />
              <div className="actions confirm-foot">
                <button
                  type="button"
                  className={erasing ? "primary pressed" : "primary"}
                  disabled={working || erasing}
                  onClick={() => {
                    void sendErase();
                  }}
                >
                  {erasing && <Eyelet state="spin" size={20} />}
                  Так, стерти дані покупця
                </button>
                <button
                  type="button"
                  className="sheet-cancel"
                  disabled={erasing}
                  onClick={close}
                >
                  Скасувати
                </button>
              </div>
            </>
          }
        >
          <p>{eraseWords}</p>
        </Sheet>
      )}
    </>
  );
}

/**
 * «Внесок 300,00 грн прийнято карткою.», or for one typed from paper the
 * same with what the till says of money taken during the outage: never to
 * charge the card again (owner decision, 2026-10-10; ADR-0021). The first
 * days' paper says it with no word of an outage.
 */
export function paymentTaken(
  amount: string,
  way: TillMethod,
  fromPaper: boolean,
  firstDays = false,
): string {
  if (!fromPaper) return `Внесок ${money(amount)} прийнято ${methodHow[way]}.`;
  const paid = paidDuringOutage(way, firstDays);
  return `Внесок ${money(amount)} з паперу записано: ${methodHow[way]}${paid ? ` — ${paid}` : ""}.`;
}

/**
 * How money taken for a debt goes back to the customer: the way it came,
 * never another — cash from the drawer, a card through the terminal, a
 * transfer by transfer (owner decision, 2026-10-07; ADR-0013 §8, G9). After
 * «поверніть покупцю»; cash, and a payment kept from before the way was
 * asked, add nothing.
 */
function backTo(way: TillMethod | null): string {
  return way === "CARD"
    ? " на картку через термінал"
    : way === "TRANSFER"
      ? " переказом"
      : "";
}

/** More than is owed, as the debt shows it: «Це більше, ніж винні:
 * залишок боргу 3 500,00 грн.» */
function overText(owed: string): string {
  return `Це більше, ніж винні: залишок боргу ${money(owed)}.`;
}

/**
 * More than is owed: what is still owed is taken, and the rest goes back the
 * way it came (G9).
 */
function moreThanOwed(owed: string, way: TillMethod | null): string {
  return `Це більше, ніж винні: залишок боргу ${money(owed)}. Прийміть ${money(owed)}, а решту поверніть покупцю${backTo(way)}.`;
}

/**
 * A payment or a write-off refused as it was pressed: what was not recorded
 * first, in the debt's words where the shared ones would speak of an order
 * (credits task list, P2-2), then the step — never «спробуйте ще раз» on a
 * write (owner, 2026-11-11, В-П1 (б); audit after stage 2, sale P2-5). The
 * debt is read again after it.
 */
export function pressRefusalText(
  error: unknown,
  kind: "payment" | "write-off",
  way?: TillMethod | null,
): string {
  const said = refusalText(error, way);
  const what = kind === "payment" ? "Внесок" : "Списання";
  const check = `Перевірте ${kind === "payment" ? "суму" : "причину"}.`;
  if (said === CONFLICT_TEXT)
    return `${what} не записано. Дані боргу змінилися, поки ви працювали: перевірте залишок.`;
  if (said === INVALID_TEXT) return `${what} не записано. ${check}`;
  return failedWrite(error, said, `${what} не записано.`, check) ?? said;
}

/**
 * Why a payment or a write-off was refused. `way` is how the payment was
 * pressed, null for one kept from before the way was asked, and absent for a
 * write-off. A payment taken on paper and typed once the debt was paid
 * meanwhile stays refused, and the money goes back (owner decisions,
 * 2026-10-04 and 2026-10-07; ADR-0013 §8, G9, G19). A kept payment refused
 * on resend says the same (`@/cash/errors`).
 */
export function refusalText(error: unknown, way?: TillMethod | null): string {
  if (error instanceof ApiError) {
    // Typed from paper, refused for its mark (ADR-0021).
    const paper = paperRefusal(error.details.reason, error.details.days);
    if (paper !== null) return paper;
    switch (error.details.reason) {
      case "MORE_THAN_OWED":
        return way === undefined
          ? overText(String(error.details.owed))
          : moreThanOwed(String(error.details.owed), way);
      case "NOT_OWED":
        if (way === undefined) return "За цим продажем уже нічого не винні.";
        // Cash not yet given back is in the drawer: a surplus at the close,
        // with its reason. A card or a transfer is not in it.
        return `За цим продажем уже нічого не винні — внесок не записано. Якщо гроші вже взяли, поверніть їх покупцю${backTo(way)}${
          way === "CASH"
            ? ". Поки не повернули, вони зайві в касі: при закритті вкажіть причину."
            : way === null
              ? "."
              : ". На касу це не впливає."
        }`;
      case "NOTHING_PAID":
        return "Внесок має бути більшим за нуль.";
      case "NO_REASON":
        return "Вкажіть, чому списуємо борг.";
      // Taken on paper in another store while this one was blocked, typed
      // once it works again: a manager decides each case (owner decision,
      // 2026-10-07; G25).
      case "PAID_WHERE_SOLD":
        return "Магазин, де продали, знову працює — внесок приймає він. Передайте папір менеджеру.";
      case "PHONE_REQUIRED":
        return askForPhone;
      case "STILL_OWED":
        return "Борг ще не закрито: дані покупця з нього не стирають. Коли його закриють, стерти можна так само.";
    }
  }
  return errorText(error);
}
