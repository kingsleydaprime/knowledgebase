---
id: d468a727-1621-4f2c-a7bc-2d7ee0fe7d5a
---

# JVM Internals

**The JVM loads Java bytecode, runs it interpreted first and JIT-compiled when hot, and garbage-collects unreachable objects.**

## Before you start
<!-- bite: 74735099-1490-4b7b-9f5d-878cbad4f435 -->

You need [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for `static` initializers, pass-by-value of references, and `StringBuilder`, [[languages/01-java/01-language/03-oop|03 — OOP]] for polymorphism when call sites are discussed, and [[languages/01-java/01-language/09-core-apis|09 — Core APIs]] for plain `javac`/`java` runs. Every programme here is plain `javac`/`java` only — no Maven, Gradle or project build anywhere in this section (those are section 03). Toolchain recorded on the authoring machine: Temurin OpenJDK `21.0.13` (`javac 21.0.13`); check yours the same way and record it, pin nothing.

After this lesson you will be able to:

1. Trace a class through loading, linking and initialization, and show parent delegation with a custom class loader.
2. Read a thousandths-of-a-second bytecode listing (`javap -c`) for small methods and say which instruction does the work.
3. Separate what ran from what is labelled reference: JIT tier lines and GC log lines you can reproduce, collector-tuning effects you cannot claim without measuring.
4. Name the runtime memory area an error belongs to — heap, stack or metaspace — before reaching for a flag.

Study route: class loading (Worked example 1), the stack filling up (Worked example 2), bytecode then JIT counting on one programme (Worked example 3), the GC log (Worked example 4), then the labelled collector and tuning reference.

## What the JVM is
<!-- bite: 098735d3-a150-4b14-92dc-d3042bebf6be -->

You have been writing `.java` files and compiling them with `javac`. But what actually runs the result? `javac` compiles `.java` → portable `.class` **bytecode**. The **JVM** loads that bytecode and executes it — interpreting at first, then JIT-compiling hot paths to native code. The JVM is the platform-specific piece; the bytecode is not. Three subsystems do the work: the **class loader**, the **runtime memory areas**, and the **execution engine** (interpreter + JIT + garbage collector). This lesson runs each piece that can run locally — a custom class loader, `javap`, `-XX:+PrintCompilation`, `-Xlog:gc` — and labels the rest (JIT tiering internals, collector algorithms, tuning-flag effects) as reference, at the originals' depth.

## Think of it like this
<!-- bite: b3e02cee-a1e9-43e4-9e68-5766f9b62f03 -->

Think of bytecode as recipe cards written in one simple universal shorthand, so any kitchen can read them. The JVM is the cook in each kitchen: the cook reads a card, does that one tiny step, keeps the current working plates on the counter right in front (the stack), and keeps shared ingredients in the big pantry behind (the heap). A second cook has a separate counter but shares the same pantry. After a while the cook notices the same cards get used again and again, and writes shortcuts in the cook's own fast handwriting — that is the JIT. And someone quietly throws away pantry items nobody can reach any more — that is the GC.

**Where the analogy stops working.** A real cook does not rewrite recipes mid-service, discard a shortcut that turns out wrong, or freeze every other cook in the kitchen to tidy the pantry. The JIT compiles, profiles and deoptimizes while the programme runs, and a stop-the-world GC pause really does freeze application threads. The counter and pantry are also not sized like furniture: overflow of the counter is a `StackOverflowError`, overflow of the pantry a heap `OutOfMemoryError`, and they are different failures.

## Where we stopped
<!-- bite: 61a3a641-f73d-461e-93e9-f04cfd6b03ef -->

Section 02 as written has no threaded project spine, and this lesson keeps that shape: standalone scratch programmes — `ClassLoadingCheck`, `StackCheck`, `HotLoop`, `GcCheck` — no project tree. The source split is preserved exactly: this lesson is **[reference]** — neither project profiled or tuned the JVM directly, so it is built from the roadmap.sh Java topics plus first principles, flagged reference, but it is the single most target-relevant file in the domain: a low-latency / high-throughput role screens hard on GC behavior, memory layout, and JIT warmup, and the batch pipeline's throughput story ([[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing]]) is ultimately a story about the JVM's allocation and GC behavior under load. Where a concept touches the pipeline, the connection is called out. Run status, honestly split: class-loading visibility, bytecode shape via `javap -c`, JIT compilation counting via `-XX:+PrintCompilation`, GC log lines via `-Xlog:gc` on a bounded programme, and the stack-overflow failure were compiled and run; JIT tiering internals, GC algorithm internals beyond what the flags emit, and tuning-flag effects not measured here are labelled reference in place.

## Terms used in the JVM
<!-- bite: 02aeee25-bb90-4b2d-a33c-46f893e657d2 -->

1. **Bytecode**: The portable instruction form inside a `.class` file — small numbered instructions (`iload_0`, `iadd`, `ireturn`) that the JVM executes or JIT-compiles. One Java method becomes a short list of them, which `javap -c` prints.
2. **Class loader**: The subsystem that finds a class's `.class` bytes and brings them into the JVM. Loaders form a parent chain — Bootstrap for core `java.*`, then Platform, then Application (your classpath) — and a loader asks its parent before trying itself.
3. **Linking and initialization**: The phases after loading. Linking is verification, preparation (static fields get default values) and resolution; initialization runs the static initializers, so a `static { }` block fires there, not at load time.
4. **Heap**: The shared runtime area holding every object and array. `new` allocates here, and the garbage collector manages this storage. Its overflow error is `OutOfMemoryError: Java heap space`.
5. **Stack**: The per-thread area holding one frame per method call — local variables and partial results for that call. Unbounded recursion fills it, giving `StackOverflowError`.

## Terms used in the JVM: continued
<!-- bite: ab788ea3-7545-4240-a5cc-094836b56d42 -->

6. **Metaspace**: The shared native-memory area holding class metadata since Java 8, when it replaced PermGen. Its overflow error is `OutOfMemoryError: Metaspace`.
7. **JIT compiler**: The just-in-time compiler inside the execution engine. The JVM interprets first while profiling counts executions; hot methods and loops are compiled to native code — tiered compilation uses a fast lightly-optimized tier (C1) for warmup, then an aggressively optimized tier (C2) for the hottest code.
8. **Garbage collector (GC) and GC roots**: The collector reclaims heap objects no longer reachable from any GC root — stack locals, static fields, active threads. Most objects die young, so the heap is generational: a frequently collected young generation and a rarely collected old generation. A collection that freezes application threads is a stop-the-world (STW) pause.
9. **Tuning flag**: A JVM command-line option such as `-Xmx4g` (max heap) or `-XX:+UseZGC` (choose a collector). Flags are recognised here; whether one helps a given workload is a measurement, not a memorised answer.

**Done when** each term can be pointed at in the listings below — the custom loader first, because it makes loading and initialization visible instead of asserted.

## Class loading
<!-- bite: 587d6466-7ed3-4722-9642-738f202a2c66 -->

Loading is lazy — a class is loaded the first time it's referenced, in three phases:

1. **Loading** — a class loader reads the `.class` bytes into memory.
2. **Linking** — *verification* (bytecode is well-formed and safe), *preparation* (static fields get default values), *resolution* (symbolic references resolved).
3. **Initialization** — static initializers and static field assignments run (this is when a `static { }` block from [[languages/01-java/01-language/02-fundamentals|Fundamentals]] fires).

## Class loading: parent delegation
<!-- bite: e263fcd9-f5fa-414f-af62-ff90b147fd3b -->

Class loaders form a **parent-delegation** hierarchy: Bootstrap (core `java.*`) → Platform → Application (your classpath). A loader asks its parent before trying itself, which prevents your code from shadowing `java.lang.String`. This is also where "jar hell" / `ClassNotFoundException` vs `NoClassDefFoundError` problems come from, and how app servers and plugin systems isolate code with custom loaders. Worked example 1 runs both halves: a custom loader asking for `java.lang.String` gets the bootstrap class back unchanged, and `Class.forName(name, false, loader)` loads a class without running its static block — loading and initialization visibly come apart.

## Class loading: `ClassNotFoundException` vs `NoClassDefFoundError`
<!-- bite: 14faceb8-c922-47dd-9e2f-206bbe4fcdfa -->

**Fragment — the distinction is taught here, the two-file failure is not run.** `ClassNotFoundException` is the checked exception a loader throws when it cannot find a class's bytes at all (the wrong classpath, a jar missing at runtime). `NoClassDefFoundError` is an error thrown later, when a class that was present at compile time is missing when the JVM tries to link or use it — class found by the compiler, absent at runtime, often after a jar change ("jar hell"). Naming which one you got tells you whether to fix the classpath that loads, or the classpath that links. No programme in this lesson manufactures the second failure; it needs a second jar and a classpath change, which belongs with the tooling material in section 03.

## Worked example 1: a custom loader, and loading without initializing
<!-- bite: 90e2cd09-2c85-4092-bc4a-784d001787c1 -->

**Step 1** — save as `ClassLoadingCheck.java`, compile with `javac -Xlint:all -d out ClassLoadingCheck.java`, run with `java -cp out ClassLoadingCheck`. Predict which lines print a static block, and which loader `String` reports, before running.

```java
public class ClassLoadingCheck {
    static class EagerInit {
        static { System.out.println("EagerInit static block ran"); }
    }
    static class LazyInit {
        static { System.out.println("LazyInit static block ran"); }
    }
    static class CustomLoader extends ClassLoader {
        CustomLoader(ClassLoader parent) { super(parent); }
    }
    static String loaderName(Class<?> c) {
        ClassLoader l = c.getClassLoader();
        return l == null ? "bootstrap (null)" : l.getName();
    }
    public static void main(String[] args) throws Exception {
        System.out.println("String loader=" + loaderName(String.class));
        System.out.println("Main class loader=" + loaderName(ClassLoadingCheck.class));
        ClassLoader custom = new CustomLoader(ClassLoadingCheck.class.getClassLoader());
        Class<?> stringViaCustom = Class.forName("java.lang.String", true, custom);
        System.out.println("String via custom loader is String=" + (stringViaCustom == String.class)
                + " its loader=" + loaderName(stringViaCustom));
        System.out.println("before loading EagerInit: no static block yet");
        Class.forName(EagerInit.class.getName(), false, ClassLoadingCheck.class.getClassLoader());
        System.out.println("EagerInit loaded but not initialised: still no static block above");
        Class.forName(EagerInit.class.getName(), true, ClassLoadingCheck.class.getClassLoader());
        System.out.println("after initialise=true for EagerInit");
        System.out.println("before LazyInit: no LazyInit block yet");
        Class.forName(LazyInit.class.getName(), true, ClassLoadingCheck.class.getClassLoader());
        System.out.println("after initialise=true for LazyInit");
    }
}
```

## Worked example 1: what it printed
<!-- bite: 1ce7557c-d6df-4ec3-99e7-7dde7d539a77 -->

It printed `String loader=bootstrap (null)` and `Main class loader=app` — the bootstrap loader has no Java `ClassLoader` object, so it reports `null`, while this programme's own classes come from the application loader. The custom loader did not get to shadow anything: `String via custom loader is String=true its loader=bootstrap (null)`, parent delegation measured, not asserted. Between `before loading EagerInit` and `EagerInit loaded but not initialised` no static block printed — `Class.forName(name, false, loader)` loaded and linked without initializing. Only `initialise=true` ran `EagerInit static block ran`, and the same held for `LazyInit`. Loading, linking and initialization are three separate events, and the run separates them.

**Done when** your run shows the same eleven lines in the same order, and you can say which argument of `Class.forName` kept the static block from firing.

## Runtime memory areas
<!-- bite: ae760ab1-5536-4160-b477-fb2f5cbb3eba -->

The JVM partitions memory into distinct regions — knowing which is which is the difference between diagnosing a `StackOverflowError` and an `OutOfMemoryError`:

| Region | Shared? | Holds | Overflow error |
|---|---|---|---|
| **Heap** | all threads | every object and array (`new` allocates here) | `OutOfMemoryError: Java heap space` |
| **Stack** | per thread | frames of local variables + partial results, one frame per method call | `StackOverflowError` (e.g. unbounded recursion) |
| **Metaspace** | all threads | class metadata (native memory, since Java 8 — replaced PermGen) | `OutOfMemoryError: Metaspace` |
| **PC register** | per thread | address of the current bytecode instruction | — |
| **Native method stack** | per thread | native (JNI) call frames | — |

The critical mental model: **objects live on the heap; references to them live on the stack** (or in other objects on the heap). A local variable `Transaction t` is a reference on the stack pointing at a `Transaction` object on the heap. This is exactly why Java is pass-by-value-of-the-reference ([[languages/01-java/01-language/02-fundamentals|Fundamentals]]) and why the heap is what garbage collection manages.

## Runtime memory areas: which error is which
<!-- bite: 6abbd488-3cca-41f7-996c-188204a2b582 -->

Each call pushes a frame on the calling thread's stack and pops it on return, so depth is stack usage: `depth=1`, `depth=2`, … is memory being consumed one frame at a time, while the heap barely moves. That is why the same programme can die with `StackOverflowError` while the heap is nearly empty — the areas fail independently. Worked example 2 fills the stack on purpose, with the error caught so the run ends cleanly and the last depth printed is visible. The number of frames that fit is this JVM's, at the default stack size, on this machine — a bigger `-Xss` fits more; the mechanism, not the count, is the claim.

## Worked example 2: the stack filling up (intentional failure)
<!-- bite: 06810782-2182-44de-84c9-4e8b4fa3189f -->

**Step 2** — save as `StackCheck.java` and run it. This programme is an intentional failure: unbounded recursion with no base case. Predict the shape — rising depths, then a caught `StackOverflowError` — and roughly how many lines that means before running.

```java
public class StackCheck {
    static int dive(int depth) {
        System.out.println("depth=" + depth);
        return dive(depth + 1) + 1;
    }
    public static void main(String[] args) {
        try {
            System.out.println("result=" + dive(1));
        } catch (StackOverflowError e) {
            System.out.println("caught StackOverflowError at depth beyond printed tail");
        }
    }
}
```

## Worked example 2: what it printed
<!-- bite: 35a338e5-16ef-4ade-b821-bef582944723 -->

On the authoring machine it printed `depth=1` rising through `depth=5653` in the extracted rerun, then `caught StackOverflowError at depth beyond printed tail` — thousands of frames on the default per-thread stack before the next call had nowhere to go (repeated runs on this machine stopped between roughly $5500$ and $5900$; the count moves run to run, the shape does not). Your last depth will differ with stack size and JDK; what must match is the shape: one line per frame (the stack growing), one caught error (the stack full), and no heap error anywhere. Left uncaught, the same recursion ends the thread with `StackOverflowError` instead of the catch line — stated here as the mechanism, measured above only in its caught form.

**Done when** your run shows rising depth lines ending in the caught error, and you can point at the area that filled (the stack, not the heap) and at the missing base case that caused it.

## Worked example 3: bytecode shape and JIT compilation lines
<!-- bite: 52383009-53ed-46bc-b2bd-27949b6c955d -->

**Step 3** — save as `HotLoop.java`, compile once, then run it two ways: plain, and with `-XX:+PrintCompilation`. The plain run's total is arithmetic you can check by hand; the flagged run prints one line per JIT compilation. Predict the total before running.

```java
public class HotLoop {
    static int add(int a, int b) { return a + b; }
    static long sumTo(int n) {
        long sum = 0;
        for (int i = 1; i <= n; i++) {
            sum += add(i, 1);
        }
        return sum;
    }
    public static void main(String[] args) {
        long total = 0;
        for (int round = 0; round < 200; round++) {
            total += sumTo(100000);
        }
        System.out.println("total=" + total);
    }
}
```

## Worked example 3: the bytecode shape, from `javap -c`
<!-- bite: f5903077-cf92-42e0-8041-03802d4bd167 -->

`javap -c -cp out HotLoop` disassembles the compiled class. Trimmed to the two methods that matter, the actual output on the authoring machine was:

```text
  static int add(int, int);
    Code:
       0: iload_0
       1: iload_1
       2: iadd
       3: ireturn

  static long sumTo(int);
    Code:
       0: lconst_0
       1: lstore_1
       2: iconst_1
       3: istore_3
       4: iload_3
       5: iload_0
       6: if_icmpgt     24
       9: lload_1
      10: iload_3
      11: iconst_1
      12: invokestatic  #7                  // Method add:(II)I
      15: i2l
      16: ladd
      17: lstore_1
      18: iinc          3, 1
      21: goto          4
      24: lload_1
      25: lreturn
```

Read it as the stack machine it is: `add` loads its two arguments (`iload_0`, `iload_1`), adds them (`iadd`), returns (`ireturn`) — four instructions, the whole method. In `sumTo`, offset $6$ (`if_icmpgt 24`) is the loop test jumping past the end, offsets $9$–$17$ are one iteration's work (accumulate `add(i, 1)`), offset $18$ (`iinc 3, 1`) is `i++`, and offset $21$ (`goto 4`) loops back. The constructor and `main` listings are trimmed here, not hidden: run `javap` yourself to see them whole.

## The JIT compiler
<!-- bite: 3aa3e631-b3b3-4cd2-9d5a-ea5eb91d9f31 -->

The JVM starts by **interpreting** bytecode, while a profiler counts how often each method and loop runs. Once something crosses a threshold ("hot"), the **JIT compiler** compiles it to optimized native code. **Tiered compilation** uses two: **C1** (fast to compile, lightly optimized) for quick warmup, then **C2** (slow to compile, aggressively optimized) for the hottest code. How the tiers profile, threshold and hand over is JVM internals beyond what the flags emit — **[reference]** at the original's depth; what the next bite runs is the observable residue: the compilation lines themselves.

## The JIT compiler: warmup, inlining and deoptimization
<!-- bite: d21553bc-3598-452b-a25e-ce5611f3b906 -->

The consequences that matter in practice:

- **Warmup** — a freshly started JVM runs *interpreted*, so the first thousands of requests are slower until C2 kicks in. Latency-sensitive services warm the JVM before taking traffic; benchmarks that don't discard warmup are lying (this is why JMH exists — [[languages/01-java/03-tooling/04-testing|Testing]]).
- **Inlining** — the JIT inlines small hot methods, erasing call overhead. It's why small getters and lambdas cost nothing in a hot loop, and why "clean, small methods" isn't a performance tax.
- **Speculative optimization + deoptimization** — C2 optimizes on assumptions (e.g. a call site always hits one implementation) and *deoptimizes* back to the interpreter if an assumption breaks. Megamorphic call sites (many implementations) inline poorly — relevant when polymorphism ([[languages/01-java/01-language/03-oop|OOP]]) sits in a hot path.

## The JIT compiler: compilation counting, run
<!-- bite: a72a319e-6d1d-4c5b-a784-fc53876c6d95 -->

Run Worked example 3 again as `java -XX:+PrintCompilation -cp out HotLoop`, keeping only this class's lines. The plain run printed `total=1000030000000` — check it in one operation per line in the worked problems below. The flagged run printed, trimmed to `HotLoop` lines (timestamps and the JVM's own library compilations omitted):

