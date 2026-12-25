---
id: 472a3ffa-7ebc-420c-998d-16b9090c04f5
---

# Virtual Threads

**A virtual thread is a JVM-scheduled lightweight thread: when it blocks, its carrier thread is freed for other work.**

## Before you start
<!-- bite: f3ce8f15-79db-4af4-bd08-2a046f56ea16 -->

You need [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for lambdas and try-with-resources, [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|01 — JVM Internals]] for the execution engine these threads are scheduled by, and [[languages/01-java/02-jvm-and-concurrency/02-concurrency|02 — Concurrency]] for thread pools, `ReentrantLock` vs `synchronized`, and the memory model virtual threads still live under. Plain `javac`/`java` only — no build tool anywhere in this section; the two concurrency exercises beside the previous lesson stay linked there, untouched here.

After this lesson you will be able to:

1. Explain mounting and unmounting — many virtual threads multiplexed onto a handful of carrier (platform) threads — and predict the throughput shape of blocking work.
2. Run a virtual-thread-per-task executor over bounded sleeping tasks and state its elapsed time as a this-machine observation, never a law.
3. Demonstrate pinning's shape on Java 21 at carrier parallelism $1$: `synchronized`-held sleep serialises, `ReentrantLock`-held sleep overlaps — with the mechanism labelled reference.
4. Say where virtual threads help (IO-bound) and where they cannot (CPU-bound), and label structured concurrency honestly as a Java 21 preview API.

Study route: what a virtual thread is and the problem it solves, the throughput run (Worked example 1), the pinning run (Worked example 2) with the carrier picture, then structured concurrency under preview (Worked example 3).

## What a virtual thread is
<!-- bite: e506bd84-f750-4f58-b141-f0f68be37ac6 -->

A **virtual thread** is a lightweight thread scheduled by the *JVM*, not the OS. It costs a few hundred bytes, not a megabyte, so millions can exist at once. The JVM multiplexes many virtual threads onto a small pool of **carrier** (platform) threads — millions of virtual threads scheduled onto a handful of carriers, which alone talk to the OS. The key mechanic: **when a virtual thread blocks on IO, the JVM unmounts it from its carrier thread and mounts another virtual thread there.** The carrier never blocks; the OS thread stays busy. A blocking call *looks* blocking in your code but doesn't waste an OS thread underneath.

## What a virtual thread is: the per-task shape
<!-- bite: d17c1827-15b6-4a69-83b3-4ea1b9c50dad -->

The original shape:

```java
// A virtual thread per task — this would be insane with platform threads, trivial here
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    for (var request : requests) {
        executor.submit(() -> handle(request));   // blocking IO inside is fine — the carrier is freed
    }
}
```

