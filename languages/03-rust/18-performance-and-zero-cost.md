---
id: 74aeb5e2-f127-428a-98cb-93a786c15971
---

# Performance and Zero-Cost Abstractions

**A zero-cost abstraction writes code conveniently yet runs as fast as the hand-written version — provable in places, measured everywhere else.**

## Before you start
<!-- bite: aea4811e-6188-4e33-84d3-62280a0ed0b1 -->

You need monomorphisation from [[languages/03-rust/10-generics-and-trait-bounds|10 — Generics and Trait Bounds]], iterator chains from [[languages/03-rust/11-collections-and-iterators|11 — Collections and Iterators]], `get_unchecked`'s contract from [[languages/03-rust/15-unsafe-and-ffi|15 — Unsafe and FFI]], and release profiles from [[languages/03-rust/16-modules-cargo-and-testing|16 — Modules, Cargo and Testing]]. You should be able to say what `cargo run --release` changes about optimisation. This lesson puts a stopwatch on the claims those lessons made: measured pairs on this machine, inequalities only where the runs earned them.

After this lesson you will be able to:

1. Say which Rust abstractions are zero-cost by mechanism, and which escape hatches (the `dyn` vtable, reference counts, allocations) are not free.
2. Refuse to benchmark a debug build, and show the size of that mistake from a measured pair.
3. Run a bounded timing harness with `black_box`, assert the two sides compute the same answer, and report only the inequalities the runs support.
4. Name the measured order of what to fix first on this workload: allocations, then locality, then the rest.

## What performance and zero-cost abstractions are
<!-- bite: 41215830-d802-4cf1-8def-900e768c5f45 -->

Rust is chosen for speed-critical work like game engines, browsers and payment systems, so its central performance promise matters enough to test: write the convenient version — an iterator chain, a generic function, an `Option` — and pay nothing for the convenience, because the compiler lowers it to the same machine code as the hand-written loop. Some of that promise is mechanism, provable from how the compiler works; some of it is folklore that turns out to depend on the workload. This lesson separates the two. Its worked examples are measured pairs, run in release builds on the bill's own shapes of work — totalling prices, handling dish names — and every extrapolation past those pairs is labelled as a model, not a result.

## Think of it like this
<!-- bite: 32b74c17-53ee-4348-826d-048379f6db32 -->

Think of a meal kit with everything pre-portioned. Good kit, and the omelette you cook from it is the same omelette as the one chopped from scratch — the box was convenience, not a different dish. Bad kit, pre-chopped into mush, and you pay in texture for every meal. The honest question is never "are kits free?" but "taste this one": cook both versions, time them, and check they are the same dish.

**Where the analogy stops working.** A meal kit's cost is visible in the output. The compiler's kit is invisible: two source shapes can lower to identical machine code, or to code a rounding error apart in speed, and neither fact can be seen in the source. That is why the tasting is a benchmark harness rather than an argument — and why the harness must first prove both plates are the same dish (equal totals) before comparing how long each took.

## Where we stopped
<!-- bite: f6ba5ef3-7017-45ad-bfb9-f8ad71630647 -->

`bill/` is the [[languages/03-rust/17-macros|lesson 17]] workspace — bill-core with its macro-generated price table, the thin app, the full suite green. `bill-experiments/` holds the experiment files, the C project and the derive workspace. This lesson adds no bill source change — the measured pass below found the bill's hot path already borrowed, not cloned — and adds three experiments instead: a debug-versus-release workload, a bench harness project measuring four pairs over bill-shaped data, and a size check for the niche optimisation.

## Terms used in this lesson
<!-- bite: 97074e6b-87b7-4ef1-abe6-ff90979ed3c6 -->

1. **Zero-cost abstraction**: A convenient, high-level way of writing code that compiles to the same machine code as the obvious hand-written version. You pay for what you use, and for what you use you could not hand-code better — where the compiler can prove that equivalence.
2. **Niche optimisation**: The compiler's trick of storing a tag inside a value that already has unused bit patterns — a null pointer, a zero — so `Option<&T>` costs no more space than `&T`, using null as `None`.
3. **Bounds check**: The runtime test on every indexed access that an index is in range, panicking when it is not. The optimiser elides it when it can prove the range from the code.
## Terms used in this lesson: continued
<!-- bite: 0f0fa1d1-2e7d-4481-8a24-f08356a64c9e -->

4. **Allocation**: Heap memory obtained at runtime, as `Vec`, `String` and `Box` do. Each allocation costs a call into the allocator and a later free; removing them from a hot loop usually beats any micro-optimisation.
5. **Dynamic dispatch**: Calling a method through a trait object (`dyn Trait`), which jumps through a vtable — a table of function pointers — per call, with no inlining. The flexible shape, and the one that is not free.
6. **Release profile**: Cargo's optimised build settings (`opt-level = 3`, inlining, overflow checks off). Benchmarks run there or the numbers are fiction; the debug profile exists for debuggability, not speed.

## The claim
<!-- bite: bc2f7ecd-bee8-41d2-acab-2f896079d498 -->

> *"What you don't use, you don't pay for. What you do use, you couldn't hand-code any better."* — Bjarne Stroustrup, inherited by Rust

Concretely, these compile to the same machine code as the obvious hand-written loop:

- Iterator chains — `v.iter().map(f).filter(g).sum()`
- Generics — monomorphised and inlined
- `Option<T>` — **niche optimisation** makes `Option<&T>` the same size as `&T`, using the null pointer as `None`
- Ownership and borrowing — entirely compile-time; no runtime representation at all
- `impl Trait` static dispatch
- Newtype wrappers — `struct Meters(f64)` is a `f64`

## The claim: what is not free
<!-- bite: 7eeeb39b-7f7e-4d76-942c-4e0b2625bede -->

The other side of the bargain, itemised. What is **not** free, despite occasional marketing:

- `dyn Trait` — a vtable indirection, no inlining
- `Rc`/`Arc` — refcount updates; `Arc`'s are atomic and genuinely cost
- `RefCell` — a runtime borrow flag check
- `Box` — a heap allocation
- Bounds checks — usually elided, not always
- `async` — a state machine, and a runtime to poll it

