---
id: 03d76850-2ac3-4441-851a-f09fa175e95f
---

# Short Links 2: Hot Links, Click Counts and Many Servers

**A hot key is one cache key that gets a large share of all the traffic at once.**

## Before you start
<!-- bite: 049207b6-5180-4716-9ac1-966d6f1272f6 -->

You should have short links from [[backend/frameworks/express/05-what-real-products-need/046-short-links-1|Short Links 1]] and `getOrLoad` from [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching with Redis 1]].

After this lesson you will be able to:

1. Put a small cache inside each server in front of Redis, and say how stale it can be.
2. Cache "there's no such code" too, so made-up codes don't reach the database.
3. Count clicks in memory and write them once a second, knowing exactly what a crash can lose.

## What a hot key is
<!-- bite: ec70fb92-d3d4-4452-a33b-9df8777f3985 -->

At 12:00 Mama's promo SMS reaches 20,000 phones. For the next few minutes, one short link gets 300 clicks a second, and every one of them waits for the same row in Postgres. How do we make the most popular link the cheapest one to serve? **A cache spreads load across many keys, but one key lives in one place, so a hot key makes one Redis (or one Postgres row) do all the work.** Today's promo link is Mama Put's hot key: most clicks at noon are for one code.

This is part 2 of 2. Part 1 made codes and redirects. Here we make the hot link cheap, from three servers, and count its clicks without a queue at one row.

## Where we stopped
<!-- bite: 05006b4b-1edd-4c27-91d3-2c5a623b9c60 -->

Each redirect runs one statement:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = $1 RETURNING url, expires_at, disabled_at
```

It's correct, and for a quiet link it's fine. At 300 a second on one link, two things go wrong:

1. **They queue.** An `UPDATE` locks its row until it commits. Three hundred updates of one row a second take turns, one at a time, and every redirect waits for the ones before it.
2. **They pile up.** Postgres never changes a row in place; each `UPDATE` writes a new copy and leaves the old one for the cleaner (`VACUUM`). 300 copies a second of one row is a lot of rubbish for one number.

The two jobs, finding the address and counting the click, need different fixes. Finding gets a cache. Counting gets written behind.

## Think of it like this
<!-- bite: 5cdf3794-b7b1-43dd-8e26-6f84c20c6a6f -->

When the December promo starts, Mama doesn't walk to her book for every customer asking "where's the promo?". She writes it on a card and gives one card to each of her three helpers at the counter. They answer from the card. Every half hour, each helper checks the card against the book.

And she doesn't write each sale in the book as it happens. Each helper keeps a tally on a scrap of paper, and every few minutes adds the tally to the book in one line.

**Where the picture stops working.** If a helper drops their scrap of paper, those sales are lost from the book, though the money is in the tin. For counting clicks, losing a second's worth is fine. For money, it would never be; that's why payments went in the ledger, one line at a time.

## Terms used in this lesson
<!-- bite: 39aef0c1-328d-47d4-bbee-bf4ca632f118 -->

1. **Local cache**: This is a cache inside one server's own memory. It's the fastest there is, but each server has its own, and they don't know about each other.
2. **Two-level cache**: This is a local cache in front of a shared one (Redis), in front of the database.
3. **LRU (least recently used)**: This is a rule for a full cache: throw out the entry nobody has asked for in the longest time.
4. **Negative caching**: This is caching the answer "not found", so repeated asks for something that doesn't exist don't reach the database.
5. **Write-behind**: This is writing changes to memory first and to the database later, in batches.

## Step 1: a cache in each server
<!-- bite: af9032fe-e3a9-4965-a171-0ff7c0a9de6a -->

Caching with Redis 1's `getOrLoad` puts the link in Redis. That takes the load off Postgres, but now Redis gets all 300 requests a second for one key. Redis can take that, but it's a network trip on every click, and with Redis split over several nodes, one key always lives on one node: a hot key is one busy node.

So each server keeps the hottest links in its own memory too. `src/shared/local-cache.ts`:

```ts
export class LocalCache<V> {
  private map = new Map<string, { value: V; until: number }>();
  constructor(private size: number, private ttlMs: number, private now = () => Date.now()) {}

