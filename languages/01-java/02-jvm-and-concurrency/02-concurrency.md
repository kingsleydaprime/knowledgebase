---
id: 86f8766e-fffb-4b1a-8759-8209160e44ff
---

# Concurrency

**Concurrency is several threads running at once while sharing heap objects, under memory-model rules that decide what each thread is guaranteed to see of another's writes.**

## Before you start
<!-- bite: 844c6249-9ade-48f0-a3f0-db8719f3cac4 -->

You need [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for classes and lambdas, [[languages/01-java/01-language/03-oop|03 — OOP]] for `Runnable`, [[languages/01-java/01-language/06-functional-programming|06 — Functional Programming]] for lambdas capturing shared state, [[languages/01-java/01-language/07-exceptions|07 — Exceptions]] for checked `InterruptedException` and `finally`, and [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|01 — JVM Internals]] for the heap/stack layout these threads share. Plain `javac`/`java` only throughout — no build tool anywhere in this section. One scope note, stated once: the two exercises beside this lesson are linked at Practice, not converted here.

After this lesson you will be able to:

1. Start threads correctly (`start()`, never `run()`), join them, and predict who prints on which thread.
2. Reproduce a lost-update race, an exact synchronized total and an exact atomic total on the same workload — and say why `volatile` joins the race instead of fixing it.
3. State the happens-before rules as memory-model rules (not observed laws) and point at the `synchronized`, `volatile` or executor mechanism that establishes each one.
4. Run a fixed pool, a scheduled flush that survives (or silently dies from) an unchecked exception, and a `CompletableFuture` chain with failure handling.
5. Explain daemon threads, the join-only-the-producer shutdown gap, and the shutdown hook that flushes what is still buffered.

Study route: threads and `start()` (Worked example 1), thread-safety and the built-in lock, the memory model, then the race run (Worked example 2) and the happens-before picture, the volatile watcher and locked batch (Worked example 3), executors, atomics and locks (Worked examples 4–5), and shutdown (Worked examples 6–7).

## What concurrency is
<!-- bite: 0b67cd75-e557-462a-97db-c052eb076fe3 -->

The last lesson gave every thread its own stack over one shared heap. But if two threads run at once over the same list, the same counter, the same flag — who is allowed to see whose writes, and when? Concurrency is that overlap made deliberate: independent execution paths (a producer streaming a file, a consumer writing to a database) running simultaneously, sharing state, with the JVM memory model as the rulebook for what sharing guarantees. This lesson starts from the project shapes — producer/consumer threads, a locked batch list, graceful shutdown — and builds the toolkit underneath them: `synchronized`, `volatile`, atomics, locks, executors and futures, each run before it is trusted.

## Think of it like this
<!-- bite: fad6675e-4301-4235-b027-ce802a34a474 -->

Think of threads as cooks sharing one kitchen notebook. Each cook works at a separate counter (its own stack), but the recipe list, the stockpot and the order board are shared (the heap). A cook who writes a new instruction in the notebook expects the next cook to read it — and what makes that expectation safe is the notebook itself being single and agreed: everyone reads the same page, in order. A locked section is one cook taking the notebook's pen: nobody else writes while the pen is held. A volatile flag is a notice pinned where every cook passes — visible the moment it goes up, even if nobody is holding the pen.

**Where the analogy stops working.** There is no physical shared notebook: CPUs cache values per core and the JIT reorders instructions, so a write sitting in one thread's register is not automatically on any shared page. The memory model is a set of *rules* the JVM promises to honour (happens-before), not a physical handoff you can watch — and a compound step like `counter++` is three separate notebook visits (read, add, write) that another cook can interrupt between visits, pen or no pen.

## Where we stopped
<!-- bite: 76afe3bc-d20a-479e-b042-0a9bfb000fbe -->

Section 02 as written has no threaded project spine, and this lesson keeps that shape: standalone scratch programmes — `ThreadStartCheck`, `RaceCheck`, `VolatileBatchCheck`, `ExecutorCheck`, `LocksCheck`, `DaemonShutdownCheck`, `JoinGapCheck` — no project tree. The source split is preserved exactly: this file is expanded from `record-id-generator-java/learning/06-concurrency-and-threads.md` (threads, graceful shutdown) and section 43 of `05-rabbitmq-messaging.md` (daemon threads/JVM keepalive), plus the `synchronized`/`ConcurrentHashMap` material scattered across both projects' data-storage notes. The original project note covered thread creation and one shutdown bug in 79 lines; the memory model, `java.util.concurrent`, locks and atomics below were added underneath those examples because none of that was written up anywhere in either project's notes — so the added toolkit sits on the reference side of the two threads, while the thread, shutdown and daemon shapes are the projects' own. Run status: every complete programme below was compiled and run, including the race trials (outcomes observed on this machine, never laws) and the scheduled-task failure; the `HashMap` corruption claim and the happens-before rules are stated as API contract and memory-model rule, in place.

## Terms used in concurrency
<!-- bite: fdc282b0-38b5-45df-a284-30a12069408a -->

1. **Thread**: An independent execution path with its own stack, mapped by the OS onto a real CPU core. `start()` asks the JVM to run a thread's work on that new thread; calling `run()` directly just invokes the method on the current thread.
2. **Race condition**: A bug where the result depends on how threads happen to interleave. It hides in single-threaded testing and appears intermittently under concurrent load — the lost increments in Worked example 2 are the type specimen.
3. **Thread-safe**: A specific, narrow property of a class: multiple threads can call it concurrently, in any interleaving, without corrupting shared state. `ConcurrentHashMap` and `SecureRandom` have it by contract; `HashMap` and a plain shared `ArrayList` do not.
## Terms used in concurrency: continued
<!-- bite: 550682dc-d138-4985-bb21-aa3aa3388bbd -->

4. **Happens-before**: The memory model's visibility guarantee between a write and a later read. Without a happens-before edge, the JVM makes no promise that a thread ever sees another's plain write. Lock release/acquire on the same lock, `volatile` write/read, thread start, and thread finish (`join()`) each create such an edge — as rules, stated in the memory-model bite.
5. **`volatile` field**: A field whose write is visible to every thread and around which reordering is prevented. It guarantees visibility for a single read or write; it does not make a compound operation like `counter++` atomic.
6. **Intrinsic lock (monitor)**: The lock every Java object carries. `synchronized (obj) { ... }` lets only one thread hold `obj`'s lock at a time; other threads entering on the same object block until release.

## Terms used in concurrency: continued again
<!-- bite: 92daba54-3586-4fb2-80c7-d81b6c9e27a5 -->

7. **ExecutorService (thread pool)**: A managed set of worker threads that reuses threads and queues excess tasks, instead of creating a raw `new Thread()` per task. Tasks come back as `Future`s; `shutdown()` stops accepting new tasks and lets queued work finish.
8. **CAS and atomic classes**: Compare-and-swap is a CPU instruction — set a location to a new value only if it still holds the value last read, else fail and retry. `AtomicLong`, `AtomicInteger` and friends build atomic compound operations (`incrementAndGet()`) on CAS loops: lock-free, contention showing up as retries, not blocking.
## Terms used in concurrency: continued once more
<!-- bite: 652dabd6-722c-49cd-a345-9ac17c1ceff5 -->

9. **`ReentrantLock`**: An explicit lock object with capabilities `synchronized` lacks — `tryLock()`, acquisition timeouts, interruptible waiting, fairness and `Condition`s. It must be released manually in a `finally` block.
10. **Daemon thread**: A background thread that does not keep the JVM alive — the JVM can exit while daemon threads still run, which is how the garbage-collector thread works. User (non-daemon) threads, including the main thread, do keep it alive.
11. **Shutdown hook**: A thread registered with `Runtime.getRuntime().addShutdownHook(...)` that runs while the JVM begins its exit sequence — the last chance to flush in-memory state before the process is gone.

**Done when** each term can be pointed at in the programmes below — the race first, because it shows three of them (plain, `volatile`, locked/atomic) disagreeing on one workload.

