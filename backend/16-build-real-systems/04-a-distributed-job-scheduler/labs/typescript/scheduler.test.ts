// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { finish, tick } from "./scheduler.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("scheduler.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
beforeEach(() => db.query(`DROP TABLE IF EXISTS runs, schedules; ${schema}`));
after(() => db.end());

const T0 = Date.parse("2026-12-01T09:00:00Z");                  // 10:00 in Lagos
const at = (s: number) => new Date(T0 + s * 1000);               // s seconds after 10:00
const hhmm = (d: Date) => new Date(d.getTime() + 3600_000).toISOString().slice(11, 16);   // Lagos time
const schedule = (name: string, every_s: number, lease_s: number, first = 0) =>
  db.query("INSERT INTO schedules (name, every_s, lease_s, next_due) VALUES ($1, $2, $3, $4)", [name, every_s, lease_s, at(first)]);
const runCount = async () => Number((await db.query("SELECT count(*) AS n FROM runs")).rows[0].n);

test("three copies with their own timers run every slot three times; three copies ticking the table run it once", async () => {
  // Each copy keeps its own timer, as setInterval in every copy of the app would.
  let ownTimers = 0;
  for (const _copy of ["a", "b", "c"]) for (let slot = 0; slot < 12; slot++) ownTimers++;

  await schedule("release-promos", 300, 120);
  const won: Record<string, number> = {};
  for (let slot = 0; slot < 12; slot++) {
    const now = at(slot * 300);
    const results = await Promise.all(["a", "b", "c"].map((copy) => tick(db, copy, now)));
    const claimed = results.flat();
    assert.equal(claimed.length, 1);                              // one copy got it; the others skipped it
    const [copy] = ["a", "b", "c"].filter((_, i) => results[i].length);
    won[copy] = (won[copy] ?? 0) + 1;
    await finish(db, claimed[0].id!, new Date(now.getTime() + 20_000));
  }
  const perSlot = (await db.query("SELECT max(n) AS m FROM (SELECT count(*) AS n FROM runs GROUP BY due) x")).rows[0].m;
  report(`an hour of a 5-minute job on 3 copies: own timers ${ownTimers} runs; the table ${await runCount()} runs, at most ${perSlot} per slot (won by ${JSON.stringify(won)})`);
  assert.equal(ownTimers, 36);
  assert.equal(await runCount(), 12);
  assert.equal(Number(perSlot), 1);
});

test("after 32 minutes with every copy down, the 5-minute job runs once, not seven times", async () => {
  await schedule("release-promos", 300, 120);                    // first due at 10:00
  const out = await tick(db, "a", at(32 * 60));                  // the first tick after the outage: 10:32
  const next = (await db.query("SELECT next_due FROM schedules")).rows[0].next_due;
  report(`at 10:32: ${out.length} run, for the ${hhmm(out[0].due)} slot, ${out[0].missed} older slots folded into it; next due ${hhmm(next)}`);
  assert.equal(out.length, 1);
  assert.equal(hhmm(out[0].due), "10:30");
  assert.equal(out[0].missed, 6);
  assert.equal(hhmm(next), "10:35");
});

test("a run that takes longer than the interval: the next slot is skipped, not run on top of it", async () => {
  await schedule("reconcile", 60, 600);                          // every minute; a run may take up to 10
  const first = await tick(db, "a", at(0));
  const during = await tick(db, "b", at(60));                    // the first run is still going
  await finish(db, first[0].id!, at(90));
  const afterwards = await tick(db, "c", at(120));
  report(`10:00 ${first[0].status}; 10:01 ${during[0].status}; finished 10:01:30; 10:02 ${afterwards[0].status}`);
  assert.equal(during[0].status, "skipped: still running");
  assert.equal(afterwards[0].status, "claimed");
  assert.equal(await runCount(), 2);
});

test("a copy dies mid-run: others wait for its lease, then take over; its late finish leaves the new lease alone", async () => {
  await schedule("reconcile", 60, 300);                          // every minute; a lease of 5 minutes
  const dead = await tick(db, "a", at(0));                       // copy a claims it, then crashes
  const skipped = [];
  for (let s = 60; s < 300; s += 60) skipped.push(...(await tick(db, "b", at(s))));
  const takeover = await tick(db, "b", at(300));
  await finish(db, dead[0].id!, at(310));                        // copy a's run was only slow, and finishes late
  const lease = (await db.query("SELECT run_id, lease_until FROM schedules")).rows[0];
  report(`a claimed 10:00 and went quiet; ${skipped.length} slots skipped while its lease held; b ${takeover[0].status} at 10:05; after a's late finish the lease is run ${lease.run_id} until ${hhmm(lease.lease_until)}`);
  assert.equal(skipped.length, 4);
  assert.ok(skipped.every((o) => o.status === "skipped: still running"));
  assert.equal(takeover[0].status, "claimed");
  assert.equal(Number(lease.run_id), takeover[0].id);
  assert.equal(hhmm(lease.lease_until), "10:10");
});
