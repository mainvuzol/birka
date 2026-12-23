import { useEffect, useRef, useState } from "react";
import type { JSX } from "react";
import type { QueryClient } from "@tanstack/react-query";
import { waitsText } from "@/shared/reach";
import { readAgain } from "@/shared/readAgain";
import { Kept, Settled, UnderStub } from "@/shared/Kept";
import {
  doneText as invoiceDoneText,
  refusalText as invoiceRefusalText,
} from "@/suppliers/Invoices";
import { refusalText as borrowedRefusalText } from "@/suppliers/Borrowed";
import {
  INVOICE_RIGHTS,
  invoiceKept,
  keptSaid,
  supplierReturnKept,
} from "@/suppliers/kept";
import type { Invoice, InvoiceBody, SupplierReturn } from "@/suppliers/types";
import {
  loadInvoiceCommand,
  resolveInvoiceCommand,
  useInvoiceCommand,
} from "@/suppliers/invoiceCommands";
import {
  refusalText as supplierRefusalText,
  returnedText,
} from "@/suppliers/Suppliers";
import {
  loadReturnToSupplier,
  resolveReturnToSupplier,
  useReturnToSupplier,
} from "@/suppliers/commands";
import { lostText } from "@/cash/errors";
import type { JournalAt } from "./at";

/*
 * The suppliers' two journals: an invoice's operation — a payment, a
 * set-off, what was borrowed sold … — and goods sent back to a supplier.
 * Checked by their button alone (G11; stage 2, money task list, P0-6):
 * confirmed later, felt as nothing — not yet as the sale's, return's and
 * payment's are (audit 2026-11-24, sale P2-1, named those four alone).
 * Either one confirmed: «… записано один раз» until «Зрозуміло», and the
 * screen it was made on opened afresh (`bump`, the workspace's
 * `suppliersEpoch`); refused, in that screen's words while the refusal
 * stands.
 */

/** What a supplier's operation changes, read again: the invoices, the
 * returns, the borrowed goods and the till's stock. */
function suppliersRead(cache: QueryClient, storeId: string): void {
  for (const name of ["supplier-invoices", "supplier-returns", "borrowed"])
    void readAgain(cache, [name, storeId]);
  void readAgain(cache, ["sale-stock"]);
}

