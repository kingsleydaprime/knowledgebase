---
id: 63817849-bc7c-4693-ab92-2de9931e95bc
---

# Concurrency

**Concurrency is a program doing several things at once, often on several cores, with Rust checking the shared data before it runs.**

## Before you start
<!-- bite: 79e4a46d-9f27-4788-88a4-bd60c29410cd -->

You need borrowing from [[languages/03-rust/04-borrowing-and-references|04 — Borrowing and References]], the `'static` bound from [[languages/03-rust/05-lifetimes|05 — Lifetimes]], and the single-threaded shared shapes from [[languages/03-rust/12-smart-pointers-and-interior-mutability|12 — Smart Pointers and Interior Mutability]]: `Rc` counting owners it cannot share, `RefCell` checking borrows at runtime, and `Weak` handles that keep nothing alive. You should be able to say why an `Rc` may not cross into a thread. This lesson builds the threaded mirrors — `Arc`, `Mutex`, channels and atomics — and proves the boundary between what may cross and what may not.

After this lesson you will be able to:

1. State the three conditions a data race needs, and show which borrow rule makes the combination unwritable in safe code.
2. Spawn threads that return values, move owned data into them, and borrow local data safely inside a scope.
3. Say, for `Rc`, `Arc`, `RefCell` and `Mutex`, which of `Send` and `Sync` each has — and read the spawn refusal when one is missing.
4. Share a counter with `Arc<Mutex<T>>`, pass prices between threads over a channel, and print the results in an order that is actually guaranteed.

## What concurrency is
<!-- bite: 04fd0f25-1f69-435c-8f0f-1c104b55d985 -->

[[languages/03-rust/12-smart-pointers-and-interior-mutability|Lesson 12]] ended with one book, several owners, and a hard boundary: the counter underneath an `Rc` is a plain integer, so a second thread may not touch it. Concurrency is what happens when the second thread arrives anyway — a server answering many users at once, an app staying responsive while a file downloads, a report fetched dish by dish in parallel. The question is never whether the threads can run; it is what they share while they do. Rust's answer is the ownership rules of [[languages/03-rust/03-ownership|lesson 03]] and [[languages/03-rust/04-borrowing-and-references|lesson 04]] read across a boundary nobody drew for them: a value may move to another thread, or be shared by reference, only when the type system can see that no unsynchronised writing is possible.

## Think of it like this
<!-- bite: 28437573-d612-460f-884c-197d7038fce8 -->

Think of a kitchen with several cooks at separate stations. Each cook works a pan of their own — that work is a thread. When a cook needs peppers from the store shelf, they do not reach into another cook's pan: they pin a ticket on the pass and the store cook sets the peppers down where the ticket said. The shared order book stays in one place, and cooks take turns writing in it a line at a time.

**Where the analogy stops working.** Cooks can shout across the kitchen and settle an order between them; threads cannot — everything shared must be arranged before they start, through the types they carry with them. And where cooks finish in a human order the kitchen can see, threads finish in whatever order the scheduler chooses: arrival order at the pass is unspecified, which is why the programmes below collect results and sort before printing.

## Where we stopped
<!-- bite: 2be03980-dc3d-482a-8248-2017721ec851 -->

`bill/src/main.rs` holds the [[languages/03-rust/12-smart-pointers-and-interior-mutability|lesson 12]] programme: one `Rc<RefCell<...>>` bill book shared by the till and the kitchen, a `Cell` served counter, and a `Weak` handle watching the book die. `bill-experiments/` holds the smart-pointer, cycle and `Deref` programmes from [[languages/03-rust/12-smart-pointers-and-interior-mutability|lesson 12]]. This lesson rewrites `main.rs` as a threaded price report over the bill dishes — scoped fetches borrowed in, a spawned fetch moved in, a shared served counter, and prices arriving over a channel — and runs the thread, shared-state and channel experiments whole.

## Terms used in this lesson
<!-- bite: 44037783-3edb-4e7f-8949-892cbf61f06d -->

1. **Data race**: Two or more threads accessing the same memory at the same time, at least one of them writing, with no synchronisation between them. All three conditions together are what makes it a race; remove any one and the access is safe.
2. **`Send`**: The marker trait for a type that is safe to _move_ to another thread. `thread::spawn` requires its closure — and everything the closure captures — to be `Send`.
3. **`Sync`**: The marker trait for a type that is safe to _share by reference_ across threads. `T: Sync` exactly when `&T: Send`, so two threads may read through shared references only to `Sync` types.
## Terms used in this lesson: continued
<!-- bite: 79c1f532-d899-4420-86d5-1e2bb70309ec -->

4. **Scoped thread**: A thread spawned inside `thread::scope`, whose borrows of local data are guaranteed safe because the scope joins every thread it spawned before returning. The borrowing is permitted by the guarantee, not by any unsafe escape.
5. **Channel**: A one-way pipe between threads with a sending end and a receiving end. The standard channel is `mpsc` — multi-producer, single-consumer — and sending moves the value, so the sender cannot touch it afterwards.
6. **Poison**: The state of a `Mutex` whose guard was dropped during a panic. Later `lock()` calls return `Err` instead of a guard, signalling that the protected data may be half-updated.

## The claim
<!-- bite: b9cdd5b8-8af2-406d-8e86-ce338dea9398 -->

A **data race** requires three things: two or more threads accessing the same memory, at least one writing, with no synchronisation.

The borrow rule from [[languages/03-rust/04-borrowing-and-references|Borrowing]] — one mutable reference *or* any number of immutable ones — makes that unrepresentable. If a thread has `&mut T`, no other reference exists. If several threads have `&T`, nobody is writing. There is no way, in safe code, to hand two threads a writable path to the same memory without a synchronising type — `Mutex`, channel or atomic — standing between them, and those types synchronise by construction.

