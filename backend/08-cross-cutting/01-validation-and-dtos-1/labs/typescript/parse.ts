export type FieldError = { field: string; message: string };
export type Result<T> = { ok: true; value: T } | { ok: false; errors: FieldError[] };

export const PRICES_KOBO = { jollof: 150_000, egusi: 200_000, suya: 120_000, "pounded yam": 250_000, dodo: 50_000 };
export type Dish = keyof typeof PRICES_KOBO;
export type NewOrder = { dish: Dish; plates: number; deliverAt?: Date; note?: string };
const FIELDS = ["dish", "plates", "deliverAt", "note"];

// Turn whatever arrived into a NewOrder, or into a list of everything wrong with it. Code after this point
// takes a NewOrder, so it can't be handed anything that skipped these checks.
export function parseOrder(input: unknown, now: Date, unknownFields: "reject" | "ignore" = "reject"): Result<NewOrder> {
  if (typeof input !== "object" || input === null || Array.isArray(input))
    return { ok: false, errors: [{ field: "", message: "must be a JSON object" }] };
  const b = input as Record<string, unknown>;
  const errors: FieldError[] = [];
  const bad = (field: string, message: string) => errors.push({ field, message });

  const dish = typeof b.dish === "string" ? b.dish.trim().toLowerCase() : "";   // " Jollof " is jollof
  if (!Object.hasOwn(PRICES_KOBO, dish)) bad("dish", `must be one of: ${Object.keys(PRICES_KOBO).join(", ")}`);
  const plates = b.plates;
  if (typeof plates !== "number" || !Number.isInteger(plates) || plates < 1 || plates > 20)
    bad("plates", "must be a whole number from 1 to 20");
  let deliverAt: Date | undefined;
  if (b.deliverAt !== undefined) {
    deliverAt = new Date(typeof b.deliverAt === "string" ? b.deliverAt : NaN);
    if (Number.isNaN(deliverAt.getTime())) bad("deliverAt", "must be a date and time, like 2026-12-01T13:00:00+01:00");
    else if (deliverAt <= now) bad("deliverAt", "must be in the future");
  }
  if (b.note !== undefined && (typeof b.note !== "string" || b.note.length > 200)) bad("note", "must be text of at most 200 characters");
  if (unknownFields === "reject") for (const k of Object.keys(b)) if (!FIELDS.includes(k)) bad(k, "is not a field of an order");

  if (errors.length) return { ok: false, errors };
  const order: NewOrder = { dish: dish as Dish, plates: plates as number };   // only the fields we name are copied
  if (deliverAt) order.deliverAt = deliverAt;
  if (typeof b.note === "string") order.note = b.note;
  return { ok: true, value: order };
}

export const totalKobo = (o: NewOrder) => PRICES_KOBO[o.dish] * o.plates;