## Threads — the starting point
<!-- bite: 5d6b301f-ba95-41f5-a230-1dab0a9b58c8 -->

A **thread** is an independent execution path; the JVM runs several simultaneously, mapped by the OS onto real CPU cores.

```java
Thread producerThread = new Thread(() -> producer.produce(filePath));
Thread consumerThread = new Thread(() -> consumer.consume());
consumerThread.start();   // start the consumer first — it needs to be ready before work arrives
producerThread.start();
producerThread.join();    // block the calling thread until producerThread finishes
```

Without threads, a slow producer (streaming a multi-GB file) and a slow consumer (writing to a DB) would run strictly sequentially. With threads, the producer fills a queue while the consumer drains it concurrently — this is the entire justification for reaching for threads at all: two operations with independent, overlapping I/O-wait time.

## Threads — the starting point: two classical ways
<!-- bite: fead7fd9-1a2c-421f-aa0b-f660d406922b -->

The lambda above is shorthand. Classically there are **two ways** to give a thread its work, and the distinction is worth knowing because you'll read both:

```java
// 1. implement Runnable (preferred — leaves you free to extend another class)
class Worker implements Runnable {
    public void run() { System.out.println("working"); }
}
// ... new Thread(new Worker()).start();

// 2. extend Thread (couples your task to the Thread class — rarely the right call)
class WorkerThread extends Thread {
    public void run() { System.out.println("working"); }
}
// ... new WorkerThread().start();
```

## Threads — the starting point: `sleep()` and `join()`
<!-- bite: 5b50c715-9508-4438-94dd-b9db496cc13f -->

The single most common beginner mistake: **calling `run()` instead of `start()`.** `run()` just invokes the method on the *current* thread — no concurrency. `start()` is what asks the JVM to spawn a new thread and call `run()` there. `Thread.sleep(millis)` pauses the current thread (it throws the checked `InterruptedException`), and `join()` waits for another thread to finish — both used constantly in the countdown/alarm-clock projects ([[languages/01-java/01-language/09-core-apis|Core APIs]]).

> The **runtime** side of the JVM — class loading, the JIT, the heap/stack layout, and garbage collection — lives in [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]]. This file keeps only the *memory model* (below), because that's a concurrency concern specifically: it's the set of rules governing what one thread is guaranteed to see of another's writes.

## Worked example 1: `start()` runs on a new thread, `run()` does not
<!-- bite: da0e4ddc-8791-4232-9f0f-3fd93cc8a2a4 -->

**Step 1** — save as `ThreadStartCheck.java` and run it. Both classical shapes are here (`implements Runnable`, `extends Thread`) plus the lambda shorthand. Only the thread name in each line is the lesson: predict which lines say `main`. All joins are in place, so the order is fixed.

```java
public class ThreadStartCheck {
    static class Worker implements Runnable {
        public void run() { System.out.println("worker run() on thread=" + Thread.currentThread().getName()); }
    }
    static class WorkerThread extends Thread {
        public void run() { System.out.println("WorkerThread run() on thread=" + Thread.currentThread().getName()); }
    }
    public static void main(String[] args) throws Exception {
        System.out.println("calling run() directly on thread=" + Thread.currentThread().getName());
        new Worker().run();
        Thread t1 = new Thread(new Worker(), "worker-1");
        t1.start(); t1.join();
        Thread t2 = new WorkerThread(); t2.setName("worker-2");
        t2.start(); t2.join();
        Thread lambda = new Thread(() -> System.out.println("lambda on thread=" + Thread.currentThread().getName()), "lambda-1");
        lambda.start(); lambda.join();
        System.out.println("main still thread=" + Thread.currentThread().getName());
    }
}
```

## Worked example 1: what it printed
<!-- bite: 2132d764-0e71-4c8e-9703-dc056b8ff7da -->

It printed `calling run() directly on thread=main`, then `worker run() on thread=main` — the direct `run()` call ran on the calling thread, no new thread, exactly the beginner mistake measured. Then `start()` changed the answer each time: `worker run() on thread=worker-1`, `WorkerThread run() on thread=worker-2`, `lambda on thread=lambda-1`, and `main` itself never left `main`. Same `run()` method body, three different threads underneath it — `start()` is the only difference.

**Done when** your run shows the second line on `main` and the next three on their named threads, in that order.

## Why "thread-safe" is a specific, narrow claim
<!-- bite: 73a5604e-1d79-46e8-8c77-4598b5503750 -->

A piece of code is thread-safe if multiple threads can call it concurrently without corrupting shared state, regardless of how the threads are scheduled or interleaved. It is **not** a property of "using threads carefully" — it's a property you can name for a specific class:

- `HashMap` is **not** thread-safe — concurrent writes can corrupt the internal bucket structure, or a write-during-iteration throws `ConcurrentModificationException`
- `ConcurrentHashMap` **is** thread-safe — internally partitioned/lock-striped so multiple threads can read and write without external synchronization
- `SecureRandom` is thread-safe by contract
- A plain `ArrayList` shared across threads is not — this is why the batching code below needs an explicit lock

## Why "thread-safe" is a specific, narrow claim: contracts, not run outcomes
<!-- bite: fcea347e-c261-4999-967d-975ab688b413 -->

Those four verdicts are stated here as the classes' contracts — the `HashMap` corruption outcome is an API-contract claim, and no run in this lesson promises *how* an unsynchronized `HashMap` fails on a given day, only that its contract gives you nothing. What *is* run, below, is the mechanism underneath: shared state counted by many threads at once.

The failure mode when you get this wrong is the worst kind of bug: it doesn't show up in single-threaded testing, doesn't show up under light load, and reproduces only intermittently under production concurrency — a **race condition**.

## synchronized — the built-in lock
<!-- bite: a8c33d04-e922-4188-b95e-2ab5c37a1656 -->

Every Java object has an intrinsic lock (a "monitor"). `synchronized (someObject) { ... }` means: only one thread may execute that block while holding `someObject`'s lock at a time; any other thread calling it blocks until the lock is released.

This project's batching consumer accumulates records on a RabbitMQ callback thread while a separate `ScheduledExecutorService` timer flushes the same list on its own thread. Both threads touch the same `ArrayList`s:

```java
private final Object batchLock = new Object();   // a plain object used purely as a lock handle

// On the callback thread:
synchronized (batchLock) {
    batch.add(transaction);
    if (batch.size() >= BATCH_SIZE) { /* snapshot and clear, still inside the lock */ }
}

// On the scheduler thread:
synchronized (batchLock) {
    if (batch.isEmpty()) return;
    /* snapshot and clear */
}
```

## synchronized — the built-in lock: the two rules
<!-- bite: 49816262-11bb-4fa5-8d82-be43d0765a89 -->

Two rules that matter in practice: **every** access path to the shared list must go through the same lock object (locking on one thread's copy of a reference doesn't protect anything), and the lock should be held for the shortest possible section — the actual DB flush happens *outside* the lock, since there's no reason to block the other thread while talking to MySQL.

## The JVM memory model, briefly
<!-- bite: 9f774a6d-9c8a-43c9-b466-11d2c6813c97 -->

Modern CPUs and the JIT compiler are allowed to reorder instructions and cache values in per-core registers for performance, as long as a *single* thread can't observe the reordering. The problem: a second thread reading the same variable through main memory can observe stale or reordered values that never happen within one thread's own execution.

This is why a plain field update made on one thread is not guaranteed to become visible to another thread at all, let alone promptly — without a **happens-before** relationship between the write and the read, the JVM memory model makes no visibility guarantee whatsoever. `synchronized`, `volatile`, and the classes in `java.util.concurrent` all exist specifically to establish happens-before edges:

- Releasing a lock happens-before a later thread acquiring the *same* lock
- A write to a `volatile` field happens-before any later read of that same field
- Starting a thread happens-before anything that thread does; a thread finishing (via `join()`) happens-before the code after the `join()` call

