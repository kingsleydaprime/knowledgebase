---
id: 141124ed-1497-4eb1-878b-6f1c25fc12f3
---

# Caching with Redis 1: Cache-Aside, at the Right Layer

Hundreds of phones ask for the same menu every minute at lunch, and Mama changes it twice a day. So why ask Postgres every time, and where should a saved copy of the answer live?

## Before you start
<!-- bite: 201f2c81-95bd-4113-9b6c-0dcbe0dd8bf1 -->

You should have Redis running and the background jobs from [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-2|Background Jobs and Queues 2]].

After this lesson you will be able to:

1. Decide what's worth caching, and how stale each thing is allowed to be.
2. Run a second Redis set up for caching, and say why it can't share the queue's settings.
3. Write a cache-aside helper that stops stampedes and keeps working when Redis is down, and cache the menu at the right layer.

## What a cache is
<!-- bite: aa2852d1-c221-446b-a34b-c84b5371b492 -->

**A cache is a place where you keep a copy of an answer you've already worked out, so the next person who asks the same question gets the copy, quickly, instead of you working it out again.** Mama Put's menu is asked for hundreds of times a minute at lunch, and it changes a few times a day. Asking Postgres every single time is like Mama walking to the market to check prices for every customer, when she could just write them on a board.

This is part 1 of 2. Here we choose what to cache, start the cache Redis, write the helper and cache the menu. Part 2 keeps the cache honest when the menu changes, adds HTTP caching, and shares the rate limits.

## Where we stopped
<!-- bite: 4a1ecbe1-cbf8-4968-aa0c-a17c9f5d730e -->

Count the menu requests. Every phone that opens the app asks for `GET /v2/menu`. Each time, Postgres reads the dishes, counts them for `meta.total`, sorts them, and we turn them into JSON. At 12:30, with a few hundred customers looking, that's the same query, with the same answer, hundreds of times a minute.

Postgres can handle it today. But it's work for nothing, it makes every other query (placing orders, which matter more) wait in line behind it, and the day Mama is featured on a food blog, it won't handle it.

## Think of it like this
<!-- bite: 590c2a50-56b3-48f3-80f7-2e5b0d676892 -->

Ada asks Mama "how much is jollof?". Mama checks her notebook: ₦1,500. Bayo asks the same. Mama checks the notebook again. Then Chidi.

So Mama writes the prices on a board by the counter. Now nobody asks her; they read the board.

But when Mama changes the price of jollof, she must remember to change the board. If she forgets, the board lies.

The board is the cache. Rubbing it out and writing it again is **invalidation**, and forgetting to do that is the bug every cache has at least once.

**Where the picture stops working.** Mama's board shows one thing for everyone. Our cache must be careful when different people should see different answers (staff see more than customers). Copy the wrong person's answer, and Ada sees things only staff should.

## Terms used in caching
<!-- bite: e431c31c-8c64-4fdf-a1f9-e51ac2dffb66 -->

1. **Cache hit** and **cache miss**: A hit means the answer was in the cache. A miss means it wasn't, so we work it out and usually store it.
2. **TTL (time to live)**: This is how long a cached copy is kept before Redis deletes it by itself.
3. **Stale**: A cached copy is stale when the real answer has changed but the copy hasn't.
4. **Cache-aside**: This is the most common way to cache: look in the cache; on a miss, read the database, store the result in the cache, return it. The app manages the cache; the database doesn't know it exists.
5. **Stampede**: This is when a popular cached copy expires and many requests miss at the same moment, all running the same expensive query together.
6. **Eviction**: This is Redis deleting keys to make room when its memory is full.

## Step 1: what to cache, and how stale is OK
<!-- bite: 8de1e895-7ed5-4e99-be3c-78fba32fbad0 -->

A cache is a deliberate lie: "this is the answer", when really it's "this *was* the answer a few seconds ago". So the question for each thing is: **how old an answer can we live with?**

