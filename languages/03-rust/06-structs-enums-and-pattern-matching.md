---
id: 15bc84ea-7733-4ac9-b14f-fcdca5fb6163
---

# Structs, Enums and Pattern Matching

**A struct groups named values, an enum is one of a few shapes with its own data, and `match` checks the shape — every case, or the compiler refuses it.**

## Before you start
<!-- bite: d0cd8f59-b816-4984-bc9d-8ead4396d328 -->

You need the lifetimes programme from [[languages/03-rust/05-lifetimes|05 — Lifetimes]]: the zero-copy parser borrowing the order text, `longest` under its shared label, and the experiment files beside it. You should be able to say what an annotation changes and point at the last use that ends a borrow in that programme. This lesson gives the bill data a shape worth borrowing: records for orders and a status type that can only ever be one stage at a time.

After this lesson you will be able to:

1. Declare a struct in its three forms, build it with shorthand and update syntax, and say which fields an update syntax line moves out of its source.
2. Write an enum whose variants carry different data, and explain why a value of that type cannot be in two states at once.
3. Match exhaustively on an enum, read the compiler's missing-variant error, and use `if let`, `let else` and `while let` where one arm matters.
4. Model a small state machine so the invalid states — connected and failed, a socket while disconnected — have no way to be written down.

## What structs, enums and pattern matching are
<!-- bite: 32670e43-73c8-4b31-943f-38508597fd5b -->

[[languages/03-rust/05-lifetimes|Lesson 05]] ended with borrowed text and no place to put it: a parser could hand back slices of an order, but the order itself was only a string. What if the order needs a dish, a quantity, a price — and a stage it is currently in, where each stage comes with its own facts? A struct answers the first half: one record holding named fields. An enum answers the second: a type whose values are one of a fixed list of shapes, each shape allowed to carry exactly the data that shape needs. Pattern matching is then how code asks which shape a value is, pulls the data out, and acts — and because the compiler knows the full list of shapes, it makes you answer for every one.

## Think of it like this
<!-- bite: e6bd0508-ed44-4ef8-b443-c5cc66bcb4ab -->

Think of the ticket rail in a kitchen. Each order gets one ticket, and the ticket sits at exactly one station at a time: on the grill rail it shows the station and when it landed there, on the pass it shows nothing extra, and if the customer leaves it gets a reason written on it. The ticket never shows two stations at once, because there is only one ticket.

**Where the analogy stops working.** A paper ticket can be ticked in two boxes by a careless hand, and nobody stops it until someone reads it. An enum value cannot be ticked twice: there is no second box to tick, because the type holds one variant and its payload or nothing. And when code reads the ticket, a `match` must say what to do at every station on the rail — the compiler will not let a station go unhandled.

## Where we stopped
<!-- bite: e222cc83-e9ef-4731-83a9-8932ce2b1167 -->

`bill/src/main.rs` holds the [[languages/03-rust/05-lifetimes|lesson 05]] program: the zero-copy `Parser<'a>` borrowing the order text, `longest` under one shared label, and a `'static` line. `bill-experiments/` holds the slices and four-patterns programmes from [[languages/03-rust/04-borrowing-and-references|lesson 04]] and the longest and parser programmes from [[languages/03-rust/05-lifetimes|lesson 05]]. This lesson rewrites `main.rs` around an `Order` record and an `OrderStatus` enum for the same bill counter, and runs the struct and pattern fragments whole as experiments.

## Terms used in this lesson
<!-- bite: 1080b96d-5c1e-4ee3-bb8a-ff5a303816ac -->

1. **Struct**: A record type grouping named values under one name. An `Order` struct can hold its dish, its quantity and its price, and code reaches each field by name.
2. **Tuple struct**: A struct whose fields are carried by position rather than name, written `Point(f64, f64)`. Position is the whole interface, so it suits a pair whose meaning is order alone.
3. **Newtype**: A tuple struct wrapping a single value to make a distinct type out of it, such as `OrderId(u64)`. The wrapped value keeps its type, and the wrapper is a different type from every other wrapper over the same value.
4. **Unit struct**: A struct with no fields at all, written `Marker;`. It is a named marker value of zero size, useful when a type needs to exist as a token rather than as data.
## Terms used in this lesson: continued
<!-- bite: b240ce9e-facf-4f0f-a166-c6aecb53083a -->

5. **Enum**: A type whose values are one of a fixed list of choices. Each choice is a **variant**, and a variant may carry data — the same data, or different data, from every other variant.
6. **Sum type**: An enum read as an algebraic data type, where a value is *exactly one* of its shapes with that shape's data. Also known as an **algebraic data type**; the name matters less than the guarantee that no value holds two shapes at once.
7. **Pattern**: A description of a shape to match a value against. A pattern can be a literal, a variant name, a range, or a structure with bindings inside it that name the pieces it finds.
8. **Exhaustive**: Covering every case the compiler knows a type can take. A `match` that stays exhaustive compiles; one that misses a variant is refused, with the missing case named.