The honest version: the *abstractions* are free, the *escape hatches* are not. And "free" itself needs reading carefully: the mechanism (one state machine, one specialised copy, no tag byte) is provable, while the claim that two particular source shapes compile to *identical* speed on a *particular* workload is empirical. Worked example 2 measures the iterator claim as a pair; the niche claim is measured exactly, by size, in worked example 3.

## Where Rust actually wins
<!-- bite: b257f9ce-a89f-46ee-b1ab-ef54eb10bc04 -->

**No GC.** No pauses, no background collector, no tail-latency spikes. This is the biggest practical difference from [[languages/02-go/13-performance-and-runtime|Go]] and Java, and it's why Rust shows up in trading systems, databases and proxies.

**Memory layout control.** Structs are values, laid out contiguously. A `Vec<Point>` is one allocation of packed points, not an array of pointers to heap objects. Cache behaviour is often the whole story in hot code, and this is where it's decided.

**Aggressive optimisation from the aliasing rules.** `&mut T` is guaranteed unique, which lets LLVM optimise more than it can with C pointers.

**No runtime overhead at startup.** Static binary, no VM, no JIT warm-up.

## Where it doesn't
<!-- bite: 222825e5-d026-4568-bd71-508bdd233b27 -->

- **Compile times.** Slow, and it's the main day-to-day cost.
- **Allocation-heavy code with lots of `clone()`** — beginner Rust often clones its way past the borrow checker and ends up slower than the Go version.
- **`Arc<Mutex<T>>` under contention** — no better than any other language's locks.
- **Startup-dominated workloads** where the language never mattered.

## Build profiles first
<!-- bite: c5f1b42c-3f23-4cd4-81c7-b13622379177 -->

Before any code change:

```toml
# fragment — the release knobs, in the usual shape. The bench project below
# sets only opt-level = 3; the cost or gain of LTO here was not measured.
[profile.release]
opt-level = 3
lto = "fat"          # link-time optimisation across crates — often quoted at 10-20%
codegen-units = 1    # one unit = better optimisation, slower build
panic = "abort"      # smaller and slightly faster if you don't catch panics
strip = true
```

The $10$–$20\%$ figure for LTO is the widely quoted expectation, a model rather than a measurement from this lesson; worked example 1 measures the one profile change that is never in doubt.

**Never benchmark a debug build.** `cargo build` produces code that can be 10–100× slower — debug assertions on, no inlining, overflow checks everywhere. This is the single most common Rust benchmarking mistake and it produces wildly wrong conclusions.

## Worked example 1: debug against release, measured
<!-- bite: fcba87b7-9653-4cea-a80a-1bd10dc72ae8 -->

Save as `bill-experiments/work_check.rs` and build it twice from `bill-experiments/` — once plain, once optimised:

```bash
rustc --edition 2021 work_check.rs -o work_debug
rustc --edition 2021 -O work_check.rs -o work_release
./work_debug
./work_release
```

```rust
use std::hint::black_box;

fn main() {
    let start = std::time::Instant::now();
    let mut total: u64 = 0;
    for i in 0..400_000_000u64 {
        total = total.wrapping_add(i % 7);
    }
    println!(
        "work total {} in {:?}",
        black_box(total),
        start.elapsed()
    );
}
```

## Worked example 1: the pair
<!-- bite: c5bb640c-755a-4593-9cd7-b81475caa60c -->

```text
work total 1199999997 in 4.701202771s
work total 1199999997 in 327.642967ms
```

Same arithmetic, same answer $1199999997$ — the totals agree exactly, which is the same-dish check. The durations differ by more than an order of magnitude: the release run at roughly a third of a second against the debug run's $4.7$ seconds, a ratio of about fourteen to one on this workload and this machine. Repeated release runs printed $327$–$333$ ms; the exact milliseconds vary run to run, and the inequality release ≪ debug is the claim, not any one reading. One caveat lives in the code: `black_box(total)` is what stops the optimiser from deleting the whole loop as dead work and printing a meaningless instant — the same trap the harness below is built around.

## Measuring
<!-- bite: eeef515f-83a1-402e-9db8-bf76cfe15796 -->

```bash
# fragments — the standard tools, named honestly. On the machine this lesson
# was run on: criterion is not in the local crate cache, no nightly
# toolchain is installed (so libtest #[bench] cannot run), and flamegraph /
# cargo-bloat are not installed. The runnable substitute used below is a
# hand harness over std::time::Instant, printed whole.
cargo install cargo-criterion flamegraph cargo-bloat
```

**Criterion** — statistical benchmarking, the standard:

```rust
// fragment — the criterion spelling. Not run here (see above); the hand
// harness in worked example 2 is the measured substitute.
fn bench(c: &mut Criterion) {
    c.bench_function("parse", |b| {
        b.iter(|| parse(black_box(INPUT)))     // black_box stops the optimiser
    });
}
criterion_group!(benches, bench);
criterion_main!(benches);
```

```bash
# fragment — the criterion command, for when the tool is present.
cargo bench
```

## Measuring: reading criterion
<!-- bite: 2181ccc0-a629-4d54-a9a0-8867da6fe370 -->

What the readings mean once collected. Criterion runs many iterations, reports confidence intervals, and **compares against the previous run** — telling you "improved by 12% (p < 0.05)" rather than a number you have to eyeball.

## Measuring: guarding the work
<!-- bite: c7384d5b-0e44-43ca-a7bf-a203f16dc230 -->

One guard makes any of these numbers mean something. `black_box` is essential. Without it the optimiser sees a pure function whose result is discarded and deletes the whole thing, giving you a benchmark that measures nothing. The hand harness applies it to every timed call's result and accumulates a checksum, so the work cannot be deleted and the checksum proves both sides did the same work.

## Measuring: profiles and sizes
<!-- bite: 7788bb6e-1393-4802-a73a-73cc9ce16c20 -->

When a pair is not the question, the profile is. **Flamegraphs** — where time actually goes:

```bash
# fragments — not run in this lesson; named as the next tool when a profile,
# not a pair, is the question.
cargo flamegraph --bin myapp
perf record -g ./target/release/myapp && perf report
```

**Binary size and compile time:**

```bash
# fragments — likewise named, not run here.
cargo bloat --release --crates       # which dependency is 4MB?
cargo build --timings                # HTML report of what's slow to compile
```

## Worked example 2: four measured pairs over bill data
<!-- bite: ceff994b-715c-47ec-9a40-ee070a37bfec -->

A small project, because the pairs need a release build Cargo controls. `bill-experiments/bench-check/Cargo.toml`:

```toml
[package]
name = "bench-check"
version = "0.1.0"
edition = "2021"

[profile.release]
opt-level = 3
```

Save the programme as `bench-check/src/main.rs` and run `cargo run --release` from inside `bill-experiments/bench-check/`. Each pair first asserts the two sides agree, then times both with `black_box` over the results. The data is bill-shaped: a $1024$-element price list, dish names repeated $250$ times:

```rust
use std::fmt::Write as _;
use std::hint::black_box;
use std::time::Instant;

fn run_bench<F: FnMut() -> u64>(name: &str, iters: u32, mut f: F) {
    let check = f();
    let start = Instant::now();
    let mut acc: u64 = 0;
    for _ in 0..iters {
        acc = acc.wrapping_add(black_box(f()));
    }
    let elapsed = start.elapsed();
    println!(
        "{name}: {} ns/op over {iters} iterations (checksum {acc}, one-off check {check}, total {elapsed:?})",
        elapsed.as_nanos() / iters as u128
    );
}

trait Pricer {
    fn price(&self) -> u64;
}

struct Jollof;
impl Pricer for Jollof {
    fn price(&self) -> u64 {
        1500
    }
}

fn generic_price<T: Pricer>(item: &T) -> u64 {
    item.price()
}

fn main() {
    let prices: Vec<u64> = (0..1024).map(|i| (i as u64 % 7 + 1) * 300).collect();

    let iter_total: u64 = prices
        .iter()
        .filter(|p| **p > 1000)
        .map(|p| *p * 2)
        .sum();
    let loop_total: u64 = {
        let mut t = 0u64;
        for p in &prices {
            if *p > 1000 {
                t += *p * 2;
            }
        }
        t
    };
    assert_eq!(iter_total, loop_total);
    println!("chain and loop totals both {iter_total}");

    run_bench("iterator chain", 200_000, || {
        prices
            .iter()
            .filter(|p| **p > 1000)
            .map(|p| *p * 2)
            .sum()
    });
    run_bench("hand loop", 200_000, || {
        let mut t = 0u64;
        for p in &prices {
            if *p > 1000 {
                t += *p * 2;
            }
        }
        t
    });

    let plain_total: u64 = prices.iter().sum();
    let indexed_total: u64 = {
        let mut t = 0u64;
        for i in 0..prices.len() {
            t += prices[i];
        }
        t
    };
    assert_eq!(plain_total, indexed_total);
    println!("indexed totals both {plain_total}");

    run_bench("indexed loop", 200_000, || {
        let mut t = 0u64;
        for i in 0..prices.len() {
            t += prices[i];
        }
        t
    });
    run_bench("unchecked loop", 200_000, || {
        let mut t = 0u64;
        for i in 0..prices.len() {
            // SAFETY: i comes from 0..prices.len(), so it is in bounds.
            t += unsafe { *prices.get_unchecked(i) };
        }
        t
    });

    let dishes: Vec<&str> = ["jollof", "beans", "yam", "salad"].repeat(250);
    let cloned_len: u64 = dishes
        .iter()
        .map(|d| d.to_string())
        .map(|s| s.len() as u64)
        .sum();
    let borrowed_len: u64 = dishes.iter().map(|d| d.len() as u64).sum();
    assert_eq!(cloned_len, borrowed_len);
    println!("name lengths both {cloned_len}");

    run_bench("clone every name", 20_000, || {
        dishes.iter().map(|d| d.to_string().len() as u64).sum()
    });
    run_bench("borrow every name", 20_000, || {
        dishes.iter().map(|d| d.len() as u64).sum()
    });

    let jollof = Jollof;
    let dyn_jollof: &dyn Pricer = &jollof;
    run_bench("generic call", 1_000_000, || generic_price(&jollof));
    run_bench("dyn call", 1_000_000, || dyn_jollof.price());

    let mut report = String::new();
    for dish in ["jollof", "beans"] {
        write!(report, "{dish} ").unwrap();
    }
    println!("borrowed report: {report}");
}
```

## Worked example 2: one recorded run
<!-- bite: 00b918e2-75c7-4b6a-a204-3a89a4b78e4e -->

```text
chain and loop totals both 1927200
iterator chain: 676 ns/op over 200000 iterations (checksum 385440000000, one-off check 1927200, total 135.372424ms)
hand loop: 557 ns/op over 200000 iterations (checksum 385440000000, one-off check 1927200, total 111.409518ms)
indexed totals both 1227300
indexed loop: 104 ns/op over 200000 iterations (checksum 245460000000, one-off check 1227300, total 20.985044ms)
unchecked loop: 105 ns/op over 200000 iterations (checksum 245460000000, one-off check 1227300, total 21.128268ms)
name lengths both 4750
clone every name: 10170 ns/op over 20000 iterations (checksum 95000000, one-off check 4750, total 203.413793ms)
borrow every name: 165 ns/op over 20000 iterations (checksum 95000000, one-off check 4750, total 3.314223ms)
generic call: 0 ns/op over 1000000 iterations (checksum 1500000000, one-off check 1500, total 520.219µs)
dyn call: 0 ns/op over 1000000 iterations (checksum 1500000000, one-off check 1500, total 526.845µs)
borrowed report: jollof beans 
```

The checksums and one-off totals are exact: both sides of every pair computed the same value, $1927200$, $1227300$ and $4750$, or the asserts would have stopped the programme before any timing. The nanosecond readings are one run's, not constants of nature.

