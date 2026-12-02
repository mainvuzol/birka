import {
  ApiError,
  CONFLICT_TEXT,
  errorText,
  FAILED_TEXT,
  INVALID_TEXT,
  inOwnWords,
  recordedNothing,
} from "@/shared/api";
import { methodLabels, notStated } from "@/shared/payment";
import type { TillMethod } from "@/shared/payment";
import { visible } from "@/shared/visible";
import { refusalText as debtRefusalText } from "@/credits/Debt";
import { refusalText as correctionRefusalText } from "@/inventory/Correction";
import {
  refusalText as returnRefusalText,
  RETURN_CONFLICT_TEXT,
  RETURN_INVALID_TEXT,
} from "@/returns/Returns";
import {
  refusalText as tillRefusalText,
  TILL_CONFLICT_TEXT,
} from "@/sales/Sale";
import { statusLabels } from "@/orders/types";
import type { Status } from "@/orders/types";
import { isPaymentMethod } from "./types";
import type { CashBody } from "./types";

/**
 * What the drawer's refusals say (ADR-0012, B10, B12), and what every
 * journal says when an attempt resent after an unknown outcome is refused
 * as having recorded nothing.
 *
 * Every refusal the server decides after looking a cash command up carries
 * `recorded: false` (B4): the text says what was not recorded and what to
 * do instead, never only that something failed.
 */

/** «20:05», the phone's own time, as the app shows every moment. */
export function timeOf(iso: unknown): string {
  return typeof iso === "string" && !Number.isNaN(Date.parse(iso))
    ? new Date(iso).toLocaleTimeString("uk-UA", {
        hour: "2-digit",
        minute: "2-digit",
      })
    : "—";
}

/** «07.10» of a business day `2026-10-07`, as the owner's texts write it. */
export function dayOf(day: string): string {
  const [, month = "", date = ""] = day.split("-");
  return `${date}.${month}`;
}

/** Who and when, from a refusal's details: «20:05 · Олена». */
function closedBy(details: Record<string, unknown>): string {
  const by =
    typeof details.closed_by === "string" ? visible(details.closed_by) : "—";
  return `${timeOf(details.closed_at)} · ${by}`;
}

/** The drawer's day a moment belongs to, by the phone's clock: 06:00 to
 * 06:00, as the server's (G8) — 00:10 and 05:59 are the evening before's.
 * By the hour the clock shows, as the server counts it: six hours back
 * would be an hour off the nights the clocks change. Its noon, a moment
 * every day has. */
export function drawerDay(at: Date): Date {
  return new Date(
    at.getFullYear(),
    at.getMonth(),
    at.getDate() - (at.getHours() < 6 ? 1 : 0),
    12,
  );
}

/**
 * A count refused for reaching the server over ten minutes after it was
 * taken (G31), taken in the drawer's day now: the same evening (owner
 * decision, 2026-10-21, В3; review, 2026-10-22).
 */
export function staleToday(error: unknown): boolean {
  if (!(error instanceof ApiError) || error.details.reason !== "COUNT_IS_STALE")
    return false;
  const at = error.details.counted_at;
  return (
    typeof at === "string" &&
    !Number.isNaN(Date.parse(at)) &&
    drawerDay(new Date(at)).toDateString() ===
      drawerDay(new Date()).toDateString()
  );
}

/**
 * «Каса»'s words for a refusal it names; null for one it does not.
 * `closeNow`: the drawer is still to be closed today, as its last read
 * says.
 */
