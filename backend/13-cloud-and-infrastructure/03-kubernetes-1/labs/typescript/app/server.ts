import { createServer } from "node:http";
import { hostname } from "node:os";

// Mama Put's API from Containers 2, with what Kubernetes needs to look after it:
//   GET /health/ready  readiness: 200 normally, 503 while draining, so the pod is taken out of the Service first
//   GET /health/live   liveness: 500 once the server is broken, so Kubernetes restarts the container
//   POST /break        breaks it on purpose (a stuck event loop, a lost connection pool)
//   POST /leak         allocates memory until the container passes its memory limit
//   DRAIN_MS           how long to keep answering after SIGTERM, while Kubernetes removes the pod from the Service
const port = Number(process.env.PORT ?? 3000);
const greeting = process.env.GREETING ?? "hello";
const drainMs = Number(process.env.DRAIN_MS ?? 0);
const graceful = process.env.HANDLE_SIGTERM === "1";
let draining = false, broken = false;
const hoard: Buffer[] = [];

const server = createServer((req, res) => {
  const send = (status: number, body: object) => {
    res.statusCode = status;
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify({ greeting, host: hostname(), ...body }));
  };
  if (req.url === "/health/ready") return send(draining || broken ? 503 : 200, { draining });
  if (req.url === "/health/live") return send(broken ? 500 : 200, { broken });
  if (req.url === "/break" && req.method === "POST") { broken = true; return send(200, {}); }
  if (req.url === "/leak" && req.method === "POST") {
    setInterval(() => hoard.push(Buffer.alloc(16 * 1024 * 1024, 1)), 50);
    return send(200, {});
  }
  send(broken ? 500 : 200, {});
});
server.listen(port, () => console.log(`listening on ${port}`));

if (graceful) {
  process.on("SIGTERM", () => {
    draining = true;                                          // readiness fails: no new traffic is sent here
    setTimeout(() => server.close(() => process.exit(0)), drainMs);
  });
}
