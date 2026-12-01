import { test } from "node:test";
import assert from "node:assert/strict";
import { parseOrder, PRICES_KOBO, totalKobo } from "./parse.ts";

const report = (s: string) => console.log(`  # ${s}`);
const now = new Date("2026-12-01T11:00:00Z");                         // 12:00 in Lagos

// REST Resources 2's validator: it says yes or no, and leaves the body as it was.
function validateOrder(body: any): string[] {
  const errors: string[] = [];
  if (typeof body?.dish !== "string" || body.dish.trim() === "") errors.push("dish");
  if (!Number.isInteger(body?.plates) || body.plates < 1 || body.plates > 20) errors.push("plates");
  return errors;
}

test("a good order becomes a typed NewOrder", () => {
  const r = parseOrder({ dish: "jollof", plates: 2, deliverAt: "2026-12-01T13:00:00+01:00" }, now);
  assert.ok(r.ok);
  report(`parsed: ${JSON.stringify(r.value)}`);
  assert.equal(r.value.deliverAt?.toISOString(), "2026-12-01T12:00:00.000Z");
});

test("every mistake is reported at once", () => {
  const r = parseOrder({ dish: "", plates: 0, deliverAt: "2026-12-01T09:00:00+01:00", tip: 500 }, now);
  assert.ok(!r.ok);
  report(`${r.errors.length} errors: ${r.errors.map((e) => `${e.field} ${e.message}`).join("; ")}`);
  assert.deepEqual(r.errors.map((e) => e.field), ["dish", "plates", "deliverAt", "tip"]);
});

test("validated, the body still holds ' Jollof '; parsed, it holds jollof", () => {
  const body = { dish: " Jollof ", plates: 2 };
  const passed = validateOrder(body).length === 0;
  const validatedTotal = (PRICES_KOBO as any)[body.dish] * body.plates;   // the service trusts the validated body
  const parsed = parseOrder(body, now);
  assert.ok(parsed.ok);
  report(`validator said ok: ${passed}; total from the validated body: ${validatedTotal}; from the parsed order: ${totalKobo(parsed.value)} kobo`);
  assert.ok(passed);
  assert.ok(Number.isNaN(validatedTotal));
  assert.equal(totalKobo(parsed.value), 300_000);
});

test("unknown fields: rejected, or ignored, but never copied", () => {
  const body = { dish: "suya", plates: 1, isPaid: true };
  const strict = parseOrder(body, now, "reject");
  const lenient = parseOrder(body, now, "ignore");
  report(`reject: ${strict.ok ? "accepted" : strict.errors[0].field + " " + strict.errors[0].message}; ignore: ${lenient.ok ? JSON.stringify(lenient.value) : "refused"}`);
  assert.ok(!strict.ok);
  assert.ok(lenient.ok && !("isPaid" in lenient.value));
});

test("things that aren't an object at all", () => {
  for (const input of [null, [], "jollof", 42]) {
    const r = parseOrder(input, now);
    assert.ok(!r.ok && r.errors[0].message === "must be a JSON object");
  }
  const r = parseOrder({ dish: "jollof", plates: "2" }, now);
  const sneaky = parseOrder({ dish: "toString", plates: 1 }, now);     // a key every object has, but not a dish
  report(`plates "2" (text): ${r.ok ? "accepted" : r.errors[0].message}; dish "toString": ${sneaky.ok ? "accepted" : "refused"}`);
  assert.ok(!r.ok);
  assert.ok(!sneaky.ok);
});