function namedText(error: ApiError, closeNow: boolean): string | null {
  // A stale screen: the way changed since it was read (B6.1).
  if (error.code === "PAYMENT_METHOD_CHANGED") {
    const current = error.details.current;
    return `Спосіб оплати вже змінили: зараз — ${
      isPaymentMethod(current) ? methodLabels[current] : notStated
    }. Перевірте й оберіть ще раз.`;
  }
  switch (error.details.reason) {
    // A count kept on the phone and sent over ten minutes after it was
    // taken (G31). The same evening, the drawer still to close, it is
    // counted again now (owner decision, 2026-10-21, В3); a later day goes
    // into the evening's close, and a recount now would take that day's
    // slot.
    case "COUNT_IS_STALE":
      return closeNow && staleToday(error)
        ? "Підрахунок не записано — він дійшов надто пізно. Перерахуйте касу ще раз і закрийте."
        : "Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття.";
    case "CLOSED_BY_ANOTHER":
      return `Касу вже закрито о ${closedBy(error.details)}. Ваш підрахунок не записано.`;
    case "ALREADY_CLOSED_TODAY":
      return `Касу сьогодні вже закрито о ${closedBy(error.details)}. Наступне закриття — завтра.`;
    // Cash taken out or put in, sent after a close its form did not show,
    // and that close is not the newest one made in the last ten minutes:
    // the server does not put it on that close by itself (B5). After the
    // close it is recorded again, in the open period; before it, the owner
    // or a manager names that close («Коли?», `cash:correct`, G7).
    case "CLOSE_IN_BETWEEN":
      return `Не записано: поки форма була відкрита, касу закрили о ${closedBy(error.details)}. Якщо гроші взяли чи внесли вже після закриття — запишіть ще раз. Якщо до нього — це запише менеджер до того закриття.`;
    case "NO_REASON":
      return "Напишіть, чому не збігається.";
    // Nothing to explain: no difference, an opening count, or a difference
    // under 1,00 грн (owner decision, 2026-10-04, G41).
    case "NO_DIFFERENCE":
      return "Причина не потрібна: різниці немає або вона менша за 1,00\u00a0грн.";
    case "REASON_GIVEN":
      return "Причину вже записано.";
    // A seller fixes their own operation only before the close (owner
    // decisions, 2026-10-04); afterwards the owner or a manager does.
    case "DAY_CLOSED":
      return "Касу вже закрито: змінити спосіб оплати тепер може лише менеджер або власник.";
    case "SAME_METHOD":
      return "Цей спосіб оплати вже вказано.";
    case "METHOD_NOT_FOR_THIS":
      return "Такий спосіб оплати для цієї операції не підходить.";
    case "BEFORE_DRAWER":
      return "Цю операцію записано до того, як застосунок почав рахувати касу: її спосіб оплати не змінюють.";
    // A note the server cannot keep: the field holds no more than it takes,
    // so only a sign it cannot store (review, 2026-10-22).
    case "NOTE":
      return "Не записано: у примітці є знаки, яких не зберегти. Приберіть їх і спробуйте ще раз.";
  }
  return null;
}

/**
 * A refusal of any cash command, as «Каса» shows it; one it does not name
 * in its own words, by what was sent — never an order's (cash task list,
 * P2-1).
 */
export function cashErrorText(
  error: unknown,
  closeNow = false,
  command?: CashBody["command"],
): string {
  if (!(error instanceof ApiError)) return errorText(error);
  const named = namedText(error, closeNow);
  if (named !== null) return named;
  const text = errorText(error);
  if (text === CONFLICT_TEXT)
    return "Не записано: дані каси змінилися, поки ви працювали. Спробуйте ще раз.";
  if (text === INVALID_TEXT)
    return command === undefined
      ? "Не записано. Перевірте дані й спробуйте ще раз."
      : notTakenTexts[command];
  return text;
}

/** A request «Каса» sent and the server did not take, by what it holds:
 * a sum, a note, a reason, an explanation (review, 2026-10-22). */
const notTakenTexts: Record<CashBody["command"], string> = {
  close: "Не записано. Перевірте суму й спробуйте ще раз.",
  movement: "Не записано. Перевірте суму та примітку й спробуйте ще раз.",
  reason: "Не записано. Перевірте причину й спробуйте ще раз.",
  correction: "Не записано. Перевірте пояснення й спробуйте ще раз.",
};

/**
 * «Клієнт забрав» refused for want of a way (ADR-0012, B12): a collect
 * without one, or an attempt saved before the way was asked and resent.
 */
export const collectNeedsMethod = "Вкажіть, як оплачено замовлення.";

/** A step refused as its order already moved on — from another phone,
 * say: the order is no longer where the step is taken. */
export function movedOn(error: unknown): boolean {
  if (!(error instanceof ApiError)) return false;
  const { reason, status, action } = error.details;
  return (
    reason === undefined &&
    typeof action === "string" &&
    typeof status === "string" &&
    Object.hasOwn(statusLabels, status)
  );
}

/**
 * Why an order command was not recorded, in the order's words (orders task
 * list, P1-2), as the clause after «Не записано:»; null for a refusal it
 * does not name. `live`: sent from its screen, which is read again.
 */
