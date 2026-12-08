---
id: 652b547d-d36c-4808-b380-65d637aa978e
kind: interview-bank
---

# Java Interview Questions: JVM and Concurrency

This is the round that matters most for a low-latency or systems role: memory and garbage collection, the memory model and locks, thread pools and virtual threads, and tail latency. These are the questions where they find out whether you've operated a JVM or only written Java on one.

## Memory and garbage collection

### What happens on new
<!-- q: interview id="12e6f429" level="intermediate" hot="2" -->

Walk me through what happens to memory when I call `new`.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The object is allocated on the heap, almost always in the thread's TLAB (thread-local allocation buffer), a private slice of Eden.
- So allocation is just a pointer bump, with no locking; in Java the cost is reclaiming memory, not creating objects.
- The reference lives on the thread's stack (or in a register).
- Every object carries a header (mark word and class pointer, about 12–16 bytes), so tiny objects have a big overhead.

**Follow-up:** Can the JIT make that allocation disappear?

**Detail worth adding:** Yes. If escape analysis proves the object never leaves the method, the JIT can scalar-replace it: its fields become local variables and no object is created. That's why naive allocation microbenchmarks give absurd results, and why you need JMH with blackholes.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]].

</details>

### Generational GC
<!-- q: interview id="3273eb5d" level="intermediate" hot="2" -->

Explain generational garbage collection and why it works.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It rests on the weak generational hypothesis: most objects die young.
- New objects go into Eden; a minor GC copies the few survivors to a survivor space, and after enough survivals they're promoted to the old generation.
- Minor GCs are frequent and cheap, because they only touch the young generation and their cost grows with the *surviving* objects; dead objects cost nothing, since they're simply not copied.
- Allocation rate drives how *often* GC runs; live-set size drives how *long* pauses are. They're two different dials, and the fix depends on which one your problem is on.

**Follow-up:** How does a minor GC avoid scanning the whole old generation for references into the young one?

**Detail worth adding:** A card table (remembered set) records which parts of the old generation hold references into the young generation, so a minor GC scans only those. Keeping it up to date is why write barriers exist, and why every reference store costs a little.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]].

</details>

### Choosing a collector
<!-- q: interview id="149aba45" level="advanced" hot="2" -->

Compare the garbage collectors. Which would you pick for a low-latency service?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Parallel GC optimises for throughput, with long stop-the-world pauses that grow with the heap.
- G1 (the default since Java 9) is balanced: it works by regions and aims for a pause *target*, which isn't a guarantee.
- ZGC and Shenandoah optimise for latency: they do most work concurrently, so pauses stay sub-millisecond and largely independent of heap size.
- Epsilon does nothing at all; it's for benchmarks and short jobs, to see allocation behaviour.
- For low latency, pick ZGC: it marks and relocates concurrently using coloured pointers and load barriers, trading some throughput (a barrier on every reference load) and extra memory for short pauses.

**Follow-up:** Beyond picking a collector, what's the best GC tuning you can do?

**Detail worth adding:** Allocate less. No collector beats not creating the garbage: on the hot path, reuse or pool objects, use primitive arrays over boxed collections, and avoid streams and lambdas that allocate per element. Then measure with JFR, not intuition. See the JMH and GC tuning study in [[project-ideas|project ideas]].

**Revise:** [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]].

</details>

## Visibility and locking

### What volatile guarantees
<!-- q: interview id="d5e76e21" level="intermediate" hot="2" -->

What does `volatile` actually guarantee, and what doesn't it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Visibility: a write is seen by other threads' later reads, because the value isn't kept in a register.
- Ordering: it acts as a memory barrier, so reads and writes aren't reordered across it, which sets up a happens-before edge.
- It does *not* make compound operations atomic: with `volatile int i`, `i++` is still a race, because it's a read, a modify and a write that another thread can interleave.
- For counters, use `AtomicInteger` or a lock.

