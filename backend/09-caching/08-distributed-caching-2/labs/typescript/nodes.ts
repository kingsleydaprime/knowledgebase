import { crc32 } from "node:zlib";
import type { createClient } from "redis";

type Redis = ReturnType<typeof createClient>;

// Way 1: hash the key, divide by the number of nodes. Even, but change the number of nodes and most keys move.
export function byModulo(nodes: string[]) {
  return (key: string) => nodes[crc32(key) % nodes.length];
}

// Way 2: a hash ring. Each node is placed at 200 points around a circle of numbers; a key goes to the first
// point at or after its own hash. Adding or removing a node only moves the keys next to its points.
export function byRing(nodes: string[], pointsPerNode = 200) {
  const ring = nodes
    .flatMap((node) => Array.from({ length: pointsPerNode }, (_, i) => ({ at: crc32(`${node}#${i}`), node })))
    .sort((a, b) => a.at - b.at);
  return (key: string) => {
    const h = crc32(key);
    let lo = 0, hi = ring.length;               // binary search for the first point at or after h
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (ring[mid].at < h) lo = mid + 1; else hi = mid;
    }
    return ring[lo % ring.length].node;         // past the last point, wrap round to the first
  };
}

// A cache spread over several Redis nodes. A node that errors is treated as a miss, so the request
// goes to the database instead of failing.
export class SpreadCache {
  clients: Map<string, Redis>;
  pick: (key: string) => string;
  gets = new Map<string, number>();
  constructor(clients: Map<string, Redis>, pick: (key: string) => string) {
    this.clients = clients;
    this.pick = pick;
  }

  async get(key: string): Promise<string | null> {
    const node = this.pick(key);
    this.gets.set(node, (this.gets.get(node) ?? 0) + 1);
    return this.clients.get(node)!.get(key).catch(() => null);
  }

  async set(key: string, value: string) {
    await this.clients.get(this.pick(key))!.set(key, value, { expiration: { type: "EX", value: 3600 } })
      .catch(() => {});
  }
}
