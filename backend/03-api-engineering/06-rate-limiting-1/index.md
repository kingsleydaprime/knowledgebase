---
id: 0ae3c207-cdf7-42a3-ac19-7b31d664b8c5
---

# Rate Limiting 1: Counting Requests, and Who They're From

**Rate limiting caps how many requests one client may send in a period, so a bug, an attacker or a retry storm from one client can't slow the API down for everyone else.**

## What rate limiting is
<!-- bite: 196195a8-d265-488f-84f4-90dc15e3f22f -->

Every request to Mama Put costs something: a slice of a server, a database query, maybe a call to the payment provider. One client sending too many, whether a phone stuck in a retry loop, a scraper, or someone guessing passwords, takes that from everyone else.

A rate limiter counts each client's requests and refuses the ones over a limit, such as 100 a minute, with `429 Too Many Requests`. Two questions decide whether it works: **how to count** (the algorithm), and **who counts as one client** (the key). This lesson answers both; [[backend/03-api-engineering/07-rate-limiting-2/index|Rate Limiting 2]] builds the limiter.

## Before you start
<!-- bite: aefaabad-ad83-4a28-9bf5-d4763209a73d -->

You should have finished [[backend/03-api-engineering/05-pagination-2/index|Pagination 2]].

After this lesson you will be able to:

1. Explain the fixed window, sliding log, sliding counter, token bucket and leaky bucket, and what each gets wrong.
2. Show the fixed window's boundary burst with numbers.
3. Choose a key: API key, user, IP address, or route.
4. Find the real client's address behind a load balancer without trusting what the client wrote.
5. Say where limits belong, from the CDN down to the database pool.

## Where we stopped
<!-- bite: 1ef7e905-c6b7-4240-88b5-bf3ca1d221fb -->

`api/` serves orders with errors, versions and cursor pages. Nothing stops one client from calling it as fast as it can. Today we add `api/windows.ts`: three ways of counting, run side by side, and the function that decides who a request is from.

## Think of it like this
<!-- bite: 2be57249-e6d9-44b7-adf7-70519632b15d -->

Mama Put lets each customer order 10 plates an hour. The cashier could count "plates since the clock struck the hour": then someone orders 10 at 12:59 and 10 more at 1:00, and gets 20 in two minutes. Or the cashier could count "plates in the last 60 minutes", which is fair, but means writing down the time of every plate.

And who is "one customer"? If the cashier goes by the shirt colour, a whole office in blue shirts shares one limit. If they go by the name the customer gives, anyone can make up a new name.

**Where the picture stops working.** A cashier can see faces. A server sees only what's in the request: an API key if the client sends one, and an IP address, which many phones may share and which a proxy can hide.

## Terms used in rate limiting
<!-- bite: 8748fbe8-3e71-449b-bb25-e5d966ba4712 -->

1. **Rate limit**: This is the most requests one client may make in a period, such as 100 a minute.
2. **Window**: This is the period the limit counts over.
3. **Burst**: This is many requests in a very short time.
4. **Key**: This is what the limiter uses to decide which requests belong to one client, such as an API key or an IP address.
5. **429 Too Many Requests**: This is the status for "you've used up your limit; try later".
6. **`X-Forwarded-For`**: This is a header in which proxies list the addresses requests came from. The client can put anything in it too.
7. **Load shedding**: This is refusing requests because *your* server is overloaded, whoever sent them.

## Algorithm 1: the fixed window
<!-- bite: 64ea2da0-dfc8-4a1c-9957-28e5bfe73581 -->

Keep one counter per client per clock minute. Each request adds one; over 100, refuse. At the start of the next minute, start again from 0.

It's one number per client, and easy to understand. Its flaw is the boundary: the counter for 12:00 doesn't know about the requests at 11:59. A client can send 100 in the last half-second before 12:01 and 100 in the first half-second after, which is 200 in one second, and every one of them "within the limit".

## Algorithm 2: the sliding log
<!-- bite: bf3c8ca9-42f9-4d7c-a543-663678d4ee82 -->