That fragment stays a fragment (`requests` and `handle` are the caller's); Worked example 1 runs the same shape complete, with sleeping tasks standing in for IO waits.

## Think of it like this
<!-- bite: 4bcd8f37-79d8-4290-b00d-60ab8169053c -->

Think of carrier threads as the bikes at a bike-share dock: few, expensive, and the only way anyone actually moves through the city. A virtual thread is one rider's journey. When the rider reaches a red light and has to wait, the journey pauses, the bike is docked, and the next rider takes it — the waiting journey has not vanished, its place is remembered, and it rides again when the light changes. Millions of journeys can be in progress because a journey in progress costs almost nothing while it waits; only the moving ones need a bike.

**Where the analogy stops working.** A real bike returned to a dock is gone until someone rides it back, while the JVM keeps the waiting virtual thread's whole execution state (its stack, continuations) in ordinary heap objects and resumes it on possibly a different carrier. And a rider waiting at a light never blocks the dock — a *pinned* virtual thread (Worked example 2) does exactly that: bike held, carrier frozen, for as long as it blocks.

## Where we stopped
<!-- bite: 746daf54-3c02-4d56-be0f-2cbea9394bb0 -->

Section 02 as written has no threaded project spine, and this lesson keeps that shape: standalone scratch programmes — `VirtualCheck`, `PinningCheck`, `ScopedCheck` — no project tree. The source split is preserved exactly: this lesson is **[reference]** — the projects used platform threads and thread pools ([[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]]); virtual threads (Project Loom, finalized in **Java 21**) postdate them. It is included because they're the biggest change to Java concurrency in a decade and directly reframe the thread-pool sizing decisions the projects actually made. Run status, honestly split: virtual-thread-per-task throughput over bounded sleeping tasks, the carrier-parallelism-$1$ pinning timing shape, and structured concurrency under `--enable-preview` were compiled and run on Java 21; the pinning *mechanism* (why a carrier stays held inside `synchronized`/native calls), later JDKs' reduced `synchronized` pinning, the CPU-bound reasoning beyond the sleep shapes, and structured concurrency's API stability are labelled reference or version-shaped in place.

## Terms used in virtual threads
<!-- bite: 2ff61e6a-f729-4153-85d9-7e327b4eb9d9 -->

1. **Platform thread**: A thread backed one-to-one by an OS thread — roughly $1$ MB of stack each — expensive to create in numbers and costly to context-switch between thousands of them. The carrier threads under virtual threads are platform threads.
2. **Virtual thread**: A thread scheduled by the JVM, costing a few hundred bytes, so millions can exist at once. `Thread.currentThread().isVirtual()` identifies one at runtime — Worked example 1 prints `true` inside a task and `false` on `main`.
3. **Carrier thread**: One of the handful of platform threads the JVM multiplexes virtual threads onto. The number of carriers is the JVM scheduler's parallelism (the `jdk.virtualThreadScheduler.parallelism` property Worked example 2 sets to $1$), not a number the tasks choose.
4. **Mounting and unmounting**: Placing a virtual thread onto a carrier to run, and taking it off when it blocks. On a blocking call the virtual thread unmounts, the carrier mounts another virtual thread and never blocks, and the blocked virtual thread remounts when its wait ends.

## Terms used in virtual threads: continued
<!-- bite: 1562d00f-ba12-4955-a761-60566354d645 -->

5. **Pinning**: A virtual thread that cannot unmount stays pinned to its carrier while it blocks, so the carrier blocks too. On Java 21 the documented cases are blocking inside a `synchronized` block or during a native (JNI) call — the mechanism is labelled reference below, its timing shape measured.
6. **Structured concurrency**: A companion preview API (`StructuredTaskScope`, preview in Java 21) that treats a group of concurrent subtasks as one unit of work with a clear lifetime: if one fails, siblings are cancelled, and the parent waits for all before proceeding. Preview means the API may change or be removed — the compiler says so at compile time, measured in Worked example 3.

**Done when** each term can be pointed at in the runs below — mounting first, because the throughput shape is mounting's visible residue.

## The problem they solve
<!-- bite: 9c086f04-6d5e-4bc3-bffd-28919b683ef4 -->

A **platform thread** is a thin wrapper over an OS thread. OS threads are expensive — roughly 1MB of stack each, and context-switching between thousands of them thrashes the scheduler. So the entire ecosystem worked around thread scarcity: bounded thread pools ([[languages/01-java/02-jvm-and-concurrency/02-concurrency|the `ExecutorService` sizing there]]), async/reactive callbacks, `CompletableFuture` chains — all machinery to *avoid* blocking a precious OS thread.

That machinery has a cost: async code is hard to write, hard to read, and hard to debug (stack traces fragment across callbacks). The thread-per-request model is far simpler — but it didn't scale, because you couldn't afford a platform thread per request.

## What actually changes
<!-- bite: 855c0525-af3e-4980-94ca-c083c3984493 -->

- **Write blocking, get async performance.** Straight-line `conn.query(); http.call();` code — readable, debuggable, real stack traces — now scales like hand-written async, because the JVM frees the carrier during each blocking call. This is the headline: it retires most of the reason reactive frameworks existed for IO-bound web services.
- **Don't pool virtual threads.** Pools exist to share a scarce resource; virtual threads are not scarce. Create one per task (`newVirtualThreadPerTaskExecutor`) and let it end. Pooling them is an anti-pattern.
- **Don't size them by CPU count.** A platform-thread pool is sized to cores (`ExecutorService` in [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]]); virtual threads are sized to *concurrent tasks*, which can be millions.

## Where they help — and where they don't
<!-- bite: 81e3e660-df56-4d7e-8136-93805b170a8d -->

Virtual threads help **IO-bound** concurrency (waiting on a DB, an HTTP call, a queue) — most web backends. They do **not** speed up **CPU-bound** work: a virtual thread doing pure computation just occupies its carrier the whole time, so you're still bounded by cores, and a fixed platform-thread pool remains correct there. This maps cleanly onto the projects: the RabbitMQ consumer is IO-bound (network + DB), a natural virtual-thread fit; the CSV parsing / SHA-256 hashing is CPU-bound, where more virtual threads than cores buys nothing. The IO-bound half is measured in Worked example 1 (sleeping tasks standing in for waits); the CPU-bound half is scheduling reasoning — a computing virtual thread never blocks, so it never unmounts, so carriers are the bound — labelled reference here, with no compute benchmark claimed.

## Worked example 1: a thousand blocking tasks, virtual against platform
<!-- bite: 23829c0b-ccce-430c-923d-0fb3a905d1da -->

**Step 1** — save as `VirtualCheck.java` and run it. One thousand tasks each sleep $20$ ms (a bounded stand-in for a blocking IO wait), submitted to a virtual-thread-per-task executor closed by try-with-resources. Sequentially that sleep alone is $1000 \times 20\text{ ms} = 20000$ ms of waiting; predict the order of magnitude before running. A hundred $50$ ms tasks on a fixed platform pool of $10$ follow as the comparison shape.

```java
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
public class VirtualCheck {
    public static void main(String[] args) throws Exception {
        System.out.println("main virtual=" + Thread.currentThread().isVirtual() + " daemon=" + Thread.currentThread().isDaemon());
        AtomicInteger done = new AtomicInteger();
        int tasks = 1000;
        long t0 = System.nanoTime();
        try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < tasks; i++) {
                executor.submit(() -> {
                    try { Thread.sleep(20); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
                    done.incrementAndGet();
                    return null;
                });
            }
        }
        long ms = (System.nanoTime() - t0) / 1_000_000;
        System.out.println("virtual tasks done=" + done.get() + " elapsedMs=" + ms + " (this machine)");
        try (var one = Executors.newVirtualThreadPerTaskExecutor()) {
            var f = one.submit(() -> "virtual=" + Thread.currentThread().isVirtual());
            System.out.println("inside task: " + f.get());
        }
        int platformTasks = 100;
        AtomicInteger platformDone = new AtomicInteger();
        long p0 = System.nanoTime();
        try (ExecutorService pool = Executors.newFixedThreadPool(10)) {
            CountDownLatch latch = new CountDownLatch(platformTasks);
            for (int i = 0; i < platformTasks; i++) {
                pool.submit(() -> {
                    try { Thread.sleep(50); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
                    platformDone.incrementAndGet(); latch.countDown(); return null;
                });
            }
            latch.await();
        }
        long pms = (System.nanoTime() - p0) / 1_000_000;
        System.out.println("platform pool10 tasks done=" + platformDone.get() + " elapsedMs=" + pms + " (this machine)");
    }
}
```

## Worked example 1: what it printed
<!-- bite: 9b0b5884-fc5d-4961-956c-6323953047d2 -->

On the authoring machine it printed `main virtual=false daemon=false`, then `virtual tasks done=1000 elapsedMs=50 (this machine)`, then `inside task: virtual=true`, then `platform pool10 tasks done=100 elapsedMs=507 (this machine)` — and a second run agreed to within $2$ ms on the virtual line. Read the shapes, not the milliseconds: $1000$ tasks finished their $20$ ms waits in roughly one wait's time ($50$ ms), not $20000$ ms sequentially and not $2000$ ms at ten-at-a-time — the waits overlapped because each sleeping virtual thread unmounted and freed its carrier. The platform pool's $507$ ms is its arithmetic made visible: $100$ waits of $50$ ms through $10$ threads is $10$ rounds, $\approx 500$ ms. Timings are this machine's (Java 21, $8$ cores); the overlap shape is the claim.

**Done when** your run shows all $1000$ virtual tasks done in a time far below $20000$ ms, `virtual=true` inside the task, and the platform pool near its $500$ ms round count — each elapsed figure stated as your machine's, not promised.

## The pinning pitfall
<!-- bite: e98eef19-4c81-4a90-8126-682fb1c76f06 -->

A virtual thread can't always be unmounted. If it blocks **inside a `synchronized` block** or during a **native (JNI) call**, it stays *pinned* to its carrier — the carrier blocks, defeating the purpose. The fix is to prefer `ReentrantLock` over `synchronized` around blocking sections in code meant to run on virtual threads. (Later JDKs have been reducing `synchronized` pinning, but the guidance — lock, don't `synchronized`, around blocking IO on virtual threads — still holds as the safe default.) This is a concrete reason the `ReentrantLock`-vs-`synchronized` distinction from [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] suddenly matters more than it used to.

