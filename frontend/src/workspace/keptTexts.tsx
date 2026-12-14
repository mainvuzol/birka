/**
 * What the workspace says of a kept operation: its banner's line while it
 * waits, and a kept sale's or payment's money once it is confirmed
 * (`Workspace.tsx`, `./journals`).
 */
import type { JSX } from "react";
import { methodHow, methodLabels } from "@/shared/payment";
import type { PaymentMethod } from "@/shared/payment";
import { visible } from "@/shared/visible";
import type { Pending } from "@/orders/commands";
import { chargeOnce } from "@/orders/Collected";
import { money } from "@/orders/types";
import { Sticker } from "@/shared/Sticker";
import { attemptSum } from "@/sales/commands";
import type { SaleAttempt } from "@/sales/commands";
import { markText, paidDuringOutage } from "@/sales/types";
import type { CreditBody } from "@/credits/types";
import type { Sale as SaleReceipt } from "@/sales/types";

/**
 * A kept payment typed from paper, confirmed: what the till says of money
 * taken during the outage, by its way (ADR-0021) — never to charge again.
 */
export function paidOnPaper(
  way: PaymentMethod | null,
  firstDays: boolean,
): string {
  const paid = way === null ? null : paidDuringOutage(way, firstDays);
  return paid === null
    ? ""
    : ` ${paid.charAt(0).toUpperCase()}${paid.slice(1)}.`;
}

/**
 * A kept sale's banner (redesign P1-4): which sale it was — its sum and how
 * it was paid, as the attempt sent them, so the seller knows which customer
 * and whether to take the money again — and that it is not confirmed yet.
 * An attempt kept from before the way was asked names none.
 */
export function keptSaleText(attempt: SaleAttempt): string {
  const waits =
    "сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.";
  if (attempt.emptyShelf)
    return "Сервер не відповів. Двічі нестача не запишеться. Поки чекаємо, інші дії недоступні.";
  const { sum, inParts } = attemptSum(attempt.body);
  const way = attempt.body.payment_method;
  const how = way ? ` · ${methodLabels[way]}` : "";
  // A sum that does not read: the way alone, never a guess.
  if (sum === null) return `Продаж${how} — ${waits}`;
  return `Продаж ${inParts ? "частинами, зараз" : "на"} ${money(sum)}${how} — ${waits}`;
}

/**
 * A kept payment's banner (credits task list, P1-2): which payment it was —
 * its sum, way and goods, as the attempt kept them — and that it is not
 * confirmed yet. The goods are read defensively: an attempt kept before they
 * were, or with something else there, names the sum and way alone.
 */
export function keptCreditText(body: CreditBody): string {
  if (body.kind === "write-off")
    return "Списання боргу — сервер не відповів. Двічі воно не запишеться. Поки чекаємо, інші дії недоступні.";
  const goods: unknown[] = Array.isArray(body.goods) ? body.goods : [];
  const [first] = goods;
  // The first named, the rest counted; an empty name, none (review,
  // 2026-10-18).
  const named =
    typeof first === "string" && goods.every((good) => typeof good === "string")
      ? visible(first).trim()
      : "";
  const what =
    named === ""
      ? ""
      : ` за «${named}${goods.length > 1 ? ` + ще ${String(goods.length - 1)}` : ""}»`;
  const way = body.payment_method ? ` ${methodHow[body.payment_method]}` : "";
  return `Внесок${body.outage ? " з паперу" : ""} ${money(body.amount)}${way}${what} — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні.`;
}

/**
 * A kept order step's line (orders task list, P1-1): the operation the
 * subject (owner decision after #136, 2026-10-25), said by name after a
 * line of goods; answered, only its order is not shown yet.
 */
export function keptStepText(step: Pending): string {
  const subject = step.shown
    ? visible(step.shown)
    : `Операція «${visible(step.label)}»`;
  return `${subject} — ${
    step.acknowledged
      ? "замовлення ще не вдалося показати."
      : "сервер не відповів. Двічі цю операцію не запишуть."
  } Поки чекаємо, інші дії недоступні.`;
}

/**
 * A sale whose answer was lost, settled: what it came to and how it was
 * paid (ADR-0012, B12). The seller presses first and charges the terminal
 * after (owner decision, 2026-10-04), so a card sale says to charge it,
 * unless that was done while the server did not answer. A sale typed from
 * paper shows its mark, and money taken during the outage is never charged
 * again (ADR-0013 §5.6). A sale in parts names its way on the part paid now,
 * and an answer recorded before the way was asked names none.
 */
export function SettledSale({ sale }: { sale: SaleReceipt }): JSX.Element {
  const way = sale.credit ? null : (sale.payment_method ?? null);
  const mark = sale.outage ?? null;
  const paid =
    mark !== null && way !== null
      ? paidDuringOutage(way, mark.first_days === true)
      : null;
  return (
    <>
      {mark && (
        <Sticker tone="warn" as="p">
          {markText(mark)}
        </Sticker>
      )}
      <p>
        Разом {money(sale.total)}
        {way ? ` ${methodHow[way]}` : ""}
        {paid !== null && ` — ${paid}`}.
        {way === "CARD" && paid === null && ` ${chargeOnce(sale.total)}`}
      </p>
    </>
  );
}