function orderReason(error: unknown, live: boolean): string | null {
  if (!(error instanceof ApiError)) return null;
  const { reason, status } = error.details;
  // Already moved on: what it is now, by its pill's word.
  if (movedOn(error))
    return `замовлення вже «${statusLabels[status as Status]}»${live ? " — картку оновлено" : ""}.`;
  if (reason === "ORDER_CLOSED")
    return "замовлення вже закрито, доставку більше не змінюють.";
  // Its letters are Latin, as a waybill's are: «НП» alone is none (the
  // server's `waybill_key`; review, 2026-10-24). A resend's field is gone:
  // nothing to check in it.
  if (reason === "WAYBILL")
    return `номер ТТН має містити цифри або латинські літери.${live ? " Перевірте його." : ""}`;
  // The owner's words for a conflict met as the seller works (2026-10-24,
  // after #128); a resend's met while the server did not answer, as every
  // journal says it (review, 2026-10-24).
  if (errorText(error) === CONFLICT_TEXT)
    return `дані замовлення змінилися, поки ${live ? "ви працювали" : "сервер не відповідав"}. Перевірте замовлення й спробуйте ще раз.`;
  return null;
}

/** An order's steps need the right to sell: said as working with orders. */
const ORDER_RIGHTS: Record<string, string> = {
  "sale:create": "працювати із замовленнями",
};

/**
 * An order command refused, as the orders' journal shows it. `resent` is the
 * label of a saved command resent — by its button or by the phone itself —
 * and null for one sent from its screen.
 */
export function orderErrorText(
  error: unknown,
  resent: string | null,
  /** A command still kept, unconfirmed: never said to have failed. */
  kept = false,
  misses = 0,
  /** The kept command's name, said even at its first press. */
  label: string | null = null,
  /** The server answered the step: only reading its order failed. */
  recorded = false,
): string {
  // Recorded: never the shared «Спробуйте ще раз», which reads as a
  // failure; the banner's own button reads the order again, and a server's
  // own failure keeps its request's number (owner decision, 2026-10-21).
  // Every answer with words of its own — the server out of reach, a session
  // ended, too many requests — keeps them (review, 2026-10-21).
  if (recorded) {
    const text = errorText(error);
    if (text.startsWith(FAILED_TEXT))
      return [
        `Операцію «${label ?? resent ?? ""}» записано. Замовлення не вдалося показати — натисніть «Оновити результат».`,
        text.slice(FAILED_TEXT.length).trim(),
      ]
        .filter(Boolean)
        .join(" ");
    // Recorded: never «Не записано», whatever reading it answered.
    return text;
  }
  if (
    error instanceof ApiError &&
    error.details.reason === "PAYMENT_METHOD_REQUIRED"
  )
    return resent !== null
      ? "Замовлення не позначено як забране — вкажіть, як оплачено, і натисніть «Клієнт забрав» ще раз."
      : collectNeedsMethod;
  // «Клієнт забрав» after another phone cancelled the order or took it
  // back: refused, recording nothing (ADR-0013 §1). The customer has the
  // goods, so they are typed as a sale from paper at the order's prices
  // (owner decision, 2026-10-07; G24).
  if (
    recordedNothing(error) &&
    error instanceof ApiError &&
    error.details.action === "collect" &&
    (error.details.status === "CANCELLED" ||
      error.details.status === "RETURNED")
  )
    return "Замовлення вже скасовано або повернено — «Клієнт забрав» не записано. Якщо товар віддали — внесіть його як продаж з паперу, за цінами замовлення.";
  // Its person may no longer take the step: said so, never a warehouse's
  // reason; a collection's goods already handed over are typed from paper
  // by a manager (owner decision, 2026-10-18, as a return's).
  const right = lostRightText(error, ORDER_RIGHTS);
  const name = label ?? resent;
  if (right !== null && name !== null && (resent !== null || kept)) {
    if (!recordedNothing(error))
      return `Операцію «${name}» ще не підтверджено: ${right}`;
    return `Операцію «${name}» не записано: ${right}${
      name === statusLabels.COLLECTED
        ? " Якщо товар уже віддали — передайте папір менеджеру, щоб внести продаж з паперу за цінами замовлення."
        : ""
    }`;
  }
  // A saved command refused on resend: nobody is looking at its form, so it
  // says what was not recorded before why (ADR-0013 §1).
  if (resent !== null && recordedNothing(error)) {
    const why = orderReason(error, false);
    return why === null
      ? `Операцію «${resent}» не записано. ${errorText(error)}`
      : `Операцію «${resent}» не записано: ${why}`;
  }
  // A conflict that proves nothing included: still unconfirmed, never
  // «спробуйте ще раз» (`keptUnconfirmed`; P1-2).
  if (kept && !recordedNothing(error))
    return (
      keptUnconfirmed(
        error,
        (label ?? resent) !== null
          ? `Операцію «${label ?? resent ?? ""}»`
          : "Операцію",
        twiceOf("вона"),
        misses,
      ) ?? errorText(error)
    );
  // From its screen: what it is now, and what to do (P1-2). A waybill's
  // own fault is said as a field's, with nothing to undo.
  const why = orderReason(error, true);
  if (why !== null)
    return error instanceof ApiError && error.details.reason === "WAYBILL"
      ? why.charAt(0).toUpperCase() + why.slice(1)
      : `Не записано: ${why}`;
  return errorText(error);
}

