---
id: 42fabd43-b15f-4dbc-8179-b1cb51821b2f
---

# Runtime and Concurrency Models 3: Node's Hidden Queues

**Node has two queues most people never see: a pool of 4 threads where file, DNS and password-hashing work waits its turn, and a queue of promise callbacks that the event loop empties completely before it does anything else.**

## What the hidden queues are
<!-- bite: 400ecbdf-b72d-44f6-ad53-1b943f2fefd6 -->

In [[backend/01-foundations/07-runtime-and-concurrency-models-2/index|Runtime and Concurrency Models 2]] we found a blocked loop with event-loop delay. But a Node service can be slow while the loop is free and the delay metric says all is well. And `await` can look like it gives the loop a turn when it doesn't. Both come from queues inside Node itself. This lesson measures each one.

## Before you start
<!-- bite: b252b205-13a2-4c7d-be1e-f03722e39d9c -->

You should have finished [[backend/01-foundations/07-runtime-and-concurrency-models-2/index|Runtime and Concurrency Models 2]]: you can block the loop on purpose and measure event-loop delay.

After this lesson you will be able to:

1. Name the work that runs on libuv's thread pool, and predict what happens when more than 4 jobs arrive at once.
2. Explain why file reads can be slow while event-loop delay is near zero.
3. Explain why a long chain of `await`s can starve timers and other requests, and how to give the loop a real turn.

## Think of it like this
<!-- bite: a3f37403-de0d-472c-930d-774ec8703b3f -->

The one waiter from before isn't quite alone. Behind the kitchen door there are **4 helpers** for jobs he can't do while walking around, like grinding pepper or counting the till. He hands a job through the door and carries on. Lovely, until twenty tables want pepper at once: only 4 jobs happen at a time, and everyone else's pepper waits, even though the waiter himself looks relaxed.

And the waiter has a habit: whenever he finishes a task, he first does every small "quick, while you're at it" job on his notepad before looking up. If each quick job adds another quick job, he never looks up.

**Where the analogy stops working.** You could see 4 tired helpers. Node shows you neither queue: the pool's wait isn't on any dashboard, and the notepad of quick jobs is invisible unless you know it's there.

## Terms used in this lesson
<!-- bite: 0c8dd937-4e6a-4a8e-8d93-70eac118c32f -->

1. **libuv**: This is the C library under Node that runs the event loop, and also a small pool of threads for work the operating system can't do without blocking.
2. **Thread pool**: This is a fixed set of threads that take jobs from a queue. libuv's has 4 threads unless `UV_THREADPOOL_SIZE` says otherwise.
3. **Microtask**: In JavaScript, this is a callback queued by a promise that has settled, including the code after an `await`. The loop runs every queued microtask before it moves on to timers or I/O.
4. **`setImmediate`**: This is a Node function that runs a callback in a later phase of the loop, after I/O, so it gives other work a turn first.

## The hidden thread pool
<!-- bite: 6ef85b82-79b7-40c3-b29c-584107065c49 -->

Node isn't quite single-threaded. Some work can't be done asynchronously by the operating system, so libuv runs it on a **pool of 4 threads**:

1. File system calls (`fs.readFile` and friends).
2. `dns.lookup`, which is what `http.get("pay.example")` uses to find the address.
3. `crypto.pbkdf2`, `crypto.scrypt` and `crypto.randomBytes`, the password-hashing functions.
4. `zlib`, compression.

The loop hands the job over and stays free. But only 4 jobs run at a time, and the rest queue.

## Step 1: four hashes, one thread
<!-- bite: a912ba54-e73a-4ccd-b465-a8ab98d783fc -->

Create `server/queues.ts`:

```ts
// Two queues inside Node that most people never see: libuv's thread pool, where file, DNS and crypto work waits for
// one of 4 threads, and the microtask queue, which the loop empties completely before it runs any timer or I/O.
import { pbkdf2 } from "node:crypto";

// Starts `tasks` pbkdf2 hashes at once and returns when each finished, in ms from the start. pbkdf2 runs on libuv's
// thread pool, which has 4 threads unless UV_THREADPOOL_SIZE says otherwise, set before the pool is first used.
export async function hashCompletionTimes(tasks: number, iterations = 100_000): Promise<number[]> {
  const start = performance.now();
  const done = Array.from({ length: tasks }, (_, i) => new Promise<number>((resolve, reject) => {
    pbkdf2(`password ${i}`, "salt", iterations, 32, "sha256", (err) => (err ? reject(err) : resolve(performance.now() - start)));
  }));
  return (await Promise.all(done)).sort((a, b) => a - b);
}

// Runs `steps` steps, each followed by an await, with a 0 ms timer set before the first. Returns how many steps had
// run when the timer fired. `await null` resumes as a microtask, and the loop runs every queued microtask before any
// timer, so the timer waits for all of them; yielding with setImmediate every `yieldEvery` steps lets it in.
export async function stepsBeforeTimer(steps: number, yieldEvery?: number): Promise<number> {
  let done = 0;
  let firedAt = -1;
  const fired = new Promise<void>((resolve) => setTimeout(() => {
    firedAt = done;
    resolve();
  }, 0));
  for (let i = 0; i < steps; i++) {
    done++;
    if (yieldEvery && done % yieldEvery === 0) await new Promise((resolve) => setImmediate(resolve));
    else await null;
  }
  await fired;
  return firedAt;
}

// `node queues.ts hashes 4` prints the completion times, with whatever UV_THREADPOOL_SIZE it was started with.
if (process.argv[2] === "hashes") {
  console.log(JSON.stringify(await hashCompletionTimes(Number(process.argv[3]))));
}
```

## Step 1: predict the finishing times
<!-- bite: b414bd58-c0a4-44e7-826a-a03a76df88fc -->

`hashCompletionTimes(4)` starts four password hashes at once and notes when each one finishes. The test runs it in a child process twice: once with `UV_THREADPOOL_SIZE=1`, once with the default 4. Predict the two sets of finishing times, if one hash takes about 75 ms.

<details><summary>What you should see</summary>

The earlier, verified lab measured, in one run: with 1 thread, **75, 151, 236, 345 ms**, a queue, each hash waiting for the one before. With 4 threads, **72, 74, 74, 124 ms**, roughly together. The test checks that the last finish is at least 2.5 times the first with one thread, and more spread out than with four.

</details>

![Four pbkdf2 hashes started at once: with UV_THREADPOOL_SIZE=1 they finish one after another at 75, 151, 236 and 345 ms; with the default 4 threads they finish at 72, 74, 74 and 124 ms](../../images/bf-libuv-pool.svg)

**Done when** the thread-pool test passes.

## The trap in the pool
<!-- bite: 474c7861-6895-4ac0-86d8-9cf79c058079 -->

Here's how it bites Mama Put. The login route hashes passwords with `pbkdf2`. At lunchtime, 50 people log in at once. All 4 pool threads are busy hashing, and every `fs.readFile` and every outgoing request's DNS lookup waits behind the passwords. The menu page, which reads a file, gets slow. The payment call, which looks up `pay.example`, gets slow.

And the event loop? Free. Event-loop delay is near zero, CPU is moderate. Everything looks fine except that things touching the pool are slow.

You can raise the pool with `UV_THREADPOOL_SIZE` (set it before the pool is first used; the maximum is 1024). But more threads than cores doesn't make calculation faster. On a 4-core laptop, eight hashes took 210 to 250 ms with 4 threads and 185 to 215 ms with 8, over four runs: a little faster, nowhere near twice. The better fixes are to keep password hashing on its own service or a worker, and to cache DNS lookups.

## The loop takes turns, but promises jump the queue
<!-- bite: 2fb4652e-3362-4403-8ece-664b887e1fd1 -->

