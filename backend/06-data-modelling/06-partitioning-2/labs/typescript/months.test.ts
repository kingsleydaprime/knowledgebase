// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
// partitions.ts (scanned) and fill.sql are lesson 05's, copied here.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { scanned } from "./partitions.ts";
import { createMonth, dropMonth } from "./months.ts";

const pool = new pg.Pool({ max: 2 });
const file = (f: string) => readFileSync(new URL(f, import.meta.url), "utf8");
const one = async (sql: string, p: unknown[] = []) => Object.values((await pool.query(sql, p)).rows[0])[0];
async function walBytes(work: () => Promise<unknown>) {
  const a = await one("SELECT pg_current_wal_insert_lsn()");
  await work();
  const b = await one("SELECT pg_current_wal_insert_lsn()");
  return Number(await one("SELECT pg_wal_lsn_diff($1, $2)", [b, a]));
}
before(async () => {
  await pool.query(file("partitioned.sql"));
  for (let m = 1; m <= 12; m++) await createMonth(pool, `2026-${String(m).padStart(2, "0")}`);
  await pool.query(file("fill.sql"));
  await pool.query("CREATE TABLE orders_flat AS SELECT * FROM orders");
  await pool.query("ALTER TABLE orders_flat ADD PRIMARY KEY (id)");
  await pool.query("VACUUM ANALYZE orders, orders_flat");
});
after(() => pool.end());

test("a primary key on a partitioned table must include the partition key", async () => {
  await assert.rejects(
    pool.query("CREATE TABLE bad (id bigint PRIMARY KEY, created_at timestamptz NOT NULL) PARTITION BY RANGE (created_at)"),
    (e: any) => e.code === "0A000" && /must include all partitioning columns/.test(e.message));
});

test("throwing January away: DELETE writes about 500 KB of WAL and frees nothing; dropping writes about 12 KB", async () => {
  let deleted = 0;
  const del = await walBytes(async () => {
    deleted = (await pool.query("DELETE FROM orders_flat WHERE created_at < '2026-02-01 00:00+01'")).rowCount!;
  });
  assert.equal(deleted, 8927);
  assert.ok(del > 450_000 && del < 560_000, `DELETE wrote ${del} bytes`);
  assert.equal(await one("SELECT pg_relation_size('orders_flat') / 8192"), "960", "the dead rows still take their pages");
  const drop = await walBytes(() => dropMonth(pool, "2026-01"));
  assert.ok(drop < 20_000, `drop wrote ${drop} bytes`);
  assert.equal(await one("SELECT count(*)::int FROM orders"), 100000 - 8927);
});

test("looking an order up by id alone reads every partition; with its date, one", async () => {
  const byId = await scanned(pool, "SELECT * FROM orders WHERE id = 42000");
  assert.equal(byId.tables.length, 11);                   // January is gone
  assert.equal(byId.pages, 26);
  const withDate = await scanned(pool, "SELECT * FROM orders WHERE id = 42000 AND created_at = '2026-05-26 20:00+01'");
  assert.deepEqual(withDate, { tables: ["orders_2026_05"], pages: 3 });
});

test("the key is (id, created_at), so the same id can appear in two months", async () => {
  await pool.query("INSERT INTO orders VALUES (42000, '08000000001', 'paid', 100000, '2026-11-02 12:00+01')");
  assert.equal(await one("SELECT count(*)::int FROM orders WHERE id = 42000"), 2);
});

test("rows in the default partition block the month they belong to", async () => {
  await pool.query("CREATE TABLE orders_default PARTITION OF orders DEFAULT");
  await pool.query("INSERT INTO orders VALUES (200001, '08000000001', 'paid', 100000, '2027-01-05 12:00+01')");
  await assert.rejects(createMonth(pool, "2027-01"),
    (e: any) => e.code === "23514" && /default partition "orders_default" would be violated/.test(e.message));
  await createMonth(pool, "2027-02");                     // a month with nothing in the default is fine
});
