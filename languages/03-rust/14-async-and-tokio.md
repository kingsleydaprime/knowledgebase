---
id: 35069c0c-0c7f-45e3-bef4-6c87184eddab
---

# Async and Tokio

**Async writes code that can wait for slow things without blocking everything else; Tokio is the library that runs it.**

## Before you start
<!-- bite: 8a2cb6f1-e136-4a28-bdb0-3e13a8b88332 -->

You need threads, channels and the `Send` boundary from [[languages/03-rust/13-concurrency|13 — Concurrency]], return-position `impl Trait` from [[languages/03-rust/10-generics-and-trait-bounds|10 — Generics and Trait Bounds]], and `Box` from [[languages/03-rust/12-smart-pointers-and-interior-mutability|12 — Smart Pointers and Interior Mutability]]. You should be able to say why a spawned thread's closure must be `Send` and own what it captures. This lesson keeps the bill's price fetches and changes the waiting: instead of a thread parked on every slow reply, futures that wait by being polled, run by a library the language deliberately leaves to you.

After this lesson you will be able to:

1. Trace a future from creation through polls to `Ready`, and say why creating one runs nothing.
2. Write sequential awaits, a `join!`, a `select!` and a `spawn`ed task over the same fetches, and predict which prints happen in which order.
3. Explain why the standard library ships the `Future` trait but no executor, and what that choice costs in practice.
4. Recognise the three classic mistakes — blocking inside async, holding a std lock across an await, forgetting the await — and read each one's refusal.

## What async and Tokio are
<!-- bite: c67e4c5f-5837-4124-b57e-0820e9987546 -->

[[languages/03-rust/13-concurrency|Lesson 13]] ended with threads doing the waiting: a thread per fetch, parked properly while its reply was slow. That works until the replies are slow _and_ numerous — a chat server waiting on thousands of phones at once would need thousands of parked threads. Async is the other shape of waiting: the fetch is a value, a future, that knows how to make progress when polled and to say "not yet" when it cannot. Nothing accumulates a stack per waiter; a small state machine sits in memory until an executor asks it again. Tokio is the most popular library that does the asking — the default runtime, with its scheduler, timers and I/O — and this lesson runs the bill's fetches through it whole.

## Think of it like this
<!-- bite: be3c3741-77f7-446e-ac47-a0a5659bd54a -->

Think of one waiter working a whole restaurant alone. A table orders soup; the waiter does not stand at the stove staring at the pot — they note the order, serve the other tables, and swing past the stove again later to check. If the soup is not ready, nobody is blocked: the waiter simply moves on and returns when the kitchen signals that pot is done. The orders waiting are slips on a rail, not people standing still.

**Where the analogy stops working.** The waiter checks pots by walking past them, on their own initiative. A Rust future does less than that: it does nothing at all until the executor polls it, and it cannot check anything between polls. The signalling is also reversed — the runtime tells the executor when a socket or timer can progress, and only then is the future polled again. And there is no waiter in the language itself: Rust ships the order slips, and the restaurant — the runtime — is a library you choose.

## Where we stopped
<!-- bite: 36f65e17-5254-417b-b348-4aa06aae09da -->

`bill/src/main.rs` holds the [[languages/03-rust/13-concurrency|lesson 13]] programme: scoped and spawned thread fetches over the bill dishes, a joined `Arc<Mutex<T>>` counter, and a sorted channel report, every report collected before printing. `bill-experiments/` holds the thread, shared-state and channel programmes from [[languages/03-rust/13-concurrency|lesson 13]]. This lesson rewrites `main.rs` as its async variant — the same four dishes fetched by futures, lazily created, joined, spawned and selected — with `tokio` added to `bill/Cargo.toml`, and runs a hand-polled future, a sequential-versus-join trace, and a traits-and-streams programme whole.

## Terms used in this lesson
<!-- bite: 03bb5a2a-be24-4ce2-9643-cebfecb1ef9b -->

1. **Future**: A value representing work that will produce a result later, defined by one method, `poll`. An `async fn` call or `async` block creates a future; creating one runs none of its body.
2. **Poll**: One attempt to advance a future, answering `Poll::Ready(value)` when the result exists or `Poll::Pending` when it does not yet. **Pending** and **Ready** are the two answers, and nothing happens between polls.
3. **Executor**: The loop that owns futures and polls them — also called a **runtime** when it comes with timers, I/O and scheduling. The standard library defines futures but ships no executor; Tokio is the usual choice.
## Terms used in this lesson: continued
<!-- bite: e00003ee-6665-44f4-ae92-4355054eb1e7 -->

4. **Task**: A future scheduled by the runtime to run when its worker is free, created with `tokio::spawn`. A spawned task is to an async program roughly what a thread is to a threaded one — except several hundred bytes of state machine instead of an OS thread.
5. **Colouring**: The way `async` spreads through a codebase: an async function can only be awaited from async context, so libraries acquire separate sync and async halves. Go's goroutines avoid the split; Rust async does not, and the split is a real cost.
6. **`Pin`**: The wrapper `Pin<&mut T>` that guarantees a future will not move while it is being polled. Async state machines can hold references into themselves across an await point, and `Pin` is what makes polling such a value sound.

## `Future`
<!-- bite: 18ee9141-30a4-4b40-a574-04aa4778b1ad -->

```rust
// fragment — the trait at the heart of async Rust.
trait Future {
    type Output;
    fn poll(self: Pin<&mut Self>, cx: &mut Context) -> Poll<Self::Output>;
}

enum Poll<T> { Ready(T), Pending }
```

A `Future` is a value that will produce something later. It does **nothing until polled** — this is the first thing to internalise, and it's different from JavaScript, where a promise starts running the moment it's created.

```rust
// fragment — the laziness in two lines.
let fut = fetch_data();      // NOTHING has happened yet
let data = fut.await;        // now it runs
```

`async fn` is sugar: the compiler rewrites the body into a state machine implementing `Future`, where each `.await` is a state transition. The whole thing lives in one struct, sized at compile time, with no allocation unless you box it.

