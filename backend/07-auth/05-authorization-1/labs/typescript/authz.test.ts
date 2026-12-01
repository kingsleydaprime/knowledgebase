import { test } from "node:test";
import assert from "node:assert/strict";
import { getOrder, getOrderRoleOnly, listOrders, markReady, type Order, type User } from "./authz.ts";

const report = (s: string) => console.log(`  # ${s}`);
// 50 orders: customers 1 to 5 take turns, kitchens 1 and 2 take turns. Ada is customer 1, Bola is customer 2.
const orders = (): Order[] => Array.from({ length: 50 }, (_, i) => ({
  id: i + 1, customerId: (i % 5) + 1, kitchenId: (i % 2) + 1, address: `${i + 1} Allen Avenue, Ikeja`, status: "cooking",
}));
const ada: User = { id: 1, role: "customer" }, bola: User = { id: 2, role: "customer" };
const kitchen1: User = { id: 90, role: "kitchen", kitchenId: 1 };

test("role only: Bola reads Ada's order 1, and every other order by counting", () => {
  const all = orders();
  const r = getOrderRoleOnly(bola, all, 1);
  report(`Bola asks for order 1 (Ada's): ${r.status} ${JSON.stringify(r.body)}`);
  assert.equal(r.status, 200);
  const read = Array.from({ length: 60 }, (_, i) => getOrderRoleOnly(bola, all, i + 1)).filter((x) => x.status === 200).length;
  report(`Bola counts from 1 to 60: reads ${read} orders, ${read - 10} of them not hers`);
  assert.equal(read, 50);
});

test("role and ownership: Ada's order is 404 to Bola, the same as an order that doesn't exist", () => {
  const all = orders();
  const theirs = getOrder(bola, all, 1), missing = getOrder(bola, all, 999), mine = getOrder(bola, all, 2);
  report(`Bola: Ada's order 1 → ${theirs.status}, order 999 → ${missing.status}, her own order 2 → ${mine.status}`);
  assert.deepEqual([theirs.status, missing.status, mine.status], [404, 404, 200]);
  const read = Array.from({ length: 60 }, (_, i) => getOrder(bola, all, i + 1)).filter((x) => x.status === 200).length;
  report(`Bola counts from 1 to 60: reads ${read}`);
  assert.equal(read, 10);
  assert.equal(getOrder(null, all, 2).status, 401);
});

test("401, 403 and 404 when changing an order", () => {
  const all = orders();
  const cases: [string, number][] = [
    ["nobody logged in, order 1", markReady(null, all, 1).status],
    ["Ada, her own order 1", markReady(ada, all, 1).status],
    ["kitchen 1, order 2 (kitchen 2's)", markReady(kitchen1, all, 2).status],
    ["kitchen 1, order 1 (its own)", markReady(kitchen1, all, 1).status],
  ];
  for (const [what, status] of cases) report(`${what}: ${status}`);
  assert.deepEqual(cases.map(([, s]) => s), [401, 403, 404, 200]);
  assert.equal(all[0].status, "ready");
});

test("lists only ever hold what the caller may see", () => {
  const all = orders();
  const counts = { ada: listOrders(ada, all).length, kitchen1: listOrders(kitchen1, all).length, admin: listOrders({ id: 99, role: "admin" }, all).length };
  report(`orders listed: ${JSON.stringify(counts)}`);
  assert.deepEqual(counts, { ada: 10, kitchen1: 25, admin: 50 });
  assert.ok(listOrders(ada, all).every((o) => o.customerId === 1));
});
