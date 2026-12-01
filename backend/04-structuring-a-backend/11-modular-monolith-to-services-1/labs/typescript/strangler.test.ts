import { test } from "node:test";
import assert from "node:assert/strict";
import { bucket, routePayment } from "./strangler.ts";

const report = (s: string) => console.log(`  # ${s}`);
const customers = Array.from({ length: 1000 }, (_, i) => `c${i}`);
const onNew = (percent: number) => customers.filter((c) => routePayment(c, percent) === "payments-service").length;

test("0% sends everyone to the monolith; 100% sends everyone to the new service", () => {
  assert.equal(onNew(0), 0);
  assert.equal(onNew(100), 1000);
});

test("each step sends about that share of 1,000 customers to the new service", () => {
  const shares = [10, 25, 50].map((p) => onNew(p));
  report(`10%: ${shares[0]}, 25%: ${shares[1]}, 50%: ${shares[2]} of 1,000`);
  assert.deepEqual(shares, [99, 258, 508]);
});

test("a customer always takes the same path, and raising the percentage never moves anyone back", () => {
  report(`buckets: ada ${bucket("ada")}, bola ${bucket("bola")}, chidi ${bucket("chidi")}`);
  assert.equal(routePayment("ada", 25), routePayment("ada", 25));
  for (const c of customers) {
    if (routePayment(c, 10) === "payments-service") assert.equal(routePayment(c, 25), "payments-service");
  }
});

test("rolling back is setting the percentage to 0", () => {
  assert.equal(routePayment("bola", 50), "payments-service");
  assert.equal(routePayment("bola", 0), "monolith");
});
