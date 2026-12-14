/**
 * What holds each screen of the store, and «Ще»'s rows to it, while a
 * journal keeps an attempt, is sending one, or cannot be read from the phone
 * (ADR-0013 §4.3; «Усе на бірці» task list, P0-2). Read from the journals'
 * states alone: `Workspace.tsx` passes them in and draws what comes back.
 */

/** A journal as the holds read it: sending now, or keeping an attempt. */
interface Journal {
  busy: boolean;
  pending: unknown;
}

export interface Journals {
  /** The order's journal (`useCommand`): sending now… */
  busy: boolean;
  /** …and its kept attempt. */
  pending: unknown;
  /** The order's journal unread from the phone. */
  storageError: boolean;
  catalogStorageError: boolean;
  saleStorageError: boolean;
  receiptStorageError: boolean;
  returnStorageError: boolean;
  creditStorageError: boolean;
  cashStorageError: boolean;
  correctionStorageError: boolean;
  adjustmentStorageError: boolean;
  countStorageError: boolean;
  storesStorageError: boolean;
  supplierStorageError: boolean;
  invoiceStorageError: boolean;
  catalogCommand: Journal;
  saleCommand: Journal;
  receiptCommand: Journal;
  returnCommand: Journal;
  creditCommand: Journal;
  cashCommand: Journal;
  correctionCommand: Journal;
  adjustmentCommand: Journal;
  countCommand: Journal;
  stateCommand: Journal;
  supplierCommand: Journal;
  invoiceCommand: {
    busy: boolean;
    pending: { body: { kind: string } } | null;
  };
  /** A reason owed for the closer's own close (ADR-0012, B12). */
  reasonOwed: boolean;
  canReturnToSupplier: boolean;
}