## The JVM memory model, briefly: `volatile` is visibility, not atomicity
<!-- bite: 3e46f71c-27fa-42dc-8859-e5601f958c96 -->

```java
private volatile boolean shuttingDown = false;   // visible to all threads the instant it's set
```

`volatile` guarantees **visibility** (every thread sees the latest write) and prevents reordering around that field, but it does **not** provide atomicity for compound operations — `counter++` on a `volatile int` is still a read-modify-write race, because "read, increment, write" is three separate steps that can interleave across threads even though each individual step is visible. `synchronized` (or an atomic class, below) is what's needed once an operation is compound rather than a single read or write. The three happens-before bullets above are **memory-model rules**: they state what the specification guarantees, and no run below is offered as proof of them — the runs show the *consequences* (races lost without a rule, exact totals with one).

## Worked example 2: one counter, four ways, five trials (the race, run)
<!-- bite: 9136de6a-4889-448d-a16a-763dcc4e37d6 -->

**Step 2** — save as `RaceCheck.java` and run it. Eight threads each increment four counters $50{,}000$ times from a common start gate: a plain `int`, a `volatile int`, a `synchronized` int, and an `AtomicLong`. Expected total per counter: $8 \times 50000 = 400000$. Predict which counters land exactly on $400000$ — and which two lose updates — before running. The whole trial repeats five times.

```java
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicLong;
public class RaceCheck {
    static int plain;
    static volatile int volatileCounter;
    static int locked;
    static final Object LOCK = new Object();
    static final AtomicLong ATOMIC = new AtomicLong();
    static void raceTrial(int threads, int perThread) throws Exception {
        plain = 0; volatileCounter = 0; locked = 0; ATOMIC.set(0);
        CountDownLatch ready = new CountDownLatch(threads);
        CountDownLatch go = new CountDownLatch(1);
        Thread[] ts = new Thread[threads];
        for (int t = 0; t < threads; t++) {
            ts[t] = new Thread(() -> {
                ready.countDown();
                try { go.await(); } catch (InterruptedException e) { Thread.currentThread().interrupt(); return; }
                for (int i = 0; i < perThread; i++) {
                    plain++;
                    volatileCounter++;
                    synchronized (LOCK) { locked++; }
                    ATOMIC.incrementAndGet();
                }
            });
            ts[t].start();
        }
        ready.await(); go.countDown();
        for (Thread th : ts) th.join();
        int expected = threads * perThread;
        System.out.println("plain=" + plain + " volatile=" + volatileCounter + " locked=" + locked + " atomic=" + ATOMIC.get() + " expected=" + expected);
    }
    public static void main(String[] args) throws Exception {
        for (int trial = 1; trial <= 5; trial++) {
            System.out.print("trial " + trial + ": ");
            raceTrial(8, 50000);
        }
    }
}
```

## Worked example 2: what it printed
<!-- bite: 7a0425bf-f468-446b-8191-25b6066993d8 -->

On the authoring machine's run it printed:

```text
trial 1: plain=392803 volatile=393091 locked=400000 atomic=400000 expected=400000
trial 2: plain=388432 volatile=388936 locked=400000 atomic=400000 expected=400000
trial 3: plain=389183 volatile=389773 locked=400000 atomic=400000 expected=400000
trial 4: plain=388146 volatile=388811 locked=400000 atomic=400000 expected=400000
trial 5: plain=388094 volatile=388763 locked=400000 atomic=400000 expected=400000
```

Every trial lost updates on the plain counter and on the `volatile` counter — visibility never made `++` atomic, exactly as the memory-model bite states — while the synchronized and atomic counters hit $400000$ exactly, five times out of five. Those plain and volatile figures are **observed on this machine in this run, not laws**: reruns before this lesson was written landed in the same neighbourhood (plain roughly $388000$–$393000$), and yours will differ in detail. The transferable claims are the two shapes: unguarded compound increments lose updates here, guarded and atomic ones do not.

**Done when** your five trials show `locked` and `atomic` at the expected total every time, plain and volatile short of it (or, if your machine ever lands one exactly on it, your comment records that a happens-before-less counter is *allowed* to — the rule guarantees nothing either way).

## Seeing the happens-before shape
<!-- bite: c25179ef-a838-419f-b3d8-c509d09b8ac5 -->

The rule edges and the measured race in one picture. The arrows between threads are the memory model's happens-before rules — lock release to later acquire on the same lock, `volatile` write to later read, start to thread actions, finish to code after `join()` — **modelled** as specification guarantees, not observed events. The counter row is measured from Worked example 2's run: unguarded counters short of $400000$, guarded and atomic exact.

![Happens-before edges pictured as memory model rules: a lock release happens-before a later acquire of the same lock, a volatile write happens-before a later read, thread start happens-before the thread actions and thread finish happens-before code after join, while the measured race run shows plain and volatile counters short of 400000 and locked and atomic counters exact at 400000](images/java-happens-before.svg)

## Worked example 3: a volatile watcher sees the flag; the batch moves under one lock
<!-- bite: 03076212-5073-44fc-8b9f-4a94a4bd9247 -->

**Step 3** — save as `VolatileBatchCheck.java` and run it. Two mechanisms in one small programme: a watcher polling a `volatile boolean` (visibility without a lock), and a producer thread adding to an `ArrayList` while the main thread snapshots and clears it under the same lock object (the flush-outside rule is stated in the text: snapshot inside, any real flush outside). Predict the watcher line's position relative to the snapshot line before running.

```java
import java.util.ArrayList;
import java.util.List;
public class VolatileBatchCheck {
    static volatile boolean shuttingDown = false;
    static final Object BATCH_LOCK = new Object();
    static final List<String> BATCH = new ArrayList<>();
    static List<String> snapshot;
    public static void main(String[] args) throws Exception {
        Thread watcher = new Thread(() -> {
            while (!shuttingDown) {
                try { Thread.sleep(5); } catch (InterruptedException e) { Thread.currentThread().interrupt(); return; }
            }
            System.out.println("watcher saw shuttingDown=true");
        }, "watcher");
        watcher.start();
        Thread producer = new Thread(() -> {
            for (int i = 0; i < 3; i++) {
                synchronized (BATCH_LOCK) { BATCH.add("tx-" + i); }
            }
        }, "callback");
        producer.start(); producer.join();
        synchronized (BATCH_LOCK) {
            snapshot = new ArrayList<>(BATCH);
            BATCH.clear();
        }
        System.out.println("snapshot under lock=" + snapshot + " batch now empty=" + BATCH.isEmpty());
        shuttingDown = true;
        watcher.join(5000);
        System.out.println("watcher alive after join=" + watcher.isAlive());
    }
}
```

## Worked example 3: what it printed
<!-- bite: 7e4fda11-5312-47ae-adb2-9e9a36e0ee13 -->

It printed `snapshot under lock=[tx-0, tx-1, tx-2] batch now empty=true`, then `watcher saw shuttingDown=true`, then `watcher alive after join=false`. The order is forced: the flag is set only after the snapshot line, so the watcher's line cannot come first. The watcher needed no lock and took none — one `volatile` read per poll, and the single write became visible, the happens-before rule for `volatile` doing its one job. The batch, by contrast, moved through three locked touches of the same lock object: producer adds, main snapshots and clears, and the list is provably empty afterwards because every path went through `BATCH_LOCK`.

**Done when** your run shows the same three lines in the same order, and you can say which mechanism carried the flag (visibility) and which carried the list (mutual exclusion plus happens-before on the same lock).

## java.util.concurrent — the real toolkit
<!-- bite: 1a908646-1fba-46da-9564-02a7ccda777b -->

`synchronized` is the primitive. `java.util.concurrent` (`j.u.c`) is the higher-level toolkit built on top of it, and is what production code actually reaches for. The three sub-toolkits below — executors, atomics/locks, futures — are the added material: none of it was written up in either project's notes, and each piece is run before it is relied on.

## java.util.concurrent: ExecutorService — thread pools
<!-- bite: 44950c99-0f72-476e-8ce0-374a64dbad6f -->