```text
HotLoop::add (4 bytes)        level 3, then level 4
HotLoop::sumTo @ 4 (26 bytes) level 3
HotLoop::sumTo (26 bytes)     level 4, then made not entrant
```

Same methods, compiled twice: a level-$3$ (C1) compilation for quick warmup, then a level-$4$ (C2) compilation for the hot code, with the earlier version marked made not entrant once superseded. That two-step shape, on this bounded loop, is measured. Why the thresholds sit where they do, and what C2 assumes while optimizing, stayed **[reference]** in the bite above — no flag here emits it.

**Done when** your plain run prints the same total, your flagged run shows both `add` and `sumTo` at level $3$ and then level $4$, and you can say which lines you trimmed and why.

## Garbage collection
<!-- bite: 39f50707-0a88-4b7c-a9b7-27c91a7f9675 -->

Java has no manual `free()` — the GC reclaims objects that are no longer **reachable** from any GC root (stack locals, static fields, active threads). The dominant design is the **generational hypothesis**: *most objects die young*. So the heap is split:

- **Young generation** (Eden + two Survivor spaces) — new objects. A **minor GC** collects it frequently and cheaply; survivors are copied between survivor spaces and aged.
- **Old / Tenured generation** — objects that survived enough minor GCs get *promoted* here. A **major/full GC** collects it, and is more expensive.

