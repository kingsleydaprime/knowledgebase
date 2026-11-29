import pg from "pg";
import { crc32 } from "node:zlib";

// A fixed number of buckets, chosen once and never changed. A customer's bucket never changes either.
export const BUCKETS = 64;
export const bucketOf = (phone: string) => crc32(phone) % BUCKETS;

// Which shard holds each bucket. Adding a shard moves a few whole buckets onto it; every other bucket stays put.
export class BucketMap {
  shardOfBucket: number[];

  constructor(shardOfBucket: number[]) {
    this.shardOfBucket = shardOfBucket;
  }

  static even(shards: number) {
    return new BucketMap(Array.from({ length: BUCKETS }, (_, b) => b % shards));
  }

  get shards() { return Math.max(...this.shardOfBucket) + 1; }

  shardOf(phone: string) { return this.shardOfBucket[bucketOf(phone)]; }

  // Give a new shard its fair share, taking one bucket at a time from whichever shard has the most.
  addShard(): number[] {
    const fresh = this.shards, share = Math.floor(BUCKETS / (fresh + 1)), moved: number[] = [];
    while (moved.length < share) {
      const sizes = Array.from({ length: fresh }, (_, s) => this.shardOfBucket.filter((x) => x === s).length);
      const biggest = sizes.indexOf(Math.max(...sizes));
      const bucket = this.shardOfBucket.lastIndexOf(biggest);
      this.shardOfBucket[bucket] = fresh;
      moved.push(bucket);
    }
    return moved.sort((a, b) => a - b);
  }
}

// Copy one bucket's customers and orders to another shard, then delete them from the old one.
// Between the two, the map must be switched, so new writes for the bucket go to the new shard.
export async function moveBucket(bucket: number, from: pg.Pool, to: pg.Pool): Promise<number> {
  const customers = (await from.query("SELECT phone, name, bucket FROM customers WHERE bucket = $1", [bucket])).rows;
  const orders = (await from.query("SELECT id, phone, bucket, dish FROM orders WHERE bucket = $1", [bucket])).rows;
  const target = await to.connect();
  try {
    await target.query("BEGIN");
    await target.query(`INSERT INTO customers SELECT * FROM unnest($1::text[], $2::text[], $3::int[])`,
      [customers.map((c) => c.phone), customers.map((c) => c.name), customers.map((c) => c.bucket)]);
    await target.query(`INSERT INTO orders SELECT * FROM unnest($1::uuid[], $2::text[], $3::int[], $4::text[])`,
      [orders.map((o) => o.id), orders.map((o) => o.phone), orders.map((o) => o.bucket), orders.map((o) => o.dish)]);
    await target.query("COMMIT");
  } catch (err) {
    await target.query("ROLLBACK");
    throw err;
  } finally {
    target.release();
  }
  await from.query("DELETE FROM orders WHERE bucket = $1", [bucket]);
  await from.query("DELETE FROM customers WHERE bucket = $1", [bucket]);
  return customers.length;
}