This wasn't the goal. Ownership was designed for memory management and turned out to solve data races for free, which is the most genuinely surprising result in the language's design.
## The claim: what fearless does not mean
<!-- bite: 98fd71cd-15e1-44b4-90e9-5aa587a084d9 -->

**Worth being precise:** Rust prevents *data races*, not *race conditions*. Two threads taking a lock in different orders still deadlocks; a logically wrong interleaving is still logically wrong. What's gone is the memory-corrupting kind, where the compiler and CPU reorder around unsynchronised access and produce nonsense. "Fearless" therefore names a narrower victory than the marketing suggests: the class of bugs where shared memory is silently corrupted under you. Ordering bugs, deadlock, and wrong-result interleavings all survive, and the rest of this lesson is about the discipline they still demand.

Contrast: [[languages/01-java/02-jvm-and-concurrency/index|Java]] and [[languages/02-go/07-concurrency-patterns|Go]] are memory-safe but will happily let two threads write one field. Go ships a *dynamic* race detector precisely because it can't check statically. In Rust the equivalent programme in safe code is a compile error — worked example 4 runs that refusal whole, and there is no detector to run afterwards because there is nothing left to detect.

## Threads
<!-- bite: c0d9951d-45a4-4ce8-a1d9-607062dc1446 -->

```rust
// fragment — spawn, return, join. Run whole in worked example 1.
use std::thread;

let handle = thread::spawn(|| {
    println!("from a thread");
    42
});
let result = handle.join().unwrap();     // waits; Result because the thread might panic
```

These are **OS threads**, 1:1 with the operating system's own threads, not green threads. Each one is far more expensive than a goroutine, and far cheaper than Java's threads used to be. For tens of thousands of concurrent tasks you want async instead. The next lesson takes that up.
## Threads: the move rule
<!-- bite: f4346ac3-9961-47f7-bfeb-238ad3f00b54 -->

```rust
// fragment — the mandatory move.
let data = vec![1, 2, 3];
thread::spawn(move || println!("{data:?}"));   // `move` is mandatory
```

`move` is required because the closure must own what it captures — the thread may outlive the spawning scope, so borrowing is unsound. This is the `F: 'static` bound from [[languages/03-rust/05-lifetimes|Lifetimes]] doing its job, and it's where beginners meet that bound for the first time: everything the closure uses must either be owned by the closure or live forever.
## Threads: scoped threads
<!-- bite: 003b4ff7-adac-4a1a-923b-38e728819040 -->

**Scoped threads** (Rust 1.63+) let you borrow safely, because the scope guarantees the threads finish first:

```rust
// fragment — the scope joins before returning. Run whole in worked example 1.
let mut data = vec![1, 2, 3];
thread::scope(|s| {
    s.spawn(|| println!("{:?}", &data));    // borrow is fine — scope joins before returning
});
data.push(4);
```

Inside the scope the threads may read `data` by reference freely — no clone, no `Arc`, no `move` — because the scope cannot return, and therefore `data` cannot be changed or dropped, until every spawned thread has been joined. After the scope, the push is legal again. That guarantee is what the bill programme's fetches borrow under.

## `Send` and `Sync`
<!-- bite: 59b09d6a-9b74-4d95-b14f-dad3c9907a8b -->

Two marker traits that encode thread safety in the type system:

- **`Send`** — safe to *move* to another thread
- **`Sync`** — safe to *share by reference* across threads (`T: Sync` ⟺ `&T: Send`)

Both are auto-derived: a type is `Send`/`Sync` if all its fields are. Almost everything is. The exceptions are what matter:

| Type | `Send` | `Sync` | Why |
|---|---|---|---|
| `Rc<T>` | ✗ | ✗ | non-atomic refcount would race |
| `Arc<T>` | ✓ | ✓ | atomic refcount |
| `RefCell<T>` | ✓ | ✗ | its borrow flag isn't atomic |
| `Mutex<T>` | ✓ | ✓ | that's the point |
| raw pointers | ✗ | ✗ | no guarantees available |

## `Send` and `Sync`: the spawn boundary
<!-- bite: a7b4ac47-4479-4d8a-a56c-b2a4e09b9223 -->

This is why `thread::spawn` requires `F: Send + 'static` — and why passing an `Rc` to a thread produces a compile error rather than a heisenbug. The check is entirely static and costs nothing at runtime. Worked example 4 runs the `Arc<RefCell<T>>` crossing, where the `Arc` is fine and the `RefCell` inside it is the missing `Sync`.

## `Arc<Mutex<T>>`
<!-- bite: f904de4f-0c55-43f5-971d-d0f816f09248 -->

The threaded mirror of `Rc<RefCell<T>>`:

```rust
// fragment — the counter shape. The form run whole is in the bill program and worked example 2.
use std::sync::{Arc, Mutex};

let counter = Arc::new(Mutex::new(0));
let mut handles = vec![];

for _ in 0..10 {
    let counter = Arc::clone(&counter);
    handles.push(thread::spawn(move || {
        let mut n = counter.lock().unwrap();   // blocks; returns a guard
        *n += 1;
    }));                                        // guard drops here → UNLOCKED
}
for h in handles { h.join().unwrap(); }
println!("{}", *counter.lock().unwrap());       // 10
```

Three things Rust gets right here that most languages don't:
## `Arc<Mutex<T>>`: data inside the lock
<!-- bite: 549cece9-0bb5-44b0-9287-49a1c3d2c280 -->

