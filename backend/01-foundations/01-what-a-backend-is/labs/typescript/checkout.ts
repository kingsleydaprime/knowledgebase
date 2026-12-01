// The menu lives on the server, in naira per plate. The app may show the same prices, but these are the ones that count.
export const MENU = new Map([["jollof", 1500], ["egusi", 2000], ["puff-puff", 300]]);

export type Line = { dish: string; plates: number };

// The first way, for comparison: charge whatever total the app sent.
export function checkoutTrusting(body: { lines: Line[]; total: number }) {
  return { charged: body.total };
}

// The careful way: read only the dishes and plates, check every line, and work the total out from the server's menu.
// Any total the app sent is ignored, because anyone can send any total.
export function checkout(body: unknown): { charged: number } | { errors: string[] } {
  const lines = (body as { lines?: unknown })?.lines;
  if (!Array.isArray(lines) || lines.length === 0) return { errors: ["lines must be a list with at least one dish"] };
  const errors: string[] = [];
  let charged = 0;
  for (const [i, line] of lines.entries()) {
    const { dish, plates } = (line ?? {}) as Partial<Line>;
    const price = typeof dish === "string" ? MENU.get(dish) : undefined;
    if (price === undefined) errors.push(`line ${i + 1}: no dish called ${String(dish)}`);
    if (typeof plates !== "number" || !Number.isInteger(plates) || plates < 1 || plates > 20) {
      errors.push(`line ${i + 1}: plates must be a whole number from 1 to 20`);
    }
    if (price !== undefined && typeof plates === "number") charged += price * plates;
  }
  return errors.length > 0 ? { errors } : { charged };
}
