---
id: cae2e1ac-09b2-414f-8bcd-f92134d8316e
kind: interview-bank
---

# Rust Interview Questions: Concurrency, Async and Unsafe

The third round is where ownership stops being a memory story and becomes a correctness story: what may cross a thread boundary, what waits cheaply, and what the one escape hatch actually permits. Each question links back to the note in [[languages/03-rust/index|the Rust course]] that teaches it.

## Concurrency

### Send and Sync from first principles
<!-- q: interview id="c9872cd6" level="intermediate" hot="2" -->

What do `Send` and `Sync` promise, and why does `Rc` have neither while `Arc` has both?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `Send`: safe to move to another thread — ownership crosses, the value keeps one owner, now elsewhere.
- `Sync`: safe to share by reference across threads — `T: Sync` exactly when `&T: Send`, so concurrent readers through shared references can exist only for `Sync` types.
- Both are auto-derived from a type's fields; the exceptions are the lesson: `Rc` is neither, `RefCell` is `Send` but not `Sync`, `Arc` and `Mutex` are both.
- `Rc`'s counter is a plain integer, so two threads bumping it race the count itself; `Arc`'s counter is atomic, which is the entire difference.
- `RefCell` can move — one thread owns the flag outright — but sharing `&RefCell<T>` lets two threads race the flag, so it is not `Sync`.
- The check is static and costs nothing at runtime: `spawn` refuses an `Rc`-capturing closure with E0277, and there is no race detector afterwards because there is nothing left to detect.

**Follow-up:** `Arc<RefCell<T>>` — the outer type is the threaded one. Why is the whole still refused at `spawn`?

**Detail worth adding:** Because `Arc<T>: Send` needs `T: Sync`, and the `RefCell` inside fails exactly that half — the error names `Sync` as the missing trait. Swapping the insides to a real synchronising type, `Mutex`, is the repair the refusal itself suggests ([[languages/03-rust/13-concurrency|note 13]]).

**Revise:** [[languages/03-rust/13-concurrency|Concurrency]].

</details>

### The scoped-threads guarantee
<!-- q: interview id="f3d6b4ef" level="intermediate" hot="2" -->

`thread::spawn` demands `move` and owned captures. How do scoped threads get away with plain borrows?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `spawn` must live with a thread that may outlive the spawning scope, so its closure needs a `'static` bound: everything captured is owned or lives forever.
- `thread::scope` joins every thread it spawned before returning — the scope cannot return, so the borrowed data cannot be moved, dropped or mutably changed while any borrower thread lives.
- The guarantee is what makes the borrow permitted: no clone, no `Arc`, no `move` of the data itself, just `&data` lent under a joining scope.
- After the scope, the data is plainly usable again — pushes, drops, moves — because every borrower is provably finished.
- The capstone prices its orders exactly this way: one scoped thread per order borrowing the slice, handles joined in spawn order for file order back.

```rust
use std::sync::mpsc;
fn main() {
    let dishes = vec!["jollof", "beans", "yam"];
    let mut got = Vec::new();
    std::thread::scope(|s| {
        let (tx, rx) = mpsc::channel();
        for d in &dishes { let tx = tx.clone(); s.spawn(move || { tx.send(*d).unwrap(); }); }
        drop(tx);
        for v in rx { got.push(v); }
    });
    got.sort(); println!("sorted {got:?}");   // sorted ["beans", "jollof", "yam"]
}
```

**Follow-up:** Two scoped threads each try `count += 1` on a borrowed counter. What stops them?

**Detail worth adding:** The borrow rule itself, E0499: each closure needs `&mut count`, and two live mutable borrows never coexist — scope or no scope. The data race the claim of [[languages/03-rust/13-concurrency|lesson 13]] defines — two accesses, a write, no synchronisation — cannot be assembled in the first place ([[languages/03-rust/13-concurrency|note 13]]).

**Revise:** [[languages/03-rust/13-concurrency|Concurrency]].

</details>

### mpsc closing rules
<!-- q: interview id="eac9ed0a" level="intermediate" hot="1" -->

A channel receiver loop hangs forever. What rule did it break — and what are the channel's two closing rules?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The receiver's `for` loop ends only when every sender has dropped — a clone in a finished thread drops at its end, but the original sender in the main thread keeps the channel open until it is dropped too.
- Forgetting `drop(tx)` after spawning is therefore a hang, not a subtle bug: the loop waits for a sender that will never send and never die.
- The mirror rule: dropping the receiver makes the next `send` an `Err` — the channel reports a gone receiver instead of writing into the void.
- Sending moves the value, so the sender provably cannot touch it afterwards — ownership makes the channel's handover airtight in a way a shared pointer never is.
- Arrival order is the scheduler's, unspecified across producers: collect first, sort or canonicalise, then print — the only order a reader is promised is the one the programme imposes.

