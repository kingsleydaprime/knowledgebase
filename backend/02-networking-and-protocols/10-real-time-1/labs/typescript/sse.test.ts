import { test } from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { startSse } from "./sse.ts";

test("streams events to a connected screen", async () => {
  const { server, publish, screens } = startSse(0, 30);
  await once(server, "listening");
  const { port } = server.address() as AddressInfo;
  const res = await fetch(`http://127.0.0.1:${port}/events`);
  assert.equal(res.headers.get("content-type"), "text/event-stream");
  const reader = res.body!.getReader();
  const text = new TextDecoder();
  let got = text.decode((await reader.read()).value);
  assert.equal(got, ": connected\n\n");

  publish(42, "order-paid", { order: 42 });
  while (!got.includes("order-paid")) got += text.decode((await reader.read()).value);
  assert.match(got, /id: 42\nevent: order-paid\ndata: \{"order":42\}\n\n/);

  while (!got.includes("heartbeat")) got += text.decode((await reader.read()).value);
  await reader.cancel();
  await new Promise((r) => setTimeout(r, 30));
  assert.equal(screens.size, 0); // cleaned up when the screen left
  server.close();
});
