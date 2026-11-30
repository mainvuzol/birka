import { useEffect, useId, useRef, useState } from "react";
import type { JSX, ReactNode } from "react";
import { useQuery } from "@tanstack/react-query";
import { money } from "@/orders/types";
import type { Store } from "@/orders/types";
import { api } from "@/shared/api";
import { Unread } from "@/shared/Unread";
import { Eyelet } from "@/shared/Eyelet";
import { Empty } from "@/shared/Empty";
import { Icon } from "@/shared/Icon";
import { NoCustomerData } from "@/shared/NoCustomerData";
import { Placeholder } from "@/shared/Placeholder";
import type { JournalOutcome } from "@/shared/journal";
import { usePanelRoom } from "@/shared/panel";
import { methodLabels } from "@/shared/payment";
import type { PaymentMethod } from "@/shared/payment";
import { SendingLine } from "@/shared/Sending";
import { WaySticker } from "@/shared/Stub";
import { Sum } from "@/shared/Sum";
import { buzz } from "@/shared/telegram";
import { visible } from "@/shared/visible";
import { Back } from "@/shared/Back";
import { ScreenHeader } from "@/shared/ScreenHeader";
import { cashErrorText, timeOf } from "./errors";
import { correctionDone, wayName, whenOf } from "./format";
import { OperationPlaceholder } from "./Placeholders";
import { targetLabels, waysFor } from "./types";
import type {
  CashAnswer,
  CashBody,
  Correction,
  EventMethod,
  FixTarget,
  MinePage,
} from "./types";

/** Where one operation's sum and way are read. A sale is the server's
 * `GET /cash/sales/{id}/method`; a payment and a return the same, by kind. */
function methodPath(chosen: FixTarget, storeId: string): string {
  const kind = { SALE: "sales", PAYMENT: "payments", REFUND: "refunds" }[
    chosen.target
  ];
  return `/cash/${kind}/${chosen.id}/method?store_id=${storeId}`;
}

/** «20:05» today, «21.10, 18:40» an earlier day: an open period may span
 * days nobody closed (review, 2026-10-22). */
function momentOf(at: string): string {
  return new Date(at).toDateString() === new Date().toDateString()
    ? timeOf(at)
    : whenOf(at);
}

/**
 * One operation's card is a task's screen, as the count (audit 2026-11-13,
 * orders-cash P2-4; spec §3): while it stands, the menu steps aside; the
 * list of operations keeps it. The dock with «Змінити на «…»» stays in its
 * flow under a card that fits the screen, where it stood with the menu, and
 * sticks at the screen's foot, where the menu stood, under a taller one.
 */
export function useTaskWhile(
  shown: boolean,
  task: (shown: boolean) => void,
): void {
  useEffect(() => {
    if (!shown) return;
    task(true);
    return () => {
      task(false);
    };
  }, [shown, task]);
}

/** «← Каса», as on the count's screen; held while a change is on its way. */
function ToCash({
  back,
  held = false,
}: {
  back: () => void;
  held?: boolean;
}): JSX.Element {
  return (
    <Back go={back} held={held} label="Назад до каси">
      <span aria-hidden="true">← </span>Каса
    </Back>
  );
}

/**
 * A seller's own operations of the open period, a row each by time, kind
 * and goods — never a sum nor a way (G16, G32) — and the way of the one they
 * choose (cash task list, P1-3): «Каса», «Змінити спосіб оплати», the
 * operation, the way, «Змінити на «Готівка»». The receipt's «Змінити спосіб
 * оплати» opens its sale straight away, for the owner and managers too.
 */
