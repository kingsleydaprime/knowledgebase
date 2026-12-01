import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;

// The list of a service's instances is one Redis sorted set: each member is an instance's address, and its
// score is the time its entry runs out. Heartbeats push that time forward, so nobody has to delete a dead
// instance: it stops beating, and its entry runs out on its own.
export async function register(r: Redis, service: string, url: string, ttlMs: number) {
  const beat = () => r.zAdd(`svc:${service}`, { score: Date.now() + ttlMs, value: url });
  await beat();
  const timer = setInterval(beat, ttlMs / 3);
  return {
    // A clean shutdown: stop beating and take the entry off the list at once.
    async stop() { clearInterval(timer); await r.zRem(`svc:${service}`, url); },
    // A crash: the process just stops beating, and nothing else happens.
    crash() { clearInterval(timer); },
  };
}

// The instances whose entries haven't run out yet, tidying away the ones that have.
export async function instances(r: Redis, service: string) {
  const now = Date.now();
  await r.zRemRangeByScore(`svc:${service}`, "-inf", now);
  return r.zRangeByScore(`svc:${service}`, now, "+inf");
}

// Read the list every `everyMs` and hand it to `update`, the balancer's, so the balancer follows the instances
// as they come and go. Returns a function that stops following.
export function follow(r: Redis, service: string, everyMs: number, update: (urls: string[]) => void) {
  const read = async () => update((await instances(r, service)).sort());
  read();
  const timer = setInterval(read, everyMs);
  return () => clearInterval(timer);
}