The second queue is inside the loop itself. Remember how the loop goes round: timers, then I/O callbacks, then `setImmediate` callbacks, and round again. What we didn't say in [[backend/01-foundations/07-runtime-and-concurrency-models-2/index|part 2]]: **after every single callback, the loop runs every queued microtask**, and a microtask can queue another one.

![One turn of Node's event loop: timers that are due, then I/O callbacks for ready sockets, then setImmediate callbacks, then round again; after every callback, all queued microtasks run, which includes promise continuations and code after await](../../images/bf-loop-phases.svg)

## A loop that never gives the loop back
<!-- bite: fe0e775d-0bbc-469e-b82f-ad671bc15654 -->

The code after an `await` is a microtask. So a loop that awaits already-settled promises never gives the loop back:

```ts
for (let i = 0; i < steps; i++) {
  done++;
  await null; // resumes as a microtask: no timer, no I/O, until the loop ends
}
```

## Step 2: starve a timer
<!-- bite: af84309e-47e6-4c7f-bd89-6486c8f513b3 -->

`stepsBeforeTimer(1_000_000)` sets a 0 ms timer, then runs a million steps, each followed by `await null`, and returns how many steps had run when the timer fired. Predict it. Then predict `stepsBeforeTimer(1_000_000, 1_000)`, which yields with `setImmediate` every 1,000 steps instead.

<details><summary>What you should see</summary>

All **1,000,000**. The timer can't fire until the microtask queue is empty, which is when the loop has finished. With a `setImmediate` every 1,000 steps, the loop goes round its phases each time, and the timer fires within the first few thousand steps (the test checks under 100,000).

</details>

## Seeing the starved timer
<!-- bite: 76a705e0-3167-4988-a95a-cf694090e8c0 -->

Here are the two runs side by side.

![A 0 ms timer, then a million steps that each await: with await null every step, each step resumes as a microtask, the queue never empties, and the timer fires after 1,000,000 steps; with setImmediate every 1,000 steps, the loop goes round and the timer fires within the first 100,000](../../images/bf-microtasks.svg)

## Giving the loop a real turn
<!-- bite: 9368daea-c603-4717-aed7-696bdece9721 -->

So `await` alone doesn't make a loop "async" in the way that matters on a server: it doesn't let other requests in. To give the loop a real turn, yield with `setImmediate`.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py runtime-and-concurrency-models-3/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node, and starts child processes. `node queues.ts hashes 8` with different `UV_THREADPOOL_SIZE` values shows the pool's numbers on your own machine.

**Done when** both tests pass.

## Check your understanding
<!-- bite: 3e1b5f87-2abc-405b-98e4-6e11efc51a4f -->

Try each one before you open the answer.

1. <!-- q: mcq id="a6bde649" -->
   A Node service's file reads are slow, yet event-loop delay is near zero and CPU is moderate. The login route was just switched to `crypto.scrypt`. What do you suspect?

   - [ ] the event loop is blocked
   - [x] libuv's thread pool is full of password hashes, and file reads wait behind them
   - [ ] the disk is failing
   - [ ] too many microtasks

   <details><summary>Answer</summary>

   `scrypt` and file reads share libuv's 4 threads. The loop is free, so event-loop delay can't see it.

   </details>

2. <!-- q: exact id="41b62fd8" answer="320" -->
   libuv's pool has 2 threads. Eight `pbkdf2` hashes start at the same moment, and each takes 80 ms on its own thread. When does the last one finish, in ms?

   <details><summary>Answer</summary>

   Two at a time: 4 rounds of 80 ms, so 320 ms.

   </details>

3. <!-- q: mcq id="56ddc3bb" -->
   Which of these runs on libuv's thread pool?

   - [x] `fs.readFile`
   - [x] `dns.lookup`
   - [ ] a `for` loop adding numbers
   - [x] `zlib.gzip`

   <details><summary>Answer</summary>

   File system calls, `dns.lookup` and `zlib` all use the pool. A `for` loop runs on the event loop's own thread.

   </details>

4. <!-- q: gap id="a0655163" answers="microtasks|microtask;setImmediate" -->
   After every callback, the loop runs every queued ___, so a chain of `await null` starves timers. Yielding with ___ lets the loop go round its phases.

   <details><summary>Answer</summary>

   Microtasks; `setImmediate`.

   </details>

5. <!-- q: open id="e6cc32c0" -->
   A teammate says: "This loop over 2 million orders can't block the event loop, because it has an `await` in it." The `await` is on a function that returns an already-settled promise. Explain why they're wrong, and fix it.

   <details><summary>Answer</summary>

   The code after an `await` of a settled promise runs as a microtask, and the loop runs every queued microtask before any timer or I/O callback. So the whole loop runs as one unbroken stretch of microtasks, and no other request is served until it ends. The fix is to yield properly every so often, for example `await new Promise((r) => setImmediate(r))` every 1,000 orders, or move the work to a worker thread.

   </details>

## Your turn
<!-- bite: df2892b3-837c-4f5d-b550-cccfd62a6125 -->

On your own, without the lab: Mama Put's login route does `await scrypt(password, salt, 64)`. At 09:00, 40 logins arrive in one second, each hash taking 60 ms on a pool thread. Work out how long the last login waits with the default pool. Then work out how long a menu page's `fs.readFile`, arriving at the same moment, waits behind them. Suggest two fixes, and say what each costs.

<details><summary>What you should see</summary>

4 threads, 60 ms each: 40 hashes take 10 rounds, so the last finishes at 600 ms. A file read arriving at the same moment queues behind the hashes already waiting: up to about 600 ms for a read that normally takes 1 ms. Fixes: raise `UV_THREADPOOL_SIZE` to the number of cores (cheap, helps only up to the core count, and hashing still competes with files); move password hashing to its own service or worker threads, or limit how many hashes run at once with a small queue of their own (more moving parts, but files and DNS stay fast). Lowering the hash's cost is *not* a fix: that weakens the passwords.

</details>

**Done when** you have the two numbers and two fixes with their costs.

## Before moving on
<!-- bite: 4467fc4e-825a-40a4-b993-eec221578448 -->

You can name what runs on libuv's pool and what a full pool looks like, and explain why `await` alone doesn't give the loop a turn.

We've now seen limits inside Node. But the limits that bite most often are outside the runtime altogether, and they exist whatever model you use: how many calls you let out at once, and how many database connections there are. [[backend/01-foundations/09-runtime-and-concurrency-models-4/index|Runtime and Concurrency Models 4]] measures both, and ends with how all of this shapes the frameworks themselves.

## Related
<!-- bite: 7270d420-f3d5-4dff-9153-959d047ef9c5 -->

- [[backend/07-auth/01-authentication-1/index|Authentication 1]]: why password hashes must be slow, and what that costs a server.
- [[backend/interview/02-node-runtime-and-api|Node runtime interview]]: the event loop's phases and microtasks.
- [[os/10-io-models|I/O models]]: which kinds of I/O the operating system can do without a thread.

## About this lesson
<!-- bite: f43e8839-0591-419f-b20c-94314965aa82 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". Its code is the earlier lab's, which was run: the hash times are from one run of that lab.
- **Level:** intermediate. Backend section 01, part 3 of 4 on runtime and concurrency models.
- **Checked (once run):** the lab asserts that with one pool thread the last of four hashes finishes at least 2.5 times later than the first, and more spread out than with four threads; and that a 0 ms timer fires after all 1,000,000 awaited steps, but before 100,000 when the loop yields with `setImmediate` every 1,000.
- **History:** split on 2026-12-01 from sections 6 and 7 of the August 2026 lesson "Runtime and Concurrency Models".
