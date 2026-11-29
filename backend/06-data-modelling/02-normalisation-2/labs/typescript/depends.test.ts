// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { breaks } from "./depends.ts";

const pool = new pg.Pool({ max: 2 });
after(() => pool.end());

async function load(file: string) {
  await pool.query("DROP TABLE IF EXISTS order_items, orders, dishes, areas");
  await pool.query(readFileSync(new URL(file, import.meta.url), "utf8"));
}
const one = async (sql: string) => Object.values((await pool.query(sql)).rows[0])[0];
const DECEMBER = "o.created_at < '2026-01-01 00:00Z'";

test("first normal form: a list inside one column gives the wrong count", async () => {
  await load("flat.sql");
  assert.equal(await one("SELECT items FROM orders WHERE id = 2"), "rice and beans x3, suya x1");
  assert.equal(await one("SELECT count(*)::int FROM orders WHERE items LIKE '%rice%'"), 500, "fried rice AND rice and beans");
  assert.equal(await one("SELECT count(*)::int FROM orders WHERE items LIKE '%fried rice%'"), 250);
});

test("first normal form: one row per dish, and the question becomes a plain query", async () => {
  await load("flat.sql");
  await pool.query(`
    CREATE TABLE order_items AS
    SELECT id AS order_id, split_part(item, ' x', 1) AS dish, split_part(item, ' x', 2)::int AS plates
    FROM orders, regexp_split_to_table(items, ', ') AS item`);
  assert.equal(await one("SELECT count(*)::int FROM order_items"), 1500);
  assert.equal(await one("SELECT count(DISTINCT order_id)::int FROM order_items WHERE dish = 'fried rice'"), 250);
  assert.equal(await one("SELECT sum(plates)::int FROM order_items WHERE dish = 'fried rice'"), 500);
});

test("third normal form: the fee depends on the area, so a careless update gives Yaba two fees", async () => {
  await load("fees.sql");
  assert.deepEqual(await breaks(pool, "orders", "area", "fee_kobo"), []);
  const r = await pool.query("UPDATE orders SET fee_kobo = 130000 WHERE area = 'Yaba' AND id > 900");
  assert.equal(r.rowCount, 25);
  assert.deepEqual(await breaks(pool, "orders", "area", "fee_kobo"), [{ key: "Yaba", seen: [100000, 130000] }]);
});

test("third normal form: an areas table holds each fee once", async () => {
  await load("fees.sql");
  await pool.query(`
    CREATE TABLE areas AS SELECT DISTINCT area, fee_kobo FROM orders;
    ALTER TABLE areas ADD PRIMARY KEY (area);
    ALTER TABLE orders DROP COLUMN fee_kobo, ADD FOREIGN KEY (area) REFERENCES areas`);
  assert.equal(await one("SELECT count(*)::int FROM areas"), 4);
  assert.equal((await pool.query("UPDATE areas SET fee_kobo = 130000 WHERE area = 'Yaba'")).rowCount, 1);
});

test("second normal form, done too well: menu prices rewrite December's takings", async () => {
  await load("shop.sql");
  assert.equal(await one(`SELECT count(*)::int FROM orders o WHERE ${DECEMBER}`), 743);
  const paid = await one(`SELECT sum(i.plates * i.price_kobo)::bigint FROM order_items i JOIN orders o ON o.id = i.order_id WHERE ${DECEMBER}`);
  const menu = await one(`SELECT sum(i.plates * d.price_kobo)::bigint FROM order_items i JOIN orders o ON o.id = i.order_id JOIN dishes d USING (dish) WHERE ${DECEMBER}`);
  const jollof = await one(`SELECT sum(i.plates)::int FROM order_items i JOIN orders o ON o.id = i.order_id WHERE i.dish = 'jollof' AND ${DECEMBER}`);
  assert.equal(paid, "360540000");  // ₦3,605,400: what customers really paid
  assert.equal(menu, "379140000");  // ₦3,791,400: December priced at today's menu
  assert.equal(jollof, 372);
  assert.equal(Number(menu) - Number(paid), 372 * 50000, "every December jollof plate, ₦500 too dear");
});

test("the price paid depends on the order and the dish, so two jollof prices are right", async () => {
  await load("shop.sql");
  assert.deepEqual(await breaks(pool, "order_items", "dish", "price_kobo"), [{ key: "jollof", seen: [250000, 300000] }]);
  assert.deepEqual(await breaks(pool, "dishes", "dish", "price_kobo"), [], "the menu still has one price a dish");
});