## `Future`: the sugar and the cost claim
<!-- bite: e5744283-9175-428e-a98b-712a244ea20f -->

That's why Rust's async is described as zero-cost: an async function that never suspends compiles to roughly the same code as the sync version. "Roughly" is the honest word — the claim is about the mechanism (one state machine, no hidden allocation), and this lesson runs the mechanism rather than benchmarking the boundary.
## `Future`: the poll model
<!-- bite: 55e2dbd4-4d9c-4884-8f7c-bc7c8ec5ab11 -->

Each poll is one question: _ready yet?_ `Poll::Pending` means "ask again later"; the future arranges for its waker — the handle inside the `Context` — to be woken when the answer might have changed, and the executor does not poll it again until then. `Poll::Ready(value)` ends the future's life; polling a completed future again is not part of the contract.

An `.await` in your code is sugar over exactly that loop: the surrounding future polls the inner one, returns `Pending` upward while the inner one does, and resumes its own body when the inner answer is `Ready`. Worked example 1 drives a hand-written future through three polls by hand so every step is visible, then polls an async block the same way.

## No runtime in the standard library
<!-- bite: ee7038a6-511c-4d3d-a1c7-60387578bd00 -->

Rust ships the `Future` trait and the `async`/`await` syntax, and **no executor**. Something has to poll those futures, and that something is a library you choose:

- **`tokio`** — the default. Multi-threaded work-stealing scheduler, full I/O stack, timers, channels. Most of the ecosystem assumes it.
- **`async-std`** — mirrors the std API; largely superseded.
- **`smol`** — small and embeddable.
- **`embassy`** — for embedded, no allocator.

This is genuinely unusual — Go bakes its scheduler in, Node has exactly one event loop — and it's the source of the ecosystem's main wart: libraries are often tied to a specific runtime, so mixing them causes "there is no reactor running" panics at runtime rather than compile errors. A Tokio timer awaited under a different executor, or the reverse, fails when it runs, not when it compiles.

## No runtime in the standard library: the Tokio macro
<!-- bite: 98a0079b-7e57-4c1f-9664-223c4d054968 -->

**In practice: use Tokio unless you have a specific reason not to.** Only Tokio is run in this lesson; the other names are the landscape, not verified programmes. The bill programme's entry point is the macro every Tokio beginner meets first:

```rust
// fragment — the macro, and roughly what it expands to. The real programme runs below.
#[tokio::main]
async fn main() {
    let data = fetch().await;
}

// what the macro expands to, roughly:
fn main() {
    tokio::runtime::Builder::new_multi_thread()
        .enable_all().build().unwrap()
        .block_on(async { let data = fetch().await; });
}
```

The macro builds a runtime and blocks the real `main` on your async block. Everything async in the programme runs inside that `block_on`.

## Concurrency vs parallelism
<!-- bite: 28179735-075a-47e1-9314-9b6b34c04582 -->

```rust
// fragment — the most common async mistake.
let a = fetch_a().await;
let b = fetch_b().await;     // SEQUENTIAL — a finishes before b starts
```

`.await` suspends until that future completes. Writing two awaits in a row is not concurrent, and this is the most common async mistake: the second fetch is created only after the first has fully finished.
## Concurrency vs parallelism: join, select, spawn
<!-- bite: e71b2b9d-6419-47f5-86a2-4ef9f33c284b -->

```rust
// fragments — the three ways to overlap waits on one task.
let (a, b) = tokio::join!(fetch_a(), fetch_b());        // concurrent

let results = futures::future::try_join_all(urls.iter().map(fetch)).await?;

tokio::select! {                                        // first to finish wins
    a = fetch_a() => println!("a: {a:?}"),
    b = fetch_b() => println!("b: {b:?}"),
    _ = tokio::time::sleep(Duration::from_secs(5)) => println!("timeout"),
}
```

`join!` runs futures concurrently on **one task** — cooperative, not parallel. The task polls each in turn; while one is pending on the network, the other gets its poll.
## Concurrency vs parallelism: spawning tasks
<!-- bite: 3760d43a-5eac-420a-a95a-a9fc2e6675ea -->

To get them onto different threads, spawn:

```rust
// fragment — a spawned task.
let handle = tokio::spawn(async { expensive_io().await });   // a new TASK
let result = handle.await?;
```

A `tokio::spawn`ed task is the async analogue of a goroutine — cheap (a few hundred bytes), scheduled onto the runtime's threads. Spawning is what gives you parallelism; `join!` only gives you concurrency. "Cheap" there is the usual order of magnitude for a task's state, a model rather than a measurement taken here.
## Concurrency vs parallelism: naming the two wins
<!-- bite: c52c43fb-2912-4bce-832d-3679ce8d7566 -->

Keep the two words separate, because the bill programme uses both. **Concurrency** is overlap: two waits in flight at once, on one task, interleaved by polls — `join!` and `try_join_all` live here. **Parallelism** is simultaneity: two computations on two threads at the same instant — a spawned task on another worker thread lives here, and so does [[languages/03-rust/13-concurrency|lesson 13]]'s `thread::spawn`. A `join!` of two one-millisecond sleeps finishes in about a millisecond of wall time without any second thread; a `spawn` of a CPU-heavy future is what puts the second core to work.

## The three mistakes
<!-- bite: a2ce605a-3a56-4585-b18e-c25b586a5c77 -->

**1. Blocking inside async.**

```rust
// fragments — the blocking spellings.
async fn bad() {
    std::thread::sleep(Duration::from_secs(1));    // BLOCKS THE WHOLE WORKER THREAD
    let data = std::fs::read_to_string("f")?;      // same problem
}
```

An async task must yield promptly. Block the thread and every other task scheduled on it stalls. With Tokio's default worker-per-core, a handful of blocking calls can freeze the server.

```rust
// fragments — the async spellings, and the escape hatch.
tokio::time::sleep(...).await;                       // async sleep
tokio::fs::read_to_string("f").await?;               // async file I/O
let r = tokio::task::spawn_blocking(|| cpu_heavy()).await?;   // for genuinely blocking work
```

