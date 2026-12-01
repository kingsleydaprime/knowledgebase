import { createServer } from "node:http";

// About `ms` milliseconds of pure CPU work: the stand-in for what really keeps a process busy (building JSON,
// rendering, pricing rules). While it runs, this process can't do anything else.
export function busy(ms: number) {
  const end = performance.now() + ms;
  let x = 0;
  while (performance.now() < end) x += Math.sqrt(x + 1);
  return x;
}

// One Mama Put server. GET /price does `cpuMs` of work and says which process answered.
// reusePort lets several processes listen on the same port; Linux shares new connections out between them.
export function serve(port: number, cpuMs: number) {
  const server = createServer((req, res) => {
    busy(cpuMs);
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify({ pid: process.pid, price: 1500 }));
  });
  return new Promise<typeof server>((ok) =>
    server.listen({ port, host: "127.0.0.1", reusePort: true }, () => ok(server)));
}

// Run on its own as a child process: node serve.ts <port> <cpuMs>
if (process.argv[1] === import.meta.filename) {
  await serve(Number(process.argv[2]), Number(process.argv[3]));
  process.send?.("ready");
}
