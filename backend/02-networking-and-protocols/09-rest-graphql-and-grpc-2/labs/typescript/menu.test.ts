import { test } from "node:test";
import assert from "node:assert/strict";
import { FakeDb, menuBatched, menuNaive } from "./menu.ts";

test("naive resolvers send 1 + 20 queries", async () => {
  const db = new FakeDb();
  await menuNaive(db);
  assert.equal(db.queries, 21);
});

test("the batch loader sends 2, with the same answer", async () => {
  const a = new FakeDb();
  const b = new FakeDb();
  assert.deepEqual(await menuBatched(b), await menuNaive(a));
  assert.equal(b.queries, 2);
});
