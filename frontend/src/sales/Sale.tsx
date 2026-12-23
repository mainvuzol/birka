import { useEffect, useId, useMemo, useRef, useState } from "react";
import type { JSX } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  api,
  CONFLICT_TEXT,
  errorText,
  failedWrite,
  INVALID_TEXT,
  paidInFullText,
} from "@/shared/api";
import type { ApiError } from "@/shared/api";
import { Icon } from "@/shared/Icon";
import { decimal, kopecks, money, typedKopecks } from "@/orders/types";
import type { Location, StockOption, Store } from "@/orders/types";
import type { SizeOption } from "@/inventory/receiptTypes";
import type { Opened } from "@/inventory/Model";
import { asInput } from "@/prices/SuggestedPrice";
import { sizeLabel } from "@/returns/types";
import { TermsFields, checkTerms, noTerms } from "@/credits/Terms";
import type { TermsInput } from "@/credits/Terms";
import { methodLabels, tillMethods } from "@/shared/payment";
import type { PaymentMethod, TillMethod } from "@/shared/payment";
import { Eyelet, RecordedMark } from "@/shared/Eyelet";
import { SendingLine } from "@/shared/Sending";
import { Banner } from "@/shared/Banner";
import { Settled } from "@/shared/Kept";
import { Perforation, Stub, WaySticker } from "@/shared/Stub";
import { backNoted, useReach } from "@/shared/reach";
import { buzz, hideKeyboard } from "@/shared/telegram";
import { usePanelRoom } from "@/shared/panel";
import { Sheet } from "@/shared/Sheet";
import { Sum } from "@/shared/Sum";
import { visible } from "@/shared/visible";
import { Placeholder } from "@/shared/Placeholder";
import { ScreenHeader } from "@/shared/ScreenHeader";
import { ResultScreen } from "@/shared/ResultScreen";
import { OwedSum } from "@/shared/OwedSum";
import { Unread } from "@/shared/Unread";
import { Empty } from "@/shared/Empty";
import { Sticker } from "@/shared/Sticker";
import { submitSale, useSaleCommand } from "./commands";
import { StockSearch, useElsewhere, useSettled, useStock } from "./StockSearch";
import { PriceHint, priceText } from "./PriceHint";
import { setPaper, setSoldBy, usePaper } from "./paper";
import { forgetBasket, keepBasket, keptBasket, outlives } from "./basket";
import type { Basket, Draft } from "./basket";
import {
  PaperSeries,
  PaperSheet,
  PaperSwitch,
  PaperWhen,
  namedRefused,
  paperAt,
  paperWhenProblem,
  sellersKey,
  tooOldText,
} from "./paperMark";
import { FromCatalog } from "./FromCatalog";
import type {
  EmptyShelf,
  OutageBody,
  SaleLine,
  Sale as SaleReceipt,
  Shortfall,
} from "./types";
import { markText, paidDuringOutage, stockKey } from "./types";

/**
 * A sale typed from paper refused for stock (owner decisions, 2026-10-04 and
 * 2026-10-07; ADR-0013 §6): never sold around the shortfall — nobody stands
 * at the shelf now — but after a manager fixes the balance, or, for units
 * reserved for an order, decides about the order.
 */
const paperGone =
  "Цього товару вже немає в обліку — продаж з паперу не записано. Попросіть менеджера спершу виправити залишок, потім внесіть цей продаж ще раз. Кошик збережено — нічого не продано.";
const paperReserved =
  "Частина цих одиниць у резерві замовлення — продаж з паперу не записано. Менеджер має вирішити із замовленням, потім внесіть цей продаж ще раз. Кошик збережено — нічого не продано.";

/** A price as sent: the one typed, once it reads as money — «1850,» as
 * 1850, still being typed (audit 2026-11-18, sale P2-1); else none. */
function asPrice(typed: string): string {
  const cents = typedKopecks(typed);
  return cents === null ? "" : decimal(cents);
}

/**
 * What will be sold, in kopecks: each line's price by what it sells — a
 * line answered «на місці лише N» sells N, «на полиці немає жодної» none
 * (owner decision, 2026-10-01; Q-G). With no answer it is the basket. The
 * sale sends by it and checks the terms by it; the tray's «Разом», «Зараз ·
 * винен» and the sheet's «Лишиться винен» say it, so the debt said is the
 * debt recorded (audit 2026-11-22, sale P2-1).
 */
function soldKopecks(
  draft: readonly Draft[],
  missing: Record<number, number>,
): bigint {
  return draft.reduce(
    (sum, d, index) =>
      sum +
      (kopecks(d.line.unit_price) ?? 0n) *
        BigInt(missing[index] ?? d.line.quantity),
    0n,
  );
}

/**
 * A line's answers about the shelf, that line's own left out. The server
 * takes one per line — found, missing or its size clarified — and refuses
 * a sale saying two of the same goods: an answer the terms held back (the
 * sheet opened, nothing sent) is never sent beside the one given after it
 * (audit 2026-11-22, sale P2-1; review).
 */
function besides(
  answers: Record<number, number>,
  index: number,
): Record<number, number> {
  return Object.fromEntries(
    Object.entries(answers).filter(([key]) => Number(key) !== index),
  );
}

/**
 * The till.
 *
 * Two things make this screen different from reserving an order. It takes
 * money, so the command journal in `./commands` is what decides when a basket
 * may be sent again. And it must let the seller sell what they can *see*: a
 * shelf that disagrees with the ledger is the normal case this whole flow was
 * designed around, so a quantity above the recorded balance is offered to the
 * server rather than blocked here. The server refuses, names the shortfall,
 * and the seller answers it — «товар на місці» or «на місці лише стільько».
 *
 * A third answer exists where a legacy list left the same model here with its
 * size not known (ADR-0005 §11): the coat in hand is one of those, and its
 * label says M. The seller clarifies its size and it is sold as M, as an
 * audited pair of movements. «Товар на місці» is then not offered — the server
 * refuses it, because the coat could be counted twice. A coat held that way
 * whose size is on its label can also be sold with that size from the start,
 * which is how an M the system holds none of is sold at all.
 *
 * A coat is found by a few letters of its name or colour, and a tap on its
 * size puts it in the basket, its price already in the line (redesign P0-2,
 * P0-3). The seller sells with the way the customer pays: «Готівка»,
 * «Картка» or «Переказ» in place of «Продати», so a sale of one priced coat
 * takes three taps and nothing is guessed (owner decision, 2026-10-04;
 * ADR-0012 §B12). The press
 * comes first, then the terminal is charged the sum the receipt shows: it may
 * still change when a coat is not on the shelf.
 *
 * Sales written on paper while the server did not answer are typed here
 * once it does, with «Вношу продаж з паперу» ticked (owner decisions,
 * 2026-10-04 and 2026-10-07; ADR-0013 §7): each is marked «продано під час
 * збою», with who sold and the paper's time when known. Off by default, so a
 * live sale takes no extra tap and its body carries no mark. On, the till
 * offers nothing that describes the shelf now — nobody stands at it — and
 * the pay buttons say the mode, who sold and from which warehouse, since a
 * wrong mark can never be changed.
 */
