import { createServer } from "node:http";
import type { AddressInfo } from "node:net";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A stand-in menu service with two faults: every `failEvery`th request it receives gets a 503, and
// GET /slow takes `slowMs`. It counts requests and remembers the last x-request-id it was sent.
export async function flakyMenu(failEvery: number, slowMs: number) {
  const state = { seen: 0, lastId: "" };
  const server = createServer(async (req, res) => {
    state.seen++;
    state.lastId = String(req.headers["x-request-id"] ?? "");
    res.setHeader("content-type", "application/json");
    if (req.url === "/slow") await sleep(slowMs);
    if (state.seen % failEvery === 0) { res.statusCode = 503; return res.end('{"error":"busy"}'); }
    res.end(req.method === "POST" ? '{"saved":true}' : '{"id":1,"name":"jollof"}');
  });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  return { url: `http://127.0.0.1:${(server.address() as AddressInfo).port}`, state, close: () => server.close() };
}