This is exactly the failure mode as [[languages/02-go/06-goroutines-and-channels|Go]] — except Go's runtime detects a blocking syscall and detaches the thread, so it degrades instead of stalling. Rust's does not. Async Rust is less forgiving here.
## The three mistakes: locks, and the forgotten await
<!-- bite: 3fa416e3-c3fd-4b38-9375-20af495fc06b -->

**2. Holding a `std::sync::Mutex` across `.await`.**

```rust
// fragment — the shape that the Send bound refuses in spawned futures.
let guard = mutex.lock().unwrap();
do_async_thing().await;              // the guard is held across a suspension point
```

The task can be moved between threads while suspended, and a `std::sync::MutexGuard` isn't `Send` — so a spawned future holding one across an await is a compile refusal, run whole in worked example 4, and the same pattern deadlocks where it does compile (a non-`Send` context, holding the lock while another task waits for it). Use `tokio::sync::Mutex` if a lock genuinely must span an await, and otherwise restructure so it doesn't. `tokio::sync::Mutex` is slower; the usual right answer is to shorten the critical section.

## The three mistakes: the forgotten await
<!-- bite: 7b12a8b1-2329-4ea3-b541-241f9bcb212c -->

**3. Forgetting that futures are lazy.**

```rust
// fragment — the call that does nothing.
async fn log_it() { }
log_it();          // warning: unused implementer of `Future` — nothing happened
log_it().await;
```

Worked example 4 runs that warning whole: the programme prints its "after call" line and the body never ran.

## Async traits
<!-- bite: a9f7d75e-97ea-4ac2-b7f9-beb22452dc1d -->

```rust
// fragment — native async in a trait.
trait Repo {
    async fn get(&self, id: u64) -> Result<User>;   // stable since Rust 1.75
}
```

Native `async fn` in traits works now, with one restriction: the returned future isn't automatically `Send`, so it's awkward for `dyn` trait objects used across threads — in fact a trait with an async method is not dyn-compatible at all, and worked example 4 quotes that refusal (E0038). For public traits, `#[async_trait]` (which boxes the future) is still common:

```rust
// fragment — the boxed spelling.
#[async_trait]
trait Repo { async fn get(&self, id: u64) -> Result<User>; }
```

Use native for inherent impls and private traits; `#[async_trait]` when you need `Box<dyn Repo + Send + Sync>`. Worked example 3 runs both forms whole: a native trait called on a concrete type, and an `#[async_trait]` trait behind `Box<dyn ...>`.

## Streams
<!-- bite: 0154b025-9463-4dbe-b160-0de06445ca38 -->

The async equivalent of `Iterator`:

```rust
// fragment — the stream spellings. Run whole in worked example 3.
use tokio_stream::StreamExt;

let mut stream = tokio_stream::iter(vec![1, 2, 3]);
while let Some(v) = stream.next().await { }

let results: Vec<_> = tokio_stream::iter(dishes)
    .map(|d| fetch_price(d))
    .buffer_unordered(2)     // at most 2 concurrent — bounded concurrency
    .collect()
    .await;
```

`buffer_unordered(n)` is the async worker pool, and it's the tool for "fetch 10,000 URLs, 10 at a time" — bounding concurrency so you don't DoS the target or exhaust file descriptors. The bound is the point: an unbounded `join` of ten thousand futures asks the target for ten thousand simultaneous connections, while `buffer_unordered(2)` keeps at most two polls in flight. Results come back in completion order, which is unspecified — worked example 3 sorts before printing, the same discipline as [[languages/03-rust/13-concurrency|lesson 13]]'s channels.

## `Pin`, briefly
<!-- bite: d0e0f308-4ff3-45c7-bbd1-a742acb4973e -->

`Pin<&mut Self>` in `poll` exists because an async block's state machine can hold references *into itself* across an await — a self-referential struct. Moving it would invalidate those references, so `Pin` guarantees it won't move.

**You almost never touch this directly.** It surfaces when hand-implementing `Future` or storing futures in a struct, where `Box::pin(fut)` is the answer. If you're writing application code and `Pin` appears in an error, you probably want `Box::pin`. Worked example 1 pins both its hand-written future and its async block with `Box::pin`, which is the standard spelling.

## Async vs threads, honestly
<!-- bite: 04fe4b75-229f-484e-86c2-2b8ba36c3250 -->

| | Threads | Async |
|---|---|---|
| Cost per unit | an OS thread and its stack | one future's state |
| Good for | CPU-bound | I/O-bound |
| Scale | thousands | hundreds of thousands |
| Complexity | low | high — colouring, `Pin`, runtime choice |
| Debugging | normal stack traces | harder |

The cost row is deliberately qualitative: this lesson measured counts and orders, not stack sizes, so no byte figure is claimed for either column. The shape of the rows is the decision.

**Function colouring is a real cost.** `async fn` can only be awaited from async context, so async spreads through a codebase and you end up with sync and async versions of libraries. This is the concrete thing Go avoided with goroutines, and it's the strongest argument for Go over Rust in ordinary network services.

Use async when you have many concurrent I/O-bound tasks — a web server, a proxy, a crawler. Use threads for CPU-bound work. Don't make a CLI async because it's fashionable.

## The bill program now fetches by future
<!-- bite: 128a49fe-66ab-4210-bc49-d178774ad283 -->

First add Tokio to `bill/Cargo.toml` — the rest of the manifest is unchanged from [[languages/03-rust/01-installing-and-setting-up-rust|lesson 01]]:

```toml
[dependencies]
tokio = { version = "1", features = ["full"] }
```

Then replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. The price lookup is the same fixed table as [[languages/03-rust/13-concurrency|lesson 13]]'s, now behind `async fn`s; the spawned task uses a quiet fetch so that its only print is the guaranteed one after the handle is awaited:

```rust
use std::time::Duration;

fn price_of(dish: &str) -> u32 {
    match dish {
        "jollof" => 1500,
        "beans" => 900,
        "yam" => 800,
        "salad" => 700,
        _ => 0,
    }
}

async fn fetch_price(dish: &str) -> u32 {
    println!("fetching {dish}");
    tokio::time::sleep(Duration::from_millis(1)).await;
    price_of(dish)
}

async fn fetch_quiet(dish: &str) -> u32 {
    tokio::time::sleep(Duration::from_millis(1)).await;
    price_of(dish)
}

#[tokio::main]
async fn main() {
    let pending = fetch_price("jollof");
    println!("future created, body not run yet");
    let jollof = pending.await;
    println!("jollof fetched {jollof}");

    let beans = fetch_price("beans").await;
    println!("beans fetched {beans}");

    let (yam, salad) = tokio::join!(fetch_price("yam"), fetch_price("salad"));
    println!("joined yam {yam} and salad {salad}");

    let handle = tokio::spawn(fetch_quiet("beans"));
    println!("spawned beans fetch");
    let spawned = handle.await.unwrap();
    println!("spawn result {spawned}");

    tokio::select! {
        value = fetch_price("salad") => println!("select got {value}"),
        _ = tokio::time::sleep(Duration::from_secs(5)) => println!("timed out"),
    }

    let total = jollof + beans + yam + salad;
    println!("report total {total}");
}
```

**Done when** the trace has shown the future created before its body ran, the sequential fetches in order, the joined pair together, the spawned result $900$ after its handle, the `select!` answering with a price rather than the five-second timeout, and the report total at $3900$.

## Seeing the poll trace
<!-- bite: 3a643ed6-9d45-4e39-80d6-64faaa51790a -->

The poll states pictured, from worked example 1 below: creation runs nothing, polls answer `Pending` until one answers `Ready`, and an async block with no await is ready at its first poll:

![The future poll trace pictured as a future created with nothing run yet, a first poll answering Pending and a second poll answering Pending again, a third poll answering Ready with value 7, and beside it an async block with no await inside answering Ready with 9 on its first poll](images/rust-future-poll.svg)

## Worked example 1: polling by hand
<!-- bite: 124d252e-1145-4b28-ad4f-705cc9637929 -->

Save as `bill-experiments/poll_check.rs` and run it from `bill-experiments/` with `rustc --edition 2021 poll_check.rs && ./poll_check` (the edition flag is what lets a bare `rustc` accept the async block). No runtime and no executor crate — a hand-written future, a no-op waker, and a loop that polls until `Ready`:

```rust
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

struct LaterReady {
    polls: u32,
}

impl Future for LaterReady {
    type Output = u32;

    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<u32> {
        self.polls += 1;
        if self.polls < 3 {
            println!("poll {} -> Pending", self.polls);
            Poll::Pending
        } else {
            println!("poll {} -> Ready(7)", self.polls);
            Poll::Ready(7)
        }
    }
}

fn main() {
    println!("future created, not polled yet");
    let mut fut = Box::pin(LaterReady { polls: 0 });
    let waker = std::task::Waker::noop();
    let mut cx = Context::from_waker(&waker);
    loop {
        match fut.as_mut().poll(&mut cx) {
            Poll::Pending => println!("executor: pending, poll again"),
            Poll::Ready(value) => {
                println!("executor: ready {value}");
                break;
            }
        }
    }

    let mut block = Box::pin(async {
        println!("async block body ran");
        9
    });
    println!("async block created, body not run yet");
    match block.as_mut().poll(&mut cx) {
        Poll::Pending => println!("async block pending"),
        Poll::Ready(value) => println!("async block ready {value}"),
    }
}
```

## Worked example 1: the trace
<!-- bite: 83fb4a28-3778-42b6-b415-4c1a28f38f6b -->

```text
future created, not polled yet
poll 1 -> Pending
executor: pending, poll again
poll 2 -> Pending
executor: pending, poll again
poll 3 -> Ready(7)
executor: ready 7
async block created, body not run yet
async block body ran
async block ready 9
```

## Worked example 1: reading the trace
<!-- bite: 8360b1bd-e63e-473e-904c-b4a867c48422 -->

Read it as the executor's diary. Creation prints nothing from the future — `LaterReady { polls: 0 }` is just a struct sitting there. Poll $1$ asks and is refused (`Pending`), poll $2$ asks and is refused again, and poll $3$ answers `Ready(7)`, which the loop matches and breaks on. The async block then shows the same rule from the other side: created silently, and its body — the print and the $9$ — happens inside the single poll that returns `Ready(9)`, because there was no await inside it to suspend at.

One honesty note about the hand loop: it polls again immediately, busy-work a real executor would not do. Tokio arranges for the waker to be called when the underlying socket or timer can advance the future, and only then repolls. The loop here replaces that wake-up with "again, at once" — right answer, wasteful mechanism, and labelled as such so the model is not mistaken for the runtime.
## Worked example 2: sequential against joined
<!-- bite: 408e8d03-89e2-424b-97a3-fa7f4289e7a7 -->

This one needs a project, because it needs Tokio. `bill-experiments/async-order/Cargo.toml`:

```toml
[package]
name = "async-order"
version = "0.1.0"
edition = "2021"

[dependencies]
tokio = { version = "1", features = ["full"] }
```

Save the programme below as `bill-experiments/async-order/src/main.rs` and run `cargo run --bin async-order` from inside `bill-experiments/async-order/`. The runtime is single-threaded on purpose, so the trace shows one task's polling order with nothing else scheduled underneath it:

```rust
use std::time::Duration;

async fn fetch(dish: &str, millis: u64) -> u32 {
    println!("start {dish}");
    tokio::time::sleep(Duration::from_millis(millis)).await;
    println!("done {dish}");
    match dish {
        "jollof" => 1500,
        "beans" => 900,
        _ => 800,
    }
}

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let a = fetch("jollof", 20).await;
    println!("sequential got jollof {a}");
    let b = fetch("beans", 1).await;
    println!("sequential got beans {b}");

    let (a, b) = tokio::join!(fetch("jollof", 20), fetch("beans", 1));
    println!("joined got {a} {b}");
}
```

