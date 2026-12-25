---
id: dc137e42-9983-4957-aed3-3ba80a5e33e0
---

# Option and Result

**`Option` is the type for a value that might be missing, `Result` for an action that might fail — and Rust makes you handle both, so neither can be forgotten.**

## Before you start
<!-- bite: 5dd614c8-a04a-4d0b-b444-744c2a6a7402 -->

You need the structs and enums from [[languages/03-rust/06-structs-enums-and-pattern-matching|06 — Structs, Enums and Pattern Matching]]: the `Order` record, the five-shape `OrderStatus`, and matches the compiler forced to be exhaustive. You should be able to say why `Option<T>` and `Result<T, E>` — the two enums named there — cannot be used as if the inner value were simply present. This lesson puts both to work in the bill flow: looking an order up crosses the counter, and a quantity that will not parse must travel back up as an error, not vanish.

After this lesson you will be able to:

1. Handle an `Option` with `match`, `if let` and the combinators, and say which of them borrows where a plain `match` would move.
2. Propagate a failure with `?` from a function returning `Result` — and from one returning `Option` — and expand any `?` into the `match` it stands for.
3. Convert between `Option` and `Result` with `ok_or`, and between error types with `From`, so one `?` can carry different failures.
4. Judge panic against `Result` on the lesson's line — bug versus expected condition — and reach for `expect` with a message over a bare `unwrap`.

## What Option and Result are
<!-- bite: f93e6eec-55f6-4f84-97fd-a24a44ad650a -->

[[languages/03-rust/06-structs-enums-and-pattern-matching|Lesson 06]] ended with stages: an order is pending, preparing, ready, served or cancelled, and the compiler made the reading code answer for all five. But what happens at the counter when there is no order with that id at all? Or when the quantity typed at the till says "two" instead of 2? Those are different kinds of trouble. The first is absence — a value that might not be there. The second is failure — an action that might not succeed. Rust refuses to blur either one into a default: absence is `Option<T>`, a present value wrapped in `Some` or honestly `None`, and failure is `Result<T, E>`, a success wrapped in `Ok` or the error itself in `Err`. Both are ordinary enums from [[languages/03-rust/06-structs-enums-and-pattern-matching|lesson 06]], and because they are different types from the values inside them, the compiler will not let code pretend the trouble case is not there.

## Think of it like this
<!-- bite: 9b8b8d21-9003-4347-9ecc-7f2bb74b596b -->

Think of the till slip. When a customer orders, the slip either has a line for their dish, or the space for it is blank — and the cashier must look at the slip and see which before doing anything else. When the card machine is used, the receipt either prints an amount or prints a failure slip, and again the next step depends on reading what printed. There is no third kind of slip, and nobody gets to add up a blank line as if it said zero.

**Where the analogy stops working.** A careless cashier can add up the blank line anyway, and the mistake surfaces at closing time. The compiler checks every slip before the programme runs: code that treats `Option<i32>` as an `i32` does not compile at all, and a `Result` left unhandled draws a `#[must_use]` warning. The checking happens once, at build time, instead of at closing time.

## Where we stopped
<!-- bite: e8190910-430f-461c-aa10-01a84c97d500 -->

`bill/src/main.rs` holds the [[languages/03-rust/06-structs-enums-and-pattern-matching|lesson 06]] program: the `Order` record with its newtype id, the five-shape `OrderStatus`, and `status_line` answering for every variant. `bill-experiments/` holds the struct tour and patterns programmes from [[languages/03-rust/06-structs-enums-and-pattern-matching|lesson 06]]. This lesson rewrites `main.rs` around looking orders up by id and totalling them under a parsed quantity, so `Option` and `Result` carry the bill flow's two kinds of trouble — and runs the combinator and propagation fragments whole as experiments.

## Terms used in this lesson
<!-- bite: d0639e0b-995f-469c-b246-40979dcd94e0 -->

1. **Option**: The type for a value that might be missing, written `Option<T>` where `T` is the type of the value when present. It is also known simply as **maybe**. A present value is `Some(v)`; an absent one is `None`, and the two are different types from `T` itself.
2. **Result**: The type for an action that might fail, written `Result<T, E>` where `T` is the success type and `E` is the error type. Success is `Ok(v)`; failure is `Err(e)` carrying the error value itself.
3. **Combinator**: A method that takes a transformation and applies it to the inner value when there is one, such as `map` turning an `Option<T>` into an `Option<U>`. Combinators replace hand-written matches for the common shapes of handling.
## Terms used in this lesson: continued
<!-- bite: d00b4004-939d-4e12-94d7-8d2fe4ccf3f2 -->

