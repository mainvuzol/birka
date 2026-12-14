/**
 * The screens before a store: the sign-in with Telegram's launch data, and
 * «Доступу ще немає» for someone the shop has not added yet (`App.tsx` draws
 * them).
 */
import { useEffect, useState } from "react";
import type { JSX } from "react";
import { api, UNREACHABLE } from "@/shared/api";
import { visible } from "@/shared/visible";
import { Icon } from "@/shared/Icon";
import { Toast } from "@/shared/Toast";
import { Banner } from "@/shared/Banner";
import { Asking } from "@/shared/Eyelet";
import {
  buzz,
  telegramInitData,
  telegramUserId,
  telegramUserName,
} from "@/shared/telegram";
import { BlankTag } from "@/shared/BlankTag";
import { stateText } from "@/orders/types";
import type { Store } from "@/orders/types";

/** The token, and when the session it opens ends by this phone's clock. */
export interface Session {
  token: string;
  /** The moment the sign-in was asked, plus the session's length: never
   * later than the server ends it. Null when the server names no length. */
  until: number | null;
}

/**
 * Signs in with the launch data Telegram signed, once. The token it gives is
 * what every later request carries: a seller stays signed in for 12 hours
 * after opening the app (owner decision, 2026-10-03). The launch data itself
 * is taken for an hour only, so sending it again later would end a session
 * that still has hours to run. How long the session lasts is kept, for
 * «Ще»'s foot to say until when («Усе на бірці» task list, P1-5).
 */
export async function signIn(): Promise<Session> {
  const initData = telegramInitData();
  if (!initData) throw new Error("TELEGRAM_REQUIRED");
  const asked = Date.now();
  const auth = await api<{ access_token: string; expires_in?: unknown }>(
    "/auth/telegram",
    undefined,
    { init_data: initData },
  );
  return {
    token: auth.access_token,
    until:
      typeof auth.expires_in === "number" &&
      auth.expires_in > 0 &&
      // A length no session has says no end, rather than break «Ще».
      auth.expires_in <= 366 * 24 * 3600
        ? asked + auth.expires_in * 1000
        : null,
  };
}

/** «5820 114 377»: threes from the right, a lone first digit kept with the
 * next three, so the ID is not read as a phone number's groups. */
export function idGroups(id: number): string[] {
  const digits = String(id);
  const groups: string[] = [];
  let end = digits.length;
  while (end > 0) {
    groups.unshift(digits.slice(Math.max(0, end - 3), end));
    end -= 3;
  }
  if (groups.length > 1 && groups[0]?.length === 1)
    groups.splice(0, 2, `${groups[0]}${groups[1] ?? ""}`);
  return groups;
}

/** «ОР» of «Ольга Руденко»: the first letters of the first two words. */
function initialsOf(name: string): string {
  return name
    .split(/\s+/)
    .filter((word) => word !== "")
    .slice(0, 2)
    .map((word) => Array.from(word)[0] ?? "")
    .join("")
    .toLocaleUpperCase("uk-UA");
}

/** «Магазин заблоковано власником з 01.10.2026», «Магазин закрито, в архіві
 * з …»: a store that does not trade, to its own people (spec S08). */
export function stateTitle(store: Pick<Store, "state" | "state_since">): string {
  const state = stateText(store);
  return `Магазин ${state.charAt(0).toLocaleLowerCase("uk-UA")}${state.slice(1)}`;
}

/**
 * The paper's words at the door, the server silent (audit 2026-11-22, frame
 * P2-1): a status that stands empty from the sign-in's first showing and is
 * filled just after it — a region born with its words is not read (review)
 * — then as the failure changes, after another failure too.
 */
export function DoorPaper({ paper }: { paper: boolean }): JSX.Element {
  const [standing, setStanding] = useState(false);
  useEffect(() => {
    setStanding(true);
  }, []);
  return (
    <div role="status">
      {standing && paper && (
        <Banner kind="paper" label="Сервер не відповідає">
          <p>{UNREACHABLE}</p>
        </Banner>
      )}
    </div>
  );
}

