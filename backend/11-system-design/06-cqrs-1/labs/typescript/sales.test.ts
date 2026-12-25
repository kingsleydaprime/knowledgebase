// Run through ../shared/with-postgres.sh.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { backfill, placeOrder, salesFromOrders, salesFromReadModel, type Item } from "./sales.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("sales.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
const ORDERS_TODAY = 100_000;

// Median of 5 runs, in ms, after one to warm up.
async function median(f: () => Promise<unknown>) {
  await f();
  const ts: number[] = [];
  for (let i = 0; i < 5; i++) { const t = performance.now(); await f(); ts.push(performance.now() - t); }
  return ts.sort((a, b) => a - b)[2];
}
// Orders with 1 to 3 items each, the same every run.
function items(i: number): Item[] {
  return Array.from({ length: 1 + (i % 3) }, (_, k) => ({ dishId: 1 + ((i * 7 + k * 3) % 6), portions: 1 + ((i + k) % 2) }));
}

before(async () => {
  await db.query(`DROP TABLE IF EXISTS dish_sales, order_items, orders, dishes; ${schema}`);
  // 100,000 orders placed today, about 200,000 items, written straight in as if placed over the morning.
  await db.query(`INSERT INTO orders (phone, placed_at)
                  SELECT '080' || lpad(g::text, 8, '0'), current_date + (g % 36000) * interval '1 second'
                    FROM generate_series(1, ${ORDERS_TODAY}) g`);
  await db.query(`INSERT INTO order_items
                  SELECT o.id, 1 + ((o.id * 7 + k * 3) % 6), 1 + ((o.id + k) % 2)
                    FROM orders o, generate_series(0, 2) k WHERE k <= o.id % 3`);
  await db.query("ANALYZE");
});
after(() => db.end());

test("the read model, once backfilled, gives exactly the same screen as the query on the orders", async () => {
  await backfill(db);
  assert.deepEqual(await salesFromReadModel(db), await salesFromOrders(db));
});

test("the screen from the orders gets slower with every order; from the read model it stays a few rows", async () => {
  const fromOrders = await median(() => salesFromOrders(db));
  const fromModel = await median(() => salesFromReadModel(db));
  report(`today's sales over ${ORDERS_TODAY.toLocaleString()} orders: from orders ${fromOrders.toFixed(1)} ms, from the read model ${fromModel.toFixed(2)} ms`);
  assert.ok(fromModel * 10 < fromOrders, `${fromModel} vs ${fromOrders}`);
});

test("writing the read model in the same transaction keeps it exact, and makes each order a little slower", async () => {
  const time = async (i: number, readModel: boolean) => {
    const t = performance.now();
    await placeOrder(db, "08099999999", items(i), { readModel });
    return performance.now() - t;
  };
  const median = (xs: number[]) => xs.sort((a, b) => a - b)[Math.floor(xs.length / 2)];
  await backfill(db);
  // Take turns, so a busy moment on the machine slows both kinds of order.
  const plain: number[] = [], kept: number[] = [];
  for (let i = 0; i < 500; i++) { plain.push(await time(i, false)); kept.push(await time(i, true)); }
  const without = median(plain), withModel = median(kept);
  // The plain orders skipped the read model, so rebuild it, then check that new orders keep it exact.
  await db.query("TRUNCATE dish_sales");
  await backfill(db);
  for (let i = 0; i < 100; i++) await placeOrder(db, "08099999999", items(i), { readModel: true });
  report(`per order: ${without.toFixed(2)} ms without the read model, ${withModel.toFixed(2)} ms with it`);
  assert.deepEqual(await salesFromReadModel(db), await salesFromOrders(db));
  assert.ok(withModel > without, `${withModel} vs ${without}`);
});

test("a bug in the read model update stops the order from being placed at all", async () => {
  const before = Number((await db.query("SELECT count(*) AS n FROM orders")).rows[0].n);
  await assert.rejects(placeOrder(db, "08011111111", items(1), { readModel: true, failReadModel: true }));
  const after = Number((await db.query("SELECT count(*) AS n FROM orders")).rows[0].n);
  report(`orders before ${before}, after the failed order ${after}`);
  assert.equal(after, before);
});
