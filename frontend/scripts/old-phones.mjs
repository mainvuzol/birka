/**
 * Makes eslint.old-phones.js (and its .d.ts): the web's names the code must
 * not use before a check, because an engine the app is served to lacks them
 * (2026-12-27; an Android web view of 95 took `inert` and did nothing by it).
 *
 * Read: MDN's browser-compat-data, by its public lookup — three answers, the
 * first of some 15 MB — and the project's own compiler, which says which of
 * those names the code could use at all. Nothing of MDN's is kept but the
 * versions. The floor is the build's own (`target` in vite.config.ts):
 * Chrome 93 and iOS 15.4, move all three together. A Mini App runs in a web
 * view, so Android's and iOS's are asked beside the browsers; what only a
 * desktop browser lacks (touch) is no loss to a phone.
 *
 * Run when the floor moves, or to take in a newer compiler or MDN's later
 * word; then read the difference, and the lint, as any change:
 *
 *   node scripts/old-phones.mjs
 */
import { writeFileSync } from "node:fs";
import ts from "typescript";

const LOOKUP = "https://bcd.developer.mozilla.org/bcd/api/v0/current/";
// The floor, said once: the lists carry it to the lint's words, and a journey
// holds `target` in vite.config.ts to it.
const CHROME = 93;
const IOS = [15, 4];
const FLOOR = {
  webview_android: [CHROME, 0],
  chrome_android: [CHROME, 0],
  safari_ios: IOS,
  webview_ios: IOS,
};
// One object of each, reached by its name: their members are said exactly.
const SINGLE = {
  Navigator: ["navigator"],
  Document: ["document"],
  Window: ["window", "globalThis", "self"],
  Screen: ["screen"],
  Performance: ["performance"],
  History: ["history"],
  Location: ["location"],
  Crypto: ["crypto"],
};
// Whose members and events are looked at: the page's own, and what a page of
// forms and lists reaches for. Sound, video, 3D, payments, devices and
// workers are not: the way to them is through a global said here anyway.
const NEAR = new RegExp(
  "^(Element|HTML(?!Media|Video|Audio|Track)\\w*Element|SVGElement|Document|DocumentFragment|ShadowRoot|Node|" +
    "EventTarget|Event|UIEvent|MouseEvent|PointerEvent|KeyboardEvent|InputEvent|FocusEvent|" +
    "AbortSignal|AbortController|Blob|File|FileReader|Response|Request|Headers|URL|URLSearchParams|" +
    "FormData|Selection|Range|Clipboard|ClipboardItem|ReadableStream|WritableStream|TransformStream|" +
    "CSSStyleSheet|CSSStyleDeclaration|IntersectionObserver|IntersectionObserverEntry|ResizeObserver|" +
    "ResizeObserverEntry|MutationObserver|Animation|KeyframeEffect|VisualViewport|Storage|StorageManager|" +
    "DataTransfer|DOMTokenList|DOMRect|DOMRectReadOnly|MediaQueryList|Window|Navigator|Screen|" +
    "ScreenOrientation|Performance|PerformanceObserver|History|Location|Crypto|SubtleCrypto|" +
    "TextEncoder|TextDecoder|FontFace|FontFaceSet|XMLHttpRequest|WebSocket|BroadcastChannel|Lock|LockManager|" +
    "DOMException|CustomEvent|ErrorEvent|PromiseRejectionEvent|Text|CharacterData|" +
    "Array|String|Object|Promise|Map|Set|WeakMap|WeakSet|Intl|JSON|Math|Number|Date|RegExp|Error|Symbol|ArrayBuffer|TypedArray)$",
);
// The language's own, for a library's sake (the last list).
const OWN =
  /^(Array|String|Object|Promise|Map|Set|WeakMap|WeakSet|Intl(\.\w+)?|JSON|Math|Number|Date|RegExp|Error|Symbol|ArrayBuffer|TypedArray|Iterator|DataView)$/;
