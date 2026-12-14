import type { QueryClient } from "@tanstack/react-query";
import { unreachable } from "@/shared/api";
import type { Me, Store } from "@/orders/types";
import type { Tab } from "@/workspace/tabs";

/**
 * What the workspace gives each journal's hook (`./receipt`, `./sale`, …):
 * whose phone and which store, the server, and the two things a kept
 * attempt read from the phone does there — turn to its own screen, and say
 * it was read, so it is checked once by itself (`useAutoCheck`).
 *
 * Each hook is called where its journal's reading used to stand in the
 * workspace, in the same order: the last kept attempt read turns the tab,
 * as before.
 */
export interface JournalAt {
  me: Me;
  store: Store;
  token: string;
  cache: QueryClient;
  setTab: (tab: Tab) => void;
  loadedFromDisk: (journal: string) => void;
}

/**
 * Said on its stub: a journal that keeps its attempt, last sent with no
 * answer, draws no red plate of its own — the paper's sentence stands once,
 * over the screen, and what became of the attempt is its stub's to say («ще
 * не підтверджено… не вносьте її з паперу»), as the invoices' and the
 * suppliers' already were (`keptSaid`; audit 2026-11-15, frame P1-2; В-ЗП1
 * (а)). Any answer of the server's own, and an attempt the phone could not
 * keep, keep their plate.
 */
export function onStub(kept: unknown, failed: unknown): boolean {
  return Boolean(kept) && unreachable(failed);
}
