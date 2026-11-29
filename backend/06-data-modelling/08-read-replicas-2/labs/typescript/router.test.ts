// Run through ../shared/with-replica.sh, which starts a throwaway primary and a streaming replica of it.
// replica.ts (waitForReplica) and orders.sql are lesson 07's, copied here.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { Router } from "./router.ts";
import { waitForReplica } from "./replica.ts";

const primary = new pg.Pool({ max: 3 });
const replica = new pg.Pool({ max: 3, port: Number(process.env.REPLICA_PORT) });
before(async () => {
  await primary.query(readFileSync(new URL("orders.sql", import.meta.url), "utf8"));
  await waitForReplica(primary, replica);
});
after(async () => { await primary.end(); await replica.end(); });
const PLACE = "INSERT INTO orders (phone, dish) VALUES ($1, $2) RETURNING id";
const MINE = "SELECT count(*)::int AS n FROM orders WHERE phone = $1";
const one = async (db: pg.Pool, sql: string) => Object.values((await db.query(sql)).rows[0])[0];

test("a user who just wrote reads from the primary; everyone else reads from the replica", async () => {
  const router = new Router(primary, replica);
  await replica.query("SELECT pg_wal_replay_pause()");
  await router.write("ada", PLACE, ["08000000042", "jollof"]);
  const ada = await router.read("ada", MINE, ["08000000042"]);
  assert.equal(ada.rows[0].n, 6, "Ada sees her new order: 5 + 1");
  const bayo = await router.read("bayo", MINE, ["08000000042"]);
  assert.equal(bayo.rows[0].n, 5, "Bayo reads the replica, a moment behind");
  assert.deepEqual(router.sent, { primary: 2, replica: 1 });
  await replica.query("SELECT pg_wal_replay_resume()");
  await waitForReplica(primary, replica);
  assert.equal((await router.read("ada", MINE, ["08000000042"])).rows[0].n, 6);
  assert.deepEqual(router.sent, { primary: 2, replica: 2 }, "caught up: Ada goes back to the replica");
});

test("one write, then 100 reads by other users once caught up: 1 query to the primary, 100 to the replica", async () => {
  const router = new Router(primary, replica);
  await router.write("ada", PLACE, ["08000000042", "suya"]);
  await waitForReplica(primary, replica);
  for (let i = 0; i < 100; i++) await router.read(`user${i}`, MINE, ["08000000042"]);
  assert.deepEqual(router.sent, { primary: 1, replica: 100 });
});

test("failover: the replica becomes the primary, and what it hadn't received is gone", async () => {
  // Cut the replica off from the primary, as a network fault or a dead primary would.
  await replica.query("ALTER SYSTEM SET primary_conninfo = ''");
  await replica.query("SELECT pg_reload_conf()");
  for (let i = 0; i < 100 && (await replica.query("SELECT 1 FROM pg_stat_wal_receiver")).rows.length; i++) {
    await new Promise((r) => setTimeout(r, 20));
  }
  const before = Number(await one(replica, "SELECT count(*) FROM orders"));
  const lost = (await primary.query(PLACE, ["08000000042", "egusi"])).rows[0].id;
  assert.equal(await one(replica, "SELECT pg_promote()"), true);
  assert.equal(await one(replica, "SELECT pg_is_in_recovery()"), false);
  assert.equal(Number(await one(replica, "SELECT count(*) FROM orders")), before);
  assert.equal((await replica.query("SELECT 1 FROM orders WHERE id = $1", [lost])).rows.length, 0,
               "the order the primary confirmed never reached the replica");

  // Nothing stops the old primary taking writes too: two primaries, two different histories.
  await replica.query(PLACE, ["08000000077", "egusi"]);
  await primary.query(PLACE, ["08000000099", "suya"]);
  const onOld = Number(await one(primary, "SELECT count(*) FROM orders"));
  const onNew = Number(await one(replica, "SELECT count(*) FROM orders"));
  assert.equal(onOld, before + 2);
  assert.equal(onNew, before + 1);
});
