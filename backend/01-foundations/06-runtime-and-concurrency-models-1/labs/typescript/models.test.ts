import { test } from "node:test";
import assert from "node:assert/strict";
import { inProgress, queueGrowthPerSecond, simulate, throughput } from "./models.ts";

const report = (s: string) => console.log(`  # ${s}`);

test("Little's law: how many threads are busy", () => {
  assert.equal(inProgress(150, 0.1), 15); // a normal day: 150 requests/s at 100 ms
  assert.equal(inProgress(150, 2), 300); // the database slows to 2 s: 300 needed, and the pool has 200
  assert.equal(inProgress(150, 0.5), 75); // a 500 ms timeout caps how long a request can hold a thread
});

test("a pool of 200 at 2 s each finishes 100 a second, so the line grows by 50 a second", () => {
  assert.equal(throughput(200, 2), 100);
  assert.equal(queueGrowthPerSecond(150, 200, 2), 50);
  assert.equal(queueGrowthPerSecond(150, 200, 0.1), 0); // a normal day: 2,000 a second possible
  assert.equal(queueGrowthPerSecond(150, 200, 0.5), 0); // with the timeout: 400 a second possible
});

test("after 10 seconds of a slow database, 500 requests are waiting for a thread", () => {
  const rows = simulate(150, 200, 2, 10);
  report(rows.map((r) => r.waiting).join(", "));
  assert.equal(rows.at(-1)!.waiting, 500);
});

test("doubling the pool to 400 only helps while the database stays at 2 s", () => {
  assert.equal(queueGrowthPerSecond(150, 400, 2), 0); // 200 a second: keeps up
  assert.ok(Math.abs(queueGrowthPerSecond(150, 400, 3) - 50 / 3) < 1e-9); // 3 s: 133 a second, about 17 behind every second
  assert.equal(inProgress(150, 3), 450); // and 450 queries at once on a database that's already struggling
});