**The sliding log** keeps the time of every allowed request, and counts those in the last 60 seconds. It's exact, but it stores one timestamp per request: a client allowed 10,000 an hour is 10,000 numbers.

## Algorithm 3: the sliding counter
<!-- bite: 8bee19ec-0880-4817-88dd-4e725fbd9eeb -->

**The sliding counter** keeps just two counters, this minute's and last minute's, and guesses how many of last minute's requests are still inside the sliding window:

![Sliding counter: a quarter of the way into this minute, the sliding window still covers three quarters of last minute, so its 80 count as 60](../../images/ba-sliding-weight.svg)

The guess assumes last minute's requests were spread evenly. If all 80 actually came in its first second, they've already slid out of the window, and the counter wrongly refuses 20 requests the sliding log would allow. In practice it's close enough, costs two numbers, and is what many production limiters use.

## Comparing the three on the same requests
<!-- bite: 61f487de-8d91-4880-8818-e2abce7af0d5 -->

Here are all three on the boundary burst, 100 requests just before 12:01 and 100 just after, with a limit of 100 a minute:

![The same 200 requests around 12:01 with a limit of 100 a minute: fixed window lets 200 through, sliding log 100, sliding counter 101](../../images/ba-three-windows.svg)

The sliding counter lets one extra through. By the end of that half-second, a sliver of the old minute has slid out of the window, so it counts a little less. That's the price of the estimate.

## Algorithms 4 and 5: the token bucket and the leaky bucket
<!-- bite: fa2fb0aa-a907-47e5-a1d2-ab5e469678ac -->

**The token bucket** gives each client a bucket of tokens, refilled at a steady rate up to a fixed size; each request spends one. A quiet client can burst up to the size, and a busy one gets the refill rate. Real clients are bursty (an app opening fires ten requests at once, then goes quiet), and the bucket allows that without allowing a flood. **It's the usual default**, and [[backend/03-api-engineering/07-rate-limiting-2/index|Rate Limiting 2]] builds it.

**The leaky bucket** puts requests in a queue that drains at a constant rate. It smooths traffic perfectly, but requests wait in the queue instead of being refused, which adds delay. It suits protecting something fragile that must see a steady rate, such as an SMS provider that allows 10 messages a second.

## Step 1: three windows side by side
<!-- bite: c6046209-74a8-40a8-9455-59703ddcc265 -->

In `api/`, create `windows.ts`. Each counting function takes a list of request times and says how many it lets through. The last two functions decide who a request is from:

```ts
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
```

## Step 1: what each piece does
<!-- bite: 456e0913-67c4-4177-91d7-d37c0c023161 -->

1. **`fixedWindow`** files each request under its clock minute (`Math.floor(t / windowMs)`), so minute 0 and minute 1 never see each other's counts.
2. **`slidingLog`** drops times older than a window from the front of the log, then counts what's left.
3. **`slidingCounter`** works out how far into this minute it is (0 to 1), counts last minute's requests at the weight `1 − intoWindow`, and adds this minute's.
4. **`clientIp`** and **`limitKey`** are the "who" half, explained below.

## Step 2: predict, then run
<!-- bite: 4cfbe90f-3fd4-4c7e-aa83-47ed9e352998 -->

Before running the lab, write down how many of the boundary burst's 200 requests each algorithm lets through, with a limit of 100 a minute. Then a second case: 80 requests in the first second of a minute, and 60 more at 15 seconds into the next minute. How many of the 60 does the sliding log allow, and the sliding counter?

<details><summary>What the lab shows</summary>

Boundary burst: fixed window 200, sliding log 100, sliding counter 101. Second case: the sliding log allows all 60 (the 80 were more than a minute before), the sliding counter only 40 (it counts the 80 as 80 × 0.75 = 60).

</details>