**Follow-up:** With one producer, values arrive $1$ then $2$ with no sort. Why is that order suddenly guaranteed?

**Detail worth adding:** Because a single sender's sends are sequential — there is no race to reorder. The bounded `sync_channel(1)` programme in [[languages/03-rust/13-concurrency|lesson 13]] prints `1 2` every run for exactly that reason; three producers printing raw arrivals would print scheduling accidents ([[languages/03-rust/13-concurrency|note 13]]).

**Revise:** [[languages/03-rust/13-concurrency|Concurrency]].

</details>

### Arc<Mutex<T>> or channels
<!-- q: interview id="fee8b4fa" level="intermediate" hot="2" -->

Shared state between threads: when do you reach for `Arc<Mutex<T>>`, and when for a channel?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `Arc<Mutex<T>>` when the state is genuinely shared and mutable in place: the data lives inside the lock, so touching it without locking is unrepresentable — stricter than a comment saying "guarded by".
- The guard unlocks on drop, including by panic, and a panicked holder poisons the lock: later `lock()` calls return `Err` instead of a guard over possibly half-updated data, a signal production code must decide about rather than unwrap blindly.
- Channels when ownership should move: the value changes hands once, the sender provably loses access, and the receiver becomes the new owner — passing work, not sharing state.
- The choice test is the shape of the data's life: one shared counter many hands update is a lock; a priced order travelling from worker to reporter is a channel.
- Deadlock survives both: lock ordering across two locks is a discipline the type system cannot see, and `RwLock` earns its keep only when reads genuinely dominate — a workload judgement, profiled, not assumed.

**Follow-up:** Ten threads increment one `Arc<Mutex<u32>>` and every handle joins before the read. Type the final value.

**Detail worth adding:** $10$ — each increment lands exactly once under the guard, and the joins guarantee all ten ran before the read: $0 + 10 \times 1 = 10$. The same counting shape, with $4$ threads adding $25$ each, printed $100$ in [[languages/03-rust/13-concurrency|lesson 13]]'s shared-state programme ([[languages/03-rust/13-concurrency|note 13]]).

**Revise:** [[languages/03-rust/13-concurrency|Concurrency]].

</details>

## Async

### The poll model and the colouring line
<!-- q: interview id="e9d72e61" level="advanced" hot="2" -->

Creating a future runs nothing. Walk me through what happens when an executor polls it — and why `.await` in plain `main` is a compile error.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A future is a state machine that does nothing until polled: creation compiles the machine, the first poll starts it.
- Poll answers `Poll::Pending` — not ready, ask again after a wake — or `Poll::Ready(value)`, done with the output.
- The hand-driven trace runs Pending, Pending, Ready with $7$ on the third poll; a real runtime repolls only after the waker says progress is possible, where the hand loop promises to ask again itself and says so.
- `await` is syntax that exists only inside an async context: in plain `fn main` it is refused with E0728 — the function-colouring boundary at the entry point, which is why `#[tokio::main]` hands your async block to an executor.
- A future created and dropped unpolled never runs at all, and the compiler's unused-future warning names the exact lines where nothing happened.

```rust
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll, Waker};
struct Seven { polls: u32 }
impl Future for Seven {
    type Output = i32;
    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<i32> {
        self.polls += 1;
        if self.polls < 3 { Poll::Pending } else { Poll::Ready(7) }
    }
}
fn main() {
    let waker = Waker::noop();
    let mut cx = Context::from_waker(waker);
    let mut fut = Seven { polls: 0 };
    loop {
        match Pin::new(&mut fut).poll(&mut cx) {
            Poll::Pending => println!("Pending"),
            Poll::Ready(v) => { println!("Ready({v})"); break; }
        }
    }
}
```

**Follow-up:** `join!` runs two fetches concurrently but the programme still takes as long as the slower one. What did `join!` buy, and what buys parallelism instead?

**Detail worth adding:** Concurrency of waiting — both timers run during the overlap — while parallelism needs tasks actually spawned onto workers. [[languages/03-rust/14-async-and-tokio|Lesson 14]]'s trace separates the two deliberately, and holds a `std` mutex guard across an `await` up as the refusal that teaches shortening the critical section ([[languages/03-rust/14-async-and-tokio|note 14]]).

**Revise:** [[languages/03-rust/14-async-and-tokio|Async and Tokio]].