Most allocations are cheap (a bump-pointer in Eden) and most collections are cheap (minor GC of mostly-dead young objects). The expensive events are full GCs and long **stop-the-world (STW) pauses**, where application threads freeze while the collector works.

## Garbage collection: the collectors, and why the choice matters
<!-- bite: 95f58818-76b5-4d2c-a31a-399002284ff7 -->

| Collector | Optimizes for | STW pauses | Use when |
|---|---|---|---|
| **Serial** | simplicity, tiny heaps | long | single-core, small apps |
| **Parallel (Throughput)** | total throughput | long but infrequent | batch jobs where a pause is fine if total work/sec is maximized |
| **G1** (default since 11) | balanced, predictable pauses | medium, target-able (`-XX:MaxGCPauseMillis`) | most server apps |
| **ZGC / Shenandoah** | **ultra-low pause** (sub-millisecond, mostly concurrent) | very short, heap-size-independent | latency-critical services, large heaps |

This table *is* the low-latency conversation. A trading/market-data system cannot tolerate a 200ms full-GC pause, so it reaches for **ZGC or Shenandoah** (concurrent collectors that do almost all work without stopping application threads), tunes allocation rate down, and often moves hot data **off-heap** (via `ByteBuffer`/`Unmanaged` memory) to avoid GC entirely. Meanwhile the CSV batch pipeline ([[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing]]) is the *opposite* profile — it wants raw **throughput**, doesn't care about a pause here and there, so a throughput-oriented collector and large young gen (fewer promotions) suits it. **The right collector is workload-dependent; there's no universal best.** Pause shapes in this table are **[reference]** claims from the original notes: the GC-log run below measures G1 young pauses on a bounded programme, and no collector here was benchmarked.

