import { createServer, request } from "node:http";

export type Backend = { url: URL; active: number; served: number };
export type Pick = (backends: Backend[]) => Backend;

export function roundRobin(): Pick {
  let next = 0;
  return (bs) => bs[next++ % bs.length];
}

// Lesson 03's balancer, with one addition: update() replaces the list of backends while it runs.
export function balancer(urls: string[], pick: Pick) {
  const backends: Backend[] = urls.map((u) => ({ url: new URL(u), active: 0, served: 0 }));
  const server = createServer((req, res) => {
    if (backends.length === 0) { res.statusCode = 503; res.end(); return; }
    const b = pick(backends);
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
      });
    upstream.on("error", () => { done(); res.statusCode = 502; res.end(); });
    req.pipe(upstream);
  });

  // Replace the list of backends, keeping the counts of the ones that stay.
  function update(urls: string[]) {
    const known = new Map(backends.map((b) => [b.url.href, b]));
    const next = urls.map((u) => known.get(new URL(u).href) ?? { url: new URL(u), active: 0, served: 0 });
    backends.splice(0, backends.length, ...next);
  }

  return { server, backends, update };
}
