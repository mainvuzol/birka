import type { ReactNode } from "react";

/**
 * What the lint must refuse, one of each kind: the web's names an engine the
 * app is served to lacks (eslint.config.js, eslint.old-phones.js). Never
 * imported, so never built and never run.
 *
 * Each line is let off by name, and a let-off that lets nothing off is an
 * error: a rule that stops seeing its line fails the lint here, as a list
 * emptied or a rule's list taken over by another's would.
 */
export function Refused(): ReactNode {
  // eslint-disable-next-line no-restricted-globals -- the proof: a global.
  structuredClone(1);
  // eslint-disable-next-line no-restricted-properties -- the proof: a global, by `window`.
  window.structuredClone(1);
  // eslint-disable-next-line no-restricted-properties -- the proof: a member of a global.
  URL.canParse("");
  // eslint-disable-next-line no-restricted-properties -- the proof: of the one `navigator`, which Android's web view has not.
  void navigator.share({});
  // eslint-disable-next-line no-restricted-properties -- the proof: a member, by its name alone.
  document.body.checkVisibility();
  // eslint-disable-next-line no-restricted-properties -- the proof: an event, by its handler.
  document.body.onscrollend = null;
  // eslint-disable-next-line no-restricted-syntax -- the proof: an event waited for.
  document.addEventListener("scrollend", () => undefined);
  // eslint-disable-next-line no-restricted-syntax -- the proof: a thing made.
  new CSSStyleSheet();
  return (
    <div
      // eslint-disable-next-line no-restricted-syntax -- the proof: an attribute taken and nothing done by it.
      inert
      // eslint-disable-next-line no-restricted-syntax -- the proof: an event, as React names it.
      onScrollEnd={() => undefined}
    />
  );
}
