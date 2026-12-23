import type { Me } from "@/orders/types";
import { dayStores, useDayReport, useDebts, useDrawers } from "./reads";
import { useWaiting } from "./waiting";

/** Whether a store of this person's opens on «Сьогодні». */
export function hasDay({ stores }: Me): boolean {
  return stores.some((store) =>
    store.permissions.includes("report:view_financial"),
  );
}

/**
 * «Сьогодні» read while the store is still being chosen (2026-12-23): its
 * day is of every store, whichever is opened, so on a slow line the answers
 * come while the person looks at the door. The very reads «Сьогодні» makes,
 * under its keys, so it finds them as it opens and asks nothing twice.
 */
export function DayAhead({ token, me }: { token: string; me: Me }): null {
  const { stores } = me;
  const [open] = stores;
  if (open === undefined) throw new Error("No store to choose");
  const scopeKey = `${me.organization_id}:${me.user_id}`;
  const shown = dayStores(stores);
  useDayReport(token, scopeKey);
  useDrawers(token, shown);
  useDebts(token, shown);
  useWaiting({
    token,
    scopeKey,
    stores,
    // The one open only orders what is drawn: nothing is, here.
    open,
    readsBackups: me.organization_permissions.includes("backup:view"),
  });
  return null;
}