  get(key: string): V | undefined {
    const hit = this.map.get(key);
    if (!hit) return undefined;
    if (hit.until <= this.now()) { this.map.delete(key); return undefined; }
    this.map.delete(key);                 // move to the end: most recently used
    this.map.set(key, hit);
    return hit.value;
  }

  set(key: string, value: V) {
    this.map.delete(key);
    this.map.set(key, { value, until: this.now() + this.ttlMs });
    if (this.map.size > this.size) this.map.delete(this.map.keys().next().value!);   // the oldest
  }

  delete(key: string) { this.map.delete(key); }
}
```

## Step 1: how the local cache works
<!-- bite: fe8d877c-1ba8-4ca4-9eac-665a89b50dbe -->

Three ideas in a few lines.

1. **A `Map` remembers the order keys went in.** Deleting a key and setting it again moves it to the end. So the first key is always the one used least recently, and that's the one thrown out when the cache is full: an LRU in 20 lines.
2. **A size limit.** 1,000 links at a few hundred bytes each is well under a megabyte. Without a limit, a local cache is a memory leak.
3. **A short TTL.** Each server's copy lives 30 seconds. That's the honest answer to "how stale can it be": when staff disable a link, a server may keep redirecting for up to 30 seconds. For a promo link, that's fine. (When [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Real-time Updates 2]] brings Redis pub/sub, servers can be told at once; that's a practice task there.)

`now` is passed in, so a test can move time forward without waiting.

## Step 2: two levels, and "not found"
<!-- bite: a8c2de90-0e12-4dc0-9dcd-a11fd4537338 -->

The service now looks in three places, fastest first:

```ts
type Cached = { url: string; expiresAt: string | null; disabled: boolean } | { missing: true };

const local = new LocalCache<Cached>(1000, 30_000);

