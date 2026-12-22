---
id: a19a4bae-817a-4f67-bcaf-6fb499fa6e25
---

# Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits

**Invalidation is making sure a cached copy stops being used once the real data has changed.**

## Before you start
<!-- bite: 536b032d-7033-4bd0-99eb-0a592f1f150c -->

You should have the cache Redis and `cache.getOrLoad` from [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching with Redis 1]].

After this lesson you will be able to:

1. Keep the cache honest when the menu changes, with generation numbers.
2. Use HTTP caching (`Cache-Control`, `ETag`) so phones don't even ask, and keep personal answers out of shared caches.
3. Move the rate limits from Security 1 into Redis, so every server shares them, and test the cache.

## What invalidation is
<!-- bite: 75fc38a5-2815-4b24-b35f-dca8892224bf -->

The menu is cached, but a price change takes up to 10 seconds to show, and phones still ask every time. So how do we make an edit show at once, and how do phones avoid asking at all? Invalidation is the hard half of caching: storing a copy is easy, knowing when it's wrong is not.

This is part 2 of 2. We invalidate with generations, add HTTP caching, share the rate limits, and test it all.

## Where we stopped
<!-- bite: 038f5bae-022c-415e-bbca-b0bfffddfbf5 -->

Part 1 caches the menu for 10 seconds. A staff edit shows only when the copy expires, every phone still sends a full request each time, and the rate limits still live in each server's memory.

## Terms used in this lesson
<!-- bite: 55a47aa4-0ffe-404c-bec1-f82aa5314958 -->

1. **Invalidation**: This is removing or replacing a cached copy because the real data changed.
2. **HTTP caching**: This is caching done by the client or a proxy, guided by headers like `Cache-Control` and `ETag`, so some requests never reach us at all.

## Step 1: keeping it honest, with generations
<!-- bite: 7eb6e493-6f4b-452c-abf9-ef9e2fa81d91 -->

Now the hard part, the one in the famous joke ("there are only two hard things in computer science: cache invalidation and naming things").

When Mama changes the price of jollof, which keys must go? `menu:…:dish:1`, obviously. But also *every* list that contains jollof: page 1, page 1 sorted by price, the search for "rice", the filter for "under ₦2,000"... We don't know which of those exist, and searching Redis for them (`KEYS menu:*`) is slow and blocks Redis for everyone while it runs.

So we don't find them. We make them unreachable. Every menu key starts with a **generation number**: `menu:7:list:...`. When anything on the menu changes, `bump("menu")` adds one to the generation. Now every request builds keys starting `menu:8:`, which don't exist yet, so they miss and load fresh data. The old `menu:7:` keys are never read again, and quietly expire within 10 seconds (or get evicted, because nobody uses them).

One `INCR`, and the whole menu cache is new. It costs one extra tiny Redis read per request (the generation), which is worth it.

The order of things in `create` matters: **write to the database first, then bump.** Bump first, and a request in between could load the *old* data under the *new* generation and keep it for 10 seconds.

And what if the bump fails, because the cache Redis is down at that moment? The old data stays until its TTL runs out: at most 10 seconds of stale menu. That's why the TTL exists even though we invalidate: it's the backstop that limits how wrong the cache can ever be. **Always set a TTL**, even on things you invalidate by hand.

Placing an order changes `portionsLeft` but doesn't bump the generation. That's the choice from step 1: at lunch, bumping on every order would empty the cache every few seconds, and the cache would do nothing. Ten seconds of slightly old portion counts is the price, and the conditional `UPDATE` makes it safe to pay.

Background Jobs and Queues 2's worker sets processed photos, so it bumps too. The worker builds the cache the same way, from `CACHE_REDIS_URL`.

## Seeing a generation bump
<!-- bite: 721e4535-4cac-4270-94bf-8d59ad121e3e -->

One price change, from write to the next request.

![Invalidation with generations: reads use keys under menu generation 7; staff update the dish in Postgres first, then bump makes the generation 8, so the next request builds a menu:8 key, misses and loads the new price, while the old menu:7 keys are never read again and expire within the TTL](../../../images/ex-generations.svg)

## Step 2: HTTP caching, so phones don't even ask
<!-- bite: ffb53f73-8c2e-4c70-814a-e155fd246aeb -->

Redis saves Postgres the work. HTTP caching can save the *request*.

**`ETag` and 304.** Express already gives every `res.json` response an `ETag` header: a short fingerprint of the body. When the phone asks again, it sends `If-None-Match: <that fingerprint>`. If the new body has the same fingerprint, Express answers **304 Not Modified** with no body. The phone uses the copy it has. On a slow mobile connection, sending 200 bytes of headers instead of 20 KB of menu is a real difference.

Try it:

```bash
curl -i http://localhost:3000/v2/menu
# ETag: W/"1a3f-..."
curl -i http://localhost:3000/v2/menu -H 'If-None-Match: W/"1a3f-..."'
# HTTP/1.1 304 Not Modified
```

(Express still builds the response to work out the fingerprint, so this saves bandwidth, not our work. Redis is what saves our work.)

