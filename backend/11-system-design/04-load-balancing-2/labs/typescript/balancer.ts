import { createServer, request, type IncomingMessage, type ServerResponse } from "node:http";

export type Backend = { url: URL; active: number; served: number; healthy: boolean; fails: number; oks: number };
export type Pick = (backends: Backend[]) => Backend;

export function roundRobin(): Pick {
  let next = 0;
  return (bs) => bs[next++ % bs.length];
}

export type Options = {
  checkEveryMs?: number;   // ask each backend for /health this often; no checks if left out
  failsToRemove?: number;  // failed checks in a row before a backend is taken out (default 2)
  oksToReturn?: number;    // passed checks in a row before it's put back (default 2)
  retry?: boolean;         // if a GET can't reach its backend, try another one once
};

// Lesson 03's balancer, grown: it sends requests only to healthy backends, checks their health on a timer,
// and can retry a GET that couldn't reach its backend.
export function balancer(urls: string[], pick: Pick, o: Options = {}) {
  const backends: Backend[] = urls.map((u) => ({ url: new URL(u), active: 0, served: 0, healthy: true, fails: 0, oks: 0 }));

  function forward(req: IncomingMessage, res: ServerResponse, body: Buffer, tried: Set<Backend>) {
    const choices = backends.filter((b) => b.healthy && !tried.has(b));
    if (choices.length === 0) { res.statusCode = 503; res.end(); return; }
    const b = pick(choices);
    tried.add(b);
    b.active++;
    b.served++;
    let finished = false;
    const done = () => { if (!finished) { finished = true; b.active--; } };
    const upstream = request(
      { host: b.url.hostname, port: b.url.port, path: req.url, method: req.method, headers: req.headers, agent: false },
      (answer) => {
        res.writeHead(answer.statusCode!, answer.headers);
        answer.pipe(res);
        answer.on("end", done);
        answer.on("error", () => { done(); res.destroy(); });
      });
    upstream.on("error", () => {
      done();
      // Only a GET is retried, and only if nothing was sent back yet: a POST might have been done once already.
      if (o.retry && req.method === "GET" && !res.headersSent) forward(req, res, body, tried);
      else if (!res.headersSent) { res.statusCode = 502; res.end(); }
    });
    upstream.end(body);
  }

  const server = createServer(async (req, res) => {
    const chunks: Buffer[] = [];
    for await (const c of req) chunks.push(c);
    forward(req, res, Buffer.concat(chunks), new Set());
  });

  function result(b: Backend, ok: boolean) {
    if (ok) {
      b.fails = 0;
      b.oks++;
      if (!b.healthy && b.oks >= (o.oksToReturn ?? 2)) b.healthy = true;
    } else {
      b.oks = 0;
      b.fails++;
      if (b.healthy && b.fails >= (o.failsToRemove ?? 2)) b.healthy = false;
    }
  }
  function check(b: Backend) {
    const r = request({ host: b.url.hostname, port: b.url.port, path: "/health", agent: false, timeout: o.checkEveryMs },
      (a) => { a.resume(); result(b, a.statusCode === 200); });
    r.on("timeout", () => r.destroy());
    r.on("error", () => result(b, false));
    r.end();
  }
  const timer = o.checkEveryMs ? setInterval(() => backends.forEach(check), o.checkEveryMs) : undefined;

  return { server, backends, stop: () => { clearInterval(timer); server.close(); } };
}