async function find(code: string): Promise<Cached> {
  const hit = local.get(code);
  if (hit) return hit;
  const value = await cache.getOrLoad<Cached>(`link:${code}`, 3600, async () => {
    const link = await links.findByCode(code);
    return link ? { url: link.url, expiresAt: link.expiresAt, disabled: link.disabledAt !== null } : { missing: true };
  });
  local.set(code, value);
  return value;
}
```

Two choices to notice:

1. **We cache the link, not the answer.** The cache holds the address and its end date; *whether it has ended* is checked on every click, against the clock. So a promo ending at 18:00 ends at 18:00, not up to an hour later when the cached copy expires.
2. **"Missing" is cached too.** Someone trying codes one after another (`4c93`, `4c94`, ...) would otherwise send every guess to Postgres. Now each code costs one database read, then comes from memory. Use a shorter TTL for `missing` in Redis, say 60 seconds, so a brand-new link isn't hidden for an hour behind an old "not found". `getOrLoad` takes one TTL, so give it an optional fourth argument, `ttlFor(value)`, and pass `(v) => ("missing" in v ? 60 : 3600)`.

When staff disable a link, the service writes Postgres first, then deletes `link:<code>` from Redis and from its own local cache. The other servers' local copies end within 30 seconds.

## Seeing the hot link
<!-- bite: 58b465b3-d109-4dbf-9e7d-d30a2ae900e7 -->

One minute of the promo, and how many requests reach each level.

![Today's promo at 300 redirects a second for a minute: 18,000 redirects; each of 3 servers keeps the code in its own memory for 30 seconds, so Redis is asked 6 times; Redis keeps it for an hour, so Postgres is asked once; Redis alone would have had all 18,000 on one key](../../../images/ex-hot-link.svg)

## Step 3: counting clicks behind
<!-- bite: 274e9983-eee2-4579-a78b-09f8386b33a6 -->

Now the counting. Instead of an `UPDATE` per click, each server adds clicks up in memory and writes them all once a second, in one statement. `src/links/click-counter.ts`:

```ts
export function createClickCounter(pool: pg.Pool, log: Log) {
  let pending = new Map<string, number>();

  async function flush() {
    if (pending.size === 0) return;
    const batch = pending;
    pending = new Map();                                  // clicks during the write go in the new map
    try {
      await pool.query(
        `UPDATE links SET clicks = clicks + x.n
           FROM unnest($1::text[], $2::int[]) AS x(code, n)
          WHERE links.code = x.code`,
        [[...batch.keys()], [...batch.values()]],
      );
    } catch (err) {
      for (const [code, n] of batch) pending.set(code, (pending.get(code) ?? 0) + n);   // try again next second
      log.warn({ error: (err as Error).message }, "click flush failed");
    }
  }

  const timer = setInterval(flush, 1000);
  timer.unref();                                          // don't keep the process alive just for this
  return {
    count(code: string) { pending.set(code, (pending.get(code) ?? 0) + 1); },
    async stop() { clearInterval(timer); await flush(); },
  };
}
```

## Step 3: what the counter does
<!-- bite: 07290ce2-f95b-4004-9ddb-ffaf9b8161de -->

1. **`unnest` turns two arrays into rows.** `unnest(['4c92','4c93'], [287, 3])` is a little table of two rows, and the `UPDATE ... FROM` adds each count to its link. A thousand different links still make one statement.
2. **A fresh map before writing.** Clicks that arrive while the write is happening go into the new map, so none are counted twice or dropped.
3. **A failed write puts its counts back.** Postgres down for a moment means the counts wait in memory and go next second.
4. **`stop()` flushes.** Call it from the server's shutdown, which [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] writes. Until then, Ctrl+C loses up to a second of clicks.

The redirect route now does `clicks.count(code)` and never waits for it. A click costs a `Map` update.

## Step 3: what a crash costs
<!-- bite: 07eb6919-3171-4648-b2b2-36555d133c83 -->

Be exact about the trade, because write-behind always loses something.

If a server crashes, it loses the clicks it counted since its last flush: at most one second's worth, on that one server. At 300 clicks a second over 3 servers, that's about 100 clicks. The redirects all happened; only the count is a little low.

That's a fine trade for a click count. It would be a terrible one for money, which is why `settle` never batches and the ledger is written in the same transaction as the payment.

## Seeing the clicks written behind
<!-- bite: a7e7b5ca-f16f-44b3-b4b7-2b9dfdb85664 -->

300 clicks a second, and what reaches Postgres.

![300 clicks a second over 3 servers: each server adds clicks in memory and writes them once a second in one UPDATE, so Postgres gets 3 statements a second instead of 300; a server that crashes loses at most its last second, about 100 clicks; one stopped politely flushes first and loses none](../../../images/ex-click-flush.svg)

## Step 4: the redirect now
<!-- bite: 7247fdd1-9774-4244-b68f-67810225b9d6 -->

With both changes, the route from part 1 becomes:

```ts
app.get("/l/:code", async (req, res) => {
  const parsed = CodeParams.safeParse(req.params);
  if (!parsed.success) return res.status(404).type("html").send(notFoundPage);

  const found = await linksService.follow(parsed.data.code);   // find() + the ended check
  res.set("Cache-Control", "no-store");
  if (found.kind === "missing") return res.status(404).type("html").send(notFoundPage);
  clicks.count(parsed.data.code);
  if (found.kind === "ended") return res.status(410).type("html").send(endedPage);
  res.redirect(302, found.url);
});
```

Made-up codes aren't counted (there's no row to add them to). Clicks on an ended link are: someone did open it, and Mama may want to know the flyers are still being read.

`GET /v2/links/:code/stats` reads `clicks` from Postgres and says the number may be up to a second behind. If Mama ever wants clicks per hour or per area, that's not a counter's job; each click would become an event, as in [[backend/frameworks/express/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]], and a separate store would add them up.

## Step 5: testing
<!-- bite: bcc087f8-1d0d-4cfb-9410-df0c684d78c6 -->

Three tests, none of them slow:

1. **`LocalCache`**, with a fake clock: an entry is there at 29 seconds and gone at 31; with a size of 2, using `a` then adding `c` throws out `b`, not `a`.
2. **The click counter**, with a fake pool that records queries and can be told to fail: 5 clicks on one code and 2 on another make one statement with `[5, 2]`; after a failed flush, the next flush carries the same counts.
3. **The route**, through supertest with Caching with Redis 1's memory cache: 10 redirects of one code read the repository once; a disabled link answers `410` after its local entry is deleted; an unknown code read twice reaches the repository once.

## The TypeScript in this lesson
<!-- bite: 5a833536-65fe-475f-8129-6463dc721200 -->

1. **`constructor(private size: number, ...)`**: A constructor parameter marked `private` also becomes a field of the object, so `this.size` exists without writing `this.size = size`.
2. **`type Cached = { url: ... } | { missing: true }`**: A union of two shapes. `"missing" in hit` tells TypeScript which one it has.
3. **`this.map.keys().next().value!`**: `keys()` gives the keys in order; `.next().value` is the first. The `!` tells TypeScript it isn't `undefined`, which is true because the map isn't empty.
4. **`timer.unref()`**: Lets Node exit even while this timer is still set, so a background flush never keeps a finished process running.

## Your project so far
<!-- bite: 3dc04bfa-1538-4557-b283-cc93b7d9ef44 -->

```text
mama-put-api/
└── src/
    ├── server.ts                 ← builds the click counter; its stop() joins the shutdown in Production Config and Docker 1
    ├── shared/
    │   └── local-cache.ts        ← NEW: LocalCache: size limit, TTL, least recently used out first
    └── links/
        ├── links.service.ts      ← find(): local, then Redis, then Postgres; "missing" cached for 60 s
        ├── click-counter.ts      ← NEW: count() in memory, one UPDATE ... unnest a second, counts kept on failure
        ├── links.routes.ts       ← GET /v2/links/:code/stats
        └── *.test.ts             ← NEW: LocalCache with a fake clock, the counter, the route
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b67671f4-6fb8-43db-9517-d679e6b97fdf -->