</details>

### Choosing a runtime, honestly
<!-- q: interview id="41f8f374" level="advanced" hot="1" -->

Which async runtime, and what would you say you actually verified about it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Rust defines the `Future` trait and `await` syntax but no loop to drive them — a runtime is a library choice, and tokio is the default most of the ecosystem assumes.
- The versions this subject's lessons ran, stated because outputs belong to versions: tokio $1.54.1$ with `features = ["full"]`, futures $0.3.34$, tokio-stream $0.1.19$ and async-trait $0.1.92$, all resolved offline from the local cargo cache.
- What was verified is narrower than the word "async" suggests: millisecond sleeps over a fixed price table, no network behaviour claimed anywhere in those programmes.
- `#[tokio::main]` builds the loop from tokio and blocks on your async block inside it — current-thread flavour for the sequential-versus-join traces, multi-thread where spawned tasks should spread across workers.
- The capstone checked the cache once more — tokio $1.54.1$ still resolving offline — and declined it: nothing in that pipeline waits, so threads borrow and join with no runtime at all. Choosing not to use the verified thing, for a stated reason, is part of the answer.

**Follow-up:** A spawned future holding a `std` mutex guard across an `await` is refused. Why, and what are the two repairs?

**Detail worth adding:** The guard is not `Send`, so a future holding it across a suspension point is not `Send`, and `spawn` requires `Send` whatever hosts it — [[languages/03-rust/13-concurrency|lesson 13]]'s boundary applied to a future. Shorten the critical section so no lock spans the await, or use tokio's own mutex where the span is genuine ([[languages/03-rust/14-async-and-tokio|note 14]]).

**Revise:** [[languages/03-rust/14-async-and-tokio|Async and Tokio]].

</details>

## Unsafe and FFI

### The five permissions
<!-- q: interview id="f8c577b3" level="advanced" hot="2" -->

Name the five things `unsafe` permits — and name what it pointedly does not switch off.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Dereference a raw pointer — creating one is safe, only the dereference is fenced.
- Call an unsafe function or method, including every FFI function: the caller promises the contracts the compiler cannot check.
- Access or modify a mutable static.
- Implement an unsafe trait, where the impl itself is the programmer's promise.
- Access fields of a union.
- Pointedly still enforced inside the block: ownership, borrowing, lifetimes and type checking. `unsafe` is five extra powers in a justified block, not Rust with the checker off — stepping outside the block is refused with E0133 at the exact crossing.

**Follow-up:** Why is creating a raw pointer safe while dereferencing it is not?

**Detail worth adding:** Because creation promises nothing — a raw pointer is just an address with no guarantees attached, and integers in a trench coat. The promise begins where the pointer is trusted to point at a live, aligned, correctly-typed value, which is the dereference ([[languages/03-rust/15-unsafe-and-ffi|note 15]]).

**Revise:** [[languages/03-rust/15-unsafe-and-ffi|Unsafe and FFI]].

</details>

### Soundness: the safe abstraction pattern
<!-- q: interview id="2510a8c8" level="advanced" hot="1" -->

