---
id: ebc93ff6-603a-47d5-9fc8-25298f35fbac
---

# Runtime and Concurrency Models 1: Three Ways to Serve Many

**A concurrency model is the way a backend's runtime handles many requests at the same time: a thread for each request, one event loop for all of them, or many cheap green threads on a few real ones.**

## What a concurrency model is
<!-- bite: cc506515-e20d-48b5-b833-4fcf15daafcf -->

When a thousand people open Mama Put at lunchtime, the server has a thousand requests at once, and most of them spend most of their time *waiting*: for the database, for the payment provider. The question is what the server does with a request while it waits. There are three answers, and which one your framework uses explains most of how it behaves when it gets busy, and how it fails.

This lesson explains the three, and works out with simple arithmetic why one of them dies when the database slows down. The next three lessons measure the one you'll run most, Node's event loop.

## Before you start
<!-- bite: 90afa33f-5512-4cc9-95d1-6bc6ab6b3b0d -->

You should have finished [[backend/01-foundations/05-the-request-lifecycle-3/index|The Request Lifecycle 3]], and know the difference between a process and a thread → [[os/02-processes-and-threads|processes and threads]].

After this lesson you will be able to:

1. Name the three concurrency models, a runtime that uses each, and what happens in each when a request waits or computes.
2. Use Little's law to work out how many threads a thread-per-request server needs.
3. Explain why such a server stops answering when its database slows down, while its CPU is nearly idle, and why timeouts fix it better than more threads.

## Think of it like this
<!-- bite: 5eeefd30-7954-4c44-a571-7f2fc6e33181 -->

A restaurant, many tables, and the question of how many waiters.

1. **Thread per request:** one waiter per table. Simple: each waiter follows their table from start to finish. But waiters are expensive, and most of the time they're standing at the hatch, waiting for the kitchen.
2. **Event loop:** one waiter, always moving. Take an order, hand it to the kitchen, go straight to the next table, come back when the food is ready. Wonderfully efficient, **until one customer asks the waiter to sit down and do their taxes**, and every other table waits.
3. **Green threads:** it *looks* like one waiter per table, so it's easy to organise, but the restaurant secretly has a few real waiters and swaps them between tables whenever one would be standing idle.

**Where the analogy stops working.** "Waiting at the hatch" is too gentle for the first model's real failure. When the kitchen slows down, every waiter ends up standing at the hatch, there are no waiters left, and new customers aren't seated at all, while the dining room looks calm. That's the second half of this lesson.

## Why this exists
<!-- bite: c6681b2f-44c7-4de4-8f65-839b4e48ea7f -->

Two of Mama Put's services fail on the same day, in opposite ways.

The Node API's average speed is fine and its CPU looks low, yet several times an hour its slowest requests jump from 20 ms to 400 ms. Someone added a sales report that builds a large JSON response in one go.

The Java payments service, running with 200 threads, stops answering completely when the database slows down, with its CPU at 3%.

Neither has a bug in its business logic. Each is its concurrency model doing exactly what it does. The Java one is this lesson; the Node one is the next.

## Terms used in this lesson
<!-- bite: c0f801e4-ff48-4eca-bda2-d9b21f606970 -->

1. **Concurrency**: This is dealing with many tasks in overlapping time, switching between them. They need not run at the same instant.
2. **Parallelism**: This is running tasks at literally the same instant, on different CPU cores.
3. **OS thread**: This is a thread the operating system schedules onto CPU cores. Each has its own stack, reserved up front, and switching between threads goes through the kernel.
4. **Blocking call**: This is a call that doesn't return until its work is done, such as a database query in Java's classic drivers, so the thread that made it can do nothing else meanwhile.
5. **Event loop**: This is a single thread that keeps taking the next ready piece of work and running it to the end, asking the operating system in between which connections have data.
## Terms used in this lesson: green threads and colouring
<!-- bite: a32631e5-ed66-4315-98a6-dcced3f2704c -->

6. **Green thread**: This is a lightweight thread managed by the language's runtime, not the operating system. The runtime runs many of them on a few OS threads and parks one whenever it waits. Go's goroutines and Java's virtual threads are green threads.
7. **Function colouring**: This is the split, in `async`/`await` languages, between async functions and ordinary ones: an async function can only be awaited from another async function, so the whole chain of callers must be async.

## The three models
<!-- bite: 84005d65-b90e-4365-9f00-a890927616ff -->

Picture three requests to Mama Put, each doing a little work, waiting 80 ms for the database, then doing a little more.