export function Sale({
  store,
  token,
  userId,
  journalKey,
  blocked,
  fixMethod,
  returnSale,
  searchFirst = false,
  mode = null,
  keptAt,
  others = [],
  openModel,
  typed = "",
}: {
  store: Store;
  token: string;
  /** Who is signed in: a sale typed from paper for someone else adds
   * nothing to their «Сьогодні ви продали» (owner decision, 2026-10-17). */
  userId: string;
  journalKey: string;
  blocked: boolean;
  /**
   * Opens «Каса»'s step that changes how this one sale was paid. Given, the
   * receipt offers «Змінити спосіб оплати»: a card the terminal refused, and
   * the customer paid another way (owner decision, 2026-10-04; ADR-0012
   * §B6.4).
   */
  fixMethod?: (sale: SaleReceipt) => void;
  /**
   * Opens «Повернення» on this sale, for whoever may take returns: a sale is
   * never changed, a mistake is returned and sold again (I8; redesign P1-2).
   */
  returnSale?: (sale: SaleReceipt) => void;
  /**
   * Opened as the app opens, or by a return's «Новий продаж»: the cursor
   * goes to the search once it is there (spec S08; returns task list, P0-5;
   * «Усе на бірці» task list, P0-5).
   */
  searchFirst?: boolean;
  /**
   * «Продати | Повернути» under the heading, for whoever does both
   * (navigation task list, P0-1); none for anyone else.
   */
  mode?: JSX.Element | null;
  /**
   * Where this till's basket is kept while the till is left: the store and
   * how many kept sales have settled (navigation task list, P0-5).
   */
  keptAt: string;
  /** The person's other trading stores whose stock they read: a search
   * says what is free there under each model (spec S09; «Усе на бірці»
   * task list, P2-3). */
  others?: readonly Store[];
  /** A model's name on the search opens its detail (spec S23; «Усе на
   * бірці» sections task list, P0-6), with what was typed to come back to. */
  openModel?: (opened: Opened, typed: string) => void;
  /** What the search held as the till was left for a model's detail. */
  typed?: string;
}): JSX.Element {
  // Paper mode: the switch and «Хто продав» outlive this screen (`./paper`);
  // the paper's time is this sale's alone.
  const paper = usePaper((state) => state.storeId === store.id);
  const moved = usePaper((state) => state.moved);
  // The basket kept while the till was left (navigation task list, P0-5).
  // Empty, nothing is kept: paying in parts was the last customer's (review,
  // 2026-10-27). The switch moved meanwhile, on another screen, however
  // often: as the till's own would leave it — one built from paper, or any
  // once the paper is off, is gone, never sent unmarked; one built unmarked,
  // the paper now on, keeps its lines, not its shelf's answers
  // (`turnPaper`).
  const [kept] = useState<Basket | null>(() => {
    const basket = keptBasket(keptAt);
    if (basket === null || basket.draft.length === 0) return null;
    if (basket.moved === moved) return basket;
    return !outlives(basket, moved, paper)
      ? null
      : {
          ...basket,
          paper,
          moved,
          found: {},
          missing: {},
          clarified: {},
          shortfall: null,
          present: "",
          method: null,
        };
  });
  // What the seller types to find a model (redesign P0-2).
  const [text, setText] = useState(typed);
  const query = useSettled(text);
  const searchRef = useRef<HTMLInputElement>(null);
  // A line put in the basket with no price to start from: its price field
  // takes the cursor (P0-3).
  const priceRefs = useRef(new Map<string, HTMLInputElement>());
  const [focusPrice, setFocusPrice] = useState<string | null>(null);
  // «Новий продаж» puts the cursor in the search (P0-3).
  const [focusSearch, setFocusSearch] = useState(searchFirst);
  // The basket's lines, their prices and «Оплата частинами» are in a sheet
  // over the till, opened from the tray (spec §6.16, S10; P0-5).
  const [basketOpen, setBasketOpen] = useState(false);
  const [draft, setDraft] = useState<Draft[]>(kept?.draft ?? []);
  const [commandId, setCommandId] = useState(
    () => kept?.commandId ?? crypto.randomUUID(),
  );
  const [found, setFound] = useState<Record<number, number>>(kept?.found ?? {});
  const [missing, setMissing] = useState<Record<number, number>>(
    kept?.missing ?? {},
  );
  const [clarified, setClarified] = useState<Record<number, number>>(
    kept?.clarified ?? {},
  );
  // `location:variant` keys this till has learned hold the model with its
  // size not known — from the server refusing «товар на місці» because of it.
  const [heldUnknown, setHeldUnknown] = useState<ReadonlySet<string>>(
    () => kept?.heldUnknown ?? new Set(),
  );
  const [shortfall, setShortfall] = useState<Shortfall | null>(
    kept?.shortfall ?? null,
  );
  const [refusal, setRefusal] = useState<unknown>(null);
  const [present, setPresent] = useState(kept?.present ?? "");
  const [receipt, setReceipt] = useState<SaleReceipt | null>(null);
  // Lines dropped from the receipt's sale because nothing was on the shelf.
  const [dropped, setDropped] = useState<string[]>([]);
  // Each line's size as the basket said it: the receipt's, for an answer
  // stored before the server named the size (redesign P1-1).
  const [sentSizes, setSentSizes] = useState<Record<string, string>>({});
  const [nothingSold, setNothingSold] = useState<EmptyShelf | null>(null);
  const [validation, setValidation] = useState("");
  // Paying in parts (owner decisions, 2026-10-01): the customer takes the
  // goods now, pays part and owes the rest to this store.
  const [credit, setCredit] = useState<TermsInput>(kept?.credit ?? noTerms);
  // The way the seller pressed. A shortfall's answers resend the same sale,
  // so they keep it and say it (ADR-0012 §B12); a changed basket forgets it.
  const [method, setMethod] = useState<TillMethod | null>(kept?.method ?? null);
  // Kept as it changes: whatever the till is left by, the basket is there.
  useEffect(() => {
    keepBasket(keptAt, {
      paper,
      moved,
      draft,
      commandId,
      found,
      missing,
      clarified,
      heldUnknown,
      shortfall,
      present,
      credit,
      method,
    });
  }, [
    keptAt,
    paper,
    moved,
    draft,
    commandId,
    found,
    missing,
    clarified,
    heldUnknown,
    shortfall,
    present,
    credit,
    method,
  ]);
  const soldBy = usePaper((state) =>
    state.storeId === store.id ? state.soldBy : null,
  );
  // Which paper the series is: the first days' or an outage's, said once
  // (owner decision, 2026-10-16); null until said, and nothing is sold.
  const firstDays = usePaper((state) =>
    state.storeId === store.id ? state.firstDays : null,
  );
  const [paperDate, setPaperDate] = useState("");
  const [paperTime, setPaperTime] = useState("");
  const [yesterday, setYesterday] = useState(false);
  const paperProblem = paperWhenProblem(firstDays, paperDate, paperTime);
  // Another kind of paper: its day and time are asked anew, never carried
  // over from the other's (review, 2026-10-16).
  useEffect(() => {
    setPaperDate("");
    setPaperTime("");
    setYesterday(false);
  }, [firstDays]);
  // This phone saw the server come back (redesign P1-7): the paper written
  // meanwhile is typed before the drawer closes, or it reads as a surplus and
  // a shortage. Said once, until answered or the next time it comes back;
  // never with the paper mode on, which answers it (`./paper`).
  const back = useReach((state) => state.back);
  const { busy, pending, firstSend } = useSaleCommand();
  const cache = useQueryClient();

  const mayCorrect = store.permissions.includes(
    "inventory:correct_during_sale",
  );
  const mayReportMissing = store.permissions.includes(
    "inventory:report_missing_during_sale",
  );
  // The organization's sizes come from the receiving endpoint, which asks
  // for `inventory:receive`; the default seller holds both.
  const mayReadLabel =
    mayCorrect && store.permissions.includes("inventory:receive");
  // A coat in hand the list does not show, found in the catalogue and sold
  // through «Товар на місці» (owner decision, 2026-10-14, В1 (а)): the same
  // two rights, and never from paper (ADR-0013 §6).
  const [fromCatalog, setFromCatalog] = useState(false);
  const mayCredit = store.permissions.includes("sale:credit");

  const locations = useQuery({
    queryKey: ["sale-locations", journalKey, store.id],
    queryFn: () =>
      api<Location[]>(`/stock-locations?store_id=${store.id}`, token),
    retry: false,
  });
  const sellable = (locations.data ?? []).filter(
    (location) => location.is_active && location.can_sell,
  );
  const onlyWarehouse = sellable.length === 1 ? sellable[0] : undefined;
  // A store that sells from two or more lists them all at once: each cell
  // says its warehouse and sells from there, and nothing is chosen above
  // the search (sale-slice TZ, P2-5; owner decision, 2026-10-17; «Усе на
  // бірці» task list, P0-5). One is the store's only warehouse, named in
  // the basket: "the client may prefill it when the store reaches only one
  // warehouse, but the server never chooses" (sale API, owner decision
  // 2026-09-17). A warehouse paused or no longer sold from leaves the till
  // as soon as it is read so (review, 2026-10-15).
  const searchAll = sellable.length >= 2;
  const locationId = onlyWarehouse?.id ?? "";
  // The only warehouse, named, and whether nothing has been recorded there
  // yet: nothing is sold or read there until its opening list or its first
  // delivery (owner decisions, 2026-10-02 and 2026-10-16; P1-5).
  const warehouse = onlyWarehouse?.name ?? "";
  const waiting = onlyWarehouse?.awaiting_first_stock === true;
  // Those still waiting for their opening list sell on paper meanwhile;
  // the others are listed (owner decision, 2026-10-17).
  const ready = sellable.filter((location) => !location.awaiting_first_stock);
  const stillWaiting = sellable.filter(
    (location) => location.awaiting_first_stock === true,
  );
  const places = useMemo(
    () =>
      searchAll
        ? new Map(
            (locations.data ?? [])
              .filter((location) => location.is_active && location.can_sell)
              .map((location) => [location.id, location.name]),
          )
        : null,
    [searchAll, locations.data],
  );
  // From the catalogue, with every warehouse listed: which one the coat in
  // hand is from, said by the seller, never guessed (owner decision,
  // 2026-09-17).
  const [catalogAt, setCatalogAt] = useState("");
  const catalogPlace = ready.find((location) => location.id === catalogAt);
  const stock = useStock({
    store,
    token,
    journalKey,
    locationId: searchAll ? null : locationId,
    query,
    enabled: !locations.isError && !waiting && (!searchAll || ready.length > 0),
  });
  const listed = (stock.data?.pages ?? []).flatMap((page) => page.items);
  const sellingHere = useMemo(
    () => new Set(sellable.map((location) => location.id)),
    [sellable],
  );
  const elsewhere = useElsewhere({
    others,
    token,
    journalKey,
    query,
    here: sellingHere,
  });
  const mayFindInCatalog = mayReadLabel && !paper;
  const sizes = useQuery({
    queryKey: ["sale-sizes", journalKey, store.id],
    queryFn: () =>
      api<SizeOption[]>(`/catalog/sizes?store_id=${store.id}`, token),
    enabled: mayReadLabel && !paper && draft.some((d) => d.unknownStock),
    retry: false,
  });
  // Who may be named as having sold: read only while the switch is on
  // (ADR-0013 §5.7). Only someone this list shows is ever sent.
  const sellers = useQuery({
    queryKey: sellersKey(journalKey, store.id),
    queryFn: () =>
      api<{ sellers: { user_id: string; display_name: string }[] }>(
        `/stores/${store.id}/sellers`,
        token,
      ),
    enabled: paper,
    retry: false,
  });
  const named =
    soldBy === null
      ? undefined
      : sellers.data?.sellers.find((seller) => seller.user_id === soldBy);

  // A basket that changed is a different business operation, and any answer
  // given about the old one no longer applies to it.
  function replaceDraft(next: Draft[]): void {
    setDraft(next);
    setCommandId(crypto.randomUUID());
    setFound({});
    setMissing({});
    setClarified({});
    setShortfall(null);
    setPresent("");
    setMethod(null);
  }

  /**
   * The switch (G20). Ticked, the basket stays, and any answer about the
   * shelf already given goes: a marked sale may not carry one (§5.3).
   * Unticked, a basket built from paper goes, with its answers and its
   * `command_id`: sent unmarked, its shortfall would offer «Товар на місці»
   * and record a coat found that never was.
   */
  function turnPaper(on: boolean, firstDaysPaper: boolean | null = null): void {
    setPaper(store.id, on, firstDaysPaper);
    // From paper nobody stands at the shelf: no coat is found in hand.
    setFromCatalog(false);
    setPaperDate("");
    setPaperTime("");
    setYesterday(false);
    setRefusal(null);
    setValidation("");
    if (on) {
      setFound({});
      setMissing({});
      setClarified({});
      setShortfall(null);
      setPresent("");
      setMethod(null);
    } else if (draft.length > 0) replaceDraft([]);
  }

  // A line says its warehouse while every one is listed, or the basket holds
  // more than one (review, 2026-10-17): two «Лоран шоколад · M» are then
  // told apart, and a shortfall says which shelf to look at.
  const spans = new Set(draft.map((d) => d.line.source_location_id)).size > 1;
  const nameOf = (id: string): string | undefined =>
    locations.data?.find((location) => location.id === id)?.name;
  const placeOf = (id: string): string =>
    searchAll || spans ? ` · ${visible(nameOf(id) ?? "")}` : "";
  // Where the goods leave from, named on a paper sale's press: a store may
  // sell from two warehouses, and the paper says which (G21).
  const from = [
    ...new Set(
      (draft.length > 0
        ? draft.map((d) => d.line.source_location_id)
        : [locationId]
      )
        .map(
          (id) => locations.data?.find((location) => location.id === id)?.name,
        )
        .filter((name): name is string => name !== undefined),
    ),
  ];

  /**
   * A size cell tapped (redesign P0-3): the coat goes in the basket at its
   * price, or one more of it if it is there already. The agreed price is the
   * one sold at, so it stays editable in the line (owner decisions,
   * 2026-09-15 and 2026-10-01); a model with none leaves it empty, never a
   * previous one's, and its field takes the cursor.
   */
  function put(item: StockOption): void {
    // A cell's own warehouse; an answer from a server before it said one
    // is the store's only one; and never none (the server never chooses).
    const place = item.location_id || locationId;
    if (!place) return;
    const line: SaleLine = {
      product_variant_id: item.product_variant_id,
      size_id: item.size_id,
      source_location_id: place,
      quantity: 1,
      unit_price: item.suggested_price ? asPrice(item.suggested_price) : "",
      discount_amount: "0.00",
    };
    const at = draft.findIndex((d) => stockKey(d.line) === stockKey(line));
    setValidation("");
    // The search done with, the keyboard goes — unless a new line's price is
    // to be typed next; and a coat in the basket is felt (spec §4.4; «Усе
    // на бірці» task list, P1-2).
    if (item.suggested_price || at >= 0) hideKeyboard();
    if (at >= 0) {
      const held = draft[at];
      if (held && held.line.quantity < 1000) {
        change(at, { quantity: held.line.quantity + 1 });
        buzz("light");
      }
      return;
    }
    if (draft.length >= 100) return;
    buzz("light");
    const id = crypto.randomUUID();
    replaceDraft([
      ...draft,
      {
        id,
        line,
        price: item.suggested_price ? asInput(item.suggested_price) : "",
        suggested: item.suggested_price,
        name: item.display_name,
        size: item.size_is_unknown ? "розмір невідомий" : item.size_label,
        stockSizeId: item.size_id,
        unknownStock: item.size_is_unknown,
        unknownNearby: listed.some(
          (other) =>
            (other.location_id || locationId) === place &&
            other.product_variant_id === item.product_variant_id &&
            other.size_is_unknown &&
            other.available_quantity > 0,
        ),
        unknownSize: item.size_is_unknown,
        fromUnknown: false,
      },
    ]);
    // A model with no price: the sheet opens, the cursor in its price.
    if (!item.suggested_price) {
      setBasketOpen(true);
      setFocusPrice(id);
    }
  }

  /** A line's quantity or price changed: a different basket (`replaceDraft`). */
  function change(
    index: number,
    edit: { quantity?: number; price?: string },
  ): void {
    replaceDraft(
      draft.map((d, i) => {
        if (i !== index) return d;
        const price = edit.price ?? d.price;
        return {
          ...d,
          price,
          line: {
            ...d.line,
            quantity: edit.quantity ?? d.line.quantity,
            unit_price: asPrice(price),
          },
        };
      }),
    );
  }

  /**
   * The size read off a coat held with its size not known: it is sold with
   * that size (ADR-0005 §11). "" takes the reading back. A reading that
   * makes a line the basket already has is refused at the press, felt as
   * an error; another size, a choice; the same one again, nothing (audit
   * 2026-11-25, sale P2-1 (а)).
   */
  function relabel(index: number, sizeId: string): void {
    const d = draft[index];
    if (!d) return;
    const label = sizes.data?.find((size) => size.size_id === sizeId);
    const line = { ...d.line, size_id: label ? label.size_id : d.stockSizeId };
    if (
      draft.some(
        (other, i) => i !== index && stockKey(other.line) === stockKey(line),
      )
    ) {
      setValidation("Такий рядок уже є в кошику — змініть кількість у ньому.");
      buzz("error");
      return;
    }
    setValidation("");
    if (line.size_id !== d.line.size_id) buzz("selection");
    replaceDraft(
      draft.map((other, i) =>
        i === index
          ? {
              ...other,
              line,
              size: label ? label.code : "розмір невідомий",
              unknownSize: !label,
              fromUnknown: label !== undefined,
            }
          : other,
      ),
    );
  }

  /**
   * A way pressed while a line waits — for its price, or, from paper, to be
   * taken out after its size was read off a label (G3): the sheet opens at
   * it, the cursor in the price missing (P0-5). Nothing is sent.
   */
  function toTheLine(): void {
    setBasketOpen(true);
    const unpriced = draft.find((d) => d.line.unit_price === "");
    if (unpriced) setFocusPrice(unpriced.id);
  }

  async function send(
    way: TillMethod,
    nextFound: Record<number, number>,
    nextMissing: Record<number, number>,
    nextClarified: Record<number, number>,
  ): Promise<void> {
    // From paper, nothing is sent until the series says which paper it is,
    // and the first days' day and time go together (owner decision,
    // 2026-10-16): the buttons wait, and so does this.
    if (paper && (firstDays === null || paperProblem !== null)) return;
    // A way pressed is a new try: the last one's refusal is said no more,
    // whatever stops this one (audit 2026-11-13, sale P1-3; review).
    setRefusal(null);
    // The buttons wait for every price; a sale is never sent without one.
    // What is missing is said in the basket's sheet, where it is typed.
    if (draft.some((d) => d.line.unit_price === "")) {
      setValidation(priceText);
      setBasketOpen(true);
      return;
    }
    // Nothing on the shelf of a line drops it from the sale (owner decision,
    // 2026-10-01; Q-G). Nothing on the shelf of any line leaves no sale to
    // make, and the basket records an empty shelf instead.
    const empty = draft.filter((_, index) => nextMissing[index] === 0);
    const emptyShelf = draft.length > 0 && empty.length === draft.length;
    // What will be sold: a line answered «на місці лише N» sells N.
    const sold = soldKopecks(draft, nextMissing);
    const terms =
      credit.inParts && !emptyShelf ? checkTerms(credit, sold) : null;
    if (typeof terms === "string") {
      // Refused at the press for what was typed: felt as an error (audit
      // 2026-11-28, frame P2-2).
      buzz("error");
      setValidation(terms);
      setBasketOpen(true);
      return;
    }
    // The paper's time as its day and hour, the store's wall clock (G1);
    // the first days' paper says so (ADR-0013 §5.8).
    const mark: OutageBody | null = paper
      ? {
          sold_by_user_id: named?.user_id ?? null,
          sold_at: paperAt(firstDays, paperDate, paperTime, yesterday),
          ...(firstDays === true ? { first_days: true as const } : {}),
        }
      : null;
    let key: string;
    try {
      // A new key per payload: one key then always answers one payload, and
      // a replay of it is unambiguous. `command_id` is what keeps the
      // corrected attempt from selling twice.
      key = crypto.randomUUID();
    } catch (error) {
      // The phone's own failure, before anything was sent: said as such,
      // never as the server's (ADR-0013 §3).
      setRefusal(error);
      return;
    }
    const asked = shortfall;
    setMethod(way);
    setShortfall(null);
    setRefusal(null);
    setValidation("");
    const outcome = await submitSale(journalKey, token, {
      key,
      emptyShelf,
      body: {
        store_id: store.id,
        command_id: commandId,
        lines: draft.map((d) => d.line),
        found_in_store: Object.entries(nextFound).map(([index, value]) => ({
          line_index: Number(index),
          quantity: value,
        })),
        missing_in_store: Object.entries(nextMissing).map(([index, value]) => ({
          line_index: Number(index),
          quantity: value,
        })),
        size_clarified: Object.entries(nextClarified).map(([index, value]) => ({
          line_index: Number(index),
          quantity: value,
        })),
        ...(terms ? { credit: terms } : {}),
        payment_method: way,
        // Only in paper mode: an ordinary sale has no such key (§7).
        ...(mark ? { outage: mark } : {}),
      },
    });
    if (outcome.kind === "sold" || outcome.kind === "nothing-sold") {
      // Answered: the basket kept is this sale's no more, whether or not the
      // till is still open to say so (review, 2026-10-27).
      forgetBasket();
      if (outcome.kind === "sold") {
        setReceipt(outcome.sale);
        setSentSizes(
          Object.fromEntries(draft.map((d) => [stockKey(d.line), d.size])),
        );
        buzz("success");
        setDropped(empty.map((d) => `${visible(d.name)} · ${visible(d.size)}`));
      } else {
        // The shortage is the server's record: felt as a sale is (audit
        // 2026-11-24, sale P2-1).
        buzz("success");
        setNothingSold(outcome.shelf);
      }
      setDraft([]);
      setFound({});
      setMissing({});
      setClarified({});
      setCommandId(crypto.randomUUID());
      setPresent("");
      setMethod(null);
      // A paper's time is one sale's: left, it would go on the next one,
      // and a wrong time is permanent (§7). The switch, which paper it is
      // and who sold stay for the series.
      setPaperDate("");
      setPaperTime("");
      setYesterday(false);
      // The next customer is someone else, and looks for something else.
      // Sold in parts, «Покупці» — and what a number owes, said here — are
      // read again (review, 2026-10-19).
      if (outcome.kind === "sold" && credit.inParts)
        void cache.invalidateQueries({ queryKey: ["credits", store.id] });
      setCredit(noTerms);
      // The shelf is read again: the whole list, once the search is cleared.
      if (query) {
        setText("");
        await cache.invalidateQueries({
          queryKey: ["sale-stock", journalKey, store.id],
          refetchType: "none",
        });
      } else {
        setText("");
        await stock.refetch();
      }
    } else if (outcome.kind === "refused") {
      const { error, shortfall: short } = outcome;
      const { details } = error;
      // Who sold, refused: who may be named is read again (`namedRefused`).
      if (namedRefused(error)) void sellers.refetch();
      if (
        error.code === "UNKNOWN_SIZE_STOCK" &&
        asked !== null &&
        details.product_variant_id === asked.product_variant_id &&
        details.location_id === asked.location_id
      ) {
        // «Товар на місці» was refused because this model is held here with
        // its size not known. Nothing was sold, the same shortfall stands,
        // and now the till knows which answer fits it.
        setHeldUnknown(
          (known) =>
            new Set([
              ...known,
              `${asked.location_id}:${asked.product_variant_id}`,
            ]),
        );
        const index = indexOf(asked);
        setFound(
          Object.fromEntries(
            Object.entries(nextFound).filter(([key]) => Number(key) !== index),
          ),
        );
        setShortfall(asked);
      } else if (short && details.reason === undefined) {
        setShortfall(short);
      } else {
        // A clarification refused for its own reason is withdrawn, so the
        // seller answers afresh rather than resending what cannot pass.
        setClarified({});
        setRefusal(error);
        // A refusal buzzes; the shelf's question above does not: it asks,
        // it does not fail (redesign P1-1).
        buzz("error");
      }
      setPresent("");
    }
  }

  /** A shortfall's answer: the same sale, the same way, one answer more. */
  function answer(
    nextFound: Record<number, number>,
    nextMissing: Record<number, number>,
    nextClarified: Record<number, number>,
  ): void {
    if (method) void send(method, nextFound, nextMissing, nextClarified);
  }

  function indexOf(short: Shortfall): number {
    return draft.findIndex(
      (d) =>
        stockKey(d.line) ===
        stockKey({
          source_location_id: short.location_id,
          product_variant_id: short.product_variant_id,
          size_id: short.size_id,
        }),
    );
  }

  // What is sold as the shelf's answers stand: the sum said (P2-1).
  const total = soldKopecks(draft, missing);
  const shortIndex = shortfall ? indexOf(shortfall) : -1;
  const shortDraft = shortIndex >= 0 ? draft[shortIndex] : undefined;
  // Whether the short line's model is held at its warehouse with its size not
  // known — and so whether the coat in hand may be one of those.
  const unknownHere =
    shortDraft !== undefined &&
    !shortDraft.unknownSize &&
    (shortDraft.fromUnknown ||
      shortDraft.unknownNearby ||
      heldUnknown.has(
        `${shortDraft.line.source_location_id}:${shortDraft.line.product_variant_id}`,
      ) ||
      listed.some(
        (item) =>
          (item.location_id || locationId) ===
            shortDraft.line.source_location_id &&
          item.product_variant_id === shortDraft.line.product_variant_id &&
          item.size_is_unknown &&
          item.available_quantity > 0,
      ));
  const working = busy || pending !== null;
  // The way of the sale sent for the first time (spec §6.5; «Усе на бірці»
  // task list, P0-2): its ring turns, the others step back. A kept sale
  // checked again is its stub's to say, not the dock's.
  const pressing = busy && firstSend ? method : null;
  // The panel's height is kept clear wherever the page scrolls to — a field
  // in focus — so nothing ends under it (review, 2026-10-15).
  const panelRef = useRef<HTMLDivElement>(null);
  usePanelRoom(panelRef, draft.length > 0);
  // The tray's basket row: the cursor's way back from the sheet when what
  // opened it is gone.
  const rowRef = useRef<HTMLButtonElement>(null);
  // What the shelf's question is about, read with its title.
  const shortSaid = useId();
  // The catalogue's warehouse and a label's size, each a row of chips
  // read with its caption.
  const chipsSaid = useId();
  // The question the catalogue's way answers, read with it.
  const catalogAsk = useId();
  // Turned on by its row, the paper's fields come into view over the tray:
  // the ways wait for them (screenshots, 2026-10-30).
  const paperRef = useRef<HTMLDivElement>(null);
  const paperAsked = useRef(false);
  // «З паперу» (stage 2, orders task list, P0-4): opened by the series' row,
  // and by the switch turned on, which says the paper anew.
  const seriesRow = useRef<HTMLButtonElement>(null);
  const [paperAsking, setPaperAsking] = useState(false);
  useEffect(() => {
    if (!paper || !paperAsked.current) return;
    paperAsked.current = false;
    paperRef.current?.scrollIntoView({ block: "nearest" });
  }, [paper]);
  // A refusal is said in the tray, over the ways pressed again, the page
  // never moved to it (audit 2026-11-13, sale P1-3). An emptied basket
  // takes the tray, and what it said, with it: the next coat's tray says
  // nothing of a basket gone.
  useEffect(() => {
    if (draft.length > 0) return;
    setRefusal(null);
    setValidation("");
  }, [draft.length]);
  // An empty basket closes its sheet, and the next coat does not open it.
  // Emptied in the sheet, the cursor goes to the search, where the next
  // model is found: the tray goes with the basket.
  useEffect(() => {
    if (draft.length > 0 || !basketOpen) return;
    setBasketOpen(false);
    setFocusSearch(true);
  }, [draft.length, basketOpen]);
  useEffect(() => {
    if (focusPrice === null) return;
    priceRefs.current.get(focusPrice)?.focus();
    setFocusPrice(null);
  }, [focusPrice]);
  useEffect(() => {
    if (!focusSearch || receipt) return;
    // The search may still be on its way, behind the warehouses being read:
    // the cursor waits for it.
    if (!searchRef.current) return;
    searchRef.current.focus();
    setFocusSearch(false);
  }, [focusSearch, receipt, locations.isPending, locationId]);
  // The ways wait until every line has its price (redesign P0-3).
  const priced = draft.every((d) => d.line.unit_price !== "");
  // The tray's basket row: how many coats, and the first line (§6.15).
  const units = draft.reduce((n, d) => n + d.line.quantity, 0);
  const first = draft[0];
  const basketSaid = `Кошик · ${String(units)}${first ? ` · ${visible(first.name)} · ${visible(first.size)}` : ""}`;
  const sheetShown = basketOpen && draft.length > 0;
  // The shelf's question waits under the basket's sheet, opened to mend
  // the terms its answer changed.
  const shortShown = shortfall !== null && !sheetShown;
  // Closed over the question, the basket's sheet takes what the terms needed
  // with it: an answer pressed again asks for it afresh, never in the
  // question's words (review, 2026-10-30).
  const closeBasket = (): void => {
    setBasketOpen(false);
    if (shortfall !== null) setValidation("");
  };
  // «На місці фактично є» asked: a count it refuses is said by that field,
  // in view over the keyboard (review, 2026-10-30).
  const countAsked =
    shortfall !== null &&
    shortDraft !== undefined &&
    !paper &&
    shortfall.correctable &&
    mayReportMissing &&
    shortfall.requested > 1;
  // From paper, no size is read off a label (G3): a line read so before
  // the switch was ticked holds the ways until it is taken out.
  const labelledOnPaper = paper && draft.some((d) => d.fromUnknown);
  // Paid in parts: what is paid now and what is left, as typed so far. The
  // receipt's figures are the server's.
  const paidNow =
    mayCredit && credit.inParts ? typedKopecks(credit.paid) : null;
  const owing =
    paidNow !== null && paidNow > 0n && paidNow < total
      ? { now: paidNow, left: total - paidNow }
      : null;
  // Named on every answer that sells: «… · Картка».
  const how = method ? ` · ${methodLabels[method]}` : "";

  if (nothingSold)
    return (
      <NothingSold
        shelf={nothingSold}
        next={() => {
          setNothingSold(null);
          setFocusSearch(true);
        }}
      />
    );

  if (receipt) {
    // From one warehouse, it is named once under the lines; from two, each
    // line says its own (spec S11; P0-5).
    const soldFrom = [
      ...new Set(receipt.items.map((item) => item.source_location_id)),
    ];
    return (
      <Receipt
        receipt={receipt}
        placeOf={(id) =>
          soldFrom.length > 1 ? ` · ${visible(nameOf(id) ?? "")}` : ""
        }
        place={
          soldFrom.length === 1 && soldFrom[0] !== undefined
            ? (nameOf(soldFrom[0]) ?? null)
            : null
        }
        storeId={store.id}
        token={token}
        userId={userId}
        dropped={dropped}
        next={() => {
          setReceipt(null);
          setDropped([]);
          setFocusSearch(true);
        }}
        fixMethod={fixMethod}
        returnSale={returnSale}
        sizes={sentSizes}
      />
    );
  }

  // «Вношу продаж з паперу», a switch row under the search (spec S08;
  // «Усе на бірці» task list, P0-5), «Ще»'s state; on, the paper's fields
  // under it. Where the till shows no search — a warehouse waiting for its
  // opening stock, the catalogue — it stands at the top, as before.
  const paperRow = (
    <>
      <PaperSwitch
        label="Вношу продаж з паперу"
        on={paper}
        turn={(on) => {
          paperAsked.current = on;
          turnPaper(on);
          // Turned on, the paper is said anew: «З паперу» in the same tap.
          setPaperAsking(on);
        }}
      />
      {paper && (
        <div ref={paperRef}>
          <PaperSeries
            firstDays={firstDays}
            who="Продавець"
            named={named?.display_name ?? null}
            open={() => {
              setPaperAsking(true);
            }}
            row={seriesRow}
          />
          <PaperWhen
            firstDays={firstDays}
            day={paperDate}
            time={paperTime}
            yesterday={yesterday}
            onDay={setPaperDate}
            onTime={(value) => {
              setPaperTime(value);
              if (!value) setYesterday(false);
            }}
            onYesterday={setYesterday}
          />
        </div>
      )}
      {paper && paperAsking && (
        <PaperSheet
          storeId={store.id}
          firstDays={firstDays}
          ask="Хто продав"
          people={sellers}
          chosen={named?.user_id ?? null}
          name={(userId) => {
            setSoldBy(store.id, userId);
          }}
          close={() => {
            setPaperAsking(false);
          }}
          fallback={seriesRow}
        />
      )}
    </>
  );
  const searchShown =
    Boolean(locationId || searchAll) &&
    !fromCatalog &&
    !(locationId && waiting) &&
    !(searchAll && ready.length === 0);

  return (
    <>
      <ScreenHeader title="Продаж" />
      {/* Held whenever its fieldset is — a kept operation of another
          journal's, or its own sale kept and sent, waiting or lost: drawn
          so, nothing faded (S12 №7; audit 2026-11-15, sale P2-5). A press on
          its way keeps its own look. */}
      <section
        className={blocked || working ? "till-held" : undefined}
      >
        {mode}
        {back && (
          <Banner kind="back" label="Сервер знову відповідає">
            <p>
              Сервер знову відповідає: продажі з паперу можна вносити. Внесіть їх
              до закриття каси.
            </p>
            {/* Its two text buttons, the link and «Пізніше» in pencil (spec
                S12 «Recovered», §6.23; audit 2026-11-18, frame P2-1 (б)). */}
            <div className="actions">
              <button
                type="button"
                className="text-button"
                disabled={blocked || working}
                onClick={() => {
                  // The paper of an outage the phone saw: said so, and still
                  // changeable below (owner decision, 2026-10-16).
                  turnPaper(true, false);
                }}
              >
                Вношу продаж з паперу
              </button>
              <button
                type="button"
                className="text-button later"
                onClick={backNoted}
              >
                Пізніше
              </button>
            </div>
          </Banner>
        )}
        {paper && (
          <Banner kind="paper" label="Режим: продаж з паперу">
            <h3>Режим: продаж з паперу</h3>
            {/* The seller does not see «Звіт» (owner decision, 2026-10-15, В5). */}
            {firstDays !== null && (
              <p>
                {firstDays
                  ? "Продаж позначать «з паперу». Він увійде в сьогоднішні продажі й у касу до наступного закриття."
                  : "Продаж позначать «продано під час збою». Він увійде в сьогоднішні продажі й у касу до наступного закриття."}
              </p>
            )}
          </Banner>
        )}
        <fieldset disabled={blocked || working}>
          {locations.isPending ? (
            <Placeholder said="Завантажуємо склади…" search under={paperRow} />
          ) : locations.error ? (
            <Failure
              error={locations.error}
              retry={() => {
                void locations.refetch();
              }}
            />
          ) : (
            // Nothing to choose above the search: the store's only warehouse,
            // or a cell per warehouse (P0-5). With none to sell from, a
            // manager's to give — the blank tag, a sentence a line (spec
            // §6.28; audit after stage 2, sale P1-2).
            sellable.length === 0 && (
              <Empty
                title="Доступних складів немає."
                meta="Зверніться до менеджера."
              />
            )
          )}
          {/* Where the till shows no search, in its place. */}
          {!searchShown && !locations.isPending && paperRow}
          {locationId && waiting ? (
            // Nothing is sold there until the list is approved (owner
            // decision, 2026-10-02): the shop sells on paper meanwhile, and
            // the paper is typed in once it is (redesign P1-5). The blank
            // tag: the fact its line, what to do its meta (sale P1-2).
            <Empty
              title={`На складі «${visible(warehouse)}» зараз немає товару в обліку.`}
              meta="Поки власник не затвердить початкові залишки, продавайте на папері."
            />
          ) : searchAll && ready.length === 0 ? (
            <Empty
              title="На складах магазину зараз немає товару в обліку."
              meta="Поки власник не затвердить початкові залишки, продавайте на папері."
            />
          ) : fromCatalog && searchAll ? (
            <>
              {/* Deciding chips 44, none chosen beforehand: the seller says
                  which warehouse the coat leaves, never the till (owner
                  decision, 2026-09-17; audit after stage 2, sale P2-3). */}
              <div
                className="catalog-at"
                role="group"
                aria-labelledby={`${chipsSaid}-at`}
              >
                <p className="return-place-ask" id={`${chipsSaid}-at`}>
                  З якого складу віддаєте?
                </p>
                <div className="chips">
                  {ready.map((location) => (
                    <button
                      type="button"
                      className="chip"
                      key={location.id}
                      data-location={location.id}
                      aria-pressed={catalogAt === location.id}
                      onClick={() => {
                        // Another warehouse — a choice; the same one,
                        // nothing (audit 2026-11-25, sale P2-1 (а)).
                        if (catalogAt !== location.id) buzz("selection");
                        setCatalogAt(location.id);
                      }}
                    >
                      {visible(location.name)}
                    </button>
                  ))}
                </div>
              </div>
              {catalogPlace ? (
                <FromCatalog
                  store={store}
                  token={token}
                  scopeKey={journalKey}
                  warehouse={catalogPlace.name}
                  locationId={catalogPlace.id}
                  pick={put}
                  close={() => {
                    setFromCatalog(false);
                  }}
                />
              ) : (
                <button
                  type="button"
                  className="quiet"
                  onClick={() => {
                    setFromCatalog(false);
                  }}
                >
                  До списку
                </button>
              )}
            </>
          ) : locationId && fromCatalog ? (
            <FromCatalog
              store={store}
              token={token}
              scopeKey={journalKey}
              warehouse={warehouse}
              locationId={locationId}
              pick={put}
              close={() => {
                setFromCatalog(false);
              }}
            />
          ) : (
            (locationId || searchAll) && (
              <>
                <StockSearch
                  text={text}
                  type={setText}
                  query={query}
                  stock={stock}
                  warehouse={warehouse}
                  places={places}
                  pick={put}
                  canAdd={(item) =>
                    draft.length < 100 ||
                    draft.some(
                      (d) =>
                        stockKey(d.line) ===
                        stockKey({
                          source_location_id: item.location_id || locationId,
                          product_variant_id: item.product_variant_id,
                          size_id: item.size_id,
                        }),
                    )
                  }
                  // The line a tap on this cell adds to, as `put` finds it:
                  // a size read off a label is the cell of that size.
                  chosen={(item) =>
                    draft.find(
                      (d) =>
                        stockKey(d.line) ===
                        stockKey({
                          source_location_id: item.location_id || locationId,
                          product_variant_id: item.product_variant_id,
                          size_id: item.size_id,
                        }),
                    )?.line.quantity ?? 0
                  }
                  chosenIn="у кошику"
                  offerHeld={paper}
                  sticky
                  searchRef={searchRef}
                  under={
                    <>
                      {paperRow}
                      {searchAll && stillWaiting.length > 0 && (
                        // Owner decision, 2026-10-17: the others listed,
                        // these on paper meanwhile (P1-5). Under the
                        // paper's switch: over the search it pushed both
                        // down as the warehouses came, a tap on them lost
                        // (2026-12-23).
                        <p className="hint">
                          {stillWaiting.length === 1
                            ? `Склад «${visible(stillWaiting[0]?.name ?? "")}» ще чекає початкових залишків: його товар продавайте на папері.`
                            : `Склади ${stillWaiting.map((location) => `«${visible(location.name)}»`).join(", ")} ще чекають початкових залишків: їхній товар продавайте на папері.`}
                        </p>
                      )}
                    </>
                  }
                  elsewhere={elsewhere}
                  // Said over the models alone: under a blank tag, a plate
                  // or the rows' places nothing is to be found up there
                  // (audit 2026-11-23, sale P2-2).
                  hint={
                    draft.length === 0 &&
                    (locationId || (searchAll && ready.length > 0)) &&
                    !waiting &&
                    !fromCatalog && (
                      <p className="hint">
                        Кошик порожній — знайдіть модель угорі.
                      </p>
                    )
                  }
                  {...(openModel
                    ? {
                        open: (model: Opened) => {
                          openModel(model, text);
                        },
                      }
                    : {})}
                  offer={
                    mayFindInCatalog ? (
                      // A link of its sentence on a line of its own, never
                      // a button's edge, as «Шукати там» (spec S09 №7;
                      // audit 2026-11-20, sale P2-1).
                      <p className="hint catalog-offer">
                        <span id={catalogAsk}>
                          Товар у руках, а в списку його немає?
                        </span>{" "}
                        <button
                          type="button"
                          className="text-button"
                          aria-describedby={catalogAsk}
                          onClick={() => {
                            setCatalogAt("");
                            setFromCatalog(true);
                          }}
                        >
                          Знайти в каталозі
                        </button>
                      </p>
                    ) : null
                  }
                />
              </>
            )
          )}
          {sizes.error && (
            <Failure
              error={sizes.error}
              retry={() => {
                void sizes.refetch();
              }}
            />
          )}
        </fieldset>
        {shortShown && (
          // The shelf's question as a sheet over the till (spec §4.3, S09;
          // «Усе на бірці» task list, P0-5), in the same words. Closed,
          // nothing is sold and the basket stays: a way pressed again asks
          // the server afresh.
          <Sheet
            title="Залишку не вистачає"
            close={() => {
              setShortfall(null);
              setPresent("");
              setValidation("");
            }}
            fallback={rowRef}
            said={shortSaid}
          >
            <div className="short-sheet">
              {validation && !countAsked && <p role="alert">{validation}</p>}
              {shortDraft === undefined || shortIndex < 0 ? (
                <p id={shortSaid}>
                  Сервер відмовив через товар, якого немає в цьому кошику.
                  Оновіть залишки й складіть кошик заново.
                </p>
              ) : (
                <>
                  <p id={shortSaid}>
                    {visible(shortDraft.name)} · {visible(shortDraft.size)}
                    {placeOf(shortDraft.line.source_location_id)}: у кошику{" "}
                    {shortfall.requested} шт., в обліку{" "}
                    {shortfall.available} шт.
                    {shortfall.reserved === true &&
                      " поза резервом замовлення."}
                  </p>
                  {paper ? (
                    // Nothing that describes the shelf now (§6, §7).
                    <p>
                      {shortfall.reserved === true ? paperReserved : paperGone}
                    </p>
                  ) : !shortfall.correctable ? (
                    <p>
                      Цей залишок неможливо виправити під час продажу —
                      частина одиниць у резерві замовлення. Зменшіть
                      кількість або продайте інший товар.
                    </p>
                  ) : (
                    <>
                      {mayCorrect && unknownHere && (
                        <>
                          <p>
                            Ця модель є на складі з невідомим розміром. Якщо
                            у вас одна з тих одиниць, уточніть її розмір —
                            вона продасться як {visible(shortDraft.size)}.
                          </p>
                          <button
                            type="button"
                            disabled={working}
                            onClick={() => {
                              const next = {
                                ...clarified,
                                [shortIndex]:
                                  shortfall.requested - shortfall.available,
                              };
                              const nextFound = besides(found, shortIndex);
                              const nextMissing = besides(missing, shortIndex);
                              setClarified(next);
                              setFound(nextFound);
                              setMissing(nextMissing);
                              answer(nextFound, nextMissing, next);
                            }}
                          >
                            Розмір з етикетки — продати як{" "}
                            {visible(shortDraft.size)}
                            {how}
                          </button>
                        </>
                      )}
                      {mayCorrect &&
                        !unknownHere &&
                        !shortDraft.unknownSize && (
                          <button
                            type="button"
                            disabled={working}
                            onClick={() => {
                              const next = {
                                ...found,
                                [shortIndex]:
                                  shortfall.requested - shortfall.available,
                              };
                              const nextMissing = besides(missing, shortIndex);
                              const nextClarified = besides(
                                clarified,
                                shortIndex,
                              );
                              setFound(next);
                              setMissing(nextMissing);
                              setClarified(nextClarified);
                              answer(next, nextMissing, nextClarified);
                            }}
                          >
                            Товар на місці — продати {shortfall.requested}
                            {how}
                          </button>
                        )}
                      {mayReportMissing && (
                        <button
                          type="button"
                          disabled={working}
                          onClick={() => {
                            const next = { ...missing, [shortIndex]: 0 };
                            const nextFound = besides(found, shortIndex);
                            const nextClarified = besides(
                              clarified,
                              shortIndex,
                            );
                            setMissing(next);
                            setFound(nextFound);
                            setClarified(nextClarified);
                            answer(nextFound, next, nextClarified);
                          }}
                        >
                          {/* An empty shelf recorded takes no money. */}
                          {draft.every(
                            (_, index) =>
                              index === shortIndex || missing[index] === 0,
                          )
                            ? "На полиці немає жодної — записати нестачу"
                            : `На полиці немає жодної — продати решту${how}`}
                        </button>
                      )}
                      {mayReportMissing && shortfall.requested > 1 && (
                        <>
                          <label>
                            На місці фактично є, шт.
                            <input
                              inputMode="numeric"
                              enterKeyHint="done"
                              value={present}
                              onChange={(event) => {
                                setPresent(event.target.value);
                              }}
                            />
                          </label>
                          {validation && <p role="alert">{validation}</p>}
                          <button
                            type="button"
                            disabled={working}
                            onClick={() => {
                              const count = Number(present);
                              if (
                                !/^\d+$/.test(present) ||
                                count < 1 ||
                                count >= shortfall.requested
                              ) {
                                buzz("error");
                                setValidation(
                                  `Вкажіть від 1 до ${String(shortfall.requested - 1)} шт. Якщо немає жодної — натисніть «На полиці немає жодної».`,
                                );
                                return;
                              }
                              const next = { ...missing, [shortIndex]: count };
                              const nextFound = besides(found, shortIndex);
                              const nextClarified = besides(
                                clarified,
                                shortIndex,
                              );
                              setMissing(next);
                              setFound(nextFound);
                              setClarified(nextClarified);
                              answer(nextFound, next, nextClarified);
                            }}
                          >
                            Продати стільки, скільки є{how}
                          </button>
                        </>
                      )}
                      {/* The next step alone, never the rule («Усе на бірці»
                          task list, P2-1). */}
                      {!mayCorrect && !mayReportMissing && (
                        <p>Покличте менеджера або зменшіть кількість.</p>
                      )}
                      {mayCorrect && !mayReportMissing && (
                        <p>
                          Немає на полиці? Приберіть рядок і попросіть менеджера
                          виправити залишок.
                        </p>
                      )}
                    </>
                  )}
                  <button
                    type="button"
                    className="quiet"
                    onClick={() => {
                      // A count's refusal goes with its line; the last line
                      // gone, so is the tray, and the cursor goes to the
                      // search (review, 2026-10-30).
                      setValidation("");
                      if (draft.length === 1) setFocusSearch(true);
                      replaceDraft(draft.filter((_, i) => i !== shortIndex));
                    }}
                  >
                    Прибрати з кошика
                  </button>
                </>
              )}
            </div>
          </Sheet>
        )}
        {sheetShown && (
          <Sheet
            title="Кошик"
            close={closeBasket}
            fallback={rowRef}
            foot={
              <button
                type="button"
                className="quiet sheet-done"
                onClick={closeBasket}
              >
                Готово
              </button>
            }
          >
            <fieldset disabled={blocked || working}>
              {validation && <p role="alert">{validation}</p>}
              {draft.map((d, index) => (
                <div
                  className={index === shortIndex ? "line short" : "line"}
                  key={d.id}
                >
                  <strong id={`${chipsSaid}-name-${String(index)}`}>
                    {visible(d.name)} · {visible(d.size)}
                  </strong>
                  {/* Where it leaves from, under it (spec §6.16; P0-5): the
                      till no longer says it above the search. */}
                  {nameOf(d.line.source_location_id) !== undefined && (
                    <span className="line-place">
                      Склад: {visible(nameOf(d.line.source_location_id) ?? "")}
                    </span>
                  )}
                  <div className="line-edit">
                    <div
                      className="stepper"
                      role="group"
                      aria-label={`Кількість: ${visible(d.name)} · ${visible(d.size)}${placeOf(d.line.source_location_id)}`}
                    >
                      <button
                        type="button"
                        aria-label="Менше"
                        disabled={d.line.quantity <= 1}
                        onClick={() => {
                          change(index, { quantity: d.line.quantity - 1 });
                          buzz("light");
                        }}
                      >
                        −
                      </button>
                      <output>{d.line.quantity}</output>
                      <button
                        type="button"
                        aria-label="Більше"
                        disabled={d.line.quantity >= 1000}
                        onClick={() => {
                          change(index, { quantity: d.line.quantity + 1 });
                          buzz("light");
                        }}
                      >
                        +
                      </button>
                    </div>
                    <label>
                      Ціна, грн
                      <input
                        ref={(input) => {
                          if (input) priceRefs.current.set(d.id, input);
                          else priceRefs.current.delete(d.id);
                        }}
                        inputMode="decimal"
                        enterKeyHint="done"
                        placeholder="0,00"
                        value={d.price}
                        onChange={(event) => {
                          change(index, { price: event.target.value });
                        }}
                        // The keyboard's «Готово» closes the sheet, as its
                        // own button does.
                        onKeyDown={(event) => {
                          if (event.key !== "Enter") return;
                          event.preventDefault();
                          hideKeyboard();
                          closeBasket();
                        }}
                      />
                    </label>
                  </div>
                  <PriceHint
                    typed={d.price}
                    price={d.line.unit_price}
                    suggested={d.suggested}
                  />
                  {found[index] !== undefined && (
                    <span>Підтверджено на місці: +{found[index]}</span>
                  )}
                  {missing[index] === 0 ? (
                    <span>На полиці немає — не продається</span>
                  ) : (
                    missing[index] !== undefined && (
                      <span>На місці лише {missing[index]}</span>
                    )
                  )}
                  {d.unknownStock && paper && (
                    // A size read off a coat in hand: on paper nobody holds it (G3;
                    // owner decision, 2026-10-15, В5).
                    <span className="hint">
                      Товар з невідомим розміром вносьте як «розмір невідомий».
                    </span>
                  )}
                  {d.unknownStock && mayReadLabel && !paper && (
                    // Deciding chips 44, «Не читали» chosen as the list's
                    // empty choice was; the same size sent (audit after
                    // stage 2, sale P2-3). «Не читали» seen, the whole
                    // words heard (owner, 2026-11-11).
                    // Read with its caption and its line's model: two lines
                    // whose size is not known are told apart (review).
                    <div
                      className="label-size"
                      role="group"
                      aria-labelledby={`${chipsSaid}-label-${String(index)} ${chipsSaid}-name-${String(index)}`}
                    >
                      <p
                        className="return-place-ask"
                        id={`${chipsSaid}-label-${String(index)}`}
                      >
                        Розмір з етикетки
                      </p>
                      <div className="chips">
                        <button
                          type="button"
                          className="chip"
                          aria-pressed={!d.fromUnknown}
                          aria-label="Не читали — продати як «розмір невідомий»"
                          onClick={() => {
                            relabel(index, "");
                          }}
                        >
                          Не читали
                        </button>
                        {sizes.isPending ? (
                          // Their places while they are read.
                          <>
                            <span className="visually-hidden" role="status">
                              Завантажуємо розміри…
                            </span>
                            <span
                              className="chip skeleton"
                              aria-hidden="true"
                            />
                            <span
                              className="chip skeleton"
                              aria-hidden="true"
                            />
                          </>
                        ) : (
                          (sizes.data ?? []).map((size) => (
                            <button
                              type="button"
                              className="chip"
                              key={size.size_id}
                              data-size={size.size_id}
                              // An unread line's size is «розмір невідомий»,
                              // never among these (ADR-0005 §3).
                              aria-pressed={d.line.size_id === size.size_id}
                              onClick={() => {
                                relabel(index, size.size_id);
                              }}
                            >
                              {visible(size.code)}
                            </button>
                          ))
                        )}
                      </div>
                      {sizes.error && (
                        // The sizes not read, said in the sheet, where the
                        // chips are; its retry reads them (review).
                        <Unread
                          error={sizes.error}
                          held={sizes.isFetching}
                          retry={() => {
                            void sizes.refetch();
                          }}
                        />
                      )}
                      <p className="hint">
                        Прочитали розмір на етикетці — оберіть його, і товар
                        продасться з цим розміром.
                      </p>
                    </div>
                  )}
                  {d.fromUnknown && (
                    <span className="hint">
                      Розмір з етикетки; в обліку — «розмір невідомий»
                    </span>
                  )}
                  {clarified[index] !== undefined && (
                    <span>
                      Розмір уточнено: {clarified[index]} шт. з «розмір невідомий»
                    </span>
                  )}
                  <button
                    type="button"
                    className="quiet"
                    onClick={() => {
                      replaceDraft(draft.filter((_, i) => i !== index));
                    }}
                  >
                    Прибрати {visible(d.name)}
                    {placeOf(d.line.source_location_id)}
                  </button>
                </div>
              ))}
              {mayCredit && (
                <TermsFields
                  value={credit}
                  // The terms changed take what they needed with them, as
                  // «Клієнт забрав»'s do (audit 2026-11-13, sale P1-3;
                  // review).
                  change={(next) => {
                    setCredit(next);
                    setValidation("");
                  }}
                  total={total}
                  // One line at 360 px (credits task list, P1-5), and where
                  // the next payments are taken: the till's «Внесок» («Усе
                  // на бірці» sections task list, P2-2; В5 (а)).
                  hint="Решту — у «Продажі» › «Внесок»."
                  storeId={store.id}
                  token={token}
                  done={closeBasket}
                />
              )}
            </fieldset>
          </Sheet>
        )}
        {/* What to do with the terminal, over the tray in the page's own
            flow: the tray keeps to its rows (P0-5). */}
        {draft.length > 0 && (
          <p className="hint">
            {paper
              ? firstDays === null
                ? "Оберіть угорі, що вносите з паперу."
                : firstDays
                  ? // The card was charged before the app (owner, 2026-10-16).
                    "Оплату вже взяли: натисніть, як оплатили. На терміналі нічого не проводьте."
                  : // The card was charged during the outage (G19).
                    "Оплату взяли під час збою: натисніть, як оплатили. На терміналі нічого не проводьте."
              : "Спершу натисніть, як платить покупець, потім проведіть на терміналі суму з чека: вона може змінитися, якщо товару не виявиться на полиці."}
          </p>
        )}
        {/* The tray under the thumb (spec §6.15; «Усе на бірці» task list,
            P0-5): the basket in one row that opens its sheet, what is paid,
            and the three ways, which sell when pressed (owner decision,
            2026-10-04). It shows once the basket holds something. */}
        {draft.length > 0 && (
          <div className="pay-panel till-tray" ref={panelRef}>
            <button
              ref={rowRef}
              type="button"
              className="tray-basket"
              aria-haspopup="dialog"
              aria-label={basketSaid}
              onClick={() => {
                // Not while a press is sent: its answer is said on the page.
                if (!working) setBasketOpen(true);
              }}
            >
              <span className="tray-count">Кошик · {units}</span>
              {first && (
                <span className="tray-what">
                  {visible(first.name)} · {visible(first.size)}
                </span>
              )}
              <Icon name="chevron-right" size={16} className="tray-open" />
            </button>
            {/* What is paid and how: the basket's row is not of it. */}
            <div role="group" aria-label="Продати — як платить покупець">
              <p className="pay-total">
                {!priced ? (
                  // A sum without a line's price is no sum to say (review,
                  // 2026-10-15).
                  <>
                    Разом <strong className="sum">—</strong>
                  </>
                ) : owing ? (
                  <>
                    Зараз <Sum value={money(decimal(owing.now))} /> ·
                    винен <Sum value={money(decimal(owing.left))} />
                  </>
                ) : (
                  <>
                    Разом <Sum value={money(decimal(total))} />
                  </>
                )}
              </p>
              <SendingLine busy={pressing !== null} />
              {/* Where «Ще надсилаємо…» stood while it was sent: a way's
                  refusal, or what the terms need with the sheet closed,
                  over the ways to press again — the tray rising by it, the
                  ways where they were, the page not moved (audit
                  2026-11-13, sale P1-3). */}
              {refusal !== null && (
                <p role="alert" className="tray-refused">
                  {pressedRefusalText(refusal)}
                </p>
              )}
              {validation && !sheetShown && !shortShown && (
                <p role="alert" className="tray-refused">
                  {validation}
                </p>
              )}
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
                      blocked ||
                      working ||
                      (paper && (firstDays === null || paperProblem !== null))
                    }
                    // Waiting for a line: dimmed, and a press opens the sheet
                    // at it — what it waits for is said there.
                    aria-disabled={!priced || labelledOnPaper || undefined}
                    onClick={() => {
                      if (!priced || labelledOnPaper) toTheLine();
                      else void send(way, found, missing, clarified);
                    }}
                  >
                    {pressing === way && <Eyelet state="spin" size={20} />}
                    {paper
                      ? `З паперу · ${methodLabels[way]}`
                      : methodLabels[way]}
                  </button>
                ))}
              </div>
              {paper && (
                // Seen before the press: a forgotten switch marks a live sale
                // for good, with a colleague's name (G6).
                <p className="pay-seller">
                  Продавець:{" "}
                  {named ? visible(named.display_name) : "не вказано"}
                  {from.length > 0 &&
                    ` · ${from.length > 1 ? "склади" : "склад"}: ${from.map((name) => visible(name)).join(", ")}`}
                </p>
              )}
            </div>
          </div>
        )}
      </section>
    </>
  );
}

