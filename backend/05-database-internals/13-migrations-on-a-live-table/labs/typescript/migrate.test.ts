// Run through ../shared/with-postgres.sh. `app` is a long-running report, `ops` runs the migration,
// `web` is a customer request that just wants to read one order.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { backfill, safely } from "./migrate.ts";

const app = new pg.Client(), ops = new pg.Client(), web = new pg.Client(), probe = new pg.Client();
const tick = (ms = 150) => new Promise((r) => setTimeout(r, ms));

before(async () => {
  for (const c of [app, ops, web, probe]) await c.connect();
  for (const s of readFileSync(new URL("seed.sql", import.meta.url), "utf8").split(";\n")) {
    if (s.replace(/--.*$/gm, "").trim()) await probe.query(s);
  }
});
after(async () => { for (const c of [app, ops, web, probe]) await c.end(); });

async function waitingForLock(c: pg.Client) {
  const { rows } = await probe.query("SELECT wait_event_type FROM pg_stat_activity WHERE pid = $1", [(c as any).processID]);
  return rows[0]?.wait_event_type === "Lock";
}
const file = async () => (await probe.query("SELECT pg_relation_filenode('orders') AS f")).rows[0].f;

test("adding a column with a default is instant: no rewrite of the 100,000 rows", async () => {
  const before = await file();
  await probe.query("ALTER TABLE orders ADD COLUMN channel text NOT NULL DEFAULT 'app'");
  assert.equal(await file(), before); // same file on disk: only the catalogue changed
  const { rows } = await probe.query("SELECT channel FROM orders WHERE id = 7");
  assert.equal(rows[0].channel, "app");
});

test("changing a column's type rewrites the whole table", async () => {
  const before = await file();
  await probe.query("ALTER TABLE orders ALTER COLUMN dish TYPE varchar(40)"); // text -> varchar: a new file
  assert.notEqual(await file(), before);
});

test("the lock queue: a waiting ALTER blocks even simple reads that arrive after it", async () => {
  await app.query("BEGIN");
  await app.query("SELECT count(*) FROM orders"); // a slow report, still open
  const alter = ops.query("ALTER TABLE orders ADD COLUMN note text"); // needs the table to itself: waits
  await tick();
  assert.equal(await waitingForLock(ops), true);
  const read = web.query("SELECT dish FROM orders WHERE id = 7"); // a 1 ms read...
  await tick();
  assert.equal(await waitingForLock(web), true); // ...is stuck behind the ALTER
  await app.query("COMMIT");
  await alter; await read;
});

test("with lock_timeout the migration gives up, and the reads behind it go on", async () => {
  await app.query("BEGIN");
  await app.query("SELECT count(*) FROM orders");
  const result = safely(ops, "ALTER TABLE orders ADD COLUMN note2 text", 300);
  await tick(100);
  const t0 = performance.now();
  await web.query("SELECT dish FROM orders WHERE id = 7");
  const waited = performance.now() - t0;
  assert.equal(await result, "gave up");
  assert.ok(waited < 400, `${waited}`); // waited at most until the migration gave up, not until the report ended
  await app.query("COMMIT");
  assert.equal(await safely(ops, "ALTER TABLE orders ADD COLUMN note2 text", 300), "done"); // quiet now: works
});

test("CREATE INDEX blocks writes until it finishes; CONCURRENTLY doesn't, and can't run in a transaction", async () => {
  await ops.query("BEGIN");
  await ops.query("CREATE INDEX orders_dish_idx ON orders (dish)"); // holds its lock until COMMIT
  const insert = web.query("INSERT INTO orders VALUES (100001, '08000000001', 'a@b.ng', 'suya', 'pending', now())");
  await tick();
  assert.equal(await waitingForLock(web), true);
  await ops.query("ROLLBACK");
  await insert;
  await assert.rejects(ops.query("BEGIN; CREATE INDEX CONCURRENTLY orders_dish_idx ON orders (dish)"),
    /cannot run inside a transaction block/);
  await ops.query("ROLLBACK");
  await ops.query("CREATE INDEX CONCURRENTLY orders_dish_idx ON orders (dish)");
  const { rows } = await probe.query("SELECT indisvalid FROM pg_index WHERE indexrelid = 'orders_dish_idx'::regclass");
  assert.equal(rows[0].indisvalid, true);
});

test("expand and backfill: a new column filled in 101 batches of up to 1,000", async () => {
  await probe.query("ALTER TABLE orders ADD COLUMN phone_e164 text"); // expand: nullable, nothing reads it yet
  assert.equal(await backfill(ops, 1000), 101); // 100,001 orders
  const { rows } = await probe.query("SELECT count(*)::int AS missing FROM orders WHERE phone_e164 IS NULL");
  assert.equal(rows[0].missing, 0);
  const one = await probe.query("SELECT phone, phone_e164 FROM orders WHERE id = 42");
  assert.deepEqual(one.rows[0], { phone: "08000000042", phone_e164: "+2348000000042" });
  await probe.query("ALTER TABLE orders ALTER COLUMN phone_e164 SET NOT NULL"); // only once every row has it
});
