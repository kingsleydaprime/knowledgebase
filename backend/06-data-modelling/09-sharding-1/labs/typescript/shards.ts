import pg from "pg";
import { crc32 } from "node:zlib";

// Which shard a customer lives on: a hash of their phone number, divided by the number of shards.
// The same phone always gives the same shard, and different phones spread evenly.
export function shardFor(phone: string, shards: number): number {
  return crc32(phone) % shards;
}

export class Shards {
  pools: pg.Pool[];
  queries: number[];                // how many queries each shard has been sent

  constructor(pools: pg.Pool[]) {
    this.pools = pools;
    this.queries = pools.map(() => 0);
  }

  async on(shard: number, sql: string, params: unknown[] = []) {
    this.queries[shard]++;
    return (await this.pools[shard].query(sql, params)).rows;
  }

  // Everything about one customer is on one shard: one query.
  async addCustomer(phone: string, name: string) {
    await this.on(shardFor(phone, this.pools.length), "INSERT INTO customers VALUES ($1, $2)", [phone, name]);
  }
  async addOrder(phone: string, dish: string, at: string) {
    await this.on(shardFor(phone, this.pools.length),
      "INSERT INTO orders (phone, dish, created_at) VALUES ($1, $2, $3)", [phone, dish, at]);
  }
  async ordersOf(phone: string) {
    return this.on(shardFor(phone, this.pools.length),
      "SELECT phone, dish, created_at FROM orders WHERE phone = $1 ORDER BY created_at", [phone]);
  }

  // A question that isn't about one customer has to ask every shard and combine the answers.
  async everywhere(sql: string, params: unknown[] = []) {
    const parts = await Promise.all(this.pools.map((_, s) => this.on(s, sql, params)));
    return parts.flat();
  }

  // The newest orders overall: each shard's newest `limit`, merged, then the newest `limit` of those.
  async latest(limit: number) {
    const rows = await this.everywhere(
      "SELECT phone, dish, created_at FROM orders ORDER BY created_at DESC LIMIT $1", [limit]);
    return rows.sort((a, b) => b.created_at - a.created_at).slice(0, limit);
  }
}
