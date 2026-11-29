// Three ways to count "requests in the last minute", run over the same list of request times (ms).
// Each returns how many requests it lets through with `limit` per `windowMs`.

// Fixed window: one counter per clock minute, reset on the minute.
export function fixedWindow(times: number[], limit: number, windowMs: number): number {
  const counts = new Map<number, number>();
  let allowed = 0;
  for (const t of times) {
    const w = Math.floor(t / windowMs);
    const n = counts.get(w) ?? 0;
    if (n < limit) { counts.set(w, n + 1); allowed++; }
  }
  return allowed;
}

// Sliding log: keep the time of every allowed request; count those in the last windowMs.
export function slidingLog(times: number[], limit: number, windowMs: number): number {
  const log: number[] = [];
  let allowed = 0;
  for (const t of times) {
    while (log.length && log[0] <= t - windowMs) log.shift(); // forget anything older than a window
    if (log.length < limit) { log.push(t); allowed++; }
  }
  return allowed;
}

// Sliding counter: two counters (this minute and the last), the last one weighted by how much
// of it still falls inside the sliding window. Nearly as exact as the log, and only two numbers.
export function slidingCounter(times: number[], limit: number, windowMs: number): number {
  const counts = new Map<number, number>();
  let allowed = 0;
  for (const t of times) {
    const w = Math.floor(t / windowMs);
    const intoWindow = (t - w * windowMs) / windowMs; // 0 at the start of this minute, nearly 1 at the end
    const estimate = (counts.get(w - 1) ?? 0) * (1 - intoWindow) + (counts.get(w) ?? 0);
    if (estimate < limit) { counts.set(w, (counts.get(w) ?? 0) + 1); allowed++; }
  }
  return allowed;
}

// Who is this request from? Behind a load balancer, the socket address is the load balancer's.
// X-Forwarded-For lists the addresses each proxy saw, and the client can write anything into it,
// so walk it from the right and take the first address that isn't one of our own proxies.
export function clientIp(socketAddress: string, forwardedFor: string | undefined, trustedProxies: Set<string>): string {
  if (!trustedProxies.has(socketAddress) || !forwardedFor) return socketAddress;
  const chain = forwardedFor.split(",").map((s) => s.trim()).filter(Boolean);
  for (let i = chain.length - 1; i >= 0; i--) if (!trustedProxies.has(chain[i])) return chain[i];
  return socketAddress;
}

// The key for the limiter: the API key when there is one (best), the client's address when not.
export function limitKey(apiKey: string | undefined, ip: string, route: string): string {
  return apiKey ? `key:${apiKey}:${route}` : `ip:${ip}:${route}`;
}