/**
 * «Сьогодні ви продали N шт.» under the receipt's heading (owner decisions,
 * 2026-10-16, В8, and 2026-10-17): the seller's own units today, less those
 * returned, as the server counts them, read once for each receipt. Never a
 * sum or a way (G32). Its line is there from the start, so nothing moves
 * under the finger when the figure comes; it stays empty if the server does
 * not answer, and the receipt is the same.
 */
function SoldToday({
  storeId,
  token,
  saleId,
}: {
  storeId: string;
  token: string;
  saleId: string;
}): JSX.Element {
  const sold = useQuery({
    queryKey: ["sold-today", storeId, saleId],
    queryFn: () =>
      api<{ business_day: string; units: number }>(
        `/sales/sold-today?store_id=${encodeURIComponent(storeId)}`,
        token,
      ),
    staleTime: Infinity,
  });
  return (
    <p className="sold-today" role="status">
      {sold.data ? `Сьогодні ви продали ${String(sold.data.units)} шт.` : ""}
    </p>
  );
}

/** What the stub says to do with the money, by its way (spec S11). */
const waySays: Partial<Record<PaymentMethod, string>> = {
  CASH: "У касу",
  CARD: "Проведіть на терміналі",
  TRANSFER: "Перевірте, що переказ надійшов, перш ніж віддати товар",
};

