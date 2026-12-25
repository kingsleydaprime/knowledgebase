// Run through ../shared/with-postgres.sh.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { randomInt } from "node:crypto";
import pg from "pg";
import { clickCounter, createLink, decode, encode, Lru, resolve, safeUrl, schema } from "./shortener.ts";

const db = new pg.Pool({ max: 10 });
const report = (s: string) => console.log(`  # ${s}`);
before(() => db.query(`DROP TABLE IF EXISTS links; DROP SEQUENCE IF EXISTS link_ids; ${schema}`));
after(() => db.end());

test("base 62 round-trips, and codes from a sequence never collide", () => {
  const codes = new Set<string>();
  for (let n = 238328n; n < 238328n + 100_000n; n++) {
    const c = encode(n);
    assert.equal(decode(c), n);
    codes.add(c);
  }
  report(`100,000 sequence ids → ${codes.size} distinct codes; first ${encode(238328n)}, 1 billionth ${encode(1_000_000_000n)}`);
  assert.equal(codes.size, 100_000);
});

test("random 5-character codes collide long before they run out (the birthday problem)", () => {
  const seen = new Set<string>();
  let collisions = 0;
  const ALPHA = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
  for (let i = 0; i < 100_000; i++) {
    const c = Array.from({ length: 5 }, () => ALPHA[randomInt(62)]).join("");
    if (seen.has(c)) collisions++;
    seen.add(c);
  }
  report(`100,000 random 5-character codes out of 916,132,832 possible: ${collisions} collisions (about 5.5 expected)`);
  assert.ok(collisions > 0);
});

test("only http(s) links to other sites are accepted", () => {
  const cases = ["https://mamaput.example/menu", "javascript:alert(1)", "ftp://x.ng/f", "https://mpt.ng/abcd", "not a url"];
  const ok = cases.map((u) => safeUrl(u, "mpt.ng"));
  report(cases.map((u, i) => `${u} → ${ok[i]}`).join("; "));
  assert.deepEqual(ok, [true, false, false, false, false]);
});

test("a small cache answers most redirects, because a few links get most clicks", async () => {
  const codes: string[] = [];
  for (let i = 0; i < 2000; i++) codes.push(await createLink(db, `https://mamaput.example/dish/${i}`));
  const cache = new Lru<string>(200);
  // Zipf-like popularity: link k is clicked about 1/k as often as link 1.
  const weights = codes.map((_, k) => 1 / (k + 1)), total = weights.reduce((a, b) => a + b, 0);
  const pick = () => { let r = Math.random() * total; for (let k = 0; k < codes.length; k++) { r -= weights[k]; if (r <= 0) return codes[k]; } return codes[0]; };
  for (let i = 0; i < 20_000; i++) assert.ok(await resolve(db, cache, pick()));
  const rate = cache.hits / (cache.hits + cache.misses);
  report(`20,000 redirects over 2,000 links with a 200-entry cache: hit rate ${(rate * 100).toFixed(0)}%, ${cache.misses} database reads`);
  assert.ok(rate > 0.5, `${rate}`);
});

test("counting clicks: an UPDATE per redirect against one batched UPDATE, same totals", async () => {
  const code = await createLink(db, "https://mamaput.example/jollof");
  let t = performance.now();
  for (let i = 0; i < 1000; i++) await db.query("UPDATE links SET clicks = clicks + 1 WHERE code = $1", [code]);
  const perClick = performance.now() - t;
  const counter = clickCounter(db);
  t = performance.now();
  for (let i = 0; i < 1000; i++) counter.count(code);
  await counter.flush();
  const batched = performance.now() - t;
  const { rows: [{ clicks }] } = await db.query("SELECT clicks FROM links WHERE code = $1", [code]);
  report(`1,000 clicks: ${perClick.toFixed(0)} ms as single UPDATEs, ${batched.toFixed(1)} ms counted in memory and flushed; total ${clicks}`);
  assert.equal(Number(clicks), 2000);
  assert.ok(batched * 10 < perClick, `${batched} vs ${perClick}`);
});
