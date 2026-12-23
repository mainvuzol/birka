import type { QueryClient, QueryKey } from "@tanstack/react-query";

/**
 * What an answered operation changed, read again. A first read still on its
 * way began before that answer and knows nothing of it, and asking again
 * would only wait for that one: it is let go first (CI, 2026-12-23).
 */
export function readAgain(cache: QueryClient, queryKey: QueryKey): void {
  void cache.cancelQueries({
    queryKey,
    predicate: (query) => query.state.data === undefined,
  });
  void cache.invalidateQueries({ queryKey });
}
