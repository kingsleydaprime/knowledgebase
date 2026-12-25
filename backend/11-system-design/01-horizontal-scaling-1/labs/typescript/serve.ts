import { createServer } from "node:http";

// `ms` milliseconds of pure CPU work: the stand-in for what really keeps a process busy (building JSON,
// rendering, pricing rules). While it runs, this process can't do anything else. It counts the CPU time this
// process has used, not the time on the clock, so a process waiting its turn for a core gets nothing done.
export function busy(ms: number) {
  const start = process.cpuUsage();
  let used = 0;
  while (used < ms * 1000) {
    const { user, system } = process.cpuUsage(start);   // in microseconds
    used = user + system;
  }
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