The mechanism just stated — *why* the carrier stays held inside a monitor on Java 21, and how later JDKs reduce it — is **[reference]**: no flag in these runs prints a pinning event. What *is* run next is pinning's timing shape, made visible by forcing the carrier pool to $1$: four tasks sleeping $200$ ms each. Pinned, they must serialise on the single carrier ($\approx 800$ ms); unmounting, they overlap ($\approx 200$ ms).

## Worked example 2: pinning's shape at carrier parallelism 1
<!-- bite: 50112a8f-8a23-4ab9-9c5c-89b8d7d2d91c -->

**Step 2** — save as `PinningCheck.java`. Compile plainly, then run it twice: once with `-Djdk.virtualThreadScheduler.parallelism=1` (one carrier, so pinning has nowhere to hide) and once with no property (default parallelism, where several carriers can mask it). Each task sleeps $200$ ms inside its own lock — its own monitor object in one version, its own `ReentrantLock` in the other — so lock *contention* between tasks is removed and only carrier occupancy remains. Predict both numbers at parallelism $1$ before running.

```java
import java.util.concurrent.Executors;
import java.util.concurrent.locks.ReentrantLock;
public class PinningCheck {
    static long runSynchronized(int tasks, long sleepMs) throws Exception {
        Object[] locks = new Object[tasks];
        for (int i = 0; i < tasks; i++) locks[i] = new Object();
        long t0 = System.nanoTime();
        try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < tasks; i++) {
                final Object lock = locks[i];
                exec.submit(() -> {
                    synchronized (lock) {
                        try { Thread.sleep(sleepMs); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
                    }
                    return null;
                });
            }
        }
        return (System.nanoTime() - t0) / 1_000_000;
    }
    static long runReentrant(int tasks, long sleepMs) throws Exception {
        ReentrantLock[] locks = new ReentrantLock[tasks];
        for (int i = 0; i < tasks; i++) locks[i] = new ReentrantLock();
        long t0 = System.nanoTime();
        try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < tasks; i++) {
                final ReentrantLock lock = locks[i];
                exec.submit(() -> {
                    lock.lock();
                    try { Thread.sleep(sleepMs); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
                    finally { lock.unlock(); }
                    return null;
                });
            }
        }
        return (System.nanoTime() - t0) / 1_000_000;
    }
    public static void main(String[] args) throws Exception {
        System.out.println("parallelism property=" + System.getProperty("jdk.virtualThreadScheduler.parallelism"));
        System.out.println("synchronized sleep ms=" + runSynchronized(4, 200));
        System.out.println("reentrant sleep ms=" + runReentrant(4, 200));
    }
}
```