## Structs
<!-- bite: b0a9d95a-023b-427f-bb61-8e6751a147ad -->

The forms side by side, as fragments; worked example 1 runs them whole:

```rust
// fragments — not a complete program. Run whole in worked example 1.
struct User { name: String, email: String, active: bool }

struct Point(f64, f64);      // tuple struct
struct Meters(f64);          // newtype — a distinct type wrapping one value
struct Marker;               // unit struct — zero size

let u = User { name: "K".into(), email: "k@x.com".into(), active: true };
let User { name, .. } = u;   // destructuring, ignoring the rest
```

Three declarations, three different promises. `User` names its fields, so `u.email` says what it means. `Point` trusts position: the first `f64` is $x$, the second $y$, by convention only. `Meters` wraps one value so that metres are a different type from any other `f64` declaration, and `Marker` promises nothing but its name. Destructuring in the last line pulls `name` out of `u` and ignores the rest with `..` — and because the pattern is not behind a reference, it moves the `String` out of `u`, leaving `u` unusable. Worked example 1 destructures behind `&u` where the original stays usable afterwards, and moves only where the move is the point.

## Structs: shorthand, update syntax and the newtype
<!-- bite: 25851493-177f-4116-83de-7405c42a35a6 -->

Two ways to build a struct value without writing every field name twice:

```rust
// fragments — not a complete program. Run whole in worked example 1.
fn new(name: String) -> User {
    User { name, email: String::new(), active: true }   // `name` for `name: name`
}

let u2 = User { email: "new@x.com".into(), ..u1 };   // rest from u1 — MOVES non-Copy fields out of u1
```

Writing `name` alone inside the braces means `name: name`: where the binding and the field share a name, one word does both jobs. Update syntax fills every unmentioned field from `..u1`, and the catch from [[languages/03-rust/03-ownership|lesson 03]] still applies: copying the rest out of `u1` *moves* its non-`Copy` fields, so `u1` is finished after that line. Say it plainly whenever you write `..u1`: the new value owns what the old one held.

## Structs: shorthand, update syntax and the newtype, continued
<!-- bite: 818df6ca-4809-4a94-a6c2-f39c6ac20941 -->

The newtype pattern then earns its keep:

```rust
// fragments — declarations only. The type mismatch they prevent is worked example 3.
struct UserId(u64);
struct OrderId(u64);
```

Distinct types, zero runtime cost, and passing one where the other belongs is a compile error — worked example 3 runs exactly that refusal. It is also how you attach your own trait impls to a foreign type, working around the orphan rule in [[languages/03-rust/09-traits|lesson 09]].

## Structs: methods and the four receivers
<!-- bite: 119172ea-1722-416c-9d1b-549e45d199d3 -->

Behaviour hangs off a struct in an `impl` block. The four forms, as signature sketches; worked example 1 runs bodies under each:

```rust
// fragments — signatures only. Run whole in worked example 1.
impl User {
    fn new(name: String) -> Self { }        // associated function — no self; called User::new()
    fn greet(&self) -> String { }           // borrows
    fn rename(&mut self, n: String) { }     // mutably borrows
    fn consume(self) -> String { self.name } // TAKES ownership — caller can't use it after
}
```

The four receiver forms are `self`, `&self`, `&mut self`, and none. Choosing between them *is* API design in Rust: `consume(self)` is the builder-pattern receiver that ends the value's usable life in the caller's hands, `&self` is the default read-only borrow, and `&mut self` announces that the call changes the value. `new` takes no receiver at all and is called through the type name, `User::new(...)`.

**Done when** you can look at any one of the four forms and say who owns the value during the call and what remains usable afterwards.

## Enums are sum types
<!-- bite: 2b63c495-74ac-4979-a6a2-270da255aea3 -->

This is the part that's genuinely different. A Rust enum isn't a named integer — **each variant can carry different data**:

```rust
// fragment — not a complete program. The bill program below runs the same shape whole.
enum Message {
    Quit,                           // no data
    Move { x: i32, y: i32 },        // named fields, like a struct
    Write(String),                  // one value
    ChangeColor(i32, i32, i32),     // a tuple
}
```

This is an **algebraic data type**: a value is *exactly one* of these shapes, and the compiler knows it. In Java or Go you'd model this with an interface plus four classes, or a struct with four nullable fields and a tag — both of which let you construct invalid states. Here it's unrepresentable.

## Enums are sum types: the two in the standard library
<!-- bite: 5e32b402-c450-49e9-8a74-a1235154785c -->

The two you'll use constantly are in the standard library, spelled here as the library defines them:

```rust
// fragments — how the standard library defines these two enums. Used whole in lesson 07.
enum Option<T> { Some(T), None }
enum Result<T, E> { Ok(T), Err(E) }
```

**There is no `null` in Rust.** Absence is `Option<T>`, and it's a *different type* from `T` — so you cannot forget to check it. That single decision removes Tony Hoare's "billion-dollar mistake" from the language. [[languages/03-rust/07-option-and-result|Lesson 07]] is devoted to these two enums; here they matter because they are sum types like any other, variants carrying data, matched the same way.

