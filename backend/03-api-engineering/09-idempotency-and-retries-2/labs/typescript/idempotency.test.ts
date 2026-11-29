import { test } from "node:test";
import assert from "node:assert/strict";
import { IdempotencyStore, backoff, sendWithRetries, type Reply } from "./idempotency.ts";

function kitchen() {
  const orders: { id: number; dish: string }[] = [];
  const create = async (body: string): Promise<Reply> => {
    const order = { id: orders.length + 1, dish: JSON.parse(body).dish };
    orders.push(order);
    return { status: 201, body: order };
  };
  return { orders, create };
}

test("the same key twice makes one order and the same answer", async () => {
  const store = new IdempotencyStore();
  const { orders, create } = kitchen();
  const body = '{"dish":"jollof"}';
  const first = await store.run("chops-app:k1", body, 0, () => create(body));
  const again = await store.run("chops-app:k1", body, 1000, () => create(body));
  assert.equal(orders.length, 1);
  assert.deepEqual(again, { ...first, replayed: true });
});

test("a second request while the first is running gets 409", async () => {
  const store = new IdempotencyStore();
  const { orders, create } = kitchen();
  const body = '{"dish":"suya"}';
  let finish!: () => void;
  const slow = store.run("k", body, 0, async () => { await new Promise<void>((r) => (finish = r)); return create(body); });
  const second = await store.run("k", body, 0, () => create(body));
  assert.equal(second.status, 409);
  finish();
  assert.equal((await slow).status, 201);
  assert.equal(orders.length, 1);
});

test("the same key with a different body is refused", async () => {
  const store = new IdempotencyStore();
  const { create } = kitchen();
  await store.run("k", '{"dish":"jollof"}', 0, () => create('{"dish":"jollof"}'));
  const other = await store.run("k", '{"dish":"suya"}', 0, () => create('{"dish":"suya"}'));
  assert.equal(other.status, 422);
});

test("if the work fails, the key is free for a retry; after a day it's forgotten", async () => {
  const store = new IdempotencyStore();
  const { orders, create } = kitchen();
  const body = '{"dish":"jollof"}';
  await assert.rejects(store.run("k", body, 0, async () => { throw new Error("database down"); }));
  assert.equal((await store.run("k", body, 0, () => create(body))).status, 201);
  const dayLater = await store.run("k", body, 24 * 3600 * 1000 + 1, () => create(body));
  assert.equal(dayLater.replayed, undefined);
  assert.equal(orders.length, 2);
});

test("full jitter stays inside the capped window", () => {
  assert.deepEqual([0, 1, 2, 3, 4, 5].map((a) => backoff(a, 100, 2000, () => 0.5)), [50, 100, 200, 400, 800, 1000]);
  assert.equal(backoff(3, 100, 2000, () => 0), 0);
});

test("retries 503 and honours Retry-After, but never retries 422", async () => {
  const waits: number[] = [];
  const sleep = async (ms: number) => { waits.push(ms); };
  const answers = [new Response(null, { status: 503 }), new Response(null, { status: 429, headers: { "Retry-After": "3" } }), new Response(null, { status: 201 })];
  const res = await sendWithRetries(async () => answers.shift()!, { attempts: 4, baseMs: 100, capMs: 2000, random: () => 0.5, sleep });
  assert.equal(res.status, 201);
  assert.deepEqual(waits, [50, 3000]);

  let calls = 0;
  const bad = await sendWithRetries(async () => { calls++; return new Response(null, { status: 422 }); }, { attempts: 4, baseMs: 100, capMs: 2000, sleep });
  assert.equal(bad.status, 422);
  assert.equal(calls, 1);
});

test("a lost response, retried with the same key, still makes one order", async () => {
  const store = new IdempotencyStore();
  const { orders, create } = kitchen();
  const body = '{"dish":"jollof"}';
  let attempt = 0;
  const send = async () => {
    const reply = await store.run("chops-app:k9", body, 0, () => create(body));
    if (attempt++ === 0) throw new Error("timeout: the order was made, but the answer never arrived");
    return new Response(JSON.stringify(reply.body), { status: reply.status });
  };
  const res = await sendWithRetries(send, { attempts: 3, baseMs: 100, capMs: 2000, sleep: async () => {} });
  assert.equal(res.status, 201);
  assert.deepEqual(await res.json(), { id: 1, dish: "jollof" });
  assert.equal(orders.length, 1);
});