Creating a raw `new Thread()` per task doesn't scale — thread creation and teardown are expensive, and nothing bounds how many run at once. A thread pool reuses a fixed set of worker threads and queues excess work:

```java
ExecutorService pool = Executors.newFixedThreadPool(10);
pool.submit(() -> processMessage(msg));
pool.shutdown();   // stop accepting new tasks, let queued/running ones finish
```

## java.util.concurrent: pool sizing — core, queue, max
<!-- bite: 0213cc89-f9ef-4e6d-bdd1-8ff8cfbc7377 -->

The three knobs that actually matter, seen concretely in a Spring `ThreadPoolTaskExecutor` config:

```java
executor.setCorePoolSize(5);     // threads kept alive even when idle
executor.setMaxPoolSize(10);     // ceiling the pool can grow to under load
executor.setQueueCapacity(100);  // tasks queued once corePoolSize is busy, before maxPoolSize kicks in
```

Sizing logic: below `corePoolSize` concurrent tasks, a new thread is created per task. Beyond that, tasks queue (up to `queueCapacity`) rather than spinning up more threads immediately. Only once the queue is *also* full does the pool grow toward `maxPoolSize`. An undersized queue with a small `maxPoolSize` causes `RejectedExecutionException` under burst load; an oversized queue just hides backpressure by making callers wait longer instead of failing fast.

## java.util.concurrent: ScheduledExecutorService
<!-- bite: 1effac3c-1411-43f6-9227-998f2ed59194 -->

`ScheduledExecutorService` is the same idea for periodic/delayed work:

```java
ScheduledExecutorService scheduler = Executors.newSingleThreadScheduledExecutor();
scheduler.scheduleAtFixedRate(this::flushPartialBatch, 10, 10, TimeUnit.SECONDS);
```

If the scheduled task throws an *unchecked* exception, **all future executions are silently cancelled** — no error, no log, the timer just stops firing. Always wrap the task body in try/catch if it can throw. Worked example 4 runs that cancellation on purpose: a task that throws on its first tick and never ticks again.

## java.util.concurrent: CompletableFuture — composing async work
<!-- bite: 6c4259fb-e1ec-4ab6-b117-f8b176737ae4 -->

`ExecutorService.submit()` returns a `Future`, whose only real API is a blocking `.get()`. `CompletableFuture` (Java 8+) supports non-blocking composition — chaining, combining, and error handling without ever blocking a thread waiting on another:

```java
CompletableFuture<Transaction> future = CompletableFuture
        .supplyAsync(() -> fetchTransaction(id), pool)
        .thenApply(this::enrich)
        .exceptionally(ex -> { log.error("fetch failed", ex); return null; });
```

`thenApply` runs once the prior stage completes; `exceptionally` handles a failure anywhere upstream without a try/catch wrapping the whole chain. This is the standard replacement for nested callbacks when multiple async steps depend on each other.

## Worked example 4: pool futures, a future chain, and a scheduled task that dies quietly
<!-- bite: a966552b-be3d-4fad-882d-50b1d1c9f7dd -->

**Step 4** — save as `ExecutorCheck.java` and run it. Three shapes in one programme: `submit` futures on a fixed pool of $4$, a `CompletableFuture` chain on the same pool (including a supplier that only throws — note the `<String>` type witness, without which the compiler has no return type to infer and refuses the line), and a fixed-rate scheduled task whose first tick throws unchecked. Predict: three `future=` lines, the chain's enriched value, the caught-failure line, and a tick count frozen at $1$.

```java
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
public class ExecutorCheck {
    static String fetch(String id) { return "tx-" + id; }
    static String enrich(String tx) { return tx + "-enriched"; }
    public static void main(String[] args) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(4);
        List<Future<String>> futures = new ArrayList<>();
        for (int i = 0; i < 3; i++) {
            final int n = i;
            futures.add(pool.submit(() -> fetch(String.valueOf(n))));
        }
        for (Future<String> f : futures) System.out.println("future=" + f.get());
        CompletableFuture<String> chain = CompletableFuture
                .supplyAsync(() -> fetch("42"), pool)
                .thenApply(ExecutorCheck::enrich)
                .exceptionally(ex -> "fallback");
        System.out.println("chain=" + chain.get());
        CompletableFuture<String> failing = CompletableFuture
                .<String>supplyAsync(() -> { throw new IllegalStateException("boom"); }, pool)
                .exceptionally(ex -> "caught:" + ex.getCause().getClass().getSimpleName());
        System.out.println("failing chain=" + failing.get());
        pool.shutdown();
        System.out.println("pool terminated=" + pool.awaitTermination(5, TimeUnit.SECONDS));

        AtomicInteger ticks = new AtomicInteger();
        ScheduledExecutorService scheduler = Executors.newSingleThreadScheduledExecutor();
        scheduler.scheduleAtFixedRate(() -> {
            int n = ticks.incrementAndGet();
            System.out.println("tick " + n);
            if (n == 1) throw new IllegalStateException("first tick fails");
        }, 0, 100, TimeUnit.MILLISECONDS);
        Thread.sleep(450);
        scheduler.shutdown();
        System.out.println("ticks after unchecked failure=" + ticks.get() + " (future runs cancelled)");
    }
}
```

## Worked example 4: what it printed
<!-- bite: aeed665d-9cec-4eed-9993-c4db80c5ec39 -->

It printed `future=tx-0`, `future=tx-1`, `future=tx-2` (the futures read back in submission order, whatever order the pool ran them), then `chain=tx-42-enriched` — `supplyAsync` into `thenApply` — and `failing chain=caught:IllegalStateException`, the `exceptionally` stage converting the upstream failure without a try/catch around the chain. `pool terminated=true` after `shutdown()`. Then the silent part: `tick 1`, and after $450$ ms of a $100$ ms fixed-rate schedule, `ticks after unchecked failure=1` — the unchecked exception on tick $1$ cancelled every future run, with nothing logged. That is the flushPartialBatch hazard from the scheduled bite, measured: wrap the body, or the timer stops and says nothing.

**Done when** your run shows the same eight lines (tick count $1$ included) and you can point at the line that needs the try/catch.

## java.util.concurrent: Atomic classes and lock-free updates
<!-- bite: f6403a25-9e60-4e4e-933b-338f864dd408 -->

`AtomicLong`, `AtomicInteger`, `AtomicReference`, etc. wrap a single value and provide atomic compound operations without a `synchronized` block, implemented via **CAS (compare-and-swap)** — a single CPU instruction that says "set this memory location to a new value, but only if it still holds the value I last read; otherwise fail and let me retry."

```java
private final AtomicLong messagesProcessed = new AtomicLong();
messagesProcessed.incrementAndGet();          // atomic — no lost updates under concurrent increments
```

Internally, `incrementAndGet()` loops: read the current value, compute `current + 1`, attempt a CAS from `current` to `current + 1`; if another thread's write raced ahead of it and the CAS fails, retry with the freshly-read value. This is what "**lock-free**" means in practice — no thread ever blocks waiting for a lock; contention shows up as retries, not blocking, which scales far better under high contention because there's no OS-level context switch involved in a failed attempt.

## java.util.concurrent: Atomic classes and lock-free updates: the concurrent map
<!-- bite: 16038f65-213b-4a4c-82d9-3d4c54ad9094 -->

`ConcurrentHashMap.newKeySet()` and `computeIfAbsent` (used for the shared cross-consumer ID-dedup set and secondary indexes in [[languages/01-java/04-persistence/01-jdbc-and-data-modeling]]) rely on the same CAS-based approach internally rather than locking the whole map on every operation — this is why `ConcurrentHashMap` scales far better under contention than `Collections.synchronizedMap(new HashMap<>())`, which locks the entire map on every single access. Worked example 5 runs the dedup set and `computeIfAbsent` alongside the atomic counter.

## java.util.concurrent: Locks beyond synchronized
<!-- bite: e0ada720-e29e-4c98-ae64-dc783ad58f39 -->