## Garbage collection: allocation pressure — the lever you actually control
<!-- bite: 670a081a-b188-497d-9933-ff15b1d9e78e -->

You rarely tune the collector directly; you reduce how hard it has to work. Every object allocated is future GC work, so allocation rate drives pause frequency. This connects straight to the language notes:

- Building a `String` in a loop with `+` allocates a new object each iteration → `StringBuilder` instead ([[languages/01-java/01-language/02-fundamentals|Fundamentals]]).
- Boxing (`Integer` for every `int`) allocates; primitive-specialized types (`OptionalInt`, `IntStream`, primitive arrays) don't — the pipeline's `HashSet<Long>` of millions of boxed longs is real allocation pressure, which is exactly why a Bloom filter (a fixed bit array) is offered as the low-memory alternative in [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation]].
- Pre-sizing collections (`new ArrayList<>(n)`) avoids reallocation churn.

**Escape analysis** is the JIT optimization that rewards this: if the JIT proves an object never "escapes" a method (never stored where another thread/method could see it), it can allocate it on the stack or eliminate it entirely — zero GC cost. Writing allocation-light, locally-scoped code is what lets this fire. Escape analysis itself is **[reference]** here: no run in this lesson instruments it, and the GC programme below is written so its allocations genuinely reach the heap log.

