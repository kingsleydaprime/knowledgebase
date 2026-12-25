// Run through ../shared/with-postgres.sh.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import pg from "pg";
import { fakeRepo, pgRepo, schema, spentAfter } from "./orders.ts";

const db = new pg.Pool({ max: 10 });
const report = (s: string) => console.log(`  # ${s}`);
before(() => db.query(`DROP TABLE IF EXISTS orders, customers; ${schema}`));
after(() => db.end());

test("the same test, fake and real: the fake passes, PostgreSQL shows the bug", async () => {
  const results: Record<string, unknown> = {};
  for (const [name, repo] of [["fake", fakeRepo()], ["postgres", pgRepo(db)]] as const) {
    await repo.addOrder("08011111111", 5000);
    results[name] = await spentAfter(repo, "08011111111", 1500);
  }
  report(`spent after a ₦15 order: fake ${JSON.stringify(results.fake)}, postgres ${JSON.stringify(results.postgres)}`);
  assert.equal(results.fake, 6500);
  assert.equal(results.postgres, "50001500");   // a string, concatenated: what production would have shown
});

test("the fake lets a duplicate email through if only its case differs; PostgreSQL's index refuses it", async () => {
  const fake = fakeRepo(), real = pgRepo(db);
  await fake.addCustomer("ada@mamaput.example");
  const fakeAccepted = await fake.addCustomer("Ada@MamaPut.example").then(() => true, () => false);
  await real.addCustomer("ada@mamaput.example");
  const realAccepted = await real.addCustomer("Ada@MamaPut.example").then(() => true, () => false);
  report(`Ada@MamaPut.example after ada@mamaput.example: fake ${fakeAccepted ? "accepted" : "refused"}, postgres ${realAccepted ? "accepted" : "refused"}`);
  assert.equal(fakeAccepted, true);
  assert.equal(realAccepted, false);
});

// Isolation: 200 tiny tests that each add an order and expect to be the only one for their phone.
async function suite(isolate: "none" | "truncate" | "rollback") {
  await db.query("TRUNCATE orders");
  let failed = 0;
  const t = performance.now();
  for (let i = 0; i < 200; i++) {
    const phone = `0809${i % 10}`;                         // ten phones, so tests collide if nothing isolates them
    if (isolate === "truncate") await db.query("TRUNCATE orders");
    const c = await db.connect();
    try {
      if (isolate === "rollback") await c.query("BEGIN");
      const repo = pgRepo(c);
      await repo.addOrder(phone, 1000);
      if (Number(await repo.spentBy(phone)) !== 1000) failed++;
      if (isolate === "rollback") await c.query("ROLLBACK");
    } finally { c.release(); }
  }
  return { failed, ms: performance.now() - t };
}

test("200 tests sharing a database: none isolated, truncate between, or a transaction rolled back", async () => {
  const none = await suite("none"), trunc = await suite("truncate"), roll = await suite("rollback");
  report(`failed: none ${none.failed}, truncate ${trunc.failed}, rollback ${roll.failed}; time: truncate ${trunc.ms.toFixed(0)} ms, rollback ${roll.ms.toFixed(0)} ms`);
  assert.equal(none.failed, 190);
  assert.equal(trunc.failed, 0);
  assert.equal(roll.failed, 0);
  assert.ok(roll.ms < trunc.ms, `${roll.ms} vs ${trunc.ms}`);
});