function Receipt({
  receipt,
  placeOf,
  place,
  storeId,
  token,
  userId,
  dropped,
  next,
  fixMethod,
  returnSale,
  sizes,
}: {
  receipt: SaleReceipt;
  /** « · Свій» after a line, where the sale's warehouses need telling apart. */
  placeOf: (id: string) => string;
  /** The one warehouse the sale left from, named under its lines; null when
   * the lines name theirs, or it is not known. */
  place: string | null;
  storeId: string;
  token: string;
  userId: string;
  dropped: string[];
  next: () => void;
  fixMethod: ((sale: SaleReceipt) => void) | undefined;
  returnSale: ((sale: SaleReceipt) => void) | undefined;
  /** The basket's sizes by stock key, for an answer that names none. */
  sizes: Record<string, string>;
}): JSX.Element {
  // «Оформити повернення» heard with its question, as the till's other links
  // under theirs (audit 2026-11-22, sale P2-2).
  const returnAsk = useId();
  // The tray goes with the way pressed: the reader starts here, and so does
  // the page — on the title, never a field, so no keyboard opens (spec
  // §6.30; audit 2026-11-15, sale P2-1).
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    heading.current?.focus();
  }, []);
  // An answer recorded before the way was asked names none (ADR-0012 §B12).
  const way = receipt.payment_method ?? null;
  // A sale typed from paper (ADR-0013 §5.6): its mark, and money taken
  // during the outage is never charged again.
  const mark = receipt.outage ?? null;
  const paid =
    mark !== null && way !== null
      ? paidDuringOutage(way, mark.first_days === true)
      : null;
  // What to do with the money (spec S11; «Усе на бірці» task list, P0-2):
  // the terminal for a card, the drawer for cash, a transfer checked before
  // the goods go (ADR-0012 G38). Typed from paper, the money was taken
  // already: only what the paper says of it, and nothing of cash.
  const say =
    way === null
      ? null
      : mark !== null
        ? paid && `${paid.charAt(0).toUpperCase()}${paid.slice(1)}.`
        : (waySays[way] ?? null);
  return (
    // «Новий продаж» under the thumb, at the menu's top however short the
    // receipt (spec §6.5; audit 2026-11-13, sale P1-2).
    <ResultScreen
      className="receipt"
      dock={
        <button type="button" className="primary" onClick={next}>
          Новий продаж
        </button>
      }
    >
      <ScreenHeader
        ref={heading}
        focusable
        className="result-title t-sheet"
        title={
          <>
            <RecordedMark />
            Продаж записано
          </>
        }
      />
      {/* A sale typed from paper for someone else is theirs, and says
          nothing of the seller's own day (owner decision, 2026-10-17). */}
      {(mark === null ||
        mark.sold_by_user_id === null ||
        mark.sold_by_user_id === userId) && (
        <SoldToday storeId={storeId} token={token} saleId={receipt.id} />
      )}
      <Stub state="recorded">
        {(way !== null || mark) && (
          <p className="stub-head">
            {way !== null && <WaySticker way={way} />}
            {mark && <Sticker tone="warn">{markText(mark)}</Sticker>}
          </p>
        )}
        {say !== null && <p className="stub-say">{say}</p>}
        {/* Paid in parts, the terminal takes only what is paid now: that
            sum first (redesign P0-6). From the answer, never worked out. */}
        <p className="stub-sum">
          {(receipt.credit || way === null) && (
            <span className="stub-sum-what">
              {receipt.credit ? "Зараз" : "Разом"}{" "}
            </span>
          )}
          <Sum
            value={money(
              receipt.credit ? receipt.credit.paid_now : receipt.total,
            )}
          />
        </p>
        {receipt.credit && (
          <>
            <p className="stub-line">
              Разом за товар <strong>{money(receipt.total)}</strong>
            </p>
            <p className="stub-line">
              Покупець винен <OwedSum value={receipt.credit.owed} />
            </p>
            {/* Where the next payments are taken: the sections' task list's
                В5 (а), one word with it («Усе на бірці» task list, P0-4),
                to ask the owner. */}
            <p className="stub-line">Наступні внески — у «Продажі» › «Внесок».</p>
          </>
        )}
        <Perforation />
        {/* Each line: the model, its size, how many at what price
            (redesign P1-1), and its warehouse where they differ. */}
        {receipt.items.map((item) => {
          const sent = sizes[stockKey(item)];
          const size =
            item.size !== undefined && item.size !== null
              ? sizeLabel(item.size)
              : sent !== undefined
                ? visible(sent)
                : null;
          return (
            <div className="line" key={item.id}>
              <strong>
                {visible(item.display_name)}
                {size !== null && ` · ${size}`}
                {placeOf(item.source_location_id)}
              </strong>
              <span>
                {item.quantity} × {money(item.final_unit_price)}
              </span>
            </div>
          );
        })}
        {place !== null && <p className="stub-line">Склад: {visible(place)}</p>}
      </Stub>
      {/* What the sale did to the books, in coats, as the server counted
          them; an answer stored before it counted says it without. */}
      {(receipt.found_quantity ?? receipt.corrections.length) > 0 && (
        <p className="hint">
          Знайдене на полиці додано в облік
          {typeof receipt.found_quantity === "number"
            ? `: ${String(receipt.found_quantity)} шт.`
            : "."}
        </p>
      )}
      {dropped.length > 0 && (
        <p>Не продано — на полиці не було: {dropped.join(", ")}.</p>
      )}
      {(receipt.missing_quantity ?? receipt.shortages.length) > 0 && (
        <p className="hint">
          На полиці не знайшли — з обліку знято
          {typeof receipt.missing_quantity === "number"
            ? `: ${String(receipt.missing_quantity)} шт.`
            : "."}{" "}
          Перевірте склад із менеджером.
        </p>
      )}
      {receipt.clarified
        ? receipt.clarified.map((clarified) => (
            <p className="hint" key={clarified.size}>
              Розмір з етикетки записано: {clarified.quantity} шт. як{" "}
              {sizeLabel(clarified.size)}.
            </p>
          ))
        : receipt.size_reclassifications.length > 0 && (
            <p className="hint">Розмір з етикетки записано.</p>
          )}
      {fixMethod && way !== null && (
        <button
          type="button"
          className="quiet"
          onClick={() => {
            fixMethod(receipt);
          }}
        >
          Змінити спосіб оплати
        </button>
      )}
      {returnSale && (
        // A sale is never changed: a mistake is returned, then sold again
        // (I8; redesign P1-2).
        <p className="hint return-offer">
          <span id={returnAsk}>Помилилися з товаром чи ціною?</span>{" "}
          {/* A link of its sentence, never a button's edge (spec S11 №9;
              audit 2026-11-18, frame P2-1 (б)), read with it (audit
              2026-11-22, sale P2-2). */}
          <button
            type="button"
            className="text-button"
            aria-describedby={returnAsk}
            onClick={() => {
              returnSale(receipt);
            }}
          >
            Оформити повернення
          </button>
        </p>
      )}
    </ResultScreen>
  );
}

