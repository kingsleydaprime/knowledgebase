import { test } from "node:test";
import assert from "node:assert/strict";
import { OrderTable } from "./offset.ts";
import { decodeCursor, encodeCursor, nextLink, pageAfter } from "./cursor.ts";

function tenOrders(): OrderTable {
  const t = new OrderTable();
  for (let id = 1; id <= 10; id++) t.insert({ id, dish: "jollof", createdAt: id * 60 });
  return t;
}
const ids = (rows: { id: number }[]) => rows.map((o) => o.id);

test("a new order between pages changes nothing", () => {
  const t = tenOrders();
  const first = pageAfter(t, null, 3);
  assert.deepEqual(ids(first.items), [10, 9, 8]);
  t.insert({ id: 11, dish: "suya", createdAt: 11 * 60 });
  assert.deepEqual(ids(pageAfter(t, decodeCursor(first.nextCursor!), 3).items), [7, 6, 5]);
});

test("orders leaving between pages, even the cursor's own, skip nothing", () => {
  const t = tenOrders();
  const first = pageAfter(t, null, 3);
  t.remove(9);
  t.remove(8);
  assert.deepEqual(ids(pageAfter(t, decodeCursor(first.nextCursor!), 3).items), [7, 6, 5]);
});

test("walking every page sees every order exactly once, ties included", () => {
  const t = tenOrders();
  t.insert({ id: 12, dish: "puff-puff", createdAt: 300 }); // same time as order 5
  const seen: number[] = [];
  let cursor: string | null = null;
  do {
    const page = pageAfter(t, cursor ? decodeCursor(cursor) : null, 2);
    seen.push(...ids(page.items));
    cursor = page.nextCursor;
  } while (cursor);
  assert.deepEqual(seen, [10, 9, 8, 7, 6, 12, 5, 4, 3, 2, 1]);
});

test("a deep page reads only its own rows", () => {
  const t = new OrderTable();
  for (let id = 1; id <= 100_000; id++) t.rows.push({ id, dish: "jollof", createdAt: id });
  t.rows.reverse();
  t.rowsRead = 0;
  pageAfter(t, { createdAt: 80_021, id: 80_021 }, 20); // page 1000 of 20
  assert.equal(t.rowsRead, 20);
});

test("cursors round-trip, and junk is refused", () => {
  const c = encodeCursor({ id: 8, dish: "jollof", createdAt: 480 });
  assert.equal(c, "eyJjcmVhdGVkQXQiOjQ4MCwiaWQiOjh9");
  assert.deepEqual(decodeCursor(c), { createdAt: 480, id: 8 });
  assert.equal(decodeCursor("not-a-cursor"), null);
  assert.deepEqual(nextLink("/v2/orders", 3, c), { Link: `</v2/orders?limit=3&after=${c}>; rel="next"` });
  assert.deepEqual(nextLink("/v2/orders", 3, null), {});
});
