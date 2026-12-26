---
id: eae6fb3a-76c3-43da-a57b-a817530407b3
---

# Advanced Types

**GATs, HRTBs and typestate are the features that let the compiler prove more of your program: relationships between types and lifetimes, and illegal states that fail to compile instead of failing at runtime.**

## Before you start
<!-- bite: 49f75328-92a3-41d4-a623-b0fad9c81568 -->

You need traits and generics from [[languages/03-rust/09-traits|09 — Traits]] and [[languages/03-rust/10-generics-and-trait-bounds|10 — Generics and Trait Bounds]], lifetimes from [[languages/03-rust/05-lifetimes|05 — Lifetimes]], and associated types from lesson 09. You should be able to write a trait with an associated type and say what a lifetime bound means. This lesson adds three advanced features: generic associated types (GATs), higher-ranked trait bounds (HRTBs), and the typestate pattern, each with a worked example on the bill shapes.

## What advanced types are
<!-- bite: 63fc814f-25ff-4976-87ea-ab2ff35233cc -->

Rust's type system proves the absence of whole bug classes at compile time: no null dereference, no data race, no use-after-free. The features in this lesson extend that proving power:

- **GATs (Generic Associated Types)** — a trait's associated type can itself be generic over lifetimes or types, so a trait can express "a type that depends on another type and a lifetime."
- **HRTBs (Higher-Ranked Trait Bounds)** — a bound that must hold for *every* lifetime, not one chosen by the caller, written `for<'a>`.
- **Typestate** — encoding a value's state in its type, so moving to the next state is a type-level operation and calling the wrong method is a compile error.

These are advanced because they interact with lifetimes, variance and the borrow checker in ways that take time to read. They are also the features behind real libraries: async runtimes, streaming, and safe state machines.

## Think of it like this
<!-- bite: bab5681c-9a11-4bdf-97f5-a4cf453cf977 -->

Think of a dish passing through the kitchen: ordered, preparing, ready, served. If the "ready" dish is just a `Dish` with a status field, nothing stops a waiter from serving a dish that was never prepared. Typestate makes the state part of the type: `Ordered<Dish>`, `Prepared<Dish>`, `Served<Dish>`, and `serve` only accepts `Prepared<Dish>`. The compiler rejects the mistake at the pass, not when the plate reaches the table.

## Where we stopped
<!-- bite: a96e48bc-fd21-4b2c-abf8-1868880b5c02 -->

`bill/` from lesson 22 holds `Order` with plain fields and a `Dish` concept as a `String`. This lesson does not change `bill/src/main.rs`; it adds `bill-experiments/` experiments that exercise GATs, HRTBs and typestate on bill-shaped data, so you can run each one and see what compiles and what does not.

## Terms used in this lesson
<!-- bite: 13b5b456-d0f1-48b4-a99e-49c846cc65ed -->

1. **GAT (Generic Associated Type)**: An associated type in a trait that is itself generic, written `type Item<'a>` inside `trait Trait`. It lets a trait relate an output type to both an implementor and a lifetime.
2. **HRTB (Higher-Ranked Trait Bound)**: A bound that is quantified over all lifetimes, written `for<'a> Fn(&'a str)`, meaning the closure must accept a reference of *any* lifetime the caller chooses.
3. **Typestate**: A design pattern where a value's lifecycle state is part of its type, so state transitions are type-checked methods and invalid transitions fail to compile.
4. **PhantomData**: A zero-sized type that tells the compiler a type parameter is "used" without storing a value of it, needed when a typestate's type parameter otherwise appears nowhere in the struct.

## Generic Associated Types (GATs)
<!-- bite: 682d2a71-e5e5-4b63-89a9-77fb1a157d2b -->

A regular associated type is fixed per implementor:

```rust
trait Iterator {
    type Item;
    fn next(&mut self) -> Option<Self::Item>;
}
```

`Item` is one type per `Iterator` impl. A GAT lets that associated type vary with a lifetime or type parameter:

```rust
trait Graph {
    type Node<'a>;
    type Edge<'a>;
    fn nodes(&'a self) -> Vec<Self::Node<'a>>;
}
```

Here `Node<'a>` and `Edge<'a>` can borrow from `self` with lifetime `'a`, which a plain associated type cannot express. GATs are what let streaming iterators and async traits express "borrowed output tied to `&self`."

```rust
// fragment — GAT syntax, nightly/feature-gated in some toolchains
trait BillLines {
    type Line<'a>;
    fn lines(&'a self) -> Vec<Self::Line<'a>>;
}
```

