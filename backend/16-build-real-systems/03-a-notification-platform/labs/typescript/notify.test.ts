// No services needed: fake providers and a clock the test controls.
import { test } from "node:test";
import assert from "node:assert/strict";
import { notifier, type Provider } from "./notify.ts";

const report = (s: string) => console.log(`  # ${s}`);
const provider = (name: string, state = { down: false }): Provider & { state: { down: boolean } } =>
  ({ name, state, async send() { if (state.down) throw new Error(`${name} down`); } });
function setup(iso: string, prefs = {}) {
  let now = new Date(iso);
  const smsA = provider("sms-a"), smsB = provider("sms-b");
  const n = notifier({ clock: () => now, prefs, providers: { sms: [smsA, smsB], email: [provider("mail")], push: [provider("push")] } });
  return { n, smsA, smsB, at: (t: string) => { now = new Date(t); } };
}
const order = (id: string, customer = "ada") => ({ id, customer, kind: "order_update" as const, text: "Your jollof is on its way" });
const promo = (id: string, customer = "ada") => ({ id, customer, kind: "promo" as const, text: "Free dodo on Friday" });

test("preferences: Ada turned SMS off for order updates, so they come by push only", async () => {
  const { n } = setup("2026-11-30T12:00:00Z", { ada: { order_update: ["push"] } });
  await n.notify(order("e1"));
  await n.notify(order("e2", "bola"));
  report(`Ada: ${n.deliveries.filter((d) => d.event === "e1").map((d) => d.channel).join(", ")}; Bola (defaults): ${n.deliveries.filter((d) => d.event === "e2").map((d) => d.channel).join(", ")}`);
  assert.deepEqual(n.deliveries.filter((d) => d.event === "e1").map((d) => d.channel), ["push"]);
  assert.deepEqual(n.deliveries.filter((d) => d.event === "e2").map((d) => d.channel), ["sms", "push"]);
});

test("quiet hours: at 23:00 Lagos an order update goes now; a promo waits until 07:00", async () => {
  const t = setup("2026-11-30T22:00:00Z");                    // 23:00 in Lagos
  const r = [await t.n.notify(order("e3")), await t.n.notify(promo("e4"))];
  const releasedAtNight = await t.n.release();
  t.at("2026-12-01T06:05:00Z");                               // 07:05 in Lagos
  const releasedInMorning = await t.n.release();
  const promoAt = t.n.deliveries.find((d) => d.event === "e4")!.at;
  report(`at 23:00: order ${r[0]}, promo ${r[1]}; released at night ${releasedAtNight}, at 07:05 ${releasedInMorning} (sent ${promoAt})`);
  assert.deepEqual(r, ["sent", "deferred to 07:00"]);
  assert.equal(releasedAtNight, 0);
  assert.equal(releasedInMorning, 1);
});

test("the same event twice within a day is sent once", async () => {
  const { n } = setup("2026-11-30T12:00:00Z");
  const r = [await n.notify(order("e5")), await n.notify(order("e5"))];
  report(`e5 twice: ${r.join(", ")}; deliveries ${n.deliveries.length}`);
  assert.deepEqual(r, ["sent", "duplicate"]);
  assert.equal(n.deliveries.length, 2);                       // one event, sent by sms and push
});

test("8 promos in one day: 5 are sent, 3 are dropped; order updates aren't limited", async () => {
  const { n } = setup("2026-11-30T12:00:00Z");
  const r = [];
  for (let i = 0; i < 8; i++) r.push(await n.notify(promo(`p${i}`)));
  for (let i = 0; i < 8; i++) await n.notify(order(`o${i}`));
  report(`promos: ${r.filter((x) => x === "sent").length} sent, ${r.filter((x) => x === "over the daily limit").length} dropped; order updates sent ${new Set(n.deliveries.filter((d) => d.event.startsWith("o")).map((d) => d.event)).size}`);
  assert.equal(r.filter((x) => x === "sent").length, 5);
  assert.equal(new Set(n.deliveries.filter((d) => d.event.startsWith("o")).map((d) => d.event)).size, 8);
});

test("the main SMS provider is down: the second sends it; both down, it's kept to retry", async () => {
  const t = setup("2026-11-30T12:00:00Z");
  t.smsA.state.down = true;
  await t.n.notify(order("e6"));
  t.smsB.state.down = true;
  await t.n.notify(order("e7"));
  const via = t.n.deliveries.find((d) => d.event === "e6" && d.channel === "sms")?.via;
  report(`sms-a down: e6 went via ${via}; both down: e7 waiting to retry ${JSON.stringify(t.n.failed)}`);
  assert.equal(via, "sms-b");
  assert.deepEqual(t.n.failed, [{ event: "e7", channel: "sms" }]);
});