// A member's name alone says nothing of whose it is. These are the app's own
// words too, or any object's, and are told by whose they are (`owned`).
const OWN_WORDS = new Set(
  "role bytes command name estimate pseudo lang content width variant direction repeat check body values size reason font filter rel alpha switch capture blocking assign delay".split(
    " ",
  ),
);
// Events on their way out, which the same lists read as newly come.
const GOING = new Set(["unload"]);
// React's names for the same.
const JSX_EVENTS = { scrollend: "onScrollEnd", beforetoggle: "onBeforeToggle" };
const PLAIN = /^[A-Za-z_$][A-Za-z0-9_$]*$/;

async function read(part) {
  const answer = await fetch(`${LOOKUP}${part}.json`, {
    headers: { "User-Agent": "compat-lookup" },
  });
  if (!answer.ok) throw new Error(`${part}: ${String(answer.status)}`);
  return answer.json();
}

/** The first version that had it under its own name, without a flag: a part
 * of it counts. undefined: the browser is not spoken of. null: never. */
function since(compat, browser) {
  const said = compat.support[browser];
  if (said === undefined) return undefined;
  let best = null;
  for (const one of Array.isArray(said) ? said : [said]) {
    if (one.flags || one.prefix || one.alternative_name) continue;
    // Taken away, and so not had — but «in part until 18» is said the same
    // way, and that one has it.
    if (one.version_removed && !one.partial_implementation) continue;
    const version = one.version_added;
    if (version === false || version == null || version === "preview") continue;
    if (version === true) return [0, 0];
    const found = /^[^0-9]*([0-9]+)(?:\.([0-9]+))?/.exec(String(version));
    const at = [Number(found[1]), Number(found[2] ?? 0)];
    if (
      best === null ||
      at[0] < best[0] ||
      (at[0] === best[0] && at[1] < best[1])
    )
      best = at;
  }
  return best;
}

/** Where it is missing on the floor: browser → the version it came in, or
 * "no". */
function late(compat) {
  const out = {};
  for (const [browser, floor] of Object.entries(FLOOR)) {
    const at = since(compat, browser);
    if (at === undefined) continue;
    if (at === null) out[browser] = "no";
    else if (at[0] > floor[0] || (at[0] === floor[0] && at[1] > floor[1]))
      out[browser] = at[1]
        ? `${String(at[0])}.${String(at[1])}`
        : String(at[0]);
  }
  return out;
}

const newer = (a, b) => {
  const [x, y] = [a, b].map((v) => v.split(".").map(Number));
  return x[0] !== y[0] ? x[0] - y[0] : (x[1] ?? 0) - (y[1] ?? 0);
};

/** «Chrome 98», «iOS 16.4», «no Android web view». */
function said(where) {
  const parts = [];
  for (const [view, browser, engine] of [
    ["webview_android", "chrome_android", "Chrome"],
    ["webview_ios", "safari_ios", "iOS"],
  ]) {
    const both = [view, browser].filter((b) => b in where).map((b) => where[b]);
    if (both.length === 0) continue;
    const versions = both.filter((v) => v !== "no");
    // The browser has it, by now or always; the web view never.
    if (where[view] === "no" && where[browser] !== "no")
      parts.push(`no ${engine === "Chrome" ? "Android" : "iOS"} web view`);
    else if (versions.length === 0) parts.push(`no ${engine}`);
    else parts.push(`${engine} ${versions.sort(newer).at(-1)}`);
  }
  return parts.join(", ");
}

const standing = (compat) =>
  !compat.status?.deprecated && (compat.status?.standard_track ?? true);

