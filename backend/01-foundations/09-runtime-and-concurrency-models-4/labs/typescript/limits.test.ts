import { test } from "node:test";
import assert from "node:assert/strict";
import { fakeDownstream, mapLimit, Pool } from "./limits.ts";

const report = (s: string) => console.log(`  # ${s}`);

test("an unbounded Promise.all sends everything at once; a limit is a limit", async () => {
  const flooded = fakeDownstream(20);
  await Promise.all(Array.from({ length: 1000 }, () => flooded.call()));
  assert.equal(flooded.state.maxInFlight, 1000); // a thousand calls at once to one downstream

  const limited = fakeDownstream(20);
  const start = performance.now();
  await mapLimit(Array.from({ length: 100 }), 10, () => limited.call());
  const took = performance.now() - start;
  report(`Promise.all: ${flooded.state.maxInFlight} at once | mapLimit 10: ${limited.state.maxInFlight} at once, ${Math.round(took)} ms`);
  assert.equal(limited.state.maxInFlight, 10);
  assert.ok(took >= 190); // 100 calls, 10 at a time, 20 ms each: 10 rounds
});

test("the connection pool is the real limit, and the wait for it is invisible unless you measure it", async () => {
  const pool = new Pool(10);
  const db = fakeDownstream(20);
  await Promise.all(Array.from({ length: 100 }, () => pool.use(() => db.call()))); // 100 requests at once
  const waits = pool.waitsMs;
  const average = waits.reduce((a, b) => a + b) / waits.length;
  report(`at most ${db.state.maxInFlight} queries at once; waits from 0 to ${Math.round(Math.max(...waits))} ms, average ${Math.round(average)} ms`);
  assert.equal(db.state.maxInFlight, 10);
  assert.equal(waits.filter((w) => w < 1).length, 10); // the first ten got a connection at once
  assert.ok(Math.max(...waits) >= 170, `longest wait ${Math.max(...waits)} ms`); // the last waited nine rounds of 20 ms
  assert.ok(average >= 80, `average wait ${average} ms`); // 0 to 180 ms in steps: about 90 ms, for a 20 ms query
});