## Worked example 4: the GC log on a bounded programme
<!-- bite: c2e1b06b-bd4a-4b52-85dc-3f68718990e9 -->

**Step 4** — save as `GcCheck.java`, compile with `javac -Xlint:all -d out GcCheck.java`, run as `java -Xlog:gc -Xms64m -Xmx128m -cp out GcCheck`. Most of the $200{,}000$ arrays are dropped at once; every $10{,}000$th iteration keeps a small string instead. Predict the kept count and what the log's heap numbers do before running.

```java
import java.util.ArrayList;
import java.util.List;
public class GcCheck {
    public static void main(String[] args) {
        List<String> kept = new ArrayList<>();
        for (int i = 0; i < 200000; i++) {
            byte[] dropped = new byte[1024];
            if (i % 10000 == 0) kept.add("kept-" + i);
            if (dropped.length == -1) System.out.println("unreachable");
        }
        System.out.println("kept=" + kept.size() + " first=" + kept.get(0) + " last=" + kept.get(kept.size() - 1));
        System.gc();
        System.out.println("after explicit gc kept=" + kept.size());
    }
}
```

## Worked example 4: the log lines
<!-- bite: f3db06a1-10c8-4d94-a9e8-1cd48fe0c800 -->

The log, trimmed to its GC lines with pause durations as printed on this machine (flags `-Xlog:gc -Xms64m -Xmx128m`, default G1), was:

```text
[0.002s][info][gc] Using G1
[0.059s][info][gc] GC(0) Pause Young (Normal) (G1 Evacuation Pause) 24M->1M(66M) 1.352ms
[0.073s][info][gc] GC(1) Pause Young (Normal) (G1 Evacuation Pause) 38M->1M(66M) 0.843ms
[0.110s][info][gc] GC(5) Pause Full (System.gc()) 31M->1M(64M) 3.561ms
```

Which lines were trimmed: the repeated young pauses between GC(1) and GC(5), with their own durations.

## Worked example 4: what the GC log printed
<!-- bite: 2040cbfb-bd4a-4b52-85dc-3f68718990e9 -->

The run's own lines were `kept=20 first=kept-0 last=kept-190000` and, after the explicit collection, `after explicit gc kept=20` — the dropped arrays changed nothing reachable, so twenty kept strings survived. Read the arrows in the log lines above: young pauses took the heap from $24$M and $38$M down to $1$M — nearly everything allocated was unreachable and reclaimed, for under a millisecond and a half each on this machine. The explicit `System.gc()` forced a full pause. Collector internals behind those lines are **[reference]**; the reachability verdict — $20$ kept, kept after collection — is measured.