async function gather() {
  const api = await read("api");
  const out = {
    version: api.__meta.version,
    api: {},
    events: {},
    there: new Set(),
    attributes: {},
    builtins: {},
  };
  for (const [name, node] of Object.entries(api.data)) {
    if (name.startsWith("__") || !node.__compat) continue;
    const top = late(node.__compat);
    const missing = Object.keys(top).length > 0;
    if (missing && standing(node.__compat)) out.api[name] = top;
    for (const [member, sub] of Object.entries(node)) {
      if (member.startsWith("__") || !sub.__compat) continue;
      const where = late(sub.__compat);
      if (member.endsWith("_event")) {
        if (NEAR.test(name) && standing(sub.__compat))
          (out.events[member.slice(0, -"_event".length)] ??= []).push(where);
        continue;
      }
      // Had by all: the name is not one engine's alone.
      if (Object.keys(where).length === 0) out.there.add(member);
      else if (!missing && standing(sub.__compat))
        out.api[`${name}.${member}`] = where;
    }
  }
  const attributes = await read("html.global_attributes");
  for (const [name, node] of Object.entries(attributes.data))
    if (node.__compat && Object.keys(late(node.__compat)).length > 0)
      out.attributes[name] = late(node.__compat);
  const own = (name, node, held) => {
    for (const [member, sub] of Object.entries(node)) {
      if (member.startsWith("__") || !sub.__compat) continue;
      const where = late(sub.__compat);
      const missing = Object.keys(where).length > 0;
      if (missing && !held && standing(sub.__compat))
        out.builtins[`${name}.${member}`] = where;
      else if (!missing) out.there.add(member);
      if (name === "Intl") own(`Intl.${member}`, sub, missing);
    }
  };
  const builtins = await read("javascript.builtins");
  for (const [name, node] of Object.entries(builtins.data))
    if (!name.startsWith("__"))
      own(
        name,
        node,
        !!node.__compat && Object.keys(late(node.__compat)).length > 0,
      );
  return out;
}

/** Which of the lines the project's compiler takes, by its own lib — or by
 * the newest, to tell a method of the thing from one of its kind. */
function compiles(lines, lib) {
  const own = ts.readConfigFile("tsconfig.json", ts.sys.readFile).config
    .compilerOptions;
  const { options } = ts.convertCompilerOptionsFromJson(
    {
      target: lib ? "ESNext" : own.target,
      lib: lib ?? own.lib,
      strict: true,
      skipLibCheck: true,
      noEmit: true,
      types: [],
    },
    ".",
  );
  const text = `${lines.join("\n")}\n`;
  const host = ts.createCompilerHost(options);
  const source = host.getSourceFile.bind(host);
  host.getSourceFile = (name, version) =>
    name === "probe.ts"
      ? ts.createSourceFile(name, text, version)
      : source(name, version);
  const exists = host.fileExists.bind(host);
  host.fileExists = (name) => name === "probe.ts" || exists(name);
  const program = ts.createProgram(["probe.ts"], options, host);
  const refused = new Set(
    ts
      .getPreEmitDiagnostics(program)
      .filter((one) => one.file?.fileName === "probe.ts")
      .map(
        (one) => one.file.getLineAndCharacterOfPosition(one.start ?? 0).line,
      ),
  );
  return lines.map((_, index) => !refused.has(index));
}

/** By what is missing, the names in one line of words: as the project's
 * formatter would lay it out. */
function block(title, rows) {
  const by = new Map();
  for (const [key, value] of Object.entries(rows)) {
    // A name of two objects: both said, one after the other.
    const note = [...new Set([value].flat())].sort().join("; ");
    by.set(note, [...(by.get(note) ?? []), key]);
  }
  const natural = (note) =>
    note
      .split(/(\d+)/)
      .map((part) =>
        /^\d+$/.test(part) ? part.padStart(6, "0") : part.toLowerCase(),
      )
      .join("");
  const out = [`export const ${title} = {`];
  for (const note of [...by.keys()].sort((a, b) =>
    natural(a) < natural(b) ? -1 : natural(a) > natural(b) ? 1 : 0,
  )) {
    const names = by
      .get(note)
      .sort((a, b) =>
        a.toLowerCase() < b.toLowerCase()
          ? -1
          : a.toLowerCase() > b.toLowerCase()
            ? 1
            : a < b
              ? -1
              : 1,
      )
      .join(" ");
    const line = `  ${JSON.stringify(note)}: ${JSON.stringify(names)},`;
    out.push(
      line.length <= 80
        ? line
        : `  ${JSON.stringify(note)}:\n    ${JSON.stringify(names)},`,
    );
  }
  out.push("};");
  return out.join("\n");
}

