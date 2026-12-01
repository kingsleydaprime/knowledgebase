// Runs against whatever PostgreSQL the PG* environment variables point at: the lab's throwaway one locally,
// the postgres service container in GitHub Actions.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import pg from "pg";
import { placeOrder } from "./orders.ts";

const db = new pg.Pool();
before(() => db.query("DROP TABLE IF EXISTS orders; CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, portions int NOT NULL)"));
after(() => db.end());

test("an order is saved", async () => {
  const id = await placeOrder(db, "08011111111", 2);
  const { rows } = await db.query("SELECT portions FROM orders WHERE id = $1", [id]);
  assert.equal(rows[0].portions, 2);
});

test("zero portions is refused", async () => {
  await assert.rejects(placeOrder(db, "08011111111", 0), /at least 1/);
});