/*
 * A journal's attempt, resent after an unknown outcome, refused as having
 * recorded nothing. The journals settle it (`@/shared/journal`), and before
 * 0035 nothing refused a payment or a return so: an old attempt saved
 * without a way would vanish without a word. Each says plainly that nothing
 * was recorded, and what to do (ADR-0012, B12). An error the server did not
 * mark so is an unknown outcome, said as before.
 */

/** What each right lets a person do, as a kept operation refused for it
 * says it: «у вас більше немає права …». */
const RIGHTS: Record<string, string> = {
  "sale:create": "продавати",
  "sale:credit": "продавати частинами",
  "inventory:correct_during_sale": "виправляти залишок під час продажу",
  "inventory:report_missing_during_sale": "позначати нестачу під час продажу",
  "inventory:receive": "приймати товар",
  "supplier:debt": "приймати позичене й під реалізацію",
  "inventory:adjust": "коригувати залишки",
  "sale:refund": "приймати повернення",
  // The drawer's, the catalogue's, the suppliers' and the stores' (decided
  // 2026-12-01; words to be confirmed).
  "cash:close": "закривати касу",
  "cash:expense": "записувати витрати з каси",
  "cash:take_out": "видавати й вносити готівку",
  "cash:correct": "змінювати спосіб оплати чужих операцій",
  "catalog:merge": "виправляти каталог",
  "supplier:return": "повертати товар постачальникам",
  "supplier:write_off": "списувати борги постачальникам",
  "store:manage": "керувати магазинами мережі",
};

/** A manager's own rights, which only the owner gives back — as the right
 * to write off a debt says «Зверніться до власника» (2026-10-21). */
const OWNERS_TO_GIVE = new Set([
  "inventory:adjust",
  // An empty shelf's, at the till (review of the owner pack, 2026-12-02).
  "inventory:report_missing_during_sale",
  "supplier:debt",
  "supplier:return",
  "supplier:write_off",
  "catalog:merge",
  "cash:take_out",
  "cash:correct",
  "store:manage",
]);

/** Rights held across the network, refused naming no store: to manage the
 * stores, to merge models (decided 2026-12-01). A closed store's own
 * network-wide refusal — a write-off there — is not one: the store is
 * blocked, no right lost, and its phone keeps the command (review). */
const NETWORK_RIGHTS = new Set(["store:manage", "catalog:merge"]);

/**
 * Why a kept operation was refused when its person may no longer make it —
 * the right taken away, or a private warehouse no longer theirs — as one
 * clause with what to do: «у вас більше немає права продавати. Зверніться
 * до менеджера.» Null for any other refusal: a store's or a warehouse's
 * reason keeps its own words. Its own person's resend is answered what it
 * recorded, or refused so with `recorded: false` (owner decision,
 * 2026-10-18; words to be confirmed). `own` names a command's main right in
 * its own words — an order's step, a stocktake's count.
 */
export function lostRightText(
  error: unknown,
  own: Record<string, string> = {},
): string | null {
  if (
    !(error instanceof ApiError) ||
    error.status !== 403 ||
    error.code !== "PERMISSION_DENIED" ||
    // A store's right, or one held across the network (decided 2026-12-01).
    !(
      typeof error.details.store_id === "string" ||
      (error.details.store_id === null &&
        NETWORK_RIGHTS.has(String(error.details.permission)))
    )
  )
    return null;
  if (error.details.reason === "PRIVATE_WAREHOUSE")
    return "у вас більше немає доступу до цього складу. Зверніться до менеджера.";
  const permission = String(error.details.permission);
  const right = own[permission] ?? RIGHTS[permission];
  const whom = OWNERS_TO_GIVE.has(permission) ? "власника" : "менеджера";
  return right === undefined
    ? `у вас більше немає права на цю операцію. Зверніться до ${whom}.`
    : `у вас більше немає права ${right}. Зверніться до ${whom}.`;
}