## Worked example 2: reading the pairs
<!-- bite: dedcabb8-e5d6-48be-aa9f-153724afaa5a -->

Timings move between runs; read them as bands, set against the exact checksums above.

**Chain against loop: same band, no winner.** In this recorded run the chain reads $676$ ns/op and the loop $557$; in earlier sessions on the same machine the chain read *below* the loop ($502$ against $535$, $588$ against $601$). The direction flips with machine state, so no inequality is claimed either way: the honest statement is that the two shapes land in the same band here, consistent with the mechanism claim (one inlined pass, no intermediate collection) and insufficient to rank them. Anyone quoting "iterators are exactly as fast as loops" from either side of this pair is quoting noise.

**Indexed against unchecked: the bounds check was already gone.** $104$ against $105$ ns/op in the recorded run, and the two readings tracked each other within a few percent in every session — sometimes the `prices[i]` side a hair below the `get_unchecked` side. On this workload the optimiser proved the range and elided the check, so the `unsafe` bought nothing measurable. That is the measured version of the claim section's "usually elided": true here, by measurement, and still a workload property rather than a law — a less provable index pattern is where the check survives and the pair must be re-run.

## Worked example 2: reading the pairs, continued
<!-- bite: 0696531b-84ad-4b25-82dd-19599afa2fdc -->

The remaining two pairs, where the verdicts differ. **Clone against borrow: the one inequality that never flickered.** Clone-every-name read between roughly $8500$ and $11600$ ns/op across runs; borrow-every-name read $164$–$231$. Clone ≫ borrow in every session, by a factor of roughly fifty at this workload, because each clone is a heap allocation and a copy where the borrow is a length read. This is the optimisation pass's one actionable finding — and it is why the bill itself needed no change: its report path already sums over `&str` dishes and never clones a name.

## Worked example 2: reading the pairs, finished
<!-- bite: f8fb216c-d096-4314-a539-d9e4316f523d -->

The last pair, and the pass's finish line. **Generic against dyn: below the stopwatch's resolution.** Both printed $0$ ns/op because the integer division rounds sub-nanosecond averages down, and the totals ($520$ µs against $527$ µs over a million calls) traded places between runs. At this call size there is no measurable difference to report. The vtable cost is real as a mechanism — an indirect jump that blocks inlining — and becomes measurable when the call is the bottleneck rather than a rounding error; here it is modelled, not measured, and the text says so rather than dressing noise as a result.

**Done when** the harness has run in release, every pair's totals assert equal before timing, the recorded run's four readings are understood as bands rather than constants, and the only inequalities carried away are the ones that held in every run: clone ≫ borrow, and release ≪ debug.
## Seeing the bench pairs
<!-- bite: 25a14e12-2b29-4c39-97f7-641dfb55c462 -->

The recorded run's pairs pictured, with their verdicts — equal bands where the direction flipped between sessions, and the one inequality that held every time:

![Four measured bench pairs from one recorded run pictured as bars: iterator chain 676 nanoseconds per operation against hand loop 557 with no winner claimed, indexed loop 104 against unchecked loop 105 tied, clone every name 10170 against borrow every name 165 with clone far slower in every run, and generic call against dyn call both under one nanosecond per operation with totals trading places](images/rust-bench-pairs.svg)

## Worked example 3: the niche, measured by size
<!-- bite: ac8f3279-9f4c-4c03-93e2-52ef80c9550e -->

Save as `bill-experiments/sizes_check.rs` and run it from `bill-experiments/` with `rustc --edition 2021 sizes_check.rs && ./sizes_check`. Some zero-cost claims are exact counts rather than timings, and `size_of` settles them:

```rust
use std::num::NonZeroU32;

#[allow(dead_code)]
struct Meters(f64);

fn main() {
    println!("f64 {}", std::mem::size_of::<f64>());
    println!("Meters {}", std::mem::size_of::<Meters>());
    println!("&i32 {}", std::mem::size_of::<&i32>());
    println!("Option<&i32> {}", std::mem::size_of::<Option<&i32>>());
    println!("Option<u32> {}", std::mem::size_of::<Option<u32>>());
    println!("NonZeroU32 {}", std::mem::size_of::<NonZeroU32>());
    println!("Option<NonZeroU32> {}", std::mem::size_of::<Option<NonZeroU32>>());
}
```

## Worked example 3: the readings
<!-- bite: 7b124ee9-323a-4399-bdad-e0b527e3f55f -->

The exact sizes, as printed:

```text
f64 8
Meters 8
&i32 8
Option<&i32> 8
Option<u32> 8
NonZeroU32 4
Option<NonZeroU32> 4
```

Three claims, three exact readings. The newtype `Meters` is $8$ bytes, exactly its inner `f64` — the wrapper is free in space as well as in operations. `Option<&i32>` is $8$ bytes, exactly a pointer: the null-validity niche absorbed the `None` tag, which is the niche optimisation from the claim section, verified rather than asserted. And the boundary of the trick shows in the neighbouring lines: `Option<u32>` needs $8$ bytes for a $4$-byte payload plus a tag, while `Option<NonZeroU32>` — a type with its own zero niche — fits back into $4$. The niche is not magic; it is a spare bit pattern, present for pointers and `NonZero` types, absent for plain integers.

## The things that actually matter
<!-- bite: d81412de-bb7b-46cf-a2ad-3e1d0452465f -->

In rough order of how often they're the answer:

**1. Allocations.** `String`, `Vec`, `Box`, and every `clone()`.

```rust
// fragments — the allocation moves. The clone-versus-borrow pair above is
// the measured version of the first and last lines.
let mut s = String::with_capacity(n);      // preallocate
let mut v = Vec::with_capacity(n);
fn f(s: &str)                               // borrow instead of taking String
v.extend(iter);                             // one reserve, not n pushes
```

Removing a `clone()` from a hot loop beats almost any micro-optimisation. Worked example 2 measured why: the clone side paid for a thousand allocations per pass where the borrow side paid for none.

## The things that actually matter: locality and collections
<!-- bite: 8d815adb-fcb1-4b35-818a-5840f5bf636a -->

