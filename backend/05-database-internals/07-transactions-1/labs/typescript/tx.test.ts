// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { placeOrder, withTransaction } from "./tx.ts";

const pool = new pg.Pool({ max: 5 });
const shop = readFileSync(new URL("shop.sql", import.meta.url), "utf8");

beforeEach(async () => {
  await pool.query("DROP TABLE IF EXISTS payments, orders, stock");
  await pool.query(shop);
});
after(() => pool.end());

async function state() {
  const stock = await pool.query("SELECT portions FROM stock WHERE dish = 'jollof'");
  const orders = await pool.query("SELECT count(*)::int AS n FROM orders");
  const payments = await pool.query("SELECT count(*)::int AS n FROM payments");
  return { jollof: stock.rows[0].portions, orders: orders.rows[0].n, payments: payments.rows[0].n };
}

test("no transaction: the payment fails, but the plates and the order are already gone", async () => {
  await assert.rejects(placeOrder(pool, "jollof", 2, 0), /payments_kobo_check/);
  assert.deepEqual(await state(), { jollof: 8, orders: 1, payments: 0 });
});

test("in a transaction: the payment fails and nothing happened at all", async () => {
  await assert.rejects(withTransaction(pool, (db) => placeOrder(db, "jollof", 2, 0)), /payments_kobo_check/);
  assert.deepEqual(await state(), { jollof: 10, orders: 0, payments: 0 });
});

test("in a transaction: a good order makes all three changes", async () => {
  const id = await withTransaction(pool, (db) => placeOrder(db, "jollof", 2, 500_000));
  assert.equal(id, 1);
  assert.deepEqual(await state(), { jollof: 8, orders: 1, payments: 1 });
});

test("pool.query('BEGIN') is not a transaction: each query may get a different client", async () => {
  const fresh = new pg.Pool({ max: 5 });
  // Two requests at once, as in production. BEGIN lands on one connection, the INSERT on another.
  const [a, b] = await Promise.all([
    fresh.query("BEGIN; SELECT pg_backend_pid() AS pid"),
    fresh.query("INSERT INTO orders (dish, plates) VALUES ('suya', 1) RETURNING pg_backend_pid() AS pid"),
  ]) as any;
  assert.notEqual(a[1].rows[0].pid, b.rows[0].pid);
  await fresh.query("ROLLBACK"); // rolls back whichever client it gets, not the INSERT's
  assert.equal((await state()).orders, 1, "the INSERT was committed on its own");
  // And a connection was left in the pool in the middle of an open transaction.
  const { rows } = await pool.query("SELECT count(*)::int AS n FROM pg_stat_activity WHERE state = 'idle in transaction'");
  assert.ok(rows[0].n <= 1);
  await fresh.end();
});
