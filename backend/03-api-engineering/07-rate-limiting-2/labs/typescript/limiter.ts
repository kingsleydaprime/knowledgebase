// One bucket per client. It holds up to `capacity` tokens and refills at `perSecond`.
export type Rule = { capacity: number; perSecond: number };
export type Bucket = { tokens: number; last: number }; // `last` is when we last topped it up, in ms
export type Decision = { allowed: boolean; remaining: number; retryAfter: number; resetAfter: number };

// Pure: given a bucket and the time, top it up, try to spend one token, and say what happened.
export function take(b: Bucket | undefined, rule: Rule, now: number): { bucket: Bucket; decision: Decision } {
  const start = b ?? { tokens: rule.capacity, last: now }; // a new client starts with a full bucket
  const tokens = Math.min(rule.capacity, start.tokens + ((now - start.last) / 1000) * rule.perSecond);
  const allowed = tokens >= 1;
  const left = allowed ? tokens - 1 : tokens;
  return {
    bucket: { tokens: left, last: now },
    decision: {
      allowed,
      remaining: Math.floor(left),
      retryAfter: allowed ? 0 : Math.ceil((1 - left) / rule.perSecond), // seconds until one token is back
      resetAfter: Math.ceil((rule.capacity - left) / rule.perSecond), // seconds until the bucket is full
    },
  };
}

export function rateLimitHeaders(rule: Rule, d: Decision): Record<string, string> {
  const headers: Record<string, string> = {
    "RateLimit-Limit": String(rule.capacity),
    "RateLimit-Remaining": String(d.remaining),
    "RateLimit-Reset": String(d.resetAfter),
  };
  if (!d.allowed) headers["Retry-After"] = String(d.retryAfter);
  return headers;
}

const roundTrip = () => new Promise<void>((resolve) => setImmediate(resolve)); // a pretend network hop

// Like Redis with GET, then SET: two round trips, and other requests can run in between.
export class SplitStore {
  private data = new Map<string, Bucket>();
  async get(key: string): Promise<Bucket | undefined> { await roundTrip(); return this.data.get(key); }
  async set(key: string, b: Bucket): Promise<void> { await roundTrip(); this.data.set(key, b); }
}

// Like a Redis Lua script: read, decide and write in one step that nothing can interrupt.
export class AtomicStore {
  private data = new Map<string, Bucket>();
  async update<T>(key: string, fn: (b: Bucket | undefined) => { bucket: Bucket; result: T }): Promise<T> {
    await roundTrip();
    const { bucket, result } = fn(this.data.get(key));
    this.data.set(key, bucket);
    return result;
  }
}

export async function checkSplit(store: SplitStore, key: string, rule: Rule, now: number): Promise<Decision> {
  const { bucket, decision } = take(await store.get(key), rule, now);
  await store.set(key, bucket);
  return decision;
}

export function checkAtomic(store: AtomicStore, key: string, rule: Rule, now: number): Promise<Decision> {
  return store.update(key, (b) => {
    const { bucket, decision } = take(b, rule, now);
    return { bucket, result: decision };
  });
}