export function holds(journals: Journals) {
  const {
    busy,
    pending,
    storageError,
    catalogStorageError,
    saleStorageError,
    receiptStorageError,
    returnStorageError,
    creditStorageError,
    cashStorageError,
    correctionStorageError,
    adjustmentStorageError,
    countStorageError,
    storesStorageError,
    supplierStorageError,
    invoiceStorageError,
    catalogCommand,
    saleCommand,
    receiptCommand,
    returnCommand,
    creditCommand,
    cashCommand,
    correctionCommand,
    adjustmentCommand,
    countCommand,
    stateCommand,
    supplierCommand,
    invoiceCommand,
    reasonOwed,
    canReturnToSupplier,
  } = journals;
  const returnUnsettled =
    returnStorageError || returnCommand.busy || returnCommand.pending !== null;
  const creditUnsettled =
    creditStorageError || creditCommand.busy || creditCommand.pending !== null;
  const storesUnsettled =
    storesStorageError || stateCommand.busy || stateCommand.pending !== null;
  const supplierUnsettled =
    supplierStorageError ||
    supplierCommand.busy ||
    supplierCommand.pending !== null;
  const invoiceUnsettled =
    invoiceStorageError ||
    invoiceCommand.busy ||
    invoiceCommand.pending !== null;
  // The drawer's journal, and a reason owed for the closer's own close:
  // either holds every tab but «Каса» (ADR-0012, B12).
  const cashUnsettled =
    cashStorageError ||
    cashCommand.busy ||
    cashCommand.pending !== null ||
    reasonOwed;
  // Every journal but the stock correction's and the store states' own,
  // which their screens read themselves.
  const correctionUnsettled =
    correctionStorageError ||
    correctionCommand.busy ||
    correctionCommand.pending !== null;
  const receiptUnsettled =
    receiptStorageError ||
    receiptCommand.busy ||
    receiptCommand.pending !== null;
  const othersExceptReceiptAndCredit =
    busy ||
    pending !== null ||
    storageError ||
    catalogStorageError ||
    saleStorageError ||
    catalogCommand.busy ||
    catalogCommand.pending !== null ||
    saleCommand.busy ||
    saleCommand.pending !== null ||
    returnUnsettled;
  const othersExceptCorrectionsAndCash =
    othersExceptReceiptAndCredit || receiptUnsettled || creditUnsettled;
  const othersExceptCorrections =
    othersExceptCorrectionsAndCash || cashUnsettled;
  const othersUnsettled = othersExceptCorrections || correctionUnsettled;
  const otherThanAdjustment =
    othersUnsettled || storesUnsettled || supplierUnsettled || invoiceUnsettled;
  // A correction and a stocktake's count are both the stock screen's: either
  // unsettled holds every other screen, and that screen holds the other.
  const adjustmentUnsettled =
    adjustmentStorageError ||
    adjustmentCommand.busy ||
    adjustmentCommand.pending !== null ||
    countStorageError ||
    countCommand.busy ||
    countCommand.pending !== null;
  const otherThanStores =
    othersUnsettled ||
    adjustmentUnsettled ||
    supplierUnsettled ||
    invoiceUnsettled;
  const otherThanSuppliers =
    othersUnsettled ||
    adjustmentUnsettled ||
    storesUnsettled ||
    invoiceUnsettled;
  // Borrowed goods marked sold, kept, are «Постачальникам»'s: its row stays
  // open to them, its forms held (stage 2, money task list, P0-6).
  const soldKept =
    canReturnToSupplier && invoiceCommand.pending?.body.kind === "sold";
  const suppliersHeld =
    othersUnsettled ||
    adjustmentUnsettled ||
    storesUnsettled ||
    (invoiceUnsettled && !soldKept);
  const otherThanInvoices =
    othersUnsettled ||
    adjustmentUnsettled ||
    storesUnsettled ||
    supplierUnsettled;
  const otherThanCorrections =
    othersExceptCorrections ||
    adjustmentUnsettled ||
    storesUnsettled ||
    supplierUnsettled ||
    invoiceUnsettled;
  const otherThanCash =
    othersExceptCorrectionsAndCash ||
    correctionUnsettled ||
    adjustmentUnsettled ||
    storesUnsettled ||
    supplierUnsettled ||
    invoiceUnsettled;
  const blocked = otherThanAdjustment || adjustmentUnsettled;
  // «Ще»'s rows to a screen that keeps a journal of its own are held by
  // every journal but that one, as «Каса» and «Моделі» are: a kept receipt
  // or write-off never shuts its own screen once it is left (review,
  // 2026-10-29).
  const elsewhereUnsettled =
    cashUnsettled ||
    correctionUnsettled ||
    adjustmentUnsettled ||
    storesUnsettled ||
    supplierUnsettled ||
    invoiceUnsettled;
  const otherThanReceipt =
    othersExceptReceiptAndCredit ||
    receiptStorageError ||
    creditUnsettled ||
    elsewhereUnsettled;
  const otherThanCredit =
    othersExceptReceiptAndCredit || receiptUnsettled || elsewhereUnsettled;
  // A first send in flight: whatever answers it is said on its own screen,
  // so nothing leaves it until then — «Ще» and «← Ще» too, free otherwise
  // (navigation task list, P0-4; review, 2026-10-26).
  const sending =
    busy ||
    saleCommand.busy ||
    catalogCommand.busy ||
    receiptCommand.busy ||
    returnCommand.busy ||
    creditCommand.busy ||
    cashCommand.busy ||
    correctionCommand.busy ||
    adjustmentCommand.busy ||
    countCommand.busy ||
    stateCommand.busy ||
    supplierCommand.busy ||
    invoiceCommand.busy;
  // Each screen that sends from the till's journals: the till…
  const tillHeld =
    storageError ||
    catalogStorageError ||
    saleStorageError ||
    receiptStorageError ||
    busy ||
    pending !== null ||
    catalogCommand.busy ||
    catalogCommand.pending !== null ||
    receiptCommand.busy ||
    receiptCommand.pending !== null ||
    adjustmentUnsettled ||
    returnUnsettled ||
    creditUnsettled ||
    cashUnsettled ||
    // The till is the first tab now (redesign P0-1): whatever holds
    // every other tab holds it too, not only the tab's button.
    storesUnsettled ||
    supplierUnsettled ||
    invoiceUnsettled ||
    correctionUnsettled;
  // …«Прийшов товар»…
  const receiveHeld =
    storageError ||
    catalogStorageError ||
    saleStorageError ||
    receiptStorageError ||
    busy ||
    pending !== null ||
    catalogCommand.busy ||
    catalogCommand.pending !== null ||
    saleCommand.busy ||
    saleCommand.pending !== null ||
    adjustmentUnsettled ||
    returnUnsettled ||
    creditUnsettled ||
    cashUnsettled ||
    // As the till: whatever holds every other tab holds a delivery
    // too (audit 2026-11-13, Д4; review).
    storesUnsettled ||
    supplierUnsettled ||
    invoiceUnsettled ||
    correctionUnsettled;
  // …«Повернення»…
  const returnsHeld =
    storageError ||
    catalogStorageError ||
    saleStorageError ||
    receiptStorageError ||
    busy ||
    pending !== null ||
    catalogCommand.busy ||
    catalogCommand.pending !== null ||
    saleCommand.busy ||
    saleCommand.pending !== null ||
    receiptCommand.busy ||
    receiptCommand.pending !== null ||
    adjustmentUnsettled ||
    creditUnsettled ||
    cashUnsettled ||
    // Its own journal unread, as the till's own sale holds the
    // till: the plate at the top says it, and a press would send
    // nothing (audit 2026-11-20, sale's find 1).
    returnStorageError ||
    // As «Продати» and «Внесок»: whatever holds every other tab
    // holds a return too — a kept return confirmed while another
    // operation is kept leaves it held (audit 2026-11-13, Д4).
    storesUnsettled ||
    supplierUnsettled ||
    invoiceUnsettled ||
    correctionUnsettled;
  // …«Продаж» › «Внесок»…
  const depositHeld =
    storageError ||
    catalogStorageError ||
    saleStorageError ||
    receiptStorageError ||
    busy ||
    pending !== null ||
    catalogCommand.busy ||
    catalogCommand.pending !== null ||
    saleCommand.busy ||
    saleCommand.pending !== null ||
    receiptCommand.busy ||
    receiptCommand.pending !== null ||
    adjustmentUnsettled ||
    returnUnsettled ||
    cashUnsettled ||
    // Its own journal unread, as the till's own sale holds the
    // till (audit 2026-11-20, sale's find 1).
    creditStorageError ||
    // At the till, as «Продати»: whatever holds every other tab
    // holds it too.
    storesUnsettled ||
    supplierUnsettled ||
    invoiceUnsettled ||
    correctionUnsettled;
  // …and «Покупці».
  const customersHeld =
    storageError ||
    catalogStorageError ||
    saleStorageError ||
    receiptStorageError ||
    busy ||
    pending !== null ||
    catalogCommand.busy ||
    catalogCommand.pending !== null ||
    saleCommand.busy ||
    saleCommand.pending !== null ||
    receiptCommand.busy ||
    receiptCommand.pending !== null ||
    adjustmentUnsettled ||
    returnUnsettled ||
    cashUnsettled ||
    // Its own journal unread, as «Внесок» (audit 2026-11-20,
    // sale's find 1).
    creditStorageError ||
    // As «Внесок»: whatever holds every other tab holds «Покупці»
    // too (audit 2026-11-13, Д4; review).
    storesUnsettled ||
    supplierUnsettled ||
    invoiceUnsettled ||
    correctionUnsettled;
  return {
    otherThanAdjustment,
    otherThanStores,
    otherThanSuppliers,
    suppliersHeld,
    otherThanInvoices,
    otherThanCorrections,
    otherThanCash,
    blocked,
    otherThanReceipt,
    otherThanCredit,
    sending,
    tillHeld,
    receiveHeld,
    returnsHeld,
    depositHeld,
    customersHeld,
  };
}
