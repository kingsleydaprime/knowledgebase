import { fork, type ChildProcess } from "node:child_process";
import { request } from "node:http";

// Start `n` copies of `script` with the same arguments, each its own process, and wait until all are listening.
// Grown from lesson 01: it now takes the script, so every later lesson can start its own server.
export async function startFleet(script: string, n: number, args: string[]) {
  const procs: ChildProcess[] = [];
  for (let i = 0; i < n; i++) {
    const p = fork(new URL(script, import.meta.url).pathname, args);
    await new Promise<void>((ok, fail) => { p.once("message", () => ok()); p.once("exit", fail); });
    procs.push(p);
  }
  const stop = () => Promise.all(procs.map((p) => new Promise((ok) => { p.once("exit", ok); p.kill(); })));
  return { pids: procs.map((p) => p.pid!), stop };
}

// One request on a new connection, so the kernel can hand each one to a different copy.
export function call(method: string, url: string): Promise<{ status: number; body: any }> {
  return new Promise((ok, fail) => {
    request(url, { method, agent: false }, (res) => {
      let body = "";
      res.on("data", (c) => (body += c));
      res.on("end", () => ok({ status: res.statusCode!, body: JSON.parse(body) }));
    }).on("error", fail).end();
  });
}
