import { createServer } from "node:http";

// Mama Put's menu endpoint as one Node process: 20 ms of CPU a request, so at most 50 requests a second.
// Run on its own so its busy loop can't disturb the load generator's clock: node server.ts <port>
const busy = (ms: number) => { const end = performance.now() + ms; while (performance.now() < end); };
const server = createServer((_, res) => { busy(20); res.end('{"dishes":42}'); });
server.listen(Number(process.argv[2]), "127.0.0.1", () => process.send?.("ready"));
