/**
 * Where the cursor is, on any phone. A tapped button takes it everywhere but
 * in Safari, on an iPhone and on a Mac, Telegram's among them: there it is
 * nowhere, or on the card the button is in, and a sheet closing had nowhere
 * to put it back (2026-12-23). So the last button tapped is kept here until
 * the cursor goes elsewhere.
 */
let tapped: HTMLElement | null = null;

document.addEventListener(
  "click",
  ({ target }) => {
    tapped =
      target instanceof Element
        ? target.closest<HTMLElement>("button, a[href], summary, [tabindex]")
        : null;
  },
  true,
);
document.addEventListener("focusin", () => {
  tapped = null;
});

export function cursorAt(): HTMLElement | null {
  if (tapped?.isConnected) return tapped;
  const at = document.activeElement;
  return at instanceof HTMLElement && at !== document.body ? at : null;
}
