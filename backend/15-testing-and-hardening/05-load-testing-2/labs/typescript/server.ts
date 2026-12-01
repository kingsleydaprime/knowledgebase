import { createServer } from "node:http";

// The menu server from Load Testing 1 (20 ms of CPU a request, 50 a second at most), with one option:
// MAX_IN_FLIGHT, which answers 503 at once when that many requests are already waiting, instead of queueing them.
const busy = (ms: number) => { const end = performance.now() + ms; while (performance.now() < end); };
const limit = Number(process.env.MAX_IN_FLIGHT ?? Infinity);
let inFlight = 0;
const server = createServer((_, res) => {
  if (inFlight >= limit) { res.statusCode = 503; res.setHeader("retry-after", "1"); res.end(); return; }
  inFlight++;
  setImmediate(() => { busy(20); res.end('{"dishes":42}'); inFlight--; });
});
server.listen(Number(process.argv[2]), "127.0.0.1", () => process.send?.("ready"));
