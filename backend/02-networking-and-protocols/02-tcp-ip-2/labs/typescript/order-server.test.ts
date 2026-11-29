import { test } from "node:test";
import assert from "node:assert/strict";
import net from "node:net";
import { once } from "node:events";
import { LineBuffer } from "./line-buffer.ts";
import { startServer } from "./order-server.ts";

test("splits a stream into lines however it was cut", () => {
  const buffer = new LineBuffer();
  assert.deepEqual(buffer.push("ORDER jollof 2\nORD"), ["ORDER jollof 2"]);
  assert.equal(buffer.leftover, "ORD");
  assert.deepEqual(buffer.push("ER suya 1\n"), ["ORDER suya 1"]);
  assert.equal(buffer.leftover, "");
});

test("refuses a line longer than the limit", () => {
  const buffer = new LineBuffer(10);
  assert.throws(() => buffer.push("x".repeat(11)), /line too long/);
});

async function talk(port: number, writes: string[], expectLines: number): Promise<string> {
  return new Promise((resolve, reject) => {
    let got = "";
    const socket = net.connect(port, "127.0.0.1", async () => {
      for (const w of writes) {
        socket.write(w);
        await new Promise((r) => setTimeout(r, 20)); // force separate TCP writes
      }
    });
    socket.setEncoding("utf8");
    socket.on("data", (d: string) => {
      got += d;
      if (got.split("\n").length - 1 >= expectLines) { socket.end(); resolve(got); }
    });
    socket.on("error", reject);
  });
}

test("answers two orders that arrive cut in odd places", async () => {
  const server = startServer(0);
  await once(server, "listening");
  const { port } = server.address() as net.AddressInfo;
  const got = await talk(port, ["ORDER jollof 2\nORD", "ER suya 1\n"], 2);
  assert.equal(got, "OK 3000\nOK 2000\n");
  server.close();
});

test("hangs up on a client that goes quiet", async () => {
  const server = startServer(0, 50);
  await once(server, "listening");
  const { port } = server.address() as net.AddressInfo;
  const got = await talk(port, [], 1);
  assert.equal(got, "ERROR idle too long\n");
  server.close();
});
