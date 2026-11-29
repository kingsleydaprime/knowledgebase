import { test } from "node:test";
import assert from "node:assert/strict";
import { backoffDelay, withJitter } from "./reconnect.ts";
import { Heartbeat, OrderFeed } from "./order-feed.ts";

test("delays double from 1 s and stop at 30 s", () => {
  const delays = [1, 2, 3, 4, 5, 6, 7].map((a) => backoffDelay(a) / 1000);
  assert.deepEqual(delays, [1, 2, 4, 8, 16, 30, 30]);
});

test("jitter stays between 0 and the delay", () => {
  assert.equal(withJitter(8000, () => 0), 0);
  assert.equal(withJitter(8000, () => 0.5), 4000);
  assert.ok(withJitter(8000, () => 0.999) < 8000);
});

test("a screen that missed events gets exactly those", () => {
  const feed = new OrderFeed();
  for (const o of ["order 40 paid", "order 41 paid", "order 42 paid"]) feed.publish(o);
  assert.deepEqual(feed.since(1).map((e) => e.data), ["order 41 paid", "order 42 paid"]);
  assert.deepEqual(feed.since(3), []);
});

test("a screen gone too long must reload the snapshot", () => {
  const feed = new OrderFeed(2);
  for (let i = 1; i <= 5; i++) feed.publish(`event ${i}`); // keeps only 4 and 5
  assert.equal(feed.since(1), "too-old");
  assert.deepEqual(feed.since(3).map((e) => e.seq), [4, 5]);
});

test("no pong for longer than the timeout means the connection is dead", () => {
  const hb = new Heartbeat(0, 30_000);
  assert.equal(hb.isDead(25_000), false);
  hb.pong(25_000);
  assert.equal(hb.isDead(50_000), false);
  assert.equal(hb.isDead(56_000), true);
});
