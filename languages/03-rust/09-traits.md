---
id: 4b687d8e-d892-4ef1-95e7-8b2a1d74bb41
---

# Traits

**A trait is a set of abilities a type promises to have — anyone who can do the listed tasks can take the job, and Rust makes the promise explicit.**

## Before you start
<!-- bite: 52d0b15b-b6d0-48c9-90e3-67d62ac432fd -->

You need the error types from [[languages/03-rust/08-error-handling-in-practice|08 — Error Handling in Practice]]: `Display`, `Debug`, `source()` and hand-written `From` impls are all traits already, implemented explicitly on the bill's `BillError`. You should be able to say what `#[from]` generated for you and why a caller matching on the enum needs it to stay an enum. This lesson names the mechanism underneath those impls: how a type promises an ability, when two types may share the promise, and what it costs when the compiler cannot know which type is behind the promise.

After this lesson you will be able to:

1. Declare a trait with required and default methods, and implement it explicitly for a bill type.
2. State the orphan rule, produce its refusal, and work around it with a newtype.
3. Derive the standard traits and say what each one buys at the call site.
4. Choose between static dispatch through a generic and dynamic dispatch through `dyn`, and tell an object-safe trait from one whose methods return `Self`.

## What traits are
<!-- bite: 45914868-59b6-47f1-bd02-66d2d1b46845 -->

[[languages/03-rust/08-error-handling-in-practice|Lesson 08]] ended with behaviour wearing a type's name: to print an error for a person, the enum signed a promise called `Display`; to convert into it, a promise called `From`. But what is that promise, once you look at it directly? A trait is a list of abilities — methods a type must provide, with some abilities already filled in as defaults. A type takes the job by writing an implementation that says, in so many words, "I can do these tasks" — and the compiler then checks the claim everywhere the ability is asked for. Everything else in this lesson is the fine print of that signing: who is allowed to sign for whom, what the compiler derives for free, and two ways of calling the methods once the promise exists.

## Think of it like this
<!-- bite: c2ae932d-320a-47b3-a6ea-c940c005a896 -->

Think of a job advert at the counter. The advert lists the tasks: greet the customer, read the order back, call the kitchen. Anyone who can do those tasks can take the job, whether they have worked the counter for years or started this morning — and the manager checks the listed tasks, not the person's history. Two people on the same advert do the job differently in detail, but a customer at the counter need not know which of them is on shift to be served the same way.

**Where the analogy stops working.** A manager can be fooled by a confident applicant and find out at runtime. The compiler reads every signed promise before the programme runs and refuses the signature whose tasks are missing. It also keeps a registry: the same advert cannot be signed twice for the same person by two different agencies — that registry rule is the orphan rule below.

## Where we stopped
<!-- bite: b9d8e1c1-5a7e-43c5-91b6-6896616240e6 -->

`bill/src/main.rs` holds the [[languages/03-rust/08-error-handling-in-practice|lesson 08]] program: the quantity loader failing through `BillError`, with `Display`, `source()` and `From` written by hand. `bill-experiments/` holds the error projects and check programmes from [[languages/03-rust/08-error-handling-in-practice|lesson 08]]. This lesson rewrites `main.rs` around a `Summary` trait signed by an `Order` and an `Article`, called statically and dynamically, and runs the derivable traits, associated types and blanket impls as experiments.

## Terms used in this lesson
<!-- bite: 46d24ed7-560b-4d48-96bd-be9fb82ddfe5 -->

1. **Trait**: A named list of abilities a type can promise to have, written as method signatures. Also known as an interface in other languages, though a Rust trait carries more than method names — defaults and associated items ride along.
2. **Implementation**: The explicit block where a type signs the promise, written `impl Trait for Type`. Until that block exists, the type does not have the ability, however much its data resembles a type that does.
3. **Default method**: A trait method whose body the trait supplies, so an implementing type inherits the behaviour unless it overrides it. `preview` in this lesson is one; `Iterator`'s adapter family rests on the same mechanism.
## Terms used in this lesson: continued
<!-- bite: 5040ae12-09ea-4ca1-ac37-2dd44f39c074 -->

4. **Trait object**: A value of a type known only by its trait, written `dyn Trait` behind a pointer such as `Box<dyn Summary>`. The concrete type is forgotten at the boundary and recovered through the table below.
5. **Vtable**: The lookup table the compiler builds for a trait object, one entry per method, mapping a call to the concrete implementation at runtime. Also known as a virtual table; dynamic dispatch is a vtable lookup per call.
6. **Associated type**: A placeholder inside a trait that each implementation fixes to one concrete type, written `type Item;` and named outside as `Self::Item`. One impl per type means one associated type per type.