Next in the order. **2. Cache locality.** `Vec<T>` over `Vec<Box<T>>`, `Vec<T>` over `LinkedList<T>` always. Struct-of-arrays over array-of-structs when you iterate one field.

**3. The right collection.** `HashMap`'s default SipHash is DoS-resistant, not fast — `rustc-hash`'s `FxHashMap` is substantially quicker for internal maps with trusted keys. (Named advice, not measured in this lesson: no `FxHashMap` run was made here.)

## The things that actually matter: continued
<!-- bite: 4110c2c9-7d51-4b55-bca4-d9956b9ef807 -->

The remaining three, in the same rough order.

**4. Avoid `dyn` in hot paths.** Prefer generics where it's on the critical path; the indirection blocks inlining. Worked example 2 found the cost below resolution at trivial call sizes — the advice stands for calls that dominate a profile, which is where a flamegraph, not a pair, earns its keep.

**5. `#[inline]` sparingly.** LLVM is good at this. `#[inline]` is a hint; `#[inline(always)]` is usually a mistake. It matters mainly for small functions *across crate boundaries*, where LLVM can't see the body without LTO.

**6. Bounds checks — measure before caring.** They're often elided when the optimiser can prove the range. Iterators avoid them entirely, which is another reason to prefer a chain over an indexed loop. `get_unchecked` is `unsafe` and rarely the real bottleneck — worked example 2's tie is the measured form of that sentence.

## Rules of thumb
<!-- bite: 09fe36fe-ea4b-44a2-8957-cb7a8d125a49 -->

1. **Release build, or the numbers are fiction.**
2. **Profile before optimising.** Rust's performance intuitions are wrong as often as anyone's.
3. **Allocations are usually the answer.**
4. **`clone()` freely while learning; grep for it later.** Correct-and-slow beats fighting the borrow checker for a week.
5. **`unsafe` is not a performance strategy.** Measure first — the win is often zero.
6. **Narrow your feature flags** if compile time is the pain. `tokio = ["full"]` is rarely what you need.
7. **Split into workspace crates** for parallel compilation.

## The honest summary
<!-- bite: d5bbb20d-0d36-4326-8c1f-445012b1bad4 -->

Rust is in the same performance class as C and C++, with predictable latency because there's no GC. But **badly-written Rust is not automatically fast** — a program that clones in a loop and boxes everything will lose to idiomatic Go.

What you reliably get is *predictability*: no pauses, no surprise allocations, and a memory profile you can reason about. That's usually worth more than raw throughput, and it's the actual reason infrastructure is being rewritten in it.

The measured pairs sharpen the predictability claim into something checkable: on the bill's workloads the convenient spellings (chain, indexed loop, generic call) landed in the same band as the manual ones, the niche claims verified to the byte, and the one expensive shape — allocation per element — cost fifty times its borrowed twin in every single run. Predictability, measured, looks like that: small surprises bounded, one big lever named.

## The Rust in this lesson
<!-- bite: e1b61091-c8fd-457e-bf89-88a32b6ffda8 -->

1. **Zero-cost is a mechanism claim first**: monomorphisation, inlining and niche optimisation make specific equivalences provable — `Option<&T>` the size of `&T`, a newtype the size of its inner — and those verify to the byte.
2. **The escape hatches are not free**: `dyn` vtable jumps, `Rc`/`Arc` refcount updates and heap allocations are real operations with real costs, modelled in the claim list and measurable when they dominate.
3. **Debug numbers are fiction**: the same loop read $4.7$ s unoptimised against $\approx 0.33$ s optimised on this machine — profile first, conclusions second.
## The Rust in this lesson: continued
<!-- bite: 6bcd9fd5-e691-40b0-8f1f-1f82f13c7d6d -->

4. **Measured pairs beat quoted laws**: iterator chain and hand loop traded places between sessions, indexed and `get_unchecked` tied within noise, and only clone-versus-borrow held an inequality in every run.
5. **`black_box` guards the measurement**: without it the optimiser deletes the work being timed; with it, checksums prove both sides did the same work before either side is timed.
6. **Resolution is part of the result**: two calls both rounding to $0$ ns/op is a finding about the stopwatch, and reporting it as one is what separates measurement from decoration.

## Common pitfalls and traps
<!-- bite: d5d25447-ec05-4445-850a-24372a6083fe -->

1. **Benchmarking a debug build.** The single most common Rust mistake: unoptimised timings with overflow checks and no inlining, conclusions drawn at $14\times$ off. `--release` first, always.
2. **Timing work the optimiser deleted.** A pure computation whose result is discarded is dead code, and the compiler removes it. `black_box` the result and accumulate a checksum, or the benchmark measures the empty loop.
3. **Quoting one run's nanoseconds as a constant.** Timings drift between sessions on the same machine — worked example 2's chain-versus-loop direction flipped. Report bands across runs, or inequalities that held in all of them.
## Common pitfalls and traps: continued
<!-- bite: 720bd1a9-ca80-495e-a9f9-f21db7c3beaf -->

