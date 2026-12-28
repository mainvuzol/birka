import { expect, patient, test } from "./fixtures";
import type { Page } from "@playwright/test";

/**
 * The journeys' own ground (fixtures.ts): what every journey's page is given
 * before the journey begins.
 */

/** A page whose navigations end as said, one after another: a failure's
 * words, or `null` for a page that opened. */
function ending(...ends: (string | null)[]): {
  page: Pick<Page, "goto">;
  asked: () => number;
} {
  let asked = 0;
  const page: Pick<Page, "goto"> = {
    goto: () => {
      const end = ends[asked];
      asked += 1;
      return end === null || end === undefined
        ? Promise.resolve(null)
        : Promise.reject(new Error(end));
    },
  };
  patient(page);
  return { page, asked: () => asked };
}
const LOST = "page.goto: WebKit encountered an internal error";

test("a navigation Safari's engine lost is asked for once more: it opens then, a second loss is the journey's, and no other failure is asked again", async () => {
  const opened = ending(LOST, null);
  await expect(opened.page.goto("/")).resolves.toBeNull();
  expect(opened.asked()).toBe(2);

  const lostTwice = ending(LOST, LOST, null);
  await expect(lostTwice.page.goto("/")).rejects.toThrow(LOST);
  expect(lostTwice.asked()).toBe(2);

  const refused = ending("page.goto: net::ERR_CONNECTION_REFUSED", null);
  await expect(refused.page.goto("/")).rejects.toThrow(/REFUSED/);
  expect(refused.asked()).toBe(1);

  const fine = ending(null);
  await expect(fine.page.goto("/")).resolves.toBeNull();
  expect(fine.asked()).toBe(1);
});

test("every page of a journey asks so: its first, and one opened later", async ({
  page,
  context,
}) => {
  // The page's own `goto` over the driver's: what `patient` leaves.
  expect(Object.hasOwn(page, "goto")).toBe(true);
  expect(Object.hasOwn(await context.newPage(), "goto")).toBe(true);
});