const data = await gather();
const OF = {
  Array: "Array<number>",
  Map: "Map<string, number>",
  Set: "Set<number>",
  WeakMap: "WeakMap<object, number>",
  WeakSet: "WeakSet<object>",
  Promise: "Promise<number>",
  TypedArray: "Uint8Array",
  Iterator: "Iterator<number>",
};
const asked = []; // [kind, key, line]
for (const key of Object.keys(data.api)) {
  if (!key.includes(".")) {
    asked.push(["global", key, `void (${key});`]);
    continue;
  }
  const owner = key.slice(0, key.indexOf("."));
  let member = key.slice(key.indexOf(".") + 1);
  if (member.endsWith("_static")) {
    member = member.slice(0, -"_static".length);
    if (PLAIN.test(member))
      asked.push([
        "static",
        `${owner}.${member}`,
        `void (${owner}.${member});`,
      ]);
  } else if (owner === member) {
    asked.push(["made", owner, `void (new ${owner}());`]);
  } else if (PLAIN.test(member)) {
    asked.push([
      "member",
      key,
      `void (null as unknown as ${owner}).${member};`,
    ]);
    if (owner === "Window") asked.push(["global", member, `void (${member});`]);
  }
}
const own = [];
for (const key of Object.keys(data.builtins)) {
  const owner = key.slice(0, key.lastIndexOf("."));
  const member = key.slice(key.lastIndexOf(".") + 1);
  if (!PLAIN.test(member) || owner.split(".").at(-1) === member) continue;
  const lines = [
    `void (${owner}.${member});`,
    `void (null as unknown as ${OF[owner] ?? owner}).${member};`,
  ];
  asked.push(["static", key, lines[0]], ["builtin", key, lines[1]]);
  own.push([key, ...lines]);
}
const taken = compiles(asked.map(([, , line]) => line));
// The language's own, whatever the project's lib says: a library is not
// compiled by it. Of its kind (`Object.groupBy`): the two said together. Of
// the thing (`[].findLast`): by its name, if the name is no one else's word —
// two words in one, and on nothing older.
const newest = compiles(
  own.flatMap(([, a, b]) => [a, b]),
  ["ESNext"],
);
const language = {};
own.forEach(([key], index) => {
  const owner = key.slice(0, key.lastIndexOf("."));
  const member = key.slice(key.lastIndexOf(".") + 1);
  const note = said(data.builtins[key]);
  if (!OWN.test(owner) || !note) return;
  const [ofKind, ofThing] = [newest[2 * index], newest[2 * index + 1]];
  if (ofKind && owner !== "TypedArray") language[key] = note;
  else if (
    (ofThing || !ofKind) &&
    /[a-z][A-Z]/.test(member) &&
    !data.there.has(member)
  )
    language[`.${member}`] = note;
});

const whereOf = (key, kind) => {
  if (kind === "builtin" || key in data.builtins) return data.builtins[key];
  if (kind === "global" && !(key in data.api)) return data.api[`Window.${key}`];
  if (kind === "static") return data.api[`${key}_static`];
  if (kind === "made") return data.api[`${key}.${key}`];
  return data.api[key];
};
const names = {};
const pairs = {};
const members = {};
const left = {};
const made = {};
asked.forEach(([kind, key], index) => {
  if (!taken[index]) return;
  const note = said(whereOf(key, kind));
  if (!note) return;
  const owner = key.slice(0, key.lastIndexOf("."));
  const member = key.slice(key.lastIndexOf(".") + 1);
  if (kind === "global") names[key] = note;
  else if (kind === "static") pairs[key] = note;
  else if (kind === "made") {
    // A newer thing made with `new` is its global, said above. Here: what
    // has long been there to be read, and only of late to be made
    // (`new CSSStyleSheet()`). «Never» is another matter — an element's own
    // class is made by no page — and is not said.
    if (NEAR.test(key) && !note.includes("no ")) made[key] = note;
  } else if (kind === "member" && owner in SINGLE) {
    for (const holder of SINGLE[owner]) pairs[`${holder}.${member}`] = note;
  } else if (!NEAR.test(owner.split(".")[0])) {
    // Not the page's own.
  } else if (data.there.has(member) || OWN_WORDS.has(member)) left[key] = note;
  else (members[member] ??= []).push(note);
});
for (const key of Object.keys(made)) if (key in names) delete made[key];