## `match`
<!-- bite: 4cc0f87e-38c0-4a66-8a8a-f77a050571f2 -->

Matching on the `Message` enum, as a fragment; the bill program runs a full match whole:

```rust
// fragment — not a complete program. The bill program below runs a match this shape whole.
match msg {
    Message::Quit => println!("quit"),
    Message::Move { x, y } => println!("move to {x},{y}"),
    Message::Write(text) => println!("{text}"),
    Message::ChangeColor(r, g, b) => println!("rgb({r},{g},{b})"),
}
```

**`match` is exhaustive.** Miss a variant and it doesn't compile. This is the feature that makes enums so useful: adding a variant to an enum turns every `match` on it into a compile error listing exactly what needs updating. Refactoring becomes mechanical instead of hopeful. That's the concrete argument for enums over interfaces — with an interface, adding a case fails silently at runtime in whatever code forgot about it.

## `match`: as an expression
<!-- bite: 8373f774-51f6-4a28-8637-cc1cf9991008 -->

`match` is an expression, so it produces a value:

```rust
// fragment — not a complete program. Run whole in worked example 2.
let status = match code {
    200 => "ok",
    404 => "not found",
    _   => "other",        // _ is the catch-all
};
```

Use `_` sparingly on your own enums. It defeats exhaustiveness — the whole point — by silently absorbing new variants.

## `match`: patterns in full
<!-- bite: 0d81ff18-a9dd-45c8-bef5-1919e1fe5106 -->

Patterns go well beyond variant names. As fragments; worked example 2 runs each shape whole and printing:

```rust
// fragments — not a complete program. Run whole in worked example 2.
match x {
    1 | 2 | 3 => "small",              // or
    4..=10 => "medium",                // inclusive range
    n if n > 100 => "huge",            // guard
    n => "other",                      // binding
}

match point {
    Point { x: 0, y } => ...,          // destructure with a literal
    Point { x, .. } => ...,            // ignore the rest
}
```

## `match`: patterns in full, continued
<!-- bite: a8bb6b01-a93a-471c-8b42-c22cbe014ab9 -->

The slice shapes and the at-binding, as fragments — run whole in worked example 2:

```rust
// fragments — not a complete program. Run whole in worked example 2.
match slice {
    [] => "empty",
    [one] => "single",
    [first, .., last] => "many",       // slice patterns
    [first, rest @ ..] => ...,         // @ binds while matching
}

match opt {
    Some(n @ 1..=5) => ...,            // bind AND constrain
    _ => ...,
}
```

Patterns nest arbitrarily, and destructuring works in `let`, function parameters, and `for` too — not just `match`. The guard arm deserves a second look: `n if n > 100` binds `n` and then asks a further question, so the arm fires only when the condition holds and matching falls through otherwise. The `@` binding does the mirror job on a sub-pattern: `n @ 1..=5` both checks the range and keeps the value under the name `n`.

## `if let`, `let else`, `while let`
<!-- bite: 9dc85e23-71b5-49d2-a772-467b43d8f0af -->

`match` with one interesting arm is noisy, so there are shorthands. As fragments; worked example 2 runs each form whole:

```rust
// fragments — not a complete program. Run whole in worked example 2.
if let Some(v) = opt {
    println!("{v}");
} else {
    println!("nothing");
}
```

## `if let`, `let else`, `while let`: continued
<!-- bite: 19a00786-966f-4488-a9cf-19904a8a17b4 -->

The early-return form and the loop form, as fragments — run whole in worked example 2:

```rust
// fragments — not a complete program. Run whole in worked example 2.
// Rust 1.65+ — the early-return form, and a genuinely good addition
let Some(v) = opt else {
    return Err("missing".into());
};
// v is in scope here, unwrapped, for the rest of the function

while let Some(top) = stack.pop() {
    println!("{top}");
}
```

`let else` deserves attention: it removes the rightward drift that `if let` chains cause. The `else` block must diverge — `return`, `break`, `continue`, or `panic!`. In the sketch above the enclosing function returns a `Result`, which is why the diverging block returns an `Err`; worked example 2 runs the same shape in an `Option`-returning function, where the block returns `None`.

## Modelling with enums — the actual payoff
<!-- bite: 533e1ac2-0059-4bbc-946f-c0eff769486d -->

The idiom to internalise is **make invalid states unrepresentable**:

```rust
// fragments — not complete programs. The bill program below runs the strong shape whole.
 // Weak: four fields, and nothing stops all four being set at once
struct Connection {
    connecting: bool,
    connected: bool,
    error: Option<String>,
    socket: Option<TcpStream>,
}

// Strong: exactly one state, with exactly the data that state has
enum Connection {
    Disconnected,
    Connecting { started: Instant },
    Connected { socket: TcpStream, since: Instant },
    Failed { error: String },
}
```

## Modelling with enums: the strong version
<!-- bite: b5e3e709-9499-4ce5-8682-9faf56a2dee9 -->

