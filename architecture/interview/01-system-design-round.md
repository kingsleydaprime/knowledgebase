---
id: e681ffa5-9f92-4fc0-a0ab-002eda01b585
kind: interview-bank
---

# Architecture Interview Questions: The System Design Round

**The interviewer wants to see how you think, not how much you have memorised.**

The interviewer watches you handle a vague brief, make a call and say why. Candidates fail far more often by jumping straight to a diagram than by not knowing what a CDN is.

## The framework, every time

Use the same six steps in every design question:

1. **Requirements (5 min):** what it must do, how big and how fast, and what's explicitly out of scope.
2. **Estimation (5 min):** requests per second, storage and bandwidth, in round numbers, out loud.
3. **API and data (5 min):** the interface, then the data model.
4. **High level (10 min):** boxes and arrows, happy path only.
5. **Deep dive (15 min):** the part they pick, or the interesting bottleneck you offer.
6. **Trade-offs (5 min):** what breaks, and what you'd change at ten times the size.

Skipping step 1 is the most common failure. Numbers worth knowing: 1 million requests a day is about 12 per second, and 1 billion a day about 12,000; consumer products read about 100 times more than they write; one PostgreSQL machine handles thousands of queries a second, so don't shard on the first slide; 1 KB × 1 million a day is about 1 GB a day, or 365 GB a year.

## Classic designs

### A URL shortener
<!-- q: interview id="a5c91fb1" level="intermediate" hot="2" -->

Design a URL shortener.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Requirements first: shorten, redirect, maybe analytics and expiry; heavily read-dominated, about 100 reads to 1 write.
- The real decision is how to make the short key.
- Hash the URL and truncate: needs collision handling, and the same URL always gives the same key.
- Auto-increment plus base62: no collisions, but sequential codes can be enumerated, which leaks information.
- A pool of pre-generated keys handed out in batches: no coordination on writes and no collisions, usually the best answer; then a cache in front of the store absorbs most reads.

**Follow-up:** Should the redirect be a 301 or a 302?

**Detail worth adding:** A 301 (permanent) is cached by the browser, so later clicks never reach your servers: great for load, fatal for click analytics. A 302 (temporary) brings every click back to you. Pick based on whether analytics is a requirement, which is why step 1 matters.

**Revise:** [[backend/16-build-real-systems/01-a-url-shortener/index|A URL Shortener]], [[architecture/02-building-blocks/02-caching/index|Caching]].

</details>

### A rate limiter
<!-- q: interview id="9bac1ddc" level="advanced" hot="2" -->

Design a rate limiter.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Fixed window: count per clock window; simple, but allows twice the limit in a burst across a boundary.
- Sliding window log: store every request's timestamp; exact but memory-hungry. Sliding window counter: a weighted blend of two windows; cheap and close, the usual choice.
- Token bucket: tokens refill at a steady rate and allow bursts up to the bucket size; best for APIs. Leaky bucket: a fixed outflow that smooths traffic.
- The real question is distribution: counters per instance let N instances allow N times the limit, so use a shared store like Redis (atomic with a Lua script) or local buckets with periodic syncing.
- Return `429` with `Retry-After` and rate-limit headers, and limit by API key rather than IP, because many users share an IP behind NAT.

**Follow-up:** Redis goes down. Does your limiter let everything through or block everything?

**Detail worth adding:** It's a deliberate choice, and you must name it. Fail open keeps the service available but drops abuse protection while Redis is out; fail closed protects you but turns a Redis outage into a full outage. Most public APIs fail open with a looser local limit as a backstop.

**Revise:** [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting 1]], [[backend/03-api-engineering/07-rate-limiting-2/index|Rate Limiting 2]].

</details>

### A news feed
<!-- q: interview id="9e8e1ce4" level="advanced" hot="2" -->