**`Cache-Control`** tells clients and proxies how long they may reuse a response without asking at all:

```ts
router.get("/", async (req, res) => {
  // ...
  res.set("Cache-Control", req.user ? "private, max-age=0, must-revalidate" : "public, max-age=10");
  res.json({ data, meta });
});
```

1. **`public, max-age=10`** for logged-out visitors: anyone (the phone, a CDN in front of us) can reuse this for 10 seconds.
2. **`private`** when someone is logged in, because staff responses contain more. `private` means "only this person's own device may keep it", never a shared proxy.

And for anything personal (orders, payments, `/auth`), send `Cache-Control: no-store`. A shared computer at a cyber café shouldn't keep Ada's order history on its disk. A small middleware on those routers does it once.

## Step 3: rate limits, shared at last
<!-- bite: 03a3921e-6863-4dbb-a9fc-2e210aa931a4 -->

Security 1 left a known weakness: the rate-limit counts live in each server's memory, so three servers means triple the limit, and a restart resets everyone. Now that Redis is running:

```bash
npm install rate-limit-redis
```

```ts
// src/shared/rate-limits.ts
import { RedisStore } from "rate-limit-redis";
import type { Redis } from "ioredis";

export function createRateLimits(redis: Redis) {
  const store = (prefix: string) =>
    new RedisStore({
      prefix: `rl:${prefix}:`,
      sendCommand: (command: string, ...args: string[]) => redis.call(command, ...args) as never,
    });

  return {
    generalLimit: rateLimit({ /* ...as in Security 1 */ store: store("general") }),
    loginLimit: rateLimit({ /* ...as in Security 1 */ store: store("login") }),
  };
}
```

Which Redis? The **queue** one, from Background Jobs and Queues 1, not the cache. Rate-limit counters must not be evicted to make room: evict Ada's attacker's counter and they get a fresh five guesses. They expire on their own when their window ends, so they don't pile up.

`createRateLimits` takes the Redis client from `server.ts`, like every other dependency, instead of making its own. Tests pass in a fake, or use the default memory store.

## Step 4: testing the cache
<!-- bite: 16c658b7-c083-4110-ab2d-ee594a20d0f3 -->

1. **An in-memory `Cache`** for the fast tests: a `Map` with the same three methods, and TTLs that tests can ignore. Most HTTP tests should behave the same with or without a cache, which is itself a good test.
2. **The invalidation test**, the one that matters most:

```ts
it("shows the new price straight after staff change it", async () => {
  const { app, login } = await buildTestApp({ cache: "memory" });
  const { token } = await login("staff");

  const before = await request(app).get("/v2/menu/1");
  await request(app).patch("/v2/menu/1").set("Authorization", `Bearer ${token}`).send({ price: { amount: 200000, currency: "NGN" } });
  const after = await request(app).get("/v2/menu/1");

  assert.notEqual(before.body.data.price.amount, after.body.data.price.amount);
  assert.equal(after.body.data.price.amount, 200000);
});
```

3. **The "Redis is down" test**: build the app with a cache whose every method throws, and check `GET /v2/menu` still answers 200. That's the fail-open promise, checked.
4. **The stampede test**: a fake repository that counts calls and takes 50 ms; fire 20 `list` calls at once; check the repository ran **once**.

## The TypeScript in this lesson
<!-- bite: 0267420f-674c-4443-8da9-7ced87596a37 -->

1. **`` `menu:${generation}:list:${hash}` ``**: A template string building a structured key. The `:` separators are a Redis habit, so keys read like paths.
2. **`.digest("base64url").slice(0, 16)`**: The hash as URL-safe text, cut to 16 characters. That's still 96 bits, more than enough to tell queries apart.
3. **`sendCommand: (command: string, ...args: string[]) => redis.call(command, ...args) as never`**: rate-limit-redis works with any Redis client; you give it a function that sends a raw command. `...args` collects the rest of the arguments. `as never` quiets a mismatch between the two libraries' return types; it's safe because the library only uses the reply as data.

## Your project so far
<!-- bite: f6e6abed-da14-426e-b935-24817255f21e -->

```text
mama-put-api/
├── .env · .env.example           ← NEW: CACHE_REDIS_URL (port 6380)
├── package.json                  ← NEW: rate-limit-redis
├── migrations/   001 … 018
├── uploads/photos/ · openapi/ · test/integration/
└── src/
    ├── server.ts                 ← builds the cache and passes the queue Redis to the rate limits
    ├── worker.ts                 ← builds the cache too, so processed photos bump the menu
    ├── shared/
    │   ├── cache.ts              ← NEW: getOrLoad (fail open, single-flight, jitter), generation, bump
    │   ├── cache.memory.ts       ← NEW: the Map-based cache for tests
    │   ├── no-store.ts           ← NEW: Cache-Control: no-store for personal routes
    │   └── rate-limits.ts        ← createRateLimits(redis) with RedisStore
    ├── menu/
    │   ├── menu.service.ts       ← list and get go through the cache; every write bumps "menu"
    │   ├── menu.routes.ts        ← Cache-Control: public for visitors, private for logged-in
    │   └── menu.cache.test.ts    ← NEW: new price after edit, Redis down, stampede
    └── jobs/ · payments/ · webhooks/ · orders/ · auth/ · admin/ · docs/ · db/ · types/ · test-support/
```