/**
 * A kept operation refused because its person may no longer make it, as
 * one sentence: «Повернення постачальнику не записано: у вас більше немає
 * права …» when the server proved nothing was recorded, «… ще не
 * підтверджено: …» when it said nothing (decided 2026-12-01, as a sale's).
 * `what` is the operation as its stub's title names it; null for any other
 * refusal, which keeps its own words.
 */
export function lostText(
  error: unknown,
  what: string,
  own: Record<string, string> = {},
): string | null {
  const right = lostRightText(error, own);
  if (right === null) return null;
  return recordedNothing(error)
    ? `${what} не записано: ${right}`
    : `${what} ще не підтверджено: ${right}`;
}

/**
 * A kept change said away from its own screen — a correction of the
 * catalogue's, a store's state, whose screens this person may no longer
 * open (decided 2026-12-01): not recorded, and why; or still unconfirmed,
 * as every kept command says it. `what` is its stub's title's subject.
 */
export function keptChangeText(
  error: unknown,
  what: string,
  misses = 0,
): string {
  return recordedNothing(error)
    ? `${what} не записано. ${inOwnWords(
        errorText(error),
        "Внесіть її ще раз.",
        "Дані змінилися, поки сервер не відповідав: перегляньте їх і внесіть зміну ще раз.",
      )}`
    : (keptUnconfirmed(error, what, twiceOf("вона"), misses) ??
        errorText(error));
}

/**
 * Why a kept sale was not recorded, inside «Продаж не записано (…)»: the
 * till's own words, as one clause.
 */
function saleReason(error: unknown): string {
  // Goods gone from the ledger: a manager fixes the balance first (owner
  // decision, 2026-10-04). Units reserved for an order meanwhile: a manager
  // decides about the order, never the balance (owner decision, 2026-10-07).
  if (error instanceof ApiError && error.code === "INSUFFICIENT_STOCK")
    return error.details.reserved === true
      ? "частина цих одиниць у резерві замовлення — спершу менеджер має вирішити із замовленням"
      : "цього товару вже немає в обліку — спершу попросіть менеджера виправити залишок";
  // Not «спробуйте ще раз»: the basket is gone, and it is typed from paper.
  if (tillRefusalText(error) === TILL_CONFLICT_TEXT)
    return "дані змінилися, поки сервер не відповідав";
  const text = tillRefusalText(error).replace(/\.$/, "");
  return text.charAt(0).toLowerCase() + text.slice(1);
}

/**
 * The till: a refused old sale remounts an empty basket. Its customer has
 * usually left with the goods, so whatever the reason, the sale is typed
 * from paper, marked (ADR-0013 §8; G15).
 */
export function saleErrorText(
  error: unknown,
  misses = 0,
  /** The server answered the sale: only its reading failed. */
  recorded = false,
  /** It was a basket found empty on the shelf: a shortage, nothing sold. */
  shelf = false,
): string {
  // Its person may no longer sell: a manager types it from paper, never
  // they (owner decision, 2026-10-18, as a return's).
  const right = lostRightText(error);
  // A shortage kept so says it as its stub does: nothing was given to a
  // customer (decided 2026-12-01; words to be confirmed).
  if (shelf && right !== null)
    return recordedNothing(error)
      ? `Нестачу не записано: ${right}`
      : `Запис нестачі ще не підтверджено: ${right}`;
  if (recordedNothing(error))
    return right !== null
      ? `Продаж не записано: ${right} Якщо товар уже віддали покупцю — передайте папір менеджеру, щоб внести продаж з паперу.`
      : `Продаж не записано (${saleReason(error)}). Якщо товар віддали покупцю — внесіть його з паперу з позначкою «Вношу продаж з паперу». Кошик треба зібрати знову.`;
  if (recorded) return errorText(error);
  if (right !== null) return `Продаж ще не підтверджено: ${right}`;
  return (
    keptUnconfirmed(error, "Продаж", twiceOf("він"), misses) ?? errorText(error)
  );
}

/**
 * A kept delivery: refused, recorded nowhere, it says why in the delivery's
 * own words, never an order's (ADR-0013 §1; owner decision, 2026-10-25).
 */
