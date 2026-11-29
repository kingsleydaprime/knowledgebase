import { test } from "node:test";
import assert from "node:assert/strict";
import { BreakerOpenError, CircuitBreaker, callsReachingBottom } from "./breaker.ts";

function setup() {
  let clock = 0;
  let calls = 0;
  const b = new CircuitBreaker({ failureLimit: 3, cooldownMs: 10_000, now: () => clock });
  const down = () => b.call(async () => { calls++; throw new Error("kitchen service down"); });
  const up = () => b.call(async () => { calls++; return "ok"; });
  return { b, down, up, calls: () => calls, tick: (ms: number) => { clock += ms; } };
}

test("three failures in a row open it, and then it stops calling", async () => {
  const s = setup();
  for (let i = 0; i < 3; i++) await assert.rejects(s.down(), /kitchen/);
  assert.equal(s.b.state, "open");
  await assert.rejects(s.up(), BreakerOpenError);
  assert.equal(s.calls(), 3); // the fourth call never reached the network
});

test("a success in between resets the count", async () => {
  const s = setup();
  await assert.rejects(s.down());
  await assert.rejects(s.down());
  await s.up();
  await assert.rejects(s.down());
  assert.equal(s.b.state, "closed");
});

test("after the cooldown, one test call decides", async () => {
  const s = setup();
  for (let i = 0; i < 3; i++) await assert.rejects(s.down());
  s.tick(10_000);
  assert.equal(await s.up(), "ok");
  assert.equal(s.b.state, "closed");

  for (let i = 0; i < 3; i++) await assert.rejects(s.down());
  s.tick(10_000);
  await assert.rejects(s.down(), /kitchen/); // the test call fails...
  assert.equal(s.b.state, "open"); // ...so it opens again, for another full cooldown
  s.tick(9_999);
  await assert.rejects(s.up(), BreakerOpenError);
});

test("while the test call is out, other calls fail fast", async () => {
  const s = setup();
  for (let i = 0; i < 3; i++) await assert.rejects(s.down());
  s.tick(10_000);
  let finish!: () => void;
  const probe = s.b.call(() => new Promise<string>((r) => (finish = () => r("ok"))));
  await assert.rejects(s.up(), BreakerOpenError);
  finish();
  assert.equal(await probe, "ok");
});

test("retries multiply down the layers", () => {
  assert.equal(callsReachingBottom(3, 3), 27);
  assert.equal(callsReachingBottom(3, 1), 3);
});