## Defining and implementing
<!-- bite: 4474acf7-2db8-451b-9316-dfd425bf057a -->

```rust
// fragment — not a complete program. Run whole in the bill program below.
trait Summary {
    fn summarize(&self) -> String;                    // required

    fn preview(&self) -> String {                     // default implementation
        let text = self.summarize();
        format!("{}...", text.chars().take(20).collect::<String>())
    }
}

struct Article { title: String, body: String }

impl Summary for Article {
    fn summarize(&self) -> String { format!("{}: {}", self.title, self.body) }
    // preview() comes free
}
```

## Defining and implementing: explicit by design
<!-- bite: 83cdbc86-7564-4316-a474-110b44ea86bc -->

Unlike [[languages/02-go/04-methods-and-interfaces|Go's implicit satisfaction]], implementation is **explicit** — you write `impl Trait for Type`. That's a deliberate difference: Go optimises for retrofitting interfaces onto existing types, Rust optimises for knowing exactly which traits a type promises.

Default methods are why traits do more than Java interfaces did pre-8: `Iterator` requires one method (`next`) and gives you seventy for free.

One correction hides in `preview`. The obvious first spelling slices the summary by bytes — `&self.summarize()[..20]` — which panics twice over: on any summary shorter than twenty bytes it is out of range, and on a summary whose twentieth byte falls inside a multi-byte character it splits the character. The version above counts characters instead of bytes and survives both, at the cost of one collected `String`. The bill programme's summaries are short ASCII, but the default method is written for every future implementor, so it is written safely.

## The derivable traits
<!-- bite: 1cccaf2c-b20d-497a-945c-111a4952f609 -->

```rust
// fragment — not a complete program. Run whole in worked example 1.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Default)]
struct Point { x: i32, y: i32 }
```

| Trait | Gives you |
|---|---|
| `Debug` | `{:?}` formatting — derive it on everything |
| `Clone` | explicit `.clone()` |
| `Copy` | implicit copy instead of move; requires `Clone` |
| `PartialEq` / `Eq` | `==`. `Eq` also asserts reflexivity — floats are `PartialEq` only, because `NaN != NaN` |
| `PartialOrd` / `Ord` | `<`, sorting |
| `Hash` | usable as a `HashMap` key |
| `Default` | `Type::default()` |

**Derive `Debug` on every type you write.** It costs nothing and its absence is infuriating when you need it at 2am.

## Worked example 1: the derivable traits
<!-- bite: c2e4c901-6a54-4458-b1c1-bc2bb5176258 -->

Save as `bill-experiments/point_derives.rs` and run it from `bill-experiments/` with `rustc point_derives.rs && ./point_derives`. One derive line, then each promised ability exercised once:

```rust
use std::collections::HashSet;

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Default)]
struct Point {
    x: i32,
    y: i32,
}

fn main() {
    let p = Point { x: 3, y: 4 };
    let q = p.clone();
    println!("{p:?} clone {q:?} equal {}", p == q);

    let mut points = vec![Point { x: 2, y: 1 }, Point { x: 1, y: 9 }, Point { x: 1, y: 2 }];
    points.sort();
    println!("sorted {points:?}");

    let mut seen = HashSet::new();
    seen.insert(p);
    seen.insert(q);
    seen.insert(Point::default());
    println!("distinct points {}", seen.len());
    println!("default {:?}", Point::default());
}
```

## Worked example 1: the trace
<!-- bite: 979783b4-0754-402a-85bf-7b445bc32c22 -->

```text
Point { x: 3, y: 4 } clone Point { x: 3, y: 4 } equal true
sorted [Point { x: 1, y: 2 }, Point { x: 1, y: 9 }, Point { x: 2, y: 1 }]
distinct points 2
default Point { x: 0, y: 0 }
```

Each line is one row of the table signing in. `{:?}` prints the derived `Debug` form twice, `clone()` the explicit copy, and `==` the derived equality holding between the original and its clone. `sort()` is `Ord` at work — field by field, $x$ first then $y$, which is why $(1, 2)$ sorts before $(1, 9)$ and both before $(2, 1)$. The set holds $2$ distinct points because `p` and its clone hash and compare equal, while `default()` contributed the origin. Nothing in the programme writes an impl by hand; the derive line is the whole signature block.

## Traits worth knowing
<!-- bite: 860464fe-f9cf-44a1-b98a-5829852cced4 -->

```rust
// reference spellings — trait names with their call sites. Run whole across this lesson's programmes.
Display          // user-facing {} — implement by hand, never derived
Debug            // developer-facing {:?}
From<T> / Into<T>  // conversion; implement From, get Into free
TryFrom / TryInto  // fallible conversion
Iterator         // → 11-collections-and-iterators
IntoIterator     // what `for` loops desugar to
Deref            // smart-pointer transparency; String derefs to &str
Drop             // destructor
Default
AsRef<T>         // cheap reference conversion — the flexible-parameter trick
Send / Sync      // thread safety marker traits → 13-concurrency
Error            // → 08-error-handling-in-practice
Add, Sub, Mul... // operator overloading
```

## Traits worth knowing: which direction to implement
<!-- bite: b5e297ec-f73c-481d-b955-1c62f209f7d3 -->

**Implement `From`, never `Into`.** The blanket impl `impl<T, U: From<T>> Into<U> for T` gives you `Into` automatically, and `From` is the more useful direction.

`AsRef` enables the flexible-argument pattern the standard library uses everywhere:

```rust
// fragment — signature only, needs the path types imported. The pattern runs whole in lesson 10.
fn open<P: AsRef<Path>>(path: P)    // accepts &str, String, PathBuf, &Path
```

## The orphan rule
<!-- bite: c317108e-bae2-4155-8bd5-b7fe587882f3 -->

> You can implement a trait for a type only if **you own the trait or you own the type.**

You can't `impl Display for Vec<T>` — both belong to the standard library. Without this rule two crates could provide conflicting impls and the compiler couldn't choose. The refusal, run whole as an **intentional failure**:

```rust
use std::fmt;

impl fmt::Display for Vec<String> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{:?}", self)
    }
}

fn main() {
    println!("{}", vec!["a".to_string()]);
}
```

```text
error[E0117]: only traits defined in the current crate can be implemented for types defined outside of the crate
  |
3 | impl fmt::Display for Vec<String> {
  | ^^^^^^^^^^^^^^^^^^^^^^-----------
  |                       |
  |                       `Vec` is not defined in the current crate
  |
  = note: define and implement a trait or new type instead
```

## The orphan rule: the newtype workaround
<!-- bite: 5feeabed-1a85-4f57-9cc8-4fcc3ad7941f -->

The workaround is the **newtype** pattern from [[languages/03-rust/06-structs-enums-and-pattern-matching|lesson 06]], run whole as `bill-experiments/wrapper_check.rs` with `rustc wrapper_check.rs && ./wrapper_check`, its `main` printing the wrapper over `jollof` and `beans`:

```rust
use std::fmt;

struct Wrapper(Vec<String>);

impl fmt::Display for Wrapper {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "[{}]", self.0.join(", "))
    }
}

fn main() {
    let dishes = Wrapper(vec!["jollof".to_string(), "beans".to_string()]);
    println!("{dishes}");
}
```

```text
[jollof, beans]
```

`Wrapper` is your type, so your `Display` impl is legal, and the inner `Vec` rides inside it. Zero runtime cost — it compiles to the inner type — and it's used constantly in real code.

**Done when** E0117 has been read whole, the wrapper prints its bracketed list, and you can say which of the two owned things — trait or type — the wrapper owns that `Vec<String>` did not.

## Static vs dynamic dispatch
<!-- bite: 3d105934-550f-42aa-b888-02b62cc4cc69 -->

The distinction that matters for performance and for what compiles.

**Static dispatch** — `impl Trait` or a generic. Monomorphised: the compiler stamps out a separate copy per concrete type, then inlines. Zero cost, bigger binary, slower compile.

```rust
// fragments — the two spellings of the static form. Run whole in the bill program below.
fn notify(item: &impl Summary) { }              // sugar for the generic form
fn notify<T: Summary>(item: &T) { }             // identical
```

## Static vs dynamic dispatch: the dynamic form
<!-- bite: 568ee52a-96f0-48c5-8def-51b225be311e -->

**Dynamic dispatch** — `dyn Trait`. One copy, vtable lookup at runtime, exactly like a Java interface call.

```rust
// fragments — the dynamic form and its collection. Run whole in the bill program below.
fn notify(item: &dyn Summary) { }
let items: Vec<Box<dyn Summary>> = vec![Box::new(article), Box::new(tweet)];
```

**Use `dyn` when you need a heterogeneous collection** — that `Vec` above can't be generic, because a `Vec<T>` holds one type. That's the main reason to reach for it. Otherwise prefer static dispatch.

The cost of `dyn` is a pointer indirection and no inlining. It's small; measure before contorting your design to avoid it.

## Static vs dynamic dispatch: object safety
<!-- bite: df992098-2ac1-4625-a967-c49f0f454680 -->

Not every trait can be a `dyn Trait`. Roughly, a trait is object-safe if no method returns `Self` and no method has generic type parameters — because the vtable would need to know the concrete type.

```rust
// fragments — trait shapes that have no vtable. The first is refused whole in worked example 3.
trait Bad { fn clone_me(&self) -> Self; }       // NOT object-safe
trait Bad2 { fn generic<T>(&self, t: T); }      // NOT object-safe
```

"The trait cannot be made into an object" is that error, and the usual fix is returning `Box<dyn Trait>` instead of `Self`.

## Associated types
<!-- bite: 1557c776-badc-4ed6-ba4d-503382026fda -->

```rust
// fragments — not complete programs. Run whole over Menu in worked example 2.
trait Container {
    type Item;                                  // associated TYPE
    fn get(&self, i: usize) -> Option<&Self::Item>;
}

impl Container for MyVec {
    type Item = String;
    fn get(&self, i: usize) -> Option<&String> { }
}
```

Versus a generic parameter:

```rust
// fragment — signature only.
trait Container<T> { fn get(&self, i: usize) -> Option<&T>; }
```

**Associated type = one impl per type.** `MyVec` is a container of exactly one thing. **Generic parameter = many impls per type.** `MyVec` could implement `Container<String>` and `Container<i32>`.

`Iterator` uses an associated type because a given iterator yields one type. `From<T>` uses a generic parameter because a type can convert from many things. Choosing correctly is most of designing a trait.

## Supertraits and blanket impls
<!-- bite: fff5c41b-2488-447b-9311-7ad658a3fca2 -->

```rust
// fragments — not complete programs. Run whole over Menu in worked example 2.
trait Loud: Summary {                    // requires Summary
    fn shout(&self) -> String { self.summarize().to_uppercase() }
}
```

```rust
// fragment — not a complete program. The same blanket shape runs whole in worked example 2.
impl<T: Display> MyTrait for T {         // blanket impl — every Display type gets MyTrait
    fn describe(&self) -> String { format!("{self}") }
}
```

Blanket impls are how `ToString` exists for every `Display` type, and how `Into` exists for every `From`. They're powerful and they interact with the orphan rule, so use them sparingly outside libraries.

## The bill program now summarises
<!-- bite: c8fcf2d4-4493-4ba6-899b-0ec7cbb6c07c -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. One trait, two implementors, both dispatches — the static forms called on each type, the dynamic form on one, and a boxed collection holding the other:

```rust
trait Summary {
    fn summarize(&self) -> String;

    fn preview(&self) -> String {
        let text = self.summarize();
        format!("{}...", text.chars().take(20).collect::<String>())
    }
}

struct Order {
    dish: String,
    quantity: u32,
}

impl Summary for Order {
    fn summarize(&self) -> String {
        format!("{} x {}", self.quantity, self.dish)
    }
}

struct Article {
    title: String,
    body: String,
}

impl Summary for Article {
    fn summarize(&self) -> String {
        format!("{}: {}", self.title, self.body)
    }
}

fn notify_static(item: &impl Summary) {
    println!("static (impl Trait): {}", item.summarize());
}

fn notify_generic<T: Summary>(item: &T) {
    println!("static (generic): {}", item.summarize());
}

fn notify_dyn(item: &dyn Summary) {
    println!("dynamic (dyn): {}", item.summarize());
}

fn main() {
    let order = Order { dish: "jollof rice".to_string(), quantity: 2 };
    let article = Article {
        title: "Lunch rush".to_string(),
        body: "kitchen serves forty plates".to_string(),
    };

    notify_static(&order);
    notify_generic(&article);
    notify_dyn(&order);
    println!("preview: {}", order.preview());

    let items: Vec<Box<dyn Summary>> = vec![Box::new(article), Box::new(order)];
    for item in &items {
        println!("boxed: {}", item.summarize());
    }
}
```

**Done when** the same order has been summarised through all three calling forms, the default `preview` has added its dots without overriding anything, and the boxed collection has printed an article and an order through one loop.

## Seeing static and dynamic dispatch
<!-- bite: b55f9ec6-666d-48fc-8265-4e6dbb88016c -->

The copies pictured as a model — counts of what the compiler stamps, asserted from the calls above, not timings anyone measured:

![The dispatch copies pictured as a model where the static generic forms stamp one specialised copy for Order and a second for Article that the compiler can inline, while the dyn form keeps one copy reached by vtable lookup per call and lets one boxed collection hold both types side by side](images/rust-dispatch.svg)

## Worked example 2: containers, supertraits and blankets
<!-- bite: 43710180-d33a-4ac0-ad95-d553631445af -->

Save as `bill-experiments/container_check.rs` and run it from `bill-experiments/` with `rustc container_check.rs && ./container_check`. The fragments above run whole over one `Menu` type, plus the blanket impl over every `Display` type:

```rust
trait Container {
    type Item;
    fn get(&self, i: usize) -> Option<&Self::Item>;
    fn count(&self) -> usize;
}

struct Menu {
    items: Vec<String>,
}

impl Container for Menu {
    type Item = String;

    fn get(&self, i: usize) -> Option<&Self::Item> {
        self.items.get(i)
    }

    fn count(&self) -> usize {
        self.items.len()
    }
}

trait Summary {
    fn summarize(&self) -> String;
}

impl Summary for Menu {
    fn summarize(&self) -> String {
        format!("menu: {} dishes", self.count())
    }
}

trait Loud: Summary {
    fn shout(&self) -> String {
        self.summarize().to_uppercase()
    }
}

impl Loud for Menu {}

trait Describe {
    fn describe(&self) -> String;
}

impl<T: std::fmt::Display> Describe for T {
    fn describe(&self) -> String {
        format!("{self}")
    }
}

fn main() {
    let menu = Menu { items: vec!["jollof".to_string(), "beans".to_string()] };
    println!("count {}", menu.count());
    println!("second {:?}", menu.get(1));
    println!("missing {:?}", menu.get(9));
    println!("summary {}", menu.summarize());
    println!("shout {}", menu.shout());
    println!("describe {}", 42.describe());
}
```

## Worked example 2: the trace
<!-- bite: 7596f23b-d178-4caa-a678-16069845315a -->

```text
count 2
second Some("beans")
missing None
summary menu: 2 dishes
shout MENU: 2 DISHES
describe 42
```

`type Item = String` fixed the container's one element type, so `get` hands back `Option<&String>` — `Some("beans")` for the second dish, `None` past the end, with the bound checked by the `Vec` underneath. `Loud` signed nothing of its own: the supertrait bound made `Summary` a precondition of the impl, and `shout` only had to uppercase what `summarize` produced. The last line never touches `Menu` at all — the blanket impl gave `describe` to every `Display` type in the programme, integers included, which is the `ToString` and `Into` mechanism wearing this lesson's clothes.

## Worked example 3: the object-safety refusal
<!-- bite: 7d78b6ae-0ce9-413d-a6cd-957eb15f4456 -->

One more complete programme, an **intentional failure**. Save as `bill-experiments/object_check.rs`, run it from `bill-experiments/` with `rustc object_check.rs`, and read the refusal:

```rust
trait Bad {
    fn clone_me(&self) -> Self;
}

struct Dish(String);

impl Bad for Dish {
    fn clone_me(&self) -> Self {
        Dish(self.0.clone())
    }
}

fn main() {
    let item: Box<dyn Bad> = Box::new(Dish("jollof".to_string()));
    println!("{}", item.clone_me().0);
}
```

```text
error[E0038]: the trait `Bad` is not dyn compatible
   |
14 |     let item: Box<dyn Bad> = Box::new(Dish("jollof".to_string()));
   |                       ^^^ `Bad` is not dyn compatible
   |
   = help: consider moving `clone_me` to another trait
   = help: only type `Dish` implements `Bad`; consider using it directly instead.
```

## Worked example 3: reading the refusal
<!-- bite: 572fd737-525c-4d68-8ef5-1bd7fe3ad97e -->

The impl is flawless — `Dish` may sign `Bad` as a concrete type. The refusal is at the box: a vtable entry for `clone_me` would have to produce a `Self`, and behind `dyn Bad` the compiler has deliberately forgotten which concrete type `Self` is. Returning `Box<dyn Bad>` from the method instead is the usual redesign, moving the "make another one" ability somewhere a concrete type is still known.

**Done when** both refusals — E0117 at the impl and E0038 at the box — have been read whole, and you can say which owned thing the newtype owns, and which forgotten fact the vtable cannot recover.

## Traits vs inheritance
<!-- bite: 2eae2fca-d5d1-4818-9dc8-99d9462d99c3 -->

There is **no inheritance** in Rust. No base classes, no `extends`, no overriding a parent's method.

What you get instead:

- **Shared behaviour** → traits with default methods
- **Shared data** → composition; put the common struct in a field
- **Polymorphism** → generics (static) or `dyn Trait` (dynamic)

This means no fragile base class problem, no diamond problem, and no "where is this method actually defined" archaeology. It also means genuinely deep hierarchies are awkward — which is mostly a feature, since [[concepts/02-design-patterns/index|composition over inheritance]] is the advice everywhere anyway. Rust just removed the option.

## The Rust in this lesson
<!-- bite: f9928260-ca0f-4ad5-b4db-07328c0e4902 -->

1. **Explicit promises**: a trait lists required methods and supplies defaults, and a type gains the ability only by writing `impl Trait for Type` — never by resemblance.
2. **Default methods**: behaviour the trait fills in, inherited free and overridable, from `preview` here to `Iterator`'s adapter family.
3. **The orphan rule**: trait or type must be yours, E0117 refuses the rest, and a newtype wrapper over the foreign type is the standard workaround.
4. **Derivable traits**: one derive line buys debugging, cloning, copying, comparing, ordering, hashing and defaulting, each exercised in worked example 1.
## The Rust in this lesson: continued
<!-- bite: 3cb72a24-6eeb-433b-b0e4-b6d4d5de3f03 -->

5. **Static dispatch**: generics and `impl Trait` stamp a specialised copy per concrete type — inlinable, zero-cost at the call, paid in binary size and compile time.
6. **Dynamic dispatch**: `dyn Trait` keeps one copy behind a vtable, buys heterogeneous collections, and can only carry object-safe traits — no `Self` returns, no generic methods, E0038 otherwise.
7. **Associated types, supertraits, blankets**: one fixed type per impl, preconditions between traits, and implementations granted to every type meeting a bound.

## Common pitfalls and traps
<!-- bite: ba438e76-e919-49df-a92f-21dceef991fd -->

1. **Expecting Go-style implicit satisfaction.** A type with the right methods but no `impl` block does not have the trait, and the compiler will say the trait is not implemented. Resemblance is not a signature.
2. **Fighting the orphan rule instead of wrapping.** `impl Display for Vec<T>` will never compile, in any edition, for anyone. The wrapper is one line and compiles to the inner type.
3. **Deriving `Eq` on floats.** `Eq` promises reflexivity and `NaN != NaN` breaks it, so float types derive `PartialEq` only. The compiler enforces this one; the reasoning is worth keeping.
## Common pitfalls and traps: continued
<!-- bite: f97e22f3-5a81-47ce-a091-26cf6b2a2f44 -->

4. **Reaching for `dyn` out of habit.** A generic parameter costs nothing at runtime and keeps inlining; the boxed trait object pays an indirection per call. Dyn earns its keep for heterogeneous collections, not for single known types.
5. **Designing a method that returns `Self` for a trait meant to be boxed.** The vtable cannot produce a forgotten concrete type. Either the trait stays concrete-only, or the method returns `Box<dyn Trait>` or a caller-supplied type.
## Common pitfalls and traps: continued again
<!-- bite: 20e4dcd8-f8df-4384-bffd-72301fe59581 -->

6. **Slicing a summary by bytes in a default method.** Twenty bytes in can land inside a character or past the end of a short string. The byte slice is the obvious spelling and the panicking one; count characters instead.
7. **Blanket-impl collisions.** A blanket impl for every `Display` type occupies ground other impls might want, and E0117 guards the border. Use blankets sparingly outside libraries, where the audience is only you.

## Check your understanding
<!-- bite: 92cbe730-4a75-46b1-8424-2fa71f76c62d -->

Try each one before you open the answer.

1. <!-- q: mcq id="60d56480" -->
   A type has methods with exactly the names and shapes a trait declares, but no `impl` block for that trait exists. Does the type have the trait?

   - [ ] Yes, satisfaction is structural, as in Go
   - [x] No: Rust implementation is explicit, and without `impl Trait for Type` the ability is absent
   - [ ] Only inside the crate that defined the type

   <details><summary>Answer</summary>

   Absent. The promise must be signed in so many words; resemblance to a conforming type buys nothing, which is what makes every trait a type holds findable by grepping its impls.

   </details>

2. <!-- q: gap id="a6983c3d" answers="newtype" accept="newtype|wrapper" -->
   When the orphan rule refuses an impl for a foreign type, the standard workaround wraps it in a type of your own called a ___.

   <details><summary>Answer</summary>

   A newtype. `Wrapper(Vec<String>)` is your type, so your `Display` impl is legal, and it compiles to the inner `Vec` with no runtime cost.

   </details>

3. <!-- q: exact id="15ef1371" answer="E0117" accept="e0117" -->
   `impl fmt::Display for Vec<String>` is attempted in a programme. Type the error code.

   <details><summary>Answer</summary>

   E0117, the orphan rule: neither the trait nor the type belongs to this crate, so the impl is refused before any body is read.

   </details>

4. <!-- q: mcq id="d743cf48" -->
   Why is `Vec<Box<dyn Summary>>` written with `dyn` rather than as a generic?

   - [ ] Because generics cannot be used with traits at all
   - [x] Because the collection must hold different concrete types side by side, and a `Vec<T>` holds exactly one
   - [ ] Because `dyn` is faster than monomorphisation

   <details><summary>Answer</summary>

   Heterogeneity. A generic stamps one copy per type and a vector of one type; mixing an article and an order in one collection requires the erased, vtable-dispatched form. Speed is not the reason — the static form is the faster one.

   </details>

5. <!-- q: exact id="ecf0f91f" answer="E0038" accept="e0038" -->
   `trait Bad { fn clone_me(&self) -> Self; }` is used as `Box<dyn Bad>`. Type the error code.

   <details><summary>Answer</summary>

   E0038, not dyn compatible. A vtable entry returning `Self` would need the concrete type the trait object deliberately forgot.

   </details>

6. <!-- q: open id="42382c45" -->
   In your own words: `preview` slices `&self.summarize()[..20]` in the obvious spelling. Name one input on which it panics and say what the chars-based spelling does instead.

   <details><summary>Answer</summary>

   Model answer: any summary under twenty bytes panics with an out-of-range slice — and a summary whose twentieth byte splits a multi-byte character panics on the boundary instead. The chars spelling takes up to twenty whole characters and appends the dots regardless of length, so short summaries and non-ASCII text survive.

   </details>

## Check your understanding: worked problems
<!-- bite: 2abab846-646a-481c-86da-eda3c0b660b1 -->

1. <!-- q: exact id="de0c90a1" answer="2" accept="2|two" -->
   ```rust
   #[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Default)]
   struct Point { x: i32, y: i32 }

   let mut seen = HashSet::new();
   seen.insert(Point { x: 3, y: 4 });
   seen.insert(Point { x: 3, y: 4 });
   seen.insert(Point::default());
   ```
   Type the final value of `seen.len()`.

   <details><summary>Answer</summary>

   $2$. The first two inserts are equal under the derived `PartialEq` and hash identically, so the set keeps one of them; the default point $(0, 0)$ is the second distinct value.

   </details>

2. <!-- q: mcq id="4b8d9622" -->
   ```rust
   let mut points = vec![Point { x: 2, y: 1 }, Point { x: 1, y: 9 }, Point { x: 1, y: 2 }];
   points.sort();
   ```
   With the derived `Ord` from worked example 1, what is the first element afterwards?

   - [ ] `Point { x: 2, y: 1 }`
   - [x] `Point { x: 1, y: 2 }`
   - [ ] `Point { x: 1, y: 9 }`

   <details><summary>Answer</summary>

   $(1, 2)$. Derived ordering compares field by field, $x$ then $y$: the two points with $x = 1$ precede the one with $x = 2$, and between them $y = 2$ precedes $y = 9$.

   </details>

3. <!-- q: exact id="db2bc9ec" answer="menu: 2 dishes" accept="menu: 2 dishes" -->
   A `Menu` with items `["jollof", "beans"]` implements `Summary` as `format!("menu: {} dishes", self.count())` and `Loud` uppercases the summary. Type what `menu.shout()` returns.

   <details><summary>Answer</summary>

   `MENU: 2 DISHES`. The count is $2$, the summary is `menu: 2 dishes`, and `shout` only uppercases it — the supertrait supplied the sentence, `Loud` supplied the volume.

   </details>

4. <!-- q: exact id="c8ec46ff" answer="1" accept="1|one" -->
   `notify` is called through `&dyn Summary` with an `Order`, then an `Article`, then a boxed collection holding both. Type how many copies of the calling code the dynamic form keeps in total.

   <details><summary>Answer</summary>

   $1$. However many concrete types ride behind the trait objects, the dynamic form keeps a single copy of the dispatch, reached by vtable lookup per call. The static forms of the same calls stamp one specialised copy per concrete type — $2$ here — which is the modelled count in the dispatch picture.

   </details>

## Practice — independent task
<!-- bite: dd303cd9-250e-48cf-b936-3c42d3f05634 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Give the bill `Order` a `preview` override that appends the quantity (`2 x jollof rice` becomes `2 x jollof rice (x2)`), run the bill programme, and say in one sentence which calls changed.
2. Write `bill-experiments/wrapper_check.rs` from scratch: attempt `impl Display for Vec<String>`, read E0117 whole, then wrap the vector in your own type and print it.
## Practice — independent task: continued
<!-- bite: 6af63f15-3e33-4f38-9dc9-0ac038ab7c5d -->

3. Add a `Bad2` trait with a generic method to `object_check.rs` as a boxed type and read its refusal, then redesign `Bad` to return `Box<dyn Bad>` and run the redesigned pair whole.
4. In the bill programme, replace the `notify_dyn` call with a `Vec<Box<dyn Summary>>` holding three items (two orders, one article) and confirm the loop prints all three summaries in insertion order.

**Done when** the override changes only the overridden calls, E0117 and both object-safety refusals have been read and redesigned around, and the three-item boxed collection prints article and orders in the order it was built.

## Your project so far
<!-- bite: 25020391-c053-4c7b-9a69-ffae16a0b605 -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 09: Summary over Order and Article, static and dyn calls, boxed collection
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
└── object_check.rs             ← lesson 09 worked example 3: Box<dyn Bad> refused with E0038, Self return named
```

## Tradeoffs, limits and extensions
<!-- bite: 6eb5c922-a7b9-4f7d-8840-c7c2be21a671 -->

Explicitness is the whole trade. Because every promise is an `impl` block in the source, a type's abilities are greppable and a crate boundary cannot silently grow new behaviour — and the same explicitness means retrofitting an ability onto two hundred existing types writes two hundred blocks, where Go's implicit satisfaction would have taken none. The orphan rule extends that trade to the ecosystem: no two crates can fight over the same promise, at the price of the wrapper dance for foreign pairs. Dispatch splits the cost differently again — static stamps copies the optimiser can see through, paid in binary size and compile time, while dynamic keeps one copy and a lookup. The picture in this lesson counts copies because that is what can be asserted without a benchmark; measuring actual call overhead on your workload, with your types, is the only honest version of the performance claim, and [[languages/03-rust/18-performance-and-zero-cost|lesson 18]] takes up that measuring. What traits deliberately refuse — inheritance hierarchies — is left refused cheaply: composition carries the shared data, defaults carry the shared behaviour, and generics carry the polymorphism.

## Before moving on
<!-- bite: 445479a6-b80f-4ada-ab9f-a198e7a14fba -->

The bill counter now speaks in promises: an order and an article both summarise because each signed the same job description in its own words, one default `preview` serves both, a menu counts its dishes through an associated type fixed once, and the compiler stamps specialised copies for the known types while keeping a single vtable route for the mixed collection. Promises are checked at signing time. The next question is the promise's other half — stating, on a generic definition itself, which abilities its type parameters must bring, and what the compiler does with that statement before any concrete type arrives.

**Next:** [[languages/03-rust/10-generics-and-trait-bounds|10 — Generics and Trait Bounds]]. One definition for many types, bounds checked at the definition, monomorphisation, closure traits and const generics, over the same bill helpers.

## Related
<!-- bite: 6fdd76ae-c205-431e-890e-f1b55a9b147b -->
- [[languages/03-rust/10-generics-and-trait-bounds|Generics and Trait Bounds]] — constraining generics with traits
- [[languages/03-rust/11-collections-and-iterators|Collections and Iterators]] — `Iterator`, the best trait in the library
- [[languages/02-go/04-methods-and-interfaces|Go: Interfaces]] — implicit satisfaction, for contrast
- [[languages/01-java/01-language/03-oop|Java: OOP]] — the inheritance model Rust rejected
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 12bb1f9b-c75d-4913-92f6-f00974015efc -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 09 `bill/` program built by cargo printed the order and article through the static, generic and dynamic forms, the default preview with its dots, and both boxed summaries in insertion order; `point_derives.rs` printed the derived debug forms, the sort order, the distinct count of $2$ and the default origin; `container_check.rs` printed the count, both lookups, the summary, the shout and the blanket describe; `wrapper_check.rs` printed its bracketed dish list. The intentional failures failed as quoted: E0117 for `Display` on `Vec<String>`, with the compiler's own newtype suggestion, and E0038 for `Box<dyn Bad>`, with the `Self`-return reason named. Two corrections against the original text: the default `preview` method's byte slice `&self.summarize()[..20]` panics on summaries shorter than twenty bytes — the bill's own two-word summary included — and on any summary whose twentieth byte splits a character, so the lesson's spelling counts characters with `take(20)` instead, and the section says why; and the orphan rule's workaround, shown in the original as a bare impl fragment, is printed here as a complete runnable programme with its output. The dispatch picture is a labelled model of copy counts asserted from the bill programme's calls, not a measurement of call cost.
- **Level:** Intermediate. **Covers:** Shared behaviour without inheritance. Rust's answer to interfaces, and it does more than they do. `[reference]` material, run-verified as above; the `bill/` program remains the learner project built inside these lessons, not production experience.