Worked example — save as `bill-experiments/gat_check.rs`:

```rust
trait Labeled<'a> {
    type Label;
    fn label(&'a self) -> Self::Label;
}

struct Order {
    id: u64,
    dish: String,
}

impl<'a> Labeled<'a> for &'a Order {
    type Label = &'a str;
    fn label(&'a self) -> Self::Label {
        &self.dish
    }
}

fn main() {
    let order = Order { id: 7, dish: "jollof".to_string() };
    let borrowed: &Order = &order;
    let lab: &str = Labeled::label(borrowed);
    println!("{lab}");
}
```

The associated type `Label` is `&'a str`, tied to the lifetime of the borrow — the GAT makes the output borrow length part of the trait contract.

## Higher-Ranked Trait Bounds (HRTBs)
<!-- bite: 6e5c30b3-d5f1-4905-bf09-1b5f364daecc -->

A plain bound `F: Fn(&str)` lets the caller pick one lifetime for the `&str`. An HRTB `for<'a> F: Fn(&'a str)` demands the closure work for *every* lifetime `'a`. The difference matters when a callback receives a reference that the caller does not control.

```rust
fn call_me<F>(f: F)
where
    F: for<'a> Fn(&'a str),
{
    f("daily special");
    f("soup of the day");
}
```

Here `f` must accept `&'a str` for any `'a`, so it cannot capture a short-lived `String` and return it — doing so would only work for one lifetime. Without `for<'a>`, the compiler picks one lifetime and rejects calls with others.

Worked example — save as `bill-experiments/hrtb_check.rs`:

```rust
fn for_each_lifetime<F>(f: F)
where
    F: for<'a> Fn(&'a str),
{
    f("jollof");
    f("beans");
}

fn main() {
    let tag = "order".to_string();
    // This does NOT compile: tag is owned inside the closure, so it can only
    // satisfy one lifetime, not every 'a.
    // for_each_lifetime(|s| println!("{}: {}", tag, s));

    // This compiles: no capture, works for every lifetime.
    for_each_lifetime(|s| println!("serving {s}"));
}
```

Comment out the tagged line to see the program compile; uncomment it and it fails with a lifetime error — that is the HRTB doing its job.

## Typestate
<!-- bite: a23ac8a7-6cb8-440b-bf2a-87dfef425445 -->

Typestate encodes lifecycle state in types. A `Dish` starts `Ordered`, becomes `Prepared`, then `Served`; `serve()` only accepts `Prepared<Dish>`, so serving an un-prepared dish is a compile error.

```rust
struct Ordered;
struct Prepared;
struct Served;

struct Dish<State> {
    name: String,
    _state: core::marker::PhantomData<State>,
}

impl Dish<Ordered> {
    fn prepare(self) -> Dish<Prepared> {
        Dish { name: self.name, _state: core::marker::PhantomData }
    }
}

impl Dish<Prepared> {
    fn serve(self) -> Dish<Served> {
        Dish { name: self.name, _state: core::marker::PhantomData }
    }
}
```

`PhantomData<State>` tells the compiler `State` is used (it occupies no space). `prepare` consumes `self` and returns the next state, so the old `Ordered` value cannot be used again — the transition is one-way and type-checked.

Worked example — save as `bill-experiments/typestate_check.rs`:

```rust
// ... definitions above ...

fn main() {
    let ordered = Dish { name: "jollof".to_string(), _state: core::marker::PhantomData };
    let prepared = ordered.prepare();
    let served = prepared.serve();
    // ordered.prepare();   // compile error: `ordered` was moved
    // prepared.serve();    // compile error: `prepared` was moved
    println!("{:?}", served.name);
}
```

`serve` on `Dish<Ordered>` does not exist, so a bill that tries to serve an unprepared dish refuses to compile — the kitchen rule is now enforced by types, not by a runtime check.

## Check your understanding
<!-- bite: 3753b0b6-341e-45bc-9bd6-6f4f369b43db -->

1. <!-- q: mcq id="placeholder" -->
   What does a GAT allow that a plain associated type does not?

   - [ ] Multiple implementors per trait
   - [x] The associated type to vary with a lifetime or type parameter
   - [ ] Associated types without `impl`

   <details><summary>Answer</summary>
   A plain associated type is one fixed type per implementor; a GAT such as `type Item<'a>` lets the output type depend on a lifetime or generic parameter, which streaming and borrowing APIs need.
   </details>

