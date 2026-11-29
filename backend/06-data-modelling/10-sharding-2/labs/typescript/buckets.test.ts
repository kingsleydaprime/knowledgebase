// Run through ../shared/with-postgres.sh. Five databases in one throwaway PostgreSQL stand in for five servers.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { crc32 } from "node:zlib";
import pg from "pg";
import { BUCKETS, BucketMap, bucketOf, moveBucket } from "./buckets.ts";

const admin = new pg.Pool({ max: 1 });
let pools: pg.Pool[] = [];
const phones = Array.from({ length: 2000 }, (_, c) => "080" + String(c).padStart(8, "0"));
before(async () => {
  for (let s = 0; s < 5; s++) await admin.query(`CREATE DATABASE shard_${s}`);
  pools = Array.from({ length: 5 }, (_, s) => new pg.Pool({ max: 2, database: `shard_${s}` }));
  for (const p of pools) await p.query(readFileSync(new URL("shard.sql", import.meta.url), "utf8"));
});
after(async () => { await admin.end(); for (const p of pools) await p.end(); });
const n = async (p: pg.Pool, sql: string) => Number((await p.query(sql)).rows[0].n);

test("hash % n: going from 4 shards to 5 moves 1,602 of 2,000 customers", () => {
  const moved = phones.filter((p) => crc32(p) % 4 !== crc32(p) % 5).length;
  assert.equal(moved, 1602);                               // 80%: only 1 in 5 keeps its shard
});

test("64 buckets: a fifth shard takes 12 buckets, and only their customers move", () => {
  const map = BucketMap.even(4);
  const before = phones.map((p) => map.shardOf(p));
  const moved = map.addShard();
  assert.equal(moved.length, 12);
  const sizes = [0, 1, 2, 3, 4].map((s) => map.shardOfBucket.filter((x) => x === s).length);
  assert.deepEqual(sizes, [13, 13, 13, 13, 12]);
  const changed = phones.filter((p, i) => map.shardOf(p) !== before[i]);
  assert.ok(changed.every((p) => map.shardOf(p) === 4), "every customer that moves, moves to the new shard");
  assert.equal(changed.length, phones.filter((p) => moved.includes(bucketOf(p))).length);
  assert.equal(changed.length, 378);                       // about 19%
});

test("moving the 12 buckets for real: every customer still has their 10 orders", async () => {
  const map = BucketMap.even(4);
  for (let s = 0; s < 4; s++) {
    const mine = phones.filter((p) => map.shardOf(p) === s);
    await pools[s].query("INSERT INTO customers SELECT p, 'Customer ' || p, b FROM unnest($1::text[], $2::int[]) AS t(p, b)",
      [mine, mine.map(bucketOf)]);
    await pools[s].query(`INSERT INTO orders (phone, bucket, dish)
      SELECT phone, bucket, 'jollof' FROM customers, generate_series(1, 10)`);
  }
  const old = new BucketMap([...map.shardOfBucket]);
  let customersMoved = 0;
  for (const b of map.addShard()) customersMoved += await moveBucket(b, pools[old.shardOfBucket[b]], pools[4]);
  assert.equal(customersMoved, 378);
  const perShard = await Promise.all(pools.map((p) => n(p, "SELECT count(*) AS n FROM customers")));
  assert.equal(perShard.reduce((a, b) => a + b, 0), 2000);
  assert.equal(perShard[4], 378);
  for (const p of phones.filter((_, i) => i % 50 === 0)) {
    assert.equal(await n(pools[map.shardOf(p)], `SELECT count(*) AS n FROM orders WHERE phone = '${p}'`), 10);
  }
});

test("ids: an identity column on each shard hands out the same ids; UUIDv7 doesn't", async () => {
  for (const p of pools.slice(0, 4)) {
    await p.query("CREATE TABLE numbered (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, dish text)");
    await p.query("INSERT INTO numbered (dish) SELECT 'suya' FROM generate_series(1, 100)");
  }
  const ids = async (sql: string, on: pg.Pool[]) => (await Promise.all(on.map(async (p) => (await p.query(sql)).rows.map((r) => String(r.id))))).flat();
  const numbered = await ids("SELECT id FROM numbered", pools.slice(0, 4));
  assert.equal(new Set(numbered).size, 100, "400 orders, only 100 different ids: order 1 exists 4 times");
  const uuids = await ids("SELECT id FROM orders", pools);  // all 5 shards, after the move
  assert.equal(uuids.length, 20000);
  assert.equal(new Set(uuids).size, 20000);
});

test("BUCKETS is fixed: it is the most shards this design can ever have", () => {
  assert.equal(BUCKETS, 64);
  const map = BucketMap.even(4);
  while (map.shards < 8) map.addShard();
  const sizes = Array.from({ length: 8 }, (_, s) => map.shardOfBucket.filter((x) => x === s).length);
  assert.deepEqual(sizes.sort((a, b) => a - b), [8, 8, 8, 8, 8, 8, 8, 8]);
});