**The data is *inside* the mutex.** `Mutex<T>` owns `T`, so there is no way to touch the data without taking the lock. Compare Java, where `synchronized` and the field it protects are related only by convention and a comment.

## `Arc<Mutex<T>>`: the guard unlocks
<!-- bite: 1cceee49-1ecd-44f7-9de5-dbc78ae832c8 -->

**The guard unlocks on drop.** No `unlock()` to forget, no `finally` block. Exiting the scope — including by panic — releases it.

## `Arc<Mutex<T>>`: the poison signal
<!-- bite: 3b4e7d45-4857-4fce-9250-2d1dc7898ab7 -->

**`.lock()` returns a `Result`.** If a thread panicked while holding the lock, the mutex is *poisoned* and every later `lock()` returns `Err`. That's a deliberate signal that the protected data may be in a half-updated state. Most code `.unwrap()`s it; production code should think about it. Worked example 2 panics a worker mid-hold and prints the poison.
## `Arc<Mutex<T>>`: readers, writers, and what still goes wrong
<!-- bite: df2509a7-b87a-408b-802a-c54257d52915 -->

`RwLock<T>` allows many readers or one writer — worth it only when reads genuinely dominate, since it's slower than `Mutex` under contention. That is a workload judgement, not a measured claim of this lesson: no programme here benchmarks the two.

**Deadlock is still entirely possible.** Rust does not solve lock ordering. Take locks in a consistent order whenever more than one lock is involved; don't hold one across a suspension point in async code (the next lesson shows that refusal). The type system guarantees the data inside the lock cannot be raced; it says nothing about whether the locks will ever all be taken.

## Channels
<!-- bite: 965125b7-010c-4f24-b26f-5c36438cc8f6 -->

```rust
// fragment — the standard channel shape. Run whole in worked example 3.
use std::sync::mpsc;

let (tx, rx) = mpsc::channel();       // multi-producer, single-consumer

for i in 0..3 {
    let tx = tx.clone();
    thread::spawn(move || tx.send(i).unwrap());
}
drop(tx);                              // drop the original or rx never sees the end

for received in rx { println!("{received}"); }   // ends when all senders drop
```

The standard channel is **mpsc** — many senders, one receiver. The `crossbeam-channel` crate provides many-producer, many-consumer channels, `select!`, and better performance; it's the usual choice for real work, and no programme in this lesson depends on it.

## Channels: arrival order and ownership
<!-- bite: b592cb79-f143-4600-b353-08485fea01a1 -->

One correction to the shape above matters before it is run: the values arrive in whichever order the sending threads happen to run, which is unspecified. Printing them as they arrive makes the output order a scheduling accident. The programmes here collect everything first, sort, then print — the only order the reader is promised is the one the sort imposes.

Ownership makes channels safer than elsewhere: sending **moves** the value, so the sender provably cannot touch it afterwards. Go's channels pass the value but nothing stops you keeping a pointer to it.

## Atomics
<!-- bite: bbe3db28-318a-44dd-834d-5f00a4039758 -->

```rust
// fragment — a static atomic counter.
use std::sync::atomic::{AtomicUsize, Ordering};

static COUNTER: AtomicUsize = AtomicUsize::new(0);
COUNTER.fetch_add(1, Ordering::Relaxed);
COUNTER.load(Ordering::SeqCst);
```

Rust exposes the full C++11 memory model — `Relaxed`, `Acquire`, `Release`, `AcqRel`, `SeqCst`.

**Use `SeqCst` unless you can prove you need weaker.** The orderings are genuinely hard, the performance difference is usually irrelevant, and getting them wrong produces bugs that appear only on ARM under load. `Relaxed` is safe for a statistics counter nobody synchronises on — which is exactly the use worked example 2 makes of it, with `SeqCst` on the final read-back.

## `rayon` — parallelism for free
<!-- bite: 6e851b21-96c9-4890-9b50-6cffdb45b7e3 -->

The crate to reach for when the problem is data-parallel:

```rust
// fragment — reference spelling only. No rayon crate was available to run at authoring time, so this claims no output.
use rayon::prelude::*;

let sum: i64 = data.par_iter().map(|x| expensive(x)).sum();
data.par_sort();
```

Change `iter()` to `par_iter()` and it runs across a work-stealing thread pool. That this is *safe* — no possibility of a data race — is entirely down to `Send`/`Sync` bounds; the parallel iterator works only because the items and the closures can cross threads. In C++ the same one-word change is a coin flip.

Use it for CPU-bound work over collections. It does nothing useful for I/O-bound work; that's async. The standard-library equivalent of the same shape — scoped threads over chunks, collecting subtotals — runs whole in worked example 1, and that is the form this lesson verifies.

## Choosing a model
<!-- bite: d8247076-da32-4de2-aba2-59eea94ffb83 -->

| Workload | Use |
|---|---|
| CPU-bound, data-parallel | `rayon` |
| A few long-lived workers | `thread::spawn` |
| Borrowing local data in parallel | `thread::scope` |
| Shared mutable state | `Arc<Mutex<T>>` |
| Passing ownership between threads | channels |
| A counter or flag | atomics |
| Tens of thousands of I/O tasks | async (the next lesson) |

The rule of thumb that survives: **threads for CPU, async for I/O.** Mixing them is normal — `tokio::task::spawn_blocking` exists exactly for that boundary.

## The bill program now fetches in parallel
<!-- bite: 92c74a51-1046-4227-9c0c-fdbdf901336d -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. The price lookup is a fixed table standing in for a network fetch — no programme here touches a network — and every report is collected and sorted before it is printed, because arrival order is the scheduler's, not the programme's:

```rust
use std::sync::mpsc;
use std::sync::{Arc, Mutex};
use std::thread;

// A simulated price lookup: a fixed table, no network.
fn fetch_price(dish: &str) -> u32 {
    match dish {
        "jollof" => 1500,
        "beans" => 900,
        "yam" => 800,
        "salad" => 700,
        _ => 0,
    }
}

fn main() {
    let dishes = vec!["jollof", "beans", "yam", "salad"];

    let mut report: Vec<(&str, u32)> = Vec::new();
    thread::scope(|s| {
        let mut handles = Vec::new();
        for dish in &dishes {
            handles.push(s.spawn(move || (*dish, fetch_price(dish))));
        }
        for handle in handles {
            report.push(handle.join().unwrap());
        }
    });
    report.sort();
    println!("scoped report:");
    for (dish, price) in &report {
        println!("{dish} {price}");
    }
    let grand: u32 = report.iter().map(|(_, price)| *price).sum();
    println!("report total {grand}");

    let handle = thread::spawn(move || fetch_price("jollof"));
    println!("spawned fetch {}", handle.join().unwrap());

    let counter = Arc::new(Mutex::new(0u32));
    let mut handles = Vec::new();
    for _ in 0..10 {
        let counter = Arc::clone(&counter);
        handles.push(thread::spawn(move || {
            *counter.lock().unwrap() += 1;
        }));
    }
    for handle in handles {
        handle.join().unwrap();
    }
    println!("served counter {}", *counter.lock().unwrap());

    let (tx, rx) = mpsc::channel();
    for dish in ["jollof", "beans", "yam"] {
        let tx = tx.clone();
        thread::spawn(move || {
            tx.send((dish, fetch_price(dish))).unwrap();
        });
    }
    drop(tx);
    let mut received = Vec::new();
    for item in rx {
        received.push(item);
    }
    received.sort();
    println!("channel report sorted: {received:?}");
}
```

**Done when** the scoped report has printed beans, jollof, salad and yam in sorted order with a total of $3900$, the spawned fetch has answered $1500$, the served counter has reached $10$ after all ten joins, and the channel report has printed sorted — every line after a join or a sort, none of them in arrival order.

## Seeing the threads and the channel
<!-- bite: 305a78ca-c669-49f0-b412-8fa6933fffc1 -->

The topology pictured, from the programme above: borrowed fetches inside a scope, an owned fetch by `spawn`, ten clones around one counter, three producers sending by move to one receiver — and the two types refused at the boundary:

![The thread and channel topology pictured as scoped threads borrowing the dish list inside the scope and a spawned fetch moving its value in, ten Arc clones sharing one Mutex counter ending at 10, three channel producers sending prices by move to one receiver that sorts before printing, and Rc and RefCell refused at the spawn boundary with error E0277](images/rust-thread-channel.svg)

## Worked example 1: threads, moves and scopes
<!-- bite: 5845f952-f61c-4f06-8378-e8e886031a93 -->

Save as `bill-experiments/threads_check.rs` and run it from `bill-experiments/` with `rustc threads_check.rs && ./threads_check`. A spawned thread returning a value, a moved vector, a scoped borrow, and chunk subtotals gathered through handles:

```rust
use std::thread;

fn main() {
    let handle = thread::spawn(|| {
        println!("from a thread");
        42
    });
    println!("joined {}", handle.join().unwrap());

    let data = vec![1, 2, 3];
    let handle = thread::spawn(move || {
        println!("thread saw {data:?}");
        data.len()
    });
    println!("moved vec len {}", handle.join().unwrap());

    let mut data = vec![1, 2, 3];
    thread::scope(|s| {
        s.spawn(|| {
            println!("scoped borrow {data:?}");
        });
    });
    data.push(4);
    println!("after scope {data:?}");

    let nums = vec![10, 20, 30, 40, 50, 60];
    let mut parts = Vec::new();
    thread::scope(|s| {
        let mut handles = Vec::new();
        for chunk in nums.chunks(3) {
            handles.push(s.spawn(move || chunk.iter().sum::<i32>()));
        }
        for handle in handles {
            parts.push(handle.join().unwrap());
        }
    });
    println!("chunk subtotals {parts:?}");
    println!("chunk total {}", parts.iter().sum::<i32>());
}
```

## Worked example 1: the trace
<!-- bite: f1d0f3ef-0c00-4399-8d39-1963c26a4891 -->

```text
from a thread
joined 42
thread saw [1, 2, 3]
moved vec len 3
scoped borrow [1, 2, 3]
after scope [1, 2, 3, 4]
chunk subtotals [60, 150]
chunk total 210
```

The ordering of the first two lines is guaranteed, not lucky: the thread prints before it returns $42$, and `join` does not return until the thread has finished, so `joined 42` can only follow. The moved vector's thread owns its copy outright — the `'static` bound satisfied by the `move` — while the scoped borrow reads the original `data` in place, and only after the scope has joined does the `push(4)` land.

The chunk subtotals are the parallel-sum shape with the standard library alone. First chunk: $10 + 20 = 30$, then $30 + 30 = 60$. Second chunk: $40 + 50 = 90$, then $90 + 60 = 150$. The handles are joined in spawn order, so the vector is $[60, 150]$ by construction, and the grand total follows in one addition: $60 + 150 = 210$.
## Worked example 2: shared counters and poison
<!-- bite: 4ec48ec6-7273-4f4a-972a-3b4c910e794e -->

Save as `bill-experiments/shared_check.rs` and run it from `bill-experiments/` with `rustc shared_check.rs && ./shared_check`. Four threads through one `Arc<Mutex<T>>`, eight through one atomic, and one worker panicking while holding the lock:

```rust
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::thread;

