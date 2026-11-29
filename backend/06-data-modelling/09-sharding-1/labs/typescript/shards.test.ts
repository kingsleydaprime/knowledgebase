// Run through ../shared/with-postgres.sh. Four databases in one throwaway PostgreSQL stand in for four servers.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { Shards, shardFor } from "./shards.ts";

const N = 4;
const admin = new pg.Pool({ max: 1 });
let pools: pg.Pool[] = [];
const phone = (c: number) => "080" + String(c).padStart(8, "0");
const OFFICE = "08099999999";          // a company account that orders lunch for its staff
const at = (i: number) => new Date(Date.UTC(2026, 0, 1) + i * 15 * 60_000).toISOString();

// Bulk load for the lab: group rows by shard and send each shard one INSERT.
async function load(rows: { phone: string; dish: string; at: string }[]) {
  for (let s = 0; s < N; s++) {
    const mine = rows.filter((r) => shardFor(r.phone, N) === s);
    await pools[s].query(`INSERT INTO orders (phone, dish, created_at)
      SELECT * FROM unnest($1::text[], $2::text[], $3::timestamptz[])`,
      [mine.map((r) => r.phone), mine.map((r) => r.dish), mine.map((r) => r.at)]);
  }
}
before(async () => {
  for (let s = 0; s < N; s++) await admin.query(`CREATE DATABASE shard_${s}`);
  pools = Array.from({ length: N }, (_, s) => new pg.Pool({ max: 2, database: `shard_${s}` }));
  for (const p of pools) await p.query(readFileSync(new URL("shard.sql", import.meta.url), "utf8"));
  const db = new Shards(pools);
  for (let c = 0; c < 2000; c++) await db.addCustomer(phone(c), `Customer ${c}`);
  await db.addCustomer(OFFICE, "Office lunches");
  const dishes = ["jollof", "egusi", "suya", "moi moi"];
  await load(Array.from({ length: 20000 }, (_, k) => ({ phone: phone((k + 1) % 2000), dish: dishes[(k + 1) % 4], at: at(k + 1) })));
});
after(async () => { await admin.end(); for (const p of pools) await p.end(); });
const counts = async (sql: string) => Promise.all(pools.map(async (p) => Number((await p.query(sql)).rows[0].n)));

test("2,000 customers by hash of phone: 500 on each of 4 shards", async () => {
  assert.deepEqual(await counts("SELECT count(*) - (count(*) FILTER (WHERE phone = '08099999999')) AS n FROM customers"),
                   [500, 500, 500, 500]);
  assert.equal(shardFor("08000000042", N), 0);
  assert.equal(shardFor("08000000043", N), 2);
});

test("one customer's orders: one query to one shard", async () => {
  const db = new Shards(pools);
  const ada = await db.ordersOf("08000000042");
  assert.equal(ada.length, 10);
  assert.deepEqual(db.queries, [1, 0, 0, 0]);
});

test("a question about a dish has to ask all 4 shards", async () => {
  const db = new Shards(pools);
  const parts = await db.everywhere("SELECT count(*)::int AS n FROM orders WHERE dish = 'jollof'");
  assert.equal(parts.length, 4);
  assert.deepEqual(parts.map((r) => r.n), [1250, 1250, 1250, 1250]);
  assert.equal(parts.reduce((s, r) => s + r.n, 0), 5000);
  assert.deepEqual(db.queries, [1, 1, 1, 1]);
});

test("the 20 newest orders overall: 4 × 20 rows fetched, merged, 20 kept", async () => {
  const db = new Shards(pools);
  const newest = await db.latest(20);
  assert.equal(newest.length, 20);
  assert.deepEqual(newest.map((r) => r.created_at.toISOString()), Array.from({ length: 20 }, (_, k) => at(20000 - k)));
  assert.deepEqual(db.queries, [1, 1, 1, 1]);
});

test("a hot customer: 6,000 office orders put 42% of all orders on one shard", async () => {
  const s = shardFor(OFFICE, N);
  await load(Array.from({ length: 6000 }, (_, k) => ({ phone: OFFICE, dish: "jollof", at: at(20000 + k) })));
  const perShard = await counts("SELECT count(*) AS n FROM orders");
  assert.equal(perShard[s], 5000 + 6000);
  assert.deepEqual(perShard.filter((_, i) => i !== s), [5000, 5000, 5000]);
  assert.equal(Math.round(100 * perShard[s] / 26000), 42);
  assert.equal(s, 1);
});