## Worked example 2: what it printed
<!-- bite: 65c51a07-ac83-4d5f-886d-762b075b1fe6 -->

At parallelism $1$ on the authoring machine (Java 21) it printed `parallelism property=1`, `synchronized sleep ms=816`, `reentrant sleep ms=203`. Four $200$ ms sleeps serialised to $\approx 800$ ms inside `synchronized` — each sleeping virtual thread held the only carrier — and overlapped to $\approx 200$ ms inside `ReentrantLock`, each sleep unmounting and freeing the carrier for the next task. With no property set (default parallelism on this $8$-core machine) both printed $\approx 200$ ms (`synchronized sleep ms=215`, `reentrant sleep ms=203` in the authoring run): enough carriers hid the pinning entirely. So the measured claim is exactly scoped: on Java 21, at parallelism $1$, `synchronized`-held blocking shows the pinned shape and `ReentrantLock`-held blocking does not. The monitor mechanism behind it, JNI pinning, and later JDKs' reductions remain the labelled reference of the pitfall bite — this run's timings are consistent with that mechanism, and are not offered as proof of its internals.

**Done when** your parallelism-$1$ run shows the synchronized version serialising toward $4 \times 200$ ms and the `ReentrantLock` version overlapping near $200$ ms, your default run shows both near $200$ ms, and you can state which part is timing (measured, this machine) and which part is mechanism (reference).

## Seeing the carrier picture
<!-- bite: 9e1a4754-7ecf-43dc-b6ed-2b0357005228 -->

Many virtual threads, few carriers, one OS — with the measured shapes attached: $1000$ sleeping tasks overlapping in $50$ ms (this machine), and at parallelism $1$ the pinned `synchronized` sleep serialising to $816$ ms against the unmounting `ReentrantLock` sleep's $203$ ms. Mount/unmount and pinning as mechanisms are the labelled reference described in the text; the elapsed figures are the runs' own.

![Virtual threads pictured on carrier threads: a thousand virtual tasks sleeping 20 milliseconds finish in about 50 milliseconds on this machine because blocked virtual threads unmount and free the carrier, a platform pool of 10 takes about 507 milliseconds for 100 fifty millisecond tasks, and at carrier parallelism 1 a synchronized held sleep serialises four tasks to about 816 milliseconds while a ReentrantLock held sleep overlaps near 203 milliseconds](images/java-virtual-carrier.svg)

## Structured concurrency
<!-- bite: 0188005a-cf01-4da3-97cd-8583936d1d14 -->

The companion feature: `StructuredTaskScope` treats a group of concurrent subtasks as a single unit of work with a clear lifetime — if one fails, siblings are cancelled; the parent waits for all before proceeding. It brings the "child work can't outlive its parent" discipline (and clean error propagation) to concurrent code, replacing ad-hoc `Future` juggling:

```java
try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {
    var user  = scope.fork(() -> fetchUser(id));      // concurrent subtasks
    var order = scope.fork(() -> fetchOrder(id));
    scope.join().throwIfFailed();                      // wait for both; propagate any failure
    return new Result(user.get(), order.get());
}
```

