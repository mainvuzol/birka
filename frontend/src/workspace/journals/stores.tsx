import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import { KeptAway } from "@/shared/KeptAway";
import {
  loadStateCommand,
  resolveStateCommand,
  useStateCommand,
} from "@/stores/commands";
import { keptChangeText } from "@/cash/errors";
import type { JournalAt } from "./at";

/**
 * A store blocked, archived or reopened, kept on the phone
 * (`@/stores/commands`): read from the phone, checked on «Магазини», or over
 * any tab for whoever may no longer manage stores (`StoresKeptAway`).
 */
export function useStoresJournal(at: JournalAt, canManageStores: boolean) {
  const { me, store, token, cache, setTab, loadedFromDisk } = at;
  const key = `birka:store-state-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const command = useStateCommand();
  // Read whatever the right, as a kept return to a supplier (decided
  // 2026-12-01).
  const canManageStoresNow = useRef(canManageStores);
  canManageStoresNow.current = canManageStores;
  useEffect(() => {
    try {
      const saved = loadStateCommand(key);
      useStateCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      if (saved) {
        if (canManageStoresNow.current) setTab("stores");
        loadedFromDisk("stores");
      }
    } catch {
      setStorageError(true);
    }
  }, [key, loadedFromDisk]);
  return { key, storageError, command, token, cache };
}

/** Its banner over any tab, for whoever may no longer manage stores;
 * `storesChanged` reads this person's stores again once it is settled. */
export function StoresKeptAway({
  journal,
  loaded,
  storesChanged,
}: {
  journal: ReturnType<typeof useStoresJournal>;
  loaded: boolean;
  storesChanged: () => void;
}): JSX.Element {
  const { key, command, token, cache } = journal;
  return (
    <KeptAway
      attempt={command.busy && command.firstSend ? null : command.pending}
      what={() => "Зміну стану магазину"}
      label={() => "Перевірити результат зміни"}
      busy={command.busy}
      error={command.error}
      loaded={loaded}
      check={(attempt) => resolveStateCommand(key, token, attempt)}
      changed={() => {
        // The stores and this person's own, as «Магазини» reads them
        // again: a store blocked shows so at once.
        void cache
          .invalidateQueries({ queryKey: ["stores"] })
          .then(storesChanged);
      }}
      said={(error) =>
        keptChangeText(error, "Зміну стану магазину", command.misses)
      }
    />
  );
}