**Done when** your predictions are written down, the lab passes, and you can say why the sliding counter got each case slightly wrong.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py rate-limiting-1/typescript` runs the tests and checks this page still shows the same code.

## What to key on
<!-- bite: bb1b20b7-9b95-4c67-ae45-29d7d44565f2 -->

Getting the key wrong makes a limiter useless, or makes it an outage of its own:

1. **API key or user id**: the best key. One client is one key, wherever it connects from. It needs the API key or login checked first.
2. **IP address**: for requests with no key, such as login or sign-up. But many people share an address: a whole office, or thousands of phones behind one mobile carrier address. Limit by IP gently.
3. **IP and route together**: for login and password reset, so guessing passwords is slowed without blocking the rest of the API.
4. **Everyone together**: to protect one fragile thing, such as the SMS provider. Blunt, but sometimes right.

And limit expensive routes separately. A search that scans the orders table and a cheap health check shouldn't share one budget, which is why `limitKey` adds the route.

## Behind a load balancer
<!-- bite: 28ecc8b7-c3be-4fe8-8b2d-5788ab6600cd -->

Mama Put's servers sit behind a load balancer, so every request's socket comes from the load balancer's address, 10.0.0.5. Key on that, and all of Lagos shares one limit. The load balancer adds the real address to `X-Forwarded-For`. But the client can send that header too, with anything in it:

![X-Forwarded-For through a load balancer: the client can write anything at the left, so take the rightmost address that is not one of your own proxies](../../images/ba-forwarded-for.svg)

## Reading the header safely
<!-- bite: d7c88400-61a3-44d3-b2cc-c394b23c106f -->

So `clientIp` only reads the header when the request came from our own load balancer, and walks it **from the right**, skipping our proxies. The first address that isn't ours is the one our load balancer saw. Anything to its left was written by the client and is ignored. Trusting the leftmost entry lets an attacker pick a new "address" on every request and never be limited.

## Step 3: work out the key in orders.ts
<!-- bite: 03700fda-d0d5-42d8-97bd-82135bfb6628 -->

The limiter itself comes in Rate Limiting 2, but the key can be worked out now, at the top of the handler:

```ts
const ip = clientIp(req.socket.remoteAddress ?? "", req.headers["x-forwarded-for"] as string | undefined, new Set(["10.0.0.5"]));
const key = limitKey(req.headers["x-api-key"] as string | undefined, ip, `${req.method} ${route}`);
console.log("limit key", key);
```

Use the route pattern (`/v2/orders/:id`) for `route`, not the real path, or every order id gets its own budget.

**Done when** a request with `X-API-Key: chops-app` logs `key:chops-app:...`, one without logs `ip:...`, and sending your own `X-Forwarded-For: 1.2.3.4` straight to the server doesn't change the logged address.

## Where limits belong
<!-- bite: 9d71d1d0-be47-43e3-9085-b8b79dd93cda -->

![Rate limits in layers: the CDN stops floods, the gateway does coarse per-IP limits, the application does per-key rules, and the database pool caps the rest](../../images/ba-limit-layers.svg)

Each layer catches what the one below can't. A limit in your application still costs a request, a little memory and a trip to Redis for every refused request, so it can't protect you from a real flood: that belongs at the CDN. Put crude limits as far out as you can, and the business rules ("10 orders a minute per app") in the application.

## Neighbours that get confused with rate limiting
<!-- bite: e19ca988-aad0-484d-927d-e5d2f3aea7db -->

1. **Throttling**: slowing requests down instead of refusing them (the leaky bucket).
2. **Quotas**: a budget over a long period, such as 10,000 requests a month, usually tied to a price plan.
3. **Concurrency limits**: how many requests may run *at the same moment*, not how many per minute. Often the better control for slow, expensive routes.
4. **Load shedding**: refusing work because you're overloaded, whoever sent it. A rate limit protects you from one client; load shedding protects you from all of them.
5. **Backpressure**: the general idea behind all of these: telling the sender to slow down instead of accepting work you can't do.

## Getting it wrong
<!-- bite: da95652b-e22e-440c-8a35-93d21b75f062 -->

1. **Guessing the limit.** Measure normal use first, and set the limit above what your busiest honest clients really do.
2. **No exemptions.** Health checks, your own monitoring and internal services shouldn't hit the public limit.
3. **Limiting login only by IP.** An attacker spreads guesses across many addresses. Limit by account *and* by IP; see [[cybersecurity/04-web-security/02-secure-authentication|secure authentication]].
4. **Retrying without jitter.** Refused clients all come back at the same moment; [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]] spreads them out.

## Check your understanding
<!-- bite: 55e9bdf7-3980-411b-a2a6-13593ccc7e80 -->

Try each one before you open the answer.

1. <!-- q: exact id="4e9a1c07" answer="200" -->
   A fixed window allows 100 requests per clock minute. A client sends 100 requests at 10:14:59.6 and 100 more at 10:15:00.2. How many are let through?

   <details><summary>Answer</summary>

   200. The two batches fall in different clock minutes, so each has its own counter of 100. That's 200 in under a second.

   </details>

2. <!-- q: exact id="b72d3f15" answer="70" -->
   A sliding counter has a limit of 100 a minute. Last minute had 60 requests. It's now 30 seconds into this minute, with 0 requests so far. How many more requests will it allow?

   <details><summary>Answer</summary>

   70. The estimate is 60 × (1 − 0.5) + 0 = 30, so it allows requests while the estimate is under 100: 70 more.

   </details>

3. <!-- q: mcq id="d81e60a4" -->
   Requests reach your API through your load balancer at 10.0.0.5 with `X-Forwarded-For: 9.9.9.9, 102.89.3.14`. Which address should the limiter use?

   - [ ] 10.0.0.5
   - [ ] 9.9.9.9
   - [x] 102.89.3.14
   - [ ] all three

   <details><summary>Answer</summary>

   102.89.3.14, the rightmost address that isn't one of your proxies: that's the one your load balancer saw. 9.9.9.9 was written by the client. 10.0.0.5 is your own load balancer, and keying on it puts every user under one limit.

   </details>

4. <!-- q: mcq id="0c5f8e93" -->
   Which algorithm lets a quiet client send a burst of requests, then holds it to a steady rate?

   - [ ] fixed window
   - [ ] sliding log
   - [x] token bucket
   - [ ] leaky bucket

   <details><summary>Answer</summary>

   The token bucket: a full bucket allows a burst up to its size, then the refill rate sets the pace. The leaky bucket queues the burst and lets it out slowly.

   </details>

5. <!-- q: open id="6a3be2d8" -->
   Mama Put limits `POST /login` to 5 tries a minute per IP address. Give one way an attacker gets around it, and one way honest users get hurt. What would you add?

   <details><summary>Answer</summary>

   An attacker spreads guesses at one account across many IP addresses (a botnet, rotating proxies). Honest users behind one shared address (an office, a mobile carrier) lock each other out. Add a limit per account as well, so one account can't be guessed at from many addresses, and keep the per-IP limit gentle.

   </details>

## Before moving on
<!-- bite: 7e768f9a-6790-446d-a3b2-418b7e854b90 -->

You can count requests and say who they're from. Rate Limiting 2 turns that into a token bucket that answers 429 with the right headers, and shows why it only works across several servers if they share one bucket and update it in one atomic step.

## Related
<!-- bite: 7da013eb-e6c0-4fdc-8b21-b75c564fac9a -->

- [[backend/03-api-engineering/07-rate-limiting-2/index|Rate Limiting 2]]: building the token bucket.
- [[devops/02-networking-and-web/index|Networking and web]]: load balancers and forwarded headers.
- [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|Site reliability engineering]]: load shedding.
- [[architecture/02-building-blocks/index|Building blocks]] · [[architecture/interview/01-system-design-round|System design round]]: rate limiters in whole-system designs.

## About this lesson
<!-- bite: 7e5ad387-2336-4dbb-86df-1e25e6ada9bd -->

- **Level:** intermediate. Part 1 of 2 on rate limiting, in backend section 03.
- **Checked:** the lab runs the fixed window, sliding log and sliding counter on the boundary burst (200, 100 and 101 let through), on steady traffic (all let through), and on an uneven case where the counter's estimate is wrong (40 of 60 vs the log's 60 of 60); it ignores `X-Forwarded-For` from strangers and takes the rightmost untrusted address from our load balancer. `scripts/diagrams/backend_api.py` repeats the three algorithms in Python and asserts the same numbers for the pictures.