/**
 * Nothing in the basket was on the shelf: no sale, and the shortage
 * recorded — by the server; the screen only names it. Its record a stub
 * torn off, «Новий продаж» under the thumb in the receipt's dock (spec
 * §6.30, P3; audit after stage 2, sale P2-3). The words as they were.
 */
function NothingSold({
  shelf,
  next,
}: {
  shelf: EmptyShelf;
  next: () => void;
}): JSX.Element {
  // A result as the others: its title at their size, the reader starting
  // on it — no mark, since nothing was sold (spec §6.30; audit 2026-11-15,
  // sale P2-1).
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    heading.current?.focus();
  }, []);
  return (
    // Under the thumb, as the receipt's, at the menu's top (spec §6.5;
    // audit 2026-11-13, sale P1-2).
    <ResultScreen
      className="nothing-sold"
      dock={
        <button type="button" className="primary" onClick={next}>
          Новий продаж
        </button>
      }
    >
      <ScreenHeader
        ref={heading}
        focusable
        className="result-title t-sheet"
        title="Продажу немає"
      />
      <p>Нічого з кошика не було на полиці.</p>
      <Settled own>
        <h3>Нестачу записано</h3>
        {shelf.lines.map((line) => (
          <div
            className="line"
            key={`${line.source_location_id}:${line.product_variant_id}:${line.size_id}`}
          >
            <strong>
              {visible(line.display_name)} · {sizeLabel(line.size)}
            </strong>
            <span>
              {line.removed > 0
                ? `Знято з обліку: ${String(line.removed)} шт.`
                : "Облік і так не мав цих одиниць — нічого не знято."}
            </span>
          </div>
        ))}
      </Settled>
      <p className="hint">Перевірте склад із менеджером.</p>
    </ResultScreen>
  );
}

