import { test } from "node:test";
import assert from "node:assert/strict";
import { bill, discount, UnknownDishError } from "./pricing.ts";

const report = (s: string) => console.log(`  # ${s}`);
const naira = (kobo: number) => `₦${(kobo / 100).toLocaleString("en-NG")}`;

test("2 jollof: ₦3,000 of food plus ₦500 delivery", () => {
  const b = bill([{ dish: "jollof", plates: 2 }]);
  report(`2 jollof: ${naira(b.total)}`);
  assert.deepEqual(b, { subtotal: 300_000, discount: 0, delivery: 50_000, total: 350_000 });
});

test("₦5,000 of food is delivered free", () => {
  const b = bill([{ dish: "jollof", plates: 2 }, { dish: "egusi", plates: 1 }]);
  assert.deepEqual(b, { subtotal: 500_000, discount: 0, delivery: 0, total: 500_000 });
});

test("a discount that drops the food under ₦5,000 brings the delivery fee back", () => {
  const b = bill([{ dish: "jollof", plates: 2 }, { dish: "egusi", plates: 1 }], "MAMA10");
  report(`with MAMA10: food ${naira(b.subtotal - b.discount)}, delivery ${naira(b.delivery)}, total ${naira(b.total)}`);
  assert.deepEqual(b, { subtotal: 500_000, discount: 50_000, delivery: 50_000, total: 500_000 });
});

test("10% is rounded down to a whole kobo, and an unknown code takes nothing off", () => {
  assert.equal(discount(123_457, "MAMA10"), 12_345);
  assert.equal(discount(300_000, "FREEFOOD"), 0);
});

test("a dish that isn't on the menu is refused", () => {
  assert.throws(() => bill([{ dish: "pizza", plates: 1 }]), UnknownDishError);
});
