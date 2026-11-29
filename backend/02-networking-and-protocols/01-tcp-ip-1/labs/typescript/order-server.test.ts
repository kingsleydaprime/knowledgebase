import { test } from "node:test";
import assert from "node:assert/strict";
import net from "node:net";
import { once } from "node:events";
import { answer, startServer } from "./order-server.ts";

test("prices an order line", () => {
  assert.equal(answer("ORDER jollof 2"), "OK 3000");
  assert.equal(answer("ORDER pizza 1"), "ERROR unknown dish");
  assert.equal(answer("ORDER suya 0"), "ERROR bad quantity");
  assert.equal(answer("HELLO"), "ERROR unknown command");
});

test("answers over a real TCP connection", async () => {
  const server = startServer(0);
  await once(server, "listening");
  const { port } = server.address() as net.AddressInfo;
  const reply = await new Promise<string>((resolve, reject) => {
    const socket = net.connect(port, "127.0.0.1", () => socket.write("ORDER suya 3\n"));
    socket.setEncoding("utf8");
    socket.on("data", (d: string) => { resolve(d); socket.end(); });
    socket.on("error", reject);
  });
  assert.equal(reply, "OK 6000\n");
  server.close();
});