`java.util.concurrent.locks.ReentrantLock` is an explicit alternative to `synchronized` with capabilities the built-in keyword doesn't have: `tryLock()` (attempt without blocking), a timeout on acquisition, and interruptibility while waiting. It must be released manually in a `finally` block — unlike `synchronized`, the compiler cannot guarantee release for you:

```java
private final ReentrantLock lock = new ReentrantLock();
lock.lock();
try {
    // critical section
} finally {
    lock.unlock();   // must be manual — a missed unlock deadlocks every future caller
}
```

Reach for `ReentrantLock` only when `synchronized` genuinely can't do the job (needing `tryLock`, fairness ordering, or multiple wait-conditions via `Condition`); otherwise `synchronized` is simpler and less error-prone since the JVM releases it automatically, including on an exception.

## java.util.concurrent: Locks beyond synchronized: CountDownLatch
<!-- bite: 021caa73-aaec-4417-bf09-6250749c91a2 -->

`CountDownLatch` coordinates "wait until N things have happened" without polling:

```java
CountDownLatch startGate = new CountDownLatch(1);
// worker threads: startGate.await();   — block until released
// main thread:    startGate.countDown(); — release all waiters at once
```

## Worked example 5: atomics, an explicit lock, a start gate and a dedup set
<!-- bite: fa1fc04e-e47a-4f85-9d67-01f0140136b9 -->

**Step 5** — save as `LocksCheck.java` and run it. Four threads released through one `CountDownLatch(1)` gate each do $25000$ increments two ways — `AtomicLong.incrementAndGet()` and a `ReentrantLock`-guarded `int` released in `finally` — then a free-lock `tryLock()`, a `ConcurrentHashMap.newKeySet()` dedup, and `computeIfAbsent` keeping its first value. Expected per counter: $4 \times 25000 = 100000$.

```java
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.locks.ReentrantLock;
public class LocksCheck {
    static final AtomicLong PROCESSED = new AtomicLong();
    static final ReentrantLock LOCK = new ReentrantLock();
    static int guarded;
    public static void main(String[] args) throws Exception {
        int threads = 4; int perThread = 25000;
        CountDownLatch gate = new CountDownLatch(1);
        Thread[] ts = new Thread[threads];
        for (int t = 0; t < threads; t++) {
            ts[t] = new Thread(() -> {
                try { gate.await(); } catch (InterruptedException e) { Thread.currentThread().interrupt(); return; }
                for (int i = 0; i < perThread; i++) {
                    PROCESSED.incrementAndGet();
                    LOCK.lock();
                    try { guarded++; } finally { LOCK.unlock(); }
                }
            });
            ts[t].start();
        }
        gate.countDown();
        for (Thread th : ts) th.join();
        System.out.println("atomic=" + PROCESSED.get() + " guarded=" + guarded + " expected=" + threads * perThread);
        boolean tryOk = LOCK.tryLock();
        try { System.out.println("tryLock free lock=" + tryOk); } finally { if (tryOk) LOCK.unlock(); }
        Set<String> seen = ConcurrentHashMap.newKeySet();
        seen.add("SUB1"); seen.add("SUB1"); seen.add("SUB2");
        System.out.println("dedup size=" + seen.size() + " contains SUB1=" + seen.contains("SUB1"));
        ConcurrentHashMap<String,Integer> counts = new ConcurrentHashMap<>();
        counts.computeIfAbsent("SUB1", k -> 1);
        counts.computeIfAbsent("SUB1", k -> 99);
        System.out.println("computeIfAbsent SUB1=" + counts.get("SUB1"));
    }
}
```

## Worked example 5: what it printed
<!-- bite: d34d344d-9e55-48d9-bbf6-eb8091c08d82 -->

It printed `atomic=100000 guarded=100000 expected=100000` — the CAS loop and the explicit lock agree exactly, contention paid as retries in one case and as blocking in the other. `tryLock free lock=true` on the unheld lock, released in the `finally` like every other acquisition. The dedup set printed `dedup size=2 contains SUB1=true`: two adds of `SUB1` collapsed to one entry, and no iteration order is promised or printed — a concurrent set's order is not part of its contract. And `computeIfAbsent SUB1=1`: the second call found the key already present and kept the first mapper's value, the $99$ never computed into the map.

**Done when** your run shows both counters at $100000$, the tryLock verdict `true`, dedup size $2$, and `computeIfAbsent` still $1$.

## Daemon vs non-daemon threads, and why the JVM exits underneath you
<!-- bite: 452b30d0-431e-48a1-bf72-b460193f0af0 -->

Java has two kinds of threads. **User (non-daemon) threads** keep the JVM alive as long as any one of them is running. **Daemon threads** don't — the JVM can exit even while daemon threads are still executing (this is how the garbage collector thread works: it never blocks shutdown).

`Executors.newSingleThreadScheduledExecutor()` and friends create **non-daemon** threads by default — but a thread isn't necessarily created the instant the executor is built; some implementations lazily create the worker on first task submission. This produces a genuinely subtle bug: `basicConsume()` on a message queue client is non-blocking — it registers a callback and returns immediately, so the thread that called it exits right after. If that was the *only* non-daemon thread the JVM had, and the scheduler's first task hasn't fired yet to create its own non-daemon thread, there's a real window where the JVM has zero non-daemon threads and exits — silently closing every in-flight connection and abandoning work mid-flight, with no exception anywhere in the logs.

## Daemon vs non-daemon threads: anchoring the JVM with a self-join
<!-- bite: dce0d97b-b205-4ea3-87a7-ec05d48a1883 -->

```java
} else {
    log.info("No file provided — draining the existing queue");
    Thread.currentThread().join();   // block the main thread on itself, forever, until SIGINT
}
```

`Thread.currentThread().join()` is the idiomatic fix — "wait for this thread to finish," which for the thread calling it on itself never happens, so it blocks indefinitely and anchors the JVM alive regardless of what any executor thread is doing. `Thread.sleep(Long.MAX_VALUE)` achieves the same effect but is less semantically honest about *why* the thread is waiting. This shape is deliberately not run to completion anywhere in this lesson: a programme that joins itself ends only when something external kills it. Its bounded evidence is in Worked example 6's closing bite — run under an external $2$-second timeout it prints its first line and is killed (exit $124$), which is the anchoring behaviour, observed without pretending it finished.

## Worked example 6: a daemon thread abandoned at exit, and a hook that flushes
<!-- bite: 1c49729e-864d-48aa-a976-987b5c6ac197 -->

**Step 6** — save as `DaemonShutdownCheck.java` and run it. A daemon thread ticks forever; the main thread buffers three records, registers a shutdown hook, sleeps $120$ ms and returns. Predict: the main thread's line while the daemon is still alive, and the hook's flush line afterwards — the JVM exiting *underneath* the daemon.

```java
import java.util.ArrayList;
import java.util.List;
public class DaemonShutdownCheck {
    static final Object BATCH_LOCK = new Object();
    static final List<String> BATCH = new ArrayList<>();
    static volatile int daemonTicks;
    public static void main(String[] args) throws Exception {
        Thread daemon = new Thread(() -> {
            while (true) {
                daemonTicks++;
                try { Thread.sleep(10); } catch (InterruptedException e) { return; }
            }
        }, "daemon-worker");
        daemon.setDaemon(true);
        daemon.start();
        synchronized (BATCH_LOCK) { BATCH.add("tx-0"); BATCH.add("tx-1"); BATCH.add("tx-2"); }
        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            synchronized (BATCH_LOCK) {
                System.out.println("shutdown hook flushing batch=" + BATCH);
            }
        }));
        Thread.sleep(120);
        System.out.println("main returning, daemon alive=" + daemon.isAlive() + " daemonTicks at least=" + (daemonTicks > 0));
    }
}
```

## Worked example 6: what it printed, and the self-join under a timeout
<!-- bite: 2d1c24a3-a17e-48cf-89c0-4600e9afe4ce -->