**Version-shaped, labelled honestly:** in Java 21 `StructuredTaskScope` is a *preview* API. Plain `javac` refuses it (the refusal is run in Worked example 3), and compiling it at all needs `--enable-preview` with warnings that it may be removed in a future release. Treat the snippet above as the shape at this JDK's depth — fork, join-all, propagate — not as a stable production API, and expect later JDKs to reshape it.

## Worked example 3: structured concurrency, refused plainly then run under preview
<!-- bite: 0142439f-bee7-4a82-80c6-3bafda1a266c -->

**Step 3** — save as `ScopedCheck.java`. First try the plain compile every other programme in this section used, `javac -Xlint:all -d out ScopedCheck.java`, and read the refusal. Then compile and run it the preview way. The `Result` record and the two fetchers are completed here (bounded $30$ ms sleeps) so the original fragment runs whole.

```java
import java.util.concurrent.StructuredTaskScope;
public class ScopedCheck {
    record Result(String user, String order) {}
    static String fetchUser(String id) throws InterruptedException { Thread.sleep(30); return "user-" + id; }
    static String fetchOrder(String id) throws InterruptedException { Thread.sleep(30); return "order-" + id; }
    public static void main(String[] args) throws Exception {
        try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {
            var user  = scope.fork(() -> fetchUser("7"));
            var order = scope.fork(() -> fetchOrder("9"));
            scope.join().throwIfFailed();
            Result result = new Result(user.get(), order.get());
            System.out.println("result=" + result);
        }
        System.out.println("scope closed");
    }
}
```

Compile preview with `javac --enable-preview --release 21 -Xlint:all -d out-preview ScopedCheck.java`, run with `java --enable-preview -cp out-preview ScopedCheck`.

## Worked example 3: the refusal, and what the preview run printed
<!-- bite: 54ef81f5-0a4b-4763-900f-7db695c04d15 -->

The plain compile is an intentional failure, quoted trimmed:

```text
ScopedCheck.java:1: error: StructuredTaskScope is a preview API and is disabled by default.
ScopedCheck.java:7: warning: [preview] StructuredTaskScope is a preview API and may be removed in a future release.
```

Three errors in all on the plain compile (the import and both uses); the preview compile succeeds carrying $2$ `[preview]` warnings, shown because they are the version-shape warning, not noise to hide. The preview run printed `result=Result[user=user-7, order=order-9]` then `scope closed`: both forks completed inside the scope, `join().throwIfFailed()` waited for the pair and propagated no failure, and the scope closed before `main` proceeded — child work did not outlive its parent, the discipline the fragment teaches, at preview depth only.

**Done when** your plain compile refuses the import, your preview compile carries the `[preview]` warnings, and your preview run prints the same `Result` line and `scope closed`.

## The honest framing
<!-- bite: ea3159eb-9f30-4f40-8907-f9f25f7bef09 -->

For a low-latency / systems target, virtual threads are the modern answer to *concurrency scaling*, but they don't replace the deep material in [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]] and [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] — they sit on top of it. You still need the memory model to reason about shared state (virtual or not), still need lock-free structures under contention, and still care about GC because millions of cheap threads still allocate. They change *how many threads you can afford*, not the rules those threads play by.

## The Java in this lesson
<!-- bite: f832991a-2176-4f9a-a1b6-c445490d8a2b -->

1. **Virtual per-task execution**: $1000$ tasks sleeping $20$ ms each finished in $50$ ms on this machine (second run $52$ ms) against $20000$ ms of sequential waiting; inside a task `isVirtual=true`, on `main` `false`. The claim is the overlap shape — blocked virtual threads unmount — never the milliseconds.
2. **Platform comparison shape**: $100$ tasks of $50$ ms through a fixed pool of $10$ took $507$ ms, its $10$-rounds arithmetic ($\approx 500$ ms) made visible. Pools bound carriers; virtual executors do not need the pool at all.
3. **Pinning shape (Java 21, measured timing)**: at `-Djdk.virtualThreadScheduler.parallelism=1`, four $200$ ms sleeps took $816$ ms inside per-task `synchronized` blocks and $203$ ms inside per-task `ReentrantLock`s; at default parallelism both overlapped near $200$ ms. Mechanism (monitor/native pinning, later-JDK reductions): labelled reference.

## The Java in this lesson: continued
<!-- bite: 1f86e123-0d55-4e3c-81b0-98675d82a8f4 -->