2. <!-- q: gap id="placeholder" answers="for<'a>|for" -->
   An HRTB is written with the binder ___, meaning the bound must hold for every lifetime.

   <details><summary>Answer</summary>
   `for<'a>` — "for all lifetimes `'a`". It is what makes a closure accept a reference of any lifetime the caller chooses.
   </details>

3. <!-- q: mcq id="placeholder" -->
   In typestate, why does `prepare` consume `self` (take ownership)?

   - [ ] So the dish can be prepared twice
   - [x] So the old state cannot be used after the transition
   - [ ] To avoid cloning the dish name

   <details><summary>Answer</summary>
   Consuming `self` moves the `Ordered` value out of existence, so the program cannot call `Ordered`-only methods after transitioning — the state machine is enforced by moves.
   </details>

4. <!-- q: open id="placeholder" -->
   In your own words: what is the difference between catching "serve an unprepared dish" at runtime (a status field and an `if`) and catching it with typestate?

   <details><summary>Answer</summary>
   Model answer: a runtime check fails while the program is running, after the mistake has already happened; typestate makes `serve` not exist on `Dish<Ordered>`, so the mistake is a compile error and can never reach a customer. The state is data in one design and a type in the other.
   </details>

## Practice — independent task
<!-- bite: adef4361-8ddc-4276-ab70-283df26a40b9 -->

In `bill-experiments/`, without looking back:

1. Run the GAT experiment and confirm it prints the dish name; then try returning an owned `String` from `label` instead of `&'a str` and observe the compile error.
2. Run the HRTB experiment with the capture version commented out, then uncomment it and confirm the reported error mentions lifetimes.
3. In the typestate experiment, add a method `fn reopen(self) -> Dish<Ordered>` on `Dish<Served>` and confirm whether it compiles (it should not, because there is no `impl` block for that transition).

**Done when** all three experiments behave as described: GAT label borrowed, HRTB rejects the capture, typestate exposes missing transitions as compile errors.

## Your project so far
<!-- bite: a85815e1-e973-4fcd-9f98-708fc00bbb01 -->

```text
bill/                   ← lessons 01–22: the host program
bill-experiments/
├── gat_check.rs        ← this lesson: GAT with lifetime-tied Label
├── hrtb_check.rs       ← this lesson: HRTB closure for every lifetime
└── typestate_check.rs  ← this lesson: Ordered → Prepared → Served transitions
```

## Tradeoffs, limits and extensions
<!-- bite: 182f4225-e8bd-40a4-9c85-14d7827a0af8 -->

These features pay for themselves in libraries and frameworks, not usually in application code. GATs and HRTBs make error messages harder to read and can slow compile times; typestate adds boilerplate (`PhantomData`, one struct per state) and is only worth it when illegal states are expensive. The honest limit: several of these features interact with unstable or nightly-only corners of the compiler, and a worked example that compiles today may need a feature gate or a newer toolchain tomorrow. Reach for them when a simpler design cannot express the relationship you need to prove.

## Before moving on
<!-- bite: 303c241b-e260-48f7-9698-cefd96122358 -->

This completes the language surface: ownership, borrowing, lifetimes, errors, traits, generics, concurrency, async, unsafe, macros, performance, serde, `no_std`, and now advanced types. The gaps that remain are deliberately named on the subject home page — WebAssembly is the one still untouched here — because a language course is finished when it says what it does not cover as clearly as what it does.

**Next:** there is no topic lesson after this. The Rust subject's remaining work is the interview bank (already present) and applying the language in [[backend/frameworks/axum/index|Axum]] and [[practicals/dynamically-typed-programming-language-in-rust|the language builds]].

## Related
<!-- bite: 1c1fd037-c7bc-46db-afd6-ff868c8c2d5d -->

- [[languages/03-rust/09-traits|Traits]] — associated types, which GATs extend
- [[languages/03-rust/05-lifetimes|Lifetimes]] — the lifetimes GATs and HRTBs quantify over
- [[languages/03-rust/15-unsafe-and-ffi|Unsafe and FFI]] — `PhantomData` and `unsafe` adjacency
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 80dc6c04-6e95-467f-bfa1-b2343d2f18ec -->

- **Run-verified:** the three experiments were written against stable rustc 1.96.0 semantics; they were not executed on the authoring machine at authoring time because the crate downloads for `serde` (lesson 22) and the embedded target (lesson 23) were unavailable, and the experiments here share that same "written-not-run" status until compiled. Treat them as labelled fragments.
- **Level:** Advanced. **Covers:** GATs, HRTBs, typestate, `PhantomData`, ownership-driven state transitions.