4. **Propagation**: Passing a failure upward unchanged instead of handling it at the spot where it occurs. The `?` operator is propagation spelled in one character.
5. **`#[must_use]`**: An attribute on `Result` (and others) meaning the value must not be silently thrown away. Ignoring a `Result` is a compiler warning, so there is no empty catch block to hide in.
6. **Panic**: An unwind-and-abort stop on a programming error, triggered by `unwrap` on a missing value, `expect`, `panic!` itself, or indexing gone wrong. A panic says the programme is in a state it did not design for.

## `Option<T>` — absence in the type system
<!-- bite: a1916458-9a8d-4187-b351-8c8988288bf0 -->

```rust
// fragment — how the standard library defines the type. Used whole below and in lesson 06.
enum Option<T> { Some(T), None }
```

`Option<T>` and `T` are **different types**. You cannot use an `Option<i32>` as an `i32` — you have to handle the `None` case first, and the compiler won't let you skip it. That's the whole story on null-pointer errors. There is no null, so there's nothing to dereference.

```rust
// fragments — not a complete program. Run whole in the bill program and worked example 1.
let maybe: Option<i32> = Some(5);

match maybe {
    Some(n) => println!("{n}"),
    None => println!("nothing"),
}

if let Some(n) = maybe { println!("{n}"); }

let n = maybe.unwrap_or(0);
```

## `Option<T>`: the methods worth knowing
<!-- bite: ba691f18-6820-4a2a-b162-06fb1301d08d -->

Writing `match` for every `Option` gets tedious, so the combinators matter. The spellings as a reference list; worked example 1 runs them whole:

```rust
// reference spellings — signatures, not a complete program. Run whole in worked example 1.
opt.is_some() / opt.is_none()

opt.unwrap()                  // panics on None — see below
opt.expect("config missing")  // panics with YOUR message — always prefer this to unwrap
opt.unwrap_or(default)
opt.unwrap_or_else(|| expensive())   // lazy — the closure only runs on None
opt.unwrap_or_default()

opt.map(|v| v * 2)            // Option<T> -> Option<U>
opt.and_then(|v| lookup(v))   // flatMap — for a function that itself returns Option
```

## `Option<T>`: the methods worth knowing, continued
<!-- bite: 3542f91f-f4ae-49a1-ad74-baeb5cf03ba9 -->

The rest of the reference list:

```rust
// reference spellings — signatures, not a complete program. Run whole in worked example 1.
opt.filter(|v| *v > 5)
opt.or(other) / opt.or_else(|| other())

opt.ok_or(MyError::Missing)          // Option<T> -> Result<T, E>
opt.ok_or_else(|| MyError::Missing)  // lazy version

opt.as_ref()      // Option<T> -> Option<&T>, so you don't move out of it
opt.as_mut()
opt.take()        // moves the value out, leaving None behind
opt.replace(v)
opt.cloned() / opt.copied()   // Option<&T> -> Option<T>
```

## `Option<T>`: borrowing instead of moving
<!-- bite: 9ceaabd7-d6b9-47cf-a3d0-60dac2555bf6 -->

`as_ref()` is the one that gets people. `match opt { Some(s) => ... }` on an `Option<String>` **moves** the String out. `match opt.as_ref()` borrows instead. Chaining reads well once it's familiar:

```rust
// fragment — not a complete program. The same chain runs whole in worked example 1.
let name = config
    .get("user")
    .and_then(|u| u.get("name"))
    .map(|n| n.to_uppercase())
    .unwrap_or_else(|| "anonymous".to_string());
```

**Done when** shown any one of these methods, you can say what it returns for `Some` and for `None`, and which of the two cases runs a closure stored in `unwrap_or_else`.

## `Result<T, E>` — failure in the type system
<!-- bite: 6c2b0902-4281-487c-bff1-91945c8f5d0b -->

```rust
// fragment — how the standard library defines the type. Used whole below.
enum Result<T, E> { Ok(T), Err(E) }
```

Rust has no exceptions. A function that can fail returns `Result`, and `Result` is `#[must_use]` — ignoring one is a compiler warning.

```rust
// fragment — not a complete program (Config and parse belong to a larger program).
// The bill program below runs this shape whole with total_for.
fn read_config(path: &str) -> Result<Config, io::Error> {
    let contents = fs::read_to_string(path)?;
    Ok(parse(&contents))
}
```

## `Result<T, E>`: the combinators
<!-- bite: e102d425-fb72-4b62-aeb8-374de39bef96 -->

The same combinators exist, plus:

```rust
// reference spellings — signatures, not a complete program.
res.is_ok() / res.is_err()
res.unwrap() / res.expect("msg")
res.unwrap_or(default) / res.unwrap_or_else(|e| fallback(e))
res.map(|v| ...)            // transforms Ok
res.map_err(|e| ...)        // transforms Err — you'll use this constantly
res.and_then(|v| next(v))
res.ok()                    // Result<T, E> -> Option<T>, discarding the error
res.err()
res?                        // the important one
```

## The `?` operator
<!-- bite: a453af59-471a-4959-903e-540a806117d9 -->

```rust
// fragment — not a complete program. Worked example 2 runs this shape whole.
fn read_username() -> Result<String, io::Error> {
    let mut s = String::new();
    File::open("user.txt")?.read_to_string(&mut s)?;
    Ok(s)
}
```

`?` means: **if `Ok`, unwrap it and continue; if `Err`, return it from this function immediately.**

Without it:

```rust
// fragment — the match ? stands for. Worked example 2's text expands its own ? the same way.
let mut f = match File::open("user.txt") {
    Ok(f) => f,
    Err(e) => return Err(e),
};
```

## The `?` operator: on `Option` too
<!-- bite: 45e7a965-78dc-4258-bcb5-7bbd88347f38 -->

`?` is the reason Rust's error handling doesn't feel like Go's. The happy path stays on one line and reads linearly, while errors still propagate explicitly — you get the readability of exceptions with the visibility of return values. Compare with [[languages/02-go/05-errors|Go's `if err != nil`]], which is the same semantics without the sugar.

`?` also works on `Option`, returning `None` early:

```rust
// fragment — not a complete program. Run whole in lesson 06 worked example 2.
fn first_char(s: &str) -> Option<char> {
    s.chars().next()?.to_lowercase().next()
}
```

## `?` and error conversion
<!-- bite: 8704bcf5-a595-41f6-824a-5d55a0400147 -->

The part that makes `?` powerful: it calls `From::from` on the error, so it converts automatically if a conversion exists.

```rust
// fragment — not a complete program. The same conversions run whole in lesson 08.
enum AppError { Io(io::Error), Parse(ParseIntError) }

impl From<io::Error> for AppError {
    fn from(e: io::Error) -> Self { AppError::Io(e) }
}

fn run() -> Result<i32, AppError> {
    let s = fs::read_to_string("n.txt")?;   // io::Error -> AppError, automatically
    let n: i32 = s.trim().parse()?;         // ParseIntError -> AppError, automatically
    Ok(n)
}
```

Writing those `From` impls by hand is boilerplate, which is why `thiserror` exists — [[languages/03-rust/08-error-handling-in-practice|lesson 08]] takes it up. `?` needs the enclosing function to return a compatible `Result` (or `Option`). It doesn't work in a `main` that returns `()` — but `fn main() -> Result<(), Box<dyn Error>>` is allowed and is the usual fix, and worked example 2 runs exactly that shape.

## When to panic
<!-- bite: 6ba182cd-f7fc-41c2-8f61-86a6a72d970a -->

`unwrap`, `expect`, `panic!`, and slice indexing all abort on failure. The line:

**Panic when it's a bug** — an invariant you're certain of, an impossible state, a programming error. The program is in a state you didn't design for and continuing is worse than stopping.

**Return `Result` when it's an expected condition** — a missing file, bad user input, a failed network call. Not bugs; the world being the world.

## When to panic: the startup exception
<!-- bite: aab2ef02-8ae3-425c-9f6d-d2fc5907df10 -->

The line above, in code, at the one place a panic is the right answer:

```rust
// fragment — not a complete program (the port comes from the environment at run time).
let port: u16 = env::var("PORT")
    .expect("PORT must be set")     // OK at startup — can't run without it
    .parse()
    .expect("PORT must be a number");
```

Startup-time `expect` with a clear message is fine and idiomatic — failing loudly and immediately beats a confusing failure later. **`unwrap()` in a request handler or a library is not fine.** It panics with no context, and in a server that's an unhandled 500 at best.

> Rules of thumb: `expect` over `unwrap` always, because the message is what future-you reads in the log. Never `unwrap` in library code. Prototype with `unwrap`, then grep for it before shipping — `#![deny(clippy::unwrap_used)]` makes that automatic.

## Why this is better than exceptions
<!-- bite: f3ff0920-594a-4a6f-9520-acf13ae07aa3 -->

