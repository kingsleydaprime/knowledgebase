---
id: af5c71cb-7421-43db-920b-d35209abac41
---

# Rate Limiting 2: Building a Token Bucket That Holds Across Servers

**A token bucket lets each client burst up to a limit and then settle to a steady rate, and it only works across several servers if they share one bucket and update it in one atomic step.**

## What a token bucket is
<!-- bite: 6f85b199-c747-4953-9eea-69f92c1a567b -->

[[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting 1]] compared the algorithms and picked the token bucket. Here we build it.

Each client has a bucket of tokens. Every request spends one. The bucket refills at a steady rate, up to a fixed size. A client that's been quiet has a full bucket and can send a burst; a client sending non-stop gets exactly the refill rate. When the bucket is empty, the answer is `429 Too Many Requests`, with a header saying how long to wait.

The algorithm is ten lines. The hard part is everything around it: the headers, where the bucket lives, and two mistakes that only show up with more than one server.

## Before you start
<!-- bite: edd1ed94-66d0-497c-80ec-f309eeae4684 -->

You should have read [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting 1]] (the algorithms and what to key on) and finished [[backend/03-api-engineering/05-pagination-2/index|Pagination 2]].

After this lesson you will be able to:

1. Write a token bucket that works out its refill from the time, with no timer.
2. Answer with 429, `Retry-After` and the `RateLimit-*` headers.
3. Show why a limiter in each server's memory lets several times the limit through.
4. Show why "read, then write" lets a burst through, and fix it with one atomic step.

## Where we stopped
<!-- bite: 57191d51-eb98-4873-9411-4580f7a3b227 -->

`api/` serves orders with errors, versions and cursor pages. But the chops app has a bug: when the network is slow it re-requests the menu in a tight loop, and one phone sends hundreds of requests a minute. Today we add `api/limiter.ts`.

## Think of it like this
<!-- bite: 949ae2c0-e867-44ab-91d7-5eab134ec96b -->

Every customer at Mama Put gets a card with 10 stamps. Each plate costs a stamp. Every minute, the cashier adds one stamp back, but a card never holds more than 10. Come in hungry after a quiet week, and you can order 10 plates at once. Try to order a plate every few seconds all day, and you'll get one a minute.

**Where the picture stops working.** With four cashiers, each might keep their own list of cards, and a customer who goes to each in turn gets four times the stamps. And if two cashiers look up the same card at the same moment, both see 1 stamp left, and both sell a plate. A program has both problems, and you can't see them in testing with one server.

## Terms used in rate limiting
<!-- bite: 7ca855fa-4b7e-4b48-bd18-41e38e5ea170 -->

1. **Token bucket**: This is a limiter where each request spends a token, and tokens refill at a steady rate up to a fixed number.
2. **Capacity**: This is the most tokens a bucket can hold: the biggest burst a client can send.
3. **Refill rate**: This is how many tokens come back per second: the steady rate a client gets.
4. **429 Too Many Requests**: This is the status for "you've used up your limit; try later".
5. **`Retry-After`**: This is the header that says how many seconds to wait before trying again.
6. **Atomic**: This means an operation happens as one step that nothing else can run in the middle of.
7. **Race condition**: This is a bug where the result depends on which of two things running at the same time happens first.

## Why a token bucket, in one picture
<!-- bite: 59519491-b266-4f21-92c2-4916ac4a6df6 -->

Rate Limiting 1 said a fixed window lets a burst through at the boundary. Here are the numbers, for a limit of 100 a minute:

![A limit of 100 a minute, with 100 requests just before 12:00 and 100 just after: a fixed window lets all 200 through in one second, a token bucket lets 101](../../images/ba-boundary-burst.svg)

The fixed window resets its counter at 12:00, so it sees two separate minutes. The token bucket has no boundary: after the first 100, it holds about 1.7 tokens a second later, so it lets one more through.

## No timer needed
<!-- bite: c456c65c-daa8-4cc9-b493-0bc82f9c7f12 -->

You might think a bucket needs a timer adding a token every second, for every client. It doesn't. Store two numbers per client, the tokens left and the time you last looked. When a request comes, work out how many tokens have come back since then:

`tokens now = smaller of (capacity, tokens then + seconds passed × refill rate)`

Then spend one if there's at least one. A million quiet clients cost nothing until they send a request.

![Token bucket, capacity 10, refilling 1 a second: a burst of 10 empties it, then a request every half second gets every other one through](../../images/ba-bucket-timeline.svg)

## Step 1: the bucket
<!-- bite: a412831e-392e-4eaa-96ba-83f1b8031d4e -->

In `api/`, create `limiter.ts`. The first part is the bucket itself and the headers; the second part is two ways to store buckets, which we'll compare in Steps 3 and 4:

```ts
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
```

## Step 1: what the bucket part does
<!-- bite: 4720a5e2-4d5e-466a-b6cd-2ff4e0cc9228 -->

1. **`take`** is pure: it gets a bucket and the time, and returns the new bucket and a decision. It never reads a clock itself, so the tests can say "now it's 0 ms, now it's 500 ms" and get the same answer every time.
2. A **new client** starts with a full bucket, which is why a first burst is allowed.
3. **`retryAfter`** is how long until one token is back. **`resetAfter`** is how long until the bucket is full again, which goes in `RateLimit-Reset`.
4. **`rateLimitHeaders`** sends the limit, the tokens left and the reset on every answer, plus `Retry-After` on a 429.

## Step 2: answer 429 in orders.ts
<!-- bite: 618d026a-5115-4838-8dcd-07e617c324b6 -->

Put the check at the very top of the handler, before any real work, keyed on the client's API key:

```ts
const store = new AtomicStore();
const rule = { capacity: 10, perSecond: 1 };
// ...inside the handler, first thing:
const who = String(req.headers["x-api-key"] ?? req.socket.remoteAddress);
const d = await checkAtomic(store, who, rule, Date.now());
for (const [name, value] of Object.entries(rateLimitHeaders(rule, d))) res.setHeader(name, value);
if (!d.allowed) return sendProblem(res, problems.tooMany(`try again in ${d.retryAfter} s`));
```

Add `tooMany` to `problem.ts`: status 429, `type` ending `rate-limited`. `res.setHeader` keeps the headers for whatever answer follows, so a 200 carries them too. That's how a well-behaved app sees `RateLimit-Remaining: 1` and slows down **before** it hits the wall.

## Step 2: try it
<!-- bite: eca82e3b-cc5e-4fd1-8d8e-06596094059a -->

**Predict**, then try: `for i in $(seq 12); do curl -s -o /dev/null -w '%{http_code} ' -H 'X-API-Key: chops-app' localhost:8080/v2/orders; done`.

<details><summary>What you should see</summary>

`200` ten times, then `429 429`. Wait a second and one more `200` gets through.

</details>

**Done when** the 11th request gets a 429 problem with `Retry-After: 1`, and a 200 shows `RateLimit-Remaining`.

## Step 3: four servers, four buckets
<!-- bite: 705e4f76-88ce-45b5-ac19-e1ef7661896b -->

Mama Put runs four copies of the API behind a load balancer, which sends request 1 to server 1, request 2 to server 2, and so on. If each server keeps buckets in its own memory, each one sees only a quarter of chops-app's requests:

![Four servers each keeping their own count: a limit of 10 lets 40 through, one bucket on each server](../../images/ba-four-servers.svg)

## Step 3: one shared bucket
<!-- bite: 5e150ea8-5ddd-4e67-8a9d-282b9745fb15 -->

The fix is one store that every server talks to, normally Redis:

![All four servers share one bucket in Redis: a limit of 10 lets 10 through, whichever server each request lands on](../../images/ba-shared-bucket.svg)

**Predict** how many of 40 requests at the same moment get through each way, then read the lab's fourth test.

<details><summary>What the lab shows</summary>

40 with four separate stores, 10 with one shared store. And with separate stores the real limit changes whenever you add or remove a server.

</details>

## Step 4: read, then write, is a race
<!-- bite: 8865d3c7-7dbf-44b1-ac19-e39883bb43d5 -->

A shared store isn't enough on its own. The obvious code reads the bucket (`GET`), decides, and writes it back (`SET`). That's two trips to Redis, and between them another server can read the same bucket:

![Read then write: both servers read 5 tokens before either writes, both allow their request, and the bucket loses a token it should have spent](../../images/ba-split-race.svg)

## Step 4: what the lab shows
<!-- bite: 8d4962e8-3c81-4d8d-8db5-b27b4bd2e123 -->

In the lab, 20 requests arrive at once for a bucket of 5. With `checkSplit`, all 20 read a full bucket before any write lands, so **all 20 are allowed**. With `checkAtomic`, exactly 5 are.

**Done when** you can explain, from the picture, why `checkSplit` allowed 20, and the lab's fifth test passes.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py rate-limiting-2/typescript` runs the tests and checks this page still shows the same code.

## The atomic step in real Redis
<!-- bite: 2ab1fdec-155f-442b-ab6d-04a7f4f3488e -->

Redis runs a Lua script as one step: no other command runs until it ends. So `take` moves into the script, and each request is one round trip:

```lua
-- KEYS[1] = "bucket:chops-app"; ARGV = capacity, perSecond, now (ms)
local b = redis.call("HMGET", KEYS[1], "tokens", "last")
local cap, rate, now = tonumber(ARGV[1]), tonumber(ARGV[2]), tonumber(ARGV[3])
local tokens = math.min(cap, (tonumber(b[1]) or cap) + (now - (tonumber(b[2]) or now)) / 1000 * rate)
local allowed = tokens >= 1
if allowed then tokens = tokens - 1 end
redis.call("HSET", KEYS[1], "tokens", tokens, "last", now)
redis.call("PEXPIRE", KEYS[1], math.ceil(cap / rate * 1000)) -- a full bucket needs no storing
return { allowed and 1 or 0, math.floor(tokens) }
```

The last line before `return` is a free saving: once a bucket would be full again, deleting it changes nothing, because a missing bucket starts full. Use `now` from your servers, kept in sync by NTP, or Redis's own `TIME`. In Node, libraries such as `rate-limiter-flexible` ship scripts like this, tested; this lesson is so you know what they do.

## Check your understanding
<!-- bite: fb9d9462-1566-453e-b0be-3da72983abb1 -->

Try each one before you open the answer.

1. <!-- q: exact id="a3e81c56" answer="4" -->
   A bucket has capacity 20 and refills 2 tokens a second. It's empty at 12:00:00. How many requests can it allow at 12:00:02?

   <details><summary>Answer</summary>

   4: two seconds at 2 tokens a second.

   </details>

2. <!-- q: mcq id="5d9c0f27" -->
   Your limit is 100 a minute per API key, kept in each server's memory. You run 3 servers behind a round-robin load balancer. Roughly how many requests a minute can one key really send?

   - [ ] 33
   - [ ] 100
   - [x] 300
   - [ ] it depends only on the key

   <details><summary>Answer</summary>

   About 300: each server allows 100, and the load balancer spreads the key's requests across all three. Add a fourth server and it becomes 400.

   </details>

3. <!-- q: mcq id="e6a24b80" -->
   Two servers share one Redis. Each does `GET bucket`, decides, then `SET bucket`. What goes wrong under load?

   - [ ] Redis refuses two `GET`s at once
   - [x] both can read the same token count before either writes, so both allow a request with one token
   - [ ] the bucket refills twice as fast
   - [ ] nothing, because Redis is single-threaded

   <details><summary>Answer</summary>

   It's a race. Redis runs each command alone, but the gap is *between* the `GET` and the `SET`, where the other server's `GET` fits. A Lua script makes read, decide and write one command.

   </details>

4. <!-- q: gap id="1b7f54d9" answers="429;Retry-After" -->
   When a client's bucket is empty, answer with status ___, and a ___ header saying how many seconds to wait.

   <details><summary>Answer</summary>

   429 Too Many Requests, and `Retry-After`.

   </details>

5. <!-- q: open id="c09d3e72" -->
   Why send `RateLimit-Remaining` on successful answers too, not only on a 429?

   <details><summary>Answer</summary>

   So a well-behaved client can see it's running low and slow down before it's refused, instead of hitting the wall, getting errors, and retrying. It turns the limit into something a client can plan around.

   </details>

## Before moving on
<!-- bite: 78d721f3-e619-47ff-b749-10dd2cc9d04a -->

A 429 tells the client to try again later. So does a 503, and so does a timeout. But "try again" is dangerous for a `POST /orders`: if the first one actually worked and only the answer was lost, trying again makes a second order. [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]] explains the problem and the tools; Idempotency and Retries 2 builds them into `api/`.

## Related
<!-- bite: b6132d58-3044-4d7b-b319-d5ac141ea104 -->

- [[backend/frameworks/cross-language-recipes|Cross-language recipes]]: rate limiting in each language's ecosystem.
- [[cybersecurity/04-web-security/02-secure-authentication|Secure authentication]]: limiting login attempts by account and by IP.
- [[architecture/02-building-blocks/index|Building blocks]]: where rate limiting sits in a whole system.

## About this lesson
<!-- bite: ee9da34d-281b-4ea3-a63a-b2e289509a84 -->

- **Level:** intermediate. Part 2 of 2 on rate limiting, in backend section 03.
- **Checked:** the lab allows a burst of 10, refuses the 11th with `Retry-After: 1`, refills to capacity and no further, lets 40 through with four separate stores and 10 with one shared store, and lets all 20 of 20 simultaneous requests through a 5-token bucket with read-then-write against exactly 5 with an atomic update; `scripts/diagrams/backend_api.py` runs the same bucket for the pictures (200 vs 101 at the window boundary, one allowed per second after a burst). The `RateLimit-*` headers follow the IETF draft "RateLimit header fields for HTTP", which is not yet an RFC, so libraries differ in the exact names. The Lua script is not run by the lab.