export function receiptErrorText(error: unknown, misses = 0): string {
  const right = lostRightText(error);
  if (right !== null)
    return recordedNothing(error)
      ? `Приймання не записано: ${right}`
      : `Приймання ще не підтверджено: ${right}`;
  return recordedNothing(error)
    ? `Приймання не записано. ${inOwnWords(
        errorText(error),
        "Перевірте список і внесіть його ще раз.",
        "Дані змінилися, поки сервер не відповідав: перевірте список і внесіть його ще раз.",
      )}`
    : (keptUnconfirmed(error, "Приймання", twiceOf("воно"), misses) ??
        errorText(error));
}

/**
 * A kept stock correction: the correction screen's own words for why, so a
 * count made against a balance that moved meanwhile says to count again
 * (ADR-0013 §1). The balance it was made against is the one the refusal
 * names: the server compares the count with nothing else.
 */
export function adjustmentErrorText(error: unknown, misses = 0): string {
  const right = lostRightText(error);
  if (right !== null)
    return recordedNothing(error)
      ? `Коригування не записано: ${right}`
      : `Коригування ще не підтверджено: ${right}`;
  if (!recordedNothing(error) || !(error instanceof ApiError))
    return (
      keptUnconfirmed(error, "Коригування", twiceOf("воно"), misses) ??
      errorText(error)
    );
  const counted = error.details.expected;
  return `Коригування не записано. ${correctionRefusalText(
    error,
    typeof counted === "number" ? counted : null,
    "",
  )}`;
}

/**
 * A return refused, having recorded nothing, because where it was going is
 * lost: the right to take returns, a warehouse no longer reached — the one
 * it was sold from, or the one chosen — or closed, the «Брак» undone.
 */
function lostPlace(error: ApiError): boolean {
  return (
    error.status === 403 ||
    error.code === "DAMAGED_RETURNS_UNAVAILABLE" ||
    error.details.reason === "WAREHOUSE_UNAVAILABLE" ||
    error.details.reason === "CHOOSE_A_WAREHOUSE" ||
    error.details.reason === "NOT_A_WAREHOUSE_OF_THIS_STORE"
  );
}

/** From a kept command's third «not found» or request not taken in a row
 * (`counts`, `@/shared/journal`): someone to look (owner decisions,
 * 2026-10-19 and 2026-10-21). */
export const ASK_A_MANAGER =
  "Зверніться до менеджера: нехай перевірить, чи записано.";

/** «двічі він не запишеться»: a kept command never recorded twice, said of
 * it after its subject. */
export function twiceOf(it: string): string {
  return `двічі ${it} не запишеться`;
}

/** As «Каса» says it, in its banners and its refusals alike (owner
 * decisions after #137 and #138, 2026-10-25). */
export const NEVER_TWICE = "двічі цю операцію не запишуть";

/**
 * A kept command asked about again, and answered by a server's error or a
 * request it could not find: no answer about the command. Still
 * unconfirmed, never «спробуйте ще раз», which could take or hand back the
 * money twice; the request's number kept, for whoever reads the log — for
 * every kept command (owner decisions, 2026-10-18 and 2026-10-19). From the
 * third «not found» in a row (`misses`), a manager is asked to look. `what`
 * is the sentence's subject («Продаж», «Операцію «Відправлено»»), `twice`
 * says it is never recorded twice — `twiceOf` it, or as «Каса» says it,
 * `NEVER_TWICE` (owner decision after #138). A request the server did not take — a 400, or a 422
 * the shared words would answer «Перевірте дані…» — is no proof either: «…
 * сервер не прийняв запит …», as a kept payment's (owner decision,
 * 2026-10-21). A conflict that proves nothing, «… сервер відповів, що дані
 * змінилися …», never an order's words (owner decision, 2026-10-25). Null
 * for any other answer.
 */
export function keptUnconfirmed(
  error: unknown,
  what: string,
  twice: string,
  misses = 0,
): string | null {
  if (!(error instanceof ApiError)) return null;
  const text = errorText(error);
  // Changed, said the server, of what it may have recorded: still
  // unconfirmed, never «спробуйте ще раз» (owner decision, 2026-10-25).
  if (text === CONFLICT_TEXT)
    return `${what} ще не підтверджено: сервер відповів, що дані змінилися. Перевірте результат ще раз — ${twice}.`;
  const failed = text.startsWith(FAILED_TEXT);
  const notTaken = (failed && error.status === 400) || text === INVALID_TEXT;
  if (!failed && !notTaken) return null;
  return [
    `${what} ще не підтверджено: сервер ${notTaken ? "не прийняв запит" : "не зміг відповісти"}. Перевірте результат ще раз — ${twice}.`,
    failed ? text.slice(FAILED_TEXT.length).trim() : "",
    // Only «not found» and a request not taken count, in one row; any other
    // answer begins it again (`@/shared/journal`).
    misses >= 3 ? ASK_A_MANAGER : "",
  ]
    .filter(Boolean)
    .join(" ");
}

