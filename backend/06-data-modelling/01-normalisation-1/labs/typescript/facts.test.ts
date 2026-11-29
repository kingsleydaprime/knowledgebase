// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { addressesOf, moveCustomer, moveCustomerOnLatestOrder, pages } from "./facts.ts";

const pool = new pg.Pool({ max: 2 });
after(() => pool.end());

async function load(file: string) {
  await pool.query("DROP TABLE IF EXISTS orders, customers, dishes");
  for (const s of readFileSync(new URL(file, import.meta.url), "utf8").split(";\n")) {
    if (s.trim()) await pool.query(s); // one at a time: VACUUM can't run in a batch
  }
}
const ADA = "08000000042"; // customer 42: orders 211 to 215
const NEW = "7 Allen Avenue, Ikeja";
const BEFORE_2026 = "DELETE FROM orders WHERE created_at < '2026-01-01 00:00Z'";

test("wide table: one customer's address is copied into all 5 of their orders", async () => {
  await load("wide.sql");
  const { rows } = await pool.query("SELECT id FROM orders WHERE phone = $1 ORDER BY id", [ADA]);
  assert.deepEqual(rows.map((r) => Number(r.id)), [211, 212, 213, 214, 215]);
  assert.deepEqual(await addressesOf(pool, ADA), ["42 Herbert Macaulay Way, Yaba, Lagos"]);
});

test("update anomaly: changing only the latest order leaves two addresses", async () => {
  await load("wide.sql");
  assert.equal(await moveCustomerOnLatestOrder(pool, ADA, NEW), 1);
  assert.deepEqual(await addressesOf(pool, ADA), ["42 Herbert Macaulay Way, Yaba, Lagos", NEW]);
  assert.equal(await moveCustomer(pool, ADA, NEW), 5, "the right fix has to find and change all 5 copies");
  assert.deepEqual(await addressesOf(pool, ADA), [NEW]);
});

test("insert anomaly: a new dish can't go on the menu until someone orders it", async () => {
  await load("wide.sql");
  await assert.rejects(
    pool.query("INSERT INTO orders (id, dish, price_kobo) VALUES (10001, 'abacha', 200000)"),
    (e: any) => e.code === "23502" && /column "phone"/.test(e.message));
});

test("delete anomaly: deleting 2025's orders deletes 1,751 customers too", async () => {
  await load("wide.sql");
  assert.equal((await pool.query(BEFORE_2026)).rowCount, 8759);
  const { rows } = await pool.query("SELECT count(DISTINCT phone)::int AS n FROM orders");
  assert.equal(rows[0].n, 249);
  assert.deepEqual(await addressesOf(pool, ADA), [], "nothing left says where Ada lives");
});

test("split tables: one row to change, the dish goes on the menu, the customers stay", async () => {
  await load("split.sql");
  const moved = await pool.query("UPDATE customers SET address = $2 WHERE phone = $1", [ADA, NEW]);
  assert.equal(moved.rowCount, 1);
  await pool.query("INSERT INTO dishes VALUES ('abacha', 200000)");
  assert.equal((await pool.query(BEFORE_2026)).rowCount, 8759);
  const { rows } = await pool.query("SELECT count(*)::int AS n FROM customers");
  assert.equal(rows[0].n, 2000);
});

test("split tables take fewer pages: each name and address is stored once, not 5 times", async () => {
  await load("wide.sql");
  const wide = await pages(pool, "orders");
  await load("split.sql");
  const split = { orders: await pages(pool, "orders"), customers: await pages(pool, "customers"), dishes: await pages(pool, "dishes") };
  assert.equal(wide, 156);
  assert.deepEqual(split, { orders: 86, customers: 24, dishes: 1 }); // 111 in all
});

test("the price you pay: the orders page now needs a join to show name and price", async () => {
  await load("split.sql");
  const { rows } = await pool.query(
    `SELECT o.id, c.name, o.dish, o.plates * d.price_kobo AS total_kobo
     FROM orders o JOIN customers c USING (phone) JOIN dishes d USING (dish)
     WHERE o.phone = $1 ORDER BY o.id`, [ADA]);
  assert.equal(rows.length, 5);
  assert.deepEqual(rows[0], { id: "211", name: "Customer 42", dish: "egusi", total_kobo: 600000 });
});