| Data | Read often? | Changes | Can be stale for | Cache? |
|---|---|---|---|---|
| Dish names, prices, photos | Very | A few times a day | Seconds, if edits clear it | Yes |
| `portionsLeft` | Very | Every order | ~10 seconds | Yes, with a short TTL |
| One customer's orders | A little | Often | Not at all | No |
| An order's payment status | Sometimes | Once | Not at all | No |
| The OpenAPI spec | Rarely | Every deploy | Until the next deploy | In memory, not Redis |

The tricky one is `portionsLeft`. It changes every time someone orders. If the cache says "3 left" when really there's 1, is that dangerous?

No, and the reason is important. **The cache can show an old number; the order can't use one.** Placing an order runs Data with PostgreSQL 3's conditional `UPDATE ... WHERE portions_left >= $2` on the real database. If the cached menu said 3 and there's really 1, Ada's order for 2 is refused correctly, with "not enough portions". The cache is for *looking*, the database is for *deciding*. Never let a cached value make a decision that matters, like "is this allowed" or "is there enough".

So: cache the menu, with a short TTL (10 seconds), and clear it straight away when staff edit a dish. Orders aren't cached at all.

## Step 2: a second Redis, for the cache
<!-- bite: 131c9c17-4060-413c-9bc3-498dfaf23e2b -->

Background Jobs and Queues 1 set the queue's Redis to `noeviction`: when memory is full, refuse new data, never delete old. That's right for jobs and wrong for a cache. A cache that's full *should* throw away the least-used copies; they can always be worked out again.

One Redis server has one eviction policy. So the cache gets its own:

```bash
docker run -d --name mama-put-cache -p 6380:6379 redis:7 \
  redis-server --maxmemory 128mb --maxmemory-policy allkeys-lru --save ""
```

1. **`--maxmemory 128mb`**: never use more than this.
2. **`--maxmemory-policy allkeys-lru`**: when full, delete the **l**east **r**ecently **u**sed keys.
3. **`--save ""`**: don't write to disk. If the cache restarts empty, that's fine; it fills up again in a few seconds.

In `.env`:

```text
CACHE_REDIS_URL=redis://localhost:6380
```

That's the general rule: **keep things you can't lose apart from things you can.** Queues and rate-limit counters in one Redis; cached copies in another.

## Step 3: a cache-aside helper
<!-- bite: 68d5db43-56af-48de-8dd4-b487bcd5b7bb -->

`src/shared/cache.ts`:

```ts
import { Redis } from "ioredis";

export type Cache = {
  getOrLoad<T>(key: string, ttlSeconds: number, load: () => Promise<T>): Promise<T>;
  generation(namespace: string): Promise<number>;
  bump(namespace: string): Promise<void>;
};

export function createRedisCache(url: string, log: (m: string, d: object) => void): Cache {
  const redis = new Redis(url, {
    commandTimeout: 200,        // a cache that's slow is worse than no cache
    maxRetriesPerRequest: 1,
    enableOfflineQueue: false,  // if Redis is down, fail at once instead of queueing commands
  });
  redis.on("error", (err) => log("cache redis error", { error: err.message }));

  const inFlight = new Map<string, Promise<unknown>>();

  async function read(key: string): Promise<string | null> {
    try {
      return await redis.get(key);
    } catch (err) {
      log("cache read failed, using the database", { key, error: (err as Error).message });
      return null;
    }
  }

  async function write(key: string, value: string, ttlSeconds: number) {
    const jitter = Math.floor(Math.random() * Math.max(1, ttlSeconds / 10));
    await redis.set(key, value, "EX", ttlSeconds + jitter).catch(() => {});
  }

  return {
    async getOrLoad<T>(key: string, ttlSeconds: number, load: () => Promise<T>): Promise<T> {
      const hit = await read(key);
      if (hit !== null) return JSON.parse(hit) as T;

      // Someone in THIS process is already loading it? Wait for theirs.
      const pending = inFlight.get(key);
      if (pending) return pending as Promise<T>;

      const loading = (async () => {
        try {
          const value = await load();
          await write(key, JSON.stringify(value), ttlSeconds);
          return value;
        } finally {
          inFlight.delete(key);
        }
      })();
      inFlight.set(key, loading);
      return loading;
    },

    async generation(namespace) {
      const value = await read(`gen:${namespace}`);
      return value === null ? 0 : Number(value);
    },

    async bump(namespace) {
      await redis.incr(`gen:${namespace}`).catch((err) =>
        log("cache bump FAILED, stale data possible until TTL", { namespace, error: err.message }),
      );
    },
  };
}
```