**Follow-up:** Give the classic case where you need `volatile`, and what goes wrong without it.

**Detail worth adding:** A `volatile boolean running` flag used to stop a thread. Without `volatile`, the JIT may hoist the read out of the loop, and the thread never sees the flag change and never stops. It's a famous bug because it only appears once the code is optimised, which means in production.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]].

</details>

### The Java Memory Model
<!-- q: interview id="3ee1483a" level="advanced" hot="2" -->

What is the Java Memory Model, and why does it exist?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It defines when a write by one thread is guaranteed to be visible to another.
- It exists because the compiler, the JIT and the CPU all reorder operations for speed, and without a specification you couldn't write correct concurrent code on any of them.
- The core relation is happens-before, set up by program order in a thread, unlocking a monitor before it's locked again, a `volatile` write before a later read of it, `Thread.start()`, `join()`, and the freeze of final fields at the end of a constructor.
- Without a happens-before edge, a write may *never* become visible: the JIT is allowed to keep a value in a register forever, so this isn't about timing or luck.
- That's why "works on my machine" concurrency bugs appear on different hardware, under load, or after the JIT warms up.

**Follow-up:** Why was double-checked locking broken, and how is it fixed?

**Detail worth adding:** Without `volatile`, the reference could be published before the constructor's writes were visible, so another thread could see a non-null but half-built object. Java 5's revised memory model fixed it, but only if the field is `volatile`.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]].

</details>

### synchronized vs ReentrantLock
<!-- q: interview id="82cb4a97" level="intermediate" hot="1" -->

`synchronized` vs `ReentrantLock`: when do you need the lock class?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `synchronized` is simpler and can't leak: the JVM releases it on exit, including when an exception is thrown.
- The JVM has optimised it heavily (lock elision, adaptive spinning).
- Reach for `ReentrantLock` when you need something `synchronized` can't do: `tryLock()` with a timeout, interruptible waiting, a fairness policy, several `Condition`s on one lock, or locking and unlocking in different scopes.
- For read-heavy workloads, `ReadWriteLock` or `StampedLock`.
- Default to `synchronized`, and use `ReentrantLock` for a specific need.

**Follow-up:** What's the one rule you must follow with `ReentrantLock`?

**Detail worth adding:** Always call `unlock()` in a `finally` block, straight after `lock()`. Unlike `synchronized`, nothing releases it for you, so an exception between lock and unlock leaves it held forever. And `tryLock()` with a timeout is the standard way to avoid deadlock.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]].

</details>

## Thread pools and virtual threads

### Thread pool parameters
<!-- q: interview id="efd062ca" level="intermediate" hot="2" -->

Explain the thread pool parameters. What happens when the queue fills up?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The parameters are `corePoolSize`, `maximumPoolSize`, `keepAliveTime`, the work queue, and the rejection handler.
- Threads beyond the core size are created only when the queue is *full*, not when all core threads are busy.
- So with an unbounded queue (what `Executors.newFixedThreadPool` gives you), the pool never grows past core size and the queue grows until you run out of memory.
- That's why you build a `ThreadPoolExecutor` yourself with a bounded queue instead of using the `Executors` factories.
- When the queue is full, the rejection policy decides: `AbortPolicy` (throws, the default), `CallerRunsPolicy`, `DiscardPolicy` or `DiscardOldestPolicy`.

**Follow-up:** Why is `CallerRunsPolicy` useful, and how do you size a pool?

**Detail worth adding:** `CallerRunsPolicy` runs the task on the submitting thread, so the producer is busy and can't submit more: a crude but effective form of backpressure. Size CPU-bound pools at about the number of cores, and I/O-bound pools higher, by Little's law. With virtual threads, sizing a pool for I/O mostly stops being a problem.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]].

</details>

### Virtual threads
<!-- q: interview id="b544c9ff" level="advanced" hot="2" -->

