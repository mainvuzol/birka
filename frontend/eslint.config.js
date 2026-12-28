import js from "@eslint/js";
import tseslint from "typescript-eslint";
import * as lacks from "./eslint.old-phones.js";
import oldPhones from "./eslint.old-phones.rule.js";

// What an engine served lacks (eslint.old-phones.js), a name and what is
// missing at a time.
const each = (table) =>
  Object.entries(table).flatMap(([missing, list]) =>
    list.split(" ").map((name) => [name, missing]),
  );
const lacking = (what, missing) =>
  `${what}: not on every phone served (${missing}; the floor is Chrome ${lacks.floor.chrome} and iOS ${lacks.floor.ios}). Check for it before it is used, as shared/timeout.ts does, and let that one line off by name, with the reason.`;
// The same in the tree's own words: an event waited for, an attribute set,
// a thing made.
const lackingSyntax = [
  ...each(lacks.events).map(([event, missing]) => ({
    selector: `CallExpression[callee.property.name=/^(add|remove)EventListener$/] > Literal.arguments:first-child[value="${event}"]`,
    message: lacking(`The event «${event}»`, missing),
  })),
  ...Object.entries(lacks.reactEvents).map(([prop, event]) => ({
    selector: `JSXAttribute[name.name="${prop}"]`,
    message: lacking(
      `The event «${event}»`,
      each(lacks.events).find(([name]) => name === event)?.[1] ?? "",
    ),
  })),
  // An attribute an engine takes and does nothing by: `inert` held nothing
  // back on an Android web view of 95 (2026-12-26). `popover`'s two
  // companions go with it.
  ...each(lacks.attributes).flatMap(([attribute, missing]) => [
    {
      selector: `JSXAttribute[name.name=/^${attribute}(Target|TargetAction)?$/]`,
      message: lacking(`The attribute «${attribute}»`, missing),
    },
    {
      selector: `CallExpression[callee.property.name=/^(set|toggle)Attribute$/] > Literal.arguments:first-child[value="${attribute}"]`,
      message: lacking(`The attribute «${attribute}»`, missing),
    },
  ]),
  ...each(lacks.made).map(([made, missing]) => ({
    selector: `NewExpression[callee.name="${made}"]`,
    message: lacking(`new ${made}()`, missing),
  })),
];

