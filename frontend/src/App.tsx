import { useEffect, useState } from "react";
import type { JSX } from "react";
import { useQuery } from "@tanstack/react-query";
import type { QueryObserverResult } from "@tanstack/react-query";
import {
  api,
  ApiError,
  errorText,
  inOwnWords,
  keepFor,
  sessionEndedText,
  unreachable,
} from "@/shared/api";
import { setScreen } from "@/shared/report";
import { useSessionEnd } from "@/shared/sessionEnd";
import { visible } from "@/shared/visible";
import { Opening } from "@/shared/Placeholder";
import { Icon } from "@/shared/Icon";
import { Asking } from "@/shared/Eyelet";
import {
  askingBeforeClosing,
  buzz,
  connectTelegram,
  useAskBeforeClosing,
} from "@/shared/telegram";
import { Unread } from "@/shared/Unread";
import { BlankTag } from "@/shared/BlankTag";
import { asShown, stateText } from "@/orders/types";
import type { Me } from "@/orders/types";
import { ScreenHeader, WorkspaceLineContext } from "@/shared/ScreenHeader";
import { Sticker } from "@/shared/Sticker";
import { DoorPaper, NoAccess, signIn, stateTitle } from "@/door/Door";
import { DayAhead, hasDay } from "@/today/DayAhead";
import { Workspace } from "@/workspace/Workspace";
import "./styles.css";