## Worked example 2: the trace
<!-- bite: 83bb9d72-1a6e-4c1b-9adc-63986c5afaa1 -->

```text
start jollof
done jollof
sequential got jollof 1500
start beans
done beans
sequential got beans 900
start jollof
start beans
done beans
done jollof
joined got 1500 900
```

## Worked example 2: reading the trace
<!-- bite: 1d562983-ddcd-49a8-8857-17038faad98c -->

The first six lines are the mistake from the claim section, timed in prints. The jollof fetch starts, sleeps $20$ ms, finishes, and only then is the beans fetch created — `start beans` cannot appear earlier, because the second `.await` is after the first in the code. The beans fetch, at $1$ ms, is the fast one, and it still waits its turn.

The last five lines are the same two fetches under `join!`. Both start before either finishes — `start beans` appears while jollof is still asleep — and the $1$ ms beans finishes first, in the middle of jollof's $20$ ms. Concurrency, not parallelism: one task, interleaved polls, both waits overlapped. The values arrive as a tuple in argument order, $1500$ then $900$, regardless of which finished first. Repeated runs print this identical trace: the $20$ ms against $1$ ms gap is wide enough that scheduling jitter does not reorder the prints.

## Worked example 3: traits and streams whole
<!-- bite: 2d0923bd-4968-42d4-92f9-832b3e90dfb7 -->

A second project. `bill-experiments/async-traits/Cargo.toml`:

```toml
[package]
name = "async-traits"
version = "0.1.0"
edition = "2021"

[dependencies]
tokio = { version = "1", features = ["full"] }
tokio-stream = "0.1"
futures = "0.3"
async-trait = "0.1"
```

Save the programme below as `bill-experiments/async-traits/src/main.rs` and run `cargo run` from inside `bill-experiments/async-traits/`. The native trait called concretely, the boxed trait through `#[async_trait]`, the bounded stream, and `try_join_all` on known and unknown dishes, all in one run:

```rust
use async_trait::async_trait;
use futures::StreamExt;
use std::time::Duration;

fn price_of(dish: &str) -> u32 {
    match dish {
        "jollof" => 1500,
        "beans" => 900,
        "yam" => 800,
        "salad" => 700,
        _ => 0,
    }
}

trait Menu {
    async fn price(&self, dish: &str) -> u32;
}

struct Kitchen;

impl Menu for Kitchen {
    async fn price(&self, dish: &str) -> u32 {
        tokio::time::sleep(Duration::from_millis(1)).await;
        price_of(dish)
    }
}

#[async_trait]
trait DynMenu: Send {
    async fn price_dyn(&self, dish: &str) -> u32;
}

#[async_trait]
impl DynMenu for Kitchen {
    async fn price_dyn(&self, dish: &str) -> u32 {
        self.price(dish).await
    }
}

async fn fetch_price(dish: &str) -> u32 {
    tokio::time::sleep(Duration::from_millis(1)).await;
    price_of(dish)
}

async fn fetch_checked(dish: &str) -> Result<u32, String> {
    tokio::time::sleep(Duration::from_millis(1)).await;
    match dish {
        "jollof" | "beans" | "yam" | "salad" => Ok(price_of(dish)),
        other => Err(format!("unknown dish {other}")),
    }
}

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let kitchen = Kitchen;
    println!("native trait price {}", kitchen.price("jollof").await);

    let boxed: Box<dyn DynMenu> = Box::new(Kitchen);
    println!("boxed dyn price {}", boxed.price_dyn("beans").await);

    let dishes = ["jollof", "beans", "yam", "salad"];
    let mut results: Vec<(&str, u32)> = tokio_stream::iter(dishes)
        .map(|dish| async move { (dish, fetch_price(dish).await) })
        .buffer_unordered(2)
        .collect()
        .await;
    results.sort();
    println!("stream report sorted {results:?}");

    let checked = futures::future::try_join_all(
        ["jollof", "yam"].into_iter().map(fetch_checked),
    )
    .await;
    println!("try_join_all {checked:?}");

    let failed = futures::future::try_join_all(
        ["jollof", "pizza"].into_iter().map(fetch_checked),
    )
    .await;
    println!("try_join_all with unknown {failed:?}");
}
```

## Worked example 3: the trace
<!-- bite: c47bb71e-90e5-482f-941c-b7db4a3fb530 -->

```text
native trait price 1500
boxed dyn price 900
stream report sorted [("beans", 900), ("jollof", 1500), ("salad", 700), ("yam", 800)]
try_join_all Ok([1500, 800])
try_join_all with unknown Err("unknown dish pizza")
```

The first two lines are the two trait spellings earning the same price. `kitchen.price("jollof")` is the native async trait method on a concrete type — no boxing, the future is the compiler's state machine. `boxed.price_dyn("beans")` goes through `#[async_trait]`, which rewrites the method to return a boxed future, so the trait object can exist at all: `Box<dyn DynMenu>` is legal where `Box<dyn Menu>` (the native trait) is refused in worked example 4.

The stream line is bounded concurrency with the sorting discipline from [[languages/03-rust/13-concurrency|lesson 13]]. `buffer_unordered(2)` keeps at most two fetches in flight; results arrive in completion order, which the programme does not print — it sorts the collected pairs by dish first, so the line is the same on every run. `try_join_all` then shows the all-or-nothing shape: two known dishes give `Ok([1500, 800])` in argument order, and swapping yam for pizza gives the first error alone, `Err("unknown dish pizza")`, with no partial vector.
## Worked example 4: the refusals
<!-- bite: f2752255-416c-418a-b987-c3ab267dca9c -->

Four complete programmes, each an **intentional failure**. First, the await outside any async context — the colouring boundary itself. Save as `bill-experiments/await_outside_async.rs` and run `rustc --edition 2021 await_outside_async.rs` from `bill-experiments/`:

```rust
async fn five() -> u32 {
    5
}

fn main() {
    let value = five().await;
    println!("{value}");
}
```