export default tseslint.config(
  { ignores: ["dist", "node_modules"] },
  // A line let off that had nothing to be let off: an error. A rule that
  // stops seeing what it was written for is found so — src/shared/
  // old-phones.proof.tsx stands on it.
  { linterOptions: { reportUnusedDisableDirectives: "error" } },
  js.configs.recommended,
  {
    // Read by the phones that cannot read the bundle: a script as it stood
    // before 2015, nothing newer parsed.
    files: ["src/start.js"],
    languageOptions: {
      ecmaVersion: 5,
      sourceType: "script",
      globals: {
        document: "readonly",
        location: "readonly",
        navigator: "readonly",
        PerformanceObserver: "readonly",
        window: "readonly",
      },
    },
  },
  {
    // Run by hand, by Node: what the phones lack is read from MDN there.
    files: ["scripts/**/*.mjs"],
    languageOptions: { globals: { console: "readonly", fetch: "readonly" } },
  },
  {
    files: ["**/*.{ts,tsx}"],
    extends: [...tseslint.configs.strictTypeChecked],
    languageOptions: {
      parserOptions: { project: ["./tsconfig.eslint.json"], tsconfigRootDir: import.meta.dirname },
    },
    rules: {
      // `any` hides exactly the API-shape mistakes this client must not make.
      "@typescript-eslint/no-explicit-any": "error",
    },
  },
  {
    // Newer than the oldest phones served (`target` in vite.config.ts), or
    // never in the web view a Mini App runs in. The compiler's own ES2022
    // keeps the language's newer methods out; of the web's the compiler
    // knows every one, whatever its age, and these lists stand in for it
    // (eslint.old-phones.js, made from MDN's data). A member is known by its
    // name alone; a name that is anyone's word — `size`, `reason`, `role` —
    // is told by whose it is, and the compiler is asked (the list `owned`,
    // eslint.old-phones.rule.js).
    files: ["src/**/*.{ts,tsx}"],
    plugins: { "old-phones": oldPhones },
    rules: {
      "old-phones/member-of": [
        "error",
        Object.fromEntries(
          each(lacks.owned).map(([pair, missing]) => [
            pair,
            lacking(pair, missing),
          ]),
        ),
      ],
      "no-restricted-globals": [
        "error",
        ...each(lacks.names).map(([name, missing]) => ({
          name,
          message: lacking(name, missing),
        })),
      ],
      "no-restricted-properties": [
        "error",
        ...each(lacks.pairs).map(([pair, missing]) => ({
          object: pair.split(".")[0],
          property: pair.split(".")[1],
          message: lacking(pair, missing),
        })),
        ...each(lacks.names).flatMap(([name, missing]) =>
          ["window", "globalThis", "self"].map((object) => ({
            object,
            property: name,
            message: lacking(name, missing),
          })),
        ),
        ...each(lacks.members).map(([property, missing]) => ({
          property,
          message: lacking(`.${property}`, missing),
        })),
        ...each(lacks.events).map(([event, missing]) => ({
          property: `on${event}`,
          message: lacking(`The event «${event}»`, missing),
        })),
      ],
      "no-restricted-syntax": ["error", ...lackingSyntax],
    },
  },
  {
    // A read that failed is drawn by the shared `Unread` alone — a
    // warning's plate and «Спробувати ще раз» — never a bare alert, which
    // is a refusal's red (audit after stage 2, frame P1-2). It sees
    // `role="alert"` written as a string holding a `readText(` call at any
    // depth; not `role={"alert"}`, nor a text read into a name first.
    // A status is the shared `Sticker` alone, its glyph brought by its
    // meaning (frame P1-5): no class `sticker` or `badge` written in a
    // `className`, as a string or in a template. Each of the two shared
    // components is let off both: neither draws the other's.
    files: ["src/**/*.tsx"],
    ignores: ["src/shared/Unread.tsx", "src/shared/Sticker.tsx"],
    rules: {
      // One rule holds one list: what the phones lack is said again here,
      // or this list would take its place.
      "no-restricted-syntax": [
        "error",
        ...lackingSyntax,
        {
          selector:
            'JSXElement:has(> JSXOpeningElement:has(JSXAttribute[name.name="role"][value.value="alert"])):has(CallExpression[callee.name="readText"])',
          message:
            "A read that failed is the shared Unread's plate, never a bare alert (frame P1-2).",
        },
        {
          selector:
            'JSXAttribute[name.name="className"] Literal[value=/(^|\\s)(sticker|badge)(\\s|$)/]',
          message:
            "A status is the shared Sticker, its glyph brought by its tone (frame P1-5).",
        },
        {
          selector:
            'JSXAttribute[name.name="className"] TemplateElement[value.raw=/(^|\\s)(sticker|badge)(\\s|$)/]',
          message:
            "A status is the shared Sticker, its glyph brought by its tone (frame P1-5).",
        },
        {
          // A field's Enter key says what it does (spec §6.3; audit
          // 2026-11-13, frame P2-5 p. 1): «next», «done», «search» on one
          // line, «enter» on several. Choices, a date, a file, a hidden
          // value and the app's own keypad (inputMode none) bring no
          // keyboard of their own.
          selector:
            'JSXOpeningElement[name.name=/^(input|textarea)$/]:not(:has(JSXAttribute[name.name="enterKeyHint"])):not(:has(JSXAttribute[name.name="type"][value.value=/^(radio|checkbox|date|file|hidden)$/])):not(:has(JSXAttribute[name.name="inputMode"][value.value="none"]))',
          message:
            "A field says what its Enter does: enterKeyHint «next», «done», «search», or «enter» for several lines (frame P2-5).",
        },
      ],
    },
  },
  {
    files: ["e2e/**/*.spec.ts"],
    rules: {
      "no-restricted-imports": [
        "error",
        {
          paths: [
            {
              name: "@playwright/test",
              importNames: ["test"],
              message:
                "Import test from ./fixtures: it lets route handlers answer before the page closes.",
            },
          ],
        },
      ],
    },
  },
);