/**
 * What the till can say about a refusal it knows the cause of. A kept sale
 * refused on resend says it too (`@/cash/errors`, ADR-0013 §8).
 */
/** A conflict the till knows nothing more of (sale-slice TZ, P2-4): what
 * happened alone, never «спробуйте ще раз» — the fate and the step follow
 * it (owner, 2026-11-11, В-П1 (б); audit after stage 2, sale P2-5). */
export const TILL_CONFLICT_TEXT = "Дані змінилися, поки ви працювали.";

/** The step after a conflict at the till: the basket is kept, a way is
 * pressed again (audit after stage 2, sale P2-5). */
const PRESS_AGAIN_TEXT = "Натисніть спосіб оплати ще раз.";

/** A request the till could not have sent otherwise: what to check. */
const TILL_INVALID_TEXT = "Перевірте товар, кількість і ціну.";

/** What the basket's fate is, said after every refusal. */
const BASKET_KEPT_TEXT = "Кошик збережено — нічого не продано.";

/**
 * A sale refused as it was pressed, said whole: why, its fate, and — for a
 * conflict that names nothing — the one step; a refusal naming nothing at
 * all, its fate and what to check (owner, 2026-11-11, В-П1 (б); audit after
 * stage 2, sale P2-5). Never «спробуйте ще раз» on a write. A kept sale's
 * words are its own (`@/cash/errors`).
 */