The second version cannot represent "connected and failed", and it can't hold a `socket` while disconnected. Whole classes of bug disappear at the type level, and every `match` on it is checked for completeness. The strong sketch names a `TcpStream` because a real connection holds one; constructing it needs a live connection, so it stays a fragment here, and the bill program below runs the identical shape with a station name and an `Instant` in place of the socket.

This is the state-machine pattern from [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|the retry state machine]], except the compiler enforces the transitions instead of a comment describing them. If you take one design idea from Rust into other languages, take this one.

## The bill program now models orders
<!-- bite: f8085dc9-b284-40d5-b57a-a265c7ae070d -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. The parser from [[languages/03-rust/05-lifetimes|lesson 05]] gives way to records: an `Order`, a five-shape `OrderStatus`, and a `status_line` whose match must answer for every variant:

```rust
use std::time::Instant;

struct UserId(u64);
struct OrderId(u64);

struct Order {
    id: OrderId,
    dish: String,
    quantity: u32,
    price_cents: u32,
}

enum OrderStatus {
    Pending,
    Preparing { station: String, started: Instant },
    Ready,
    Served,
    Cancelled { reason: String },
}

impl Order {
    fn new(id: OrderId, dish: String, quantity: u32, price_cents: u32) -> Self {
        Self { id, dish, quantity, price_cents }
    }

    fn total_cents(&self) -> u32 {
        self.quantity * self.price_cents
    }

    fn add_one(&mut self) {
        self.quantity += 1;
    }

    fn finish(self) -> String {
        format!("order {}: {} x {} = {}", self.id.0, self.quantity, self.dish, self.total_cents())
    }
}

fn status_line(status: &OrderStatus) -> String {
    match status {
        OrderStatus::Pending => "pending".to_string(),
        OrderStatus::Preparing { station, started } => {
            let _ = started.elapsed();
            format!("preparing at {station}")
        }
        OrderStatus::Ready => "ready".to_string(),
        OrderStatus::Served => "served".to_string(),
        OrderStatus::Cancelled { reason } => format!("cancelled: {reason}"),
    }
}

fn main() {
    let mut order = Order::new(OrderId(7), "jollof rice".to_string(), 2, 1500);
    println!("total before {}", order.total_cents());
    order.add_one();
    println!("total after {}", order.total_cents());

    let status = OrderStatus::Preparing {
        station: "grill".to_string(),
        started: Instant::now(),
    };
    println!("{}", status_line(&OrderStatus::Pending));
    println!("{}", status_line(&status));
    println!("{}", status_line(&OrderStatus::Ready));
    println!("{}", status_line(&OrderStatus::Served));
    println!("{}", status_line(&OrderStatus::Cancelled { reason: "customer left".to_string() }));

    let Order { dish, .. } = &order;
    println!("dish {dish}");

    let bigger = Order { quantity: 5, ..order };
    println!("bigger total {}", bigger.total_cents());
    println!("{}", bigger.finish());

    let uid = UserId(3);
    println!("served by user {}", uid.0);
}
```

Predict the last three lines before running: the update syntax line moves `dish` out of `order` into `bigger`, so `finish` consuming `bigger` is the last use of anything the old value held.

**Done when** the totals step $3000$ then $4500$ under the two receivers, every status line prints from its own arm, the bigger order finishes at $7500$, and you can say which line moved `order`'s fields.

## Worked example 1: the struct tour
<!-- bite: 56b83b81-bc28-4149-8508-ef92223bd7dc -->

Save as `bill-experiments/structs_tour.rs` and run it from `bill-experiments/` with `rustc structs_tour.rs && ./structs_tour`. Every fragment above runs whole here, with bodies under all four receivers:

```rust
struct User {
    name: String,
    email: String,
    active: bool,
}

struct Point(f64, f64);
struct Meters(f64);
struct Marker;
struct UserId(u64);
struct OrderId(u64);

impl User {
    fn new(name: String) -> Self {
        User { name, email: String::new(), active: true }
    }

    fn greet(&self) -> String {
        format!("hello {}", self.name)
    }

    fn rename(&mut self, n: String) {
        self.name = n;
    }

    fn consume(self) -> String {
        self.name
    }
}

fn main() {
    let u1 = User { name: "K".to_string(), email: "k@x.com".to_string(), active: true };

    let User { name, .. } = &u1;
    println!("destructured name {name}");
    println!("u1 active {}", u1.active);

    let mut u2 = User::new("Ada".to_string());
    println!("{} email empty {} active {}", u2.greet(), u2.email.is_empty(), u2.active);
    u2.rename("Ada Lovelace".to_string());
    println!("renamed: {}", u2.greet());

    let u3 = User { email: "new@x.com".to_string(), ..u1 };
    println!("updated {} {} {}", u3.name, u3.email, u3.active);
    println!("consumed {}", u3.consume());

    let p = Point(1.5, -2.5);
    let Point(x, y) = p;
    println!("point ({x}, {y})");

    let distance = Meters(42.5);
    println!("meters {}", distance.0);

    let _marker = Marker;
    let _uid = UserId(11);
    let oid = OrderId(7);
    println!("order id {}", oid.0);
}
```

