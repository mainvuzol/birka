// A member an engine served lacks, told by whose it is. Most such members
// are refused by their name alone (eslint.config.js); these are not, for the
// name is a common word, or some other object's too: `size` is a `Map`'s
// since ever and a `URLSearchParams`'s since Chrome 113. The compiler knows
// which, and this rule asks it.
//
// Refused: `owner.member` and `const { member } = owner`, where the owner's
// type is the web's own type of that name — not the app's, should it name a
// type of its own `Selection` — or one built on it: a `<div>` is an
// `Element`. Not looked at: an attribute written in JSX. `role` has been an
// attribute since ever; what came late is the property of that name.
import ts from "typescript";

/** @type {import("eslint").Rule.RuleModule} */
const memberOf = {
  meta: {
    type: "problem",
    // «Owner.member»: what to say.
    schema: [{ type: "object", additionalProperties: { type: "string" } }],
  },
  create(context) {
    /** @type {Map<string, Map<string, string>>} member → owner → message */
    const lacking = new Map();
    for (const [pair, message] of Object.entries(context.options[0] ?? {})) {
      const [owner = "", member = ""] = pair.split(".");
      if (!lacking.has(member)) lacking.set(member, new Map());
      lacking.get(member)?.set(owner, message);
    }
    const services = context.sourceCode.parserServices;
    if (!services?.program)
      throw new Error("old-phones/member-of needs the compiler's types.");
    const program = services.program;
    const checker = program.getTypeChecker();
    const ofTheWeb = (/** @type {ts.Symbol | undefined} */ symbol) =>
      symbol?.declarations?.some((declared) =>
        program.isSourceFileDefaultLibrary(declared.getSourceFile()),
      ) ?? false;

    /** A type taken apart: each thing a value of it may be. */
    function parts(
      /** @type {ts.Type} */ type,
      /** @type {Set<ts.Type>} */ out = new Set(),
    ) {
      if (out.has(type)) return out;
      if (type.isUnionOrIntersection())
        for (const part of type.types) parts(part, out);
      else if (type.isTypeParameter()) {
        const limit = checker.getBaseConstraintOfType(type);
        if (limit) parts(limit, out);
      } else out.add(type);
      return out;
    }

    /** The web's own types a type is: itself, and all it is built on. */
    function owners(
      /** @type {ts.Type} */ type,
      /** @type {Set<string>} */ out = new Set(),
      /** @type {Set<ts.Symbol>} */ seen = new Set(),
    ) {
      const symbol = type.getSymbol();
      if (!symbol || seen.has(symbol)) return out;
      seen.add(symbol);
      if (ofTheWeb(symbol)) out.add(symbol.getName());
      if (symbol.flags & (ts.SymbolFlags.Class | ts.SymbolFlags.Interface)) {
        const declared = checker.getDeclaredTypeOfSymbol(symbol);
        if (declared.isClassOrInterface())
          for (const base of checker.getBaseTypes(declared))
            owners(base, out, seen);
      }
      return out;
    }

    /** What to say of `member` on a value of the type `node` has, if any. */
    function refused(
      /** @type {import("estree").Node} */ node,
      /** @type {string} */ member,
    ) {
      const by = lacking.get(member);
      if (!by) return undefined;
      for (const part of parts(services.getTypeAtLocation(node)))
        for (const owner of owners(part))
          if (by.has(owner)) return by.get(owner);
      return undefined;
    }

    const named = (
      /** @type {import("estree").Node} */ key,
      /** @type {boolean} */ computed,
    ) =>
      !computed && key.type === "Identifier"
        ? key.name
        : key.type === "Literal" && typeof key.value === "string"
          ? key.value
          : undefined;

    return {
      MemberExpression(node) {
        const member = named(node.property, node.computed);
        const message =
          member === undefined ? undefined : refused(node.object, member);
        if (message) context.report({ node: node.property, message });
      },
      ObjectPattern(node) {
        for (const property of node.properties) {
          if (property.type !== "Property") continue;
          const member = named(property.key, property.computed);
          const message =
            member === undefined ? undefined : refused(node, member);
          if (message) context.report({ node: property.key, message });
        }
      },
    };
  },
};

export default { rules: { "member-of": memberOf } };