It printed `main returning, daemon alive=true daemonTicks at least=true`, then `shutdown hook flushing batch=[tx-0, tx-1, tx-2]`, and exited $0$ — the JVM left while the daemon was mid-loop, because only non-daemon threads anchor it, and the hook got its last word on the buffered batch. The daemon's exact tick count is deliberately not printed as a number to match: it is whatever $120$ ms of $10$ ms sleeps fit on this machine.

The anchoring fragment above was run bounded, as its own tiny programme `SelfJoinCheck` (print one line, then `Thread.currentThread().join()`), under an external timeout: `timeout 2 java -cp out SelfJoinCheck` printed `about to join myself; only an external timeout can end this` and was killed with exit $124$ — the self-join never returned, which is the whole point of the idiom. It is a bounded observation of a deliberately non-terminating shape, not a completed run.

**Done when** your run shows the daemon alive at main's return, the hook line after it, and you can say which threads kept the JVM alive in each version (the hook's own thread, briefly; never the daemon).

## Graceful shutdown — the join() gap
<!-- bite: d614ad6b-7944-49bf-bbb9-4ce6ca2c5464 -->

A common shutdown bug: joining the producer thread but not the consumer.

```java
consumerThread.start();
producerThread.start();
producerThread.join();   // main() returns right after this — JVM calls System.exit() internally
// consumer may still be mid-processing when the JVM tears down every thread
```

When `main()` returns, the JVM exits and **kills every thread**, including a consumer still holding unprocessed work it pulled off a queue but hasn't persisted yet. This often "works" in testing because the consumer is usually faster than the producer, so the queue is already drained by the time the producer finishes — which makes it a genuine race condition: correct under light load, silently dropping the tail of the data under heavier load. The general lesson: **always trace through what happens to in-flight work at shutdown**, not just the happy path while running.

## Graceful shutdown — the join() gap: the hook
<!-- bite: 950dd1b0-5ec2-4e0e-85f6-58540525fb79 -->

Fixes are either joining every worker thread explicitly, or a **shutdown hook**:

```java
Runtime.getRuntime().addShutdownHook(new Thread(() -> {
    synchronized (batchLock) {
        if (!batch.isEmpty()) flushBatch(batch);   // flush whatever's still buffered
    }
}));
```

A shutdown hook runs on its own thread when the JVM begins its exit sequence (`System.exit()`, `Ctrl+C`/`SIGINT`, or `main()` returning normally) — the last chance to flush in-memory state before the process is gone.

## Graceful shutdown — the join() gap: the gap, run
<!-- bite: 4a346bdf-af94-4475-a127-90b50e1f699f -->

Worked example 7 makes the consumer slower than the producer on purpose, so the gap is visible instead of lucky: after the producer join, the consumer is still alive with its work unfinished. (In the original pipeline the consumer is usually faster, which is precisely why the bug hides in testing.)

## Worked example 7: joining only the producer, measured
<!-- bite: 1133d15c-ad31-4a23-8f3e-f3c9db3a7a06 -->

**Step 7** — save as `JoinGapCheck.java` and run it. The consumer sleeps $300$ ms before marking its work done; the producer finishes at once. Predict the middle line — `consumerDone` and `consumer alive` right after the producer join — before running: that middle line is the gap, with the JVM still running.

```java
import java.util.concurrent.atomic.AtomicInteger;
public class JoinGapCheck {
    public static void main(String[] args) throws Exception {
        AtomicInteger consumerDone = new AtomicInteger();
        Thread producer = new Thread(() -> System.out.println("producer finished"), "producer");
        Thread consumer = new Thread(() -> {
            try { Thread.sleep(300); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            consumerDone.set(1);
            System.out.println("consumer finished its buffered work");
        }, "consumer");
        consumer.start(); producer.start();
        producer.join();
        System.out.println("after producer join only, consumerDone=" + consumerDone.get() + " consumer alive=" + consumer.isAlive());
        consumer.join();
        System.out.println("after consumer join, consumerDone=" + consumerDone.get());
    }
}
```

## Worked example 7: what it printed
<!-- bite: 21be435d-3bbc-409f-9bff-e50c86b6e362 -->

It printed `producer finished`, then `after producer join only, consumerDone=0 consumer alive=true`, then `consumer finished its buffered work`, then `after consumer join, consumerDone=1`. Had `main` returned at the middle line — the original bug — the JVM would have exited with the consumer still holding its buffered work unfinished, silently. Joining the consumer explicitly closes the gap; the shutdown hook in Worked example 6 is the second line of defence for state already pulled off a queue.

**Done when** your run shows `consumerDone=0 consumer alive=true` in the middle and $1$ only after the consumer join.

## Why any of this matters beyond one pipeline
<!-- bite: 9fc27e98-35d1-45e3-a358-3b8f6782606a -->

Every pattern above — CAS-based atomics over locks, bounded thread pools over unbounded thread creation, explicit happens-before reasoning over "it worked when I tested it" — exists because lock contention and context-switch overhead are real, measurable costs, not just correctness footguns. A `synchronized` block under heavy contention forces the OS to park and later wake blocked threads, which costs far more than the work being protected; that's the entire reason lock-free structures and fine-grained locking (per-bucket in `ConcurrentHashMap`, per-partition in most production message queues) exist. Reasoning correctly about visibility and happens-before, not just "add `synchronized` until it stops crashing," is the difference between code that happens to pass a test and code that's actually correct under concurrent load.

## Seen in the wild
<!-- bite: dbc0d793-72cc-423b-a790-1ec4638cfe5e -->
- record-id-generator — thread pools and shared state under real load
- [[languages/01-java/interview/02-jvm-and-concurrency|Interview: JVM & concurrency]] — the round this material is tested in

## The Java in this lesson
<!-- bite: 7e932eb1-0bb1-4d17-aa42-207531578ea7 -->

1. **Threads**: `run()` called directly prints on `main`; `start()` prints on the named new thread — `implements Runnable`, `extends Thread` and the lambda all measured the same way, with `join()` fixing the order.
2. **Race**: eight threads $\times$ $50000$ increments, five trials — plain and `volatile` counters short of $400000$ every trial on this machine (observed, never a law), `synchronized` and `AtomicLong` exact at $400000$ every trial. Visibility is not atomicity.
3. **Visibility and locking**: a `volatile` watcher saw `shuttingDown=true` with no lock taken; a batch list added, snapshotted and cleared under one lock object printed `[tx-0, tx-1, tx-2]` then empty — flush outside the lock by rule.
4. **Executors**: fixed-pool futures read back `tx-0`, `tx-1`, `tx-2`; a `CompletableFuture` chain enriched to `tx-42-enriched` and caught its failure as `caught:IllegalStateException`; a scheduled task that threw unchecked on tick $1$ never ticked again in $450$ ms — wrap the body.

## The Java in this lesson: continued
<!-- bite: 8d45f590-ff97-42af-a313-0ead1f9d2ea4 -->

5. **Atomics and locks**: $4 \times 25000$ increments exact under both `AtomicLong` (CAS retries) and `ReentrantLock` (blocking, released in `finally`); `tryLock` on a free lock `true`; `ConcurrentHashMap` dedup set size $2$ with no order promised; `computeIfAbsent` kept its first value $1$.
6. **Shutdown**: a daemon thread was alive (`daemon alive=true`) when `main` returned and the JVM exited underneath it, the hook meanwhile flushing `[tx-0, tx-1, tx-2]`; joining only the producer left `consumerDone=0 consumer alive=true`, joining the consumer closed it at $1$; the self-join anchor observed bounded under an external $2$-second timeout (killed, exit $124$), never run to completion.
7. **Contracts stated, not raced**: `HashMap` not thread-safe, `ConcurrentHashMap` and `SecureRandom` thread-safe by contract, and the four happens-before edges as memory-model rules — the runs above show consequences, the rules themselves are the specification.

## Common pitfalls and traps
<!-- bite: d7e33c06-ee49-4d36-a5f1-b8a1b8420160 -->