4. **Where they help**: IO-bound work measured (sleep-as-wait overlap above — the RabbitMQ consumer's shape); CPU-bound work bounded by cores as scheduling reasoning, the CSV-parsing/SHA-256 profile, with no compute benchmark claimed.
5. **Structured concurrency (preview)**: plain `javac` refuses `StructuredTaskScope` (`preview API and is disabled by default`, quoted trimmed); under `--enable-preview --release 21` it compiled with $2$ `[preview]` warnings and ran `result=Result[user=user-7, order=order-9]`, `scope closed`. API stability: explicitly not claimed.
6. **Unchanged rules**: the memory model, lock discipline and GC pressure from the previous two lessons apply to virtual threads verbatim — cheaper threads, same rules those threads play by.

## Common pitfalls and traps
<!-- bite: 02996fc9-bd5d-48d5-87f8-e591ab3f2fc0 -->

1. **Pooling virtual threads.** A pool shares a scarce resource; virtual threads are not scarce. `newVirtualThreadPerTaskExecutor`, submit, let it end — a virtual-thread pool reintroduces the sizing problem this feature removes.
2. **Sizing virtual threads by core count.** That is the platform-pool rule from the Concurrency lesson. Virtual threads are sized by concurrent tasks, which can be millions; capping them at cores reinstates the bottleneck.
3. **Expecting a CPU-bound speedup.** Pure computation never blocks, never unmounts, and occupies a carrier throughout — more virtual threads than cores buys contention, not throughput. Fixed platform pools remain correct there.
4. **Blocking inside `synchronized` on Java 21.** Measured shape at parallelism $1$: serialised. Prefer `ReentrantLock` around blocking sections in virtual-thread code; the safe default holds even where later JDKs reduce pinning.

## Common pitfalls and traps: continued
<!-- bite: 06fc08d7-16e8-45ad-9eab-cd1a1fee9c1c -->

5. **Reading timings as guarantees.** $50$ ms, $507$ ms, $816$ ms are this machine's Java 21 runs. The transferable content is the shape (overlap vs rounds vs serialisation); quote milliseconds only with the machine and flags attached, as the lesson does.
6. **Shipping preview APIs as settled.** `StructuredTaskScope` on Java 21 refuses plain compilation and warns it *may be removed*. Code written against it is version-shaped: pin the JDK deliberately, or keep it out of the critical path.
7. **Forgetting the executor's close waits.** The try-with-resources `ExecutorService` close waits for submitted tasks — that wait is what made Worked example 1's count exact at the print line. Removing it lets `main` outrun its own tasks.
8. **Assuming cheap threads repeal the memory model.** Virtual threads share heap and obey happens-before exactly as platform threads do; a race between two virtual threads is still a race, lock-free discipline included.

## Check your understanding
<!-- bite: 9a0935f8-a10d-4813-b20b-1fa7538e734b -->

Try each one before you open the answer.

1. <!-- q: mcq id="b5875422" -->
   A virtual thread blocks on IO. What happens to its carrier thread?

   - [ ] It blocks too, holding the OS thread idle
   - [x] The virtual thread unmounts and the carrier mounts another virtual thread
   - [ ] The JVM creates a replacement platform thread

   <details><summary>Answer</summary>

   It unmounts. The carrier never blocks on the virtual thread's wait — Worked example 1's $1000$ sleeping tasks overlapping into $50$ ms on this machine is that mechanic measured, waits sharing carriers instead of owning them.

   </details>

2. <!-- q: exact id="ce78a6e6" answer="50" -->
   In Worked example 1's authoring run, $1000$ virtual tasks sleeping $20$ ms each printed an elapsed time. Type the `elapsedMs` figure quoted in the lesson.

   <details><summary>Answer</summary>

   $50$. One step at a time: the lesson's run printed `virtual tasks done=1000 elapsedMs=50 (this machine)` — $\mathbf{50}$ ms against $20000$ ms of sequential waiting, quoted as this machine's figure; your run's number will differ and the overlap shape is what must match.

   </details>

3. <!-- q: gap id="d83e9d22" answers="pinned" -->
   On Java 21, a virtual thread blocking inside a `synchronized` block stays ___ to its carrier, so the carrier blocks with it.

   <details><summary>Answer</summary>

   Pinned. The mechanism is the labelled reference of the pitfall bite; its measured shape at carrier parallelism $1$ was serialisation — $816$ ms for four $200$ ms sleeps — against $203$ ms when the same sleeps sat under `ReentrantLock` and unmounted freely.

   </details>

4. <!-- q: mcq id="5df5b261" -->
   Which workload should keep a fixed platform-thread pool rather than virtual threads?

   - [ ] A consumer waiting on network reads and DB writes
   - [x] CSV parsing and SHA-256 hashing over large in-memory data
   - [ ] An HTTP handler blocking on a downstream call

   <details><summary>Answer</summary>

   The CPU-bound one. Parsing and hashing never block, so a virtual thread occupies its carrier for the whole computation and throughput stays bounded by cores — a fixed pool sized to cores is correct there. The waiting workloads (first and third) are the IO-bound shapes virtual threads exist for.

   </details>

5. <!-- q: open id="bbc3306e" -->
   Why is pooling virtual threads an anti-pattern, when pooling platform threads was the right answer in the previous lesson?

   <details><summary>Answer</summary>

   Model answer: a pool exists to share and bound a scarce resource. Platform threads are scarce (~$1$ MB stack each, OS-scheduled), so bounding them in a sized pool was correct. Virtual threads cost a few hundred bytes and are scheduled by the JVM, so scarcity is gone — the per-task executor creates one per task and lets it end. Pooling them reintroduces an artificial bound (and a sizing question) that buys nothing.

   </details>

6. <!-- q: exact id="9b45de96" answer="816" -->
   At `-Djdk.virtualThreadScheduler.parallelism=1`, four tasks sleep $200$ ms inside per-task `synchronized` blocks. Type the elapsed milliseconds the authoring run printed for that version.

   <details><summary>Answer</summary>

   $816$. One step at a time: pinned to the single carrier, the four sleeps run one after another, $4 \times 200 = 800$ ms of pure waiting, plus overhead — the run's `synchronized sleep ms=816`, $\mathbf{816}$, against $203$ ms for the `ReentrantLock` version.

   </details>

## Check your understanding: worked problems
<!-- bite: f0a9512a-d09f-49ad-9006-f9590e14efeb -->

1. <!-- q: exact id="f284636f" answer="20000" -->
   $1000$ tasks each sleep $20$ ms when run one after another. Type the total waiting time in milliseconds.

   <details><summary>Answer</summary>

   $20000$. One step at a time: one task waits $20$ ms; $1000$ tasks in sequence wait $1000 \times 20 = \mathbf{20000}$ ms — the sequential figure Worked example 1's virtual run ($50$ ms on that machine) is compared against.

   </details>

2. <!-- q: exact id="f327324d" answer="500" -->
   $100$ tasks each sleep $50$ ms on a fixed platform pool of $10$ threads. Type the minimum elapsed time in milliseconds, ignoring overhead.

   <details><summary>Answer</summary>

   $500$. One step at a time: the pool runs $10$ sleeps at a time, so the sleeps form $\frac{100}{10} = 10$ rounds; each round takes $50$ ms; $10 \times 50 = \mathbf{500}$ ms — the run printed $507$ ms with overhead included.

   </details>

3. <!-- q: exact id="47d51547" answer="800" -->
   At carrier parallelism $1$, four pinned tasks each sleep $200$ ms one after another on the single carrier. Type the pure waiting total in milliseconds.

   <details><summary>Answer</summary>

   $800$. One step at a time: pinning serialises the sleeps, so the waiting adds instead of overlapping: $4 \times 200 = \mathbf{800}$ ms — the floor under the run's $816$ ms (16 ms of overhead on that machine).

   </details>

4. <!-- q: open id="00da97b5" -->
   A service migrates its IO-bound handlers to virtual threads and its CPU-bound report generator stays on a fixed pool. State the rule that decides each half, and what would go wrong if the halves were swapped.

   <details><summary>Answer</summary>

   Model answer: virtual threads win exactly where threads block — unmounting frees carriers during waits, so IO-bound handlers scale to concurrent tasks without pools or async callback machinery. Compute never blocks, so a virtual thread holds its carrier throughout and the report generator stays core-bound: on virtual threads it would gain nothing and add scheduling overhead, while the handlers on a fixed pool would be capped at pool size by their waits. The rule: match the thread kind to whether the work waits or computes.

   </details>

## Practice — independent task
<!-- bite: 186c8330-fc37-4052-930e-12b1736947fc -->

In your own scratch folder, plain `javac`/`java` only:

1. Write `VirtualShapeCheck.java`: your own task count and sleep length on a virtual-thread-per-task executor (bounded — at most a few thousand tasks, tens of milliseconds each). Predict the sequential total arithmetically first, then state your observed elapsed as your machine's figure.
2. Write `PinningShapeCheck.java`: your own task count and sleep, run at `-Djdk.virtualThreadScheduler.parallelism=1` in both lock styles (own `synchronized` object per task, own `ReentrantLock` per task), then once at default parallelism. Predict all three shapes before running.
3. Write `CpuShapeCheck.java`: a bounded pure-computation loop (no sleeping, no IO) run on a fixed platform pool and on virtual threads at the same task count. Record both elapsed times as this-machine figures and state in a comment why the virtual version cannot win by unmounting.

## Practice — independent task: continued
<!-- bite: 0ffec545-cd16-484d-ba0a-28f3ced8dbd2 -->

4. Optional, preview-labelled: copy the shape of Worked example 3 with your own two subtask functions, compile it plainly first (record the refusal), then under `--enable-preview --release 21` — and state in a comment which parts are version-shaped.

**Done when** each programme compiles (the preview one, under its stated flags) and runs to your predicted shapes — sequential arithmetic stated first, elapsed figures labelled as your machine's with flags attached, the parallelism-$1$ serialisation vs overlap pair reproduced at your own numbers, and no timing anywhere quoted as a guarantee.

## Tradeoffs, limits and extensions
<!-- bite: 32489c75-b7c5-4f14-b98a-1a26260474f5 -->

Measured here, on Java 21 on this machine: virtual-per-task overlap over bounded sleeping tasks, the platform pool's round shape beside it, and pinning's timing shape at parallelism $1$ vs default. Labelled **[reference]** or version-shaped: the pinning mechanism itself (monitor and JNI cases) and later JDKs' reduced `synchronized` pinning, structured concurrency's API stability (preview in 21; the compiler's may-be-removed warning is quoted, not paraphrased away), and the CPU-bound bound beyond the sleep shapes. The tradeoffs are the original's: blocking-style code with async-class scaling, bought by giving up pooled bounds — virtual threads are sized by concurrent tasks, and a workload that creates them without bound has moved its limit from the pool to the heap and downstream systems. Nothing here retires the previous lessons: memory-model reasoning, lock discipline (`ReentrantLock` around blocking sections, on this JDK), and GC pressure from millions of cheap threads all still apply, and the honest framing bite says so.

## Before moving on
<!-- bite: d8671952-a3ed-4892-a5d1-c947bf902186 -->

Virtual threads are run, pinned, pictured and preview-scoped; the pool-sizing scarcity of the previous lesson is reframed, not forgotten — platform pools remain the right tool where work computes instead of waits. Every programme in this section was plain `javac`/`java` in a scratch folder. Nothing here built a project, resolved a dependency, or ran a test suite — and real code needs all three.

**Next:** [[languages/01-java/03-tooling/01-build-tools|01 — Build Tools]] (section 03 — Tooling). Maven and Gradle, the wrapper and project structure: the layer that turns scratch programmes like these into built, tested projects.

## Related
<!-- bite: 0d1804b2-9452-45a6-a5ea-1a1fcffde7bb -->
- [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] — the primitives (locks, atomics, memory model) virtual threads run on
- [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]] — the execution model virtual threads are scheduled within
- [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]] — the IO-bound consumer pattern virtual threads suit

