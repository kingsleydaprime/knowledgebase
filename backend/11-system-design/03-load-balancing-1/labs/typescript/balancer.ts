import { createServer, request } from "node:http";

export type Backend = { url: URL; active: number; served: number };
export type Pick = (backends: Backend[]) => Backend;

// Each backend in turn, whatever it's doing.
export function roundRobin(): Pick {
  let next = 0;
  return (bs) => bs[next++ % bs.length];
}

// The backend with the fewest requests in flight right now. A slow backend holds its requests longer, so it
// has more in flight and is chosen less, without the balancer ever measuring its speed.
export function leastConnections(): Pick {
  return (bs) => bs.reduce((best, b) => (b.active < best.active ? b : best));
}

// A layer 7 load balancer: accept an HTTP request, choose a backend, forward the request to it, and copy its
// answer back. It counts what each backend has in flight and how many it has served.
export function balancer(urls: string[], pick: Pick) {
  const backends: Backend[] = urls.map((u) => ({ url: new URL(u), active: 0, served: 0 }));
  const server = createServer((req, res) => {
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
  return { server, backends };
}