/**
 * Someone the shop has not added yet (redesign P1-3; spec S03, «Усе на
 * бірці» task list, P1-4). People are added on the server, by their
 * Telegram ID, on the owner's word (owner decision, 2026-10-01); the ID is
 * often taken for a phone number, so it says it is not, stands large in
 * its groups, and is copied — its digits — with one tap where the phone
 * lets the app copy, or selected whole where it does not. No menu, no
 * MainButton: nothing here is anyone's yet.
 */
export function NoAccess({
  checkAgain,
  asking,
}: {
  /** Read again; true while there is still no access. */
  checkAgain: () => Promise<boolean>;
  /** Its «Спробувати ще раз» asked and not answered yet. */
  asking: boolean;
}): JSX.Element {
  const id = telegramUserId();
  const name = telegramUserName();
  const [toast, setToast] = useState<{ text: string; times: number } | null>(
    null,
  );
  const tell = (text: string): void => {
    setToast((now) => ({ text, times: (now?.times ?? 0) + 1 }));
  };
  // Absent outside a secure page, whatever the types say.
  const clipboard = (navigator as { clipboard?: Partial<Clipboard> }).clipboard;
  const write = clipboard?.writeText?.bind(clipboard);
  const failed = "Не вдалося скопіювати — виділіть ID і скопіюйте його.";
  const copy =
    id !== null && write !== undefined
      ? () => {
          try {
            write(String(id)).then(
              () => {
                buzz("success");
                tell("ID скопійовано");
              },
              () => {
                tell(failed);
              },
            );
          } catch {
            tell(failed);
          }
        }
      : null;
  return (
    <main className="before-store">
      {name !== null && (
        <p className="t-meta opened-as">
          <span className="avatar" aria-hidden="true">
            {initialsOf(name)}
          </span>
          <span>Ви відкрили Бірку як {visible(name)}</span>
        </p>
      )}
      <BlankTag>
        <h1 className="t-title-l">Доступу ще немає</h1>
        <p role="alert" className="blank-body">
          Цей акаунт Telegram не має доступу до жодного магазину.
        </p>
        <div className="perforation" aria-hidden="true" />
        {id !== null ? (
          <>
            <p className="t-label telegram-id-label">Ваш Telegram ID</p>
            <p className="telegram-id">
              {/* Apart by their margins, not by spaces: what is selected
                  is the digits alone. */}
              {idGroups(id).map((group, at) => (
                <span key={at}>{group}</span>
              ))}
            </p>
            <p className="t-meta">
              Це не номер телефону. Надішліть його власнику магазину.
            </p>
            {copy && (
              <button type="button" className="copy-id" onClick={copy}>
                <Icon name="copy" />
                Скопіювати ID
              </button>
            )}
          </>
        ) : (
          <p>
            Не вдалося прочитати ваш Telegram ID. Відкрийте застосунок кнопкою в
            боті вашого магазину.
          </p>
        )}
        <p className="t-meta blank-after">
          Коли вас додадуть, закрийте застосунок і відкрийте його знову кнопкою
          в боті.
        </p>
        {/* Pressed, it keeps its look while the server is asked, the
            eyelet's ring turning, and takes no second tap (audit
            2026-11-22, frame P2-2). */}
        <button
          type="button"
          className={asking ? "text-button pressed" : "text-button"}
          disabled={asking}
          onClick={() => {
            void checkAgain().then((still) => {
              if (still)
                tell(
                  "Доступу поки немає. Попросіть власника магазину додати ваш ID.",
                );
            });
          }}
        >
          <Asking asking={asking}>Спробувати ще раз</Asking>
        </button>
      </BlankTag>
      {/* Present from the start, so a reader hears it filled (review,
          2026-11-01): the toast's own words are not read twice. */}
      <p role="status" className="visually-hidden">
        {toast?.text ?? ""}
      </p>
      {toast && (
        <Toast
          key={toast.times}
          text={toast.text}
          live={false}
          gone={() => {
            setToast(null);
          }}
        />
      )}
    </main>
  );
}