## Common mistakes
<!-- bite: 9d2a2e77-4794-4731-9c89-0a95e8394b5d -->

1. **Invalidating before writing.** A request in between re-caches old data. Write, then bump.
2. **Finding keys with `KEYS`.** It blocks Redis while it scans every key. Use generations (or delete exact keys you know).
3. **`public` on responses for logged-in users**, or caching personal data at all. Use `private` or `no-store`.

## Check your understanding
<!-- bite: c00548f1-c18d-405a-a477-4d0cc554eea2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="28e77623" -->
   Mama changes the price of jollof. With generations, which cache keys get deleted?

   - [x] None directly; the generation changes and old keys expire on their own
   - [ ] Every key starting with menu:
   - [ ] Only the jollof key
   - [ ] The whole cache Redis is flushed

   <details><summary>Answer</summary>

   `bump("menu")` increases the generation, so new requests build new keys; the old ones are never read again and expire within the TTL.

   </details>

2. <!-- q: open id="624ee020" -->
   Why do we bump *after* writing to Postgres, not before?

   <details><summary>Answer</summary>

   If we bumped first, a request arriving between the bump and the write would miss the new generation's key, load the *old* data from Postgres, and cache it under the *new* generation, where it would stay for the whole TTL.

   </details>

3. <!-- q: exact id="ad662862" answer="304" -->
   A phone sends `GET /v2/menu` with `If-None-Match` set to the menu's current `ETag`. What status does it get?

   <details><summary>Answer</summary>

   304 Not Modified: no body, the phone uses its own copy.

   </details>

4. <!-- q: mcq id="d41ead62" -->
   Which `Cache-Control` should `GET /v2/orders` (Ada's own orders) send?

   - [x] no-store
   - [ ] public, max-age=60
   - [ ] public, max-age=10
   - [ ] no header; caches know

   <details><summary>Answer</summary>

   Personal data must not be stored by shared caches, or by the browser at all here.

   </details>

5. <!-- q: open id="38c0afa3" -->
   Before this lesson, why did three servers effectively triple the login rate limit?

   <details><summary>Answer</summary>

   Each server counted failed logins in its own memory, so an attacker spread over three servers got five tries on each. With the counts in Redis, all servers share one count.

   </details>

## Practice
<!-- bite: 4b98f86b-e090-45c0-a962-c671be71aab2 -->

1. Write the four tests from step 4.
2. Add `bump("menu")` to every menu write, including `setPhoto` and the worker's `setProcessedPhoto`. Write a test for each.
3. Add the `no-store` middleware to the orders, payments and auth routers, and a test that checks the header.
4. Cache the OpenAPI JSON from API Docs with OpenAPI 2 in memory: build it once at start-up, not on every request.
5. Add a counter of cache hits and misses (a simple object with two numbers is fine for now) and show it in `GET /v2/admin/queues`. Observability 2 turns it into a real metric.

**Done when** `GET /v2/menu` hits Postgres at most once every 10 seconds under repeated requests (check with Postgres's logs or the counter), a staff edit shows on the very next request, stopping the cache container leaves the menu working, a repeated request with `If-None-Match` gets 304, and the login rate limit holds across two copies of the server running on different ports.

## Before moving on
<!-- bite: fc38fd98-b043-4944-8d38-5419a618b304 -->

The menu now comes from memory in a millisecond, stays honest when Mama edits it, survives the cache dying, and doesn't stampede at lunch. The rate limits are finally shared between servers.

Mama has a new use for all this. She's printing flyers and sending SMS for the December promo, and the link to the promo page is far too long for either. A short link is a tiny feature with a big problem inside it: when the SMS goes out, one link gets hundreds of clicks a second, which is exactly the kind of load a cache is for.

**Next:** [[backend/frameworks/express/05-what-real-products-need/046-short-links-1|Short Links 1: Codes, Redirects and Safe Destinations]]. Codes that can't collide, links that can only go where Mama trusts, and the right redirect.

## Related
<!-- bite: c9fdb0e9-314f-432c-9081-acf97a70efd1 -->

- [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Previous: Caching with Redis 1]]
- [[backend/frameworks/express/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection]] — the queries whose answers we now cache
- [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security]] — where the rate limits started
- [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] — the other Redis, and why it's set up differently

## About this lesson
<!-- bite: b2b4fd5c-cb54-4e20-8ec3-7dab6590edcf -->

**Level:** Advanced. Lesson 45, part 2 of 2 on caching, in [[backend/frameworks/express/index|Express]]. Covers invalidation with generation numbers (write, then bump), HTTP caching with `Cache-Control` and `ETag`, `no-store` for personal routes, rate limits in Redis shared by every server, and testing the cache. Split from the single "Caching with Redis" lesson on 2026-12-09.
