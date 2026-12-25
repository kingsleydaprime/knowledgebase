---
id: 15948d83-903e-4d99-bc01-7c44c6286233
---

# Runtime and Concurrency Models 4: The Limits Really in Charge

**Whatever a backend's concurrency model, the limit that really decides how much runs at once is usually somewhere else: how many calls it lets out to other services at a time, and how many database connections it has.**

## What "the limits really in charge" means
<!-- bite: 07acfe4c-2846-443b-8e00-6da268d541a9 -->

The last three lessons were about the runtime: threads, the event loop, Node's hidden queues. But Mama Put's requests spend most of their time talking to something else: the database, the payment provider, the SMS service. Two limits sit on that path in every runtime, Node, Java or Go, and they're the ones that bite most often. One is a limit you forgot to set; the other is one you set without noticing.

This lesson measures both, then closes the section with how the concurrency model shapes the frameworks you'll use.

## Before you start
<!-- bite: 94c9e2f3-a5a4-4fb0-81d9-c41ac6b71018 -->

You should have finished [[backend/01-foundations/08-runtime-and-concurrency-models-3/index|Runtime and Concurrency Models 3]].

After this lesson you will be able to:

1. Explain why `Promise.all` over a long list is dangerous, and write a concurrency limit.
2. Explain why the connection pool caps your concurrency, and measure the wait for a connection.
3. Tell from a framework's API which concurrency model it sits on, and what that means for how you scale and tune it.

## Think of it like this
<!-- bite: 8851638f-d395-4adc-b3d1-3976cfea157e -->

Mama Put's kitchen has 10 gas burners. However many waiters, however many orders, only 10 pots cook at once. The eleventh order waits for a burner, and nobody writes down how long it waited, so when a customer asks why their jollof took 40 minutes, the cook says "it only took 15 to cook".

And one day the manager sends the whole month's catering order to the market in one go: 1,000 traders called at once. The market can't cope, and nobody gets anything.

**Where the analogy stops working.** You can count burners by looking. A connection pool's size is a number in a config file, often a library's default nobody chose, and the time spent waiting for one appears on no dashboard unless you measure it.

## Terms used in this lesson
<!-- bite: 7b8d7abe-9634-4cb6-a794-07a594020555 -->

1. **Fan-out**: This is one request or job making many calls to other services, such as sending an SMS to 1,000 customers.
2. **Concurrency limit**: This is a cap on how many calls are in progress at once; the rest wait their turn.
3. **Downstream service**: This is a service your backend calls, such as the payment provider or the SMS gateway.
4. **Connection pool**: This is a fixed set of open database connections that requests borrow and give back, because opening a new connection for every query is slow.
5. **Pool wait**: This is the time a request spends waiting for a free connection before its query can even start.

## An unbounded fan-out
<!-- bite: 59465184-8123-41d7-9937-fd3108f14bfb -->

At 11:30, Mama Put sends "lunch is ready" to 1,000 customers. The easy code is:

```ts
await Promise.all(customers.map((c) => sms.send(c.phone, "Lunch is ready!")));
```

That starts **all 1,000 calls at once**. To the SMS gateway, it looks like an attack: it starts refusing, your retries make it worse, and one batch job has taken down a service every other part of Mama Put depends on. `Promise.all` has no limit.

## A limit on the fan-out
<!-- bite: affab5b2-337c-48bd-9d5a-6e29ab221dd4 -->

A concurrency limit fixes it: a fixed number of workers pull from a queue, so at most that many calls are in progress. It takes longer, on purpose: 100 calls of 20 ms each, 10 at a time, is 10 rounds, so 200 ms. That's the difference between a batch job and a flood.

![1,000 calls to one downstream service: Promise.all has 1,000 in flight at once; mapLimit with 10 has 10 in flight and finishes 100 calls in 200 ms](../../images/bf-fanout.svg)

## The connection pool
<!-- bite: aa2a2667-4138-4468-a3d5-e20bd35ff454 -->

The other limit you already have. A database pool of 10 caps you at **10 queries at once**, however many requests, threads or tasks you have. Mama Put's 100 lunchtime requests each need a connection for a 20 ms query. Work it out before the lab does:

1. The first 10 get a connection at once.
2. The next 10 wait one round, 20 ms; the next 10, two rounds; and so on.
3. The last 10 wait nine rounds: **180 ms**, for a 20 ms query.
4. On average, a request waits $(0 + 20 + 40 + \dots + 180) \div 10 = 90$ ms.

![The wait for a connection for each of 100 requests, with a pool of 10 and a 20 ms query: ten at 0 ms, ten at 20 ms, rising in steps to ten at 180 ms, with the average at 90 ms](../../images/bf-pool-waits.svg)

## The wait nobody sees
<!-- bite: 42b38b83-403c-4d15-ac53-9ebf35fc770e -->

**Prediction.** Mama Put's dashboards show query time (20 ms) and total request time. Where do the other 90 ms appear?

<details><summary>Answer</summary>

Nowhere, unless you measure them. It isn't query time, because the query hasn't started; it's part of the total, labelled as nothing. That's why the lab's `Pool` records `waitsMs`: **time waiting for a connection is a top cause of mysterious latency**, and most pools can report it (`pg-pool`'s `waitingCount`, HikariCP's pending-threads metric). The fix is rarely just a bigger pool, because the database has its own limit on connections. Look for slow queries, transactions held open across network calls, and too many copies of the service each holding a full pool.

</details>

## Step 1: both limits, in code
<!-- bite: 8fba2d21-b03d-4fd7-892a-2105890a68a0 -->

Create `server/limits.ts`:

```ts
// The limits that are really in charge of concurrency, whatever the model: how many calls you let out at once,
// and how many database connections there are. Plus the wait for a connection, measured, because nothing else shows it.

// A downstream service that counts how many calls it has in progress at once.
export function fakeDownstream(ms: number) {
  const state = { inFlight: 0, maxInFlight: 0 };
  return {
    state,
    call: async () => {
      state.inFlight++;
      state.maxInFlight = Math.max(state.maxInFlight, state.inFlight);
      await new Promise((resolve) => setTimeout(resolve, ms));
      state.inFlight--;
    },
  };
}

// Like Promise.all(items.map(fn)), but with at most `limit` calls in progress: a fixed set of workers pulling from a queue.
export async function mapLimit<T, R>(items: T[], limit: number, fn: (item: T) => Promise<R>): Promise<R[]> {
  const results: R[] = new Array(items.length);
  let next = 0;
  const workers = Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (next < items.length) {
      const i = next++; // safe without a lock: nothing else runs between reading and adding on one thread
      results[i] = await fn(items[i]);
    }
  });
  await Promise.all(workers);
  return results;
}

// A connection pool: `size` connections, first come first served, recording how long each caller waited for one.
export class Pool {
  waitsMs: number[] = [];
  #free: number;
  #queue: (() => void)[] = [];

  constructor(size: number) {
    this.#free = size;
  }

  async use<R>(fn: () => Promise<R>): Promise<R> {
    const asked = performance.now();
    if (this.#free > 0) this.#free--;
    else await new Promise<void>((resolve) => this.#queue.push(resolve)); // a connection is handed over directly on release
    this.waitsMs.push(performance.now() - asked);
    try {
      return await fn();
    } finally {
      const nextInLine = this.#queue.shift();
      if (nextInLine) nextInLine();
      else this.#free++;
    }
  }
}
```

`fakeDownstream` counts how many calls it has in progress, so the tests can see the flood. `mapLimit` starts `limit` workers, and each one keeps taking the next item until none are left. The line `const i = next++` is safe without a lock because Node runs it on one thread: nothing else runs between reading `next` and adding one.

`Pool` hands a released connection straight to the next caller in line, and records how long each caller waited.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py runtime-and-concurrency-models-4/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** both tests pass: 1,000 in flight against 10, and pool waits from 0 to about 180 ms with an average of about 90.

## How the model shapes the framework
<!-- bite: dd047624-790f-43bc-8382-22dd97dba900 -->

Now step back over all four lessons. Read a framework's API, and you can usually tell its model:

1. **Every handler returns a promise or a future, nothing blocks**: an event loop or an async runtime. Express, NestJS, Fastify, FastAPI's `async def` routes, axum.
2. **Handlers look step by step, and blocking is fine**: thread per request or green threads. Spring MVC, Django, Rails, Go's `net/http`.
3. **There's a second, "reactive" version**: the framework was built for threads and added an event-loop option later. Spring MVC and Spring WebFlux. Java's virtual threads remove most reasons to pick WebFlux, which is a live debate worth knowing.

