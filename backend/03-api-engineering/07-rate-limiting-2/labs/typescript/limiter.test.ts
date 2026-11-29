import { test } from "node:test";
import assert from "node:assert/strict";
import { AtomicStore, SplitStore, checkAtomic, checkSplit, rateLimitHeaders, take, type Bucket } from "./limiter.ts";

const rule = { capacity: 10, perSecond: 1 };

test("a burst of 10 is fine, the 11th waits a second", () => {
  let b: Bucket | undefined;
  const allowed: boolean[] = [];
  for (let i = 0; i < 11; i++) {
    const r = take(b, rule, 0);
    b = r.bucket;
    allowed.push(r.decision.allowed);
    if (i === 10) {
      assert.deepEqual(r.decision, { allowed: false, remaining: 0, retryAfter: 1, resetAfter: 10 });
      assert.equal(rateLimitHeaders(rule, r.decision)["Retry-After"], "1");
    }
  }
  assert.equal(allowed.filter(Boolean).length, 10);
  assert.equal(take(b, rule, 500).decision.allowed, false); // half a token
  assert.equal(take(take(b, rule, 500).bucket, rule, 1000).decision.allowed, true); // one whole token
});

test("an idle bucket fills up to its capacity, no further", () => {
  const r = take({ tokens: 0, last: 0 }, rule, 3_600_000);
  assert.equal(r.decision.remaining, 9); // 10 tokens, minus the one just spent
});

test("successful answers carry the headers too", () => {
  const h = rateLimitHeaders(rule, take(undefined, rule, 0).decision);
  assert.deepEqual(h, { "RateLimit-Limit": "10", "RateLimit-Remaining": "9", "RateLimit-Reset": "1" });
});

test("four servers, each with its own memory, let four times the limit through", async () => {
  const own = [new AtomicStore(), new AtomicStore(), new AtomicStore(), new AtomicStore()];
  const shared = new AtomicStore();
  let separate = 0;
  let together = 0;
  for (let i = 0; i < 40; i++) { // the load balancer sends request i to server i % 4
    if ((await checkAtomic(own[i % 4], "chops-app", rule, 0)).allowed) separate++;
    if ((await checkAtomic(shared, "chops-app", rule, 0)).allowed) together++;
  }
  assert.equal(separate, 40);
  assert.equal(together, 10);
});

test("read-then-write lets a burst through; one atomic step doesn't", async () => {
  const tight = { capacity: 5, perSecond: 1 };
  const s = new SplitStore();
  const racy = await Promise.all(Array.from({ length: 20 }, () => checkSplit(s, "k", tight, 0)));
  const a = new AtomicStore();
  const safe = await Promise.all(Array.from({ length: 20 }, () => checkAtomic(a, "k", tight, 0)));
  assert.equal(racy.filter((d) => d.allowed).length, 20); // every request read a full bucket
  assert.equal(safe.filter((d) => d.allowed).length, 5);
});