## Worked example 1: the trace
<!-- bite: 53a8288c-3daa-4681-ad69-f19ff91ef548 -->

```text
destructured name K
u1 active true
hello Ada email empty true active true
renamed: hello Ada Lovelace
updated K new@x.com true
consumed K
point (1.5, -2.5)
meters 42.5
order id 7
```

Read it against the receivers. The destructure borrows `&u1`, so the very next line still reads `u1.active`. `User::new` builds with the shorthand, `greet` borrows both times, and `rename` is the one call that needs `mut` — it is also the only line between the two greetings that changes anything. The update syntax line then moves `name` and `active` out of `u1` into `u3` with a fresh email, which is why `u1` never appears again: after `..u1`, there is no `u1` left to print. `consume(self)` takes `u3` by value and hands its `name` back as the printed line. The tuple struct destructures by position, the newtype unwraps through `.0`, and the unit struct and the unused `UserId` simply exist — declared types cost nothing until used.

## Seeing the order status sum type
<!-- bite: 83b59b0d-1287-4acf-8123-b491384b9096 -->

The five shapes with their payloads pictured, against the sixteen combinations the weak struct admits:

![The order status sum type pictured as five variants Pending Preparing with station and started Ready Served and Cancelled with reason, each carrying exactly the data its state needs, beside a weak struct contrast admitting sixteen combinations including connected and failed at once that no variant can hold](images/rust-order-status.svg)

## Worked example 2: patterns in full
<!-- bite: 8a836ed3-004a-4e4d-81a6-f3e7c6d7c37c -->

Save as `bill-experiments/patterns_check.rs` and run it from `bill-experiments/` with `rustc patterns_check.rs && ./patterns_check`:

```rust
struct Point {
    x: i32,
    y: i32,
}

fn describe(n: i32) -> &'static str {
    match n {
        1 | 2 | 3 => "small",
        4..=10 => "medium",
        m if m > 100 => "huge",
        _ => "other",
    }
}

fn tray_name(name: Option<&str>) -> Option<&str> {
    let Some(n) = name else {
        return None;
    };
    Some(n)
}

fn first_char(s: &str) -> Option<char> {
    s.chars().next()?.to_lowercase().next()
}

fn main() {
    for n in [2, 7, 150, 42] {
        println!("{n} is {}", describe(n));
    }

    let code = 404;
    let status = match code {
        200 => "ok",
        404 => "not found",
        _ => "other",
    };
    println!("code {code}: {status}");

    let point = Point { x: 0, y: 9 };
    match point {
        Point { x: 0, y } => println!("on the y axis at {y}"),
        Point { x, .. } => println!("x is {x}"),
    }

    let dishes = ["jollof", "beans", "yam"];
    match dishes.as_slice() {
        [] => println!("empty menu"),
        [one] => println!("single dish {one}"),
        [first, .., last] => println!("many dishes: first {first}, last {last}"),
    }

    let qty: Option<i32> = Some(3);
    match qty {
        Some(n @ 1..=5) => println!("sensible quantity {n}"),
        _ => println!("other quantity"),
    }

    if let Some(n) = qty {
        println!("if let {n}");
    } else {
        println!("nothing");
    }

    let mut stack = vec!["jollof", "beans"];
    while let Some(top) = stack.pop() {
        println!("serving {top}");
    }

    println!("tray with name {:?}", tray_name(Some("jollof")));
    println!("tray without name {:?}", tray_name(None));
    println!("first char {}", first_char("Jollof").unwrap_or('-'));
}
```

## Worked example 2: the trace
<!-- bite: f21eb734-7cbb-4e30-8149-6dc346734928 -->

```text
2 is small
7 is medium
150 is huge
42 is other
code 404: not found
on the y axis at 9
many dishes: first jollof, last yam
sensible quantity 3
if let 3
serving beans
serving jollof
tray with name Some("jollof")
tray without name None
first char j
```

## Worked example 2: reading the trace
<!-- bite: 4a7a85a1-dc43-469c-a636-829ac58bcef4 -->

Each line names its pattern. $2$ hits the `1 | 2 | 3` arm, $7$ the inclusive range, $150$ binds `m` and passes the guard, and $42$ — past the range, under the guard's threshold — falls to the catch-all.

## Worked example 2: the trace, continued again
<!-- bite: b79210d9-cc95-4000-9050-f6b33bbfff66 -->

The code match produces its keepable value, `"not found"`, straight into `status`. The point matches its literal-$0$ arm with `y` bound to $9$. The three-dish slice matches `[first, .., last]` — the middle is swallowed by `..` — keeping the two ends. `3` satisfies `n @ 1..=5`, binding and passing at once.

## Worked example 2: the trace, continued
<!-- bite: 7fb2e316-2748-4d36-abf8-5a6b39366274 -->