1. **Calling `run()` instead of `start()`.** Measured in Worked example 1: the work runs, on the wrong thread, with no concurrency and no error. If a "thread" prints `main` as its thread name, this is why.
2. **`volatile` as a compound-operation fix.** `volatileCounter++` lost updates in all five trials of Worked example 2. Visibility covers one read or one write; read-modify-write needs a lock or an atomic.
3. **Locking a copy, or not every path.** Every access path to shared state must go through the *same* lock object; one unlocked path (a scheduler touching the list outside `batchLock`) reopens the race the lock was meant to close.
4. **Holding the lock across the flush.** Snapshot inside the lock, do the slow DB work outside it — holding `batchLock` through a MySQL flush blocks the callback thread for the whole round-trip.
5. **Forgetting the manual unlock.** `ReentrantLock` released only in `finally` is the rule; a missed unlock deadlocks every future caller, silently, where `synchronized` would have released on the exception path for free.

## Common pitfalls and traps: continued
<!-- bite: defbe5b6-91e2-4d65-a53a-f6f98befe027 -->

6. **Unchecked exceptions in scheduled tasks.** One throw cancels all future fixed-rate runs with no log — measured: ticks frozen at $1$. Wrap the task body in try/catch whenever it can throw.
7. **Joining only the producer.** `main` returning exits the JVM under a still-working consumer; the tail of the queue is dropped exactly when load makes the consumer slower than the producer — the gap hides in light testing.
8. **Trusting daemon threads to finish.** Daemons are abandoned mid-flight at exit. Work that must complete belongs on non-daemon threads, joined — or in a shutdown hook, with its limits understood.
9. **Unbounded thread-per-task creation.** A raw `new Thread()` per task bounds nothing; pools queue and cap (`corePoolSize`, `queueCapacity`, `maxPoolSize`), and an undersized queue rejects under burst instead of degrading quietly.
10. **Reading race outcomes as laws.** Plain-counter totals differed every trial and machine. The memory model's guarantee (or absence of one) is the law; a printed total is one interleaving's weather.

## Check your understanding
<!-- bite: b513d564-f67c-4185-9f8e-29dd5e719983 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fd40c823" -->
   A worker's `run()` prints `thread=main` even though the code created a `Thread` object. What happened?

   - [ ] `start()` was called but the OS scheduled it back onto main
   - [x] `run()` was invoked directly, so it executed on the calling thread
   - [ ] The thread was a daemon, and daemons run on main

   <details><summary>Answer</summary>

   `run()` was invoked directly. A direct call is an ordinary method call on the current thread — Worked example 1 printed `worker run() on thread=main` for exactly that line, while `start()` produced `worker-1`, `worker-2` and `lambda-1` on their own threads.

   </details>

2. <!-- q: exact id="5837f499" answer="400000" -->
   Eight threads each increment a counter $50000$ times, under a lock. Type the exact final total the synchronized counter must reach.

   <details><summary>Answer</summary>

   $400000$. One step at a time: each thread contributes $50000$ locked increments; $8 \times 50000 = \mathbf{400000}$ — the `locked=400000` of every trial in Worked example 2, guaranteed because the same lock serialises every read-modify-write.

   </details>

3. <!-- q: gap id="db8f098a" answers="visibility|visible" -->
   A `volatile int` counter still loses updates under `counter++`, because `volatile` guarantees ___ but not atomicity of a compound read-modify-write.

   <details><summary>Answer</summary>

   Visibility. Each individual write becomes visible and reordering around the field is prevented — the `volatile` half of the happens-before rules — but read, increment and write are three separate steps that interleave across threads. Worked example 2's volatile counter fell short in all five trials for exactly this reason; the fix is a lock or an atomic class.

   </details>

4. <!-- q: mcq id="f5c116f2" -->
   A fixed-rate scheduled task throws an unchecked exception on its first run. What happens to the remaining runs?

   - [ ] They continue at the fixed rate, the exception is logged
   - [x] All future executions are silently cancelled
   - [ ] The scheduler restarts the task on the next period

   <details><summary>Answer</summary>

   All future executions are silently cancelled. Worked example 4 measured it: a $100$ ms fixed-rate task that threw on tick $1$ sat at `ticks after unchecked failure=1` after $450$ ms, nothing logged. The defence is wrapping the task body in try/catch.

   </details>

5. <!-- q: open id="b4195025" -->
   The batching consumer flushes from a scheduler thread while a callback thread adds to the same list. State the locking discipline the original code uses, and why the DB flush sits outside the lock.

   <details><summary>Answer</summary>

   Model answer: every access path to the shared list goes through the same lock object (`batchLock`) — adds snapshot-and-clear on the callback side, empty-check and snapshot-and-clear on the scheduler side — so no thread touches the list unguarded, and lock release/acquire on that one lock creates the happens-before edges between them. The actual DB flush happens outside the lock because blocking the other thread through a MySQL round-trip buys nothing: both threads only need mutual exclusion over the list itself, not over the network call.

   </details>

6. <!-- q: exact id="47e1ca3b" answer="1" -->
   In Worked example 4 the scheduled task throws unchecked on tick $1$ of a $100$ ms schedule, and the programme waits $450$ ms. Type the tick count printed at the end.

   <details><summary>Answer</summary>

   $1$. One step at a time: tick $1$ runs at $0$ ms and throws; an unchecked exception from a fixed-rate task cancels all future executions; the $450$ ms wait therefore adds no ticks — `ticks after unchecked failure=1`, $\mathbf{1}$.

   </details>

## Check your understanding: worked problems
<!-- bite: 3016ae2e-a410-4619-a9aa-9a8c31ceea81 -->

1. <!-- q: exact id="c1b3696b" answer="150000" -->
   Six threads each increment an `AtomicLong` $25000$ times. Type the final value.

   <details><summary>Answer</summary>

   $150000$. One step at a time: each thread adds $25000$ atomic increments, none lost because every CAS either lands or retries; $6 \times 25000 = \mathbf{150000}$.

   </details>

2. <!-- q: mcq id="11ebb305" -->
   A pool has `corePoolSize` $5$, `queueCapacity` $100$ and `maxPoolSize` $10$. Work arrives: $5$ tasks running, then $100$ more submitted, then $1$ more. What is true at that last submission?

   - [ ] A sixth thread starts immediately for it
   - [x] It queues until the queue is also full — only then does the pool grow toward $10$
   - [ ] It is rejected, because $5$ is the ceiling

   <details><summary>Answer</summary>

   It queues behind the $100$. Below `corePoolSize` a new thread is created per task; beyond that, tasks queue up to `queueCapacity` rather than spinning up threads; only a full queue grows the pool toward `maxPoolSize` — past that, submissions reject. The same three numbers in Worked example 4's sizing bite, applied to one more task.

   </details>

3. <!-- q: exact id="141057af" answer="80000" -->
   Eight threads each do $10000$ `ReentrantLock`-guarded increments, released in `finally`. Type the final guarded total.

   <details><summary>Answer</summary>

   $80000$. One step at a time: the lock serialises every read-modify-write, so no increment is lost; $8 \times 10000 = \mathbf{80000}$ — the same arithmetic as the $4 \times 25000 = 100000$ run, with different numbers.

   </details>

4. <!-- q: open id="2c6b2ce8" -->
   `main` joins the producer thread and returns, treating the consumer as finished because it is usually faster. Why is that a race condition and not a harmless shortcut, and what are the two fixes the lesson gives?

   <details><summary>Answer</summary>

   Model answer: `main` returning begins JVM exit and kills every thread, including a consumer still holding pulled-but-unpersisted work. "Usually faster" holds only under light load; under heavier load the producer finishing first is exactly when the gap opens (Worked example 7 measured `consumerDone=0 consumer alive=true` at that point). The fixes: join every worker thread explicitly, so exit waits for the consumer; or register a shutdown hook that flushes whatever is still buffered during the exit sequence.

   </details>

