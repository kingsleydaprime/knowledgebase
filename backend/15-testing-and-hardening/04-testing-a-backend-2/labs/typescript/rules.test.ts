// No services needed.
import { test } from "node:test";
import assert from "node:assert/strict";
import type { AddressInfo } from "node:net";
import { isTodayLagos, isTodayUtc, ordersApi, resetLinks } from "./rules.ts";

const report = (s: string) => console.log(`  # ${s}`);
// A clock the test moves by hand.
const fakeClock = (iso: string) => { let now = new Date(iso); return { clock: () => now, advance: (ms: number) => { now = new Date(now.getTime() + ms); } }; };

test("a reset link works at 59 minutes 59 seconds and not at 60 minutes, without waiting an hour", () => {
  const c = fakeClock("2026-11-30T09:00:00Z"), links = resetLinks(c.clock);
  const a = links.issue("ada@mamaput.example"), b = links.issue("bola@mamaput.example");
  c.advance(59 * 60_000 + 59_000);
  const justInTime = links.redeem(a);
  c.advance(1000);
  const tooLate = links.redeem(b);
  report(`at 59:59 → ${justInTime}; at 60:00 → ${tooLate}`);
  assert.equal(justInTime, "ada@mamaput.example");
  assert.equal(tooLate, null);
});

test("a reset link works once", () => {
  const links = resetLinks(fakeClock("2026-11-30T09:00:00Z").clock);
  const t = links.issue("ada@mamaput.example");
  assert.equal(links.redeem(t), "ada@mamaput.example");
  assert.equal(links.redeem(t), null);
});

test("'placed today?' in UTC is wrong for Lagos between 00:00 and 01:00 Lagos time", () => {
  // 00:30 in Lagos on 1 December is 23:30 UTC on 30 November. An order placed at 00:10 Lagos time is today.
  const c = fakeClock("2026-11-30T23:30:00Z");
  const placed = new Date("2026-11-30T23:10:00Z");
  const yesterdayEvening = new Date("2026-11-30T20:00:00Z");   // 21:00 Lagos on 30 November
  const r = { utc: [isTodayUtc(placed, c.clock), isTodayUtc(yesterdayEvening, c.clock)],
              lagos: [isTodayLagos(placed, c.clock), isTodayLagos(yesterdayEvening, c.clock)] };
  report(`at 00:30 Lagos: order from 00:10 today → utc ${r.utc[0]}, lagos ${r.lagos[0]}; order from 21:00 yesterday → utc ${r.utc[1]}, lagos ${r.lagos[1]}`);
  assert.deepEqual(r.lagos, [true, false]);
  assert.deepEqual(r.utc, [true, true]);          // the UTC version counts last night's order as today's
});

async function call(checkOwner: boolean, token: string | null, id: number) {
  const s = ordersApi(checkOwner);
  await new Promise<void>((ok) => s.listen(0, "127.0.0.1", () => ok()));
  const r = await fetch(`http://127.0.0.1:${(s.address() as AddressInfo).port}/orders/${id}`,
                        { headers: token ? { authorization: `Bearer ${token}` } : {} });
  s.close();
  return { status: r.status, body: await r.json() };
}

test("the three cases for every endpoint: allowed, not logged in, someone else's", async () => {
  for (const checkOwner of [false, true]) {
    const own = await call(checkOwner, "token-ada", 512);
    const anon = await call(checkOwner, null, 512);
    const other = await call(checkOwner, "token-ada", 513);
    report(`${checkOwner ? "checks the owner" : "forgets the owner"}: own ${own.status}, logged out ${anon.status}, Bola's order ${other.status}${other.status === 200 ? ` (leaks "${other.body.address}")` : ""}`);
    assert.equal(own.status, 200);
    assert.equal(anon.status, 401);
    assert.equal(other.status, checkOwner ? 404 : 200);
  }
});
