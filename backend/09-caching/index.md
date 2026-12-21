# 09. Caching

**This section is about keeping copies of data closer than the database, in Redis or in a server's own memory, and the two costs every copy brings: it can be wrong, and when it's missing the database pays.**

## Lessons

Each lesson grows `cache/`, beside `store/` from sections 05 and 06. Its lab runs against a throwaway PostgreSQL and one or more throwaway Redis-compatible servers (`labs/shared/with-stores.sh`), so every hit, miss, query count and stale read in a lesson is measured.

### Redis

1. [[backend/09-caching/01-redis-1/index|01 — Redis 1: A Store Kept in Memory]]: strings, counters and hashes, keys that expire, `INCR` counting 100 where read-add-write counts 1, and what `noeviction` and `allkeys-lru` do when 2 MB is full.

### Cache-aside

2. [[backend/09-caching/02-cache-aside-1/index|02 — Cache-Aside 1: Look in the Cache, Then the Database]]: the menu at about 52 ms a request uncached and about 1 ms cached, 1 query in 200, TTLs, stale copies, and serving when Redis is down.
3. [[backend/09-caching/03-cache-aside-2/index|03 — Cache-Aside 2: Stampedes, Missing Keys and Expiring Together]]: 100 queries cut to 1 with a `SET NX` lock, caching "not found", and jitter spreading 1,000 expiries over about 13 seconds.

### Writes

4. [[backend/09-caching/04-write-through-and-write-behind/index|04 — Write-Through and Write-Behind: What a Write Does to the Cache]]: delete on write against write-through (100 read queries against 0), 10,000 views in 10 database writes, and the 700 views write-behind loses.

### Invalidation

5. [[backend/09-caching/05-invalidation-1/index|05 — Invalidation 1: The Race That Leaves a Stale Copy]]: the delete-on-write race stepped exactly, then fixed with a short TTL, a second delete, and versions checked in a Lua script.
6. [[backend/09-caching/06-invalidation-2/index|06 — Invalidation 2: One Change, Many Cached Pages]]: 10 area pages cleared by tags, by a versioned key name, and by `SCAN`, which takes about 970 round trips among 100,000 keys.

### Distributed caching

7. [[backend/09-caching/07-distributed-caching-1/index|07 — Distributed Caching 1: Three Servers, Three Memories]]: local caches serving 200 stale reads of 300, a shared Redis serving none, two levels at 3 Redis trips per 3,000 requests, and pub/sub keeping them in step.
8. [[backend/09-caching/08-distributed-caching-2/index|08 — Distributed Caching 2: Keys Spread Over Several Cache Nodes]]: `hash % n` against a hash ring over real cache nodes: 6,672 against 3,400 misses when a node goes, 7,546 against 2,487 when one is added, and a hot key.

## By the end you'll be able to

By the end of this section you will be able to:

- use Redis strings, counters, hashes and expiry;
- cache with cache-aside, and stop stampedes, missing-key floods and mass expiry;
- choose delete-on-write, write-through or write-behind;
- fix the race that leaves a stale copy, and clear many cached pages at once;
- share a cache across servers and spread keys over cache nodes with a hash ring.

## Go deeper elsewhere

- [[architecture/02-building-blocks/02-caching/index|Caching]] in the Architecture subject: the ideas behind every lesson here, with a cache built from scratch.
- [[databases/40-nosql-models-1|NoSQL Models]]: key-value stores, and where Redis sits among them.

## Related
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** the labs have been run; the numbers in the lessons are measured.
