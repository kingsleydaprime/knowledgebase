// Mama Put's pricing rules, kept pure: no database, no HTTP, no clock, no network.
// Money is in kobo (₦1 = 100 kobo), so every amount is a whole number.
export const MENU: Record<string, number> = { jollof: 150_000, egusi: 200_000, "puff-puff": 30_000 };
export const DELIVERY_KOBO = 50_000;
export const FREE_DELIVERY_FROM = 500_000;

export type Line = { dish: string; plates: number };
export type Bill = { subtotal: number; discount: number; delivery: number; total: number };

export class UnknownDishError extends Error {}

export function subtotal(lines: Line[]): number {
  let sum = 0;
  for (const line of lines) {
    const price = MENU[line.dish];
    if (price === undefined) throw new UnknownDishError(`not on the menu: ${line.dish}`);
    sum += price * line.plates;
  }
  return sum;
}

// MAMA10 takes 10% off, rounded down to a whole kobo. Any other code takes nothing off.
export function discount(amount: number, code: string | null): number {
  return code === "MAMA10" ? Math.floor(amount / 10) : 0;
}

// Delivery is free when the food, after any discount, comes to ₦5,000 or more.
export function delivery(foodAfterDiscount: number): number {
  return foodAfterDiscount >= FREE_DELIVERY_FROM ? 0 : DELIVERY_KOBO;
}

export function bill(lines: Line[], code: string | null = null): Bill {
  const sub = subtotal(lines);
  const off = discount(sub, code);
  const fee = delivery(sub - off);
  return { subtotal: sub, discount: off, delivery: fee, total: sub - off + fee };
}