![Three requests that each wait 80 ms on the database: with a thread per request, three threads each hold on through the wait; with an event loop, one thread runs the short pieces of all three and is free during the wait; with green threads, tasks run on two OS threads and are parked by the runtime while they wait](../../images/bf-three-models.svg)

**Thread per request.** Each request gets an OS thread for its whole life. Blocking is easy for the programmer: `db.query()` just waits, and the operating system runs another thread meanwhile. The cost is per *waiting* request: 10,000 connections need 10,000 threads, each with a stack reserved (often 1 MB of address space) and the kernel switching between them. That ceiling has a name, the **C10K problem**: ten thousand connections on one machine. → [[networking/09-sockets-and-the-network-api|sockets]]

## The event loop
<!-- bite: 33dd10a8-62b6-4706-8202-e97632f95507 -->

**Event loop.** One thread, and an operating system call (`epoll` on Linux) that says which connections have data. A waiting request costs almost nothing: a few bytes for the code to resume later. So one core handles tens of thousands of connections. The catch: **any work that doesn't wait, blocks everything.** It doesn't make one request slow; it makes every request that arrives during it slow. Node, nginx, Redis and Python's asyncio work this way.

## Green threads, and their async cousins
<!-- bite: a89aa68e-e52d-4c9c-9a79-b1785ea0ac1a -->

The third model gets the event loop's efficiency without asking you to write `async` code.

**Green threads.** The runtime runs many lightweight tasks on a few OS threads, parking a task when it waits and resuming it when the data arrives. **You write ordinary blocking code, and get event-loop efficiency.** Go has always worked this way; Java 21's virtual threads brought it to the JVM. The insight: how the code *reads* (one step after another) and how it *runs* (many tasks on a few threads) never had to match.

**The `async`/`await` cousins.** Rust's tokio, C#'s tasks and Python's asyncio get the same efficiency with explicit `await` points instead of invisible parking. Tokio and .NET spread tasks over all cores; asyncio, like Node, uses one thread. The price of `await` is **function colouring**: libraries split in two (a sync and an async client for the same database). Go and virtual threads avoid it, because to the programmer everything is ordinary code.

## The three models side by side
<!-- bite: c59ab57c-395c-4cf7-b7cb-4516868cee95 -->

Now that each one makes sense, here they are together, for remembering:

| | Thread per request | Event loop | Green threads |
|---|---|---|---|
| A request waits | fine: the OS runs another thread | fine: the loop serves others | fine: the runtime parks it |
| A request computes for 300 ms | fine, up to the number of cores | **every request on the loop waits** | fine, up to the number of cores |
| Cost per waiting request | a whole thread | a few bytes | a few kilobytes |
| How the code reads | step by step | `async`/`await` | step by step |
| Examples | classic Spring MVC, Django, Rails, PHP | Node.js, nginx, Python asyncio | Go, Java 21+ virtual threads, Erlang |

The thread-per-request column looks fine in both of the first two rows. Its weakness is the third row, and it shows up when waits get long. Let's put numbers on it.

## Little's law
<!-- bite: 087c094e-6ad5-4eef-9cdd-23defe48e19b -->

How many threads does a thread-per-request server need? Think about a queue at the bank: if 10 people arrive a minute and each spends 3 minutes inside, then on average 30 people are inside. That's **Little's law**: the average number of things in progress equals the rate they arrive at times the time each one takes.

$$L = \lambda \times W$$

Here $L$ is the number of requests in progress, $\lambda$ (lambda) is the arrival rate in requests per second, and $W$ is the time each one takes in seconds. In a thread-per-request server, every request in progress holds a thread, so $L$ is also the number of busy threads.

## Little's law on the payments service
<!-- bite: 1419f804-6375-4a01-9e83-d6e5e3f47be3 -->

The Java payments service gets 150 requests a second and has 200 threads.

1. **A normal day:** each request takes 100 ms. $L = 150 \times 0.1 = 15$ threads busy. Plenty spare.
2. **The database slows down:** each request now takes 2 s. $L = 150 \times 2 = 300$ threads needed. There are 200.
3. **With a 500 ms timeout:** no request can hold a thread for more than 0.5 s. $L = 150 \times 0.5 = 75$. Fine; the slow calls fail fast instead.

## Seeing Little's law
<!-- bite: c1b6272c-e714-44bd-b4f5-4dd28a93aeb8 -->

Here are the three cases as bars, against the pool of 200.

![Threads busy at 150 requests a second: 15 on a normal day at 100 ms, 300 when the database takes 2 s, which is past the pool of 200, and 75 with a 500 ms timeout](../../images/bf-littles-law.svg)

