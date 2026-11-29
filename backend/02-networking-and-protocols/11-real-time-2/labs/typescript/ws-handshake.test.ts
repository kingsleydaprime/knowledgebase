import { test } from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { acceptValue, startServer } from "./ws-handshake.ts";

test("matches the example in RFC 6455", () => {
  assert.equal(acceptValue("dGhlIHNhbXBsZSBub25jZQ=="), "s3pPLMBiTxaQ9kYGzzhZRbK+xOo=");
});

test("a real WebSocket client accepts our handshake", async () => {
  const { server, stop } = startServer(0);
  await once(server, "listening");
  const { port } = server.address() as AddressInfo;
  const ws = new WebSocket(`ws://127.0.0.1:${port}/live`);
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
  assert.equal(ws.readyState, WebSocket.OPEN);
  stop();
});

test("a plain HTTP request is told to upgrade", async () => {
  const { server, stop } = startServer(0);
  await once(server, "listening");
  const { port } = server.address() as AddressInfo;
  assert.equal((await fetch(`http://127.0.0.1:${port}/live`)).status, 426);
  stop();
});