/** Goods back to a supplier kept on the phone (`@/suppliers/commands`). */
export function useSupplierReturnJournal(
  at: JournalAt,
  canReturnToSupplier: boolean,
  bump: () => void,
) {
  const { me, store, token, cache, setTab } = at;
  const key = `birka:supplier-return-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const command = useReturnToSupplier();
  // Read, not watched, as `canReturnNow`: a kept return to a supplier is
  // read whatever the right, and answered to whoever made it once it is
  // gone, its banner over any tab (decided 2026-12-01, as a kept
  // delivery's); its screen is turned to only for whoever may open it.
  const canReturnToSupplierNow = useRef(canReturnToSupplier);
  canReturnToSupplierNow.current = canReturnToSupplier;
  useEffect(() => {
    try {
      const saved = loadReturnToSupplier(key);
      useReturnToSupplier.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      // Borrowed goods sent back are «Позичене й під реалізацію»'s (stage
      // 2, money task list, P0-6).
      if (saved && canReturnToSupplierNow.current)
        setTab(saved.body.stock_lot_id ? "borrowed" : "suppliers");
    } catch {
      setStorageError(true);
    }
  }, [key]);
  const [settled, setSettled] = useState<SupplierReturn | null>(null);
  const [refused, setRefused] = useState<{
    error: unknown;
    said: string;
  } | null>(null);
  function check(): void {
    const attempt = command.pending;
    if (!attempt) return;
    void resolveReturnToSupplier(key, token, attempt).then((outcome) => {
      if (outcome.kind === "done") {
        setSettled(outcome.result);
        bump();
        suppliersRead(cache, store.id);
      } else if (outcome.kind === "refused") {
        useReturnToSupplier.setState({ error: outcome.error });
        setRefused({
          error: outcome.error,
          // Its person may no longer make it: in the right's words
          // (decided 2026-12-01). Borrowed goods sent back say anything
          // else as their section does.
          said:
            lostText(outcome.error, supplierReturnKept.what) ??
            (attempt.body.stock_lot_id
              ? borrowedRefusalText(outcome.error, true)
              : supplierRefusalText(outcome.error, true)),
        });
        suppliersRead(cache, store.id);
      }
    });
  }
  // A first send turns its own button's ring, as a delivery's (stage 2,
  // money task list, P0-6).
  const kept = command.busy && command.firstSend ? null : command.pending;
  // Under it: why it is still unconfirmed, or — refused — why, while that
  // refusal stands.
  const said = kept
    ? keptSaid(command.error, supplierReturnKept, command.misses)
    : refused !== null && command.error === refused.error
      ? refused.said
      : null;
  return {
    key,
    storageError,
    settled,
    setSettled,
    command,
    check,
    kept,
    said,
  };
}

/** An invoice's operation kept on the phone
 * (`@/suppliers/invoiceCommands`). */
export function useInvoiceJournal(
  at: JournalAt,
  canSeeInvoices: boolean,
  canReturnToSupplier: boolean,
  bump: () => void,
) {
  const { me, store, token, cache, setTab } = at;
  const key = `birka:supplier-invoice-pending:${me.organization_id}:${me.user_id}:${store.id}`;
  const [storageError, setStorageError] = useState(false);
  const command = useInvoiceCommand();
  // Read whatever the right, as a kept return to a supplier (decided
  // 2026-12-01).
  const canSeeInvoicesNow = useRef(canSeeInvoices);
  canSeeInvoicesNow.current = canSeeInvoices;
  const canReturnToSupplierNow = useRef(canReturnToSupplier);
  canReturnToSupplierNow.current = canReturnToSupplier;
  useEffect(() => {
    try {
      const saved = loadInvoiceCommand(key);
      useInvoiceCommand.setState({
        pending: saved,
        error: null,
        // Its own count, kept beside it (owner decision, 2026-10-21).
        misses: saved?.misses ?? 0,
      });
      // Borrowed goods marked sold are «Позичене й під реалізацію»'s
      // (stage 2, money task list, P0-6).
      if (saved && canSeeInvoicesNow.current)
        setTab(
          saved.body.kind === "sold" && canReturnToSupplierNow.current
            ? "borrowed"
            : "invoices",
        );
    } catch {
      setStorageError(true);
    }
  }, [key]);
  const [settled, setSettled] = useState<{
    invoice: Invoice;
    body: InvoiceBody;
  } | null>(null);
  const [refused, setRefused] = useState<{
    error: unknown;
    said: string;
  } | null>(null);
  function check(): void {
    const attempt = command.pending;
    if (!attempt) return;
    void resolveInvoiceCommand(key, token, attempt).then((outcome) => {
      if (outcome.kind === "done") {
        setSettled({ invoice: outcome.result, body: attempt.body });
        bump();
        suppliersRead(cache, store.id);
      } else if (outcome.kind === "refused") {
        // Proven to have recorded nothing: its form, if still open, is the
        // person's again, and the refusal says why.
        useInvoiceCommand.setState({ error: outcome.error });
        setRefused({
          error: outcome.error,
          // Its person may no longer make it: in the right's words
          // (decided 2026-12-01).
          said:
            lostText(
              outcome.error,
              invoiceKept[attempt.body.kind].what,
              INVOICE_RIGHTS,
            ) ??
            (attempt.body.kind === "sold"
              ? borrowedRefusalText(outcome.error, true)
              : invoiceRefusalText(outcome.error, true)),
        });
        suppliersRead(cache, store.id);
      }
    });
  }
  // A first send turns its own button's ring, as a delivery's.
  const kept = command.busy && command.firstSend ? null : command.pending;
  // Under it: why it is still unconfirmed, or — refused — why, while that
  // refusal stands.
  const said = kept
    ? keptSaid(command.error, invoiceKept[kept.body.kind], command.misses)
    : refused !== null && command.error === refused.error
      ? refused.said
      : null;
  return {
    key,
    storageError,
    settled,
    setSettled,
    command,
    check,
    kept,
    said,
  };
}

/** An invoice's operation's stub, on «Накладні» or — borrowed goods marked
 * sold — «Позичене й під реалізацію»; a banner over any other screen. */
export function InvoiceStubs({
  journal,
  own,
}: {
  journal: ReturnType<typeof useInvoiceJournal>;
  own: (body: InvoiceBody) => boolean;
}): JSX.Element {
  const { kept, command, settled, setSettled, check, said } = journal;
  return (
    <>
      {kept && (
        <Kept
          own={own(kept.body)}
          title={`${invoiceKept[kept.body.kind].what} ще не підтверджено`}
          busy={command.busy}
          byItself={false}
          check={{
            label: invoiceKept[kept.body.kind].check,
            run: check,
          }}
        >
          <p>{invoiceKept[kept.body.kind].unknown}</p>
          {kept.since && <p>{waitsText(kept.since)}</p>}
        </Kept>
      )}
      {settled && (
        <Settled own={own(settled.body)}>
          <h3>{`${invoiceKept[settled.body.kind].what} записано один раз`}</h3>
          <p>{invoiceDoneText(settled.invoice, settled.body)}</p>
          <button
            onClick={() => {
              setSettled(null);
            }}
          >
            Зрозуміло
          </button>
        </Settled>
      )}
      {said !== null && (
        <UnderStub on={kept !== null && own(kept.body)}>
          <p role="alert">{said}</p>
        </UnderStub>
      )}
    </>
  );
}

/** Goods sent back's stub, on «Постачальники» or — borrowed goods —
 * «Позичене й під реалізацію»; a banner over any other screen. */
export function SupplierReturnStubs({
  journal,
  own,
}: {
  journal: ReturnType<typeof useSupplierReturnJournal>;
  own: (lot: string | null | undefined) => boolean;
}): JSX.Element {
  const { kept, command, settled, setSettled, check, said } = journal;
  return (
    <>
      {kept && (
        <Kept
          own={own(kept.body.stock_lot_id)}
          title={`${supplierReturnKept.what} ще не підтверджено`}
          busy={command.busy}
          byItself={false}
          check={{
            label: supplierReturnKept.check,
            run: check,
          }}
        >
          <p>{supplierReturnKept.unknown}</p>
          {kept.since && <p>{waitsText(kept.since)}</p>}
        </Kept>
      )}
      {settled && (
        <Settled own={own(settled.stock_lot_id)}>
          <h3>{`${supplierReturnKept.what} записано один раз`}</h3>
          <p>{returnedText(settled)}</p>
          <button
            onClick={() => {
              setSettled(null);
            }}
          >
            Зрозуміло
          </button>
        </Settled>
      )}
      {said !== null && (
        <UnderStub on={kept !== null && own(kept.body.stock_lot_id)}>
          <p role="alert">{said}</p>
        </UnderStub>
      )}
    </>
  );
}
