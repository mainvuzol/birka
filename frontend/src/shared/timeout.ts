/**
 * A request's own limit: `AbortSignal.timeout`, or the same by hand on a
 * phone without it — an iPhone on iOS 15, where a 6s, a 7 and the first SE
 * stay for good, and Chrome before 103. Without this no request left such a
 * phone at all (2026-12-23).
 */
export function timeoutSignal(ms: number): AbortSignal {
  // The types know only newer browsers.
  // eslint-disable-next-line @typescript-eslint/no-unnecessary-condition
  if (AbortSignal.timeout) return AbortSignal.timeout(ms);
  const limit = new AbortController();
  window.setTimeout(() => {
    limit.abort(new DOMException("The operation timed out.", "TimeoutError"));
  }, ms);
  return limit.signal;
}
