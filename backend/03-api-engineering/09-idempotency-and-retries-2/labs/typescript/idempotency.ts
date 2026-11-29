import { createHash } from "node:crypto";

export type Reply = { status: number; body: unknown; replayed?: boolean };
type Saved =
  | { state: "running"; fingerprint: string }
  | { state: "done"; fingerprint: string; reply: Reply; savedAt: number };

// The body boiled down to a short hash, so the same key sent with a different order can be caught.
export function fingerprint(body: string): string {
  return createHash("sha256").update(body).digest("hex");
}

const BASE = "https://mamaput.example/problems/";

export class IdempotencyStore {
  private saved = new Map<string, Saved>();
  ttlMs = 24 * 60 * 60 * 1000; // keep a key for a day, then forget it

  // `key` is the client's API key plus its Idempotency-Key, so two apps can't collide.
  async run(key: string, body: string, now: number, work: () => Promise<Reply>): Promise<Reply> {
    const fp = fingerprint(body);
    const seen = this.saved.get(key);
    if (seen?.state === "done" && now - seen.savedAt > this.ttlMs) this.saved.delete(key);
    const old = this.saved.get(key);

    if (old && old.fingerprint !== fp)
      return { status: 422, body: { type: BASE + "key-reused", title: "This key was used for a different request", status: 422 } };
    if (old?.state === "running")
      return { status: 409, body: { type: BASE + "in-progress", title: "The first request with this key is still running", status: 409 } };
    if (old?.state === "done") return { ...old.reply, replayed: true }; // the same answer, and nothing done twice

    this.saved.set(key, { state: "running", fingerprint: fp });
    try {
      const reply = await work();
      this.saved.set(key, { state: "done", fingerprint: fp, reply, savedAt: now });
      return reply;
    } catch (e) {
      this.saved.delete(key); // the work failed and nothing was saved, so a retry may run it again
      throw e;
    }
  }
}

// Client side. Retry only what might work next time; never 400, 404 or 422.
export const RETRYABLE = new Set([408, 429, 500, 502, 503, 504]);

// Full jitter: wait a random time between 0 and the capped exponential delay.
export function backoff(attempt: number, baseMs: number, capMs: number, random: () => number): number {
  return Math.floor(random() * Math.min(capMs, baseMs * 2 ** attempt));
}

type RetryOptions = { attempts: number; baseMs: number; capMs: number; random?: () => number; sleep?: (ms: number) => Promise<void> };

// `send` must reuse the same Idempotency-Key on every attempt, or retrying a POST is not safe.
export async function sendWithRetries(send: () => Promise<Response>, o: RetryOptions): Promise<Response> {
  const random = o.random ?? Math.random;
  const sleep = o.sleep ?? ((ms: number) => new Promise<void>((r) => setTimeout(r, ms)));
  for (let attempt = 0; ; attempt++) {
    const last = attempt + 1 >= o.attempts;
    let res: Response;
    try {
      res = await send();
    } catch (e) { // no answer at all: a timeout or a dropped connection
      if (last) throw e;
      await sleep(backoff(attempt, o.baseMs, o.capMs, random));
      continue;
    }
    if (!RETRYABLE.has(res.status) || last) return res;
    const retryAfter = Number(res.headers.get("retry-after")); // the server knows best
    await sleep(retryAfter > 0 ? retryAfter * 1000 : backoff(attempt, o.baseMs, o.capMs, random));
  }
}