How do you ship `unsafe` without shipping the danger? Walk me through a sound wrapper.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Confine the block: a small module whose public functions are safe to call, with every `unsafe` inside it and callers seeing ordinary signatures.
- Check the invariant in safe code at the boundary: [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s split asserts the midpoint is in bounds before the raw parts are built, so misuse is refused by safe checks before any block is reached.
- Record the reasoning in a safety comment inside the block — it is part of the pattern, not decoration: what is alive, what C or the raw parts may touch, and for how long.
- Keep the contracts of the unsafe pieces discharged at the call site that can prove them: the raw total ran only because the caller had just made the contract true.
- Breaking the promise is undefined behaviour as unforgiving as C's — the optimiser assumed it could not happen and generated code accordingly — which is why the check lives in safe code even though the block could skip it.

**Follow-up:** Two `&mut` slices built from overlapping raw ranges compile cleanly. What has gone wrong, and where should the proof have lived?

**Detail worth adding:** Aliasing — two live mutable references to the same bytes is undefined behaviour the moment both exist, and no compiler error will ever say so. The disjointness proof belongs in safe code before the block, with the ranges by construction non-overlapping; if the assert cannot carry it, the design needs restructuring before `unsafe` enters ([[languages/03-rust/15-unsafe-and-ffi|note 15]]).

**Revise:** [[languages/03-rust/15-unsafe-and-ffi|Unsafe and FFI]].

</details>

### FFI ownership across the boundary
<!-- q: interview id="6c94c629" level="advanced" hot="2" -->

Rust calls a C function with a price array and a dish name. Who owns what, at every moment?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The demo that ran whole: Rust built `bill_pricing.c` with `cc -fPIC`, archived it, and called `bill_total` — C summed the four prices to the same $3900$ Rust computes, and doubled values in place when handed a mutable pointer.
- The array's owner never changes: Rust's `Vec` stays alive in Rust for the call's whole duration, C reads the first `count` elements and keeps no pointer — the safety comment states exactly that span.
- Strings cross by a different contract: Rust's length-counted UTF-8 becomes a `CString` owning a NUL-terminated copy for the call, and anything C returns as `*const c_char` is borrowed as `CStr`, never owned — memory C allocated is freed by C's allocator, never Rust's.
- C has no `Result`: an unknown dish comes back as $-1$, and the wrapper's job is to respell that convention as `None` in exactly one place.
- Types must match exactly — the C long and C int spellings from the raw module, because C widths vary by platform — and `#[repr(C)]` is the layout agreement when a struct itself crosses, which this demo deliberately did not need.

```rust
let cents: Vec<c_long> = prices.iter().map(|p| *p as c_long).collect();
// SAFETY: `cents` is alive for the call, holds `prices.len()` values,
// and C only reads the first `count` of them and keeps no pointer.
let total = unsafe { bill_total(cents.as_ptr(), cents.len() as c_int) };
```

**Follow-up:** The build links only with `-fPIC`. Why is a linker flag part of an ownership story at all?

**Detail worth adding:** Because the boundary is an agreement in three systems at once — types, calling convention, and the linker's relocation rules — and the first build failed without position-independent code before Rust ever ran. The reverse direction ran too: a C driver calling the Rust staticlib's exported `bill_tip` printed $390$ for $3900$ at $10\%$, proving the symbol from the other side ([[languages/03-rust/15-unsafe-and-ffi|note 15]]).

**Revise:** [[languages/03-rust/15-unsafe-and-ffi|Unsafe and FFI]].

</details>

## Performance honesty

### Teach the measuring, not the slogan
<!-- q: interview id="846597e8" level="advanced" hot="2" -->

"Rust abstractions are zero-cost." How do you turn that slogan into a claim you are allowed to make?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Split mechanism from measurement: monomorphisation stamps specialised copies, the niche optimisation stores `Option<&T>` in exactly $8$ bytes like `&T` itself — those equivalences verify to the byte, by `size_of`, on the spot.
- For timings, assert equal work first, then time in a release build with `black_box` and a checksum — a debug build is fiction, measured at $4.7$ seconds against roughly a third of a second for the same loop.
- Report only held inequalities: clone against borrow held in every run — about $10170$ against $165$ ns/op in [[languages/03-rust/18-performance-and-zero-cost|lesson 18]]'s recorded run, re-measured in the capstone's bench — because each clone pays an allocation the borrow never makes.
- Same-band pairs earn no winner: iterator chain against hand loop traded places between sessions — $676$ against $557$ one run, the chain below the loop in earlier ones — and indexed against unchecked loops tied within noise, the bounds check already elided there.
- Below-resolution results are findings about the stopwatch, reported as such: generic and `dyn` calls both rounded under $1$ ns/op, so the vtable cost stands labelled modelled until a profile of a real workload measures it.

**Follow-up:** Your bench says the chain is $20\%$ slower than the loop, once. What do you do before quoting that anywhere?

**Detail worth adding:** Run it again — several times, across sessions if you can — and watch the direction. [[languages/03-rust/18-performance-and-zero-cost|Lesson 18]]'s chain-versus-loop pair flipped between sessions on one machine; quoting either direction as a law would be dressing noise as measurement, and the honest sentence is the band ([[languages/03-rust/18-performance-and-zero-cost|note 18]]).

**Revise:** [[languages/03-rust/18-performance-and-zero-cost|Performance and Zero-Cost Abstractions]].

</details>

## Related
- [[languages/03-rust/index|the Rust course]]
- [[languages/03-rust/interview/01-ownership-and-borrowing|Ownership and Borrowing]] — the first round
- [[languages/03-rust/interview/02-traits-errors-and-generics|Traits, Errors and Generics]] — where bounds become boundaries
- [[languages/03-rust/interview/index|Rust interview prep]]
- [[languages/03-rust/21-capstone-3-tests-measurement-and-handover|Capstone 3]] — the measured programme behind the performance answers

*Source: `[reference]` — assembled Dec 2026; every programme quoted was run on rustc 1.96.0, and the crate versions named are the ones those runs resolved offline.*