**Done when** your run prints `kept=20`, your log shows young pauses shrinking the heap toward $1$M, and you can say why the kept strings are still there after `System.gc()` (reachable from `kept`, a GC root's list).

## Seeing the JVM pipeline
<!-- bite: 364890b5-cc77-46af-984c-490cfc6f8ae8 -->

The whole pipeline as one flow, from the runs above: `.class` bytes through loading and linking, initialization on first active use, interpretation that counts hot methods, a level-$3$ then level-$4$ JIT compilation, execution on heap and stack, and G1 young pauses reclaiming the unreachable. Measured shapes from the four runs; tiering and collector internals inside the boxes are the labelled reference of the bites above.

![The JVM pipeline pictured from the lesson runs: javac bytecode for add is iload iload iadd ireturn, a custom class loader still gets bootstrap String by parent delegation and load without initialize runs no static block, HotLoop compiles at level 3 then level 4 under PrintCompilation, and G1 young pauses shrink the heap from 38M to 1M while 20 kept objects survive](images/java-jvm-pipeline.svg)

## Tuning flags worth recognizing
<!-- bite: 60c50858-b8fa-4171-a74d-bbb6324ca3aa -->

```text
-Xms4g -Xmx4g            # initial and max heap — set equal in production to avoid resize pauses
-XX:+UseZGC              # pick the low-pause collector
-XX:MaxGCPauseMillis=50   # G1 pause target
-Xss1m                   # per-thread stack size
-XX:+HeapDumpOnOutOfMemoryError   # capture a heap dump when it OOMs
```

## Tuning flags worth recognizing: measure first
<!-- bite: f9b04363-aff0-4b8c-9410-7a5ec670e97b -->

You don't memorize these — you recognize them, and you reach for tooling to know what to change: **JFR (Java Flight Recorder)** + **JDK Mission Control** for low-overhead production profiling, **`jstat`/`jmap`/`jstack`** for quick heap/GC/thread snapshots, and **async-profiler** for allocation and CPU flame graphs. The senior instinct is *measure first* — diagnose from a GC log or a flight recording, don't guess at flags. On the authoring machine the flags above are recognised by JVM $21$ — `GcCheck` and `HotLoop` start under `-XX:+UseZGC`, `-XX:MaxGCPauseMillis=50`, `-Xss1m` and equal `-Xms`/`-Xmx` — but no effect of any flag was measured in this lesson: pause-targeting, resize-pause avoidance and collector choice remain **[reference]** guidance until a workload measures them.

## Why this file is the target's home turf
<!-- bite: bb682649-be02-41c5-ae1d-1813b74049fd -->

The original gap analysis flagged this domain as "silent on every topic a low-latency market-data firm would care about." This file is the direct answer: GC collector choice and pause behavior, off-heap vs on-heap, allocation pressure, JIT warmup, and escape analysis *are* the low-latency Java conversation. Pairing this with the lock-free/atomics material in [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] covers the two things such a role actually probes.

## The Java in this lesson
<!-- bite: 9a4437f6-0652-44f8-9293-d6064b20befb -->

1. **Class loading**: parent delegation measured — a custom loader asking for `java.lang.String` still got the bootstrap class (`String loader=bootstrap (null)`, application classes `app`); `Class.forName(name, false, loader)` loaded without initializing, and only `initialise=true` ran the static block. Loading, linking and initialization are separate events.
2. **Memory areas**: objects on the shared heap, references in per-thread stack frames; unbounded recursion filled the stack to a caught `StackOverflowError` (last depth $5653$ in the extracted rerun; the count varies run to run on this machine) — the heap was never the area that filled.
3. **Bytecode**: `javap -c` for `add` is `iload_0`, `iload_1`, `iadd`, `ireturn`; in `sumTo`, offset $6$ tests the loop, $18$ increments, $21$ loops back — a stack machine's four-instruction method and one loop iteration, quoted trimmed from actual output.

## The Java in this lesson: continued
<!-- bite: ffcc08d3-6a9f-4b5d-acb0-e515c88cc786 -->

4. **JIT**: `-XX:+PrintCompilation` on the bounded `HotLoop` showed `add` and `sumTo` compiled at level $3$ then level $4$ — C1 warmup, then C2 — with the plain total `1000030000000`. Tiering thresholds and speculative assumptions: labelled reference.
5. **GC**: `-Xlog:gc` under default G1 (`-Xms64m -Xmx128m`) showed young pauses shrinking $24$M→$1$M and $38$M→$1$M, while $20$ kept strings (of $200{,}000$ iterations) survived an explicit full GC — reachability measured; collector internals and tuning-flag effects labelled reference, flags recognised but unmeasured.
6. **Collectors and allocation**: the Serial/Parallel/G1/ZGC table and the allocation-pressure levers (`StringBuilder`, unboxed primitives, pre-sizing, escape analysis) are reference guidance at the originals' depth — workload-dependent, never a universal best.

## Common pitfalls and traps
<!-- bite: d1b913c7-9008-4ac5-9415-81238395d001 -->

1. **Reading loading as initialization.** A class can be loaded and linked with its static block never run — Worked example 1 separates them with one boolean argument. Debugging "why didn't my static block run" starts there, not with the classpath.
2. **Expecting a custom loader to shadow `java.*`.** Parent delegation answers first: the custom loader got bootstrap `String` back unchanged. Isolation between plugins works by loading *your* classes privately, not by replacing core classes.
3. **Diagnosing the wrong area.** Rising depth lines ending in `StackOverflowError` mean the stack filled; a heap that will not shrink means reachability. Same word "memory", different area, different fix — and `-Xss` moves only the first.
4. **Benchmarking cold.** A freshly started JVM interprets and warms through C1 before C2; timing the first runs measures warmup, not the code (that is what JMH discs warmup for, in the testing material).

## Common pitfalls and traps: continued
<!-- bite: a1b28cd5-b472-4e3d-9612-ab1105d59944 -->

5. **Tuning flags by folklore.** `-XX:MaxGCPauseMillis=50` on a batch pipeline, or ZGC on a tiny heap, optimizes a model of the workload, not the workload. These flags were recognised here and their effects labelled unmeasured — measure from a GC log or flight recording first.
6. **Allocating in the hot loop.** `String` concatenation in a loop, boxing every `int`, and unpre-sized collections are future GC work bought one object at a time; allocation rate, not collector cleverness, drives pause frequency on the pipeline shape.
7. **Assuming tier internals from compilation lines.** `PrintCompilation` shows *that* a method reached level $4$; thresholds, inlining decisions and deoptimization triggers are not in those lines. Quote the lines for the shape, label the internals reference.
8. **Confusing the two missing-class failures.** `ClassNotFoundException` (loader found no bytes) and `NoClassDefFoundError` (compiler saw it, runtime did not) point at different classpaths — reading the name correctly is half the diagnosis.

## Check your understanding
<!-- bite: 8d988e11-dc2b-421c-b038-14e26392dec4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b352f321" -->
   A local variable `Transaction t` points at a heap object. Where does the reference itself live?

   - [ ] On the heap, next to the object
   - [x] In a stack frame (or inside another heap object)
   - [ ] In metaspace, with class metadata

   <details><summary>Answer</summary>

   In a stack frame, or inside another heap object. Objects live on the heap; references to them live on the stack (or in other objects on the heap) — the mental model behind pass-by-value-of-the-reference, and behind the GC keeping `t`'s target alive as a reachable object.

   </details>

2. <!-- q: exact id="00b52fbb" answer="1000030000000" -->
   `HotLoop.main` runs $200$ rounds of `sumTo(100000)`, where `sumTo(n)` adds `add(i, 1)` for $i$ from $1$ to $n$. Type the printed total.

   <details><summary>Answer</summary>

   $1{,}000{,}030{,}000{,}000$. One step at a time, per round: $\sum_{i=1}^{100000} i = \frac{100000 \times 100001}{2} = 5{,}000{,}050{,}000$; the extra $1$ in each of the $100000$ additions adds $100000$, giving $5{,}000{,}150{,}000$ per round; times $200$ rounds is $\mathbf{1{,}000{,}030{,}000{,}000}$ — the run's `total=1000030000000` line.

   </details>

3. <!-- q: gap id="24858580" answers="bootstrap" -->
   In Worked example 1, `String.class.getClassLoader()` reports `null`, which the programme prints as the ___ loader.

   <details><summary>Answer</summary>

   Bootstrap. The bootstrap loader has no Java `ClassLoader` object, so `getClassLoader()` returns `null` for core classes like `String`, while the programme's own classes report the `app` loader — and a custom loader asking for `String` still receives that same bootstrap class by parent delegation.

   </details>

4. <!-- q: mcq id="7ebc3407" -->
   In the `javap -c` listing for `add`, which instruction sequence implements `return a + b;`?

   - [ ] `iconst_1`, `iinc`, `ireturn`
   - [x] `iload_0`, `iload_1`, `iadd`, `ireturn`
   - [ ] `aload_0`, `invokestatic`, `lreturn`

   <details><summary>Answer</summary>

   `iload_0`, `iload_1`, `iadd`, `ireturn`. The two arguments are loaded (offsets $0$, $1$), added (offset $2$), and returned (offset $3$): `add` is four instructions, and the disassembly quoted in the lesson preserves them in order.

   </details>

5. <!-- q: open id="b4c9c974" -->
   Why do latency-sensitive services warm the JVM before taking traffic, and what did `-XX:+PrintCompilation` show about where the slow start goes?

   <details><summary>Answer</summary>

   Model answer: a fresh JVM interprets bytecode while its profiler counts executions, so early requests run interpreted until hot methods are JIT-compiled — first through the fast C1 tier, then C2. The flagged run showed the shape on a bounded programme: `add` and `sumTo` each compiled at level $3$ and then level $4$, the earlier version made not entrant. Warming up moves that interpreted, lightly-compiled phase before real traffic arrives; benchmarking without discarding it measures warmup instead of the code.

   </details>

6. <!-- q: exact id="c1c706b2" answer="20" -->
   `GcCheck` keeps a string on every $10000$th of $200000$ iterations (`i % 10000 == 0`, starting at $i = 0$). Type the kept count the run printed.

   <details><summary>Answer</summary>

   $20$. One step at a time: kept iterations are $i = 0, 10000, 20000, \dots, 190000$; the count is $\frac{200000}{10000} = \mathbf{20}$ — the run's `kept=20` line, unchanged after the explicit GC because every kept string stays reachable from the list.

   </details>

## Check your understanding: worked problems
<!-- bite: e5b29907-a550-4a18-ac3b-726ca2a5e3b0 -->

1. <!-- q: exact id="aa662a4f" answer="65" -->
   `sumTo(10)` adds `add(i, 1)` for $i$ from $1$ to $10$. Type the result.

   <details><summary>Answer</summary>

   $65$. One step at a time: $\sum_{i=1}^{10} i = \frac{10 \times 11}{2} = 55$; the extra $1$ in each of the $10$ additions adds $10$; $55 + 10 = \mathbf{65}$.

   </details>

2. <!-- q: mcq id="61fb8065" -->
   A GC log line reads `Pause Young ... 38M->1M(66M)`. What does the arrow say?

   - [ ] The heap grew from $38$M to $1$M of free space to fill next
   - [x] A young collection reclaimed down to $1$M live — nearly everything allocated there was unreachable
   - [ ] The old generation was promoted into a $38$M region

   <details><summary>Answer</summary>

   Reclaimed down to $1$M live. Before the pause the heap held $38$M, after it $1$M: the $37$M difference was unreachable young objects (the dropped arrays in `GcCheck`), and only a sliver survived — the generational hypothesis, most objects die young, read straight off one log line.

   </details>

3. <!-- q: exact id="d089dde7" answer="10" -->
   A variant keeps a string on every $5000$th of $50000$ iterations, starting at iteration $0$ as in `GcCheck` (kept at $0, 5000, \dots, 45000$). Type the kept count.

   <details><summary>Answer</summary>

   $10$. One step at a time: kept iterations are $0, 5000, \dots, 45000$; the count is $\frac{50000}{5000} = \mathbf{10}$ — the same one-operation division that gave $20$ for $200000$ by $10000$ in the lesson run.

   </details>

4. <!-- q: open id="9464ec00" -->
   Two services: a CSV batch job scored on total records per minute, and a trading feed that cannot tolerate a $200$ ms pause. Using the collector table, which profile fits each, and what single sentence in the lesson governs both choices?

   <details><summary>Answer</summary>

   Model answer: the batch job fits the Parallel (Throughput) profile — long but infrequent pauses are acceptable if total work per second is maximized — while the trading feed fits ZGC/Shenandoah, whose pauses are very short and mostly concurrent, ideally with allocation rate tuned down and hot data off-heap. The governing sentence: the right collector is workload-dependent; there is no universal best. Both pause shapes are the table's reference claims — the lesson's measured log is G1 young pauses on a bounded programme, and a real choice is made by measuring each workload's own log.

   </details>

## Practice — independent task
<!-- bite: 3bf9d23a-9318-423f-a2bb-3c8410c4f590 -->

In your own scratch folder, plain `javac`/`java` only:

1. Write `LoaderCheck.java`: your own custom `ClassLoader` subclass asks for `java.lang.String` and for `java.util.ArrayList`; print whether each loaded class is the identical class object you already have, and each loader's name. Predict both verdicts before running.
2. Write `BytecodeCheck.java` with your own two small methods (one arithmetic, one with a loop counter). Compile it, run `javap -c` on it, and write down which offsets increment, test and return — then run it and check your reading against the printed result.
## Practice — independent task: continued
<!-- bite: ac85fdd5-f4b9-43c8-a390-e2afb44d8a7c -->

3. Write `GcLogCheck.java`: your own counts — $N$ dropped allocations and a kept item every $k$th iteration, with numbers of your choosing. Predict the kept count, run under `-Xlog:gc -Xms64m -Xmx128m`, and quote one young-pause line trimmed.
4. Re-run the lesson's `StackCheck` shape with `-Xss256k`: record the last depth printed and state, in a comment, why it differs from the default-stack run while the mechanism is unchanged.

**Done when** each programme compiles under `-Xlint:all` and runs to your predicted lines (or your comment records the difference and why), your `javap` reading matches your loop's printed result, your GC log line is quoted trimmed with the flags stated, and no flag effect is claimed anywhere beyond what your own run emitted.

## Tradeoffs, limits and extensions
<!-- bite: ce0efb38-3ebc-4f52-82db-78e10e9916c7 -->

Measured here, on Temurin $21$: class-loading separation and parent delegation, bytecode shape for two small methods, level-$3$-then-$4$ compilation counting on a bounded loop, G1 young-pause log lines with reachability verdicts, and a caught stack overflow. Labelled **[reference]**, at the originals' depth: JIT tiering thresholds and speculative optimization internals, escape analysis, collector algorithm internals and every pause figure in the collector table beyond the one G1 log, off-heap data layouts, and tuning-flag effects (the flags are recognised; none was measured). The tradeoff the lesson keeps returning to is the original's: collector choice is workload-dependent — throughput for the batch pipeline, pause shape for latency systems — and the senior move is measuring the workload's own log rather than importing another system's flags. Deeper profiling tooling (JFR recordings, async-profiler flame graphs) and build-time tooling belong to section 03; the two-file missing-class failure belongs with it too.

## Before moving on
<!-- bite: 4029e30b-bbd6-470e-adc7-9d027f0ee30b -->

The runtime under every earlier lesson is now visible: classes load lazily and initialize separately, hot code earns native compilations through two tiers, objects live on a heap whose unreachable contents the GC reclaims in young pauses measured above, and references ride per-thread stack frames that fill independently. What ran was run; what is labelled reference stayed labelled.

**Next:** [[languages/01-java/02-jvm-and-concurrency/02-concurrency|02 — Concurrency]] (section 02 — JVM & Concurrency). The memory areas are shared and per-thread at once — what one thread is guaranteed to see of another's writes is the memory model, and that is where threads begin.

## Related
<!-- bite: a13e338d-dfae-4532-8ec5-b90b7d6e0c63 -->
- [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] — the memory model and lock-free structures that run on top of this
- [[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|Virtual Threads]] — a runtime change built directly on the JVM's execution model
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — allocation and throughput in a real pipeline

## About this lesson
<!-- bite: cec28e23-bbdd-4b2c-b837-66f502148fe3 -->

- **Source:** **[reference]** — neither project profiled or tuned the JVM directly, so this is built from [roadmap.sh Java](https://roadmap.sh/java) plus first principles. It's flagged reference, but it's the **single most target-relevant file in the domain**: a low-latency / high-throughput role screens hard on GC behavior, memory layout, and JIT warmup, and the batch pipeline's throughput story ([[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing]]) is ultimately a story about the JVM's allocation and GC behavior under load. Where a concept touches the pipeline, the connection is called out. No threaded project spine is claimed for section 02 as written; the subject's project spine remains section 06, and the concurrency exercises beside the next lesson are linked there, not converted here.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine with `javac 21.0.13` / Temurin OpenJDK `21.0.13` (LTS), standard library only, each compiled warning-free with `javac -Xlint:all -d out <file>.java` and run as `java -cp out <Class>` — `ClassLoadingCheck` (bootstrap `null` loader for `String`, `app` for its own classes; custom loader received the identical bootstrap `String`; load-without-initialize ran no static block, `initialise=true` did), `StackCheck` (intentional failure: rising depths — last depth $5653$ in the extracted rerun, repeated runs between roughly $5500$ and $5900$ on this machine — then a caught `StackOverflowError`), `HotLoop` (plain `total=1000030000000`; `-XX:+PrintCompilation` level-$3$ then level-$4$ lines for `add` and `sumTo`; `javap -c` quoted trimmed to those two methods, constructor and `main` omitted and stated), and `GcCheck` (under `-Xlog:gc -Xms64m -Xmx128m`: G1 young pauses $24$M→$1$M and $38$M→$1$M quoted trimmed from six pauses, `kept=20` surviving an explicit `System.gc()` full pause). Flag recognition only, effects unmeasured: `-XX:+UseZGC`, `-XX:MaxGCPauseMillis=50`, `-Xss1m` and equal `-Xms`/`-Xmx` start the same programmes on this JDK. Labelled reference and **not** run as measured claims: JIT tiering thresholds, inlining/deoptimization internals and escape analysis, every collector pause figure beyond the G1 log above, off-heap layouts, the two-file `NoClassDefFoundError` failure, and all tuning-flag effects. The picture's numbers are asserted by `scripts/diagrams/java_course.py` from these runs, with measured shapes separated from the modelled/reference internals in the text.
- **Level:** Advanced (reference internals with measured shapes). **Covers:** class loading phases and parent delegation run through a custom loader; runtime memory areas and their distinct overflow errors, the stack error run on purpose; bytecode read through `javap -c`; JIT tiered compilation counted through `-XX:+PrintCompilation` with warmup, inlining and deoptimization as labelled reference; generational GC, the collector-choice table, allocation pressure and escape analysis, with G1 young pauses measured through `-Xlog:gc`; and tuning flags recognised but deliberately unmeasured, measure-first.