/** «Повернення»'s own words for why (ADR-0013 §8). */
export function returnErrorText(error: unknown, misses = 0): string {
  // Not said to have recorded nothing: still unconfirmed, never «try again»,
  // which could hand the money back twice (owner decisions, 2026-10-18).
  if (!recordedNothing(error)) {
    // A conflict, a request not taken — with a manager from the third in
    // a row (owner decision, 2026-10-21) — in the shared words.
    return (
      keptUnconfirmed(error, "Повернення", twiceOf("воно"), misses) ??
      errorText(error)
    );
  }
  if (
    error instanceof ApiError &&
    error.details.reason === "PAYMENT_METHOD_REQUIRED"
  )
    return "Повернення не записано — оформіть його ще раз і вкажіть, як повертаєте гроші.";
  // Resent after the server did not answer: it changed meanwhile, not while
  // the seller worked, as a kept sale says; the section named, since it may
  // show over the till (owner decision, 2026-10-18).
  if (returnRefusalText(error) === RETURN_CONFLICT_TEXT)
    return "Повернення не записано. Дані змінилися, поки сервер не відповідав. Поверніться до списку в «Поверненні» й спробуйте ще раз.";
  // A request the server could not take, in the words it had: a kept
  // operation's words stay (owner, 2026-11-11, В-П1 (б)), whatever the
  // return pressed now says (audit after stage 2, sale P2-5).
  if (returnRefusalText(error) === RETURN_INVALID_TEXT)
    return "Повернення не записано. Перевірте, що повертають, і спробуйте ще раз.";
  // Where it was going is lost while the phone kept it — the right to take
  // returns, the warehouse no longer reached or closed, the «Брак» undone:
  // the money may have been handed back meanwhile, and the paper says so
  // (owner decisions, 2026-10-18).
  if (error instanceof ApiError && lostPlace(error))
    return `Повернення не записано. ${
      error.details.reason === "WAREHOUSE_UNAVAILABLE"
        ? "Склад, куди йшов цей товар, закрито. Зверніться до менеджера."
        : returnRefusalText(error)
    } Якщо гроші вже повернули — передайте папір менеджеру, щоб внести повернення з паперу.`;
  return `Повернення не записано. ${returnRefusalText(error)}`;
}

/**
 * «Покупці»'s own words for why, by the way the payment was pressed: money
 * already taken for a debt paid meanwhile goes back (owner decisions,
 * 2026-10-04 and 2026-10-07; ADR-0013 §8). `way` is the kept payment's, null
 * for one kept before the way was asked.
 */
