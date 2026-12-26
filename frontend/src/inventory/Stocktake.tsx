import { useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import type { JSX, ReactNode, RefObject } from "react";
import {
  useInfiniteQuery,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import type {
  InfiniteData,
  UseInfiniteQueryResult,
} from "@tanstack/react-query";
import {
  api,
  ApiError,
  denied,
  errorText,
  inOwnWords,
  isConflict,
  recordedNothing,
  refusalStep,
  refusedWrite,
} from "@/shared/api";
import { ListMore } from "@/shared/ListMore";
import { Back } from "@/shared/Back";
import { Eyelet, RecordedMark } from "@/shared/Eyelet";
import { Icon } from "@/shared/Icon";
import { Keypad } from "@/shared/Keypad";
import { ModeSwitch } from "@/shared/ModeSwitch";
import { CARRIED_TAP, usePanelRoom } from "@/shared/panel";
import { Placeholder } from "@/shared/Placeholder";
import { ResultScreen } from "@/shared/ResultScreen";
import { Empty } from "@/shared/Empty";
import { ScreenHeader } from "@/shared/ScreenHeader";
import { Sheet } from "@/shared/Sheet";
import { Stub } from "@/shared/Stub";
import {
  buzz,
  buzzRefusal,
  useAskBeforeClosing,
  useLockPortrait,
  useMainButton,
} from "@/shared/telegram";
import { Toast } from "@/shared/Toast";
import { Unread } from "@/shared/Unread";
import { useNextPageFailed } from "@/shared/nextPage";
import { visible } from "@/shared/visible";
import { keptUnconfirmed, lostRightText, twiceOf } from "@/cash/errors";
import { shortDay, shortTime } from "@/credits/format";
import type { Location, Store } from "@/orders/types";
import { FoundGoods } from "./FoundGoods";
import { submitCount, useCountCommand } from "./stocktakeCommands";
import type {
  CountResult,
  LastCount,
  StocktakePosition,
  StocktakeRecord,
  StocktakeSums,
} from "./stocktakeTypes";
import type { ReceivableVariant, SizeOption } from "./receiptTypes";

/**
 * A stocktake of a whole warehouse (owner decisions, 2026-10-10; ADR-0022).
 *
 * - The warehouse keeps selling while it is counted: each position is sent
 *   with the balance it was counted against, and one a sale moved meanwhile
 *   is refused (`STOCK_CHANGED`) and counted again, alone.
 * - Positions nobody counts stay as they are; the end says how many.
 * - Whoever may correct the warehouse's stock counts (`inventory:adjust`),
 *   and each count applies at once.
 * - It is one record with its sums, and the bot tells the network's owner.
 *
 * Drawn in the tag's system in stage 2 (goods task list, P0-2, P0-3): the
 * open one a tag, its start and its end a sheet, the history a thread, the
 * positions a tag a model whose cells open the count's sheet.
 */

const pageSize = 50;

/** The entry's history: the last three, and «+ ще N» for the rest (spec
 * §6.21; goods task list, P0-2). */
const HISTORY = 3;

/** A result's differences: five, and «+ ще N» for the rest (P0-2). */
const FOLDED = 5;

type Page = { items: StocktakePosition[]; has_more: boolean };

/** The warehouse's stocktakes a page: the open one first, then the latest. */
const recordsAPage = 20;

interface RecordPage {
  items: StocktakeRecord[];
  has_more: boolean;
}

function signed(delta: number): string {
  return delta > 0 ? `+${String(delta)}` : `−${String(Math.abs(delta))}`;
}

/** «1 позиція», «2 позиції», «5 позицій». */
function positionsOf(count: number): string {
  const tens = count % 100;
  const ones = count % 10;
  const word =
    tens >= 11 && tens <= 14
      ? "позицій"
      : ones === 1
        ? "позиція"
        : ones >= 2 && ones <= 4
          ? "позиції"
          : "позицій";
  return `${String(count)} ${word}`;
}

function sameDay(iso: string, now: Date): boolean {
  return new Date(iso).toDateString() === now.toDateString();
}

/** «10:20» today, «06.11, 10:20» another day. */
function when(iso: string, now = new Date()): string {
  return sameDay(iso, now)
    ? shortTime(iso)
    : `${shortDay(iso, now)}, ${shortTime(iso)}`;
}

/** «о 10:20» today, «06.11 о 10:20» another day. */
function since(iso: string, now = new Date()): string {
  return sameDay(iso, now)
    ? `о ${shortTime(iso)}`
    : `${shortDay(iso, now)} о ${shortTime(iso)}`;
}

/** «нестача 2 шт. · надлишок 1 шт.», or «розбіжностей немає». */
function differencesOf(sums: StocktakeSums): string {
  const parts = [
    ...(sums.shortage_units > 0
      ? [`нестача ${String(sums.shortage_units)} шт.`]
      : []),
    ...(sums.surplus_units > 0
      ? [`надлишок ${String(sums.surplus_units)} шт.`]
      : []),
  ];
  return parts.length > 0 ? parts.join(" · ") : "розбіжностей немає";
}

function capital(text: string): string {
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/** A finished one in the history: «Нестача 2 шт. · надлишок 1 шт. · не
 * перевірено 140». */
function historyText(sums: StocktakeSums): string {
  return capital(
    [
      differencesOf(sums),
      ...(sums.unchecked_positions > 0
        ? [`не перевірено ${String(sums.unchecked_positions)}`]
        : []),
    ].join(" · "),
  );
}

function differs(sums: StocktakeSums): boolean {
  return sums.shortage_units + sums.surplus_units > 0;
}

/**
 * Why a count was refused. `after` says nothing was recorded; a kept count
 * refused on resend says it first instead («Підрахунок не записано.»).
 */
export function countRefusalText(
  error: ApiError,
  after = " Нічого не записано.",
): string {
  const { details } = error;
  // Goods found that the list did not show, counted against nothing.
  if (
    error.code === "STOCK_CHANGED" &&
    typeof details.actual === "number" &&
    details.expected === 0
  )
    return `Цей товар уже є в обліку цього складу: ${String(details.actual)} шт. Перерахуйте його й введіть кількість ще раз.${after}`;
  if (error.code === "STOCK_CHANGED" && typeof details.actual === "number")
    return `Поки ви рахували, облік змінився: було ${String(details.expected)}, тепер ${String(details.actual)}. Перерахуйте цей товар і введіть кількість ще раз.${after}`;
  if (error.code === "STOCKTAKE_FINISHED")
    return `Цю інвентаризацію вже завершили. Щоб рахувати далі, почніть нову.${after}`;
  if (details.reason === "RESERVED" && typeof details.reserved === "number")
    return `На цей товар є резерв замовлення (${String(details.reserved)} шт.). Якщо кількість не збігається, виправити облік можна після видачі або скасування замовлення.${after}`;
  if (error.status === 422 && typeof details.size_id === "string")
    return `Облік товару з невідомим розміром можна лише зменшити.${after}`;
  // A kept count refused on resend keeps its words (owner, В-П1 (б): the
  // kept operations' words stay); one refused as it is pressed says what to
  // check, or the step — never «спробуйте ще раз».
  return `${
    after === ""
      ? inOwnWords(
          errorText(error),
          "Перевірте кількість та спробуйте ще раз.",
          "Облік змінився — перерахуйте товар і спробуйте ще раз.",
        )
      : refusalStep(
          error,
          "Перевірте кількість.",
          "Облік змінився — перерахуйте товар і введіть кількість ще раз.",
        )
  }${after}`;
}

/** What App says of a kept count once it is settled as refused. */
export function countErrorText(error: unknown, misses = 0): string {
  // Its person may no longer count (owner decision, 2026-10-18).
  const right = lostRightText(error, {
    "inventory:adjust": "проводити інвентаризацію",
  });
  if (right !== null)
    return recordedNothing(error)
      ? `Підрахунок не записано: ${right}`
      : `Підрахунок ще не підтверджено: ${right}`;
  if (!recordedNothing(error) || !(error instanceof ApiError))
    return (
      keptUnconfirmed(error, "Підрахунок", twiceOf("він"), misses) ??
      errorText(error)
    );
  return `Підрахунок не записано. ${countRefusalText(error, "")}`;
}

/** One position as the count's sheet takes it. */
interface Target {
  key: string;
  product_variant_id: string;
  size_id: string;
  name: string;
  size: string;
  sizeIsUnknown: boolean;
  /** The balance the count is made against. */
  quantity: number;
  /** What orders hold of it. */
  reserved: number;
}

function keyOf(item: { product_variant_id: string; size_id: string }): string {
  return `${item.product_variant_id}:${item.size_id}`;
}

function targetOf(position: StocktakePosition): Target {
  return {
    key: keyOf(position),
    product_variant_id: position.product_variant_id,
    size_id: position.size_id,
    name: position.display_name,
    size: position.size_label,
    sizeIsUnknown: position.size_is_unknown,
    quantity: position.quantity,
    reserved: position.reserved_quantity,
  };
}

function sizeWord(target: Target): string {
  return target.sizeIsUnknown ? "розмір невідомий" : visible(target.size);
}

/** «облік 5 → 3 (−2)», or «збігається з обліком (5)». */
function resultWords(result: CountResult): string {
  return result.quantity_delta === 0
    ? `збігається з обліком (${String(result.counted_quantity)})`
    : `облік ${String(result.quantity_before)} → ${String(result.counted_quantity)} (${signed(result.quantity_delta)})`;
}

/** A position counted, in «Пораховані»: «3 → 1 (−2)» — from what it was
 * before the stocktake changed it — or «3, збігається». */
function countedWords(count: LastCount): string {
  return count.net_delta === 0
    ? `${String(count.counted_quantity)}, збігається`
    : `${String(count.counted_quantity - count.net_delta)} → ${String(count.counted_quantity)} (${signed(count.net_delta)})`;
}

/** A list's pages, each position once: a page read after another moved
 * may show one again. */
function itemsOf(data: InfiniteData<Page> | undefined): StocktakePosition[] {
  const seen = new Set<string>();
  const items: StocktakePosition[] = [];
  for (const page of data?.pages ?? [])
    for (const item of page.items) {
      const key = keyOf(item);
      if (seen.has(key)) continue;
      seen.add(key);
      items.push(item);
    }
  return items;
}

/** A stocktake's positions, fifty at a time, each next page read under
 * those read; read again whole, from the top, as positions leave. */
function usePositions(
  store: Store,
  token: string,
  scopeKey: string,
  stocktakeId: string,
  state: "uncounted" | "counted" | "differences",
  enabled = true,
): UseInfiniteQueryResult<InfiniteData<Page>> {
  return useInfiniteQuery({
    queryKey:
      state === "differences"
        ? ["stocktake-differences", scopeKey, stocktakeId]
        : ["stocktake-positions", scopeKey, stocktakeId, state],
    queryFn: ({ pageParam }) =>
      api<Page>(
        `/stocktakes/${stocktakeId}/positions?store_id=${store.id}&state=${state}&limit=${String(pageSize)}&offset=${String(pageParam)}`,
        token,
      ),
    initialPageParam: 0,
    getNextPageParam: (last, _all, lastParam) =>
      last.has_more ? lastParam + last.items.length : undefined,
    retry: false,
    enabled,
  });
}

/** A model's tag of positions not counted: its sizes in the order of the
 * organization's sizes where it is read, else as the server gave them. */
interface Card {
  variantId: string;
  name: string;
  cells: Target[];
}

/** The server's positions, a model's next to each other, glued into one
 * tag a model (В-Г5 (а): no change on the server). */
function cardsOf(
  items: StocktakePosition[],
  order: SizeOption[] | undefined,
): Card[] {
  const byModel = new Map<string, Card>();
  for (const item of items) {
    const card = byModel.get(item.product_variant_id) ?? {
      variantId: item.product_variant_id,
      name: item.display_name,
      cells: [],
    };
    card.cells.push(targetOf(item));
    byModel.set(item.product_variant_id, card);
  }
  if (order) {
    const rank = new Map(order.map((size, at) => [size.size_id, at]));
    for (const card of byModel.values())
      card.cells.sort(
        (a, b) =>
          (rank.get(a.size_id) ?? Infinity) - (rank.get(b.size_id) ?? Infinity),
      );
  }
  return [...byModel.values()];
}

/** The warehouse's stocktakes (goods task list, P0-2): the open one a tag
 * with «Продовжити»; none open, Telegram's MainButton «Почати
 * інвентаризацію» and its sheet; under them the finished ones as a thread. */
export function Stocktakes({
  store,
  token,
  scopeKey,
  blocked,
  location,
  onCount,
  children,
}: {
  store: Store;
  token: string;
  scopeKey: string;
  blocked: boolean;
  location: Location;
  onCount: (record: StocktakeRecord) => void;
  /** What stands under them, drawn once they are read: before, it jumped as
   * they came (2026-12-23). */
  children?: ReactNode;
}): JSX.Element {
  const [asking, setAsking] = useState(false);
  // Page by page, twenty at a time: the twenty newest were all it read, the
  // older ones out of reach (2026-12-22).
  const list = useInfiniteQuery({
    queryKey: ["stocktakes", scopeKey, store.id, location.id],
    queryFn: ({ pageParam }) =>
      api<RecordPage>(
        `/stocktakes?store_id=${store.id}&location_id=${location.id}&limit=${String(recordsAPage)}&offset=${String(pageParam)}`,
        token,
      ),
    initialPageParam: 0,
    getNextPageParam: (last, _all, lastParam) =>
      last.has_more ? lastParam + last.items.length : undefined,
    retry: false,
  });
  // One begun between two pages moves the older ones down by one: each
  // shown once.
  const records = [
    ...new Map(
      (list.data?.pages ?? [])
        .flatMap((page) => page.items)
        .map((item) => [item.id, item]),
    ).values(),
  ];
  const open = records.find((item) => item.finished_at === null);
  const finished = records.filter((item) => item.finished_at !== null);
  // An older page refused leaves what is read in sight, its retry at the
  // thread's foot — but its right gone, nothing read before stays.
  const nextFailed = useNextPageFailed(list) && !denied(list.error);
  const unread = list.isError && !nextFailed;
  // None open: the screen's one action, Telegram's — set on entry, gone as
  // the person leaves or one is open (spec §6.4).
  const startable = !list.isPending && !unread && open === undefined;
  const ask = (): void => {
    if (!blocked) setAsking(true);
  };
  const main = useMainButton("Почати інвентаризацію", ask, {
    shown: startable,
    active: !blocked,
  });
  const dock = useRef<HTMLDivElement>(null);
  usePanelRoom(dock, startable && !main);
  const opener = useRef<HTMLButtonElement>(null);

  return (
    <>
      {/* Its heading is the screen's own title, «Інвентаризація» (sections
          task list, P1-5). */}
      <section aria-label="Інвентаризація складу" className="stocktakes">
        {list.isPending ? (
          // «Попередні»'s thread in grey (goods task list after stage 2,
          // P2-2): what a warehouse's stocktakes most often are.
          <Placeholder
            said="Завантажуємо інвентаризації…"
            thread={{ label: "Попередні", rows: 3 }}
          />
        ) : unread ? (
          <Unread
            error={list.error}
            retry={() => {
              void list.refetch();
            }}
          />
        ) : (
          <>
            {open && (
              <OpenTag
                record={open}
                blocked={blocked}
                verb={opener}
                onCount={() => {
                  onCount(open);
                }}
              />
            )}
            <History
              store={store}
              token={token}
              scopeKey={scopeKey}
              finished={finished}
              older={{
                error: nextFailed ? list.error : null,
                more: list.hasNextPage,
                reading: list.isFetchingNextPage,
                held: list.isFetching,
                read: () => {
                  void list.fetchNextPage();
                },
              }}
            />
          </>
        )}
        {startable && !main && (
          // Outside Telegram, its MainButton as the dock's one button.
          <div className="pay-panel order-dock" ref={dock}>
            <button
              ref={opener}
              type="button"
              className="main-mimic"
              aria-haspopup="dialog"
              disabled={blocked}
              onClick={ask}
            >
              Почати інвентаризацію
            </button>
          </div>
        )}
        {asking && (
          <StartSheet
            store={store}
            token={token}
            location={location}
            held={blocked}
            fallback={opener}
            started={(record) => {
              setAsking(false);
              void list.refetch();
              onCount(record);
            }}
            conflict={() => {
              void list.refetch();
            }}
            close={() => {
              setAsking(false);
            }}
          />
        )}
      </section>
      {!list.isPending && children}
    </>
  );
}

/** The open stocktake (spec §6.9): its eyelet live, since when and who
 * began it, what is counted so far, and «Продовжити». */
function OpenTag({
  record,
  blocked,
  verb,
  onCount,
}: {
  record: StocktakeRecord;
  blocked: boolean;
  /** Where the start's sheet sends the cursor back when a start refused as
   * one is open shows this tag in place of «Почати інвентаризацію»
   * (review, 2026-11-07). */
  verb: RefObject<HTMLButtonElement | null>;
  onCount: () => void;
}): JSX.Element {
  const title = useId();
  return (
    <article
      className="today-tag tag-row tag-outline tone-live stocktake-open"
      aria-labelledby={title}
    >
      <div className="today-tag-body">
        <span className="today-tag-eyelet" aria-hidden="true" />
        <h2 id={title} className="t-row today-tag-title">
          <Icon name="stocktake" size={16} />
          <span>
            Триває з {when(record.started_at)} · {visible(record.started_by)}
          </span>
        </h2>
        <p className="t-meta today-tag-meta">
          Пораховано {record.sums.counted_positions} ·{" "}
          {differencesOf(record.sums)}
        </p>
        <button
          ref={verb}
          type="button"
          className="tag-verb"
          disabled={blocked}
          onClick={() => {
            // A tag's verb, felt (spec §6.9).
            buzz("light");
            onCount();
          }}
        >
          Продовжити
        </button>
      </div>
    </article>
  );
}

/**
 * «Почати інвентаризацію складу «…»?» (P0-2): what it means, as it was
 * said, and Telegram's MainButton «Почати» — outside Telegram, the sheet's
 * own. A press sooner than `CARRIED_TAP` after it opened was meant for
 * «Почати інвентаризацію», which stood where «Почати» stands: let go.
 * Started, it buzzes and the count opens at once.
 */
function StartSheet({
  store,
  token,
  location,
  held,
  fallback,
  started,
  conflict,
  close,
}: {
  store: Store;
  token: string;
  location: Location;
  held: boolean;
  fallback: RefObject<HTMLElement | null>;
  started: (record: StocktakeRecord) => void;
  conflict: () => void;
  close: () => void;
}): JSX.Element {
  const [openedAt] = useState(() => performance.now());
  const [starting, setStarting] = useState(false);
  const [failure, setFailure] = useState<unknown>(null);
  const live = useRef(true);
  useEffect(() => {
    live.current = true;
    return () => {
      live.current = false;
    };
  }, []);
  async function start(): Promise<void> {
    if (held || starting || performance.now() - openedAt < CARRIED_TAP) return;
    setStarting(true);
    setFailure(null);
    try {
      const record = await api<StocktakeRecord>("/stocktakes", token, {
        store_id: store.id,
        location_id: location.id,
      });
      buzz("success");
      if (live.current) started(record);
    } catch (error) {
      // A refusal the server said, felt; no answer, nothing: it may have
      // been recorded (audit 2026-11-24, frame P2-1).
      buzzRefusal(error);
      if (isConflict(error)) conflict();
      if (live.current) setFailure(error);
    } finally {
      if (live.current) setStarting(false);
    }
  }
  const press = (): void => {
    void start();
  };
  const main = useMainButton("Почати", press, {
    progress: starting,
    active: !held,
  });
  return (
    <Sheet
      title={`Почати інвентаризацію складу «${visible(location.name)}»?`}
      close={() => {
        if (!starting) close();
      }}
      fallback={fallback}
      foot={
        <div className="count-foot">
          {!main && (
            <button
              type="button"
              className="sheet-done main-mimic"
              disabled={held}
              aria-disabled={starting || undefined}
              onClick={press}
            >
              {starting ? (
                <>
                  <Eyelet state="spin" size={20} />
                  <span className="visually-hidden">Почати</span>
                </>
              ) : (
                "Почати"
              )}
            </button>
          )}
          <button
            type="button"
            className="sheet-cancel"
            disabled={starting}
            onClick={close}
          >
            Скасувати
          </button>
        </div>
      }
    >
      <p>
        Склад продає далі. Кожну позицію звіряють з обліком, коли її записують:
        якщо її тим часом продали чи прийняли, система попросить перерахувати
        лише її. Те, що не порахують, лишиться як є. Кожна різниця одразу змінює
        облік.
      </p>
      {failure !== null && (
        <p role="alert">
          {refusedWrite(
            failure,
            "Інвентаризацію не почато.",
            "Перевірте склад.",
            "Інвентаризацію не почато: дані складу змінилися — перегляньте їх.",
          )}
        </p>
      )}
    </Sheet>
  );
}

/** The stocktakes older than those read, and their next page. */
interface Older {
  /** The next page's own refusal, kept until it is read. */
  error: unknown;
  more: boolean;
  /** The next page asked and not answered yet. */
  reading: boolean;
  /** The list being read, its next page or whole: no page now. */
  held: boolean;
  read: () => void;
}

/** «Попередні» (spec §6.21): the day on the left, a knot each, what it
 * found and who finished it; the last three, and «+ ще N» for the rest of
 * those read — «Показати ще» in its place while older ones are unread, N
 * then not being all of them; unfolded, «Показати ще» for the older ones. */
function History({
  store,
  token,
  scopeKey,
  finished,
  older,
}: {
  store: Store;
  token: string;
  scopeKey: string;
  finished: StocktakeRecord[];
  older: Older;
}): JSX.Element | null {
  const [all, setAll] = useState(false);
  const [shown, setShown] = useState<string | null>(null);
  // Unfolded, or an older page read: the cursor on the first row it brings
  // — the tapped «+ ще N» is gone (audit 2026-11-13, frame P2-3), and so is
  // «Показати ще» after the last page. That row stays focusable: made plain
  // again, it would lose the cursor.
  const [first, setFirst] = useState(HISTORY);
  const awaited = useRef(false);
  const firstRow = useRef<HTMLLIElement>(null);
  useEffect(() => {
    if (!awaited.current) return;
    if (firstRow.current) firstRow.current.focus();
    // Still on its way; none more and nothing new, it is let go.
    else if (older.more) return;
    awaited.current = false;
  });
  // Its page refused: no later read moves the cursor.
  useEffect(() => {
    if (older.error !== null) awaited.current = false;
  }, [older.error]);
  if (finished.length === 0) return null;
  const folded = !all && finished.length > HISTORY;
  const rows = folded ? finished.slice(0, HISTORY) : finished;
  const unfoldTo = (row: number): void => {
    setAll(true);
    setFirst(row);
    awaited.current = true;
  };
  const readOlder = (): void => {
    unfoldTo(finished.length);
    older.read();
  };
  return (
    <>
      <h2 className="t-label customer-history-title">Попередні</h2>
      <ul
        className="timeline stocktake-history"
        aria-label="Попередні інвентаризації"
      >
        {rows.map((record, row) => {
          const at = record.finished_at ?? record.started_at;
          return (
            <li
              className="timeline-row"
              key={record.id}
              ref={row === first ? firstRow : undefined}
              tabIndex={row === first ? -1 : undefined}
            >
              <span className="timeline-day">{shortDay(at)}</span>
              <span className="timeline-node knot" aria-hidden="true" />
              <div className="timeline-main">
                <span className="timeline-what">
                  {historyText(record.sums)}
                </span>
                <span className="timeline-meta">
                  {visible(record.finished_by ?? "")} · {shortTime(at)}
                </span>
                {differs(record.sums) &&
                  (shown === record.id ? (
                    <Differences
                      store={store}
                      token={token}
                      scopeKey={scopeKey}
                      stocktakeId={record.id}
                      total={
                        record.sums.shortage_positions +
                        record.sums.surplus_positions
                      }
                    />
                  ) : (
                    <button
                      type="button"
                      className="quiet stocktake-show"
                      onClick={() => {
                        setShown(record.id);
                      }}
                    >
                      Показати розбіжності
                    </button>
                  ))}
              </div>
            </li>
          );
        })}
      </ul>
      {folded ? (
        <button
          type="button"
          className="list-more"
          onClick={() => {
            unfoldTo(HISTORY);
          }}
        >
          {/* Its number only when it is all of them: with older ones still
              unread, «+ ще 17» said seventeen were left where there were
              more (design check, 2026-12-26). */}
          {older.more
            ? "Показати ще"
            : `+ ще ${String(finished.length - HISTORY)}`}
        </button>
      ) : older.error !== null ? (
        // Its page alone asked again, never «Показати ще» beside it.
        <Unread error={older.error} held={older.held} retry={readOlder} />
      ) : (
        older.more && (
          <ListMore
            reading={older.reading}
            held={older.held}
            more={readOlder}
          />
        )
      )}
    </>
  );
}

/** Where a finished stocktake found the shelf and the balance apart: five,
 * and «+ ще N» for the rest of `total`. */
function Differences({
  store,
  token,
  scopeKey,
  stocktakeId,
  total,
}: {
  store: Store;
  token: string;
  scopeKey: string;
  stocktakeId: string;
  total: number;
}): JSX.Element {
  const [folded, setFolded] = useState(true);
  // Unfolded: the cursor on the first difference that was folded.
  const unfolded = useRef<HTMLLIElement>(null);
  useEffect(() => {
    if (!folded) unfolded.current?.focus();
  }, [folded]);
  const pages = usePositions(
    store,
    token,
    scopeKey,
    stocktakeId,
    "differences",
  );
  // A next page that failed: its retry where «Показати ще» stood, the
  // differences read in sight (audit 2026-11-13, goods P1-1).
  const nextFailed = useNextPageFailed(pages);
  if (pages.isPending)
    // Its lines of differences in grey, as many as will be shown — five at
    // most, folded — in their own lines' height (goods task list after
    // stage 2, P2-2; review).
    return (
      <>
        <p role="status" className="visually-hidden">
          Завантажуємо розбіжності…
        </p>
        <ul className="stocktake-differences placeholder" aria-hidden="true">
          {Array.from(
            { length: Math.max(1, Math.min(total, FOLDED)) },
            (_, n) => (
              <li key={n}>
                <span className="skeleton-line">
                  <span>Пальто кокон графіт · M — −1 шт.</span>
                </span>
              </li>
            ),
          )}
        </ul>
      </>
    );
  // Never read, or its right gone: nothing read before stays in sight.
  if (pages.data === undefined || denied(pages.error))
    return (
      <Unread
        error={pages.error}
        retry={() => {
          void pages.refetch();
        }}
      />
    );
  const readAgainFailed = pages.error !== null && !nextFailed;
  const items = itemsOf(pages.data);
  const shown = folded ? items.slice(0, FOLDED) : items;
  return (
    <>
      {readAgainFailed && (
        <Unread
          error={pages.error}
          held={pages.isFetching}
          retry={() => {
            void pages.refetch();
          }}
        />
      )}
      <ul className="stocktake-differences" aria-label="Розбіжності">
        {shown.map((item, row) => (
          <li
            key={keyOf(item)}
            ref={row === FOLDED ? unfolded : undefined}
            tabIndex={row === FOLDED ? -1 : undefined}
          >
            {visible(item.display_name)} · {sizeWord(targetOf(item))} —{" "}
            {item.count ? signed(item.count.net_delta) : ""} шт.
            {item.count
              ? ` (пораховано ${String(item.count.counted_quantity)}, ${visible(item.count.counted_by)})`
              : ""}
          </li>
        ))}
      </ul>
      {folded && total > FOLDED ? (
        <button
          type="button"
          className="list-more"
          onClick={() => {
            setFolded(false);
          }}
        >
          + ще {total - FOLDED}
        </button>
      ) : nextFailed ? (
        // Its page alone asked again, never «Показати ще» beside it.
        <Unread
          error={pages.error}
          held={pages.isFetching}
          retry={() => {
            void pages.fetchNextPage();
          }}
        />
      ) : (
        pages.hasNextPage && (
          // Its next page under the same list, as «+ ще N» stood: one look,
          // the list's width (audit 2026-11-18, frame P2-4; review).
          <ListMore
            reading={pages.isFetchingNextPage}
            held={pages.isFetching || readAgainFailed}
            more={() => {
              void pages.fetchNextPage();
            }}
          />
        )
      )}
    </>
  );
}

/** What the count's sheet counts: a model's cells, from the one tapped. */
interface Counting {
  targets: readonly [Target, ...Target[]];
  at: number;
  /** Goods found that the list did not show: their form goes with it. */
  found: boolean;
  /** A new sheet each time it opens. */
  times: number;
}

/**
 * Counting, a task's screen of its own (goods task list, P0-3): the menu
 * steps aside and the phone is kept upright; «Інвентаризація · «…»» over
 * «Почато о 10:20 · Тетяна», «←» back to the entry and a quiet «Завершити»
 * — never Telegram's MainButton, so it does not draw a finish too soon.
 * «Не пораховані · Пораховані»: a tag a model, its cells opening the
 * count's sheet; the positions counted, newest first, each «Перерахувати».
 * Finished: the stub, its sums and differences, and «До інвентаризації».
 */
export function Stocktake({
  store,
  token,
  scopeKey,
  journalKey,
  blocked,
  location,
  record,
  onLeave,
  task,
}: {
  store: Store;
  token: string;
  scopeKey: string;
  journalKey: string;
  blocked: boolean;
  location: Location;
  record: StocktakeRecord;
  onLeave: () => void;
  /** The menu steps aside while it stands (spec §5). */
  task?: ((shown: boolean) => void) | undefined;
}): JSX.Element {
  const cache = useQueryClient();
  const [mode, setMode] = useState<"uncounted" | "counted">("uncounted");
  const [finding, setFinding] = useState(false);
  const [asked, setAsked] = useState(false);
  const [finishing, setFinishing] = useState(false);
  const [failure, setFailure] = useState<unknown>(null);
  const [done, setDone] = useState<StocktakeRecord | null>(null);
  const [counting, setCounting] = useState<Counting | null>(null);
  // What was recorded last: in the sheet while it counts on, a toast once
  // it has closed by itself (spec §6.23).
  const [told, setTold] = useState<string | null>(null);
  const [toast, setToast] = useState<{ text: string; times: number } | null>(
    null,
  );
  const canReceive = store.permissions.includes("inventory:receive");
  const current = useQuery({
    queryKey: ["stocktake", scopeKey, record.id],
    queryFn: () =>
      api<StocktakeRecord>(
        `/stocktakes/${record.id}?store_id=${store.id}`,
        token,
      ),
    retry: false,
  });
  const uncounted = usePositions(
    store,
    token,
    scopeKey,
    record.id,
    "uncounted",
    mode === "uncounted" && done === null,
  );
  const counted = usePositions(
    store,
    token,
    scopeKey,
    record.id,
    "counted",
    mode === "counted" && done === null,
  );
  // A next page that failed: each list's own, its retry at the foot where
  // «Показати ще» stood, the positions read in sight (audit 2026-11-13,
  // goods P1-1).
  const uncountedNext = useNextPageFailed(uncounted);
  const countedNext = useNextPageFailed(counted);
  // «Показати ще» or a page's retry pressed: the cursor goes to the first
  // position it brings, its cell or its «Перерахувати».
  const [focusFrom, setFocusFrom] = useState<number | null>(null);
  const shelf = useRef<HTMLDivElement>(null);
  // Asked in the other list, or its page refused: forgotten, so no later
  // read moves the cursor (review, 2026-11-13).
  useEffect(() => {
    setFocusFrom(null);
  }, [mode]);
  useEffect(() => {
    if (uncounted.error !== null || counted.error !== null) setFocusFrom(null);
  }, [uncounted.error, counted.error]);
  useEffect(() => {
    if (focusFrom === null) return;
    const read = itemsOf((mode === "uncounted" ? uncounted : counted).data);
    const first = read[focusFrom];
    if (!first) return;
    const to = shelf.current?.querySelector<HTMLElement>(
      `[data-position="${CSS.escape(keyOf(first))}"]`,
    );
    if (to) {
      to.focus();
      setFocusFrom(null);
    }
  });
  // The organization's order of sizes is receiving's to read; without it,
  // as the server gave them (P0-3).
  const sizes = useQuery({
    queryKey: ["receive-sizes", scopeKey, store.id],
    queryFn: () =>
      api<SizeOption[]>(`/catalog/sizes?store_id=${store.id}`, token),
    enabled: canReceive,
    retry: false,
  });
  const shown = done ?? current.data ?? record;
  const heading = useRef<HTMLHeadingElement>(null);
  const result = useRef<HTMLHeadingElement>(null);
  const finder = useRef<HTMLButtonElement>(null);
  // The sheet gone by itself after a model's last cell: the model's tag goes
  // as the list is read again, and with it the cell the cursor went back
  // to — or the cursor went to the title, the cell tapped gone with its
  // own count. Then the cursor goes to the next model's first cell, or
  // stays on the title, none left (review, 2026-11-07).
  const refocus = useRef<{ gone: string; next: string | null } | null>(null);
  useEffect(() => {
    const wanted = refocus.current;
    if (wanted === null || counting !== null) return;
    if (document.querySelector(`[data-model="${wanted.gone}"]`)) return;
    refocus.current = null;
    const at = document.activeElement;
    if (
      at !== null &&
      at !== document.body &&
      at !== heading.current &&
      at.isConnected
    )
      return;
    const next =
      wanted.next === null
        ? null
        : document.querySelector<HTMLElement>(
            `[data-model="${wanted.next}"] .count-cell`,
          );
    if (next) next.focus();
    else heading.current?.focus({ preventScroll: true });
  });
  // The menu steps aside while the count stands, and is back before its
  // result is painted: «До інвентаризації» on the menu from the first frame
  // (audit 2026-11-18, goods P2-2; as a payment's on «Борги»).
  const aside = done === null;
  useLayoutEffect(() => {
    task?.(aside);
  }, [task, aside]);
  useLayoutEffect(
    () => () => {
      task?.(false);
    },
    [task],
  );
  useLockPortrait(done === null);
  // Opened from the entry: the count begins at its top, and a reader at its
  // title — the tag or the button that opened it is gone.
  useEffect(() => {
    window.scrollTo(0, 0);
    heading.current?.focus();
  }, []);
  useEffect(() => {
    if (!done) return;
    window.scrollTo(0, 0);
    result.current?.focus();
  }, [done]);
  // «Знайшли товар…» left by «←» or Telegram's «Назад»: the cursor where
  // it was pressed (goods task list after stage 2, P1-2).
  const wasFinding = useRef(false);
  useEffect(() => {
    // The right gone meanwhile, no «Знайшли товар…» to go back to: the
    // count's title (audit 2026-11-20, goods P2-4, Д1).
    if (wasFinding.current && !finding)
      (finder.current ?? heading.current)?.focus();
    wasFinding.current = finding;
  }, [finding]);
  // It stands while its goods may be found: the right to receive gone, it
  // goes with it — never back by itself — as on the entry (audit
  // 2026-11-20, goods P2-4 (а), Д1).
  useEffect(() => {
    if (finding && !canReceive) setFinding(false);
  }, [finding, canReceive]);
  // Finished: the stub's one way on, Telegram's. It stands where «Так,
  // завершити» was pressed: the press's second tap, landing on it, is let
  // go (review, 2026-11-07) — by every result's guard now (`ResultScreen`,
  // `carried`; audit 2026-11-20, frame P1-1).
  const leave = useMainButton("До інвентаризації", onLeave, {
    shown: done !== null,
  });

  function reread(): void {
    void current.refetch();
    void cache.invalidateQueries({
      queryKey: ["stocktake-positions", scopeKey, record.id],
    });
  }

  async function finish(): Promise<void> {
    setFinishing(true);
    setFailure(null);
    try {
      const finished = await api<StocktakeRecord>(
        `/stocktakes/${record.id}/finish`,
        token,
        { store_id: store.id },
      );
      // The warehouse's list shows it finished at once, never «Продовжити».
      cache.setQueryData<InfiniteData<RecordPage>>(
        ["stocktakes", scopeKey, store.id, location.id],
        (old) =>
          old && {
            ...old,
            pages: old.pages.map((page) => ({
              ...page,
              items: page.items.map((item) =>
                item.id === finished.id ? finished : item,
              ),
            })),
          },
      );
      void cache.invalidateQueries({ queryKey: ["stocktakes"] });
      // The differences applied: the stock read again however the result is
      // left — «До інвентаризації», or the menu, back under it (audit
      // 2026-11-18, goods P2-2; review).
      void cache.invalidateQueries({ queryKey: ["inventory-stock"] });
      buzz("success");
      setAsked(false);
      setDone(finished);
    } catch (error) {
      buzzRefusal(error);
      if (isConflict(error)) void current.refetch();
      setFailure(error);
    } finally {
      setFinishing(false);
    }
  }

  function count(targets: Target[], at: number, found = false): void {
    const [first, ...rest] = targets;
    if (!first) return;
    setTold(null);
    // A toast of the last sheet is gone with the next: never back after it
    // (review, 2026-11-07).
    setToast(null);
    setCounting((was) => ({
      targets: [first, ...rest],
      at,
      found,
      times: (was?.times ?? 0) + 1,
    }));
  }

  if (done) {
    return (
      // A result's screen, as «Прийшло … шт.»'s (spec §5 «Док дій», §6.5;
      // audit 2026-11-18, goods P2-2): outside Telegram «До інвентаризації»
      // in its dock at the menu's top; another operation's stub over it,
      // never under its title.
      <ResultScreen
        as="div"
        dock={
          !leave && (
            // Outside Telegram, its MainButton as the dock's one button.
            <button type="button" className="main-mimic" onClick={onLeave}>
              До інвентаризації
            </button>
          )
        }
      >
        <ScreenHeader
          ref={result}
          focusable
          className="result-title t-sheet"
          title={
            <>
              <RecordedMark />
              Інвентаризацію завершено
            </>
          }
          context={`Склад «${visible(location.name)}» · ${visible(done.finished_by ?? "")}`}
        />
        <section
          className="stocktake-done"
          aria-label="Інвентаризацію завершено"
        >
          <Stub state="settled">
            <p className="stub-line">
              <strong>Пораховано позицій: {done.sums.counted_positions}</strong>
            </p>
            {done.sums.shortage_units > 0 && (
              <p className="stub-line">
                Нестача {done.sums.shortage_units} шт. ·{" "}
                {positionsOf(done.sums.shortage_positions)}
              </p>
            )}
            {done.sums.surplus_units > 0 && (
              <p className="stub-line">
                Надлишок {done.sums.surplus_units} шт. ·{" "}
                {positionsOf(done.sums.surplus_positions)}
              </p>
            )}
            {!differs(done.sums) && (
              <p className="stub-line">Розбіжностей немає</p>
            )}
            {done.sums.unchecked_positions > 0 && (
              <p className="t-meta">
                Не перевірено позицій: {done.sums.unchecked_positions} — їхні
                залишки не змінювались.
              </p>
            )}
            {differs(done.sums) && (
              <Differences
                store={store}
                token={token}
                scopeKey={scopeKey}
                stocktakeId={done.id}
                total={
                  done.sums.shortage_positions + done.sums.surplus_positions
                }
              />
            )}
          </Stub>
        </section>
      </ResultScreen>
    );
  }

  const list = mode === "uncounted" ? uncounted : counted;
  const items = itemsOf(list.data);
  const nextFailed = mode === "uncounted" ? uncountedNext : countedNext;
  // Never read: the plate in the positions' place; read again and refused,
  // over those read; a next page, where «Показати ще» stood.
  // Its right gone, nothing read before stays in sight.
  const neverRead =
    list.error !== null && (list.data === undefined || denied(list.error));
  const readAgainFailed = list.error !== null && !neverRead && !nextFailed;
  // A position the sheet counts, as read now: a balance read again is the
  // one counted against (review, 2026-10-10).
  const known = new Map(items.map((item) => [keyOf(item), item]));
  const fresh = (target: Target): Target => {
    const item = known.get(target.key);
    return item ? targetOf(item) : target;
  };
  const targets: readonly [Target, ...Target[]] | null = counting
    ? [fresh(counting.targets[0]), ...counting.targets.slice(1).map(fresh)]
    : null;
  const cards =
    mode === "uncounted"
      ? cardsOf(items, canReceive ? sizes.data : undefined)
      : [];
  const waiting =
    list.isPending || (mode === "uncounted" && canReceive && sizes.isPending);

  // A size found, as the list read it: «в обліку 0» where it holds none.
  const foundTarget = (variant: ReceivableVariant, size: SizeOption): Target =>
    fresh({
      key: `${variant.product_variant_id}:${size.size_id}`,
      product_variant_id: variant.product_variant_id,
      size_id: size.size_id,
      name: variant.display_name,
      size: size.code,
      sizeIsUnknown: false,
      quantity: 0,
      reserved: 0,
    });

  return (
    <>
      {finding && canReceive ? (
        // Goods the list does not show, on their own screen; a size tapped,
        // the count's sheet over it (P1-2).
        <FoundGoods
          store={store}
          token={token}
          scopeKey={scopeKey}
          blocked={blocked}
          back={{
            go: () => {
              setFinding(false);
            },
            label: `Назад до інвентаризації складу «${visible(location.name)}»`,
          }}
          ledger={foundTarget}
          pick={(variant, size) => {
            count([foundTarget(variant, size)], 0, true);
          }}
        />
      ) : (
        <>
          <ScreenHeader
            ref={heading}
            focusable
            wraps
            title={`Інвентаризація · «${visible(location.name)}»`}
            context={`Почато ${since(shown.started_at)} · ${visible(shown.started_by)}`}
            back={
              <Back go={onLeave} label="Назад до інвентаризації">
                <span aria-hidden="true">← </span>Інвентаризація
              </Back>
            }
            aside={
              <button
                type="button"
                className="quiet"
                aria-haspopup="dialog"
                disabled={blocked}
                onClick={() => {
                  void current.refetch();
                  setFailure(null);
                  setAsked(true);
                }}
              >
                Завершити
              </button>
            }
          />
          <section className="stocktake" aria-label="Інвентаризація">
            <ModeSwitch
              label="Які позиції"
              kind="pressed"
              className="stocktake-modes"
              modes={[
                {
                  mode: "uncounted",
                  label: `Не пораховані ${String(shown.sums.unchecked_positions)}`,
                },
                {
                  mode: "counted",
                  label: `Пораховані ${String(shown.sums.counted_positions)}`,
                },
              ]}
              current={mode}
              choose={setMode}
              disabled={false}
            />
            {waiting ? (
              <Placeholder
                said="Завантажуємо позиції…"
                {...(mode === "uncounted"
                  ? { tags: 2 }
                  : // «Пораховані»'s rows on their white block (audit
                    // 2026-11-15, goods P2-2; review).
                    {
                      rows: 3,
                      day: false,
                      block: true,
                      rowShape: {
                        list: "counted-rows",
                        row: "sale-row counted-row",
                      },
                    })}
              />
            ) : neverRead ? (
              <Unread error={list.error} retry={reread} />
            ) : items.length === 0 && !readAgainFailed ? (
              // Nothing: the blank tag and its one line (goods task list after
              // stage 2, P2-2).
              <Empty
                className="stocktake-empty"
                title={
                  mode === "uncounted"
                    ? "Усі позиції з залишком пораховано."
                    : "Ще нічого не пораховано."
                }
              />
            ) : (
              <div ref={shelf}>
                {readAgainFailed && (
                  <Unread
                    error={list.error}
                    held={list.isFetching}
                    retry={reread}
                  />
                )}
                {mode === "uncounted" ? (
                  <div className="tags">
                    {cards.map((card) => (
                      <CountCard
                        key={card.variantId}
                        card={card}
                        disabled={blocked}
                        pick={(at) => {
                          count(card.cells, at);
                        }}
                      />
                    ))}
                  </div>
                ) : (
                  // Rows 64 on a white block (spec §6.8; audit 2026-11-15,
                  // goods P2-2).
                  <ul
                    className="counted-rows list-block"
                    aria-label="Пораховані позиції"
                  >
                    {items.map(
                      (item) =>
                        item.count && (
                          <CountedRow
                            key={keyOf(item)}
                            position={item}
                            count={item.count}
                            disabled={blocked}
                            recount={() => {
                              count([targetOf(item)], 0);
                            }}
                          />
                        ),
                    )}
                  </ul>
                )}
              </div>
            )}
            {nextFailed && !waiting && !neverRead ? (
              // Its page alone asked again, never «Показати ще» beside it
              // reading the same page.
              <Unread
                error={list.error}
                held={list.isFetching}
                retry={() => {
                  setFocusFrom(items.length);
                  void list.fetchNextPage();
                }}
              />
            ) : (
              list.hasNextPage &&
              !waiting &&
              !neverRead && (
                // A next page asked while the list is read again from its
                // top would cancel that read and be read from where the old
                // pages ended, past a position that moved up (review,
                // 2026-11-07); refused, it waits under the plate.
                <ListMore
                  reading={list.isFetchingNextPage}
                  held={list.isFetching || readAgainFailed}
                  more={() => {
                    setFocusFrom(items.length);
                    void list.fetchNextPage();
                  }}
                />
              )
            )}
            {/* Only for whoever may receive: what it searches and the
                sizes it reads are receiving's, as on the entry (audit
                2026-11-20, goods P2-4 (а)). Once what stands over it is
                read: a tap on it was lost as that came (2026-12-23). */}
            {canReceive && !waiting && (
              <button
                ref={finder}
                type="button"
                className="quiet"
                disabled={blocked}
                onClick={() => {
                  setFinding(true);
                }}
              >
                Знайшли товар, якого немає в списку
              </button>
            )}
          </section>
        </>
      )}
      {counting && targets && (
        <CountSheet
          key={counting.times}
          store={store}
          token={token}
          journalKey={journalKey}
          blocked={blocked}
          stocktakeId={record.id}
          place={location.name}
          targets={targets}
          start={counting.at}
          told={told}
          // Goods found: their form goes with the sheet, and the cursor to
          // «Знайшли товар…» in its place, never the title far above.
          fallback={counting.found && canReceive ? finder : heading}
          left={(key) => mode !== "uncounted" || known.has(key)}
          counted={(answer, target, last) => {
            const said = `Записано: ${visible(target.name)} · ${sizeWord(target)} — ${resultWords(answer)}`;
            reread();
            if (last && !counting.found && mode === "uncounted") {
              const at = cards.findIndex(
                (card) => card.variantId === target.product_variant_id,
              );
              const next = cards[at + 1] ?? cards[at - 1];
              refocus.current = {
                gone: target.product_variant_id,
                next: next?.variantId ?? null,
              };
            }
            if (last) {
              if (counting.found) setFinding(false);
              setCounting(null);
              setTold(null);
              setToast((was) => ({
                text: said,
                times: (was?.times ?? 0) + 1,
              }));
            } else setTold(said);
          }}
          refused={reread}
          unknown={() => {
            // The kept count is App's stub, over the screen: the sheet goes.
            setCounting(null);
            setTold(null);
          }}
          close={() => {
            setCounting(null);
            setTold(null);
          }}
        />
      )}
      {asked && (
        <FinishSheet
          location={location}
          sums={shown.sums}
          held={blocked}
          finishing={finishing}
          failure={failure}
          fallback={heading}
          finish={() => {
            void finish();
          }}
          close={() => {
            setAsked(false);
          }}
        />
      )}
      {toast && counting === null && (
        <Toast
          key={toast.times}
          text={toast.text}
          gone={() => {
            setToast(null);
          }}
        />
      )}
    </>
  );
}

/** A model's tag of positions not counted (spec §6.12): its name, and a
 * cell a size. */
function CountCard({
  card,
  disabled,
  pick,
}: {
  card: Card;
  disabled: boolean;
  pick: (at: number) => void;
}): JSX.Element {
  return (
    <div
      className="model-tag tag-row tag-outline"
      role="group"
      aria-label={visible(card.name)}
      data-model={card.variantId}
    >
      <div className="model-tag-in">
        <p className="model-head">
          <strong className="model-name">{visible(card.name)}</strong>
        </p>
        <div className="cells">
          {card.cells.map((cell, at) => (
            <CountCell
              key={cell.key}
              cell={cell}
              disabled={disabled}
              pick={() => {
                pick(at);
              }}
            />
          ))}
        </div>
        {card.cells.some((cell) => cell.sizeIsUnknown) && (
          <p className="cell-note" aria-hidden="true">
            ? — розмір невідомий
          </p>
        )}
      </div>
    </div>
  );
}

/**
 * A size to count (spec §6.13): its letter large — «?» where it is not
 * known — and under it what the ledger holds, «в обліку 3»; what orders
 * hold is the pin badge. Read aloud in one go: «M, в обліку 3, у резерві
 * 1». A tap opens the count's sheet.
 */
function CountCell({
  cell,
  disabled,
  pick,
}: {
  cell: Target;
  disabled: boolean;
  pick: () => void;
}): JSX.Element {
  const said = [
    sizeWord(cell),
    `в обліку ${String(cell.quantity)}`,
    ...(cell.reserved > 0 ? [`у резерві ${String(cell.reserved)}`] : []),
  ].join(", ");
  return (
    <button
      type="button"
      className="size-cell count-cell"
      aria-label={said}
      aria-haspopup="dialog"
      data-position={cell.key}
      disabled={disabled}
      onClick={() => {
        // A cell chosen, felt (spec §6.9).
        buzz("selection");
        pick();
      }}
    >
      <span className="size-letter">
        {cell.sizeIsUnknown ? "?" : visible(cell.size)}
      </span>
      <span className="size-free">в обліку {cell.quantity}</span>
      {cell.reserved > 0 && (
        <span className="size-held">
          <Icon name="held" size={12} />
          {cell.reserved}
        </span>
      )}
    </button>
  );
}

/** A position counted (P0-3): «Марсель · M — 3 → 1 (−2)», who and when,
 * and «Перерахувати» in the same sheet. */
function CountedRow({
  position,
  count,
  disabled,
  recount,
}: {
  position: StocktakePosition;
  count: LastCount;
  disabled: boolean;
  recount: () => void;
}): JSX.Element {
  const what = `${visible(position.display_name)} · ${sizeWord(targetOf(position))}`;
  return (
    <li className="sale-row counted-row">
      <div className="counted-main">
        <p className="t-row counted-what">
          {what} — {countedWords(count)}
        </p>
        <p className="t-meta">
          {visible(count.counted_by)}, {when(count.counted_at)}
        </p>
      </div>
      <button
        type="button"
        className="tag-verb"
        data-position={keyOf(position)}
        aria-label={`Перерахувати: ${what}`}
        aria-haspopup="dialog"
        disabled={disabled}
        onClick={recount}
      >
        Перерахувати
      </button>
    </li>
  );
}

/** The next cell of the model not yet counted — in this sheet, or by
 * anyone as the list was last read — round from the one counted; none,
 * and the sheet closes. */
function nextOf(
  targets: readonly Target[],
  at: number,
  recorded: ReadonlySet<string>,
  left: (key: string) => boolean,
): number | null {
  for (let step = 1; step < targets.length; step += 1) {
    const next = (at + step) % targets.length;
    const target = targets[next];
    if (target && !recorded.has(target.key) && left(target.key)) return next;
  }
  return null;
}

/**
 * The count's sheet (P0-3): «Марсель молочний · M», «В обліку 3 · склад
 * «Основний»», what orders hold, and the app's keypad for pieces —
 * «Фактично, шт.», the phone's keyboard never open — with the line «3 → 1 ·
 * −2» as it is typed and Telegram's MainButton «Записати · 1 шт.». Telegram
 * asks before Бірка closes while a number is typed. Recorded, it buzzes
 * lightly and goes to the model's next cell not counted, until none is
 * left; refused, it buzzes a warning and stays, the keypad empty, saying
 * why. A count equal to the balance is recorded as checked. Each count is
 * one command, applied at once; never several sizes in one press.
 */
function CountSheet({
  store,
  token,
  journalKey,
  blocked,
  stocktakeId,
  place,
  targets,
  start,
  told,
  fallback,
  left,
  counted,
  refused,
  unknown,
  close,
}: {
  store: Store;
  token: string;
  journalKey: string;
  blocked: boolean;
  stocktakeId: string;
  place: string;
  targets: readonly [Target, ...Target[]];
  start: number;
  /** What was recorded last in it: «Записано: … · M — облік 3 → 1 (−2)». */
  told: string | null;
  fallback: RefObject<HTMLElement | null>;
  /** Whether a position is still to count, as the list was last read. */
  left: (key: string) => boolean;
  /** Recorded; `last` when no cell of it is left, and the sheet goes. */
  counted: (result: CountResult, target: Target, last: boolean) => void;
  refused: () => void;
  /** Its outcome lost: kept on the phone, App's to check. */
  unknown: () => void;
  close: () => void;
}): JSX.Element {
  const [at, setAt] = useState(start);
  const [recorded, setRecorded] = useState<ReadonlySet<string>>(
    () => new Set(),
  );
  const [count, setCount] = useState("");
  const [refusal, setRefusal] = useState("");
  // Where the count is judged from: what the cell showed, or what the server
  // saw under its lock when it refused a count made against that — but only
  // while the cell still shows the balance it replaced. Read again, the cell
  // is the newer (review, 2026-10-10).
  const [moved, setMoved] = useState<{
    key: string;
    shown: number;
    actual: number;
  } | null>(null);
  const { busy, pending } = useCountCommand();
  // As the list is read when the answer comes, not when it was sent.
  const stillLeft = useRef(left);
  stillLeft.current = left;
  const live = useRef(true);
  useEffect(() => {
    live.current = true;
    return () => {
      live.current = false;
    };
  }, []);
  const target = targets[at] ?? targets[0];
  const system =
    moved !== null &&
    moved.key === target.key &&
    moved.shown === target.quantity
      ? moved.actual
      : target.quantity;
  const typed = count === "" ? null : Number(count);
  const invalid =
    typed === null
      ? ""
      : typed > 10000
        ? "Не більше 10000 шт. однієї позиції."
        : target.sizeIsUnknown && typed > system
          ? "Облік товару з невідомим розміром можна лише зменшити."
          : "";
  const held = blocked || busy || pending !== null;
  const ready = typed !== null && invalid === "" && !held;
  const words = typed === null ? "Записати" : `Записати · ${String(typed)} шт.`;
  // A number typed and not recorded: Telegram asks before Бірка closes
  // (spec §6.2).
  useAskBeforeClosing(count !== "");

  async function send(): Promise<void> {
    if (!ready) return;
    setRefusal("");
    const sent = target;
    const outcome = await submitCount(journalKey, token, {
      // A new transport key per attempt, and a new command per count: a
      // definite refusal wrote nothing, and an unknown outcome is settled by
      // resending the kept attempt, never by counting again.
      key: crypto.randomUUID(),
      body: {
        store_id: store.id,
        stocktake_id: stocktakeId,
        command_id: crypto.randomUUID(),
        product_variant_id: sent.product_variant_id,
        size_id: sent.size_id,
        counted_quantity: typed,
        expected_quantity: system,
      },
    });
    if (!live.current) return;
    if (outcome.kind === "done") {
      buzz("light");
      const now = new Set(recorded).add(sent.key);
      setRecorded(now);
      setCount("");
      setMoved(null);
      const next = nextOf(targets, at, now, stillLeft.current);
      if (next !== null) setAt(next);
      counted(outcome.result, sent, next === null);
    } else if (outcome.kind === "refused") {
      buzz("warning");
      setRefusal(countRefusalText(outcome.error));
      const actual = outcome.error.details.actual;
      if (outcome.error.code === "STOCK_CHANGED" && typeof actual === "number")
        setMoved({ key: sent.key, shown: sent.quantity, actual });
      // A person past their requests (ADR-0020) counted right: the same
      // count is sent again after the wait. Any other refusal asks for a
      // recount.
      if (outcome.error.code !== "TOO_MANY_REQUESTS") setCount("");
      refused();
    } else unknown();
  }
  const press = (): void => {
    void send();
  };
  const main = useMainButton(words, press, {
    progress: busy,
    active: ready,
  });
  const lineId = useId();
  return (
    <Sheet
      title={`${visible(target.name)} · ${sizeWord(target)}`}
      close={() => {
        if (!busy) close();
      }}
      fallback={fallback}
      foot={
        main ? undefined : (
          <div className="count-foot">
            <button
              type="button"
              className="sheet-done main-mimic"
              disabled={!ready && !busy}
              aria-disabled={busy || undefined}
              onClick={press}
            >
              {busy ? (
                <>
                  <Eyelet state="spin" size={20} />
                  <span className="visually-hidden">{words}</span>
                </>
              ) : (
                words
              )}
            </button>
          </div>
        )
      }
    >
      {/* On the page from the start: a status line put there with its words
          is often not read (review, 2026-11-07). The title moves to the
          next cell without a word, so a reader is told it. */}
      <p role="status" className="t-meta count-told">
        {told !== null && (
          <>
            {told}
            <span className="visually-hidden"> Далі: {sizeWord(target)}.</span>
          </>
        )}
      </p>
      <p className="t-row count-place">
        В обліку {system} · склад «{visible(place)}»
      </p>
      {target.reserved > 0 && (
        <p className="hint">
          У резерві замовлень: {target.reserved}. Якщо кількість не збігається,
          виправити облік можна після видачі або скасування замовлення.
        </p>
      )}
      <Keypad
        pieces
        label="Фактично, шт."
        value={count}
        change={(next) => {
          setCount(next);
          setRefusal("");
        }}
        disabled={held}
        invalid={invalid !== ""}
        describedBy={lineId}
      />
      {invalid !== "" ? (
        <p id={lineId} className="field-wrong" role="alert">
          {invalid}
        </p>
      ) : (
        typed !== null && (
          <p
            id={lineId}
            className={typed < system ? "count-live short" : "count-live"}
          >
            {typed === system
              ? "Збігається з обліком."
              : `${String(system)} → ${String(typed)} · ${signed(typed - system)}`}
          </p>
        )
      )}
      {refusal && <p role="alert">{refusal}</p>}
    </Sheet>
  );
}

/**
 * «Завершити інвентаризацію складу «…»?» (P0-2): the shortage and the
 * surplus large, in pieces; how many positions were not checked and that
 * their balances stay; that nothing is counted after, and the bot; and
 * Telegram's MainButton «Так, завершити» — outside Telegram, the sheet's
 * own.
 */
function FinishSheet({
  location,
  sums,
  held,
  finishing,
  failure,
  fallback,
  finish,
  close,
}: {
  location: Location;
  sums: StocktakeSums;
  held: boolean;
  finishing: boolean;
  failure: unknown;
  fallback: RefObject<HTMLElement | null>;
  finish: () => void;
  close: () => void;
}): JSX.Element {
  const [openedAt] = useState(() => performance.now());
  const press = (): void => {
    if (held || finishing || performance.now() - openedAt < CARRIED_TAP) return;
    finish();
  };
  const main = useMainButton("Так, завершити", press, {
    progress: finishing,
    active: !held,
  });
  return (
    <Sheet
      title={`Завершити інвентаризацію складу «${visible(location.name)}»?`}
      close={() => {
        if (!finishing) close();
      }}
      fallback={fallback}
      foot={
        <div className="count-foot">
          {!main && (
            <button
              type="button"
              className="sheet-done main-mimic"
              disabled={held}
              aria-disabled={finishing || undefined}
              onClick={press}
            >
              {finishing ? (
                <>
                  <Eyelet state="spin" size={20} />
                  <span className="visually-hidden">Так, завершити</span>
                </>
              ) : (
                "Так, завершити"
              )}
            </button>
          )}
          <button
            type="button"
            className="sheet-cancel"
            disabled={finishing}
            onClick={close}
          >
            {/* The confirming sheet's one «not now» (audit 2026-11-13,
                frame P2-6). */}
            Скасувати
          </button>
        </div>
      }
    >
      <div className="finish-sums">
        {differs(sums) ? (
          <>
            {sums.shortage_units > 0 && (
              <p className="finish-sum">
                <span className="t-label">Нестача</span>{" "}
                <span className="finish-big short">
                  {sums.shortage_units} шт.
                </span>
              </p>
            )}
            {sums.surplus_units > 0 && (
              <p className="finish-sum">
                <span className="t-label">Надлишок</span>{" "}
                <span className="finish-big">{sums.surplus_units} шт.</span>
              </p>
            )}
          </>
        ) : (
          <p className="finish-sum">
            <span className="finish-big">Розбіжностей немає</span>
          </p>
        )}
      </div>
      {sums.unchecked_positions > 0 && (
        <p>
          Не перевірено позицій: {sums.unchecked_positions} — їхні залишки не
          зміняться.
        </p>
      )}
      <p>
        Після завершення рахувати в цій інвентаризації вже не можна. Бот надішле
        підсумок власнику мережі, якщо завершує не власник.
      </p>
      {failure !== null && (
        <p role="alert">
          {refusedWrite(
            failure,
            "Інвентаризацію не завершено.",
            "Перегляньте підрахунок.",
            "Інвентаризацію не завершено: дані складу змінилися — перегляньте їх.",
          )}
        </p>
      )}
    </Sheet>
  );
}
