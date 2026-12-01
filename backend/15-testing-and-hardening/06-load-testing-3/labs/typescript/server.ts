import { randomBytes, scryptSync } from "node:crypto";
import { createServer } from "node:http";
import { WebSocketServer, type WebSocket } from "ws";

// Mama Put for a long load test: logins, the menu, and live order updates over WebSockets.
//   POST /login       checks a password with scrypt, slow on purpose (about 50 ms of CPU), returns a token
//   GET  /menu        needs a token; LEAK=1 makes it remember every request it served, for ever
//   GET  /stats       live heap after garbage collection (run with --expose-gc), and open sockets
//   WS   /live        each connection gets every order update; POST /broadcast sends one to all of them
const SALT = randomBytes(16), HASH = scryptSync("jollof-rice", SALT, 64, { N: 16384 });
const tokens = new Set<string>();
const seen: string[] = [];
const sockets = new Set<WebSocket>();

const server = createServer((req, res) => {
  const send = (status: number, body: object) => { res.statusCode = status; res.end(JSON.stringify(body)); };
  if (req.url === "/login" && req.method === "POST") {
    const ok = scryptSync("jollof-rice", SALT, 64, { N: 16384 }).equals(HASH);
    const token = randomBytes(16).toString("hex");
    if (ok) tokens.add(token);
    return send(ok ? 200 : 401, { token });
  }
  if (req.url === "/stats") {
    (globalThis as { gc?: () => void }).gc?.();
    return send(200, { heap: process.memoryUsage().heapUsed, sockets: sockets.size });
  }
  if (req.url === "/broadcast" && req.method === "POST") {
    const msg = JSON.stringify({ order: 512, status: "on its way", sent: Date.now() });
    for (const s of sockets) s.send(msg);
    return send(200, { to: sockets.size });
  }
  if (!tokens.has((req.headers.authorization ?? "").replace("Bearer ", ""))) return send(401, {});
  if (process.env.LEAK === "1") seen.push(`${req.headers.authorization} ${Date.now()} ${"x".repeat(200)}`);
  send(200, { dishes: 42 });
});
new WebSocketServer({ server, path: "/live" }).on("connection", (s) => {
  sockets.add(s);
  s.on("close", () => sockets.delete(s));
});
server.listen(Number(process.argv[2]), "127.0.0.1", () => process.send?.("ready"));