## Seeing the frameworks by model
<!-- bite: 55fc710a-90ba-4bc9-b44c-7613cb3c2e79 -->

Here are the same frameworks, grouped by the model they sit on.

![Frameworks grouped by model: Express, NestJS, Fastify, FastAPI async def and axum, where every handler returns a promise or future; Spring MVC, Django, Rails and Go net/http, where handlers block and that's fine; and Spring WebFlux, a reactive version added later](../../images/bf-frameworks.svg)

## How the model decides scaling and tuning
<!-- bite: ce461876-5988-4df4-bdbc-3f8c0f974e6c -->

The model also decides **how you scale**. A Node process uses one core for JavaScript, so you run one process per core, or more copies. Thread and green-thread runtimes use every core in one process, so you grow the machine before you add more.

And **how you tune**. Thread per request: the pool size, from Little's law, plus timeouts. Event loop: find what's blocking, and the number of processes. Green threads: usually nothing, which is the point. And the connection pool, which is everyone's dial.

## What bites, model by model
<!-- bite: 94a35b5d-4513-462a-9403-2d5eeded918f -->

1. **Thread per request:** pool exhaustion when a dependency slows: every thread parked, the service dead, the CPU idle. Fix it with timeouts and bulkheads ([[backend/01-foundations/06-runtime-and-concurrency-models-1/index|part 1]]).
2. **Event loop:** calculation on the hot path ([[backend/01-foundations/07-runtime-and-concurrency-models-2/index|part 2]]); libuv's 4 threads full while the loop looks idle, and long chains of microtasks ([[backend/01-foundations/08-runtime-and-concurrency-models-3/index|part 3]]).
3. **Green threads:** starting tasks without limit, because they're cheap; **pinning**, a task that can't be parked and holds its OS thread (a Java virtual thread inside `synchronized` was pinned until JDK 24); and blocking calls the runtime can't see, such as a native driver.
4. **Every model:** a fan-out with no limit, and a connection pool whose waits nobody measures (this lesson).

## Key insight
<!-- bite: 652823d2-0252-4256-9505-7d11451dc93d -->

A backend framework is mostly **a set of convenient choices made on top of one concurrency model**, and the model is the part that decides how it behaves under load. Learn the three models and frameworks stop being twenty things to memorise: they become three ideas and twenty vocabularies. The model also gives you the first question to ask about any codebase: *"what happens here if something blocks?"* The answer is different in NestJS and in Spring, and that difference is the reason both exist.

## Check your understanding
<!-- bite: 98b17078-7521-45e6-a362-53115ab12ac9 -->

Try each one before you open the answer.

1. <!-- q: exact id="e3ea982f" answer="250" -->
   A job sends 250 calls to a partner's API through `mapLimit` with a limit of 25. Each call takes 25 ms. About how many milliseconds does the job take?

   <details><summary>Answer</summary>

   250 ÷ 25 = 10 rounds of 25 ms: 250 ms.

   </details>

2. <!-- q: exact id="e1e60576" answer="100" -->
   A database pool has 5 connections. 25 requests arrive at once, each holding a connection for a 25 ms query. How many milliseconds does the last request wait for a connection?

   <details><summary>Answer</summary>

   25 ÷ 5 = 5 rounds. The last five wait four rounds: 4 × 25 = 100 ms.

   </details>

3. <!-- q: mcq id="e8c8d826" -->
   A framework's handlers all look like `public Order get(Long id) { return repo.find(id); }`, with no `async`, and the docs say blocking calls are fine. Which models could it sit on?

   - [x] thread per request
   - [ ] a single event loop
   - [x] green threads
   - [ ] none: every framework must be async

   <details><summary>Answer</summary>

   Ordinary blocking handlers mean either a thread for each request or green threads that park when they wait. An event loop would need every wait to be `async`.

   </details>

4. <!-- q: gap id="cf97c1a6" answers="pool wait|wait|waiting;connection" -->
   A request's total time is 140 ms, its query is 20 ms, and the code around it is 5 ms. The missing time is most likely the ___ for a database ___.

   <details><summary>Answer</summary>

   The pool wait (waiting) for a database connection.

   </details>

5. <!-- q: open id="1633a22e" -->
   A nightly job does `await Promise.all(orders.map(sendReceipt))` over 30,000 orders, and every night the email provider starts refusing requests a minute in. Explain why, and what you'd change.

   <details><summary>Answer</summary>

   `Promise.all` starts all 30,000 calls at once, so the provider sees 30,000 requests in flight from one sender and starts refusing them (rate limits or overload), and retries make it worse. Put a concurrency limit on it, such as `mapLimit(orders, 20, sendReceipt)`, chosen from the provider's documented rate, and handle refusals by waiting and trying again later rather than at once. For a job this size, a queue with workers is better still ([[backend/10-messaging-and-async/index|10. Messaging and Async]]).

   </details>

## Your turn
<!-- bite: df729ca6-a506-449b-a30c-7506762e8017 -->

On your own, without the lab: add a `timeoutMs` option to `Pool.use`, so a caller that waits longer than that for a connection gets an error instead of waiting forever. Then run 100 requests through a pool of 10 with a 100 ms timeout and 20 ms queries, and predict how many get an error before you run it.

<details><summary>What you should see</summary>

Waits are 0, 20, 40, … 180 ms in rounds of ten. Those waiting more than 100 ms, the rounds at 120, 140, 160 and 180 ms, time out: about 40 requests. (The round at exactly 100 ms is a race; your result may say 40 or 50.) Remove a timed-out caller from the queue, or it'll be handed a connection nobody uses and the pool leaks. This is HikariCP's `connectionTimeout`: failing fast, so a request isn't held for nothing, exactly like the timeouts from [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|part 1]].

</details>

**Done when** your pool refuses about 40 of 100 and the pool still has 10 free connections at the end.

## Before moving on
<!-- bite: 9ef0783b-e0b0-4cc7-bbf1-c90aadedb2f6 -->

You can limit a fan-out, measure the wait for a connection, and tell a framework's concurrency model from its API, along with how to scale and tune it.

**Recap of all four parts.** There are three concurrency models. Thread per request is simple, and a slow dependency exhausts it while its CPU idles, because each waiting request holds a thread (Little's law); timeouts and bulkheads fix it. An event loop serves huge numbers of waiting requests on one thread, and any calculation stalls every request on it: the signature is a p99 jump with a flat median, the detector is event-loop delay, and the fixes are worker threads, chunks and async functions. Node also hides a 4-thread pool for files, DNS and password hashing, and runs every microtask before any timer. Green threads let you write blocking code that runs like an event loop. Whatever the model, the real limit is often one you didn't choose consciously: a fan-out without a limit, or a connection pool whose waits nobody measures.

That's the end of Foundations. You know what a backend is for, how a request travels through it, and how many can travel at once. [[backend/02-networking-and-protocols/index|02. Networking and Protocols]] goes underneath: how the bytes of a request actually cross the network.

## Related
<!-- bite: 56cda74d-90e2-46ac-b9db-75966100b96c -->

- [[backend/frameworks/index|Frameworks]]: each framework's model, named.
- [[backend/05-database-internals/index|05. Database Internals]]: what the database does with the connections you give it.
- [[architecture/03-architectural-patterns/02-resilience-patterns/index|Resilience patterns]]: timeouts, bulkheads and retries in depth.
- [[backend/interview/01-production-debugging|p99 debugging]]: interview questions on all of this.

## About this lesson
<!-- bite: bd79334f-7ea4-4eaa-bc03-e0b9ee9b3d72 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". Its code is the earlier lab's, which was run.
- **Level:** intermediate. Backend section 01, part 4 of 4 on runtime and concurrency models, and the last lesson in the section.
- **Checked (once run):** the lab asserts that `Promise.all` over 1,000 calls has 1,000 in flight and `mapLimit` with 10 has 10, taking at least 190 ms for 100; and that a pool of 10 lets at most 10 queries run, gives the first ten a connection at once, makes the last wait at least 170 ms, and averages at least 80 ms. The pool-wait picture's 0 to 180 ms and average of 90 are asserted by `scripts/diagrams/backend_foundations.py`.
- **History:** split on 2026-12-01 from sections 8 to 10 of the August 2026 lesson "Runtime and Concurrency Models".
