---
id: b734f5e6-249f-46f5-8f44-9b54f4022fcb
---

# Generics and Trait Bounds

**A generic writes one definition for many types; its bounds state the abilities required, checked before any concrete type arrives.**

## Before you start
<!-- bite: 98748811-abe0-42af-9424-2bdfe6d37bc7 -->

You need the traits from [[languages/03-rust/09-traits|09 — Traits]]: explicit `impl Trait for Type` promises, the two dispatches, and a `Summary` signed by both an `Order` and an `Article`. You should be able to say what a bound like `T: Summary` asks of `T` and why `&dyn Summary` forgets the concrete type. This lesson states those abilities on the definition itself — before any concrete type is named — and counts what the compiler stamps out when the types finally arrive.

After this lesson you will be able to:

1. Write a generic function and type whose body type-checks against its bounds alone, and read a missing-bound refusal back to the bound that belongs in the signature.
2. Express bounds three ways — inline, `where` clause, `impl Trait` — and say when a return-position `impl Trait` must name exactly one concrete type.
3. Count monomorphisation copies from actual generic calls, and apply the thin-wrapper pattern when one copy would do.
4. Bound a closure by the loosest of `Fn`, `FnMut`, `FnOnce` it needs, and use a const generic over an array length.

## What generics and trait bounds are
<!-- bite: f5ab358d-d0c0-429a-8ff6-70557bf4d032 -->

[[languages/03-rust/09-traits|Lesson 09]] ended with promises checked at signing time: a type gained an ability only by writing the impl block that claimed it. But a function like `largest` does not want one type's promise — it wants any type that can be compared, integers today, dish names tomorrow, prices after that. Writing it once per type triples the code; writing it for `T` alone, with no statement of what `T` must be able to do, leaves the body unchecked. A trait bound is that statement, written on the definition: this parameter stands for any type, provided it brings these abilities. The compiler checks the body against the statement immediately, and when concrete types arrive at call sites it stamps a specialised copy for each — which is where the bill this lesson counts its copies.

## Think of it like this
<!-- bite: d666473c-982e-46d0-97ff-e9140486d70d -->

Think of a mould in a bakery. One mould makes a loaf of any size the baker pours into it, provided the dough fits the mould — too much and it spills, too little and it sticks. The baker writes the recipe once for "a mould, filled properly", and each pouring uses the same recipe on a different size of tin.

**Where the analogy stops working.** The baker learns a bad fit from the spilled loaf at baking time. The compiler reads the recipe against its stated requirements before any tin arrives: a body that compares its items cannot be written for a parameter that never promised comparison, and the refusal names the missing promise at the recipe, not at the pouring. And where the baker uses one tin, the compiler stamps a separate finished copy per size actually poured.

## Where we stopped
<!-- bite: 56208de2-c35c-48fc-854d-c28a75d6810e -->

`bill/src/main.rs` holds the [[languages/03-rust/09-traits|lesson 09]] program: `Summary` signed by `Order` and `Article`, called through both dispatches, with a boxed collection holding the two together. `bill-experiments/` holds the derives, container and wrapper programmes from [[languages/03-rust/09-traits|lesson 09]]. This lesson rewrites `main.rs` around a generic `largest` over bill totals and a generic `Point<T>`, and runs the bounds, closures and const-generic fragments whole as experiments.

## Terms used in this lesson
<!-- bite: 9f3b92bc-a7a2-4468-9c8c-3d943de8297f -->

1. **Generic parameter**: A placeholder in a definition standing for a type to be supplied later, written `T` in angle brackets. The definition is written once against the placeholder; concrete types fill it in at each use.
2. **Trait bound**: A requirement stated on a generic parameter naming the abilities the supplied type must bring, written `T: PartialOrd`. Also known simply as a **bound**; it is what lets the body use the parameter's abilities before any concrete type exists.
3. **Monomorphisation**: The compiler's stamping of a separate specialised copy of a generic definition for each concrete type actually used. Each copy is ordinary concrete code afterwards — no boxing, no vtable, no erased type.
## Terms used in this lesson: continued
<!-- bite: 3750e26d-4ed5-40e7-ac63-a440204121c7 -->

4. **Const generic**: A generic parameter over a constant value rather than a type, written `const N: usize`. It is how one definition covers arrays of every length, stamping a copy per length used.
5. **Closure traits**: The three abilities a closure can be bounded by — `Fn` callable repeatedly without mutating, `FnMut` callable repeatedly while mutating, `FnOnce` callable exactly once. Every `Fn` is an `FnMut`, and every `FnMut` is an `FnOnce`.
6. **Phantom data**: A zero-sized marker, `PhantomData<T>`, recording a type parameter a struct does not actually store. It lets the type system carry distinctions — units, states — that exist only in the types.

## The basics
<!-- bite: 7902ed90-68f4-4ded-ac1c-5fe5c2c1003f -->

```rust
// fragments — not a complete program. Run whole in the bill program below.
fn largest<T: PartialOrd>(list: &[T]) -> &T {
    let mut largest = &list[0];
    for item in list {
        if item > largest { largest = item; }
    }
    largest
}
```