Nothing about the *work* changed in case 2. The CPU has even less to do, since every thread is parked waiting. But 300 threads are needed and 200 exist. What happens to the other requests?

## The line for a thread
<!-- bite: d7398cd4-a6f3-4767-ae81-b360cc01e0bc -->

When all 200 threads are busy, new requests queue for one. 200 threads that each take 2 s finish $200 \div 2 = 100$ requests a second. But 150 arrive each second. So the line grows by $150 - 100 = 50$ requests **every second**. After 10 seconds, 500 are waiting; after a minute, 3,000, and each one waits longer than the last. The service is effectively dead, with its CPU at 3%.

![The number of requests waiting for a thread, second by second, with the database at 2 s: 50 after one second, 100 after two, rising by 50 each second to 500 after ten seconds](../../images/bf-queue-growth.svg)

**Prediction.** The team's first idea is to raise the pool from 200 to 400 threads. Does that fix it?

<details><summary>Answer</summary>

Only while the database stays at exactly 2 s, and it makes the database's problem worse. 400 threads finish 200 a second, so the line stops growing. But now up to 300 queries run at once against a database that's already struggling, which slows it further. At 3 s, 400 threads finish only 133 a second, the line grows by about 17 a second again, and 450 queries want to run at once. **The fix is timeouts and bulkheads, not a bigger pool.** A timeout caps how long a request can hold a thread. A bulkhead, a separate small pool just for calls to that database, stops one slow dependency from taking every thread, so the rest of the service keeps working. → [[architecture/03-architectural-patterns/02-resilience-patterns/index|resilience patterns]]

</details>

## Step 1: the arithmetic, in code
<!-- bite: 329bd580-465c-4dc5-90af-a3712406746f -->

Create `server/models.ts`:

```ts
// How many threads a thread-per-request server needs, and what happens when it hasn't got them. Each request in
// progress holds one thread, so Little's law gives the count, and the pool size caps how fast requests can finish.

// Little's law: the average number of requests in progress = arrival rate × time each one takes.
export function inProgress(arrivalsPerSecond: number, secondsEach: number): number {
  return arrivalsPerSecond * secondsEach;
}

// The most requests a pool can finish per second: every thread busy, each request taking secondsEach.
export function throughput(threads: number, secondsEach: number): number {
  return threads / secondsEach;
}

// How many more requests are waiting for a thread after each second. Zero while the pool keeps up.
export function queueGrowthPerSecond(arrivalsPerSecond: number, threads: number, secondsEach: number): number {
  return Math.max(0, arrivalsPerSecond - throughput(threads, secondsEach));
}

// A second at a time: who is served, and how long the line for a thread has grown.
export function simulate(arrivalsPerSecond: number, threads: number, secondsEach: number, seconds: number) {
  const rows: { second: number; waiting: number }[] = [];
  let waiting = 0;
  for (let s = 1; s <= seconds; s++) {
    waiting += queueGrowthPerSecond(arrivalsPerSecond, threads, secondsEach);
    rows.push({ second: s, waiting });
  }
  return rows;
}
```

`simulate` adds up the growth one second at a time, the way the picture does.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py runtime-and-concurrency-models-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all four tests pass, including the line at 500 after 10 seconds.

## Check your understanding
<!-- bite: 3c8e38c3-2a85-43ee-a7eb-120355fdfdaf -->

Try each one before you open the answer.

1. <!-- q: exact id="21825e38" answer="240" -->
   A thread-per-request server gets 80 requests a second, and each takes 3 seconds because a partner's API is slow. By Little's law, how many threads are busy?

   <details><summary>Answer</summary>

   $L = 80 \times 3 = 240$.

   </details>

2. <!-- q: exact id="dcc7f524" answer="30" -->
   A server has 100 threads, and each request takes 2 seconds. 80 requests arrive every second. By how many requests does the line for a thread grow each second?

   <details><summary>Answer</summary>

   100 threads at 2 s each finish $100 \div 2 = 50$ a second. $80 - 50 = 30$ more wait every second.

   </details>

3. <!-- q: mcq id="65b978f8" -->
   Which model lets a programmer write ordinary blocking code, step by step, while thousands of requests share a few OS threads?

   - [ ] thread per request
   - [ ] event loop
   - [x] green threads
   - [ ] none of them

   <details><summary>Answer</summary>

   Green threads, such as goroutines and Java's virtual threads: the runtime parks a task when it waits.

   </details>

