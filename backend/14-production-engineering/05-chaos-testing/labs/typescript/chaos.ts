import { createServer, request } from "node:http";
import type { AddressInfo } from "node:net";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A proxy that sits between a service and its dependency and makes the dependency misbehave on purpose:
// slow by `latencyMs`, failing a share `failRate` of calls with 503, or `down` entirely. Tools like Toxiproxy
// do this in real systems. It counts every call that reaches it.
export async function chaosProxy(target: string) {
  const faults = { latencyMs: 0, failRate: 0, down: false, calls: 0 };
  const server = createServer(async (req, res) => {
    faults.calls++;
    if (faults.down) { req.socket.destroy(); return; }
    await sleep(faults.latencyMs);
    if (res.destroyed) return;                                // the caller gave up while we slept
    if (Math.random() < faults.failRate) { res.statusCode = 503; res.end(); return; }
    const t = new URL(req.url!, target);
    const upstream = request(t, { method: req.method, headers: req.headers }, (a) => { res.writeHead(a.statusCode!, a.headers); a.pipe(res); });
    upstream.on("error", () => { res.statusCode = 502; res.end(); });
    req.pipe(upstream);
  });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  return { url: `http://127.0.0.1:${(server.address() as AddressInfo).port}`, faults, close: () => server.close() };
}

// The defences, each one a wrapper around a call.

// Give up after `ms`, instead of waiting as long as the dependency takes.
export async function withTimeout(url: string, ms: number) {
  const r = await fetch(url, { signal: AbortSignal.timeout(ms) });
  if (!r.ok) throw new Error(`status ${r.status}`);
  return r;
}

// Try again on failure, waiting longer each time with some randomness (jitter) so callers don't retry in step.
// Only for calls that are safe to repeat.
export async function withRetries<T>(call: () => Promise<T>, retries: number, baseMs = 20) {
  for (let attempt = 0; ; attempt++) {
    try { return await call(); }
    catch (e) {
      if (attempt === retries) throw e;
      await sleep(baseMs * 2 ** attempt * (0.5 + Math.random()));
    }
  }
}

// A circuit breaker: after `threshold` failures in a row it opens, and calls fail at once without reaching the
// dependency. After `coolMs` it lets one call through (half-open): success closes it, failure opens it again.
export function breaker(threshold: number, coolMs: number) {
  let failures = 0, openedAt = 0, state: "closed" | "open" | "half-open" = "closed";
  return {
    get state() { return state; },
    async call<T>(f: () => Promise<T>): Promise<T> {
      if (state === "open") {
        if (Date.now() - openedAt < coolMs) throw new Error("circuit open");
        state = "half-open";
      }
      try {
        const r = await f();
        failures = 0;
        state = "closed";
        return r;
      } catch (e) {
        failures++;
        if (state === "half-open" || failures >= threshold) { state = "open"; openedAt = Date.now(); }
        throw e;
      }
    },
  };
}
