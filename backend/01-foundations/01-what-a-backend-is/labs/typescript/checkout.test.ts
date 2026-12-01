import { test } from "node:test";
import assert from "node:assert/strict";
import { checkout, checkoutTrusting } from "./checkout.ts";

const report = (s: string) => console.log(`  # ${s}`);

test("the app adds up honestly: both ways charge the same", () => {
  const body = { lines: [{ dish: "jollof", plates: 2 }, { dish: "puff-puff", plates: 3 }], total: 3900 };
  assert.deepEqual(checkoutTrusting(body), { charged: 3900 });
  assert.deepEqual(checkout(body), { charged: 3900 }); // 2 × 1500 + 3 × 300
});

test("someone edits the request: the trusting server charges ₦1 for two plates of jollof", () => {
  const edited = { lines: [{ dish: "jollof", plates: 2 }], total: 1 }; // sent with curl, not the app
  report(`trusting: ${JSON.stringify(checkoutTrusting(edited))}, careful: ${JSON.stringify(checkout(edited))}`);
  assert.deepEqual(checkoutTrusting(edited), { charged: 1 });
  assert.deepEqual(checkout(edited), { charged: 3000 }); // the total the app sent is never read
});

test("negative plates would be a refund: the careful server refuses them", () => {
  const sneaky = { lines: [{ dish: "jollof", plates: 1 }, { dish: "egusi", plates: -5 }] };
  assert.deepEqual(checkout(sneaky), { errors: ["line 2: plates must be a whole number from 1 to 20"] });
});

test("every bad line is reported at once", () => {
  const bad = { lines: [{ dish: "shawarma", plates: 1 }, { dish: "jollof", plates: 1.5 }, { dish: "egusi", plates: "2" }] };
  assert.deepEqual(checkout(bad), {
    errors: [
      "line 1: no dish called shawarma",
      "line 2: plates must be a whole number from 1 to 20",
      "line 3: plates must be a whole number from 1 to 20",
    ],
  });
  assert.deepEqual(checkout({ total: 5 }), { errors: ["lines must be a list with at least one dish"] });
});
