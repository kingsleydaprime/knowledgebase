import { test } from "node:test";
import assert from "node:assert/strict";
import net from "node:net";
import { once } from "node:events";
import { decodeChunked, encodeChunked, startServer } from "./chunked.ts";

const WIRE = "c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n";

test("encodes chunk sizes in hexadecimal", () => {
  assert.equal(encodeChunked(["Jollof rice ", "is ready"]).toString(), WIRE);
});

test("decodes back to the body", () => {
  assert.equal(decodeChunked(Buffer.from(WIRE)).toString(), "Jollof rice is ready");
  assert.equal(decodeChunked(encodeChunked(["₦", "1500"])).toString(), "₦1500");
});

test("Node's own server sends exactly these bytes", async () => {
  const server = startServer(0);
  await once(server, "listening");
  const { port } = server.address() as net.AddressInfo;
  const wire = await new Promise<string>((resolve, reject) => {
    let got = "";
    const socket = net.connect(port, "127.0.0.1", () =>
      socket.write("GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n"));
    socket.setEncoding("latin1");
    socket.on("data", (d: string) => (got += d));
    socket.on("end", () => resolve(got));
    socket.on("error", reject);
  });
  assert.match(wire, /Transfer-Encoding: chunked\r\n/);
  assert.ok(wire.endsWith("\r\n\r\n" + WIRE), wire);
  server.close();
});
