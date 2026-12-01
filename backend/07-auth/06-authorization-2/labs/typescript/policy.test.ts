import { test } from "node:test";
import assert from "node:assert/strict";
import { can, guard, matrix, scattered, type Order, type Route, type User } from "./policy.ts";

const report = (s: string) => console.log(`  # ${s}`);
const MIN = 60_000, T0 = Date.UTC(2026, 11, 1, 12, 0, 0);
const users: User[] = [
  { name: "ada", id: 1, role: "customer" }, { name: "bola", id: 2, role: "customer" },
  { name: "kitchen1", id: 91, role: "kitchen", kitchenId: 1 }, { name: "kitchen2", id: 92, role: "kitchen", kitchenId: 2 },
  { name: "support", id: 80, role: "support" }, { name: "admin", id: 70, role: "admin" },
];
// Ada's order: cooked by kitchen 1, placed 3 minutes ago, ₦35,000.
const adas: Order = { id: 1, customerId: 1, kitchenId: 1, status: "placed", placedAt: T0 - 3 * MIN, totalKobo: 3_500_000 };
const viaScattered = (u: User, a: keyof typeof scattered, o: Order, now: number) => scattered[a](u, o, now);

test("the scattered checks, as a table: Bola can cancel Ada's order, and support can refund ₦35,000", () => {
  const m = matrix(viaScattered, users, adas, T0);
  for (const [who, acts] of Object.entries(m)) report(`${who.padEnd(9)} ${acts}`);
  assert.ok(m.bola.includes("order.cancel"));
  assert.ok(m.support.includes("order.refund"));
});

test("the policy, as a table: exactly what was meant, and the test pins it", () => {
  const m = matrix(can, users, adas, T0);
  for (const [who, acts] of Object.entries(m)) report(`${who.padEnd(9)} ${acts}`);
  assert.deepEqual(m, {
    ada: "order.read order.cancel", bola: "-", kitchen1: "order.read", kitchen2: "-",
    support: "order.read", admin: "order.read order.refund",
  });
  const diff = Object.keys(m).filter((who) => m[who] !== matrix(viaScattered, users, adas, T0)[who]);
  report(`callers whose rights differ between the two: ${diff.join(", ")}`);
  assert.deepEqual(diff, ["bola", "support"]);
});

test("rules that need more than a role: time, status and amount", () => {
  const [ada, , kitchen1, , support] = users;
  const cases: [string, boolean][] = [
    ["Ada cancels at 3 minutes", can(ada, "order.cancel", adas, T0)],
    ["Ada cancels at 6 minutes", can(ada, "order.cancel", adas, T0 + 3 * MIN)],
    ["kitchen 1 marks ready while placed", can(kitchen1, "order.markReady", adas, T0)],
    ["kitchen 1 marks ready while cooking", can(kitchen1, "order.markReady", { ...adas, status: "cooking" }, T0)],
    ["support refunds ₦35,000", can(support, "order.refund", adas, T0)],
    ["support refunds ₦15,000", can(support, "order.refund", { ...adas, totalKobo: 1_500_000 }, T0)],
  ];
  for (const [what, ok] of cases) report(`${what}: ${ok ? "allowed" : "refused"}`);
  assert.deepEqual(cases.map(([, ok]) => ok), [true, false, false, true, false, true]);
});

test("the guard: a route someone forgot to give an action is refused, even for an admin", () => {
  const routes: Route[] = [
    { method: "POST", path: "/orders/:id/cancel", action: "order.cancel" },
    { method: "POST", path: "/orders/:id/reassign" },
  ];
  const [ada, bola, , , , admin] = users;
  const cases = [
    ["nobody, cancel", guard(routes[0], null, adas, T0)],
    ["Bola, cancel Ada's", guard(routes[0], bola, adas, T0)],
    ["Ada, cancel her own", guard(routes[0], ada, adas, T0)],
    ["admin, reassign (no action named)", guard(routes[1], admin, adas, T0)],
  ] as const;
  for (const [what, status] of cases) report(`${what}: ${status}`);
  assert.deepEqual(cases.map(([, s]) => s), [401, 404, 200, 403]);
});