Design a news feed, like a Twitter or Instagram timeline.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The central trade-off is fan-out on write against fan-out on read.
- Fan-out on write (push): when you post, write into every follower's precomputed feed; reads are one lookup, but a celebrity with 50 million followers triggers 50 million writes.
- Fan-out on read (pull): build the feed when it's read by querying everyone you follow; cheap writes, expensive reads, and bad for people who follow thousands.
- The answer is a hybrid: push for normal users, pull for celebrities, merged at read time.
- Follower counts are extremely skewed, so no single strategy fits everyone.

**Follow-up:** How do you paginate the feed?

**Detail worth adding:** With a cursor ("items older than this ID"), not an offset. Offset pagination shows duplicates or skips items when new posts arrive while you scroll, and gets slower the deeper you go because the database still walks past every skipped row.

**Revise:** [[architecture/05-case-studies/01-designing-real-systems|Designing Real Systems]].

</details>

## Building blocks

### When not to use microservices
<!-- q: interview id="b26d0cfe" level="intermediate" hot="2" -->

When would you *not* use microservices?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Microservices trade local complexity for distributed complexity.
- You gain independent deploys, independent scaling and team autonomy.
- You pay with network calls that fail, no easy transactions across services, eventual consistency, distributed tracing, and an operational load that needs a platform team.
- For a small team or an unproven product, start with a modular monolith: you can't draw good service boundaries before you understand the domain.
- Extract a service for a specific reason: very different scaling needs, or a team blocked by someone else's deploys.

**Follow-up:** You've decided to extract a service from the monolith. How do you do it without a big rewrite?

**Detail worth adding:** The strangler fig pattern: put a facade in front, route one piece of functionality at a time to the new service, and remove it from the monolith once traffic has moved. Wrong boundaries are much cheaper to fix while they're function calls than once they're network calls.

**Revise:** [[architecture/03-architectural-patterns/01-monolith-microservices-serverless/index|Monolith, Microservices, Serverless]], [[backend/12-microservices/01-service-boundaries-1/index|Service Boundaries 1]].

</details>

### Where to cache
<!-- q: interview id="06c2a2fa" level="intermediate" hot="2" -->

Where would you cache, and what's the hardest part?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The layers: browser, CDN, API gateway, in-process in the app, a shared cache like Redis, and the database's own buffer pool.
- Strategies: cache-aside (the most common), read-through, write-through (consistent but slower writes), write-behind (fast writes, risk of loss).
- The hardest part is invalidation.
- Stampede: a hot key expires and thousands of requests hit the database at once; let one request refill while the others wait, and add jitter to expiry times.
- Penetration: repeated requests for keys that don't exist skip the cache every time; cache the "not found" result or use a Bloom filter.

**Follow-up:** After a restart, the whole cache is empty and the database falls over. What happened, and how do you prevent it?

**Detail worth adding:** A cache avalanche: every key is missing or expires at once, so all traffic lands on the database together. Prevent it with jittered expiry times so keys don't expire together, and by warming the cache (loading the hottest keys) before taking full traffic.

**Revise:** [[backend/09-caching/05-invalidation-1/index|Invalidation 1]], [[architecture/02-building-blocks/02-caching/index|Caching]].

</details>

### CAP, correctly
<!-- q: interview id="53b59150" level="intermediate" hot="1" -->

Explain the CAP theorem correctly, and say why most people who quote it get it wrong.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- During a network partition, a system must choose between consistency and availability; that's the whole theorem.
- "CA" isn't a real option: partitions happen whether you like it or not, so a distributed system is CP or AP.
- The "C" is linearizability, not the C in ACID.
- CAP says nothing about the normal case with no partition, which is almost all the time.

**Follow-up:** What does PACELC add?

**Detail worth adding:** If Partitioned, choose Availability or Consistency; Else, choose Latency or Consistency. The "else" half is where systems live day to day: even when healthy, stronger consistency costs latency, which is why Dynamo-style stores are fast when nothing is wrong.

**Revise:** [[architecture/01-system-design-fundamentals/04-cap-and-consistency|CAP and Consistency]], [[architecture/04-distributed-systems/02-theoretical-limits|Theoretical Limits]].

