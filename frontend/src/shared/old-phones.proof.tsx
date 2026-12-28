import type { ReactNode } from "react";

/**
 * What the lint must refuse, one of each kind: the web's names an engine the
 * app is served to lacks (eslint.config.js, eslint.old-phones.js). Never
 * imported, so never built and never run.
 *
 * Each line is let off by name, and a let-off that lets nothing off is an
 * error: a rule that stops seeing its line fails the lint here, as a list
 * emptied or a rule's list taken over by another's would.
 *
 * A member told by whose it is (eslint.old-phones.rule.js) has lines of the
 * other kind too, with no let-off: another's member of the same name, which
 * the lint must leave alone.
 */

/** The app's own type under one of the web's names. */
interface Selection {
  direction: string;
}

export function Refused(found: HTMLFormElement | null): ReactNode {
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
  // eslint-disable-next-line old-phones/member-of -- the proof: a member told by whose it is.
  const size = new URLSearchParams("").size;
  // eslint-disable-next-line old-phones/member-of -- the proof: of what the owner is built on, a `<body>` being an `Element`.
  const role = document.body.role;
  // eslint-disable-next-line old-phones/member-of -- the proof: of one of the things a value may be.
  const rel = found?.rel;
  // eslint-disable-next-line old-phones/member-of -- the proof: taken out by its name.
  const { size: taken } = new URLSearchParams("");
  // eslint-disable-next-line old-phones/member-of -- the proof: its name in quotes.
  const quoted = new URLSearchParams("")["size"];
  // eslint-disable-next-line old-phones/member-of -- the proof: of a type left open, by what it must be.
  const open = <T extends URLSearchParams>(a: T, b: T) => [a, b.size];
  // And not another's of the same name: a `Map`'s, a `Response`'s where
  // only a `Request`'s came late, the app's own type named as the web's.
  const others: unknown[] = [
    new Map<string, number>().size,
    new Response().body,
    (null as unknown as Selection).direction,
  ];
  const seen = [size, role, rel, taken, quoted, open, ...others].length;
  return (
    <div
      data-seen={seen}
      // eslint-disable-next-line no-restricted-syntax -- the proof: an attribute taken and nothing done by it.
      inert
      // eslint-disable-next-line no-restricted-syntax -- the proof: an event, as React names it.
      onScrollEnd={() => undefined}
    />
  );
}
