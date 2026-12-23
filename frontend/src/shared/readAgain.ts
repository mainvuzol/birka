import type { QueryClient, QueryKey } from "@tanstack/react-query";

/**
 * What an answered operation changed, read again; `inactive`, the reads no
 * screen shows too. A first read still on its way began before that answer
 * and knows nothing of it, and asking again would only wait for that one: it
 * is let go first (CI, 2026-12-23).
 */
export function readAgain(
  cache: QueryClient,
  queryKey: QueryKey,
  { inactive = false }: { inactive?: boolean } = {},
): Promise<void> {
  void cache.cancelQueries({
    queryKey,
    predicate: (query) => query.state.data === undefined,
  });
  return cache.invalidateQueries({
    queryKey,
    ...(inactive ? { refetchType: "all" } : {}),
  });
}

/**
 * What an operation answered with, put where its screen reads it. A read
 * still on its way began before that answer: come later, it would put the
 * old in the new one's place, so it is let go.
 */
export function putAnswer(
  cache: QueryClient,
  queryKey: QueryKey,
  answer: unknown,
): void {
  void cache.cancelQueries({ queryKey, exact: true });
  cache.setQueryData(queryKey, answer);
}