const events = {};
for (const [name, on] of Object.entries(data.events)) {
  if (GOING.has(name) || on.some((where) => Object.keys(where).length === 0))
    continue;
  // Of several objects: the latest of each engine, and «no» over any.
  const merged = {};
  for (const where of on)
    for (const [browser, version] of Object.entries(where))
      if (merged[browser] !== "no")
        merged[browser] =
          version === "no" || merged[browser] === undefined
            ? version
            : [merged[browser], version].sort(newer).at(-1);
  if (said(merged)) events[name] = said(merged);
}
// Of the attributes, those an element acts by: the rest are hints, lost
// without harm.
const attributes = {};
for (const name of ["inert", "popover"])
  if (data.attributes[name] && said(data.attributes[name]))
    attributes[name] = said(data.attributes[name]);
const reactEvents = Object.entries(JSX_EVENTS)
  .filter(([event]) => event in events)
  .map(([event, prop]) => `  ${prop}: ${JSON.stringify(event)},`);

const head = `// The web's names an engine the app is served to lacks: not to be used
// before a check for them. Made, not written — \`node scripts/old-phones.mjs\`
// — from MDN's browser-compat-data ${data.version} and the compiler's own lib: a
// name is here when the compiler would take it and Chrome ${String(CHROME)} (Android's web
// view and the browser) or iOS ${IOS.join(".")} does not have it. The floor is \`target\`
// in vite.config.ts; move both together.
//
// Each list: what is missing («Chrome 98»: not before it; «no Android web
// view»: in the browser, not in the web view a Mini App runs in), and the
// names under it, a space between them.
//
// \`names\`: globals. \`pairs\`: a member of a global, the two said together.
// \`members\`: a member by its name alone, where no engine has that name on
// anything else. \`events\`: what \`addEventListener\` would wait for in vain.
// \`attributes\`: what an element takes and does nothing by. \`made\`: what
// \`new\` cannot make there. \`owned\`: a member whose name is a common
// word, or is some other object's too — told by whose it is, the owner and
// the member said together: the lint asks the compiler for the owner's type
// (eslint.old-phones.rule.js).
//
// Looked at: the page's own objects and what a page of forms and lists
// reaches for. Not: sound, video, 3D, payments, devices, workers — the way
// to them is through a global said here.`;
const text = [
  head,
  `export const floor = { chrome: "${String(CHROME)}", ios: "${IOS.join(".")}" };`,
  block("names", names),
  block("pairs", pairs),
  block("members", members),
  block("events", events),
  block("attributes", attributes),
  `// React's names for those events.\nexport const reactEvents = {\n${reactEvents.join("\n")}\n};`,
  block("made", made),
  block("owned", left),
  `// The language's own newer methods. The compiler's ES2022 keeps them out of
// the app's code, and the lint has no need of them; nothing keeps them out
// of a library's, and the built files are read for these and for all the
// above (e2e/start.spec.ts). With a point before it: by its name, on
// anything.\n${block("language", language)}`,
].join("\n\n");
writeFileSync("eslint.old-phones.js", `${text}\n`);
const tables =
  "names pairs members events attributes reactEvents made owned language";
writeFileSync(
  "eslint.old-phones.d.ts",
  `// Made with eslint.old-phones.js, for the journey that reads the built\n// files by the same lists.\n${tables
    .split(" ")
    .map((table) => `export const ${table}: Record<string, string>;\n`)
    .join("")}export const floor: { chrome: string; ios: string };\n`,
);
console.log(
  [names, pairs, members, events, attributes, made, left, language]
    .map(
      (table, index) =>
        `${tables.split(" ").filter((name) => name !== "reactEvents")[index]} ${String(Object.keys(table).length)}`,
    )
    .join(", "),
);
