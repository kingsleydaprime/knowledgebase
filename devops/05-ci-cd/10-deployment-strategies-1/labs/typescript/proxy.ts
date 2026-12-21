import { createServer, request } from "node:http";

export type Backend = { url: string; weight: number };
export type Proxy = ReturnType<typeof proxy>;

// A tiny load balancer, standing in for nginx in front of the app. `set` changes where new requests go, at once,
// as `nginx -s reload` does; requests already in flight finish where they started. Weighted round robin:
// with weights 9 and 1, every 10 requests send 9 to the first and 1 to the second.
export function proxy(initial: Backend[]) {
  let pool = initial;
  let turn = 0;
  const pick = () => {
    const total = pool.reduce((n, b) => n + b.weight, 0);
    let x = turn++ % total;
    for (const b of pool) { if (x < b.weight) return b; x -= b.weight; }
    return pool[0];
  };
  const server = createServer((req, res) => {
    const b = pick();
    const up = request(new URL(req.url!, b.url), { method: req.method, headers: req.headers }, (a) => {
      res.writeHead(a.statusCode!, a.headers);
      a.pipe(res);
    });
    up.on("error", () => { res.statusCode = 502; res.end("backend down"); });
    req.pipe(up);
  });
  return { server, set: (next: Backend[]) => { pool = next; turn = 0; } };
}
