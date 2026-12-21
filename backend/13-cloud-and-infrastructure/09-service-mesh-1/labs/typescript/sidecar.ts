import { createServer, type IncomingMessage } from "node:http";
import { randomUUID } from "node:crypto";

export type Options = {
  target: string;     // the service this sidecar sends to, e.g. "http://menu:3000"
  retries: number;    // extra tries for a GET or HEAD that fails
  timeoutMs: number;  // give up on one try after this long
};

// A tiny sidecar. The app sends its calls here instead of straight to the service. The sidecar retries
// safe requests that fail, cuts off slow ones and gives each request an id, so the app's code does none of it.
export function sidecar(o: Options) {
  const stats = { requests: 0, retried: 0, failed: 0 };
  const server = createServer(async (req, res) => {
    stats.requests++;
    const safe = req.method === "GET" || req.method === "HEAD";   // only these are safe to send twice
    const body = safe ? undefined : await read(req);
    const id = String(req.headers["x-request-id"] ?? randomUUID());
    const headers: Record<string, string> = { "x-request-id": id };
    if (req.headers["content-type"]) headers["content-type"] = String(req.headers["content-type"]);
    for (let attempt = 0; ; attempt++) {
      const last = !safe || attempt === o.retries;
      try {
        const r = await fetch(o.target + req.url, { method: req.method, headers, body, signal: AbortSignal.timeout(o.timeoutMs) });
        if (r.status < 500 || last) {
          if (r.status >= 500) stats.failed++;
          res.writeHead(r.status, { "content-type": "application/json", "x-request-id": id });
          return res.end(Buffer.from(await r.arrayBuffer()));
        }
      } catch {   // timed out, or the service couldn't be reached
        if (last) {
          stats.failed++;
          res.writeHead(504, { "content-type": "application/json", "x-request-id": id });
          return res.end(JSON.stringify({ error: "the service was too slow or unreachable" }));
        }
      }
      stats.retried++;
    }
  });
  return { server, stats };
}

function read(req: IncomingMessage) {
  return new Promise<Buffer>((ok) => {
    const parts: Buffer[] = [];
    req.on("data", (c) => parts.push(c));
    req.on("end", () => ok(Buffer.concat(parts)));
  });
}
