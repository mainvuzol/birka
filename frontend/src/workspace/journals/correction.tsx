import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import { KeptAway } from "@/shared/KeptAway";
import {
  loadCorrectionCommand,
  resolveCorrectionCommand,
  useCorrectionCommand,
} from "@/catalog/modelCommands";
import { keptChangeText } from "@/cash/errors";
import type { JournalAt } from "./at";

/**
 * A correction of the catalogue kept on the phone (`@/catalog/modelCommands`):
 * read from the phone, and checked once by itself on «Моделі», as every kept
 * operation (stage 2, goods task list, P1-2), or over any tab for whoever
 * may no longer correct it (`CorrectionKeptAway`).
 */
export function useCorrectionJournal(at: JournalAt, canCorrect: boolean) {
  const { me, store, token, cache, setTab, loadedFromDisk } = at;
  const key = `birka:catalog-correction-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const command = useCorrectionCommand();
  // Read whatever the right, as a kept return to a supplier (decided
  // 2026-12-01): whoever may no longer correct it learns its outcome over
  // any tab (`KeptAway`).
  const canCorrectNow = useRef(canCorrect);
  canCorrectNow.current = canCorrect;
  useEffect(() => {
    try {
      const saved = loadCorrectionCommand(key);
      useCorrectionCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      if (saved) {
        if (canCorrectNow.current) setTab("models");
        // Checked once by itself on «Моделі», as every kept operation
        // (stage 2, goods task list, P1-2), or over any tab.
        loadedFromDisk("correction");
      }
    } catch {
      setStorageError(true);
    }
  }, [key, loadedFromDisk]);
  return { key, storageError, command, store, token, cache };
}

/** Its banner over any tab, for whoever may no longer correct it. */
export function CorrectionKeptAway({
  journal,
  loaded,
}: {
  journal: ReturnType<typeof useCorrectionJournal>;
  loaded: boolean;
}): JSX.Element {
  const { key, command, store, token, cache } = journal;
  return (
    <KeptAway
      attempt={command.busy && command.firstSend ? null : command.pending}
      what={() => "Зміну каталогу"}
      label={() => "Перевірити результат зміни"}
      busy={command.busy}
      error={command.error}
      loaded={loaded}
      check={(attempt) => resolveCorrectionCommand(key, token, attempt)}
      changed={() => {
        // As «Моделі» reads again what a correction changed.
        for (const key of [
          ["catalog-models", store.id],
          ["catalog-model", store.id],
          ["catalog-merge-preview"],
        ])
          void cache.invalidateQueries({ queryKey: key });
      }}
      said={(error) => keptChangeText(error, "Зміну каталогу", command.misses)}
    />
  );
}
