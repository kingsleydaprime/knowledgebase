// Run through ../shared/with-replica.sh, which starts a throwaway primary and a streaming replica of it.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { getOrder, lagBytes, placeOrder, waitForReplica } from "./replica.ts";

const primary = new pg.Pool({ max: 2 });
const replica = new pg.Pool({ max: 2, port: Number(process.env.REPLICA_PORT) });
before(async () => {
  await primary.query(readFileSync(new URL("orders.sql", import.meta.url), "utf8"));
  await waitForReplica(primary, replica);
});
after(async () => { await replica.query("SELECT pg_wal_replay_resume()"); await primary.end(); await replica.end(); });
const count = async (db: pg.Pool) => Number((await db.query("SELECT count(*) AS n FROM orders")).rows[0].n);

test("the replica is a read-only copy of the primary", async () => {
  assert.equal((await replica.query("SELECT pg_is_in_recovery() AS r")).rows[0].r, true);
  assert.equal(await count(replica), 1000);
  await assert.rejects(placeOrder(replica, "08000000042", "jollof"),
    (e: any) => e.code === "25006" && /read-only transaction/.test(e.message));
});

test("a new order reaches the replica a moment later", async () => {
  const id = await placeOrder(primary, "08000000042", "jollof");
  await waitForReplica(primary, replica);
  assert.deepEqual(await getOrder(replica, id), { id: String(id), phone: "08000000042", dish: "jollof" });
  assert.equal(await lagBytes(primary, replica), 0);
});

test("while the replica is behind, a customer can't see the order they just placed", async () => {
  await replica.query("SELECT pg_wal_replay_pause()");    // stands in for a busy or distant replica
  const id = await placeOrder(primary, "08000000042", "suya");
  assert.ok(await getOrder(primary, id));
  assert.equal(await getOrder(replica, id), null, "GET /orders/:id from the replica: 404");
  const lag = await lagBytes(primary, replica);
  assert.ok(lag > 100 && lag < 400, `lag ${lag} bytes`); // about 200: one order
  await replica.query("SELECT pg_wal_replay_resume()");
  await waitForReplica(primary, replica);
  assert.ok(await getOrder(replica, id));
});

test("lag grows with what the primary writes: 1,000 orders while paused", async () => {
  await replica.query("SELECT pg_wal_replay_pause()");
  const before = await count(replica);
  await primary.query(`INSERT INTO orders (phone, dish)
    SELECT '080' || lpad((i % 200)::text, 8, '0'), 'egusi' FROM generate_series(1, 1000) AS i`);
  const lag = await lagBytes(primary, replica);
  assert.ok(lag > 140_000 && lag < 200_000, `lag ${lag} bytes`); // about 166 KB
  assert.equal(await count(replica), before);
  const seconds = Number((await replica.query(
    "SELECT extract(epoch FROM now() - pg_last_xact_replay_timestamp()) AS s")).rows[0].s);
  assert.ok(seconds >= 0);
  await replica.query("SELECT pg_wal_replay_resume()");
  await waitForReplica(primary, replica);
  assert.equal(await count(replica), before + 1000);
});
