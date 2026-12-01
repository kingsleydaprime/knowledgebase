import { request } from "node:http";

export type Result = { ok: boolean; ms: number };

function get(url: string) {
  return new Promise<boolean>((ok) => {
    request(url, { agent: false, timeout: 30_000 }, (r) => { r.resume(); r.on("end", () => ok(r.statusCode === 200)); })
      .on("error", () => ok(false)).end();
  });
}

// Open model: requests arrive at a fixed rate, whether or not earlier ones have been answered, the way
// customers do. Each request's time counts from when it was due to be sent, so time spent waiting in a queue
// is counted too.
export async function openLoad(url: string, perSecond: number, seconds: number): Promise<Result[]> {
  const start = performance.now(), n = Math.round(perSecond * seconds), gap = 1000 / perSecond;
  return Promise.all(Array.from({ length: n }, async (_, i) => {
    const due = start + i * gap;
    await new Promise((z) => setTimeout(z, Math.max(0, due - performance.now())));
    const ok = await get(url);
    return { ok, ms: performance.now() - due };
  }));
}

// Closed model: a fixed number of users, each sending a request only after the last one was answered.
// A slow server makes the users send less, so they never see the queue a real crowd would build.
export async function closedLoad(url: string, users: number, seconds: number): Promise<Result[]> {
  const end = performance.now() + seconds * 1000, out: Result[] = [];
  await Promise.all(Array.from({ length: users }, async () => {
    while (performance.now() < end) {
      const t = performance.now();
      const ok = await get(url);
      out.push({ ok, ms: performance.now() - t });
    }
  }));
  return out;
}

// The numbers a load test reports.
export function summary(rs: Result[], seconds: number) {
  const ms = rs.map((r) => r.ms).sort((a, b) => a - b);
  const p = (q: number) => ms[Math.min(ms.length - 1, Math.floor(q * ms.length))];
  return { requests: rs.length, perSecond: rs.length / seconds, errors: rs.filter((r) => !r.ok).length / rs.length,
           p50: p(0.5), p95: p(0.95), p99: p(0.99), mean: ms.reduce((a, b) => a + b, 0) / ms.length };
}
