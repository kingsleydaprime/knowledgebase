import { test } from "node:test";
import assert from "node:assert/strict";
import { FrameStats, visibleColumns } from "./perf.ts";

test("twelve frames: the average looks fine, the worst doesn't", () => {
  const stats = new FrameStats(120);
  const times = [9.8, 10.1, 9.9, 10.4, 31.5, 10.0, 9.7, 18.2, 10.2, 9.9, 10.3, 10.0];
  for (const t of times) stats.add(t);
  const average = times.reduce((a, b) => a + b) / times.length;
  assert.equal(Math.round(average * 10) / 10, 12.5);
  assert.equal(stats.worst(), 31.5);
  assert.equal(stats.overBudget(), 2);
});

test("the ring keeps only the newest frames", () => {
  const stats = new FrameStats(3);
  for (const t of [40, 10, 10, 10]) stats.add(t);   // the 40 ms frame has been overwritten
  assert.equal(stats.count, 3);
  assert.equal(stats.worst(), 10);
});

test("visible columns for a camera position", () => {
  assert.deepEqual(visibleColumns(0, 640, 40), { first: 0, last: 19 });
  assert.deepEqual(visibleColumns(16, 640, 40), { first: 0, last: 20 });
  assert.deepEqual(visibleColumns(640, 640, 40), { first: 20, last: 39 });
  const { first, last } = visibleColumns(3000, 640, 200);
  assert.deepEqual([first, last], [93, 113]);
  console.log(`  # camera at 3000: ${(last - first + 1) * 11} tiles drawn instead of ${200 * 11}`);
});
