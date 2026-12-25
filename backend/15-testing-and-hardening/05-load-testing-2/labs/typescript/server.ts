import { createServer } from "node:http";

// The menu server from Load Testing 1 (50 a second at most), with two changes. The 20 ms is now a wait for the
// one database connection, not CPU work, so Node stays free to answer the door. And there's one option:
// MAX_IN_FLIGHT, which answers 503 at once when that many requests are already waiting, instead of queueing them.
const limit = Number(process.env.MAX_IN_FLIGHT ?? Infinity);
let inFlight = 0;
let lastQuery = Promise.resolve();
// One connection does one query at a time: each query starts when the one before it ends.
const query = () => (lastQuery = lastQuery.then(() => new Promise<void>((done) => setTimeout(done, 20))));

const server = createServer(async (_, res) => {
  if (inFlight >= limit) { res.statusCode = 503; res.setHeader("retry-after", "1"); res.end(); return; }
  inFlight++;
  await query();
  res.end('{"dishes":42}');
  inFlight--;
});
server.listen(Number(process.argv[2]), "127.0.0.1", () => process.send?.("ready"));
