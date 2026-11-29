// One order inside the backend. Each version is just a different view of it.
export type Order = { id: number; dish: string; plates: number; totalKobo: number };

export function toV1(o: Order) {
  return { id: o.id, dish: o.dish, plates: o.plates, price: o.totalKobo / 100 }; // naira, as v1 always sent it
}

export function toV2(o: Order) {
  return { id: o.id, items: [{ dish: o.dish, plates: o.plates }], total: { amount: o.totalKobo, currency: "NGN" } };
}

export const V1_DEPRECATED = new Date("2026-12-01T00:00:00Z");
export const V1_SUNSET = new Date("2027-06-30T23:59:59Z");

// Headers that tell every v1 caller, on every response, that v1 is going and where to go.
export function versionHeaders(version: "v1" | "v2"): Record<string, string> {
  if (version === "v2") return {};
  return {
    Deprecation: `@${V1_DEPRECATED.getTime() / 1000}`, // RFC 9745: seconds since 1970
    Sunset: V1_SUNSET.toUTCString(), // RFC 8594: after this, v1 may stop answering
    Link: '</v2/orders>; rel="successor-version"',
  };
}

// "/v1/orders/7" -> { version: "v1", path: "/orders/7" }. Anything else isn't a versioned route.
export function splitVersion(pathname: string): { version: "v1" | "v2"; path: string } | null {
  const m = pathname.match(/^\/(v1|v2)(\/.*)$/);
  return m ? { version: m[1] as "v1" | "v2", path: m[2] } : null;
}

// You can't retire v1 until you know who still calls it: count v1 calls per API key.
export const v1Callers = new Map<string, number>();
export function recordCall(version: "v1" | "v2", apiKey: string): void {
  if (version === "v1") v1Callers.set(apiKey, (v1Callers.get(apiKey) ?? 0) + 1);
}
