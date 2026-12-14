/** The store's screens: a tab of the menu, a row of «Ще», or a screen one
 * of them opens (`Workspace.tsx`). */
export type Tab =
  /** The day of every store, in one look: the first tab for whoever reads
   * the report (spec S04; «Усе на бірці» task list, P0-6). */
  | "today"
  | "list"
  | "new"
  | "catalog"
  | "stock"
  /** A model's sizes on every warehouse, from its name on the till's
   * search (spec S23; «Усе на бірці» sections task list, P0-6). */
  | "model"
  /** «Ще» › «Товар» › «Інвентаризація» (sections task list, P1-5). */
  | "stocktaking"
  | "sale"
  | "receive"
  | "returns"
  | "damaged"
  | "openings"
  | "credits"
  /** «Продаж» › «Внесок»: a payment on a debt from the till (spec S08,
   * S21; «Усе на бірці» task list, P0-3). */
  | "deposit"
  | "backups"
  | "stores"
  | "suppliers"
  /** «Ще» › «Гроші» › «Позичене й під реалізацію», and «Постачальникам»'s
   * row (stage 2, money task list, P0-5). */
  | "borrowed"
  | "invoices"
  | "report"
  | "models"
  | "cash"
  /** Where the money is now, and what came in: a tab for whoever reads the
   * report (spec S29; «Усе на бірці» sections task list, P0-7). */
  | "money"
  /** «Гроші» › «Закриття»: the open store's closes. */
  | "closes"
  /** «Ще»'s own screen, its groups (navigation task list, P0-4). */
  | "more"
  /** «Ще» › «Товар» › «Товар і каталог», for whoever has two of its
   * screens or more («Усе на бірці» task list, P0-4). */
  | "catalogue";