static SERVED: AtomicUsize = AtomicUsize::new(0);

fn main() {
    let counter = Arc::new(Mutex::new(0u32));
    let mut handles = Vec::new();
    for _ in 0..4 {
        let counter = Arc::clone(&counter);
        handles.push(thread::spawn(move || {
            for _ in 0..25 {
                *counter.lock().unwrap() += 1;
            }
        }));
    }
    for handle in handles {
        handle.join().unwrap();
    }
    println!("mutex counter {}", *counter.lock().unwrap());

    let mut handles = Vec::new();
    for _ in 0..8 {
        handles.push(thread::spawn(move || {
            for _ in 0..250 {
                SERVED.fetch_add(1, Ordering::Relaxed);
            }
        }));
    }
    for handle in handles {
        handle.join().unwrap();
    }
    println!("atomic counter {}", SERVED.load(Ordering::SeqCst));

    let poisoned = Arc::new(Mutex::new(0));
    let worker_copy = Arc::clone(&poisoned);
    let worker = thread::spawn(move || {
        let _guard = worker_copy.lock().unwrap();
        panic!("worker failed while holding lock");
    });
    let _joined = worker.join();
    println!(
        "lock after panic is err (poisoned): {}",
        poisoned.lock().is_err()
    );
}
```

## Worked example 2: the trace
<!-- bite: bf29f0ad-1a01-4ae7-88f7-59f81ccf229e -->

```text
mutex counter 100
atomic counter 2000
lock after panic is err (poisoned): true
```

```text
thread '<unnamed>' panicked at shared_check.rs:40:9:
worker failed while holding lock
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

## Worked example 2: reading the trace
<!-- bite: 1c3aaa44-0008-4d38-8e66-42842b407af0 -->

The second block is the worker's own panic on the error stream, quoted trimmed — the main thread's three stdout lines are the programme's result. The mutex counter is exact by construction: $4$ threads each add $25$, and $4 \times 25 = 100$, because the lock serialises every increment and the joins happen before the read. The atomic counter reaches $8 \times 250 = 2000$ by the same counting, with `fetch_add` doing the serialisation inside the instruction instead of in a lock. These totals are deterministic after the joins — nothing here depends on timing, and repeated runs print the same three lines every time.

The last line is the `Err` half of `.lock()` earning its keep. The worker panicked with its guard live; unwinding dropped the guard and poisoned the mutex, so the main thread's `lock()` after the join returns `Err` rather than a guard over possibly half-updated data. `.unwrap()` would turn that signal into a second panic; production code decides whether the data is still usable.
## Worked example 3: channels collected and sorted
<!-- bite: ce020510-8d2d-46a7-bbc4-78e6a27663c5 -->

Save as `bill-experiments/channel_check.rs` and run it from `bill-experiments/` with `rustc channel_check.rs && ./channel_check`. Three producers into one receiver, a send into a dropped receiver, and a bounded channel from a single producer:

```rust
use std::sync::mpsc;
use std::thread;

fn main() {
    let (tx, rx) = mpsc::channel();
    for i in 0..3 {
        let tx = tx.clone();
        thread::spawn(move || {
            tx.send(i).unwrap();
        });
    }
    drop(tx);
    let mut got = Vec::new();
    for value in rx {
        got.push(value);
    }
    got.sort();
    println!("received sorted {got:?}");

    let (tx, rx) = mpsc::channel::<&str>();
    drop(rx);
    println!("send with no receiver is err: {}", tx.send("jollof").is_err());

    let (tx, rx) = mpsc::sync_channel(1);
    let handle = thread::spawn(move || {
        tx.send(1).unwrap();
        tx.send(2).unwrap();
    });
    println!("sync received {} {}", rx.recv().unwrap(), rx.recv().unwrap());
    handle.join().unwrap();
}
```

## Worked example 3: the trace
<!-- bite: 9e89346d-e750-46e4-9c63-f1a16f2440c9 -->

```text
received sorted [0, 1, 2]
send with no receiver is err: true
sync received 1 2
```

The first line is sorted on purpose. The three producers race, so the receiver's arrival order can be any permutation of $0, 1, 2$ — collecting into a vector and sorting turns that race into a guarantee a reader can check. (Repeated runs of this programme print the identical line every time, precisely because the sort erases the scheduling.)

Dropping the receiver makes the next `send` an `Err` — the channel reports a gone receiver instead of writing into the void. The bounded `sync_channel(1)` from one producer is the exception that proves the ordering rule: a single sender's values arrive in send order, $1$ then $2$, because there is no race to sort away.

## Worked example 4: the refusals
<!-- bite: 8839d8fe-d883-4d0f-ac84-41012997030e -->

Three complete programmes, each an **intentional failure**. First, the data race attempted in safe code: one counter, two scoped threads, each adding $1$. Save as `bill-experiments/double_mut_scope.rs` and run `rustc double_mut_scope.rs` from `bill-experiments/`:

```rust
use std::thread;

fn main() {
    let mut count = 0;
    thread::scope(|s| {
        s.spawn(|| count += 1);
        s.spawn(|| count += 1);
    });
    println!("{count}");
}
```

```text
error[E0499]: cannot borrow `count` as mutable more than once at a time
 --> double_mut_scope.rs:7:17
  |
6 |         s.spawn(|| count += 1);
  |         ----------------------
  |         |       first mutable borrow occurs here
7 |         s.spawn(|| count += 1);
  |                 ^^ ----- second borrow occurs due to use of `count` in closure
```