1. **A local cache with no size limit.** It grows until the server runs out of memory. Always cap it.
2. **Caching the decision instead of the facts.** Cache "ok, go to X" and an expired promo keeps working until the cache expires. Cache the link and decide on each click.
3. **Not caching "not found".** Anyone guessing codes then reaches the database on every guess.
4. **An `UPDATE` per click on a hot row.** Every click waits for the one before. Count in memory, write in batches.
5. **Write-behind for things that must not be lost.** Counts can lose a second. Money, orders and anything a customer was promised can't.

## Check your understanding
<!-- bite: b3487788-da0b-4b69-8696-11085781ce51 -->

Try each one before you open the answer.

1. <!-- q: open id="cee2568c" -->
   A promo gets 300 redirects a second for 60 seconds, spread over 3 servers. Each server's local cache keeps the link for 30 seconds, and Redis keeps it for an hour. How many redirects are there, how many reach Redis, and how many reach Postgres?

   <details><summary>Answer</summary>

   300 × 60 = 18,000 redirects. Each server asks Redis once per 30-second window, and 60 seconds is 2 windows, so 3 × 2 = 6 reach Redis. Redis keeps it for an hour, so Postgres is asked once.

   </details>

2. <!-- q: mcq id="67b0b8f5" -->
   Staff disable the promo link. Server A handled the request and deleted its own copy. How long can servers B and C keep redirecting it?

   - [x] Up to 30 seconds, until their local copies expire
   - [ ] Up to an hour, until Redis's copy expires
   - [ ] Not at all; every server stops at once
   - [ ] Until they are restarted

   <details><summary>Answer</summary>

   Up to 30 seconds. The service deleted the Redis copy, so B and C will load the disabled link the next time they go to Redis, which is when their 30-second local copies expire.

   </details>