export function FixStep({
  store,
  token,
  initial,
  kept,
  disabled,
  send,
  back,
  task,
}: {
  store: Store;
  token: string;
  initial: FixTarget | null;
  /** «Каса»'s kept command's banner and words. */
  kept: ReactNode;
  disabled: boolean;
  send: (body: CashBody) => Promise<JournalOutcome<CashAnswer>>;
  /** Back to «Каса»: what was recorded, or null. */
  back: (done: string | null) => void;
  /** The menu steps aside while one operation's card stands. */
  task: (shown: boolean) => void;
}): JSX.Element {
  const [chosen, setChosen] = useState<FixTarget | null>(initial);
  useTaskWhile(chosen !== null, task);
  // A change on its way: no way out until it is answered, as the till's
  // dock holds (review, 2026-11-09).
  const [sending, setSending] = useState(false);
  const mine = useQuery({
    queryKey: ["cash-mine", store.id],
    queryFn: () =>
      api<MinePage>(`/cash/events?store_id=${store.id}&mine=true`, token),
    enabled: chosen === null,
    retry: false,
  });
  const method = useQuery({
    queryKey: ["cash-method", chosen?.target, chosen?.id],
    queryFn: () =>
      api<EventMethod>(
        methodPath(chosen ?? { target: "SALE", id: "" }, store.id),
        token,
      ),
    enabled: chosen !== null,
    retry: false,
  });
  const leave = (
    <ToCash
      held={sending}
      back={() => {
        back(null);
      }}
    />
  );
  const answer = method.data;
  if (chosen)
    return (
      <>
        {/* A row's card under the list's own title: its own screen, at its
            top (audit after stage 2, frame P1-3; review). */}
        <ScreenHeader
          title="Змінити спосіб оплати"
          screen="operation"
          back={leave}
        />
        <section className="cash-fix">
          {kept}
          {method.error ? (
            // A read, never a command: no «Не записано» (review, 2026-10-22).
            <Unread
              error={method.error}
              held={method.isFetching}
              retry={() => {
                void method.refetch();
              }}
            />
          ) : answer === undefined ? (
            <OperationPlaceholder />
          ) : answer.may_change ? (
            <WayCard
              what={`${targetLabels[answer.target]}${
                chosen.at === undefined ? "" : ` · ${momentOf(chosen.at)}`
              }`}
              amount={answer.amount_taken}
              current={answer.method}
              corrected={answer.corrected}
              ways={waysFor(answer.is_order)}
              closedNote={null}
              disabled={disabled}
              sending={sending}
              setSending={setSending}
              send={async (to, note) => {
                const outcome = await send({
                  command: "correction",
                  store_id: store.id,
                  command_id: crypto.randomUUID(),
                  target: answer.target,
                  target_id: answer.target_id,
                  from_method: answer.method,
                  to_method: to,
                  note,
                });
                if (outcome.kind === "done") {
                  buzz("success");
                  back(correctionDone(outcome.result as Correction));
                } else if (outcome.kind === "refused") {
                  buzz("error");
                  // A way changed meanwhile is read again (B6.1).
                  void method.refetch();
                  return cashErrorText(outcome.error, false, "correction");
                }
                // Unknown: held here under «Каса»'s banner until it is known;
                // confirmed, «Каса» leaves it (review, 2026-10-22).
                return null;
              }}
            />
          ) : (
            <p>
              {targetLabels[answer.target]}: {money(answer.amount_taken)} ·{" "}
              {wayName(answer.method)}. Змінити спосіб оплати тепер може лише
              менеджер або власник.
            </p>
          )}
        </section>
      </>
    );
  return (
    <>
      <ScreenHeader
        title="Змінити спосіб оплати"
        screen="operations"
        back={leave}
      />
      <section className="cash-fix">
        {kept}
        {/* The list's caption over its rows, the store's line the one
            context line (audit 2026-11-13, orders-cash P2-2): over their
            places while they are read and over a refused read, as what it
            names; never over the blank tag, which says its words. */}
        {mine.data?.items.length !== 0 && (
          <h2 className="t-label fix-caption">
            Ваші операції після останнього закриття
          </h2>
        )}
        {mine.isPending ? (
          <Placeholder said="Завантажуємо…" rows={3} day={false} block />
        ) : mine.error ? (
          <Unread
            error={mine.error}
            held={mine.isFetching}
            retry={() => {
              void mine.refetch();
            }}
          />
        ) : mine.data.items.length === 0 ? (
          // The blank tag (spec §6.28; orders and «Каса» task list after
          // stage 2, P2-3).
          <Empty title="Після останнього закриття ви ще нічого не провели." />
        ) : (
          <ul className="fix-list list-block" aria-label="Ваші операції">
            {mine.data.items.map((event) => (
              <li key={event.target_id}>
                <button
                  type="button"
                  className="sale-row fix-row"
                  disabled={disabled}
                  onClick={() => {
                    setChosen({
                      target: event.target,
                      id: event.target_id,
                      at: event.at,
                    });
                  }}
                >
                  <span className="fix-time">{momentOf(event.at)}</span>
                  <span className="sale-main">
                    <span className="cash-row-title">
                      {targetLabels[event.target]}
                    </span>
                    <span className="sale-meta">{visible(event.label)}</span>
                  </span>
                  <Icon name="chevron-right" size={16} className="sale-open" />
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  );
}

/**
 * One operation's sum, large, its way now as a pill, and the ways to change
 * it to as the till's buttons — the one it has now not to be chosen — with
 * «Змінити на «Готівка»» in the panel under the thumb (cash task list,
 * P1-3). The seller's and the owner's and managers' alike.
 */
export function WayCard({
  what,
  amount,
  current,
  corrected,
  ways,
  closedNote,
  aside,
  disabled,
  sending,
  setSending,
  send,
}: {
  /** «Продаж · 20:05». */
  what: string;
  amount: string;
  current: PaymentMethod | null;
  corrected: boolean;
  ways: readonly PaymentMethod[];
  closedNote: string | null;
  /** Under the ways: another operation to choose, for whoever lists them. */
  aside?: ReactNode;
  disabled: boolean;
  /** Sent: its ring, and «Ще надсилаємо…» past 3 s, as the till's dock
   * (audit after stage 2, orders-cash P0-1) — the screen's, which holds its
   * way out meanwhile. */
  sending: boolean;
  setSending: (sending: boolean) => void;
  /** The refusal's text, or null. */
  send: (to: PaymentMethod, note: string | null) => Promise<string | null>;
}): JSX.Element {
  const [picked, setTo] = useState<PaymentMethod | null>(null);
  // A way read again as the one it has now is no longer a change (B6.1).
  const to = picked === current ? null : picked;
  const [note, setNote] = useState("");
  const [problem, setProblem] = useState<string | null>(null);
  const hint = useId();
  const panel = useRef<HTMLDivElement>(null);
  const group = useRef<HTMLDivElement>(null);
  usePanelRoom(panel, true);
  return (
    <>
      <div className="fix-card">
        <p className="fix-what">{what}</p>
        <p className="fix-sum">
          <Sum value={money(amount)} />
        </p>
        {/* The way's sticker with its glyph, as on a sale's stub (spec
            S22; stage 2, money task list, P2-1). */}
        <WaySticker
          way={current}
          words={`Зараз: ${wayName(current)}${corrected ? " · виправлено" : ""}`}
        />
      </div>
      {/* A line under the card, never a plate (cash task list, P2-4). */}
      {closedNote && <p className="fix-note">{closedNote}</p>}
      <div
        ref={group}
        // An order's five ways a row each (cash task list, P1-3).
        className={`pay-ways fix-ways${ways.length > 3 ? " fix-ways-rows" : ""}`}
        role="group"
        aria-label="Новий спосіб оплати"
      >
        {ways.map((way) => (
          <button
            key={way}
            type="button"
            aria-pressed={to === way}
            disabled={disabled || way === current}
            onClick={() => {
              if (to !== way) buzz("selection");
              setTo(way);
              setProblem(null);
            }}
          >
            {methodLabels[way]}
            {way === current && <span className="fix-now"> зараз</span>}
          </button>
        ))}
      </div>
      {aside}
      <label>
        Пояснення (необов’язково)
        <input
          value={note}
          maxLength={200}
          disabled={disabled}
          enterKeyHint="done"
          aria-describedby={hint}
          onChange={(event) => {
            setNote(event.target.value);
          }}
          onKeyDown={(event) => {
            // The keyboard put away, «Змінити на «…»» in view.
            if (event.key !== "Enter") return;
            event.preventDefault();
            event.currentTarget.blur();
          }}
        />
        <NoCustomerData id={hint} />
      </label>
      {problem && <p role="alert">{problem}</p>}
      <div className="pay-panel" ref={panel}>
        <SendingLine busy={sending} />
        <button
          type="button"
          className={`cash-panel-button primary${sending ? " pressed" : ""}`}
          disabled={disabled || sending || to === null}
          onClick={() => {
            if (to === null) return;
            setSending(true);
            void send(to, note.trim() === "" ? null : note.trim())
              .then((text) => {
                setProblem(text);
                // Refused: on a way to choose again (review, 2026-10-22).
                if (text !== null)
                  requestAnimationFrame(() =>
                    group.current
                      ?.querySelector<HTMLButtonElement>(
                        "button:not(:disabled)",
                      )
                      ?.focus(),
                  );
              })
              .finally(() => {
                setSending(false);
              });
          }}
        >
          {sending && <Eyelet state="spin" size={20} />}
          {to === null
            ? "Оберіть новий спосіб"
            : `Змінити на «${methodLabels[to]}»`}
        </button>
      </div>
    </>
  );
}