The comparison with [[languages/01-java/01-language/07-exceptions|Java's exceptions]] is worth making explicitly:

- **A function's signature tells you it can fail.** No hidden control flow, no reading the body to find out.
- **You cannot silently ignore it.** `#[must_use]` warns; there's no empty catch block.
- **No unwinding surprises.** No `finally` semantics to reason about, no exception thrown from a destructor.
- **Errors are values.** Store them, collect them, return them in a `Vec` — no special mechanism needed.

The cost is that error types have to be composed by hand, which is what the next note is about.

## The bill program now looks orders up
<!-- bite: c49643f8-b474-41f6-9160-62e35cf716a1 -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. Finding an order is `Option` work, totalling under a typed quantity is `Result` work, and `ok_or` plus two `?`s join them in one function:

```rust
#[derive(Debug, Clone)]
struct Order {
    id: u64,
    dish: String,
    quantity: u32,
    price_cents: u32,
}

impl Order {
    fn total_cents(&self) -> u32 {
        self.quantity * self.price_cents
    }
}

fn find_order<'a>(orders: &'a [Order], id: u64) -> Option<&'a Order> {
    orders.iter().find(|o| o.id == id)
}

fn parse_quantity(text: &str) -> Result<u32, std::num::ParseIntError> {
    text.trim().parse()
}

fn total_for(orders: &[Order], id: u64, qty_text: &str) -> Result<u32, Box<dyn std::error::Error>> {
    let order = find_order(orders, id).ok_or("no such order")?;
    let qty = parse_quantity(qty_text)?;
    Ok(order.price_cents * qty)
}

fn main() {
    let orders = vec![
        Order { id: 7, dish: "jollof rice".to_string(), quantity: 2, price_cents: 1500 },
        Order { id: 8, dish: "beans".to_string(), quantity: 1, price_cents: 900 },
    ];

    match find_order(&orders, 7) {
        Some(o) => println!("found {} ({} left)", o.dish, o.quantity),
        None => println!("nothing"),
    }

    if let Some(o) = find_order(&orders, 9) {
        println!("found {}", o.dish);
    } else {
        println!("order 9 is not here");
    }

    println!("missing total fallback {}", find_order(&orders, 9).map(|o| o.total_cents()).unwrap_or(0));

    let maybe_dish: Option<String> = find_order(&orders, 7).map(|o| o.dish.clone());
    match maybe_dish.as_ref() {
        Some(d) => println!("borrowed dish {d}"),
        None => println!("no dish"),
    }
    println!("still owned {maybe_dish:?}");

    match total_for(&orders, 7, "3") {
        Ok(t) => println!("total for 3 more jollof {t}"),
        Err(e) => println!("error {e}"),
    }
    match total_for(&orders, 7, "two") {
        Ok(t) => println!("total {t}"),
        Err(e) => println!("error {e}"),
    }
    match total_for(&orders, 99, "3") {
        Ok(t) => println!("total {t}"),
        Err(e) => println!("error {e}"),
    }
}
```

**Done when** the found order reads by both `match` and `if let`, the missing order falls back to $0$ and to its error line, the borrowed dish still leaves `maybe_dish` owned on the next line, and the three totals show the `Ok` path and both `Err` paths of `total_for`.

## Seeing Result propagation
<!-- bite: 543045c2-e501-4506-8524-bd233e26325a -->

The two roads through `total_for` pictured: the happy path unwraps twice and computes $4500$, each failure path returns at the `?` that met it:

![The Result propagation flow pictured as find_order with ok_or feeding parse_quantity with the question mark, the Ok path continuing to a total of 1500 times 3 equals 4500, and both failure paths returning the error at once with no total computed](images/rust-result-flow.svg)

## Worked example 1: the combinators
<!-- bite: a22d9fc6-4e3e-4f03-b998-c9d91977ff41 -->

Save as `bill-experiments/combinators_check.rs` and run it from `bill-experiments/` with `rustc combinators_check.rs && ./combinators_check`:

```rust
use std::collections::HashMap;

fn main() {
    let mut user = HashMap::new();
    user.insert("name".to_string(), "Ada".to_string());
    let mut config = HashMap::new();
    config.insert("user".to_string(), user);

    let name = config
        .get("user")
        .and_then(|u| u.get("name"))
        .map(|n| n.to_uppercase())
        .unwrap_or_else(|| "anonymous".to_string());
    println!("name {name}");

    let missing = config
        .get("shop")
        .and_then(|u| u.get("name").cloned())
        .unwrap_or_else(|| "anonymous".to_string());
    println!("missing {missing}");

    let present: Option<i32> = Some(4);
    let mut calls = 0;
    let v = present.unwrap_or_else(|| {
        calls += 1;
        99
    });
    println!("present {v} fallback calls {calls}");

    let absent: Option<i32> = None;
    let v2 = absent.unwrap_or_else(|| {
        calls += 1;
        99
    });
    println!("absent {v2} fallback calls {calls}");

    println!("is_some {} is_none {}", present.is_some(), absent.is_none());
    println!("filtered {:?}", present.filter(|v| *v > 5));
    println!("or_else {:?}", absent.or_else(|| Some(7)));
    println!("ok_or {:?}", absent.ok_or("missing value"));
    println!("copied {:?}", Some(&3).copied());

    let mut tray: Option<String> = Some("jollof".to_string());
    match tray.as_ref() {
        Some(d) => println!("borrowed {d}"),
        None => println!("empty tray"),
    }
    println!("still owned {tray:?}");
    println!("taken {:?}", tray.take());
    println!("after take {tray:?}");
    println!("replaced {:?}", tray.replace("beans".to_string()));
    println!("after replace {tray:?}");

    println!("expect works {}", present.expect("present by construction"));
}
```

## Worked example 1: the trace
<!-- bite: 6b2a10c0-ca0d-45d6-bafa-cea2ce4a4451 -->

```text
name ADA
missing anonymous
present 4 fallback calls 0
absent 99 fallback calls 1
is_some true is_none true
filtered None
or_else Some(7)
ok_or Err("missing value")
copied Some(3)
borrowed jollof
still owned Some("jollof")
taken Some("jollof")
after take None
replaced None
after replace Some("beans")
expect works 4
```

## Worked example 1: reading the trace
<!-- bite: 885f9ecf-7fef-42f0-8352-14b126db5544 -->

The chain reads left to right: the nested lookup finds Ada, `map` uppercases her, and the fallback closure never runs — the counter staying at $0$ after the `Some` case is that laziness made visible. The `None` case then pays exactly one call for the same closure. `filter` discards the $4$ because $4 > 5$ is false, leaving `None` rather than the value. `ok_or` converts absence into the error text.

## Worked example 1: the trace, continued again
<!-- bite: 9244d9b5-47e7-44f9-b0f4-0a69ffebfec1 -->

The tray sequence is the move-versus-borrow lesson in four lines: `as_ref` reads through a borrow and the `String` is still owned afterwards, `take` moves it out leaving `None`, and `replace` hands back the old `None` while installing beans.

## Worked example 1: the trace, continued
<!-- bite: 8fe50231-a99e-4da0-96c6-38e700ad70a5 -->

One correction against the sketch above: the second lookup clones with `cloned()` before its fallback, because `get` hands back a `&String` and the fallback must produce the same owned `String` the first chain's `map` produces — without it the two chains disagree on the element type and the programme does not compile.

## Worked example 2: propagation whole
<!-- bite: 15923f21-ddb2-4e36-9d47-87effea64fc9 -->

Save as `bill-experiments/propagate_check.rs` and run it from `bill-experiments/` with `rustc propagate_check.rs && ./propagate_check`. The programme writes its own fixture file, runs the happy path, rewrites the fixture with a bad quantity, and runs again — this second run is an **intentional failure**, and the programme stops there:

```rust
use std::error::Error;

fn run() -> Result<String, Box<dyn Error>> {
    let text = std::fs::read_to_string("bill-orders.txt")?;
    let first = text.lines().next().ok_or("empty bill file")?;
    let n: i32 = first.trim().parse()?;
    Ok(format!("first order quantity {n}"))
}

fn main() -> Result<(), Box<dyn Error>> {
    std::fs::write("bill-orders.txt", "5\n3\n")?;
    println!("{}", run()?);

    std::fs::write("bill-orders.txt", "two\n3\n")?;
    println!("{}", run()?);
    Ok(())
}
```

## Worked example 2: the trace
<!-- bite: b0366b5a-eea5-4d15-8679-a504d7e44a0b -->

On the standard output stream:

```text
first order quantity 5
```

Then the programme stops, with this on the standard error stream and exit code $1$:

```text
Error: ParseIntError { kind: InvalidDigit }
```

Read the second run backwards through its three `?`s. The file read succeeds. The line exists, so `ok_or` hands the text through. The parse is the `?` that fails: `ParseIntError` converts into `Box<dyn Error>` through `From`, and `run` returns it immediately — the `println!` in `main` never executes. `main` itself returns a `Result`, so the runtime prints `Error: ` followed by the error's debug form and exits $1$. That one line is the whole `?` story with the machinery showing: succeed quietly three times, fail once, and the failure walks out through every frame that promised to carry it.

## Worked example 3: the panic
<!-- bite: 2ed76ea0-f981-4076-8e7d-dda97b6502a7 -->

Save the last experiment as `bill-experiments/panic_check.rs` and run it from `bill-experiments/` with `rustc panic_check.rs && ./panic_check`. It is an **intentional failure**, by `expect` on a `None`:

```rust
fn main() {
    let order: Option<String> = None;
    println!("{}", order.expect("order must exist to print the bill"));
}
```

```text
thread 'main' panicked at panic_check.rs:3:26:
order must exist to print the bill
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

The programme compiled, started, and then stopped on line $3$ with exit code $101$ — three digits of difference from worked example 2's $1$ are the whole panic-versus-`Result` line in miniature: $1$ is an expected condition reported, $101$ is a bug admitted. The path and thread id the full message carries are trimmed here; the message after the colon is yours, which is the entire argument for `expect` over `unwrap` in one glance.

**Done when** the panic has been seen whole, you can say which of the two exit codes means "handled failure" and which means "bug", and the message on line $3$ reads as the log line a future reader needs.

## The Rust in this lesson
<!-- bite: a2d8b398-bf5c-4faa-8442-8d4110d355e2 -->

1. **Absence as a type**: `Option<T>` is not `T`, so no use of the value compiles until `None` has an answer — `match`, `if let`, or a combinator.
2. **Failure as a type**: `Result<T, E>` travels in signatures, is `#[must_use]`, and carries the error as a value that can be stored, converted and returned.
3. **Combinators**: `map`, `and_then`, `filter`, `or_else`, `ok_or` and their lazy `unwrap_or_else` kin replace the routine matches, with `as_ref` and `cloned` policing the borrow-versus-move line.
4. **The `?` operator**: unwrap on `Ok` and continue, return on `Err` and stop — through `From` conversion into whatever error type the enclosing function promised.
## The Rust in this lesson: continued
<!-- bite: 8c12c6e8-daec-4d21-ba1b-87fb05455495 -->

5. **`?` on both enums**: in a `Result` function it returns the error; in an `Option` function it returns `None`; in `main` returning `Result<(), Box<dyn Error>>` it reaches the runtime's `Error:` line with exit $1$.
6. **Panic's line**: bugs panic with a message worth reading — `expect` over `unwrap`, always — while expected conditions return `Result`, and $101$ against $1$ keeps the two apart in the log.

## Common pitfalls and traps
<!-- bite: 3ab149c8-ebcf-4d02-99a3-89c56197b07a -->

1. **Bare `unwrap` outside a prototype.** The panic message names the line and nothing else — no order id, no context. `expect` costs one string and buys the sentence future-you actually needs.
2. **Trying `?` in a `main` that returns `()`.** There is no error channel to propagate into. Give `main` the `Result<(), Box<dyn Error>>` signature, as worked example 2 does, or handle the error where it stands.
3. **Matching an `Option<String>` by value when only reading.** `Some(s)` moves the string out; the next line that reaches for it refuses to compile. Borrow with `as_ref()` or match on a reference.
## Common pitfalls and traps: continued
<!-- bite: d87fc5a3-ddda-4258-a968-772f483326ff -->

4. **Paying for eager defaults.** `unwrap_or(expensive())` builds the expensive value on every call, even when the `Some` arm wins. The `_else` forms take a closure and pay only on the missing arm — the counter in worked example 1 is the receipt.
5. **Using `?` on `Option` inside a `Result` function (or the reverse).** Each `?` returns from the enclosing function in that function's own coin: `Err` out of `Result`, `None` out of `Option`. Crossing between them is `ok_or`'s job, as in `total_for`.
## Common pitfalls and traps: continued again
<!-- bite: 56d092c4-a56a-42ef-a6c1-8647e14f76cc -->

6. **Ignoring the warning.** A `#[must_use]` `Result` dropped on the floor compiles with a warning that reads, in effect, "this may be the error you meant to keep". Warnings-as-errors in review exists precisely for this line.
7. **Panicking on the world's conditions.** A missing file or a mistyped quantity is not a bug in your programme; it is the world. Return it as `Result` and let the caller decide — panic is for states you are certain cannot happen.

## Check your understanding
<!-- bite: f868c5df-20bc-44c8-bb38-654af3a98610 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3559a17c" -->
   `let n: i32 = maybe;` where `maybe` is an `Option<i32>`. What happens?

   - [ ] It compiles and panics later if the value is `None`
   - [x] It does not compile: `Option<i32>` and `i32` are different types, and the `None` case must be handled first
   - [ ] It compiles, taking the inner value or a default of $0$

   <details><summary>Answer</summary>

   A compile refusal. Absence is a different type, so using the value requires a `match`, an `if let`, or a combinator such as `unwrap_or` that answers for `None` in so many words.

   </details>

2. <!-- q: gap id="81b23bb4" answers="returns it|return it" accept="returns it from the function|return it immediately" -->
   Applied to an `Err`, the `?` operator ___ from this function immediately, without executing the rest of the body.

   <details><summary>Answer</summary>

   Returns it. On `Ok` the operator unwraps and continues; on `Err` it returns the error from the enclosing function at once — that asymmetry is the whole operator.

   </details>

3. <!-- q: mcq id="24008bf2" -->
   `fn main() -> Result<(), Box<dyn Error>>` sees a `?` fail inside a helper. What does the learner observe?

   - [x] The helper's error converted and returned, `main`'s runtime printing an `Error:` line, exit code $1$
   - [ ] A panic with exit code $101$ and a backtrace note
   - [ ] Nothing: `main` swallows the error silently

   <details><summary>Answer</summary>

   The first. A `Result`-returning `main` reports the propagated error itself, which is worked example 2's stderr line and its exit code $1$ — handled failure, not a crash.

   </details>

4. <!-- q: mcq id="9795c8a2" -->
   Why is `expect("order must exist")` preferred over `unwrap()` at a startup check?

   - [ ] It avoids the panic entirely
   - [x] Both panic, but `expect`'s message becomes the panic's reported sentence
   - [ ] It converts the failure into a `Result` for the caller

   <details><summary>Answer</summary>

   The message. Both stop the programme; `expect` states in words what was assumed, and that sentence is what the log — and future-you — reads. Worked example 3 is the whole comparison in two lines.

   </details>

5. <!-- q: open id="0fd103d6" -->
   In your own words: a config file is missing at startup, and an array index computed from that config is out of range. Which one panics, which returns `Result`, and why does the line fall there?

   <details><summary>Answer</summary>

   Model answer: the missing config returns `Result` — the world can do that, and the caller (often the operator reading the message) decides what follows. The out-of-range index panics, because slicing past the end means the programme's own invariant was wrong, a bug rather than a condition. The test is certainty: what you are sure cannot happen may panic; what the world can produce must be returned.

   </details>

6. <!-- q: exact id="55a6d2e8" answer="0" accept="0|zero" -->
   ```rust
   let present: Option<i32> = Some(4);
   let mut calls = 0;
   let v = present.unwrap_or_else(|| { calls += 1; 99 });
   ```
   Type the final value of `calls`.

   <details><summary>Answer</summary>

   $0$. The closure runs only on `None`, and `present` is `Some(4)`, so `v` is $4$ and the counter never moves — the laziness worked example 1 measures.

   </details>

## Check your understanding: worked problems
<!-- bite: aa34bfe5-9e13-428f-a8f6-34657dcc1048 -->

1. <!-- q: exact id="ff386867" answer="3600" accept="3600" -->
   An order costs $900$ cents. `total_for` parses the quantity text `"4"` successfully and multiplies price by quantity. Type the total in cents.

   <details><summary>Answer</summary>

   $3600$ cents. The parse succeeds, `?` unwraps $4$, and $900 \times 4 = 3600$.

   </details>

2. <!-- q: exact id="c347705c" answer="InvalidDigit" accept="invaliddigit|InvalidDigit" -->
   A `Result`-returning `main` propagates a failed parse of the text `"two"` into `i32`. Its stderr line is `Error: ParseIntError { kind: ___ }`. Type the kind.

   <details><summary>Answer</summary>

   `InvalidDigit`. The text is not a number in any digit position, which is the parse error worked example 2 ran whole.

   </details>

3. <!-- q: mcq id="0e28c3ee" -->
   ```rust
   let present: Option<i32> = Some(4);
   let out = present.filter(|v| *v > 5).map(|v| v * 10).unwrap_or(7);
   ```
   What is `out`?

   - [ ] $40$
   - [x] $7$
   - [ ] $4$

   <details><summary>Answer</summary>

   $7$. The filter's test fails ($4 > 5$ is false), so the chain holds `None`, the `map` passes `None` through untouched, and `unwrap_or` supplies the $7$.

   </details>

4. <!-- q: exact id="1e7fe405" answer="Some(beans)" accept="Some(beans)|Some(\"beans\")" -->
   ```rust
   let mut tray: Option<String> = Some("jollof".to_string());
   let old = tray.replace("beans".to_string());
   println!("{tray:?}");
   ```
   Type what prints.

   <details><summary>Answer</summary>

   `Some("beans")`. `replace` installs the new value and hands the old `Some("jollof")` back into `old`, leaving the tray itself holding beans.

   </details>

## Practice — independent task
<!-- bite: 3fe3b13f-7c36-4b4f-b518-932f4fa12f49 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. In the `bill/` programme, change `total_for`'s quantity text to `"two"` for order $8$ and predict the printed line in a comment before running; then repair it to `"2"` and check the $1800$ total.
2. Write `bill-experiments/chain_check.rs`: a three-level nested lookup in the shape of worked example 1 that falls back to `"anonymous"` at the deepest missing level, printing which level supplied the answer.
## Practice — independent task: continued
<!-- bite: f0eb893f-b052-42ad-8127-44d90891fef7 -->

3. Rewrite worked example 2's `run` without any `?`, expanding each one into the `match` it stands for, run both fixture versions, and confirm the outputs and exit code are unchanged.
4. Change worked example 3's `expect` to a `match` that prints the missing-order line and exits normally, then write one sentence beside the code on which of the two exit codes the programme now produces and why that is the right coin for a missing order.

**Done when** the bad parse is predicted and then seen as its `Err` line before the repair prints $1800$, the nested chain names its supplying level, the match-expanded `run` reproduces both the quantity line and the `Error:` line with exit $1$, and the handled missing order exits $0$ with its sentence written.

## Your project so far
<!-- bite: 2c3deff7-1d88-447b-8372-4d8214794422 -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 07: find_order, parse_quantity, total_for with ok_or and ?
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
└── propagate_check.rs          ← lesson 07 worked example 2: ? through run into a Result main, Error line, exit 1
```

## Tradeoffs, limits and extensions
<!-- bite: 58f7973c-8a4b-4f5d-9be5-ded0c82be1d5 -->

The cost of both types is ceremony at every seam: a lookup that used to return a value now returns an `Option` the caller must answer for, and a fallible step advertises its `Err` in its signature whether the caller likes it or not. What that ceremony buys is the disappearance of two bug classes — the forgotten null check and the swallowed exception — replaced by compile-time questions. The combinators are where the ceremony gets paid down: chains read as sentences once the shapes are familiar, though a chain past four or five links usually wants a named intermediate or a helper function instead. The honest limit is composition: `?` converts one error type into the function's promised type, and the moment a function can fail three different ways, somebody has to design the enum that holds all three. That design work — hand-rolled first, then generated — is the next lesson.

## Before moving on
<!-- bite: d0fc3211-9dca-4402-bd9b-c6b59a1d7799 -->

The bill flow now carries its two troubles in its types: a missing order is an `Option` nobody can use as a dish, a bad quantity is an `Err` that `?` walks out of the function before any total is computed, and a genuine bug announces itself with a message and exit $101$ instead. Failures compose by hand so far — a `From` here, a `Box<dyn Error>` there — and real programmes need error types with context, sources and one-line conversions instead of boilerplate.

**Next:** [[languages/03-rust/08-error-handling-in-practice|08 — Error Handling in Practice]]. Hand-rolled error enums, the `thiserror` and `anyhow` split, and errors mapped to responses, on the same bill loader.

## Related
<!-- bite: 25a78ac6-13fa-4106-a1fd-12f099adc59b -->
- [[languages/03-rust/08-error-handling-in-practice|Error Handling in Practice]] — `thiserror`, `anyhow`, and real error types
- [[languages/03-rust/06-structs-enums-and-pattern-matching|Structs, Enums and Pattern Matching]] — the enums these are built from
- [[languages/02-go/05-errors|Go: Errors]] — the same philosophy without `?`
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 4dff5f60-3fed-4609-97e3-3a948e84742e -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 07 `bill/` program built by cargo printed the found order by both forms, the missing-order fallback and error, the borrowed-then-still-owned dish, and the three `total_for` outcomes ($4500$, the invalid-digit line, the no-such-order line); `combinators_check.rs` printed the name uppercased through the nested chain, the lazy counter staying at $0$ then rising to $1$, the filtered `None`, the `ok_or` error, and the take-and-replace tray sequence; `propagate_check.rs` printed the quantity $5$ line, then stopped with `Error: ParseIntError { kind: InvalidDigit }` on stderr at exit $1$; the intentional panic printed its thread line trimmed of path and thread id, with the expected message at line $3$, exit $101$. Two corrections against the original text: the missed-config chain in worked example 1 clones the looked-up name with `cloned()` before its fallback, because `get` returns a `&String` and the chain must end in an owned `String` like the found case, a disagreement the original sketch would not have compiled past; and every fragment that named undefined types (`Config`, `parse`, `File` and a live path) is labelled a fragment, with its runnable shape being `total_for` in the bill program and `run` in worked example 2.
- **Level:** Beginner → Intermediate. **Covers:** No null, no exceptions. Two enums and one operator that replace both. `[reference]` material, run-verified as above; the `bill/` program remains the learner project built inside these lessons, not production experience.