Three protections are built in, each for a real failure.

**1. Redis down means slower, not broken.** If a read fails, `read` logs it and returns `null`, which counts as a miss, so we go to Postgres. If a write fails, we ignore it. `commandTimeout: 200` means a struggling Redis costs at most 200 ms, not a hung request. `enableOfflineQueue: false` stops ioredis from saving up commands while disconnected and then sending a flood when it reconnects. A cache must **fail open**: the app works without it, just slower. (Compare the queue Redis from Background Jobs and Queues 1, which must *not* fail open: a lost job is lost work.)

**2. A stampede becomes one query.** Picture 12:30. The menu's copy expires. In the next 50 milliseconds, 200 requests miss. Without care, that's 200 identical queries hitting Postgres at once, at its busiest moment. `inFlight` is a map of "loads in progress": the first request starts the load and stores its promise; the next 199 find the promise and wait for the same answer. One query instead of 200. (This is per process. With three servers, at most three queries, which is fine.)

**3. Jitter spreads out expiry.** If you cache 50 things at the same moment with the same TTL, they all expire at the same moment too, and you get 50 misses together. A random extra second or so, `jitter`, spreads them out.

## Seeing cache-aside
<!-- bite: f0b65f80-bcbe-4932-a650-a3d7290c703b -->

The helper from this step as a picture, including the day Redis goes down.

![Cache-aside for the menu: menuService.list asks cache.getOrLoad with a 10-second TTL; a hit returns the copy in about a millisecond; on a miss one load per server reads Postgres while the others wait for it, then stores the answer with SET EX 10 plus jitter; if the cache Redis is down, after a 200 ms timeout the read falls through to Postgres](../../../images/ex-cache-aside.svg)

## Step 4: cache at the right layer
<!-- bite: 434a71a6-b4d4-46af-b946-701d63905288 -->

Where does the cache go? Not around the whole HTTP response. Remember who sees what: staff see `portionsLeft` and internal fields customers don't (Authorization 2), and v1 and v2 have different shapes (Versioning 1). Cache whole responses, and one day a staff member's response lands in the cache and every customer sees it.

So we cache the **data**, in the menu service, and let the presenters (which know about versions and roles) run *after* the cache, on every request:

```text
request → route → presenter(v2, actor) ← menu service → cache → repository → Postgres
                                          ↑ cached here: the same rows for everyone
```

In `src/menu/menu.service.ts`:

```ts
import { createHash } from "node:crypto";

const MENU_TTL = 10;

function keyFor(generation: number, query: DishQuery) {
  const hash = createHash("sha256").update(JSON.stringify(query)).digest("base64url").slice(0, 16);
  return `menu:${generation}:list:${hash}`;
}

export function createMenuService({ menuRepository, cache }: { menuRepository: MenuRepository; cache: Cache }) {
  return {
    async list(query: DishQuery) {
      const generation = await cache.generation("menu");
      return cache.getOrLoad(keyFor(generation, query), MENU_TTL, () => menuRepository.list(query));
    },

    async get(id: string) {
      const generation = await cache.generation("menu");
      const dish = await cache.getOrLoad(`menu:${generation}:dish:${id}`, MENU_TTL, () => menuRepository.findById(id));
      if (!dish) throw notFound("Dish", id);
      return dish;
    },

    async create(actor: AuthUser, input: NewDish) {
      // ...permission check as before
      const dish = await menuRepository.create(input);
      await cache.bump("menu");
      return dish;
    },
    // update, remove, setPhoto, setProcessedPhoto: the same, bump after the write
  };
}
```