```text
error[E0728]: `await` is only allowed inside `async` functions and blocks
 --> await_outside_async.rs:6:24
  |
5 | fn main() {
  | --------- this is not `async`
6 |     let value = five().await;
  |                        ^^^^^ only allowed inside `async` functions and blocks
```

## Worked example 4: the forgotten await
<!-- bite: 3b6997ef-85d2-4525-80ea-619c3935921f -->

Second, the future created and thrown away. Save as `bill-experiments/unused_future.rs` and run it from `bill-experiments/`. It compiles with a warning — an **intentional failure** of the warning kind:

```rust
async fn log_it() {
    println!("logged");
}

fn main() {
    log_it();
    println!("after call");
}
```

```text
warning: unused implementer of `Future` that must be used
 --> unused_future.rs:6:5
  |
6 |     log_it();
  |     ^^^^^^^^
  |
  = note: futures do nothing unless you `.await` or poll them
```

```text
after call
```

## Worked example 4: the native trait behind dyn
<!-- bite: f2c41fc6-eab9-482e-b2bc-21d3760573b9 -->

Third, the native async trait asked to be a trait object. Save as `bill-experiments/dyn_async_trait.rs` and run `rustc --edition 2021 dyn_async_trait.rs` from `bill-experiments/`. This programme is also an **intentional failure**:

```rust
trait Repo {
    async fn get(&self, id: u64) -> u32;
}

struct Db;

impl Repo for Db {
    async fn get(&self, _id: u64) -> u32 {
        7
    }
}

fn show(r: &dyn Repo) {
    let _fut = r.get(1);
}

fn main() {
    show(&Db);
}
```

```text
error[E0038]: the trait `Repo` is not dyn compatible
  --> dyn_async_trait.rs:13:13
   |
13 | fn show(r: &dyn Repo) {
   |             ^^^^^^^^ `Repo` is not dyn compatible
   |
 2 |     async fn get(&self, id: u64) -> u32;
   |              ^^^ ...because method `get` is `async`
```

## Worked example 4: the guard held across an await
<!-- bite: 9768dbec-c465-40db-ba02-927555af0173 -->

Fourth, the std lock held over a suspension point inside a spawned task. Save it as `bill-experiments/async-order/src/bin/guard_check.rs` in the worked example 2 project and run `cargo run --bin guard_check` from inside `bill-experiments/async-order/`. This programme is also an **intentional failure**:

```rust
use std::sync::{Arc, Mutex};
use std::time::Duration;

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let counter = Arc::new(Mutex::new(0u32));
    let holder = Arc::clone(&counter);
    let handle = tokio::spawn(async move {
        let mut guard = holder.lock().unwrap();
        tokio::time::sleep(Duration::from_millis(1)).await;
        *guard += 1;
        println!("guard released after await, value {}", *guard);
    });
    handle.await.unwrap();
    println!("final counter {}", *counter.lock().unwrap());
}
```

```text
error: future cannot be sent between threads safely
 --> src/bin/guard_check.rs:8:18
  |
  = help: within `{async block@src/bin/guard_check.rs:8:31: 8:41}`, the trait `Send` is not implemented for `std::sync::MutexGuard<'_, u32>`
note: future is not `Send` as this value is used across an await
```

## Worked example 4: reading the four refusals
<!-- bite: 50a3deee-5711-454c-800a-6c39b0ffbdd1 -->

Each refusal is one of the lesson's promises with its teeth showing. E0728 is colouring at the boundary: `await` is syntax that only exists inside an async context, so the sync world's entry point (`fn main`) refuses it outright — the async programme must be handed to an executor, which is what `#[tokio::main]` does. The unused-future warning is laziness again: `log_it()` built a state machine and dropped it unpolled, and the compiler names the exact lines where nothing happened. E0038 is the trait lesson: a native async method's return type is an unnamed future per impl, which cannot be stored in a vtable, so the trait cannot be dyn-compatible — `#[async_trait]` buys the vtable by boxing. And the guard refusal is [[languages/03-rust/13-concurrency|lesson 13]]'s boundary applied to a future: the value held across the suspension point is not `Send`, so the whole future is not `Send`, and `spawn` — which requires `Send` whatever flavour of runtime hosts it — refuses it at compile time. Shortening the critical section, or Tokio's own mutex where the span is genuine, is the repair both times.

**Done when** the await has been moved inside an async `main` under a runtime, the forgotten call has gained its `.await` and printed its line, the native trait has been called on the concrete type and through the boxed `#[async_trait]` form, and the guard programme has been restructured so the lock is released before the await.

## The Rust in this lesson
<!-- bite: 44c9219a-bc5b-492f-a9b8-34db2adc3530 -->

1. **Futures do nothing until polled**: creation runs no body, each poll answers `Pending` or `Ready`, and `.await` is a loop over those answers inside the enclosing future.
2. **No executor in the language**: the standard library ships the trait and the syntax; Tokio — a library — builds the runtime, polls on its workers, and owns the timers and I/O. Mixing runtimes fails at runtime, the wart this choice buys.
3. **Sequential awaits are sequential**: two awaits in a row overlap nothing. `join!` and `try_join_all` overlap waits on one task (concurrency); `spawn` puts work on the runtime's threads (parallelism).
4. **Tasks are cheap state**: a spawned future is typically a few hundred bytes against an OS thread per waiter — the scaling argument for I/O-bound work, stated as the usual order of magnitude rather than a measured constant.
## The Rust in this lesson: continued
<!-- bite: 5ac6baf3-12a7-4789-a95d-02ff1ff012f0 -->

5. **Async traits split**: native async methods on concrete types, `#[async_trait]`'s boxed futures behind `dyn` — E0038 is the boundary between them.
6. **Streams bound the waits**: `buffer_unordered(n)` caps in-flight fetches, results arrive in completion order, and the collect-then-sort discipline from [[languages/03-rust/13-concurrency|lesson 13]] applies unchanged.

