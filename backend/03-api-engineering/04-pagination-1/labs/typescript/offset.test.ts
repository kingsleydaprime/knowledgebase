import { test } from "node:test";
import assert from "node:assert/strict";
import { OrderTable, parsePage } from "./offset.ts";

function tenOrders(): OrderTable {
  const t = new OrderTable();
  for (let id = 1; id <= 10; id++) t.insert({ id, dish: "jollof", createdAt: id * 60 });
  return t;
}
const ids = (rows: { id: number }[]) => rows.map((o) => o.id);

test("a new order between pages shows one order twice", () => {
  const t = tenOrders();
  assert.deepEqual(ids(t.offsetPage(0, 3)), [10, 9, 8]);
  t.insert({ id: 11, dish: "suya", createdAt: 11 * 60 });
  assert.deepEqual(ids(t.offsetPage(3, 3)), [8, 7, 6]); // 8 again
});

test("an order leaving between pages is never shown", () => {
  const t = tenOrders();
  assert.deepEqual(ids(t.offsetPage(0, 3)), [10, 9, 8]);
  t.remove(9);
  assert.deepEqual(ids(t.offsetPage(3, 3)), [6, 5, 4]); // 7 skipped
});

test("deep pages read every row they skip", () => {
  const t = new OrderTable();
  for (let id = 1; id <= 100_000; id++) t.rows.push({ id, dish: "jollof", createdAt: id });
  t.rows.reverse();
  for (const page of [1, 100, 1000]) {
    t.rowsRead = 0;
    t.offsetPage((page - 1) * 20, 20);
    assert.equal(t.rowsRead, page * 20); // 20, 2000, 20000
  }
});

test("page parameters are checked", () => {
  assert.deepEqual(parsePage(new URLSearchParams("page=3&size=20")), { offset: 40, limit: 20 });
  assert.deepEqual(parsePage(new URLSearchParams("")), { offset: 0, limit: 20 });
  assert.ok("error" in parsePage(new URLSearchParams("page=0")));
  assert.ok("error" in parsePage(new URLSearchParams("size=5000")));
  assert.ok("error" in parsePage(new URLSearchParams("page=two")));
});
