import { test } from "node:test";
import assert from "node:assert/strict";
import net from "node:net";
import { once } from "node:events";
import { parseHead, respond, startServer } from "./tiny-http.ts";

test("parses the request line and headers", () => {
  const head = parseHead("POST /orders HTTP/1.1\r\nHost: mamaput.example\r\nContent-Length: 25");
  assert.equal(head.method, "POST");
  assert.equal(head.path, "/orders");
  assert.equal(head.headers["host"], "mamaput.example");
  assert.equal(head.headers["content-length"], "25");
});

test("Content-Length counts bytes: the naira sign is 3 bytes", () => {
  assert.equal("₦1500".length, 5);
  assert.match(respond(200, "OK", "₦1500"), /Content-Length: 7\r\n/);
  assert.equal(Buffer.byteLength('{"dish":"jollof","qty":2}'), 25);
});

test("a real HTTP client can talk to it", async () => {
  const server = startServer(0);
  await once(server, "listening");
  const { port } = server.address() as net.AddressInfo;
  const base = `http://127.0.0.1:${port}`;

  const menu = await fetch(`${base}/menu`);
  assert.equal(menu.status, 200);
  assert.deepEqual(await menu.json(), { jollof: "₦1500", suya: "₦2000" });

  const made = await fetch(`${base}/orders`, { method: "POST", body: '{"dish":"jollof","qty":2}' });
  assert.equal(made.status, 201);
  assert.deepEqual(await made.json(), { dish: "jollof", qty: 2 });

  const bad = await fetch(`${base}/orders`, { method: "POST", body: "jollof please" });
  assert.equal(bad.status, 400);

  assert.equal((await fetch(`${base}/nope`)).status, 404);
  server.close();
});