## Common pitfalls and traps
<!-- bite: 67ecab54-5c51-4acd-b2d2-823f0a95fd80 -->

1. **Reading two awaits as concurrent.** `let a = f().await; let b = g().await;` runs them one after the other, however fast each is. Overlap is `join!` — spelled, not implied by the types.
2. **Blocking a worker and blaming the runtime.** `std::thread::sleep` or a synchronous file read inside async parks a worker thread while tasks queue behind it. The async spellings, or `spawn_blocking`, are the fix; the stall itself is silent.
3. **Holding a std lock across an await.** In a spawned future it is the `Send` refusal just quoted; in a non-spawned context it compiles into a stall waiting on yourself. Tokio's mutex or a shorter section, never the std guard over a yield.
## Common pitfalls and traps: continued
<!-- bite: d48fa66e-4125-447f-bd7b-9731e5c94f3c -->

4. **Dropping a future unawaited.** `fetch()` as a statement builds the state machine and throws it away — the warning names it, the output's absence confirms it. Every created future needs an await, a join, a spawn or an explicit poll.
5. **Expecting `join!` to parallelise.** `join!` interleaves polls on one task; CPU-heavy work inside it still runs on one thread. Parallelism is spelled `spawn` (or [[languages/03-rust/13-concurrency|lesson 13]]'s threads), and the two wins should not be conflated.
6. **Reaching for `dyn` with a native async trait.** The trait is not dyn-compatible (E0038) however reasonable the design looks. Concrete calls take the native form; trait objects take `#[async_trait]`'s boxed future.

## Check your understanding
<!-- bite: 07aa68fd-294f-43c9-a562-971f7afdf545 -->

Try each one before you open the answer.

1. <!-- q: exact id="e786de29" answer="3" accept="3|three" -->
   A hand-written future answers `Pending` on its first poll, `Pending` again on its second, and `Ready(7)` on its third. Type the number of polls the executor makes before the value exists.
   <details><summary>Answer</summary>

   $3$. Creating the future polls it zero times; the executor's first two questions are refused and the third is answered — the trace worked example 1 prints line by line.

   </details>

2. <!-- q: mcq id="74631551" -->
   Who polls the futures in a Tokio programme, and where does that code live?
   - [ ] The compiler, woven into every async fn
   - [ ] The standard library's hidden executor
   - [x] The Tokio runtime — a library, since the standard library ships no executor

   <details><summary>Answer</summary>

   The runtime library. Rust defines the `Future` trait and the `await` syntax but no loop to drive them; `#[tokio::main]` builds that loop from Tokio and blocks on your async block inside it.

   </details>

3. <!-- q: gap id="1027a7f9" answers="join" accept="join|join!|tokio::join" -->
   Two fetches must overlap on one task without spawning. The combinator that polls both is ___.
   <details><summary>Answer</summary>

   `join!`. It polls both futures on the same task, interleaving their waits — concurrency. `spawn` would be the spelling for parallelism on another thread.

   </details>

4. <!-- q: exact id="b831030f" answer="E0728" accept="e0728" -->
   `let value = five().await;` is written inside a plain `fn main()`. Type the error code.
   <details><summary>Answer</summary>

   E0728, `await` is only allowed inside async functions and blocks. The colouring boundary in one code: an async value can only be driven from an async context with an executor behind it.

   </details>

5. <!-- q: mcq id="64067bdb" -->
   A spawned task holds a `std::sync::MutexGuard` across a `.await`. What does the compiler say?
   - [ ] Nothing; the guard moves with the task between threads
   - [x] The future is not `Send` — `MutexGuard` doesn't implement `Send`, and the `spawn` bound refuses it
   - [ ] A runtime deadlock warning, then the programme runs

   <details><summary>Answer</summary>

   A compile refusal. The guard sits live over the suspension point, so the future's state includes a non-`Send` value; `spawn` requires `Send` and rejects the future before any thread is involved.

   </details>

6. <!-- q: open id="f1372190" -->
   In your own words: what does function colouring cost a Rust codebase, and why did Go's design avoid paying it?

   <details><summary>Answer</summary>

   Model answer: an `async fn` can only be awaited from async context, so every caller must become async too, and the colour spreads until a library needs sync and async versions of the same operations — two halves to maintain and choose between at every call. Go has no async functions at all: goroutines block on I/O inside an ordinary function, so the same code shape serves both worlds and no caller changes colour.

   </details>

## Check your understanding: worked problems
<!-- bite: 20fa93a1-a04f-451c-9223-6ee472ef794a -->

1. <!-- q: exact id="9721785f" answer="2400" accept="2400" -->
   ```rust
   let (a, b) = tokio::join!(fetch_price("jollof"), fetch_price("beans"));
   println!("{}", a + b);
   ```
   `fetch_price` returns $1500$ for jollof and $900$ for beans. Type the printed sum.
   <details><summary>Answer</summary>

   $2400$. Adding the joined values one at a time: $1500 + 900 = 2400$, in argument order regardless of which fetch finished first.

   </details>

2. <!-- q: mcq id="3721f84f" -->
   ```rust
   async fn log_it() { println!("logged"); }
   fn main() { log_it(); println!("after call"); }
   ```
   What does running it print?
   - [ ] `logged`, then `after call`
   - [x] Only `after call` — the future was created and dropped unpolled
   - [ ] Nothing; the compiler rejects the programme

   <details><summary>Answer</summary>

   Only `after call`. Creating the future runs no body, and nobody awaits or polls it, so `logged` never happens — the compiler warns unused-`Future` at exactly that line. This programme is not async context either, so the call is simply discarded.

   </details>

3. <!-- q: exact id="7d7a63f3" answer="2" accept="2|two" -->
   A future is polled by an executor. Poll $1$ answers `Pending`, poll $2$ answers `Pending`, poll $3$ answers `Ready`. Type the number of `Pending` answers received before the value.
   <details><summary>Answer</summary>

   $2$. Two refusals precede the single `Ready` — the executor asks three times in all, and the first two answers are the waits worked example 1 prints.

   </details>

4. <!-- q: exact id="58fd2ad6" answer="2300" accept="2300" -->
   ```rust
   let (jollof, yam) = tokio::join!(fetch_price("jollof"), fetch_price("yam"));
   println!("{}", jollof + yam);
   ```
   `fetch_price` returns $1500$ for jollof and $800$ for yam. Type the printed sum.
   <details><summary>Answer</summary>

   $2300$. Adding the joined values: $1500 + 800 = 2300$, in argument order regardless of which fetch finished first.

   </details>

## Practice — independent task
<!-- bite: 910551e0-75a0-4a4b-9dbf-069c7a1ac648 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Write your own two-`Pending` future in the style of worked example 1, answering `Ready(41)`, and drive it with the hand loop.
2. In the `async-order` project, swap the two sleeps ($1$ ms for beans, $20$ ms for jollof) and predict the joined trace before running.
3. Call a native async trait method on a concrete value, then the same price through a boxed `#[async_trait]` trait object.
## Practice — independent task: continued
<!-- bite: 01a1e254-caaa-4717-bbee-622b3c349158 -->

4. Fetch the four dish prices through a stream with `buffer_unordered(1)`, collect, sort by dish, and print the report.

**Done when** your hand future has printed its two pendings and its ready value, the swapped trace matches your prediction line for line, both trait spellings have answered the same price, and the bounded stream's sorted report matches [[languages/03-rust/13-concurrency|lesson 13]]'s channel report.

## Your project so far
<!-- bite: a3d67f0c-7741-47c1-8706-cf5eb4a8f8e0 -->

```text
bill/
├── Cargo.toml                  ← lesson 14: tokio 1.54 resolved and added as a full-featured dependency
└── src/main.rs                 ← lesson 14: async fetch/report variant — lazy, sequential, joined, spawned, selected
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
└── async-traits/               ← lesson 14 worked example 3: native and boxed async traits, bounded stream, try_join_all
```

## Tradeoffs, limits and extensions
<!-- bite: 2750c10d-1036-4473-9eb8-582311a21b1e -->

Async trades the poll loop for scale at waiting. The wins are real and bounded: thousands of I/O waits can sit as state machines instead of parked threads, and `buffer_unordered` turns a flood of fetches into a chosen number in flight. The costs are equally concrete: every function up the call stack from a wait must turn async (colouring), errors arrive typed by futures and refusals like E0728 at the boundary, and the runtime is a dependency whose choice leaks into library code through timers and reactors.

The honest boundary of this lesson is its simulations. Every fetch here sleeps a millisecond against a fixed price table; no socket is opened, so the I/O machinery that makes async worthwhile in production — readiness, backpressure, cancellation — is present only as the timers and joins that stand in for it. What transfers unchanged is the shape: laziness, polls, bounded concurrency, and the sorting discipline for results that arrive in completion order.

## Before moving on
<!-- bite: 2fc1c69e-87b9-4414-ac3f-9ef04473ddff -->

The bill now waits by future instead of by thread: created silently, polled to readiness, joined two at a time, spawned onto the runtime, and bounded by a stream — with each of the three classic mistakes met as a refusal before it could be run. Underneath all of it sits machinery this lesson used but did not open: the `Pin` that keeps a self-referential state machine still, the unsafe contracts inside every smart pointer from [[languages/03-rust/12-smart-pointers-and-interior-mutability|lesson 12]], and the raw pointer the boundary table of [[languages/03-rust/13-concurrency|lesson 13]] refused to vouch for. Opening that floor is the next lesson's work.

**Next:** [[languages/03-rust/15-unsafe-and-ffi|15 — Unsafe and FFI]]. The five powers `unsafe` actually grants, and what every guarantee in this subject is ultimately standing on.

## Related
<!-- bite: 419d2dbe-e983-431d-8a7e-d28346db6154 -->
- [[languages/03-rust/13-concurrency|Concurrency]] — threads, and when to prefer them
- [[backend/frameworks/axum/index|Rust Backends]] — Axum, built on Tokio
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime & Concurrency Models]] — where this sits among the alternatives
- [[languages/02-go/06-goroutines-and-channels|Go: Goroutines]] — the no-colouring alternative
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 4c8bb4a3-18c0-441c-8541-44d67d3a9173 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0 — the lesson 14 `bill/` program, sequential/join programme and traits-and-streams programme with Tokio **1.54.1** (`features = ["full"]`), futures **0.3.34**, tokio-stream **0.1.19** and async-trait **0.1.92**, all resolved **offline from the local cargo cache** (no install was attempted against the network; the cache check found tokio present, which is why the real Tokio programmes run below rather than as labelled fragments), and `poll_check.rs` with the standard library alone. The `bill/` trace printed the lazy creation, the joined pair, the spawned $900$, the selected $700$ and the total $3900$; each Tokio programme's stdout was run $20$ times and was byte-identical every time, the stream and join results being sorted or taken in argument order rather than completion order. `poll_check.rs` printed the hand-driven `Pending`, `Pending`, `Ready(7)` and the async block's first-poll `Ready(9)`. The intentional failures behaved as quoted: E0728 for the await in a plain `main`, the unused-`Future` warning for the dropped call (that programme compiles and prints only its second line), E0038 for the native async trait behind `dyn`, and the `Send` refusal for the std guard held across an await inside a spawned task. The poll picture asserts that trace from the run. Corrections and limits against the original text: the threads-versus-async table's byte costs are softened to qualitative rows, since no stack or task size was measured here; the original stream sketch's bare `stream::iter` spelling is replaced by the runnable tokio-stream-plus-futures form worked example 3 runs; the other runtimes are named as landscape only, not run; and every price fetch is a millisecond sleep over a fixed table, so no network behaviour is claimed.
- **Level:** Advanced. **Covers:** Rust's async model, why the runtime isn't in the language, and the mistakes that make an async program slower than a blocking one. `[reference]` material, run-verified as above; the `bill/` programme remains the learner project built inside these lessons, not production experience.
