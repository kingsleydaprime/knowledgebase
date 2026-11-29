import { test } from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { TEXT, decodeFrame, encodeFrame } from "./ws-frames.ts";
import { startServer } from "./echo-server.ts";

test("unmasks the RFC 6455 Hello frame", () => {
  const frame = decodeFrame(Buffer.from("8185" + "37fa213d" + "7f9f4d5158", "hex"))!;
  assert.equal(frame.fin, true);
  assert.equal(frame.opcode, TEXT);
  assert.equal(frame.payload.toString(), "Hello");
  assert.equal(frame.size, 11);
});

test("waits for a frame that has only half arrived", () => {
  assert.equal(decodeFrame(Buffer.from("8185" + "37fa", "hex")), null);
});

test("uses the 126 length form for a 200-byte message", () => {
  const out = encodeFrame(TEXT, Buffer.alloc(200, 0x61));
  assert.deepEqual([...out.subarray(0, 4)], [0x81, 126, 0x00, 0xc8]);
  assert.equal(decodeFrame(out)!.payload.length, 200);
});

test("a real WebSocket client gets its message echoed and can close cleanly", async () => {
  const { server, stop } = startServer(0);
  await once(server, "listening");
  const { port } = server.address() as AddressInfo;
  const ws = new WebSocket(`ws://127.0.0.1:${port}/live`);
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
  ws.send("order 42 is paid");
  const reply = await new Promise<string>((resolve) => { ws.onmessage = (e) => resolve(String(e.data)); });
  assert.equal(reply, "order 42 is paid");
  ws.send("x".repeat(70_000)); // the 127 length form
  const big = await new Promise<string>((resolve) => { ws.onmessage = (e) => resolve(String(e.data)); });
  assert.equal(big.length, 70_000);
  const closed = new Promise<CloseEvent>((resolve) => { ws.onclose = resolve; });
  ws.close(1000, "done");
  assert.equal((await closed).code, 1000);
  stop();
});