function pressedRefusalText(error: unknown): string {
  const said = refusalText(error);
  if (said === TILL_CONFLICT_TEXT)
    return `${said} ${BASKET_KEPT_TEXT} ${PRESS_AGAIN_TEXT}`;
  return (
    failedWrite(error, said, BASKET_KEPT_TEXT, TILL_INVALID_TEXT) ??
    `${said} ${BASKET_KEPT_TEXT}`
  );
}

export function refusalText(error: unknown): string {
  const details = (error as Partial<ApiError> | null)?.details ?? {};
  switch (details.reason) {
    case "SIZE_NOT_KNOWN_SHORT":
      return `Одиниць цієї моделі з невідомим розміром на складі менше, ніж треба уточнити (є ${String(details.available)} шт.). Зменшіть кількість або продайте як «розмір невідомий».`;
    case "SIZE_CLARIFIED":
      return "Облік змінився, поки ви відповідали. Натисніть «Готівка», «Картка» або «Переказ» ще раз, щоб побачити, чого бракує тепер.";
    case "SIZE_NOT_KNOWN_AMBIGUOUS":
      return "Ця модель записана на складі під кількома невідомими розмірами, тож уточнити розмір не можна. Зверніться до менеджера.";
    case "NOTHING_TO_SELL":
      return "У кошику не лишилося нічого, що є на полиці.";
    case "PAID_IN_FULL":
      return paidInFullText(details.total);
    case "CUSTOMER_NAME":
      return "Вкажіть ім’я покупця, який платить частинами.";
    case "CUSTOMER_PHONE":
      return "Телефон покупця має містити від 10 до 15 цифр.";
    case "NOTHING_PAID":
      return "Покупець має сплатити зараз більше нуля.";
    case "RESERVED":
      return "Частина цих одиниць у резерві замовлення, тому під час продажу облік не виправити. Зменшіть кількість або продайте інший товар.";
    // A sale typed from paper, refused for its mark (ADR-0013 §5.3).
    case "OUTAGE_SHELF_REPORT":
      return "Продаж з паперу не виправляє залишок. Попросіть менеджера спершу виправити залишок, потім внесіть продаж ще раз.";
    case "OUTAGE_SELLER_UNKNOWN":
      return "Цієї людини немає серед продавців магазину. Оберіть іншу або залиште «не вказано».";
    case "OUTAGE_TIME_FUTURE":
      return "Цей час ще не настав. Перевірте час і день з паперу.";
    case "OUTAGE_TIME_TOO_OLD":
      return typeof details.days === "number" && details.days > 1
        ? tooOldText(true)
        : "Час з паперу можна вказати лише за сьогодні або вчора. Для давнішого продажу залиште час порожнім.";
    default: {
      // The till's own words where any screen would speak of an order:
      // the seller sells (sale-slice TZ, P2-4).
      const text = errorText(error);
      if (text === CONFLICT_TEXT) return TILL_CONFLICT_TEXT;
      if (text === INVALID_TEXT) return TILL_INVALID_TEXT;
      return text;
    }
  }
}

function Failure({
  error,
  retry,
}: {
  error: unknown;
  retry: () => void;
}): JSX.Element {
  // What could not be read: a warning's plate (stage 2, orders task list,
  // P0-2).
  return <Unread error={error} retry={retry} />;
}
