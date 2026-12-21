import { createServer } from "node:http";
import { hostname } from "node:os";

// Mama Put's API with one fault for the mesh to handle: every FAIL_EVERY-th request this pod answers is a 503
// (0 turns it off). GREETING says which version answered, so a traffic split can be counted.
// GET /health is for the readiness probe and isn't counted, so probes never shift which request fails.
const port = Number(process.env.PORT ?? 3000);
const greeting = process.env.GREETING ?? "v1";
const failEvery = Number(process.env.FAIL_EVERY ?? 0);
let seen = 0;

createServer((req, res) => {
  res.setHeader("content-type", "application/json");
  if (req.url === "/health") return res.end("{}");
  seen++;
  res.statusCode = failEvery && seen % failEvery === 0 ? 503 : 200;
  res.end(JSON.stringify({ greeting, host: hostname(), seen }));
}).listen(port, () => console.log(`listening on ${port}`));
