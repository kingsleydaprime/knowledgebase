import { test } from "node:test";
import assert from "node:assert/strict";
import { clientIp, fixedWindow, limitKey, slidingCounter, slidingLog } from "./windows.ts";

const MIN = 60_000;
// 100 requests in the last half-second before 12:01, then 100 in the first half-second after.
const boundary = [
  ...Array.from({ length: 100 }, (_, i) => 59_500 + i * 5),
  ...Array.from({ length: 100 }, (_, i) => 60_000 + i * 5),
];

test("at the minute boundary, the fixed window lets 200 through in one second", () => {
  assert.equal(fixedWindow(boundary, 100, MIN), 200);
  assert.equal(slidingLog(boundary, 100, MIN), 100);
  assert.equal(slidingCounter(boundary, 100, MIN), 101); // an estimate: one over, as the old minute weighs a little less
});

test("steady traffic under the limit is let through by all three", () => {
  const steady = Array.from({ length: 300 }, (_, i) => i * 1000); // one a second for 5 minutes
  for (const f of [fixedWindow, slidingLog, slidingCounter]) assert.equal(f(steady, 100, MIN), 300);
});

test("the sliding counter assumes last minute's requests were spread evenly", () => {
  // 80 requests in the first second of minute 0; then 60 requests a quarter of the way into minute 1.
  const times = [...Array.from({ length: 80 }, (_, i) => i * 10), ...Array.from({ length: 60 }, () => 75_000)];
  // estimate = 80 × 0.75 + n, so it allows n while 60 + n < 100: 40 of the 60.
  assert.equal(slidingCounter(times, 100, MIN), 80 + 40);
  // The exact log knows the 80 were more than a minute before 75 s, so it allows all 60.
  assert.equal(slidingLog(times, 100, MIN), 80 + 60);
});

test("the client's address: never trust X-Forwarded-For from strangers", () => {
  const lb = new Set(["10.0.0.5"]);
  assert.equal(clientIp("41.58.0.7", "1.2.3.4", lb), "41.58.0.7"); // straight from the internet: ignore the header
  assert.equal(clientIp("10.0.0.5", "41.58.0.7", lb), "41.58.0.7"); // via our load balancer
  assert.equal(clientIp("10.0.0.5", "1.2.3.4, 41.58.0.7", lb), "41.58.0.7"); // the client wrote 1.2.3.4 itself
  assert.equal(clientIp("10.0.0.5", undefined, lb), "10.0.0.5");
});

test("limit keys prefer the API key, and are per route", () => {
  assert.equal(limitKey("chops-app", "41.58.0.7", "POST /orders"), "key:chops-app:POST /orders");
  assert.equal(limitKey(undefined, "41.58.0.7", "POST /login"), "ip:41.58.0.7:POST /login");
});