</details>

### Scaling a database bottleneck
<!-- q: interview id="b5a70cf6" level="intermediate" hot="2" -->

The database has become the bottleneck. How do you scale it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Measure first: which queries? `EXPLAIN` them; most "we need to shard" problems are a missing index.
- Fix indexes and queries, including N+1 query loops.
- Cache to take reads off the database.
- Scale vertically: underrated, because a bigger machine costs less than an engineer's quarter.
- Add read replicas for read-heavy loads (now handling replication lag), and shard last of all.

**Follow-up:** Why is sharding the last resort, and what's the riskiest decision in it?

**Detail worth adding:** It costs you joins across shards, transactions across shards, rebalancing and operational complexity forever. The riskiest decision is the shard key: a poor one creates a hot shard that takes most of the traffic, and changing it later means moving all the data.

**Revise:** [[architecture/02-building-blocks/03-databases-at-scale|Databases at Scale]], [[architecture/04-distributed-systems/13-partitioning|Partitioning]].

</details>

### Designing for failure
<!-- q: interview id="66a2ec54" level="intermediate" hot="2" -->

How do you design a system for failure?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Timeouts on every call: the default is often infinite, which is how one slow dependency eats your whole thread pool.
- Retries with exponential backoff *and* jitter, and only for idempotent operations; without jitter, retries line up into a thundering herd.
- A circuit breaker: after repeated failures, stop calling and fail fast, sparing both the dying service and your own resources.
- Bulkheads: separate resource pools, so one failing dependency can't use up every thread.
- Graceful degradation (stale cache, fewer features) and backpressure (reject work you can't handle instead of queueing forever).

**Follow-up:** What's the actual goal, and how do you know your measures work?

**Detail worth adding:** The goal isn't preventing failure but containing the blast radius, so one broken part doesn't take everything down. You only know it works by testing it: chaos experiments, or at least a game day where you break a dependency on purpose and watch.

**Revise:** [[architecture/03-architectural-patterns/02-resilience-patterns/index|Resilience Patterns]].

</details>

### Payments, where correctness wins
<!-- q: interview id="2614471d" level="advanced" hot="1" -->

Design a system where correctness matters more than availability, such as payments.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Flip the usual defaults and choose consistency: refuse to process rather than risk a double charge.
- Every operation carries an idempotency key.
- Across services, use a saga with explicit compensating steps rather than two-phase commit, which blocks if the coordinator dies and holds locks throughout.
- Keep an append-only ledger as the source of truth: never change a balance in place; derive balances from immutable entries, so every state can be rebuilt and audited.

**Follow-up:** What do people forget to add, even with all that?

**Detail worth adding:** Reconciliation: a separate job that compares your ledger with the payment provider's records and flags differences. Distributed systems drift, through timeouts, webhooks that never arrived and manual fixes, so assume drift and detect it instead of assuming you're correct.

**Revise:** [[backend/16-build-real-systems/02-payment-processing/index|Payment Processing]], [[backend/12-microservices/06-sagas-1/index|Sagas 1]].

</details>

### "Now make it ten times bigger"
<!-- q: interview id="f7cfd5bf" level="intermediate" hot="1" -->

The interviewer says, "Now make it ten times bigger." What do you do?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Don't redesign; find the first thing that breaks.
- Walk the request path and name the limit at each hop: the database's write rate, connection count, a single-instance component, cache memory, fan-out.
- Fix *the* bottleneck instead of scaling everything evenly, which is what people do when they can't tell where the limit is.
- Say what you'd measure to confirm it before spending money.

**Follow-up:** What one question would you ask before answering?

**Detail worth adding:** "Is the traffic steady or bursty?" Ten times the average and ten times the peak need very different answers: steady load wants more capacity, bursts want queues, autoscaling and backpressure. Going back to requirements shows the framework wasn't a ritual you did once at the start.

**Revise:** [[architecture/01-system-design-fundamentals/02-scalability-and-performance/index|Scalability and Performance]], [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]].

</details>
