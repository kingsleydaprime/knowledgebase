// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import pg from "pg";
import { pagesDirtied, shape } from "./keys.ts";

const db = new pg.Client();
const kinds = [
  { table: "by_number", type: "bigint", newId: "nextval('order_no')" },
  { table: "by_uuid7", type: "uuid", newId: "uuidv7()" },
  { table: "by_uuid4", type: "uuid", newId: "gen_random_uuid()" },
];

before(async () => {
  await db.connect();
  await db.query("CREATE EXTENSION pgstattuple");
  await db.query("CREATE SEQUENCE order_no");
  for (const k of kinds) {
    await db.query(`CREATE TABLE ${k.table} (id ${k.type} PRIMARY KEY, dish text NOT NULL)`);
    await db.query(`INSERT INTO ${k.table} SELECT ${k.newId}, 'jollof' FROM generate_series(1, 100000)`);
  }
});
after(() => db.end());

test("new keys at the end fill each leaf; random keys split leaves and leave them part empty", async () => {
  const num = await shape(db, "by_number_pkey");
  const v7 = await shape(db, "by_uuid7_pkey");
  const v4 = await shape(db, "by_uuid4_pkey");
  assert.deepEqual([num.pages, v7.pages], [276, 388]); // a uuid is 16 bytes, a bigint 8, so fewer fit a page
  assert.ok(num.fullness > 89 && v7.fullness > 89, "ever-growing keys leave leaves about 90% full");
  assert.ok(v4.fullness > 58 && v4.fullness < 72, `random keys leave them about two thirds full: ${v4.fullness}`);
  assert.ok(v4.pages > 1.3 * v7.pages, "so the same 100,000 uuids need far more pages");
  assert.deepEqual([num.levels, v7.levels, v4.levels], [2, 3, 3]);
});

test("1,000 more orders: ever-growing keys touch a few pages, random keys touch hundreds", async () => {
  const dirtied: Record<string, number> = {};
  for (const k of kinds) dirtied[k.table] = await pagesDirtied(db, k.table, k.newId, 1000);
  assert.ok(dirtied.by_number < 30 && dirtied.by_uuid7 < 30);
  assert.ok(dirtied.by_uuid4 > 300, "a random key lands on a different leaf almost every time");
});

test("your turn: an index on a column whose new values don't grow fills like a random key", async () => {
  await db.query("CREATE TABLE order_events (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, order_id int NOT NULL)");
  await db.query("CREATE INDEX order_events_order_idx ON order_events (order_id)");
  await db.query("INSERT INTO order_events (order_id) SELECT 1 + floor(random() * 100000)::int FROM generate_series(1, 100000)");
  const pk = await shape(db, "order_events_pkey");
  const byOrder = await shape(db, "order_events_order_idx");
  assert.ok(pk.fullness > 89, `${pk.fullness}`);
  assert.ok(byOrder.fullness > 70 && byOrder.fullness < 86, `${byOrder.fullness}`);
});