## Worked example 4: the two mutable borrows
<!-- bite: 3d4426f3-ad2a-4240-9d18-1c72a54b0cb0 -->

Second, the same rule without any threads at all. Save as `bill-experiments/two_mut.rs` and run `rustc two_mut.rs` from `bill-experiments/`. This programme is also an **intentional failure**:

```rust
fn main() {
    let mut dish = String::from("jollof");
    let a = &mut dish;
    let b = &mut dish;
    println!("{a}{b}");
}
```

```text
error[E0499]: cannot borrow `dish` as mutable more than once at a time
 --> two_mut.rs:4:13
  |
3 |     let a = &mut dish;
  |             --------- first mutable borrow occurs here
4 |     let b = &mut dish;
  |             ^^^^^^^^^ second mutable borrow occurs here
5 |     println!("{a}{b}");
  |                - first borrow later used here
```

## Worked example 4: the RefCell crossing refusal
<!-- bite: 9e86bc18-2aea-4280-b4be-c2d7165c45c4 -->

Third, the single-threaded interior mutability sent across the boundary. Save as `bill-experiments/arc_refcell_thread.rs` and run `rustc arc_refcell_thread.rs` from `bill-experiments/`. This programme is also an **intentional failure**:

```rust
use std::cell::RefCell;
use std::sync::Arc;

fn main() {
    let shared = Arc::new(RefCell::new(0));
    let handle = std::thread::spawn(move || println!("{}", shared.borrow()));
    handle.join().unwrap();
}
```

```text
error[E0277]: `RefCell<i32>` cannot be shared between threads safely
 --> arc_refcell_thread.rs:6:37
  |
6 |     let handle = std::thread::spawn(move || println!("{}", shared.borrow()));
  |                  ------------------ ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ `RefCell<i32>` cannot be shared between threads safely
  |
  = help: the trait `Sync` is not implemented for `RefCell<i32>`
  = note: required for `Arc<RefCell<i32>>` to implement `Send`
```

## Worked example 4: reading the three refusals
<!-- bite: 4b15016c-0a02-4172-ad78-f35de63ae6ec -->

The two E0499s are one rule photographed twice. In the scoped programme the rule is doing concurrency work: the scope would happily lend `count` to both threads, except that `+= 1` needs `&mut count` from each, and two live mutable borrows are never writable — so the race conditions the claim section defined (two accesses, one write, no synchronisation) cannot be assembled in the first place. The unthreaded programme shows the rule is older than threads: it was about references all along, and threads merely inherit it.

E0277 is the boundary table enforced at a call. The `Arc` around the `RefCell` is the threaded counting type and crosses fine; the type inside it is not `Sync`, so the `Arc` as a whole is not `Send`, and `spawn` refuses the closure. The repair the error itself suggests — a real synchronising type inside the `Arc`, `Mutex` or `RwLock` — is the bill programme's counter.

There is no race-detector output to quote for the first of these, because there is no programme: the data race is a compile refusal, E0499, before any thread exists.

**Done when** the scoped race attempt has been read as E0499, the `Arc<RefCell<T>>` programme has been rewritten with `Arc<Mutex<T>>` to print its value from the thread, and the two-mutable-borrows programme has been repaired by ending the first borrow before the second begins.

## The Rust in this lesson
<!-- bite: a98e258d-1558-4de2-87c1-c7645230342e -->

1. **Data races made unwritable**: two accesses, a write among them, and no synchronisation cannot be assembled in safe code, because `&mut T` excludes every other reference and shared `&T` excludes every writer.
2. **Threads move or borrow, never dangle**: `spawn` takes owned captures under `move`; `thread::scope` lends borrows under a guarantee that the scope joins before anything can change.
3. **The boundary is a table**: `Rc` neither `Send` nor `Sync`, `RefCell` `Send` only, `Arc` and `Mutex` both — checked statically at every spawn, at zero runtime cost.
4. **Shared state lives inside its lock**: `Arc<Mutex<T>>` makes the unprotected access unwritable, the guard unlocks on drop including by panic, and a panicked holder poisons the lock into an `Err`.
## The Rust in this lesson: continued
<!-- bite: 55a67dd9-c217-4efb-96f3-a0c833babe84 -->

5. **Channels move values**: sending transfers ownership, arrival order is unspecified, and the receiver loop ends when every sender has dropped — collect, sort, then print.
6. **Atomics with the strong default**: the full ordering menu exists; `SeqCst` unless a weaker ordering is proven safe, with `Relaxed` reserved for counters nobody synchronises on.

## Common pitfalls and traps
<!-- bite: 8be84d1b-3b9b-42a7-8ca1-8bfc9ed7080f -->

1. **Printing channel arrivals as if they were ordered.** The scheduler chooses the order; a reader who expects producer order will chase a bug that only appears under load. Collect first, sort or otherwise canonicalise, then print.
2. **Forgetting to drop the original sender.** The receiver loop ends only when _all_ senders drop. Keep the original `tx` alive past the spawns and the loop waits forever.
3. **Taking locks in inconsistent orders.** Two threads, two locks, opposite orders: each holds one and waits for the other. The type system cannot see the order; a single global order, stated once, is the discipline.
## Common pitfalls and traps: continued
<!-- bite: 503782a6-092f-4ae9-8586-f24b840c0c90 -->

