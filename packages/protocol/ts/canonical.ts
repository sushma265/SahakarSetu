export type Json = null | boolean | number | string | Json[] | { [k: string]: Json };

/** Canonical JSON: sorted keys, no whitespace, integers only. Matches the Python reference byte-for-byte. */
export function canonical(o: unknown): string {
  if (o === null) return "null";
  switch (typeof o) {
    case "boolean": return o ? "true" : "false";
    case "number":
      if (!Number.isInteger(o)) throw new Error("floats are not allowed in signed JSON");
      return String(o);
    case "string": return JSON.stringify(o);
    case "object":
      if (Array.isArray(o)) return "[" + o.map(canonical).join(",") + "]";
      return "{" + Object.keys(o as object).sort().map(k => JSON.stringify(k) + ":" + canonical((o as any)[k])).join(",") + "}";
    default: throw new Error("unsupported type " + typeof o);
  }
}
