import { useEffect, useState } from "react";
import type { JSX } from "react";
import { Waiting, useStill } from "./Eyelet";

/** How long a press waits before the dock says it is still sending. */
export const STILL_SENDING = 3000;

/**
 * The dock while its press is sent (spec §6.5; «Усе на бірці» task list,
 * P0-2): past 3 s, «Ще надсилаємо…» over it, so a slow answer is never
 * taken for a press that did nothing. It stands over the dock, never
 * moving it. Where motion is reduced the
 * pressed button's ring stands still, and the words say it waits from the
 * start. Nothing at all while nothing is sent. `inline`: in the page's
 * flow where its answer will stand — a press with no dock, «Стерти дані
 * покупця» from Telegram's popup — empty until it has words to show,
 * taking no room, so nothing moves meanwhile; its status there from the
 * press, so its words are heard as they come (audit 2026-11-28, sale P2-1;
 * review).
 */
export function SendingLine({
  busy,
  inline = false,
}: {
  busy: boolean;
  inline?: boolean;
}): JSX.Element | null {
  const still = useStill();
  const [late, setLate] = useState(false);
  useEffect(() => {
    if (!busy) {
      setLate(false);
      return;
    }
    const timer = setTimeout(() => {
      setLate(true);
    }, STILL_SENDING);
    return () => {
      clearTimeout(timer);
    };
  }, [busy]);
  if (!busy) return null;
  return (
    <p
      className={inline ? "sending-line sending-line-inline" : "sending-line"}
      role="status"
    >
      {late ? (
        <span className="sending-words">Ще надсилаємо…</span>
      ) : inline && !still ? null : (
        <Waiting />
      )}
    </p>
  );
}
