import { createServer } from "node:http";
import type { Socket } from "node:net";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A backend that takes `ms` for each request (many at once), answers GET /health, and can stop two ways.
export function backend(name: string, ms: number) {
  let draining = false;
  const sockets = new Set<Socket>();
  const server = createServer(async (req, res) => {
    if (req.url === "/health") {
      res.statusCode = draining ? 503 : 200;   // "don't send me new work", while still finishing what it has
      res.end();
      return;
    }
    await sleep(ms);
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify({ backend: name }));
  });
  server.on("connection", (s) => { sockets.add(s); s.on("close", () => sockets.delete(s)); });
  return {
    server,
    // A crash: every connection is cut at once, including requests half done.
    kill() {
      server.close();
      for (const s of sockets) s.destroy();
    },
    // A clean stop: fail health checks so the balancer stops sending new requests, wait long enough for it to
    // notice, then stop accepting connections and let the requests in flight finish.
    async drain(noticeMs: number) {
      draining = true;
      await sleep(noticeMs);
      await new Promise((ok) => server.close(ok));
    },
  };
}