What are virtual threads, and what problem do they solve?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- They're lightweight threads that the JVM schedules onto a small pool of carrier (platform) threads.
- When a virtual thread blocks on I/O, the JVM unmounts it from its carrier and runs something else, so blocking costs almost nothing.
- You no longer have to choose between readable code (blocking, sequential, sensible stack traces) and scalable code (async or reactive callbacks and `CompletableFuture` chains).
- Thread-per-request comes back, at a million threads; it's the same trade as the [[networking/09-sockets-and-the-network-api|event loop, seen from the sockets side]].
- They fix *blocking*, not compute: they don't help CPU-bound work.

**Follow-up:** What are the gotchas once you actually use them?

**Detail worth adding:** Before JDK 24, `synchronized` pinned a virtual thread to its carrier (so library code used `ReentrantLock`); native calls still pin. Pooling virtual threads is pointless: create one per task, they're the cheap thing. And thread-locals get expensive at a million threads, which is what scoped values are for.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|Virtual Threads]].

</details>

## Low-latency performance

### False sharing
<!-- q: interview id="6fa3bb92" level="advanced" hot="1" -->

What is false sharing, and how do you fix it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- CPU caches keep cores in agreement one cache line (64 bytes) at a time, not one variable at a time.
- Two threads writing *different* variables that sit on the same cache line keep invalidating each other's copy.
- That ping-pong destroys performance even though there's no logical contention at all.
- The fix is padding, so the hot variables land on separate lines: `@Contended` (with `-XX:-RestrictContended`), or, historically, dummy `long` fields.

**Follow-up:** Why do interviewers for low-latency roles ask this?

**Detail worth adding:** It's a pure mechanical-sympathy probe: knowing it shows you think about the memory hierarchy, which is the whole job in low-latency work. It's also exactly why the LMAX Disruptor pads its cursors.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]].

</details>

### A lock-free bounded queue
<!-- q: interview id="a554dfaa" level="advanced" hot="1" -->

How would you build a lock-free bounded queue, and why bother?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Use a ring buffer with `AtomicLong` producer and consumer cursors, claiming a slot with compare-and-swap (CAS).
- Make the capacity a power of two, so the index is a mask, not a modulo.
- Pad the cursors to avoid false sharing.
- Busy-spin (or park) instead of blocking, so there's no context switch.
- Why: a lock can mean a context switch, which costs microseconds, an eternity when the latency budget is under a microsecond.

**Follow-up:** Is lock-free always faster?

**Detail worth adding:** No. Lock-free means *non-blocking*, so a slow thread can't hold the others up, but CAS retries under heavy contention aren't free. This is the core of the LMAX Disruptor, and building one is a 🟡 project in [[project-ideas|project ideas]]; having built one is the most credible thing you can say in this round.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]].

</details>

### Good average, bad p99
<!-- q: interview id="3979b62f" level="intermediate" hot="2" -->

A service has good average latency but a terrible p99. Walk me through how you'd diagnose it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- GC pauses: check GC logs or JFR; if the p99 roughly matches a pause length, it's allocation rate or live-set size.
- Lock contention: JFR or async-profiler in lock mode; one hot `synchronized` block serialises everything.
- The network and transport layer: [[networking/15-network-performance|retransmit timeouts after tail loss, incast, bufferbloat]], often missed because application profiling can't see it.
- Fan-out: if one request makes 100 downstream calls, you wait for the slowest, so a 1% tail becomes a 63% chance of being hit.
- JIT warm-up or deoptimisation, cold caches, an exhausted connection pool, or a noisy neighbour.

**Follow-up:** How do you present that so it scores well?

**Detail worth adding:** Name the instrument for each hypothesis (JFR, async-profiler, `ss -tin`, distributed tracing) instead of just listing causes, and say which you'd check first and why. The interviewer is grading your method, not your recall.

**Revise:** [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]], [[networking/15-network-performance|Network Performance]].

</details>
