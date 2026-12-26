import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import { KeptAway } from "@/shared/KeptAway";
import { readAgain } from "@/shared/readAgain";
import {
  loadCashCommand,
  resolveCashCommand,
  useCashCommand,
} from "@/cash/commands";
import { keptCashLine, keptCashName } from "@/cash/Kept";
import { directionOf } from "@/cash/types";
import { cashJournalText } from "@/cash/errors";
import type { JournalAt } from "./at";

/**
 * «Каса»'s operation kept on the phone (`@/cash/commands`): read from the
 * phone. «Каса» checks its own, on its screen; whoever may no longer open it
 * learns its outcome over any tab (`CashKeptAway`).
 */
export function useCashJournal(at: JournalAt, canSeeCash: boolean) {
  const { me, store, token, cache, setTab, loadedFromDisk } = at;
  const key = `birka:cash-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const command = useCashCommand();
  // Read whatever the right, as a kept return to a supplier (decided
  // 2026-12-01): whoever may no longer open «Каса» learns its outcome over
  // any tab (`KeptAway`).
  const canSeeCashNow = useRef(canSeeCash);
  canSeeCashNow.current = canSeeCash;
  useEffect(() => {
    try {
      const saved = loadCashCommand(key);
      useCashCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      if (saved) {
        if (canSeeCashNow.current) setTab("cash");
        loadedFromDisk("cash");
      }
    } catch {
      // The journal outlives the store: another store's refusal must not
      // show in this one's «Каса», whose own kept command cannot be read.
      useCashCommand.setState({ error: null });
      setStorageError(true);
    }
  }, [key, loadedFromDisk]);
  return { key, storageError, command, store, token, cache };
}

/** Its banner over any tab, for whoever may no longer open «Каса». */
export function CashKeptAway({
  journal,
  loaded,
}: {
  journal: ReturnType<typeof useCashJournal>;
  loaded: boolean;
}): JSX.Element {
  const { key, command, store, token, cache } = journal;
  return (
    <KeptAway
      attempt={command.busy && command.firstSend ? null : command.pending}
      what={(attempt) => keptCashName(attempt.body)}
      line={(attempt) => keptCashLine(attempt.body)}
      label={(attempt) => {
        const name = keptCashName(attempt.body);
        return `Перевірити ${name.charAt(0).toLowerCase()}${name.slice(1)}`;
      }}
      busy={command.busy}
      error={command.error}
      loaded={loaded}
      check={(attempt) => resolveCashCommand(key, token, attempt)}
      changed={() => {
        // As «Каса» reads again what a command of its changed.
        for (const key of [
          ["cash-drawer", store.id],
          ["cash-closes"],
          ["cash-close"],
          ["cash-mine", store.id],
          ["cash-events", store.id],
          ["cash-method"],
        ])
          void readAgain(cache, key);
      }}
      said={(error, attempt) =>
        cashJournalText(
          error,
          attempt.body.command,
          command.misses,
          attempt.body.command === "movement"
            ? directionOf(attempt.body.movement_kind)
            : undefined,
        )
      }
    />
  );
}
