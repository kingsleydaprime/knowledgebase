import { test } from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { startApi } from "./orders.ts";

test("orders resource: create, read, change, and the right status codes", async () => {
  const { server } = startApi(0);
  await once(server, "listening");
  const base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  const json = { "Content-Type": "application/json" };

  const created = await fetch(`${base}/orders`, { method: "POST", headers: json, body: JSON.stringify({ dish: "jollof", plates: 2 }) });
  assert.equal(created.status, 201);
  assert.equal(created.headers.get("location"), "/orders/1");
  assert.deepEqual(await created.json(), { id: 1, dish: "jollof", plates: 2, status: "pending" });

  const one = await fetch(`${base}/orders/1`);
  assert.equal(one.status, 200);

  const paid = await fetch(`${base}/orders/1`, { method: "PATCH", headers: json, body: JSON.stringify({ status: "paid" }) });
  assert.equal((await paid.json()).status, "paid");

  const list = await fetch(`${base}/orders`);
  assert.equal((await list.json()).length, 1);

  const missing = await fetch(`${base}/orders/99`);
  assert.equal(missing.status, 404);
  await missing.body?.cancel();

  const del = await fetch(`${base}/orders/1`, { method: "DELETE" });
  assert.equal(del.status, 405);
  assert.equal(del.headers.get("allow"), "GET, PATCH");
  await del.body?.cancel();

  const put = await fetch(`${base}/orders`, { method: "PUT" });
  assert.equal(put.status, 405);
  assert.equal(put.headers.get("allow"), "GET, POST");
  await put.body?.cancel();

  const nowhere = await fetch(`${base}/menu/1/x`);
  assert.equal(nowhere.status, 404);
  await nowhere.body?.cancel();

  server.close();
});