export function App(): JSX.Element {
  useEffect(connectTelegram, []);
  const session = useQuery({
    queryKey: ["session"],
    queryFn: signIn,
    retry: false,
    staleTime: Infinity,
    gcTime: 0,
  });
  const token = session.data?.token;
  // The server refused the token: nothing more is asked with it (audit
  // 2026-11-15, frame P1-1).
  const ended = useSessionEnd((state) => state.ended);
  // Who this person is, and what each store lets them do: read with the
  // token, and read again whenever that may have changed.
  const me = useQuery({
    queryKey: ["me"],
    queryFn: () => api<Me>("/me", token),
    enabled: token !== undefined && !ended,
    retry: false,
    staleTime: Infinity,
    gcTime: 0,
  });
  // Whose kept operations a session's end may say are kept (audit
  // 2026-11-13, frame P2-6).
  const person = me.data;
  useEffect(() => {
    if (person) keepFor(person.organization_id, person.user_id);
  }, [person]);
  const [storeId, setStoreId] = useState("");
  /**
   * Read again what the app knows of this person. Once there is a token, that
   * is /me with it. The launch data is sent again only while there is no
   * token yet — the sign-in failed, or found no access. A token the server no
   * longer takes is never replaced by it: the administrator may have ended
   * this person's sign-ins (owner decision, 2026-10-03). A new launch from
   * Telegram signs them in again, and so does reloading the page within its
   * launch data's hour; ending the lost phone's Telegram session stops both.
   */
  function reread(): Promise<QueryObserverResult> {
    return token === undefined ? session.refetch() : me.refetch();
  }
  // «Спробувати ще раз» before a store, asked and not answered yet: it
  // keeps its look, the eyelet's ring turning, and takes no second tap — a
  // second would start the read again, up to 20 s each while the server is
  // silent (audit 2026-11-22, frame P2-2).
  const [rereading, setRereading] = useState(false);
  function readAgain(): void {
    setRereading(true);
    void reread().finally(() => {
      setRereading(false);
    });
  }
  const retry = (
    <button
      type="button"
      className={rereading ? "text-button pressed" : "text-button"}
      disabled={rereading}
      onClick={readAgain}
    >
      <Asking asking={rereading}>Спробувати ще раз</Asking>
    </button>
  );
  // «Спробувати ще раз» on «Доступу ще немає» in flight: the screen stays
  // while it reads — a sign-in read again has nothing to show meanwhile —
  // and says, if so, that there is still no access (spec S03).
  const [asking, setAsking] = useState(false);
  async function checkAgain(): Promise<boolean> {
    setAsking(true);
    try {
      const read = await reread();
      return read.error instanceof ApiError && read.error.code === "NO_ACCESS";
    } finally {
      setAsking(false);
    }
  }
  // A read that never answered loses its failure while it is read again
  // (TanStack Query): the sign-in's screen, its words and its pressed
  // «Спробувати ще раз» stay meanwhile, never the opening's places — the
  // failure kept until the answer (audit 2026-11-22, frame P2-2, Д1;
  // review).
  const live = session.error ?? me.error;
  const [lastFailure, setLastFailure] = useState<Error | null>(null);
  if (live !== null && live !== lastFailure) setLastFailure(live);
  // Answered, or no failure to keep: none kept for a later read.
  else if (live === null && !rereading && lastFailure !== null)
    setLastFailure(null);
  const failure =
    live ??
    (rereading && (token === undefined ? session : me).isFetching
      ? lastFailure
      : null);
  // Read again and failed, its answer before on the screen: the plate of
  // every place unread, its «Спробувати ще раз» the one retry — never the
  // paper over a place where nothing is sold (audit 2026-11-23, frame P2-1).
  const tryAgain = failure ? (
    <Unread error={failure} retry={readAgain} held={rereading} />
  ) : (
    retry
  );
  // A «Доступу ще немає» answered stands until /me is answered again: a
  // later read that goes unanswered is never the workplace of the rights
  // read before it (review).
  const [refused, setRefused] = useState(false);
  if (!refused && failure instanceof ApiError && failure.code === "NO_ACCESS")
    setRefused(true);
  else if (refused && me.status === "success") setRefused(false);
  // The session ended — the server refused the token, mid-work or at the
  // door, for any reason but `NO_ACCESS` (below): one screen in S02's words
  // instead of the workplace, nothing to press, no menu, no plates (audit
  // 2026-11-15, frame P1-1; spec S02, «session ended»). The same token would
  // be refused again, and it is never replaced by the launch data (owner
  // decision, 2026-10-03): Telegram's «Закрити» and the bot's button are
  // the way. What the phone keeps is checked at the next opening.
  const over =
    ended ||
    (token !== undefined &&
      failure instanceof ApiError &&
      failure.status === 401 &&
      failure.code !== "NO_ACCESS");
  // Telegram's question before closing stays by its own rule (spec §4.4,
  // rule 2): asked as the session ends — the workplace held it, a basket's
  // goods or an operation kept — it is asked on the end screen, where
  // nothing can change any more (review). Read before the workplace lets
  // it go; at the door nothing held it.
  const [askedAtEnd, setAskedAtEnd] = useState<boolean | null>(null);
  if (over && askedAtEnd === null) setAskedAtEnd(askingBeforeClosing());
  useAskBeforeClosing(over && askedAtEnd === true);
  // Named while drawn, before anything below can throw: a note of a broken
  // screen says which. A store's own screens name themselves.
  setScreen(
    over ? "session-ended" : me.data === undefined ? "sign-in" : "store-choice",
  );
  if (
    !over &&
    ((failure instanceof ApiError && failure.code === "NO_ACCESS") || asking)
  )
    return <NoAccess checkAgain={checkAgain} asking={asking} />;
  // A sign-in that failed: the same blank tag, its words as they were
  // («Усе на бірці» task list, P1-4; К12), the app's name over it, where
  // «Доступу ще немає» says whose Telegram opened it (owner, 2026-10-15,
  // В4) — the screen's own title its heading.
  // The server silent at the door: the paper's words on the paper's
  // banner, as in the store and on «Щось пішло не так» — a warning, never a
  // refusal's red (audit 2026-11-22, frame P2-1; В-ЗП1 (а)). Its place a
  // status from the screen's first showing, so the words are heard as they
  // come, after another failure too; every other failure a refusal, as it
  // was.
  const paper = !over && unreachable(failure);
  // /me read again where its answer before stands — a store that does not
  // trade, no store yet, the owner's change of a store's state — never
  // the sign-in: the screen it was asked from stays, the failure said on
  // it, the basket kept (audit 2026-11-23, frame P2-1). TanStack Query
  // keeps the answer before when a read again fails.
  const shown = token !== undefined && me.data !== undefined && !refused;
  if (over || (failure && !shown))
    return (
      <main className="before-store">
        <p className="opened-as app-name">
          <span className="avatar" aria-hidden="true">
            <Icon name="mark" />
          </span>
          <span>Бірка</span>
        </p>
        <BlankTag>
          <h1 className="t-title-l">Вхід через Telegram</h1>
          {!over && <DoorPaper paper={paper} />}
          {!paper && (
            <p role="alert">
              {over
                ? sessionEndedText()
                : failure?.message === "TELEGRAM_REQUIRED"
                ? "Відкрийте застосунок кнопкою в Telegram-боті вашого магазину."
                : token === undefined &&
                    failure instanceof ApiError &&
                    failure.status === 401
                  ? // Launch data refused — taken for an hour only, or not
                    // signed by the shop's bot — is answered by opening the app
                    // from the bot again, which also finds any command kept
                    // from an earlier opening (redesign P1-3).
                    "Відкрийте застосунок знову кнопкою в боті вашого магазину."
                  : // Never an order's words at the door (owner decision,
                    // 2026-10-25).
                    inOwnWords(
                      errorText(failure),
                      "Не вдалося увійти. Відкрийте застосунок знову кнопкою в боті вашого магазину.",
                      "Не вдалося увійти. Відкрийте застосунок знову кнопкою в боті вашого магазину.",
                    )}
            </p>
          )}
          {!over && retry}
        </BlankTag>
      </main>
    );
  // Before the rights are read, a first screen's places and no menu (spec
  // S02; «Усе на бірці» task list, P1-4).
  if (token === undefined || me.data === undefined)
    return (
      <main>
        <Opening />
      </main>
    );
  // One store needs no choice: the app opens on it (redesign, P0-1). With
  // two or more, the person chooses each time, nothing chosen beforehand: a
  // sale is written to the store chosen (owner decision, 2026-10-14).
  const chosen = me.data.stores.find((s) => s.id === storeId);
  const only = me.data.stores.length === 1 ? me.data.stores[0] : undefined;
  const store = chosen ?? only;
  const changeStore =
    only === undefined
      ? () => {
          setStoreId("");
        }
      : undefined;
  // No store to choose: one blank tag, the owner the one to ask, as on
  // every screen before a store (spec §6.28; stage 2, admin task list,
  // P2-3).
  if (me.data.stores.length === 0)
    return (
      <main className="before-store">
        <p className="opened-as app-name">
          <span className="avatar" aria-hidden="true">
            <Icon name="mark" />
          </span>
          <span>Бірка</span>
        </p>
        <BlankTag>
          <h1 className="t-title-l">Магазинів поки немає</h1>
          <p className="blank-body">Зверніться до власника.</p>
          {tryAgain}
        </BlankTag>
      </main>
    );
  return (
    <main>
      {!store ? (
        // The door (spec S06, its door variant; «Усе на бірці» task list,
        // P1-4; Q-1 «if not»): the question at every opening, nothing
        // chosen beforehand, nothing remembered (В6) — a store's tag each,
        // the whole tag its button, its code under its name (К18).
        <>
          {hasDay(me.data) && <DayAhead token={token} me={me.data} />}
          <header className="screen-header">
            <div className="screen-title">
              <h1>Де ви сьогодні?</h1>
            </div>
            <p className="t-meta door-line">
              Продажі запишуться на той магазин, у якому ви зараз.
            </p>
          </header>
          <section className="door">
            {me.data.stores.map((s) => (
              <button
                type="button"
                className="store-tag tag-hero tag-outline"
                key={s.id}
                onClick={() => {
                  // A choice, felt (spec §4.4; «Усе на бірці» task list,
                  // P1-2).
                  buzz("selection");
                  setStoreId(s.id);
                }}
              >
                <span className="store-tag-in">
                  <span className="store-tag-name">{visible(s.name)}</span>
                  <span className="t-meta store-tag-code">
                    {visible(s.code)}
                  </span>
                  {/* Its state in its words, as before, on a sticker. */}
                  {s.state !== "ACTIVE" && (
                    <Sticker className="store-tag-state">
                      {stateText(s)}
                    </Sticker>
                  )}
                </span>
              </button>
            ))}
          </section>
        </>
      ) : store.state !== "ACTIVE" && store.permissions.length === 0 ? (
        // Its own people learn the state and since when, never why (owner
        // decision, 2026-10-01).
        <WorkspaceLineContext.Provider
          value={{
            store: store.name,
            person: me.data.display_name,
            changeStore,
            changeHeld: false,
          }}
        >
          {/* One blank tag, its state and since when its title, the line
              over it as on any screen of a store (spec S08; stage 2, admin
              task list, P1-1). Said as a status, never a refusal (stage 2,
              orders task list, P0-2). */}
          <ScreenHeader />
          <BlankTag>
            <h1 className="t-title-l">{stateTitle(store)}</h1>
            <p role="status" className="blank-body">
              Продажі, приймання, повернення й оплати тут зупинено. Зверніться
              до власника.
            </p>
            {tryAgain}
          </BlankTag>
        </WorkspaceLineContext.Provider>
      ) : (
        <Workspace
          key={store.id}
          store={asShown(store)}
          token={token}
          me={me.data}
          sessionUntil={session.data?.until ?? null}
          changeStore={changeStore}
          storesChanged={readAgain}
        />
      )}
    </main>
  );
}