4. **Holding a lock across a suspension point.** In async code a held guard can stall a worker or refuse to compile in a `Send` future — the next lesson runs that refusal. Shorten the critical section instead.
5. **Choosing `Relaxed` for synchronisation.** `Relaxed` orders nothing between threads; it is a counting tool. Anything that publishes data to another thread needs at least the ordering that makes the publication visible — `SeqCst` until proven otherwise.
6. **Reaching for `RwLock` on spec.** Many-readers workloads are rarer than they look, and a read-write lock costs more under contention than a plain mutex. Profile first; the plain `Arc<Mutex<T>>` is the default to beat.

## Check your understanding
<!-- bite: b65489d2-22c5-4d10-9268-4417e3ef3ac3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="be68803f" -->
   Two threads read the same value through shared references at the same time, with no writes anywhere and no lock. What is missing for this to be a data race?
   - [ ] A third thread
   - [x] A write — a data race needs at least one writer among the accesses
   - [ ] A channel between the readers
   - [ ] Nothing; concurrent reads are already a race

   <details><summary>Answer</summary>

   The write. A data race needs two or more accesses, at least one write, and no synchronisation — concurrent immutable reads satisfy only the first, which is why any number of `&T` may coexist with nobody writing.

   </details>

2. <!-- q: exact id="463becc0" answer="10" accept="10|ten" -->
   Ten threads each run `*counter.lock().unwrap() += 1;` once on an `Arc<Mutex<u32>>` starting at $0$, and every handle is joined before the final read. Type the final value.
   <details><summary>Answer</summary>

   $10$. The lock serialises the increments — each of the ten threads adds exactly $1$ while holding the guard — and the joins guarantee all ten have run before the read, so the total is $0 + 10 \times 1 = 10$.

   </details>

3. <!-- q: gap id="8341c33d" answers="drop" accept="drop|drop the original|dropping" -->
   In an mpsc programme, the receiver's `for` loop ends only when every sender is gone. If the original `tx` is never ___, the loop never ends.
   <details><summary>Answer</summary>

   Dropped. The clone in each thread drops at its thread's end, but the original sender in the main thread keeps the channel open — `drop(tx)` after spawning is what lets the receiver finish.

   </details>

4. <!-- q: exact id="7580b995" answer="False" accept="false|False|not Sync|no" -->
   Type `true` or `false`: is `RefCell<i32>` a `Sync` type?
   <details><summary>Answer</summary>

   `false`. Its borrow flag is a plain counter, so `&RefCell<T>` shared between threads could race the flag itself — `RefCell` is `Send` (movable) but not `Sync` (shareable), the table's middle row.

   </details>

5. <!-- q: mcq id="ee804aba" -->
   A worker thread panics while holding a `Mutex` guard. The main thread's next `lock()` returns what?
   - [ ] A guard over the untouched data, as if nothing happened
   - [x] `Err` — the mutex is poisoned, signalling possibly half-updated data
   - [ ] It blocks forever, because the lock was never released

   <details><summary>Answer</summary>

   `Err`. Unwinding drops the guard and poisons the mutex, so later lock attempts report the failure instead of handing out a guard — the caller decides whether the protected data is still usable.

   </details>

6. <!-- q: open id="089dc145" -->
   In your own words: why is `thread::scope` allowed to lend a thread a plain `&Vec` with no `Arc` and no clone, when `thread::spawn` demands `move`?

   <details><summary>Answer</summary>

   Model answer: the scope joins every thread it spawned before it returns, so while any borrowed thread is alive the lending scope is still on the stack and the borrowed `Vec` cannot be moved, dropped or mutably changed underneath it. `spawn` offers no such promise — the thread may outlive the scope — so its closure must own what it captures under a `'static` bound.

   </details>

## Check your understanding: worked problems
<!-- bite: 3817285d-d041-47ce-9057-b4a92385a710 -->

1. <!-- q: exact id="79ff71df" answer="210" accept="210" -->
   ```rust
   let nums = vec![10, 20, 30, 40, 50, 60];
   ```
   Scoped threads sum `nums.chunks(3)` separately and the two subtotals are added. Type the total.
   <details><summary>Answer</summary>

   $210$. First chunk: $10 + 20 = 30$, then $30 + 30 = 60$. Second chunk: $40 + 50 = 90$, then $90 + 60 = 150$. Grand total: $60 + 150 = 210$.

   </details>

2. <!-- q: exact id="9ce3aaa3" answer="2000" accept="2000" -->
   Eight threads each call `fetch_add(1, Ordering::Relaxed)` $250$ times on one `AtomicUsize` starting at $0$, and all handles are joined. Type the final value.
   <details><summary>Answer</summary>

   $2000$. Each thread contributes $250$ increments and the atomic serialises them without a lock: $8 \times 250 = 2000$ exactly, every run, because `fetch_add` is a single atomic step per call.

   </details>

3. <!-- q: mcq id="b4c02993" -->
   ```rust
   let (tx, rx) = mpsc::channel();
   for i in [3, 1, 2] { let tx = tx.clone(); thread::spawn(move || tx.send(i).unwrap()); }
   drop(tx);
   let mut got: Vec<i32> = rx.into_iter().collect();
   got.sort();
   ```
   What prints from `got`?
   - [ ] `[3, 1, 2]`, in the order the threads were spawned
   - [x] `[1, 2, 3]`, in the sorted order the sort imposes on unspecified arrivals
   - [ ] Whichever order the scheduler chose this run

   <details><summary>Answer</summary>

   `[1, 2, 3]`. The arrivals race in an unspecified order, but collecting then sorting replaces that order with a guaranteed one — the pattern every programme in this lesson uses before printing.

   </details>