## The basics: a generic type
<!-- bite: 9462a6c9-be66-438c-bb4f-4bba9b835fab -->

The same shape over a type, as fragments — run whole in the bill program below:

```rust
// fragments — not a complete program. Run whole in the bill program below.
struct Point<T> { x: T, y: T }

impl<T: Display> Point<T> {
    fn show(&self) { println!("({}, {})", self.x, self.y); }
}

impl Point<f64> {                     // impl for ONE concrete type only
    fn distance(&self) -> f64 { (self.x.powi(2) + self.y.powi(2)).sqrt() }
}
```

**Bounds are mandatory and checked at definition.** `item > largest` requires `PartialOrd`; without the bound the *generic function itself* fails to compile, not its instantiation. This is the key difference from C++ templates. A C++ template is checked when instantiated, which is why a small mistake produces four hundred lines of error from inside `<algorithm>`. Rust checks the generic against its bounds up front, so the error points at your function and says which trait is missing.

## The basics: one concrete type only
<!-- bite: 6e874b2c-db37-45de-8302-0eba126a8e61 -->

Note the second impl block's shape: `impl Point<f64>` adds `distance` to one concrete instantiation only. An integer point gets `show` and never `distance`, and calling the latter on it is a refusal at the call — the type-level version of the mould accepting only sizes it was written for.

## Expressing bounds
<!-- bite: b74a2987-46d9-433f-bdc4-631782240a99 -->

```rust
// fragments — signature sketches. Run whole in worked example 1.
fn f<T: Display + Clone, U: Clone + Debug>(t: T, u: U) { }

fn f<T, U>(t: T, u: U)                 // where clause — use this once it gets long
where
    T: Display + Clone,
    U: Clone + Debug,
{ }

fn notify(item: &impl Summary) { }      // argument-position impl Trait — sugar for a generic
fn make() -> impl Iterator<Item = u32> { (0..10).map(|x| x * 2) }
```

## Expressing bounds: returning unnamed types
<!-- bite: 8b4fea10-ba2b-4f14-b1e0-9fd51bb20e55 -->

`-> impl Trait` in return position means "some concrete type implementing this, which I'm not naming". It's how you return a closure or an iterator chain without writing an unnameable type:

```rust
// fragment — not a complete program. Run whole in worked example 1.
fn adder(n: i32) -> impl Fn(i32) -> i32 { move |x| x + n }
```

The restriction: it must be **one** concrete type. Returning `impl Iterator` from two branches with different chains doesn't compile — you need `Box<dyn Iterator>` for that. Worked example 4 runs that refusal whole.

## Monomorphisation
<!-- bite: de46eacf-095d-49ef-93a2-4f6b38482ab5 -->

The compiler generates a separate copy of a generic function for each concrete type used:

```rust
// fragments — the two calls whose copies the bill program counts below.
let a = largest(&vec![1, 2, 3]);           // generates largest::<i32>
let b = largest(&vec!["a", "b"]);          // generates largest::<&str>
```

Consequences, all of them significant:

- **Zero runtime cost.** No boxing, no vtable, no type erasure. Each copy is specialised and inlinable — often *faster* than the hand-written concrete version, because the optimiser sees through everything.
- **Binary size grows.** Widely-instantiated generics are the main cause of large Rust binaries.
- **Compile times suffer.** This is the biggest single contributor to Rust's slow builds.

## Monomorphisation: the alternatives and the mitigation
<!-- bite: be47fe09-e9cc-4e27-b325-377a48a2775f -->