4. **Using `unsafe` for a bounds check that was already elided.** `get_unchecked` tied the `prices[i]` loop on this workload and bought a proof obligation. Measure the pair before reaching for [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s tools.
5. **Cloning names, strings and vectors through hot paths.** The measured cost was roughly fifty times the borrowed twin at this workload. Borrow `&str` and `&[T]` at function boundaries; clone at the edges, deliberately.
6. **Presenting a modelled cost as a measured one.** The `dyn` vtable jump and the LTO percentage are mechanisms and expectations; until a pair on your workload measures them, say so. The labels are the honesty.

## Check your understanding
<!-- bite: 693b2f1f-299b-47a7-a340-7e29440d9f1a -->

Try each one before you open the answer.

1. <!-- q: exact id="9b2e7e7b" answer="8" accept="8|eight" -->
   `size_of::<Option<&i32>>()` on this machine, from worked example 3's run. Type the size in bytes.
   <details><summary>Answer</summary>

   $8$, exactly the size of `&i32` beside it in the same run — the niche optimisation absorbing the `None` tag into the null pointer pattern.

   </details>

2. <!-- q: mcq id="c7614c5a" -->
   Why does the bench harness pass every result through `black_box` and accumulate a checksum?
   - [ ] To make the timing loop run longer
   - [x] So the optimiser cannot delete the timed work as dead code, and the checksum proves both sides did equal work
   - [ ] Because `Instant::now()` requires it

   <details><summary>Answer</summary>

   A discarded pure computation is dead code and is removed entirely — the benchmark would time nothing. `black_box` makes the result opaque, and the equal checksums ($95000000$ on both clone sides) verify the same work before any timing is believed.

   </details>

3. <!-- q: gap id="9ff9b640" answers="release" accept="release" -->
   A benchmark run against a debug build produces numbers that are ___-build fiction; always time the ___ build.
   <details><summary>Answer</summary>

   Release, both blanks. The same loop measured $4.7$ s debug against $\approx 0.33$ s release — conclusions at that ratio are about the profile, not the code.

   </details>

4. <!-- q: exact id="d039b9bf" answer="4" accept="4|four" -->
   `Option<NonZeroU32>` measured $4$ bytes while `Option<u32>` measured $8$. Type the byte size of `NonZeroU32` itself.
   <details><summary>Answer</summary>

   $4$. The `NonZero` type carries its own zero niche, so the `Option` tag fits inside the same $4$ bytes — where plain `u32` has no spare pattern and pays a second word.

   </details>

5. <!-- q: mcq id="22e21501" -->
   The iterator chain read $676$ ns/op and the hand loop $557$ in one run; in earlier sessions the chain read below the loop. What is the honest report?
   - [ ] The loop is faster; chains cost $20\%$
   - [x] Same band, direction flips between sessions — no inequality claimed from this pair
   - [ ] The chain is faster; loops cost $20\%$

   <details><summary>Answer</summary>

   The band. Single-run readings that reverse across sessions are noise around equal cost, consistent with the mechanism claim and insufficient to rank the shapes — quoting either direction as a law would be dressing noise as measurement.

   </details>

6. <!-- q: open id="882bdfb8" -->
   In your own words: which of this lesson's costs are modelled rather than measured, and why does the distinction matter when quoting them?
   <details><summary>Answer</summary>

   Model answer: the `dyn` vtable jump (below resolution at trivial call sizes in worked example 2), the LTO percentage in the profile fragment, and the fortune of bounds checks on workloads less provable than the one measured. Quoting a model as a measurement lends it false precision — a reader acts on the number, changes code, and pays the `unsafe` or complexity cost for a benefit that was never on their workload.

   </details>

## Check your understanding: worked problems
<!-- bite: 5a2a9796-bc6e-41b7-98e3-a68e224a2ca8 -->

1. <!-- q: exact id="4cddfe54" answer="4750" accept="4750" -->
   ```rust
   let dishes: Vec<&str> = ["jollof", "beans", "yam", "salad"].repeat(250);
   let total: usize = dishes.iter().map(|d| d.len()).sum();
   ```
   Dish name lengths: jollof $6$, beans $5$, yam $3$, salad $5$. Type the total length sum.
   <details><summary>Answer</summary>

   $4750$. One kind at a time: per four dishes $6 + 5 + 3 + 5 = 19$, times $250$ repetitions: $19 \times 250 = 4750$ — the name-length both sides of the clone pair asserted equal.

   </details>

2. <!-- q: exact id="da4d8251" answer="165" accept="165" -->
   The recorded run reads clone-every-name at $10170$ ns/op and borrow-every-name at $165$ ns/op. Type the borrow side's reading in ns/op.
   <details><summary>Answer</summary>

   $165$ ns/op — the recorded run's borrow reading, against $10170$ on the clone side. The claim carried away is the inequality (clone ≫ borrow in every run), not either constant.

   </details>

3. <!-- q: exact id="06a80ded" answer="1227300" accept="1227300" -->
   ```rust
   let prices: Vec<u64> = (0..1024).map(|i| (i as u64 % 7 + 1) * 300).collect();
   let total: u64 = prices.iter().sum();
   println!("{total}");
   ```
   Type the printed total, given the harness asserted it equal to the `prices[i]` loop's $1227300$.
   <details><summary>Answer</summary>

   $1227300$. The pattern cycles $300, 600, \ldots, 2100$ with period $7$; over $1024$ elements the iterator sum and the `prices[i]` sum both landed on $1227300$, which is why the pair could be timed at all.

   </details>

4. <!-- q: mcq id="b730c52c" -->
   ```rust
   println!("Meters {}", std::mem::size_of::<Meters>());  // struct Meters(f64);
   println!("f64 {}", std::mem::size_of::<f64>());
   ```
   What did the run print?
   - [ ] $16$ and $8$ — the wrapper adds a word
   - [x] $8$ and $8$ — the newtype is exactly its inner value
   - [ ] $0$ and $8$ — the wrapper is erased

   <details><summary>Answer</summary>

   $8$ and $8$, measured in worked example 3. A transparent newtype adds no fields and no tag: same size, same operations, and the type safety is the only thing kept.

   </details>

## Practice — independent task
<!-- bite: d1f89033-32c9-4830-a626-de8e9fc3797d -->

In `bill-experiments/`, without looking back at the worked examples:

1. Run the bench harness three times and record the chain-versus-loop pair each time; state the band and whether the direction held.
2. Add a pair of your own: building the report `String` by repeated `push_str` of clones against one `write!` into a preallocated buffer, totals asserted equal first.
3. Print `size_of` for `Option<Box<i32>>` and `Option<(u64, u64)>` and explain each reading from the niche rule.
## Practice — independent task: continued
<!-- bite: 3316b0ba-5df2-486c-b25e-13e77ade4457 -->

4. Re-run the debug-versus-release workload and report both readings as a pair, with the workload stated.

**Done when** your three runs are recorded as a band with an honest verdict, your new pair's totals asserted equal before timing, both extra sizes are explained from the niche rule, and your profile pair reports the workload alongside the readings.

## Your project so far
<!-- bite: 25b49c33-87ff-4cc6-a390-cd9e64cd364a -->

```text
bill/
├── Cargo.toml                  ← lesson 16: workspace root, members core and app, resolver 2
├── core/
│   ├── Cargo.toml              ← lesson 16: the bill-core library package
│   ├── src/
│   │   ├── lib.rs              ← lesson 16: crate docs, modules menu and pricing, total_of re-export
│   │   ├── menu.rs             ← lesson 17: dish_table! generates price_of and is_known from one table
│   │   └── pricing.rs          ← lesson 16: totals, pub(crate) tip helper, panicking price, five unit tests and a doc example
│   └── tests/
│       └── report.rs           ← lesson 16: two integration tests against the public API alone
└── app/
    ├── Cargo.toml              ← lesson 16: the bill binary package, path dependency on bill-core, report-line feature
    └── src/
        └── main.rs             ← lesson 16: thin binary printing the report, one line behind the feature flag
```

## Your project so far: the experiments
<!-- bite: d8772a59-93e4-4377-b8bc-c7ba6095bbf0 -->

```text
bill-experiments/
├── bindings_types.rs           ← lesson 02 worked example 1: shadowing, overflow four ways, conversions, compound types
├── expressions.rs              ← lesson 02 worked example 2: if, match, block and loop as values, ranges, labelled break
├── strings_check.rs            ← lesson 02 worked example 3: owned String, borrowed slice, greet, UTF-8 counts
├── move_copy_drop.rs           ← lesson 03 worked example 1: clone, mem::take, Copy, reverse-order drops, explicit drop
├── functions_partial.rs        ← lesson 03 worked example 2: takes, gives, take-and-give-back, partial move, remove and take
├── nll_slices.rs               ← lesson 04 worked example 1: last-use borrows, text and vector slices, general signatures
├── four_patterns.rs            ← lesson 04 worked example 2: shorten, restructure, split fields and slices, clone-out last
├── longest_static.rs           ← lesson 05 worked example 1: shared label, first, the static bound, outlives wrapper, for-all bound
├── parser_check.rs             ← lesson 05 worked example 2: Parser<'a> borrowing the text, advancing, dropping only its handles
├── structs_tour.rs             ← lesson 06 worked example 1: all struct forms, shorthand, update move, four receivers
├── patterns_check.rs           ← lesson 06 worked example 2: ranges, guards, slice patterns, at-bindings, if let, let else, while let
├── combinators_check.rs        ← lesson 07 worked example 1: nested chain, lazy fallback counter, filter, ok_or, take and replace
├── propagate_check.rs          ← lesson 07 worked example 2: ? through run into a Result main, Error line, exit 1
├── err-thiserror/              ← lesson 08 worked example 1: the bill loader with thiserror generating Display, source and From
├── app-anyhow/                 ← lesson 08 worked example 2: port checks with anyhow context, bail, chains and a downcast
├── boxdyn_check.rs             ← lesson 08 worked example 3: the zero-dependency Box<dyn Error> version, exit 1 on stderr
├── status_check.rs             ← lesson 08 worked example 4: status_for mapping variants to 404, 400 and a logged generic 500
├── point_derives.rs            ← lesson 09 worked example 1: one derive line, Debug Clone Copy Eq Ord Hash Default exercised
├── wrapper_check.rs            ← lesson 09 newtype workaround: Display for Wrapper(Vec<String>) after the E0117 refusal
├── container_check.rs          ← lesson 09 worked example 2: associated Item, Loud supertrait, blanket Describe over Display
├── object_check.rs             ← lesson 09 worked example 3: Box<dyn Bad> refused with E0038, Self return named
├── bounds_check.rs             ← lesson 10 worked example 1: inline bounds, where clause, impl Trait, adder and iterator returns
├── closures_check.rs           ← lesson 10 worked example 2: Fn twice, FnMut counter, FnOnce dish, moving thread closure
├── const_check.rs              ← lesson 10 worked example 3: const sum stamps, Matrix, thin-wrapper read_orders, ?Sized, PhantomData
├── counter_check.rs            ← lesson 11 worked example 1: hand-written next, zip skip map filter sum, collect targets
├── lazy_check.rs               ← lesson 11 worked example 2: chain equals loop, call counter, windows, grouping, flatten
├── smart_check.rs              ← lesson 12 worked example 1: Box list sum, Rc counts, RefCell and Cell, OnceLock once
├── cycle_check.rs              ← lesson 12 worked example 2: Rc children, Weak parent, counts and drop order
├── mybox_check.rs              ← lesson 12 worked example 3: Deref wrapper, coercion call, guards released in scope order
├── threads_check.rs            ← lesson 13 worked example 1: spawn return, moved vector, scoped borrow, chunk subtotals
├── shared_check.rs             ← lesson 13 worked example 2: Arc<Mutex> counter, atomic counter, poisoned lock after panic
├── channel_check.rs            ← lesson 13 worked example 3: mpsc collect-and-sort, dropped receiver, bounded sync channel
├── poll_check.rs               ← lesson 14 worked example 1: hand-written Future polled Pending Pending Ready, async block poll
├── async-order/                ← lesson 14 worked example 2: sequential awaits against join on a current-thread runtime
├── async-traits/               ← lesson 14 worked example 3: native and boxed async traits, bounded stream, try_join_all
├── split_check.rs              ← lesson 15 worked example 1: safe split over raw parts, unsafe fn with its contract discharged
├── five_more.rs                ← lesson 15 worked example 2: mutable static, unsafe trait impl, union field, each fenced
├── bill-ffi/                   ← lesson 15 worked example 3: bill_pricing.c compiled by build.rs, called from Rust both ways
├── bill-export/                ← lesson 15 worked example 4: Rust staticlib exporting bill_tip, driven from C
├── deref_outside.rs            ← lesson 15 worked example 5: raw dereference outside a block, refused with E0133
├── call_outside.rs             ← lesson 15 worked example 5: unsafe fn called bare, refused with E0133
├── visibility_check.rs         ← lesson 16 worked example 1: pub, pub(crate) and private doors called from three places
├── private_fail.rs             ← lesson 16 worked example 2: private function named from outside, refused with E0603
├── bill_macros.rs              ← lesson 17 worked example 1: price_vec! repetitions over bill prices, hygiene printed both ways
├── impl_from_check.rs          ← lesson 17 worked example 2: impl_from! stamping two From impls, both conversions exercised
├── derive-check/               ← lesson 17 worked example 3: bill-describe proc-macro crate and describe-check using #[derive(Describe)]
├── hygiene_fail.rs             ← lesson 17 worked example 4: macro assigning a callers variable, refused with E0425
├── early_use.rs                ← lesson 17 worked example 4: macro_rules used above its definition, macro not found
├── work_check.rs               ← lesson 18 worked example 1: the same loop timed in debug and release builds
├── bench-check/                ← lesson 18 worked example 2: four measured pairs over bill data with black_box and checksums
└── sizes_check.rs              ← lesson 18 worked example 3: size_of readings settling the niche and newtype claims exactly
```

## Tradeoffs, limits and extensions
<!-- bite: 7b2acf65-22e0-4f06-8c4a-96f897e40284 -->

Measurement trades certainty about one machine and workload for local folklore generalised everywhere. The pairs here were run eight-plus times across sessions on one machine; the bands are honest for that machine and suggestive elsewhere, and the mechanisms (inlining, niches, allocation cost) are what travel. The hand harness is deliberately not Criterion: it reports raw readings without confidence intervals, which is enough to separate a fifty-fold allocation cost from a coin-flip band, and not enough to rank two shapes within noise — and the lesson's discipline is to say exactly that.

The honest boundary of this lesson is its workloads. A $1024$-element price list fits in cache, a million trivial calls round to zero, and no profile of a real programme with real input shapes was measured. What transfers is the method and the order of suspicion: allocations first, locality second, measured pairs before any `unsafe`, and labels on every claim that a pair did not earn.

## Before moving on
<!-- bite: 5acff839-3114-4c2a-bffa-4f3c8f168373 -->

The bill ends its lesson run measured as well as built: prices totalled by chain and loop in the same band, indices checked and unchecked tied, names borrowed fifty times cheaper than cloned, niches verified to the byte, generics and macros generating the code that the stopwatch then timed. The subject's conversion is now complete — [[languages/03-rust/01-installing-and-setting-up-rust|lesson 01]] to [[languages/03-rust/18-performance-and-zero-cost|lesson 18]], every complete programme run, every claim either measured, modelled with its label on, or corrected where the run disagreed — and the honest finish for a language subject is not another topic lesson. It is the beast-tier phase queued for Rust in [[languages/projects|the languages projects list]]: a capstone that assembles the whole bill thread into a finished build with the filling-in left to the learner, and an interview bank turning these eighteen lessons into answers said out loud. That phase is written next — [[languages/03-rust/19-capstone-1-the-orders-file|lesson 19]]–[[languages/03-rust/21-capstone-3-tests-measurement-and-handover|lesson 21]] and the interview bank — and saying what stays a gap is part of the conversion's honesty: the known gaps named on the subject's home (no `no_std`, no WebAssembly, `serde` only passing) stay gaps until a later phase fills them.

**Next:** [[languages/03-rust/19-capstone-1-the-orders-file|19 — Capstone 1]] — the beast-tier phase: a capstone that assembles the whole bill thread into a finished build with the filling-in left to the learner, then an interview bank turning these lessons into answers said out loud. The finish line is a built capstone and questions you can answer out loud, not another topic.

## Related
<!-- bite: a8d3e5d1-fede-451d-a9e8-457a51a6b059 -->
- [[languages/03-rust/11-collections-and-iterators|Collections and Iterators]] — the flagship zero-cost abstraction
- [[languages/03-rust/10-generics-and-trait-bounds|Generics]] — monomorphisation, and its compile-time cost
- [[languages/03-rust/15-unsafe-and-ffi|Unsafe and FFI]] — the last resort, after measuring
- [[languages/02-go/13-performance-and-runtime|Go: Performance and the Runtime]] — GC tuning, the other approach
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: c5b96c04-2ae3-488b-bed5-63d3d050790d -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0 — `work_check.rs` compiled plain and with `-O` (same total $1199999997$; debug $4.70$ s against release $\approx 0.33$ s, release readings $327$–$333$ ms across runs); the `bench-check` harness in a release build run repeatedly across sessions (the recorded run printed above; chain-versus-loop direction flipped between sessions so no winner is claimed, indexed-versus-unchecked tracked within noise, clone-every-name $8545$–$11563$ ns/op against borrow-every-name $164$–$231$ — clone ≫ borrow in every run — and generic-versus-dyn totals trading places below $1$ ns/op resolution); and `sizes_check.rs` printing the exact sizes quoted ($8$ for `f64`, `Meters`, `&i32`, `Option<&i32>` and `Option<u32>`; $4$ for `NonZeroU32` and `Option<NonZeroU32>`). Tooling verdicts, checked on this machine: only the stable toolchain is installed (no nightly, so libtest `#[bench]` cannot run), `criterion` is absent from the local cargo cache, and `flamegraph`/`cargo-bloat`/`cargo-expand` are not installed — hence the hand `Instant` harness with `black_box`, and Criterion/flamegraph/bloat kept as labelled fragments with no claimed output. Corrections and limits against the original text: the LTO $10$–$20\%$ figure is softened to a quoted expectation (not measured here); "compiles to the same machine code" claims are split into mechanism (modelled) and measured pairs (this lesson); the bounds-check elision claim is now backed by the `prices[i]`/unchecked tie on this workload and labelled a workload property; the `dyn` cost is reported as below this harness's resolution rather than measured; and the `FxHashMap` advice is carried as named, unmeasured guidance.
- **Level:** Advanced. **Covers:** What "zero-cost" actually claims, where Rust is genuinely fast, where it isn't, and how to measure instead of guess. `[reference]` material, run-verified as above; the `bill/` programme remains the learner project built inside these lessons, not production experience.