`query` is the validated listing query from Pagination, Filtering, Searching, Sorting and Field Selection 1: page or cursor, filters, search, sort. Each different query is a different answer, so each gets its own key. Turning the whole query into a short hash keeps keys a sensible length. And because `query` has already passed through zod, there's a limited set of shapes. Never build cache keys from raw, unvalidated input: an attacker sending a million random query strings fills your cache with a million useless keys and pushes out the useful ones.

What isn't cached: anything with `fields=` (Pagination, Filtering, Searching, Sorting and Field Selection 1's field selection) is fine, because the presenter picks fields after the cache. But nothing about *who* is asking goes in the key, and nothing about who is asking comes out of the repository. If a query ever depended on the actor (say, "dishes I've favourited"), it would either include the user id in the key or, better, not be cached in this shared way at all.

## The TypeScript in this lesson
<!-- bite: 0cd1dc93-cd1e-43e0-8a18-c428b3ef178a -->

1. **`getOrLoad<T>(key: string, ttlSeconds: number, load: () => Promise<T>): Promise<T>`**: A generic method. Whatever type `load` gives, `getOrLoad` gives back the same, so `cache.getOrLoad(..., () => menuRepository.findById(id))` returns `Promise<Dish | null>` without any casting at the call site.
2. **`JSON.parse(hit) as T`**: `JSON.parse` returns `any`. `as T` says "trust me, it's the same shape we stored". It's a promise TypeScript can't check, which is why only `getOrLoad` writes and reads these keys.
3. **`new Map<string, Promise<unknown>>()`**: A map from keys to promises. `unknown` because different keys hold different types; the `as Promise<T>` on the way out matches what that key stores.
4. **`(async () => { ... })()`**: An async arrow function, called immediately. It gives us a promise we can store in `inFlight` *before* it finishes, which is the whole trick.

## The TypeScript in this lesson, continued
<!-- bite: 92e4a65a-2720-4b58-b539-57ded28539f8 -->

The rest of the TypeScript this lesson used.

5. **`try { ... } finally { inFlight.delete(key) }`**: `finally` runs whether the load succeeds or throws, so a failed load never leaves a stuck promise in the map.
6. **`.catch(() => {})`**: Ignores a failed promise. Only for things that truly don't matter, like a cache write.
7. **`redis.set(key, value, "EX", seconds)`**: Not TypeScript but worth reading: `EX` sets the TTL in seconds in the same command, so a key can never exist without one.

## Your project so far
<!-- bite: ee4c8868-538e-46cc-80eb-77a5084c111b -->