Then the shorthands: `if let` prints without touching the `None` arm, `while let` drains the stack last-in first-out, `let else` hands back `Some("jollof")` on the happy path and diverges to `None` when the name is absent, and `first_char` shows `?` inside `Option` — [[languages/03-rust/07-option-and-result|lesson 07]]'s territory, already working here.

## Worked example 3: the two refusals
<!-- bite: 674b576d-a66b-4f62-bcd5-725d439b488c -->

Two complete programmes, each an **intentional failure**. First, the match that forgets a variant:

```rust
enum OrderStatus {
    Pending,
    Ready,
    Cancelled { reason: String },
}

fn status_line(status: &OrderStatus) -> String {
    match status {
        OrderStatus::Pending => "pending".to_string(),
        OrderStatus::Ready => "ready".to_string(),
    }
}

fn main() {
    println!("{}", status_line(&OrderStatus::Pending));
}
```

```text
error[E0004]: non-exhaustive patterns: `&OrderStatus::Cancelled { .. }` not covered
   |
8  |     match status {
   |           ^^^^^^ pattern `&OrderStatus::Cancelled { .. }` not covered
   |
   = note: the matched value is of type `&OrderStatus`
help: ensure that all possible cases are being handled by adding a match arm with a wildcard pattern or an explicit pattern as shown
   |
11 ~         &OrderStatus::Cancelled { .. } => todo!(),
```

## Worked example 3: the newtype refusal
<!-- bite: 0b3f1372-7fc4-4d74-8a70-18d06df3bb53 -->

Second, the newtype asked to stand in for its sibling. This complete program is also an **intentional failure**:

```rust
struct UserId(u64);
struct OrderId(u64);

fn owner(id: UserId) -> u64 {
    id.0
}

fn main() {
    println!("{}", owner(OrderId(7)));
}
```

```text
error[E0308]: mismatched types
  |
9 |     println!("{}", owner(OrderId(7)));
  |                    ----- ^^^^^^^^^^ expected `UserId`, found `OrderId`
```

Both refusals are the feature working. E0004 names the exact variant the match forgot — add a `Refunded` variant to the bill enum later and every match on it fails the same way until it answers for the new case. E0308 is the newtype's whole promise kept: two wrappers over `u64` are two types, and the compiler will not silently trade one for the other.

**Done when** both errors have been read whole, you can add the missing arm the first error asks for, and you can say what `.0` would have done to the second programme had the types matched.

## The Rust in this lesson
<!-- bite: b0c6b86c-cba9-49b4-97c0-2dd74e403bd3 -->

1. **Structs in three forms**: named fields for meaning, position-only tuple structs for pairs, a one-field newtype for a distinct type at no runtime cost, and the unit struct as a bare marker.
2. **Building values**: field shorthand where binding and field share a name, and update syntax whose `..source` moves the non-`Copy` fields out of the source.
3. **Receivers as API**: `self` consumes, `&self` reads, `&mut self` changes, and no receiver makes the associated `Type::new` form.
4. **Enums as sum types**: each variant carries its own data or none, a value is exactly one variant, and invalid combinations have no representation.
## The Rust in this lesson: continued
<!-- bite: 5bb43995-93c7-4b09-9dc3-a4087fa5f659 -->

5. **Exhaustive `match`**: every variant needs an arm, a missing one is E0004 naming the gap, and `_` traded for silence gives the guarantee back.
6. **Patterns in full**: alternatives, inclusive ranges, guards, literal destructure, slice patterns and `@` bindings, in `match`, `let`, parameters and `for` alike.
7. **`if let`, `let else`, `while let`**: the one-arm shorthands, with `let else` returning early through a block that must diverge.

## Common pitfalls and traps
<!-- bite: 8c2ff621-aaa6-4779-8390-4d4a6803e836 -->

1. **Reading update syntax as a copy.** `..u1` moves u1's `String` fields into the new value. The source is finished on that line, and the borrow checker says so — believe it rather than reaching for the field afterwards.
2. **Catching new variants in `_`.** A wildcard arm compiles against tomorrow's enum and silently absorbs the case you needed to think about. On your own enums, name every variant and let E0004 do the reminding.
3. **Booleans doing an enum's job.** Two flags and two options admit sixteen combinations where five states were meant. When fields only make sense in pairs, the pairing belongs in a variant.
## Common pitfalls and traps: continued
<!-- bite: 80df0672-9f26-4be0-8c45-5615a4de9b92 -->

4. **Expecting the newtype to convert itself.** `OrderId(7)` is not a `UserId`, and no line of ergonomic goodwill bridges them. Pass `.0` where a bare `u64` belongs and wrap again where the distinct type belongs.
5. **Matching by value when a borrow was wanted.** Destructuring `let Order { dish, .. } = order;` moves the dish out. The same pattern behind `&order` only reads. Choose the reference deliberately.
## Common pitfalls and traps: continued again
<!-- bite: 4ac330df-e9af-4e7d-a3c6-0a5b15d7e7f8 -->

