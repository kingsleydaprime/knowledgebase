// Run through ../shared/with-postgres.sh. Each service gets its own database in the one cluster.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import type { AddressInfo } from "node:net";
import type pg from "pg";
import { freshDatabases } from "./dbs.ts";
import { applyDishChanged, menuService, placeOrderAsking, placeOrderFromCopy } from "./split.ts";

const [menuSql, ordersSql] = readFileSync(new URL("split.sql", import.meta.url), "utf8").split("-- @orders");
const report = (s: string) => console.log(`  # ${s}`);
let menu: pg.Pool, orders: pg.Pool, url: string, svc: ReturnType<typeof menuService>;
const jollof = [{ dishId: 1, portions: 2 }];
const timed = async (f: () => Promise<unknown>) => { const t = performance.now(); await f(); return performance.now() - t; };

before(async () => {
  ({ menu, orders } = await freshDatabases("menu", "orders"));
  await menu.query(menuSql);
  await orders.query(ordersSql);
  for (const id of [1, 2, 3]) {
    const { rows: [d] } = await menu.query("SELECT price_kobo FROM dishes WHERE id = $1", [id]);
    await applyDishChanged(orders, { dishId: id, priceKobo: d.price_kobo, at: "2026-11-01T00:00:00Z" });
  }
  svc = menuService(menu, 20);
  await new Promise<void>((ok) => svc.server.listen(0, "127.0.0.1", () => ok()));
  url = `http://127.0.0.1:${(svc.server.address() as AddressInfo).port}`;
});
after(async () => { svc.server.close(); await menu.end(); await orders.end(); });

test("across two databases, nothing stops an order item for a dish that doesn't exist", async () => {
  const { rows: [o] } = await orders.query("INSERT INTO orders (phone, total_kobo) VALUES ('08000000000', 0) RETURNING id");
  await orders.query("INSERT INTO order_items VALUES ($1, 99, 1)", [o.id]);
  report("order_items row for dish 99 accepted: no foreign key can reach the menu database");
});

test("asking the menu service: about 20 ms more per dish, and no orders while it's down", async () => {
  const two = [{ dishId: 1, portions: 1 }, { dishId: 3, portions: 1 }];
  await placeOrderAsking(orders, url, "08011111111", two);   // warm up: the first call also opens connections
  await placeOrderFromCopy(orders, "08011111111", two);
  const asking = await timed(() => placeOrderAsking(orders, url, "08011111111", two));
  const copy = await timed(() => placeOrderFromCopy(orders, "08011111111", two));
  svc.state.down = true;
  await assert.rejects(placeOrderAsking(orders, url, "08022222222", jollof), /unavailable/);
  const whileDown = await placeOrderFromCopy(orders, "08022222222", jollof);
  svc.state.down = false;
  report(`a 2-dish order: asking ${asking.toFixed(0)} ms, from the copy ${copy.toFixed(1)} ms; menu down: asking fails, copy charges ${whileDown.total}`);
  assert.ok(asking >= 40, `${asking}`);
  assert.ok(copy < asking / 4, `${copy} vs ${asking}`);
  assert.equal(whileDown.total, 3000);
});

test("the copy is as old as the last event: until it arrives, orders get the old price", async () => {
  await menu.query("UPDATE dishes SET price_kobo = 1800 WHERE id = 1");          // jollof goes up to ₦18
  const before = await placeOrderFromCopy(orders, "08033333333", jollof);
  const asked = await placeOrderAsking(orders, url, "08033333333", jollof);
  await applyDishChanged(orders, { dishId: 1, priceKobo: 1800, at: "2026-11-30T12:00:00Z" });
  const afterEvent = await placeOrderFromCopy(orders, "08033333333", jollof);
  await applyDishChanged(orders, { dishId: 1, priceKobo: 1500, at: "2026-11-01T00:00:00Z" });  // an old event, late
  const afterLate = await placeOrderFromCopy(orders, "08033333333", jollof);
  report(`2 jollof: copy before the event ${before.total}, asking ${asked.total}, copy after ${afterEvent.total}, after a late old event ${afterLate.total}`);
  assert.deepEqual([before.total, asked.total, afterEvent.total, afterLate.total], [3000, 3600, 3600, 3600]);
});
