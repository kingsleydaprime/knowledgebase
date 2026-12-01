import { request } from "node:http";

export type Result = { at: number; ok: boolean; status: number; ms: number };

function get(url: string) {
  return new Promise<number>((ok) => {
    request(url, { agent: false, timeout: 30_000 }, (r) => { r.resume(); r.on("end", () => ok(r.statusCode!)); })
      .on("error", () => ok(0)).end();
  });
}

// An open-model load in stages: each stage is a rate held for some seconds, like k6's ramping-arrival-rate.
// Each result records when it was due (seconds from the start), its status, and its time from when it was due.
export async function run(url: string, stages: { perSecond: number; seconds: number }[]) {
  const start = performance.now();
  const due: number[] = [];
  let t = 0;
  for (const s of stages) {
    for (let i = 0; i < s.perSecond * s.seconds; i++) due.push(t + (i * 1000) / s.perSecond);
    t += s.seconds * 1000;
  }
  return Promise.all(due.map(async (d): Promise<Result> => {
    await new Promise((z) => setTimeout(z, Math.max(0, start + d - performance.now())));
    const status = await get(url);
    return { at: d / 1000, ok: status === 200, status, ms: performance.now() - (start + d) };
  }));
}

// p99 of the answered requests, and the share refused or failed, for results due between two times.
export function window(rs: Result[], from: number, to: number) {
  const inside = rs.filter((r) => r.at >= from && r.at < to);
  const ok = inside.filter((r) => r.ok).map((r) => r.ms).sort((a, b) => a - b);
  return { n: inside.length, p99: ok.length ? ok[Math.min(ok.length - 1, Math.floor(0.99 * ok.length))] : NaN,
           failed: inside.filter((r) => !r.ok).length / Math.max(1, inside.length) };
}