6. **Writing guard conditions as patterns.** `n if n > 100` binds first and tests second; a value that fails the guard falls through to later arms, it does not become an error. Ranges belong in the pattern, further questions in the guard.
7. **Letting `let else` drift back into `if let`.** The else block must diverge. If it merely prints and falls through, the compiler refuses it — that refusal is the shape working, so return, break, continue or panic there.

## Check your understanding
<!-- bite: 016c58ad-6d19-4f0e-befe-73f40c45d5f9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="724213c0" -->
   Which type cannot represent a connection that is connected and failed at the same time, holding a socket?

   - [ ] A struct with `connected: bool`, `error: Option<String>` and `socket: Option<TcpStream>` fields
   - [x] An enum with `Connected { socket }` and `Failed { error }` as separate variants
   - [ ] A struct with four fields and a comment describing the allowed combinations

   <details><summary>Answer</summary>

   The enum. A value is exactly one variant with its payload, so no value is both connected and failed, and no disconnected value holds a socket. The structs admit the combinations and leave the rules to comments.

   </details>

2. <!-- q: gap id="3ea47727" answers="exhaustive" accept="exhaustive|complete" -->
   A `match` that covers every variant of an enum is called ___, and one that misses a variant does not compile.

   <details><summary>Answer</summary>

   Exhaustive. The compiler knows the variant list, so it requires an arm for each — that requirement is E0004 when unmet.

   </details>

3. <!-- q: exact id="53cbdf4b" answer="E0004" accept="e0004" -->
   A `match` on `OrderStatus` handles `Pending` and `Ready` but not `Cancelled`. Type the error code.

   <details><summary>Answer</summary>

   E0004, non-exhaustive patterns with the missing variant named. Adding the `Cancelled` arm is the whole repair.

   </details>

4. <!-- q: mcq id="35c927ea" -->
   `fn owner(id: UserId)` is called with `OrderId(7)`. What happens?

   - [ ] It runs, unwrapping the number because both wrap `u64`
   - [ ] It panics with a type mismatch at runtime
   - [x] It fails to compile with E0308, expected `UserId`, found `OrderId`

   <details><summary>Answer</summary>

   A compile refusal. `UserId` and `OrderId` are different types that happen to wrap the same inner type, and the newtype's promise is exactly that they do not substitute for each other.

   </details>

5. <!-- q: open id="d5830d29" -->
   In your own words: why is a `_` arm dangerous on your own enum, and what does it cost you when a variant is added later?

   <details><summary>Answer</summary>

   Model answer: the wildcard absorbs every variant you did not name, including future ones, so adding a variant compiles silently and the new case gets whatever the wildcard does instead of a deliberate arm. Naming each variant turns that addition into an E0004 at every match site, which is the compiler listing exactly the places that need a decision.

   </details>

6. <!-- q: gap id="1ec4eca3" answers="self" accept="self|value" -->
   The receiver that takes ownership, so the caller cannot use the value afterwards, is written bare as ___.

   <details><summary>Answer</summary>

   `self`, with no ampersand. `consume(self)` ends the caller's use of the value; `&self` only borrows it and `&mut self` borrows it mutably.

   </details>

## Check your understanding: worked problems
<!-- bite: 3734c71d-ec0c-4465-a724-55a72c997c80 -->

1. <!-- q: exact id="ad2126d5" answer="medium" accept="medium" -->
   ```rust
   let label = match 9 {
       1 | 2 | 3 => "small",
       4..=10 => "medium",
       _ => "other",
   };
   ```
   Type the value of `label`.

   <details><summary>Answer</summary>

   `medium`. The first arm's alternatives do not include $9$, the inclusive range $4..=10$ does, and matching stops at the first arm that fits.

   </details>

2. <!-- q: exact id="d44aef7f" answer="6000" accept="6000" -->
   An `Order` has quantity $4$ and price $1500$ cents. `total_cents` multiplies quantity by price. Type the total in cents.

   <details><summary>Answer</summary>

   $6000$ cents. $4 \times 1500 = 6000$, one multiplication, quantity first as the method writes it.

   </details>

3. <!-- q: mcq id="bf2616a1" -->
   ```rust
   let dishes = ["jollof", "yam"];
   match dishes.as_slice() {
       [] => println!("empty menu"),
       [one] => println!("single dish {one}"),
       [first, .., last] => println!("many dishes: first {first}, last {last}"),
   }
   ```
   What prints?

   - [ ] `empty menu`
   - [ ] `single dish jollof`
   - [x] `many dishes: first jollof, last yam`

   <details><summary>Answer</summary>

   The third line. Two elements fit neither the empty nor the single pattern, and `[first, .., last]` binds the ends with `..` covering everything between — here, nothing.

   </details>

4. <!-- q: exact id="40c0b936" answer="serving beans" accept="serving beans" -->
   ```rust
   let mut stack = vec!["jollof", "beans"];
   while let Some(top) = stack.pop() {
       println!("serving {top}");
   }
   ```
   Type the first printed line.

   <details><summary>Answer</summary>

   `serving beans`. `pop` takes from the end of the vector, so beans (pushed last) comes first and jollof second.

   </details>