export function creditErrorText(
  error: unknown,
  kind: "payment" | "write-off",
  way: TillMethod | null = null,
  misses = 0,
): string {
  const what = kind === "payment" ? "Внесок" : "Списання";
  // Refused for the right in a store: «Покупці»'s own words, never a
  // warehouse's (owner decision, 2026-10-21; words to be confirmed). A
  // write-off's right is the owner's to give back. A closed store's debt,
  // written off by the network's owner alone, names no store: not this.
  const right =
    error instanceof ApiError &&
    error.status === 403 &&
    error.code === "PERMISSION_DENIED" &&
    typeof error.details.store_id === "string"
      ? kind === "payment"
        ? "у вас більше немає права приймати внески. Зверніться до менеджера."
        : "у вас більше немає права списувати борги. Зверніться до власника."
      : null;
  // Not said to have recorded nothing: still unconfirmed, never «спробуйте
  // ще раз», which could take the money twice, and never an order's words
  // (credits task list, P2-2; as «Повернення», owner decisions, 2026-10-18).
  if (!recordedNothing(error)) {
    if (right !== null) return `${what} ще не підтверджено: ${right}`;
    const text = errorText(error);
    // A conflict, a request not taken — with a manager from the third in
    // a row (owner decision, 2026-10-21) — in the shared words.
    return (
      keptUnconfirmed(
        error,
        what,
        twiceOf(kind === "payment" ? "він" : "воно"),
        misses,
      ) ?? text
    );
  }
  if (
    error instanceof ApiError &&
    error.details.reason === "PAYMENT_METHOD_REQUIRED"
  )
    return "Внесок не записано — прийміть його ще раз і вкажіть, як платить покупець.";
  // Its own person, answered by the server that nothing was recorded: the
  // till is free, and money already taken is entered from paper by a
  // manager, as a return's (owner decisions, 2026-10-18 and 2026-10-21).
  if (right !== null)
    return `${what} не записано: ${right}${
      kind === "payment"
        ? " Якщо гроші вже взяли — передайте папір менеджеру, щоб внести внесок з паперу."
        : ""
    }`;
  const why = debtRefusalText(error, kind === "payment" ? way : undefined);
  // It says itself that the payment was not recorded.
  if (
    kind === "payment" &&
    error instanceof ApiError &&
    error.details.reason === "NOT_OWED"
  )
    return why;
  // Resent after the server did not answer: it changed meanwhile, not while
  // the seller worked; the place named, as the banner may stand over any
  // tab — a payment's at the till, a write-off's in «Покупці» («Усе на
  // бірці» sections task list, P2-2; В5 (а)).
  const where = kind === "payment" ? "у «Продажі» › «Внесок»" : "у «Покупцях»";
  if (why === CONFLICT_TEXT)
    return `${what} не записано. Дані змінилися, поки сервер не відповідав. Відкрийте борг ${where} і спробуйте ще раз.`;
  if (why === INVALID_TEXT)
    return `${what} не записано. Сервер не прийняв запит. Відкрийте борг ${where} і спробуйте ще раз.`;
  return `${what} не записано. ${why}`;
}

const notRecorded: Record<CashBody["command"], string> = {
  close: "Підрахунок не записано.",
  reason: "Причину не записано.",
  movement: "Видачу чи внесення не записано.",
  correction: "Зміну способу оплати не записано.",
};

/** What each of the drawer's commands is called; a movement by its way,
 * when known (review, 2026-10-20). */
const keptNames: Record<CashBody["command"], string> = {
  close: "Підрахунок",
  reason: "Причину",
  movement: "Видачу чи внесення",
  correction: "Зміну способу оплати",
};
const movementNames: Record<"OUT" | "IN", string> = {
  OUT: "Видачу",
  IN: "Внесення",
};

/** The drawer's own journal: what was not recorded, then why. */
export function cashJournalText(
  error: unknown,
  command: CashBody["command"],
  misses = 0,
  /** A movement's way, out of the drawer or in. */
  direction?: "OUT" | "IN",
  /** The drawer is still to be closed today (`cashErrorText`). */
  closeNow = false,
): string {
  const what =
    command === "movement" && direction
      ? movementNames[direction]
      : keptNames[command];
  // Its person may no longer make it (decided 2026-12-01, as a kept
  // sale's).
  const lost = lostText(error, what);
  if (lost !== null) return lost;
  if (!recordedNothing(error)) {
    // Changed, said the server, of a command it may have recorded: still
    // unconfirmed (`keptUnconfirmed`; cash task list, P2-1), in «Каса»'s
    // words (owner decision after #138).
    return (
      keptUnconfirmed(error, what, NEVER_TWICE, misses) ?? errorText(error)
    );
  }
  // These say themselves what was not recorded.
  if (
    error instanceof ApiError &&
    ["COUNT_IS_STALE", "CLOSED_BY_ANOTHER", "CLOSE_IN_BETWEEN"].includes(
      String(error.details.reason),
    )
  )
    return cashErrorText(error, closeNow);
  // What was not recorded: a movement by its way, when known.
  const not =
    command === "movement" && direction
      ? `${what} не записано.`
      : notRecorded[command];
  // Proven to have recorded nothing, refused for what the drawer's words do
  // not name: what was not, and to send it again — never an order's words
  // (cash task list, P2-1). A refusal they name says why, as before.
  if (error instanceof ApiError && namedText(error, closeNow) === null) {
    const text = errorText(error);
    if (text === CONFLICT_TEXT)
      return `${not} Дані каси змінилися, поки сервер не відповідав. Спробуйте ще раз.`;
    if (text === INVALID_TEXT)
      return `${not} Сервер не прийняв запит. Спробуйте ще раз.`;
  }
  return `${not} ${cashErrorText(error, false, command)}`;
}