4. <!-- q: mcq id="632515c5" -->
   In which model does one request doing 300 ms of calculation (not waiting) make every other request on the same process wait?

   - [ ] thread per request
   - [x] event loop
   - [ ] green threads
   - [ ] all three

   <details><summary>Answer</summary>

   The event loop has one thread for all requests, so calculation on it stops everything. The other two run other requests on other threads or cores.

   </details>

5. <!-- q: open id="e44e33af" -->
   A Java service with a 200-thread pool stops answering whenever a partner's API slows down, though its CPU stays under 5%. A teammate wants 1,000 threads. Explain what's happening and what you'd do instead.

   <details><summary>Answer</summary>

   Each request holds a thread while it waits on the partner. By Little's law, when the partner's response time grows, the busy threads grow with it until the pool is full; then new requests queue and nothing is served, while the threads that exist are parked doing nothing, so the CPU is idle. 1,000 threads only buys time until the partner gets a little slower, and sends more calls at once to a partner that's already struggling. Instead: a timeout on calls to the partner (so no request holds a thread for long), and a bulkhead (a small separate pool for those calls) so the rest of the service keeps its threads.

   </details>

6. <!-- q: gap id="f9e83893" answers="async;colouring|coloring" -->
   In languages with `async`/`await`, an ___ function can only be awaited from another one, which splits libraries in two. This is called function ___.

   <details><summary>Answer</summary>

   Async; colouring.

   </details>

## Your turn
<!-- bite: 5b72e935-7751-48c2-9752-13895c9e3f3f -->

On your own, without the lab: Mama Put's payments service gets 150 requests a second. 10% of them call a slow fraud-check service; the rest take 100 ms. On a bad day the fraud check takes 4 s. Work out the busy threads with one shared pool of 200, then design a bulkhead: how big should the fraud-check pool be, with a 1 s timeout, so that the other 90% never wait?

<details><summary>What you should see</summary>

Shared pool: fraud checks are 15 a second at 4 s, so 60 threads; the rest are 135 a second at 0.1 s, so 13.5. 73.5 in all, under 200, so it survives at 4 s, but at 13 s the fraud checks alone want 195. With a bulkhead of, say, 20 threads and a 1 s timeout, fraud checks need $15 \times 1 = 15$ threads at worst, and can never take more than 20, so the other 180 threads stay free for the 13.5 the rest need. Name the trade: some fraud checks fail at the timeout, so decide what the payment does then (hold it for review, not wave it through).

</details>

**Done when** your bulkhead keeps the ordinary requests' threads at 13.5 however slow the fraud check gets.

## Before moving on
<!-- bite: e07472ea-e706-4ef8-aa22-5518a879a52a -->

You can name the three models with examples, use Little's law, and explain why a slow dependency kills a thread-per-request server and why timeouts and bulkheads beat a bigger pool.

That was the Java service's bad day. The Node API's bad day was the opposite: plenty of capacity for waiting, and one report that *computed*. [[backend/01-foundations/07-runtime-and-concurrency-models-2/index|Runtime and Concurrency Models 2]] blocks Node's event loop on purpose and measures what it does to everyone else.

## Related
<!-- bite: 9c860120-55b2-433f-9850-0a5bee96a844 -->

- [[os/09-io-models|I/O models]] and [[networking/09-sockets-and-the-network-api|sockets]]: `select`, `epoll` and `io_uring` from the operating system's side.
- [[os/06-concurrency-primitives|Locks, races and deadlock]]: what goes wrong when threads share memory.
- [[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|Virtual threads (Java)]] · [[languages/02-go/06-goroutines-and-channels|goroutines]] · [[languages/03-rust/14-async-and-tokio|tokio]] · [[languages/06-python/17-asyncio-in-depth|asyncio]]
- [[architecture/01-system-design-fundamentals/02-scalability-and-performance/index|Scalability and performance]]: Little's law in system design.

## About this lesson
<!-- bite: 1183afaf-8aa7-4a92-a836-7968ac5d4718 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 01, part 1 of 4 on runtime and concurrency models.
- **Checked (once run):** the lab asserts Little's law at 15, 300 and 75 threads; a pool of 200 at 2 s finishing 100 a second, so the line grows by 50 a second and reaches 500 after 10 seconds; and a pool of 400 keeping up at 2 s but falling behind by about 17 a second at 3 s. The pictures' numbers are asserted by `scripts/diagrams/backend_foundations.py`.
- **Correction:** the August 2026 lesson said the line grows by 100 a second; it's 50 (200 threads at 2 s finish 100 a second, and 150 arrive).
- **History:** split on 2026-12-01 from the August 2026 lesson "Runtime and Concurrency Models" (about 6,700 words), which kept its id here.