## Practice — independent task
<!-- bite: 1e70695f-a9ad-4b29-8957-092aa4d2557f -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. In the `bill/` program, add a sixth variant `Refunded { amount_cents: u32 }` to `OrderStatus`. Run it, read E0004 whole, then add the missing arm and run again.
2. Write `bill-experiments/weak_status.rs`: a struct with `preparing: bool`, `ready: bool` and `error: Option<String>` standing in for the status enum, plus a function that prints a line per field. Run it with two flags true at once and write one sentence beside the output on what the enum forbids.
## Practice — independent task: continued
<!-- bite: 2fcad93f-fe41-4dce-8003-bc2ffeb0b439 -->

3. In a copy of `structs_tour.rs`, swap the `UserId` and `OrderId` roles in `owner`, predict the error code in a comment, then run and repair it by unwrapping with `.0`.
4. Add a `match` arm for a two-dish slice and an empty slice to `patterns_check.rs` so all four slice shapes print their own line, then run it.

**Done when** the new variant first breaks the build with E0004 and then prints through its own arm, the weak-status programme shows its nonsense combination running beside a sentence naming what the enum forbids, the swapped newtypes refuse and then repair, and all four slice shapes print.

## Your project so far
<!-- bite: 48db09ea-0f6e-45f6-8dd3-371c31db617f -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 06: Order record, five-shape OrderStatus, exhaustive status_line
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
└── patterns_check.rs           ← lesson 06 worked example 2: ranges, guards, slice patterns, at-bindings, if let, let else, while let
```

## Tradeoffs, limits and extensions
<!-- bite: 8f918957-cf53-489d-a331-272b04fc06f2 -->

An enum's size is set by its largest variant plus a tag saying which variant it currently is, so one fat variant inflates every value of the type wherever it travels — the bill `Preparing` carries a `String` and an `Instant` beside variants carrying nothing. Boxing the fat payload is the standard answer when the size itself starts to matter; [[languages/03-rust/12-smart-pointers-and-interior-mutability|lesson 12]] takes that up. The ergonomics trade runs the other way: booleans are quicker to write a first draft with, and the enum asks for the variants to be named before any code works. What the enum buys for that naming is E0004 as a refactoring tool — add a state and the compiler hands back the list of places that must now answer for it, which no comment or convention can promise. The state-machine shape itself grows up into typestate encodings later in the subject; for now, one enum per stage set is the whole discipline.

## Before moving on
<!-- bite: 68409ea5-0414-473b-9125-a648d97f70bf -->

The bill counter now speaks in records and stages: an order is a record with named fields, its stage is one of five shapes each holding only its own facts, and the code that reads a stage answers for every shape or does not compile. Two shapes in that enum family come up hourly in real code, and both are already sitting in the standard library waiting: the maybe-present value and the maybe-failed action, whose handling rules are stricter and more useful than anything `match` alone gives.

**Next:** [[languages/03-rust/07-option-and-result|07 — Option and Result]]. No null, no exceptions — absence and failure as two more sum types, with the `?` operator to carry errors up the bill flow.

## Related
<!-- bite: f4a72422-c06c-4c8d-bdf6-9cad4e82bb29 -->
- [[languages/03-rust/07-option-and-result|Option and Result]] — the two enums you'll use hourly
- [[languages/03-rust/09-traits|Traits]] — behaviour on these types
- [[languages/03-rust/10-generics-and-trait-bounds|Generics]] — `Option<T>` is generic
- [[concepts/02-design-patterns/index|Design Patterns]] — many of which are language features here
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 6e297e7e-6496-441b-927d-8425cf6be177 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 06 `bill/` program built by cargo printed the stepped totals, all five status lines, the destructured dish, the moved-and-finished bigger order and the served-by line; `structs_tour.rs` printed the borrowed destructure, both greetings across the rename, the updated and consumed user, the tuple point, the metres and the order id; `patterns_check.rs` printed the four number labels, the not-found status, the axis point, the slice ends, the at-bound quantity, the if-let line, both stack servings, both tray names and the lowercased first char. The intentional failures failed as quoted: E0004 for the match missing `Cancelled`, with the compiler's own suggested arm, and E0308 for the `OrderId` passed where a `UserId` belongs. Three corrections against the original text: the strong `Connection` enum naming a `TcpStream` is a labelled fragment, since constructing it needs a live connection, and the runnable state machine is the bill `OrderStatus` with an `Instant` and a station name in its place; the destructure in worked example 1 borrows `&u1` so the following read of `u1.active` compiles, where the original sketch moved the fields out; and the update-syntax line in the bill program runs only after the borrowed dish print, because `..order` moves the order's `String` fields.
- **Level:** Beginner → Intermediate. **Covers:** Rust's enums are not the enums you know, and `match` is why they're the best feature in the language. `[reference]` material, run-verified as above; the `bill/` program remains the learner project built inside these lessons, not production experience.