3. <!-- q: open id="68cc86f7" -->
   300 clicks a second are spread evenly over 3 servers, and each flushes once a second. How many `UPDATE` statements a second reach Postgres, and how many clicks can one server's crash lose at most?

   <details><summary>Answer</summary>

   3 statements a second, one per server, instead of 300. Each server handles 100 clicks a second, so a crash loses at most about 100: the clicks since its last flush.

   </details>

4. <!-- q: mcq id="c07d8946" -->
   Why does `find` cache `{ missing: true }` for codes that don't exist?

   - [x] So someone trying made-up codes reaches the database once per code, not once per try
   - [ ] So the 404 page loads faster for real customers
   - [ ] Because Redis can't store `null`
   - [ ] So deleted links come back automatically

   <details><summary>Answer</summary>

   A scanner trying codes, or a bot retrying a typo, would otherwise send every request to Postgres. Caching "not found" stops that. Its TTL is kept short so a new link isn't hidden for long.

   </details>

5. <!-- q: mcq id="c2b8b34b" -->
   The promo ends at 18:00, and its link was cached at 17:55 for an hour. What happens at 18:01?

   - [x] 410, because the end date is checked on every click
   - [ ] 302 until 18:55, when the cache expires
   - [ ] 404, because the cache is deleted at 18:00
   - [ ] 302, because cached links never end

   <details><summary>Answer</summary>

   410. The cache holds the link's facts, including `expiresAt`, not the decision. Every click compares `expiresAt` with the clock, so the promo ends on time.

   </details>

## Practice
<!-- bite: f10fb4f8-a082-428f-9d86-9085e28cce29 -->

1. Add `LocalCache` with its tests, the two-level `find`, and the click counter.
2. Change the redirect route, and call `clicks.stop()` when the server stops.
3. Load-test one code with `npx autocannon -c 50 -d 20 http://localhost:3000/l/<code>` (autocannon follows no redirects by default, so you measure only our server).

**Done when** the tests pass; during the load test, Postgres's `pg_stat_statements` (or a log of queries) shows about one `UPDATE ... unnest` a second instead of one per click; the click count after the test is within a second's worth of autocannon's total; and a disabled link answers `410` from every server within 30 seconds.

## Before moving on
<!-- bite: 65207890-12c4-487e-85db-b6ef5d993c95 -->

The busiest link is now the cheapest: answered from each server's own memory, with Postgres asked about once an hour, and its clicks counted with one write a second.

Look at what's still slow, though. The kitchen screen. The cooks still have to *refresh* to see new orders, and in a lunch rush a paid order can sit unseen for a minute. Caching made reads faster. The kitchen doesn't want faster reads; it wants to be **told** the moment something changes.

**Next:** [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Real-time Updates 1]]. Polling, SSE and WebSockets compared, and a stream that tells the kitchen the moment an order is paid.

## Related
<!-- bite: e935ede7-0d80-4809-a25e-c51d9e5d6765 -->

- [[backend/09-caching/07-distributed-caching-1/index|Distributed Caching 1]]: local caches and a shared cache across three servers
- [[backend/09-caching/08-distributed-caching-2/index|Distributed Caching 2]]: keys spread over cache nodes, and the hot key
- [[backend/09-caching/04-write-through-and-write-behind/index|Write-Through and Write-Behind]]: what write-behind loses, measured
- [[backend/frameworks/express/05-what-real-products-need/046-short-links-1|Previous: Short Links 1]]

## About this lesson
<!-- bite: 5311aa83-2de2-414e-8177-ea234ba961de -->

**Level:** Intermediate → Advanced. Lesson 47, part 2 of 2 on short links, in [[backend/frameworks/express/index|Express]]. Covers hot keys, a local LRU cache with a TTL in front of Redis, negative caching, caching facts rather than decisions, click counts written behind with `UPDATE ... FROM unnest`, and exactly what a crash loses. Added on 2026-12-10 as one of the missing Mama Put steps (a stage-12 system from the core). Written against `pg` 8 and ioredis 5; not run yet (see the subject's live-run list).
