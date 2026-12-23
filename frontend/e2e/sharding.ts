// Splits the journeys into parts by file, for CI's parallel e2e jobs.
//
// `BIRKA_E2E_SHARD=I/N npx playwright test` runs the spec files that fall to
// part I of N (playwright.config.ts reads it). Each part is its own job, with
// its own PostgreSQL, seed and API, so a part's journeys see only what the
// seed made and what the part's own journeys did before them, in the same
// alphabetical order as a whole run. Every part reads the same weights
// (durations.json: seconds per file, measured on CI's runner) and hands files
// out by the same rule — the heaviest first, to the lightest part so far, a
// tie to the lower part — so the N parts of one commit run every spec file
// exactly once. A file never splits.
//
// A file with no weight yet (a new one) weighs what the weighed files do on
// the median. Files that lean on what another file's journeys leave in the
// database go together, as one, into one part (TOGETHER).
//
// Refresh the weights from JSON reports (PLAYWRIGHT_JSON_OUTPUT_NAME=… with
// --reporter=json; CI keeps one per part, and each part ends its log with
// its own files' seconds), and see the parts of N. One runner is up to a
// third slower than another, so take several runs' mean:
//
//   node e2e/sharding.ts report-1.json report-2.json … > e2e/durations.json
//   node e2e/sharding.ts --check 4

import { existsSync, readFileSync, readdirSync } from "node:fs";
import { basename, dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));

/** Files that must share a part: a later one reads what an earlier one left. */
export const TOGETHER: readonly (readonly string[])[] = [];

export function specFiles(): string[] {
  return readdirSync(here)
    .filter((name) => name.endsWith(".spec.ts"))
    .sort();
}

export function parse(value: string): [number, number] {
  const match = /^(\d+)\/(\d+)$/.exec(value);
  const current = Number(match?.[1]);
  const total = Number(match?.[2]);
  if (!match || current < 1 || current > total)
    throw new Error(
      `BIRKA_E2E_SHARD takes I/N, such as 2/4, with I from 1 to N, not «${value}»`,
    );
  return [current, total];
}

/** The part (0-based) each spec file falls to. */
export function assign(
  files: readonly string[],
  weights: Readonly<Record<string, number>>,
  total: number,
  together: readonly (readonly string[])[] = TOGETHER,
): Map<string, number> {
  const known = files
    .map((name) => weights[name])
    .filter((w): w is number => w !== undefined);
  known.sort((a, b) => a - b);
  const median = known.length
    ? (known[Math.floor((known.length - 1) / 2)] ?? 1)
    : 1;
  const weight = (name: string): number => weights[name] ?? median;
  const units: string[][] = [];
  const grouped = new Set<string>();
  for (const group of together) {
    const present = group.filter((name) => files.includes(name));
    if (present.length) units.push(present);
    present.forEach((name) => grouped.add(name));
  }
  for (const name of files) if (!grouped.has(name)) units.push([name]);
  const unitWeight = (unit: string[]): number =>
    unit.reduce((sum, name) => sum + weight(name), 0);
  // By code point, never by locale: every runner must split alike.
  const first = (unit: string[]): string => unit[0] ?? "";
  units.sort(
    (a, b) =>
      unitWeight(b) - unitWeight(a) ||
      (first(a) < first(b) ? -1 : first(a) > first(b) ? 1 : 0),
  );
  const loads = new Array<number>(total).fill(0);
  const parts = new Map<string, number>();
  for (const unit of units) {
    let part = 0;
    for (let index = 1; index < total; index++)
      if ((loads[index] ?? 0) < (loads[part] ?? 0)) part = index;
    unit.forEach((name) => parts.set(name, part));
    loads[part] = (loads[part] ?? 0) + unitWeight(unit);
  }
  return parts;
}

/** durations.json; none yet, every file weighs the same. */
export function readWeights(): Record<string, number> {
  const path = join(here, "durations.json");
  if (!existsSync(path)) return {};
  return JSON.parse(readFileSync(path, "utf8")) as Record<string, number>;
}

/** testMatch for part I of N: each of its files, matched by its whole name. */
export function shardMatch(value: string): RegExp[] {
  const [current, total] = parse(value);
  const parts = assign(specFiles(), readWeights(), total);
  return [...parts]
    .filter(([, part]) => part === current - 1)
    .map(
      ([name]) =>
        new RegExp(`[\\\\/]${name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}$`),
    );
}

interface Report {
  suites?: Suite[];
}
interface Suite {
  file?: string;
  suites?: Suite[];
  specs?: { tests: { results: { duration: number }[] }[] }[];
}

/** Seconds per spec file, summed from Playwright JSON reports. */
export function durations(reports: Report[]): Record<string, number> {
  const ms: Record<string, number> = {};
  const walk = (suite: Suite, file: string): void => {
    for (const spec of suite.specs ?? [])
      for (const test of spec.tests)
        for (const result of test.results)
          ms[file] = (ms[file] ?? 0) + result.duration;
    for (const inner of suite.suites ?? []) walk(inner, file);
  };
  for (const report of reports)
    for (const suite of report.suites ?? [])
      walk(suite, basename(suite.file ?? ""));
  return Object.fromEntries(
    Object.keys(ms)
      .sort()
      .map((file) => [file, Math.round((ms[file] ?? 0) / 100) / 10]),
  );
}

/** The parts of N as CI runs them; refused if TOGETHER names a file that is gone. */
export function check(total: number): string {
  const files = specFiles();
  const gone = TOGETHER.flat().filter((name) => !files.includes(name));
  if (gone.length)
    throw new Error(
      `TOGETHER names spec files that are not in e2e/: ${gone.join(", ")}`,
    );
  const weights = readWeights();
  const parts = assign(files, weights, total);
  const lines: string[] = [];
  for (let part = 0; part < total; part++) {
    const own = files.filter((name) => parts.get(name) === part);
    const seconds = own.reduce((sum, name) => sum + (weights[name] ?? 0), 0);
    lines.push(
      `part ${String(part + 1)}/${String(total)}: ${String(own.length)} files, ${String(Math.round(seconds))} s weighed`,
    );
    lines.push(
      ...own.map(
        (name) =>
          `  ${name}${weights[name] === undefined ? " (no weight yet)" : ""}`,
      ),
    );
  }
  return lines.join("\n");
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const [first, second] = process.argv.slice(2);
  if (first === "--check") {
    process.stdout.write(`${check(Number(second))}\n`);
  } else {
    const reports = process.argv
      .slice(2)
      .map((path) => JSON.parse(readFileSync(path, "utf8")) as Report);
    process.stdout.write(`${JSON.stringify(durations(reports), null, 1)}\n`);
  }
}
