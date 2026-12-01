import { fork, type ChildProcess } from "node:child_process";
import { request } from "node:http";

// Start `n` copies of serve.ts on one port, each its own process, and wait until every one is listening.
export async function startFleet(n: number, port: number, cpuMs: number) {
  const procs: ChildProcess[] = [];
  for (let i = 0; i < n; i++) {
    const p = fork(new URL("./serve.ts", import.meta.url).pathname, [String(port), String(cpuMs)]);
    await new Promise<void>((ok, fail) => { p.once("message", () => ok()); p.once("exit", fail); });
    procs.push(p);
  }
  const stop = () => Promise.all(procs.map((p) => new Promise((ok) => { p.once("exit", ok); p.kill(); })));
  return { pids: procs.map((p) => p.pid!), stop };
}

// One GET on a new connection (agent: false), so the kernel can hand each request to a different process.
export function get(url: string): Promise<any> {
  return new Promise((ok, fail) => {
    request(url, { agent: false }, (res) => {
      let body = "";
      res.on("data", (c) => (body += c));
      res.on("end", () => ok(JSON.parse(body)));
    }).on("error", fail).end();
  });
}

// Send `count` requests at once. Returns how long they all took and how many each process answered.
export async function load(url: string, count: number) {
  const start = performance.now();
  const answers = await Promise.all(Array.from({ length: count }, () => get(url)));
  const byPid: Record<number, number> = {};
  for (const a of answers) byPid[a.pid] = (byPid[a.pid] ?? 0) + 1;
  return { ms: Math.round(performance.now() - start), byPid };
}
