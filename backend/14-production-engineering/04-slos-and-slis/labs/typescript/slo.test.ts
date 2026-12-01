// No services needed: 30 days of Mama Put's traffic, one entry per minute, with three incidents in it.
import { test } from "node:test";
import assert from "node:assert/strict";
import { alerts, budget, burnRate, naiveAlerts, sli, type Minute } from "./slo.ts";

const report = (s: string) => console.log(`  # ${s}`);
const DAY = 1440, PER_MIN = 1000, SLO = 0.999;
const at = (day: number, hour: number, minute = 0) => day * DAY + hour * 60 + minute;
const OUTAGE = at(10, 14), SLOW_BURN = at(20, 0), BLIP = at(25, 9);

// 1,000 requests a minute. Normally 1 bad request every 5 minutes. Day 10, 14:00: everything fails for
// 20 minutes. Day 20: 0.9% fail all day (a bad cache setting). Day 25, 09:00: 30% fail for one minute.
const minutes: Minute[] = Array.from({ length: 30 * DAY }, (_, i) => {
  let bad = i % 5 === 0 ? 1 : 0;
  if (i >= OUTAGE && i < OUTAGE + 20) bad = PER_MIN;
  else if (i >= SLOW_BURN && i < SLOW_BURN + DAY) bad = 9;
  else if (i === BLIP) bad = 300;
  return { total: PER_MIN, bad };
});
const when = (i: number) => `day ${Math.floor(i / DAY)} ${String(Math.floor((i % DAY) / 60)).padStart(2, "0")}:${String(i % 60).padStart(2, "0")}`;

test("30 days at 99.9%: 43,200 bad requests allowed, and the month spent 96% of it", () => {
  const s = sli(minutes), b = budget(SLO, minutes);
  report(`${s.total.toLocaleString()} requests, ${s.bad.toLocaleString()} bad, SLI ${(s.good * 100).toFixed(3)}%; budget ${b.allowed.toLocaleString()}, spent ${(b.spentShare * 100).toFixed(0)}%, ${b.left.toLocaleString()} left`);
  assert.equal(s.total, 43_200_000);
  assert.equal(b.allowed, 43_200);
  // 8,640 baseline, less the 293 baseline minutes the incidents replace, + 20,000 + 12,960 + 300
  assert.equal(s.bad, 41_607);
  assert.ok(b.spentShare > 0.9 && b.spentShare < 1, `${b.spentShare}`);
});

test("burn rates: the outage burns at 1,000 times the allowed rate, the slow day at about 9", () => {
  const outage = burnRate(minutes, OUTAGE + 4, 5, SLO), slow = burnRate(minutes, SLOW_BURN + 600, 360, SLO);
  report(`burn rate: outage (last 5 min) ${outage.toFixed(0)}, slow day (last 6 h) ${slow.toFixed(1)}`);
  assert.equal(Math.round(outage), 1000);
  assert.ok(slow > 8.5 && slow < 9.5, `${slow}`);
});

test("multi-window alerts: a page in the outage's first minutes, a ticket for the slow day, nothing for the blip", () => {
  const a = alerts(minutes, SLO);
  report(`alerts: ${a.map((x) => `${x.kind} at ${when(x.minute)}`).join("; ")}`);
  assert.deepEqual(a.map((x) => x.kind), ["page", "ticket"]);
  assert.ok(a[0].minute >= OUTAGE && a[0].minute <= OUTAGE + 2);
  assert.ok(a[1].minute > SLOW_BURN && a[1].minute < SLOW_BURN + 5 * 60);
});

test("the naive alert (error rate over 1% for 5 minutes) wakes someone for the blip and misses the slow day", () => {
  const n = naiveAlerts(minutes, 0.01);
  report(`naive alerts at: ${n.map(when).join("; ")}`);
  assert.ok(n.some((i) => i >= BLIP && i < BLIP + 5));
  assert.ok(!n.some((i) => i >= SLOW_BURN + 5 && i < SLOW_BURN + DAY));
});