## Practice, not just theory
<!-- bite: a095a8e8-cc62-4cd9-bbab-d973bd1e20d7 -->

Everything above is vocabulary. It doesn't prove you can write correct concurrent code under pressure — only building something with it does. [[languages/01-java/02-jvm-and-concurrency/exercises/index|Two unsolved exercises]] sit alongside this file: a bounded blocking queue and a token-bucket rate limiter, each with a real test harness (single-threaded correctness, blocking behavior, concurrent load) that starts red and stays red until the implementation is actually correct.

## Practice, not just theory: continued
<!-- bite: 5b799111-9a8c-458f-80c9-c5b5ef157816 -->

In your own scratch folder, then in the exercises:

1. Write `RaceVariantsCheck.java`: your own thread counts and per-thread increments, plain vs locked vs atomic in one start-gated trial, repeated at least three times. State your observed plain totals as observed-on-this-machine.
2. Write `BatchFlushCheck.java`: a callback-style adder thread and a scheduler-style flusher thread sharing one list under one lock object, snapshot taken inside the lock and the (simulated) flush outside it — print the flushed contents and the empty check.
## Practice, not just theory: continued again
<!-- bite: 7bdb727e-dbe6-4ee2-88cd-95fcfd70ad37 -->

3. Write `ScheduledSafeCheck.java`: the Worked example 4 scheduled shape twice — once unwrapped (ticks freeze at $1$), once with the body wrapped in try/catch (ticks keep counting past the first failure) — and print both counts.
4. Take the bounded blocking queue from [[languages/01-java/02-jvm-and-concurrency/exercises/index|the exercises]]: implement `put`/`take` block-while-full/empty behind `wait`/`notifyAll` (or `Condition`), checking the wait condition in a `while` loop, until its harness passes its single-threaded, blocking and concurrent tests. Then the token-bucket limiter, once under a lock and once, if you want the harder version, with `AtomicReference`/CAS and no lock at all.

**Done when** your three scratch programmes compile under `-Xlint:all` and print your predicted shapes (race totals stated as observed, flush contents exact, wrapped ticks outliving the unwrapped), and the exercise harness you attempted reports its passing summary — or your comment records precisely which test still fails and which guarantee it was testing.

## Tradeoffs, limits and extensions
<!-- bite: 0f35c9a8-60a1-4a10-935d-a7858496ff5a -->

Measured here, on this machine: the race shapes (unguarded short, guarded/atomic exact, five trials), the volatile watcher's visibility, pool/future/scheduled behaviour including the silent cancellation, atomic-vs-lock exact agreement, daemon abandonment with hook flush, and the join gap. Stated as rules and contracts, not observed laws: the four happens-before edges of the memory model, `HashMap`'s unsafety and `ConcurrentHashMap`'s safety (including its internal CAS/partitioning), and the pool sizing cascade beyond `corePoolSize` (Worked example 4 ran a fixed pool, not the three-knob Spring shape). The tradeoffs are the original's: a contended `synchronized` block pays OS park/wake costs the protected work may dwarf, which is why CAS atomics (retries, no blocking) and fine-grained locking (per-bucket, per-partition) exist; bounded pools trade fast rejection for hidden backpressure when the queue is oversized; `ReentrantLock` buys `tryLock`, timeouts and conditions at the price of manual release. Reactive/async composition beyond `CompletableFuture` chains, and the blocking-queue/limiter implementations themselves, live in the linked exercises and their harness, not duplicated here.

## Before moving on
<!-- bite: acd85ea9-9e5b-4e22-82e1-3343717273c8 -->

Threads are started, raced, watched, pooled and joined; the memory model's rules are stated as rules and their consequences measured; shutdown's two gaps (daemon abandonment, the unjoined consumer) are closed by joins and hooks. What remains expensive at every turn above is the thread itself — unbounded creation forced pools, and pools forced sizing. The next lesson removes that scarcity.

**Next:** [[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|03 — Virtual Threads]] (section 02 — JVM & Concurrency). Threads scheduled by the JVM instead of the OS change the pool-sizing decisions this lesson just taught — the primitives stay, the scarcity goes.

## Related
<!-- bite: d52222fa-9f28-4f6f-9c56-e37c71c05fd4 -->
- [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]] — the runtime (GC, JIT, memory areas) the memory model above sits within
- [[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|Virtual Threads]] — what changes when a thread costs almost nothing
- [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|Persistence & Data Modeling]] — `ConcurrentHashMap` as an in-memory store, secondary indexes under concurrent writes
- [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]] — backpressure and per-consumer connections, a concurrency problem at the network layer
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — the timed-flush/double-buffering design that motivates the `synchronized` example above
- [[languages/01-java/02-jvm-and-concurrency/exercises/index|Concurrency Exercises]] — build the reps

## About this lesson
<!-- bite: 8b86a68d-83b1-4f1a-97dc-9e93d53ba12e -->

- **Source:** expanded from `record-id-generator-java/learning/06-concurrency-and-threads.md` (threads, graceful shutdown) and section 43 of `05-rabbitmq-messaging.md` (daemon threads/JVM keepalive), plus the `synchronized`/`ConcurrentHashMap` material scattered across both projects' data-storage notes. The original project note covered thread creation and one shutdown bug in 79 lines — this file adds the memory model, `java.util.concurrent`, locks, and atomics that sit underneath those examples, since none of that was written up anywhere in either project's notes. No project spine is claimed for section 02 as written; the subject's project spine remains section 06. The two exercise reps are linked at Practice and were not converted in this batch.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine (toolchain as recorded in lesson 01 of this section), standard library only, each compiled warning-free with `javac -Xlint:all -d out <file>.java` and run as `java -cp out <Class>` — `ThreadStartCheck` (direct `run()` on `main`; `start()` on `worker-1`/`worker-2`/`lambda-1`), `RaceCheck` (five trials: plain and volatile short of $400000$ on this machine — specimen figures quoted in place, observed-this-machine, never laws — locked and atomic exact), `VolatileBatchCheck` (snapshot `[tx-0, tx-1, tx-2]`, batch empty, watcher saw the flag, order forced), `ExecutorCheck` (futures `tx-0..tx-2`, chain `tx-42-enriched`, caught `IllegalStateException`, pool terminated, scheduled ticks frozen at $1$ after an unchecked throw; the `<String>` type witness on the throwing supplier is required and shown), `LocksCheck` (atomic and guarded both $100000$, `tryLock` true, dedup size $2$, `computeIfAbsent` kept $1$), `DaemonShutdownCheck` (daemon alive at `main`'s return, hook flushed `[tx-0, tx-1, tx-2]`, exit $0$), and `JoinGapCheck` (`consumerDone=0 consumer alive=true` after the producer join only, $1$ after the consumer join). Bounded, deliberately non-terminating: the self-join anchor run under `timeout 2` (first line printed, killed exit $124$) — labelled in place, never presented as finished. Stated as memory-model rules and API contracts, not observed laws: the four happens-before edges, `HashMap` unsafety and `ConcurrentHashMap`/`SecureRandom` thread-safety with internal CAS/partitioning, and the `corePoolSize`/`queueCapacity`/`maxPoolSize` cascade (the Spring three-knob fragment is original-depth reference; the fixed pool run is measured). The picture's counter row is asserted by `scripts/diagrams/java_course.py` from the race run, its edges labelled modelled rules in the text.
- **Level:** Advanced (project shapes with the toolkit underneath). **Covers:** threads and `start()`/`run()`, the narrow thread-safe claim, the intrinsic lock and the batch discipline, the JVM memory model with happens-before as rules and `volatile` as visibility-not-atomicity, the race measured against its locked and atomic fixes, `java.util.concurrent` executors with pool sizing and the silently-cancelled scheduled task, `CompletableFuture` composition, CAS atomics, `ReentrantLock` and `CountDownLatch`, daemon threads and the self-join anchor, and graceful shutdown — the join gap and the shutdown hook — with the two exercise reps linked, not converted.
