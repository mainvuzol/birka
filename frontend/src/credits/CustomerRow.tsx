import { useId } from "react";
import type { JSX } from "react";
import { visible } from "@/shared/visible";
import { money } from "@/orders/types";
import { number, plural } from "@/openings/types";
import { Icon } from "@/shared/Icon";
import { Sticker } from "@/shared/Sticker";
import { goodsOf, initialsOf, rowWhen } from "./format";
import { erasedCustomer, statusLabels } from "./types";
import type { Customer } from "./types";

/** «2 борги»: how many debts a row stands for. */
export function debtsCount(count: number): string {
  return `${number(count)} ${plural(count, "борг", "борги", "боргів")}`;
}

/**
 * One customer in a store's list (credits task list, P0-1; spec §6.8): their
 * two letters, who, their phone, and with one debt its goods; what they owe
 * the store, as the server summed it, in the debt's colour with its glyph.
 * Never a sale's sum or a payment's way. The whole row opens the customer's
 * card in «Покупці» («Усе на бірці» sections task list, P0-4); at the till,
 * the debt, or the customer's debts when there are more; read while the
 * till waits, as before, the debt's own commands held.
 *
 * Found at the till in another store of this person's, it opens nothing and
 * says where the payment is taken (spec S08; «Усе на бірці» task list,
 * P0-3).
 *
 * In «Покупці», `dated`: when they last paid, since when they owe, or when
 * it closed, after the goods (spec S19; audit 2026-11-15, sale P1-1). Not at
 * the till's «Внесок», nor on «Сьогодні»'s search.
 *
 * `opens`, what a press opens, names the row to a screen reader: the
 * customer's card is named by who and what they owe, as every list's row
 * (spec §6.8); a debt, or the choice among a customer's debts, «Відкрити
 * борг: …» (audit 2026-11-18, sale P2-3, frame P2-6). Said by the caller,
 * never told from `dated`: a date and where a row goes are not one thing.
 */
export function CustomerRow({
  customer,
  here,
  open,
  held = false,
  dated = false,
  opens = "debt",
}: {
  customer: Customer;
  /** This store: another's debt is named by its store. */
  here: string;
  /** Opens the debt; or, for another store's, that store's name. */
  open: (() => void) | { takenAt: string };
  /** Found on «Сьогодні» while a kept operation holds its verbs. */
  held?: boolean;
  /** «Покупці»'s own row: its date said. */
  dated?: boolean;
  /** What a press opens: the customer's card, or a debt (the till's, an
   * erased customer's). */
  opens?: "card" | "debt";
}): JSX.Element {
  const meta = useId();
  const name = visible(customer.customer_name ?? erasedCustomer);
  const [only] = customer.credits.length === 1 ? customer.credits : [];
  const away = customer.credits.find((credit) => credit.store_id !== here);
  const owes = customer.open_debts > 0;
  // Nothing owed among those read: debts that closed alike say how; others,
  // that nothing is owed. Under «Сплачені» or «Списані» only that status is
  // read, so the customer may still owe here.
  const [first] = customer.credits;
  const alike =
    first && customer.credits.every((credit) => credit.status === first.status)
      ? first
      : undefined;
  const closed = owes
    ? null
    : alike
      ? statusLabels[alike.status]
      : "Нічого не винні";
  const said = owes
    ? `винні ${money(customer.owed)}`
    : (closed ?? "").toLowerCase();
  const takenAt = typeof open === "function" ? null : open.takenAt;
  const when = dated ? rowWhen(customer) : null;
  const inside = (
    <>
      <span className="debt-mark" aria-hidden="true">
        {initialsOf(customer.customer_name)}
      </span>
      <span className="sale-main">
        <span className="debt-name">{name}</span>
        <span className="sale-meta" id={meta}>
          <span>
            {/* A number is never broken across lines, nor parted from
                what follows it. */}
            {customer.customer_phone && (
              <>
                <span className="debt-phone">
                  {visible(customer.customer_phone)}
                </span>
                {"\u00a0· "}
              </>
            )}
            {only ? goodsOf(only) : debtsCount(customer.credits.length)}
            {/* Its date whole, on the next line if it must be. */}
            {when !== null && (
              <>
                {"\u00a0· "}
                <span className="debt-when">{when}</span>
              </>
            )}
          </span>
          {takenAt !== null ? (
            <Sticker tone="neutral">
              Внесок приймає «{visible(takenAt)}»
            </Sticker>
          ) : (
            away && (
              <Sticker tone="neutral">
                Магазин «{visible(away.store_name)}»
              </Sticker>
            )
          )}
        </span>
      </span>
      {owes ? (
        <span className="debt-owed">
          <Icon name="owed" size={16} />
          {money(customer.owed)}
        </span>
      ) : (
        // Written off, closed for good: `offline`'s grey, apart from
        // «Сплачено» and a store's name; nothing owed stays `neutral` (spec
        // §6.18; audit 2026-11-13, sale P2-5).
        <Sticker
          tone={
            alike?.status === "SETTLED"
              ? "paid"
              : alike?.status === "WRITTEN_OFF"
                ? "offline"
                : "neutral"
          }
        >
          {closed}
        </Sticker>
      )}
      {takenAt === null && (
        <Icon name="chevron-right" size={16} className="sale-open" />
      )}
    </>
  );
  return typeof open === "function" ? (
    <button
      type="button"
      className="sale-row debt-row with-mark"
      aria-label={`${opens === "card" ? "" : "Відкрити борг: "}${name}, ${said}${
        // Another store's debts: its store named, as «На який борг
        // вносить?» names it — rows a store apart (audit 2026-11-22, sale
        // Н1; review).
        away ? `, магазин «${visible(away.store_name)}»` : ""
      }`}
      aria-describedby={meta}
      disabled={held}
      onClick={open}
    >
      {inside}
    </button>
  ) : (
    <div className="sale-row debt-row with-mark taken-elsewhere">{inside}</div>
  );
}