4. <!-- q: exact id="a3e6ef9a" answer="21" accept="21" -->
   Three threads each lock one shared `Mutex<u32>` starting at $0$ and add $7$ exactly once before dropping the guard; all are joined. Type the final value.
   <details><summary>Answer</summary>

   $21$. Each thread's single guarded addition lands exactly once: $7 + 7 = 14$ after two threads, then $14 + 7 = 21$ after the third.

   </details>

## Practice — independent task
<!-- bite: 990eabbf-1da2-41db-a0f5-cfba14bce610 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Sum the chunks of `[5, 15, 25, 35, 45, 55]` with scoped threads, predicting both subtotals and the total before running.
2. Run ten threads over one `Arc<Mutex<u32>>`, each adding $3$, and print the joined total.
3. Send four prices over an mpsc channel from four threads, drop the original sender, collect, sort and print.
## Practice — independent task: continued
<!-- bite: 7d83444a-4fb6-4a5e-a536-6eda5735761b -->

4. Rewrite the `Arc<RefCell<T>>` thread refusal with `Arc<Mutex<T>>` so the spawned thread prints the value it increments.

**Done when** your predicted subtotals match the joined handles' output, the mutex counter reads $30$, the channel vector prints sorted with the receiver loop having ended on its own, and the rewritten programme prints its incremented value from the thread.

## Your project so far
<!-- bite: 9d7b4f3c-aa9b-40a3-8c6f-d926a7c0ca3f -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 13: scoped, spawned and channel price fetches over the bill dishes, sorted reports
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
└── channel_check.rs            ← lesson 13 worked example 3: mpsc collect-and-sort, dropped receiver, bounded sync channel
```

## Tradeoffs, limits and extensions
<!-- bite: 14e35b0a-435c-4923-8e9e-46b858e32796 -->

Threads buy true parallelism and charge for it in the currency of the boundary table: every value that crosses must be `Send`, every shared reference `Sync`, and every shared mutation must pass through a lock, a channel or an atomic. The programmes here keep outputs deterministic by joining before reading and sorting before printing — the two habits that turn a scheduler's unspecified order into a programme's guaranteed one.

What threads do not buy is scale for waiting. An OS thread sitting in a network read is a whole thread doing nothing, and tens of thousands of waiting tasks want thousands of threads to match. That is the pressure the next lesson answers with futures polled on a few workers. The deliberate omissions here are the same pressure's tools: `rayon`'s pool (its standard-library scoped equivalent runs whole above), `crossbeam-channel`'s many-consumer channels, and the full atomic ordering menu beyond the `Relaxed` counting and `SeqCst` reading this lesson uses.

## Before moving on
<!-- bite: b4ea4a65-b005-4e05-82b2-7f65b1f899ed -->

The bill report now arrives from several directions at once and still reads the same every run: scoped fetches borrowed under a joining scope, a spawned fetch owning its dish, a counter counted correctly by ten threads, and prices sorted after the channel race. Every one of those workers is an OS thread, and every one of them blocks properly while it waits — fine for computation, ruinous for ten thousand slow network replies. The shape that waits cheaply is the next lesson's subject.

**Next:** [[languages/03-rust/14-async-and-tokio|14 — Async and Tokio]]. Futures that do nothing until polled, a runtime the language deliberately does not ship, and the three mistakes that make async slower than blocking.

## Related
<!-- bite: f2180bf7-3a3c-4b69-987a-3f5dbb8d93c6 -->
- [[languages/03-rust/14-async-and-tokio|Async and Tokio]] — the other concurrency model
- [[languages/03-rust/12-smart-pointers-and-interior-mutability|Smart Pointers]] — `Rc<RefCell<T>>`, the single-threaded mirror
- [[languages/02-go/07-concurrency-patterns|Go: Concurrency Patterns]] — the same problems, checked dynamically
- [[architecture/04-distributed-systems/index|Distributed Systems]] — where these problems stop being local
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: b5ffc85d-72ba-4caa-8979-0e9fa4f7ac1b -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 13 `bill/` program printed the sorted scoped report (beans $900$, jollof $1500$, salad $700$, yam $800$) with total $3900$, the spawned fetch $1500$, the served counter $10$ and the sorted channel report; `threads_check.rs` printed the joined $42$, the moved length $3$, the subtotals $[60, 150]$ and total $210$; `shared_check.rs` printed the mutex counter $100$, the atomic counter $2000$ and the poisoned-lock `true`, with the worker's panic line quoted trimmed from the error stream; `channel_check.rs` printed the sorted received vector, the dropped-receiver `Err` and the bounded pair $1, 2$. Every programme's stdout was run $20$ times and was byte-identical each time, because every report is joined before it is read or sorted before it is printed — arrival order itself is unspecified and no claim is made for it. The intentional failures failed as quoted: the scoped double-mutable race attempt and the plain two-mutable-borrows programme with E0499, and the `Arc<RefCell<T>>` crossing with E0277 naming the missing `Sync`; a data race in safe code is a compile failure here, and Rust has no race detector to quote because there is nothing left to detect. The topology picture asserts the `Send`/`Sync` table, the ten-thread counter and the sorted channel total $3200$ from these runs. Corrections and limits against the original text: the channel sketch there printed arrivals as they came, which no reader may rely on — the programmes here collect and sort; the `rayon` and `crossbeam-channel` spellings are labelled fragments, since neither crate was present in the authoring machine's local cargo cache and no output is claimed for them, with the standard-library scoped-thread equivalent run whole instead.
- **Level:** Intermediate → Advanced. **Covers:** "Fearless concurrency" is a marketing phrase for a real result: the ownership rules you already learned eliminate data races at compile time. `[reference]` material, run-verified as above; the `bill/` programme remains the learner project built inside these lessons, not production experience.