## About this lesson
<!-- bite: 772c238c-290c-4879-ace4-d5f3ceb6eb41 -->

- **Source:** **[reference]** — the projects used platform threads and thread pools ([[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]]); virtual threads (Project Loom, finalized in **Java 21**) postdate them. Included because they're the biggest change to Java concurrency in a decade and directly reframe the thread-pool sizing decisions the projects actually made. No project spine is claimed for section 02 as written; the subject's project spine remains section 06, and the concurrency exercises beside [[languages/01-java/02-jvm-and-concurrency/02-concurrency|lesson 02]] are linked there, untouched by this batch.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine (toolchain as recorded in lesson 01 of this section), standard library only — `VirtualCheck` (compiled warning-free with `javac -Xlint:all`; $1000$ tasks $\times$ $20$ ms done in $50$ ms on this machine, second run $52$ ms, `isVirtual` false on `main`/true in task; platform pool of $10$: $100 \times 50$ ms in $507$ ms), `PinningCheck` (at `-Djdk.virtualThreadScheduler.parallelism=1`: `synchronized` $816$ ms vs `ReentrantLock` $203$ ms for four $200$ ms sleeps on Java 21; at default parallelism both $\approx 200$ ms — timing measured, monitor/JNI pinning mechanism and later-JDK reductions labelled reference), and `ScopedCheck` (intentional plain-compile refusal quoted trimmed: `StructuredTaskScope is a preview API and is disabled by default`, $3$ errors; preview compile under `--enable-preview --release 21` succeeds with $2$ `[preview]` warnings that it may be removed; preview run printed `result=Result[user=user-7, order=order-9]` then `scope closed`). The CPU-bound claim (carriers bound computing threads) is scheduling reasoning at the original's depth, labelled reference — no compute benchmark is claimed. Elapsed figures are this-machine specimens throughout; the picture's numbers are asserted by `scripts/diagrams/java_course.py` from these runs, its mount/pin mechanisms labelled as described in the text.
- **Level:** Advanced (reference material at the originals' depth, shapes measured). **Covers:** virtual threads and carriers, mounting/unmounting, the platform-thread scarcity problem and its async workarounds, what actually changes (blocking style, no pooling, task-count sizing), where virtual threads help and where they do not, the pinning pitfall with its Java 21 timing shape and reference mechanism, structured concurrency as a Java 21 preview API run under `--enable-preview` after its plain-compile refusal, and the honest framing that the memory model, locks and GC lessons still govern underneath.