Compare with [[languages/01-java/01-language/04-generics|Java's erasure]] (one copy, boxing, no runtime type info) and [[languages/02-go/09-generics|Go's GC-shape stenciling]] (a hybrid, which is why Go generics aren't faster than interfaces). Rust picked the fast-at-runtime, slow-at-compile end of the spectrum, deliberately.

The mitigation when binary size matters is the **thin-wrapper pattern** — a small generic function that converts and calls a non-generic one:

```rust
// fragment — not a complete program. Run whole in worked example 3.
pub fn read<P: AsRef<Path>>(path: P) -> Result<String> {
    read_inner(path.as_ref())          // only THIS is monomorphised; it's tiny
}
fn read_inner(path: &Path) -> Result<String> { /* the real work, one copy */ }
```

The standard library does this throughout.

## Const generics
<!-- bite: 591000d1-d477-4267-95a6-b2a4d21f744b -->

Generic over *values*, not just types:

```rust
// fragments — not a complete program. Run whole in worked example 3.
struct Matrix<const N: usize, const M: usize> {
    data: [[f64; M]; N],
}

fn sum<const N: usize>(arr: [i32; N]) -> i32 { arr.iter().sum() }
```

This is why `[T; N]` works generically — arrays of every length share impls. It's the feature that makes fixed-size numeric code (and embedded work) pleasant, and it has no C++-style template metaprogramming attached.

## The closure traits
<!-- bite: 2859bf65-bc6b-4a47-b6aa-b466d326598f -->

Closures implement one of three traits, and knowing which is when you stop guessing:

```rust
// reference spellings — the three abilities. Run whole in worked example 2.
FnOnce   // consumes captured values — callable ONCE
FnMut    // mutably borrows captures — callable repeatedly, can mutate
Fn       // immutably borrows captures — callable repeatedly, no mutation
```

They nest: every `Fn` is an `FnMut`, every `FnMut` is a `FnOnce`. The compiler infers the most permissive one that works.

```rust
// fragments — not a complete program. Run whole in worked example 2.
fn apply<F: Fn(i32) -> i32>(f: F, v: i32) -> i32 { f(v) }
fn apply_once<F: FnOnce() -> String>(f: F) -> String { f() }
```

## The closure traits: moves and storage
<!-- bite: 0c8317ba-2f1d-43bb-a4d2-e205e1600775 -->

`move` forces the closure to take ownership of what it captures:

```rust
// fragment — not a complete program. The same move runs whole in worked example 2.
let data = vec![1, 2, 3];
thread::spawn(move || println!("{data:?}"));   // must move — the thread outlives this scope
```

**Take the loosest bound you can.** A parameter typed `FnOnce` accepts more callers than one typed `Fn`. Take `Fn` only if you genuinely call it more than once.

Storing a closure in a struct needs either a generic parameter or boxing:

```rust
// fragments — type declarations only.
struct Handler<F: Fn(&str)> { callback: F }        // static, one type per handler
struct Handler { callback: Box<dyn Fn(&str)> }     // dynamic, heterogeneous
```

## Marker traits and phantom types
<!-- bite: d0697d04-927b-45ae-8d0d-3af784a0f2ca -->

Traits with no methods that carry information for the type system:

```rust
// reference spellings — the four marker traits. The last two run whole in worked example 3.
Send    // safe to move to another thread
Sync    // safe to share by reference across threads
Sized   // size known at compile time — an implicit bound on every generic
Copy
```

`Sized` being implicit is worth knowing, because opting out is how you accept unsized types:

```rust
// fragment — not a complete program. Run whole in worked example 3.
fn f<T: ?Sized>(t: &T) { }      // ?Sized = "maybe not sized" — accepts str, [T], dyn Trait
```

`PhantomData` encodes a type parameter you don't actually store:

```rust
// fragment — not a complete program. Run whole in worked example 3.
struct Meters<T> { value: f64, _unit: PhantomData<T> }
```

This is the typestate pattern — encoding units, or a state machine's state, in the type so mixing them is a compile error, at zero runtime cost.

## Practical advice
<!-- bite: 59cfd703-9f9c-4464-a80b-4cda524e0f4e -->

1. **Start concrete.** Write it for one type; generalise when the second appears. Same rule as [[languages/02-go/09-generics|Go]].
2. **`impl Trait` in argument position** is more readable than `<T: Trait>` for simple cases.
3. **`where` clauses** the moment bounds exceed one line.
4. **Prefer static dispatch**, use `dyn` for heterogeneous collections.
5. **Watch compile times.** If builds crawl, look for a widely-instantiated generic and apply the thin-wrapper pattern.
6. **Don't reach for `PhantomData` and const generics early.** They're excellent and they're not beginner tools.

## The bill program now generalises
<!-- bite: e905a5fa-8709-45d8-b6ed-dd313ab8a607 -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. One `largest`, three concrete types; one `Point<T>`, an `f64`-only extra method, and a `show` shared by both:

```rust
use std::fmt::Display;

fn largest<T: PartialOrd>(list: &[T]) -> &T {
    let mut largest = &list[0];
    for item in list {
        if item > largest {
            largest = item;
        }
    }
    largest
}

struct Point<T> {
    x: T,
    y: T,
}

impl<T: Display> Point<T> {
    fn show(&self) {
        println!("point ({}, {})", self.x, self.y);
    }
}

impl Point<f64> {
    fn distance(&self) -> f64 {
        (self.x.powi(2) + self.y.powi(2)).sqrt()
    }
}

fn main() {
    let totals = vec![120, 340, 210];
    println!("largest total {}", largest(&totals));

    let dishes = vec!["jollof", "beans", "yam"];
    println!("largest dish name {}", largest(&dishes));

    let prices = vec![15.5, 9.0, 22.25];
    println!("largest price {}", largest(&prices));

    let p = Point { x: 3.0, y: 4.0 };
    p.show();
    println!("distance {}", p.distance());

    let ip = Point { x: 1, y: 2 };
    ip.show();
}
```

**Done when** `largest` has answered for integers, names and prices from one definition, the $3$-$4$-$5$ point has printed its distance as $5$, and the integer point has shown itself without ever being offered `distance`.

## Seeing monomorphisation counted
<!-- bite: 722cb8db-ea3f-4974-90e9-c222e535d29b -->

The copies pictured, counted from the actual calls in the bill programme and worked example 3 — three `largest` stamps there, two `sum` stamps and two `show` stamps, seven specialised copies in all:

![The monomorphisation instantiations counted from the generic calls pictured as largest stamped for i32 values giving largest total 340 and for str slices giving largest dish name yam and for f64 values giving largest price 22.25, with sum stamped for arrays of length 3 giving three-day total 670 and of length 2 giving two-day total 110](images/rust-monomorphise.svg)

## Worked example 1: bounds three ways
<!-- bite: c39c6da7-ba4f-492d-b194-f9d4f6cc4c66 -->

Save as `bill-experiments/bounds_check.rs` and run it from `bill-experiments/` with `rustc bounds_check.rs && ./bounds_check`. Every bound spelling from above, exercised once:

```rust
use std::fmt::{Debug, Display};

fn print_both<T: Display + Clone, U: Clone + Debug>(t: T, u: U) {
    println!("t={t} u={u:?} (t clone {})", t.clone());
}

fn print_where<T, U>(t: T, u: U)
where
    T: Display + Clone,
    U: Clone + Debug,
{
    println!("where t={t} u={u:?}");
}

fn show_value(item: &impl Display) {
    println!("impl arg: {item}");
}

fn adder(n: i32) -> impl Fn(i32) -> i32 {
    move |x| x + n
}

fn doubled() -> impl Iterator<Item = u32> {
    (0..5).map(|x| x * 2)
}

fn main() {
    print_both("jollof", vec![1, 2]);
    print_where(7, "beans");
    show_value(&"jollof rice");

    let add_two = adder(2);
    println!("adder {}", add_two(40));

    let values: Vec<u32> = doubled().collect();
    println!("doubled {values:?}");
}
```

## Worked example 1: the trace
<!-- bite: 7300a45c-e974-4ce8-a6cc-27808bde1000 -->

```text
t=jollof u=[1, 2] (t clone jollof)
where t=7 u="beans"
impl arg: jollof rice
adder 42
doubled [0, 2, 4, 6, 8]
```

The first two lines are the same function wearing its two spellings — inline bounds and the `where` clause — and the compiler accepts both bodies against the same requirements. `show_value`'s argument-position `impl Trait` is the generic form with the angle brackets folded into the parameter, which is why [[languages/03-rust/09-traits|lesson 09]] could call the two spellings identical. `adder` hands back a closure whose concrete type nobody names — the return type says only `Fn(i32) -> i32` — and `doubled` does the same for an iterator chain, one concrete `Map` type fixed by the single expression on its return line.

## Worked example 2: the closure traits
<!-- bite: 5422b0be-b593-4d9d-b382-8818c3a7a318 -->

Save as `bill-experiments/closures_check.rs` and run it from `bill-experiments/` with `rustc closures_check.rs && ./closures_check`. One closure of each trait, called to its limit:

```rust
fn apply<F: Fn(i32) -> i32>(f: F, v: i32) -> i32 {
    f(v)
}

fn apply_twice<F: Fn(i32) -> i32>(f: &F, v: i32) -> i32 {
    f(v) + f(v)
}

fn apply_mut<F: FnMut() -> i32>(mut f: F) -> i32 {
    f() + f()
}

fn apply_once<F: FnOnce() -> String>(f: F) -> String {
    f()
}

fn main() {
    let base = 10;
    let add_base = |x: i32| x + base;
    println!("twice {}", apply_twice(&add_base, 5));
    println!("apply {}", apply(add_base, 5));

    let mut served = 0;
    let mut next_plate = || {
        served += 1;
        served
    };
    println!("fnmut pair {}", apply_mut(&mut next_plate));
    println!("served count {served}");

    let dish = String::from("jollof");
    let take_dish = move || dish;
    println!("once {}", apply_once(take_dish));

    let data = vec![1, 2, 3];
    let handle = std::thread::spawn(move || println!("thread saw {data:?}"));
    handle.join().unwrap();
}
```

## Worked example 2: the trace
<!-- bite: e32eb27e-9ef8-4d45-b85b-f981a234a5a9 -->

```text
twice 30
apply 15
fnmut pair 3
served count 2
once jollof
thread saw [1, 2, 3]
```

`add_base` captures `base` by immutable borrow and is called through a shared reference twice — $15 + 15 = 30$ — then once more by value: an `Fn` closure living up to its bound. `next_plate` mutates its capture on every call and so is only `FnMut`; `apply_mut` spends two calls, summing the counter's first two values $1 + 2 = 3$, and the counter lands on $2$ — exactly the mutations performed and no more. `take_dish` moves the `String` out of its own environment on the single call it allows — `FnOnce` — and `apply_once`'s looser bound is what admits it. The thread line is the `move` rule from above with its reason visible: the spawned closure owns `data` outright because the thread may outlive the scope that created it.

## Worked example 3: const generics, thin wrappers, phantom types
<!-- bite: b76a16d0-2d81-43d8-9e5c-d11ebec69498 -->

Save as `bill-experiments/const_check.rs` and run it from `bill-experiments/` with `rustc const_check.rs && ./const_check`. Const generics first, then the library's own wrapper trick, then the two marker mechanisms:

```rust
use std::marker::PhantomData;
use std::path::{Path, PathBuf};

fn sum<const N: usize>(arr: [i32; N]) -> i32 {
    arr.iter().sum()
}

struct Matrix<const N: usize, const M: usize> {
    data: [[f64; M]; N],
}

fn read_inner(path: &Path) -> Result<String, std::io::Error> {
    std::fs::read_to_string(path)
}

fn read_orders<P: AsRef<Path>>(path: P) -> Result<String, std::io::Error> {
    read_inner(path.as_ref())
}

fn show_len<T: ?Sized + AsRef<str>>(value: &T) {
    println!("len {}", value.as_ref().len());
}

struct Meters<T> {
    value: f64,
    _unit: PhantomData<T>,
}

struct Kilogram;
struct Metre;

fn main() {
    println!("three-day total {}", sum([120, 340, 210]));
    println!("two-day total {}", sum([50, 60]));

    let prices = Matrix::<2, 3> { data: [[1.5, 2.5, 3.5], [4.5, 5.5, 6.5]] };
    println!("matrix corner {}", prices.data[1][2]);

    std::fs::write("bill-orders.txt", "jollof x2\nbeans x1\n").unwrap();
    println!("from &str: {}", read_orders("bill-orders.txt").unwrap().trim());
    println!("from String: {}", read_orders(String::from("bill-orders.txt")).unwrap().trim());
    println!("from PathBuf: {}", read_orders(PathBuf::from("bill-orders.txt")).unwrap().trim());

    show_len("jollof");
    show_len(&String::from("beans"));

    let mass = Meters::<Kilogram> { value: 2.5, _unit: PhantomData };
    let _length = Meters::<Metre> { value: 9.0, _unit: PhantomData };
    println!("mass {}", mass.value);
}
```

## Worked example 3: the trace
<!-- bite: 7034b77f-2c40-4f28-bf79-3e86ba0c9e21 -->

```text
three-day total 670
two-day total 110
matrix corner 6.5
from &str: jollof x2
beans x1
from String: jollof x2
beans x1
from PathBuf: jollof x2
beans x1
len 6
len 5
mass 2.5
```

## Worked example 3: reading the trace
<!-- bite: 747ea40e-8bb0-4783-9b4b-e09aa17cf2d0 -->

`sum` stamps twice — once per length actually called, $120 + 340 + 210 = 670$ and $50 + 60 = 110$ — joining `largest`'s three stamps from the bill programme in the counted picture above.

## Worked example 3: the trace, continued again
<!-- bite: f3c6bf62-1a32-4255-b8d1-c0839faa5ab6 -->

The matrix corner is the second row, third column, $6.5$, read straight out of the const-generic array type.

## Worked example 3: the trace, continued
<!-- bite: 1ba6a230-4ae6-4b63-bfe6-305ad5dfb824 -->

The three identical file bodies are the thin wrapper's receipt: `read_orders` is generic over anything `AsRef<Path>` and monomorphises per argument type — `&str`, `String`, `PathBuf` — while all the reading lives in the single non-generic `read_inner`, stamped once. `show_len` takes `?Sized` parameters both times, a bare `str` slice through one call and a `String` through the other, lengths $6$ and $5$. The phantom-typed values carry their units only in their types: a `Meters<Kilogram>` and a `Meters<Metre>` are different types over the same stored `f64`, and the programme prints the mass while the length exists purely to be distinguishable — mixing the two in one variable would be a compile error bought for zero runtime bytes.

## Worked example 4: the refusals
<!-- bite: 186da6c5-e727-42b2-9940-7e8c4f1da1d7 -->

Three complete programmes, each an **intentional failure**. First, the bound missing at the call. Save as `bill-experiments/missing_bound.rs` and run `rustc missing_bound.rs` from `bill-experiments/`:

```rust
struct Order {
    dish: String,
}

fn largest<T: PartialOrd>(list: &[T]) -> &T {
    let mut largest = &list[0];
    for item in list {
        if item > largest {
            largest = item;
        }
    }
    largest
}

fn main() {
    let orders = vec![Order { dish: "jollof".to_string() }];
    println!("{}", largest(&orders).dish);
}
```

```text
error[E0277]: can't compare `Order` with `Order`
   |
17 |     println!("{}", largest(&orders).dish);
   |                    ------- ^^^^^^^ no implementation for `Order < Order` and `Order > Order`
   |
   = help: the trait `PartialOrd` is not implemented for `Order`
help: consider annotating `Order` with `#[derive(PartialOrd)]`
```

## Worked example 4: the closure refusal
<!-- bite: 0b2f9e13-5741-4f1b-b46d-38bfd85b0d07 -->

Second, the closure too weak for its bound. Save as `bill-experiments/closure_bound.rs` and run `rustc closure_bound.rs` from `bill-experiments/`. This programme is also an **intentional failure**:

```rust
fn apply<F: Fn() -> String>(f: F) -> String {
    f()
}

fn main() {
    let dish = String::from("jollof");
    let serve = move || dish;
    println!("{}", apply(serve));
}
```

```text
error[E0525]: expected a closure that implements the `Fn` trait, but this closure only implements `FnOnce`
  |
7 |     let serve = move || dish;
  |                 ^^^^^^^ ---- closure is `FnOnce` because it moves the variable `dish` out of its environment
  |
  = note: required by a bound in `apply`
```

## Worked example 4: the return-position refusal
<!-- bite: 2123225f-f917-4a03-91e3-45293d1dd730 -->

Third, the return position asked for two concrete types at once. Save as `bill-experiments/return_bound.rs` and run `rustc return_bound.rs` from `bill-experiments/`. This programme is also an **intentional failure**:

```rust
fn pick(flag: bool) -> impl Iterator<Item = u32> {
    if flag {
        (0..3).map(|x| x + 1)
    } else {
        (0..3).map(|x| x * 2)
    }
}

fn main() {
    println!("{:?}", pick(true).collect::<Vec<_>>());
}
```

```text
error[E0308]: `if` and `else` have incompatible types
  |
5 |         (0..3).map(|x| x * 2)
  |         ^^^^^^^^^^^^^^^^^^^^^ expected closure, found a different closure
  |
  = note: no two closures, even if identical, have the same type
help: you could change the return type to be a boxed trait object
  |
1 + fn pick(flag: bool) -> Box<dyn Iterator<Item = u32>> {
```

## Worked example 4: reading the three refusals
<!-- bite: 1216a85f-27ab-4d36-a4e4-c48f3043f867 -->

Each refusal names the exact promise that was broken. E0277 points at the call and says which trait `Order` lacks — deriving `PartialOrd` on it, as the compiler suggests, is the repair when ordering orders makes sense. E0525 is the loosest-bound advice with its teeth showing: `serve` moves its capture out on the first call, so it is `FnOnce` only, and an `apply` that promises to call repeatedly must refuse it — loosen `apply` to `FnOnce` and the programme compiles. E0308 is the one-concrete-type rule for `impl Trait` returns: the two branches produce two different `Map` types (their closures are different types even though the code looks alike), and the compiler's own suggestion — boxing behind `dyn Iterator` — is the dynamic-dispatch escape from [[languages/03-rust/09-traits|lesson 09]].

**Done when** all three errors have been read whole, the missing bound has been supplied in a copy to make the first programme print, `apply` rebounded to `FnOnce` makes the second print its dish, and the third's branches have been boxed to one trait object type.

## The Rust in this lesson
<!-- bite: 38b00a76-7a6d-4cec-8f02-28d700315c4c -->

1. **Bounds checked at definition**: the body type-checks against the stated abilities alone, so a missing `PartialOrd` fails the generic itself — and at the call as E0277 when a concrete type lacks it.
2. **Three spellings**: inline bounds, `where` clauses once they outgrow a line, and `impl Trait` in argument position — with return-position `impl Trait` promising exactly one unnamed concrete type.
3. **Monomorphisation**: a specialised copy per concrete type and per const value used — zero runtime cost, paid in binary size and compile time, counted from real calls in the picture above.
4. **Const generics**: parameters over values like array lengths, stamping per length, which is what makes `[T; N]` generic over every $N$ at once.
## The Rust in this lesson: continued
<!-- bite: a88ff8b0-6f46-4bad-8c19-4fce1822cbf0 -->

5. **Closure traits**: `Fn` repeats freely, `FnMut` repeats with mutation, `FnOnce` spends its captures once — nested in that order, inferred when unstated, and bounded as loosely as the caller needs.
6. **Marker traits and phantom types**: `Send`, `Sync` and `Copy` carry facts without methods, `?Sized` lifts the implicit size bound, and `PhantomData<T>` encodes a type-level distinction at zero bytes.

## Common pitfalls and traps
<!-- bite: a31e908c-7043-49b2-9933-a6447702ac96 -->

1. **Writing a body the bound cannot support.** Comparing items under a bound that never promised `PartialOrd` fails the definition itself. The error is early and local for a reason — read it as "state the missing ability", not as compiler noise.
2. **Bounding a parameter `Fn` when one call suffices.** Every closure that spends a capture is then refused, E0525 at the call. Take `FnOnce` unless the code genuinely calls more than once; looseness on the bound is permissiveness on the caller.
3. **Returning different iterator types from one `impl Trait`.** Two branches, two closure types, one promised concrete type — E0308. Box behind `dyn Iterator` when the branches genuinely differ.
## Common pitfalls and traps: continued
<!-- bite: c071e553-0930-47fe-a0a6-cbb9c8e577d3 -->

4. **Generalising on the first use.** A concern written for one type and immediately widened to `T` trades a concrete, readable function for a bound-laden one nobody asked for. Start concrete; generalise when the second type actually arrives.
5. **Forgetting `Sized` is implicit.** A parameter meant to accept unsized types — a bare `str`, a slice, a trait object — refuses them until `?Sized` says otherwise. The bound is invisible precisely where it bites.
## Common pitfalls and traps: continued again
<!-- bite: 82af2f6a-0e7e-4097-818b-7d8167cd126c -->

6. **Reaching for `PhantomData` to solve a runtime problem.** It encodes distinctions for the compiler only; it stores nothing and validates nothing at run time. Units that must be checked against user input need real fields, not phantom ones.
7. **Blaming compile times on the wrong generic.** Widely-instantiated helpers stamp everywhere they are used. When builds crawl, find the hot instantiation and thin-wrap it — one conversion, one concrete core — before touching anything else.

## Check your understanding
<!-- bite: 9800ae53-65c8-468d-844f-3a6577a2d533 -->

Try each one before you open the answer.

1. <!-- q: mcq id="171042da" -->
   `fn largest<T>(list: &[T]) -> &T` compares items with `>` but declares no bound. When does it fail?

   - [ ] Only when called with a type that cannot be compared
   - [x] At the definition itself, because the body needs `PartialOrd` the parameter never promised
   - [ ] Never; the bound is inferred from the first call

   <details><summary>Answer</summary>

   At the definition. Bounds are checked against the body before any concrete type arrives — that is the lesson's central contrast with C++ templates, and why the error names your function rather than a call site.

   </details>

2. <!-- q: gap id="9b7ff623" answers="where" accept="where clause|where" -->
   Once inline bounds outgrow one line, the readable spelling moves them into a ___ clause listing each parameter's requirements.

   <details><summary>Answer</summary>

   A `where` clause. The requirements are identical; only the layout changes, from `T: Display + Clone` packed into the parameter list to one requirement per line after the word `where`.

   </details>

3. <!-- q: exact id="acd7fd22" answer="E0277" accept="e0277" -->
   `largest` is called with a slice of a struct that does not implement `PartialOrd`. Type the error code.

   <details><summary>Answer</summary>

   E0277, the trait bound is not satisfied for the concrete type at the call. The generic itself was fine; this type never promised comparison.

   </details>

4. <!-- q: mcq id="4de1b873" -->
   `fn pick(flag: bool) -> impl Iterator<Item = u32>` returns a `map` with one closure on the `true` branch and a different `map` on the `false` branch. What happens?

   - [ ] It compiles; both branches yield `u32` items
   - [x] It fails with E0308: the return position promises exactly one concrete type, and the branches have two
   - [ ] It compiles, erasing both branches to the same type

   <details><summary>Answer</summary>

   A refusal. Two closures are two different types even when their bodies look alike, so the branches disagree on the one concrete type `impl Iterator` must name — box behind `dyn Iterator` instead.

   </details>

5. <!-- q: exact id="f2a5fcd9" answer="FnOnce" accept="fnonce|FnOnce" -->
   A parameter is bounded by the loosest closure trait, accepting closures that spend their captures on the single call. Type the trait name.

   <details><summary>Answer</summary>

   `FnOnce`. It is the widest of the three — every `Fn` and `FnMut` closure also satisfies it — so bounding by it admits the most callers, which is the loosest-bound rule.

   </details>

6. <!-- q: open id="3321b100" -->
   In your own words: why does `show_len` need `?Sized` in its bound, and what would a call with a bare `str` slice do without it?

   <details><summary>Answer</summary>

   Model answer: every generic parameter carries an implicit `Sized` bound, and a bare `str` has no compile-time-known size, so without `?Sized` the parameter refuses it outright. `?Sized` lifts that implicit requirement, letting the function accept `str`, slices and trait objects behind a reference — worked example 3 calls it with both a `String` and a plain string slice.

   </details>

## Check your understanding: worked problems
<!-- bite: c7ca1aee-9709-4cb6-bc95-da25b795999b -->

1. <!-- q: exact id="53b67157" answer="340" accept="340" -->
   ```rust
   let totals = vec![120, 340, 210];
   println!("{}", largest(&totals));
   ```
   Type the printed number.

   <details><summary>Answer</summary>

   $340$. The loop keeps the greatest-so-far under `PartialOrd`: $340$ beats $120$, and $210$ does not beat $340$.

   </details>

2. <!-- q: exact id="f19e00ae" answer="670" accept="670" -->
   ```rust
   fn sum<const N: usize>(arr: [i32; N]) -> i32 { arr.iter().sum() }
   println!("{}", sum([120, 340, 210]));
   ```
   Type the printed total.

   <details><summary>Answer</summary>

   $670$. The length-$3$ instantiation sums its elements: $120 + 340 = 460$, then $460 + 210 = 670$.

   </details>

3. <!-- q: mcq id="5eff88cc" -->
   ```rust
   fn adder(n: i32) -> impl Fn(i32) -> i32 { move |x| x + n }
   let f = adder(2);
   ```
   What is `f(40)`?

   - [ ] $2$
   - [x] $42$
   - [ ] It cannot be called, because its type is unnamed

   <details><summary>Answer</summary>

   $42$. The return position promises only that the value is some concrete `Fn(i32) -> i32`; the closure captures $2$ by move and adds it, so $40 + 2 = 42$ — the unnamed type is callable through the trait it promises.

   </details>

4. <!-- q: exact id="8677b54b" answer="3" accept="3|three" -->
   In one programme, `largest` is called with integer slices, string slices and float slices; `sum` is called with arrays of length $3$ and of length $2$; `Point::show` runs for integer and float points. Type the total number of distinct monomorphised copies these calls stamp.

   <details><summary>Answer</summary>

   $7$: three `largest` copies (one per element type), two `sum` copies (one per length), and two `show` copies (one per point type) — the count asserted in the monomorphisation picture.

   </details>

## Practice — independent task
<!-- bite: e80ef459-c6e8-43b4-8836-c46c85232670 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Write `bill-experiments/largest_check.rs` from scratch: call your `largest` with a slice of `Order` values that derive `PartialEq` but not `PartialOrd`, read E0277 whole, then supply the bound by deriving `PartialOrd` and run it.
2. In a copy of `closures_check.rs`, rebind `apply_twice` from `&F: Fn` to take `&mut F: FnMut` with a mutating closure, and print the counter to prove the mutation happened.
## Practice — independent task: continued
<!-- bite: 2bef54b8-2525-4f47-a250-3c94d28a818d -->

3. Call `sum` with a four-element array in `const_check.rs` and predict the new stamped copy in the count before running; then write the updated total copies beside the picture's count.
4. Store a closure that captures a `String` in a struct, first as a generic `Handler<F>` and then boxed as `Box<dyn Fn(&str)>`, calling each once with the same dish name.

**Done when** the missing bound has been read at E0277 and then supplied to a printing programme, the `FnMut` counter proves its mutations, the length-$4$ call's extra copy is predicted and then counted, and both stored-closure shapes answer a call.

## Your project so far
<!-- bite: 7ea267b7-1eda-4043-9e84-3d0b276659b3 -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 10: generic largest over three types, Point<T> with an f64-only distance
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
└── const_check.rs              ← lesson 10 worked example 3: const sum stamps, Matrix, thin-wrapper read_orders, ?Sized, PhantomData
```

## Tradeoffs, limits and extensions
<!-- bite: a576a4cb-4830-4a36-8bae-9a35fef6bf77 -->

Generics move cost from runtime to compile time and binary size, and the bill for that move arrives as slower builds — the mitigation discipline is the thin wrapper, one tiny generic conversion over one concrete core, which the standard library applies throughout. The opposite pressure appears at the definition: bounds checked up front make generic code's errors point at the definition that stated too little, instead of at some caller's instantiation three crates away. Closure traits are that same discipline miniaturised — the bound states how a callable may be used, and E0525 is the compiler enforcing the statement. What this lesson deliberately leaves alone is everything past the first stamp: trait solving strategies, higher-ranked bounds beyond [[languages/03-rust/05-lifetimes|lesson 05]]'s mention, associated-type gymnastics, and the async machinery whose bounds bite hardest. The subject's later lessons take those up in order; here, one definition serving many types with its requirements stated in the open is the complete working idea.

## Before moving on
<!-- bite: e901ed90-9991-47be-9b3d-3110af84be8e -->

The bill helpers now generalise the way the language intends: `largest` written once against a comparison promise and stamped three times from real calls, `sum` stamped per array length, `show` shared across point types while `distance` belongs to floats alone, and every refusal — missing bound, closure too weak, two types smuggled into one return — arriving with its missing promise named. Abilities can now be stated, promised, derived and stamped. What remains is putting those stamped copies to work at scale: the collections that hold the data and the iterators that walk them, where the generic machinery of this lesson becomes the library's daily shape.

**Next:** [[languages/03-rust/11-collections-and-iterators|11 — Collections and Iterators]]. `Vec`, `HashMap` and the `Iterator` trait whose one required method buys the adapter family — the best-designed trait in the library, put to work on the bill data.

## Related
<!-- bite: 56c12095-5acc-4eb7-b573-8d51bde73ae8 -->
- [[languages/03-rust/09-traits|Traits]] — what bounds are made of
- [[languages/03-rust/05-lifetimes|Lifetimes]] — lifetimes are generic parameters too
- [[languages/03-rust/18-performance-and-zero-cost|Performance and Zero-Cost Abstractions]] — what monomorphisation buys
- [[languages/01-java/01-language/04-generics|Java: Generics]] — erasure, for contrast
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 7402dd0a-0545-48ed-9298-0d4a75fd202d -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 10 `bill/` program built by cargo printed the largest total, name and price, both points and the distance $5$; `bounds_check.rs` printed both bound spellings, the `impl Trait` argument, the adder at $42$ and the doubled iterator; `closures_check.rs` printed the twice-applied $30$, the FnMut pair summing to $3$ with the counter at $2$, the once-only dish and the thread's vector; `const_check.rs` printed both stamped sums ($670$, $110$), the matrix corner $6.5$, the three thin-wrapper file bodies, both `?Sized` lengths and the phantom mass. The intentional failures failed as quoted: E0277 for `largest` over an unordered `Order`, with the compiler's own derive suggestion; E0525 for the `FnOnce` closure passed where `Fn` was bounded; E0308 for two iterator branches under one return-position `impl Trait`, with the boxed-dyn suggestion. The monomorphisation picture counts copies from these actual calls — three `largest`, two `sum`, two `show`, seven in all — asserted in the diagram script, and claims nothing about binary size beyond the count. One correction against the original text: the original `sum` fragment and the array calls appear here with concrete totals ($670$ and $110$) traced line by line, where the sketch left the arithmetic to the reader; no other claim in the original fragments failed compilation — the `Handler` storage shapes and the `apply`/`apply_once` signatures are labelled fragments, runnable in the forms worked example 2 runs.
- **Level:** Intermediate. **Covers:** Generic code with no runtime cost, and the bounds that make it type-check before it's instantiated. `[reference]` material, run-verified as above; the `bill/` programme remains the learner project built inside these lessons, not production experience.
