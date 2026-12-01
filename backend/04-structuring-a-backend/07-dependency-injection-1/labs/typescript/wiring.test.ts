import { test } from "node:test";
import assert from "node:assert/strict";
import { compose, OrdersService, WeldedOrdersService, type Pots, type Sms } from "./wiring.ts";

const report = (s: string) => console.log(`  # ${s}`);

// A fake SMS sender: it remembers what it was asked to send, and sends nothing.
const fakeSms = () => {
  const sent: string[] = [];
  const sms: Sms = { send: async (phone, text) => void sent.push(`${phone} ← ${text}`) };
  return { sms, sent };
};
const fakePots = (plates: Record<string, number>): Pots => ({
  platesLeft: (dish) => plates[dish] ?? 0,
  take: (dish, n) => void (plates[dish] -= n),
});

test("handed a fake pot and a fake SMS, the service is tested with no network", async () => {
  const { sms, sent } = fakeSms();
  const result = await new OrdersService(fakePots({ jollof: 3 }), sms).place("0803", [{ dish: "jollof", plates: 2 }]);
  report(sent[0]);
  assert.equal(result, "placed");
  assert.deepEqual(sent, ["0803 ← Mama Put: 2 jollof is on its way"]);
});

test("a sold-out order sends no text", async () => {
  const { sms, sent } = fakeSms();
  const result = await new OrdersService(fakePots({ jollof: 1 }), sms).place("0803", [{ dish: "jollof", plates: 2 }]);
  assert.equal(result, "sold out: jollof");
  assert.equal(sent.length, 0);
});

test("the composition root builds the real graph; a test swaps only the SMS sender", async () => {
  const { sms, sent } = fakeSms();
  const app = compose({ smsUrl: "http://127.0.0.1:9/sms", pots: { egusi: 3 } }, { sms });
  const first = await app.orders.place("0803", [{ dish: "egusi", plates: 2 }]);
  const second = await app.orders.place("0805", [{ dish: "egusi", plates: 2 }]);
  report(`${first}, then ${second}; egusi left: ${app.pots.platesLeft("egusi")}`);
  assert.deepEqual([first, second], ["placed", "sold out: egusi"]);
  assert.equal(sent.length, 1);
});

test("a service that builds its own SMS sender can't be tested without the real provider", async () => {
  await assert.rejects(new WeldedOrdersService().place("0803", [{ dish: "jollof", plates: 1 }]));
});