```text
mama-put-api/
├── .env · .env.example           ← NEW: CACHE_REDIS_URL (port 6380)
└── src/
    ├── server.ts                 ← builds the cache
    ├── shared/
    │   └── cache.ts              ← NEW: getOrLoad (fail open, single-flight, jitter)
    └── menu/
        └── menu.service.ts       ← list and get go through the cache
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: cb153831-a4f5-44d4-b7ac-5f2f2e6bfe06 -->

1. **Caching whole responses that depend on who's asking.** Staff data reaches customers. Cache the shared data and present it per request.
2. **Letting a cached value make a decision.** "Cache says 3 portions, so allow it." The database decides; the cache only shows.
3. **No TTL.** If one invalidation is ever missed, the data is wrong forever.
4. **A cache that breaks the app when it's down.** Short timeouts, no offline queue, catch and fall through to the database.
5. **Cache and queue in the same Redis.** One eviction policy can't suit both.
6. **Cache keys from raw input.** Validate first, or attackers fill your cache with junk.

## Check your understanding
<!-- bite: d561cb10-ee6c-4350-9a00-763bc9893736 -->

Try each one before you open the answer.

1. <!-- q: open id="d054847c" -->
   The cache says jollof has 2 portions left; really it has 0. Ada orders 1. What happens, and why is it safe?

   <details><summary>Answer</summary>

   She sees "2 left" and orders, and the conditional `UPDATE` on the real `portions_left` finds 0 and updates nothing, so she gets `not-enough-portions`. The cache only affected what she *saw*, never what was *allowed*.

   </details>

2. <!-- q: mcq id="ed38eb01" -->
   Why does the cache need a separate Redis from the queue?

   - [x] The queue needs noeviction; the cache needs to evict old copies when full
   - [ ] Redis can only hold one kind of data
   - [ ] The cache needs more security
   - [ ] Two Redis servers are faster than one

   <details><summary>Answer</summary>

   A queue must never lose data (`noeviction`, written to disk); a cache should throw old copies away when full (`allkeys-lru`). One Redis server has one eviction policy.

   </details>

3. <!-- q: exact id="cd13cd52" answer="3" accept="three" -->
   300 requests miss the menu key at the same moment, spread evenly over 3 servers. With the single-flight `inFlight` map, at most how many Postgres queries run?

   <details><summary>Answer</summary>

   At most 3: one per server. The other 297 wait for their server's single load.

   </details>

4. <!-- q: open id="66bfd072" -->
   The cache Redis goes down at 12:30. What do customers notice?

   <details><summary>Answer</summary>

   Almost nothing, maybe slightly slower menus. Reads fail within 200 ms and fall through to Postgres; writes are ignored. Postgres gets busier, which is worth an alert.

   </details>

5. <!-- q: mcq id="2d4af529" -->
   Why cache the dishes *below* the presenter, not the whole HTTP response?

   - [x] Different viewers and versions see the same dishes differently, so only the shared data is safe to share
   - [ ] Responses are too big for Redis
   - [ ] Express can't cache responses
   - [ ] It makes the TTL longer

   <details><summary>Answer</summary>

   Staff see fields customers don't, and v1 and v2 show dishes differently. Cache the shared data, and present it per request.

   </details>

## Practice
<!-- bite: 9aa00e0a-214f-481b-817e-a0f10ff68d97 -->

1. Write `cache.memory.ts`: a `Map` with the same methods, for tests.
2. Run `GET /v2/menu` 50 times in a row (`for i in $(seq 50); do curl -s .../v2/menu > /dev/null; done`) with Postgres's statement logging on (`log_statement = 'all'`).

**Done when** the menu query appears in the Postgres log at most once every 10 seconds, and stopping the cache container (`docker stop`) leaves `GET /v2/menu` working.

## Before moving on
<!-- bite: dd7347d6-0e97-45aa-b13d-e45119e2cd9f -->

The menu now comes from memory in about a millisecond, doesn't stampede at lunch, and survives the cache dying.

But when Mama changes the price of jollof, customers see the old price for up to 10 seconds, and phones still ask for the menu every time they open the app.

**Next:** [[backend/frameworks/express/05-what-real-products-need/044-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]. Generations that make an edit show at once, `Cache-Control` and `ETag` so phones don't even ask, and rate limits shared between servers.

## Related
<!-- bite: 524de6d5-26d0-4de6-99f2-147372f70d75 -->

- [[backend/09-caching/index|Caching]]: cache strategies in any framework
- [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-2|Background Jobs and Queues 2]]: the other Redis, and why it's set up differently

## About this lesson
<!-- bite: bceb813d-a8fa-4b28-8134-8175bd5c969c -->

**Level:** Advanced. Lesson 43, part 1 of 2 on caching, in [[backend/frameworks/express/index|Express]]. Covers what to cache and how stale is fine, a second Redis with `allkeys-lru`, a cache-aside helper that fails open, single-flight loads and TTL jitter, and caching below the presenter. Split from the single "Caching with Redis" lesson on 2026-12-09.

