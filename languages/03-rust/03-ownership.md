---
id: 81e6cd62-0475-49dc-bf10-b686dde31194
---

# Ownership

**Ownership is Rust's rule that every value has exactly one owner at a time, and the value is dropped when that owner goes out of scope.**

## Before you start
<!-- bite: bcc68fd1-65fd-44df-b174-5b8ddde892c7 -->

You need the `bill/` program from [[languages/03-rust/02-language-fundamentals|02 — Language Fundamentals]]: a shadowed parse, a counted order, an owned `String` grown with `push_str` and a borrowed first-word slice. You should be able to say what a `String` header holds on the stack, and what `for item in collection` does to the collection. This lesson is the hard part's first lesson: read it slowly, predict every outcome before running, and expect the deliberate failures to teach as much as the programs that run.

After this lesson you will be able to:

1. State the three ownership rules and apply them to any binding, function call or loop you meet.
2. Trace a move through bindings, function arguments, returns and collection iteration, and say which names stay usable afterwards.
3. Distinguish `Copy` types from moving types, clone explicitly when a second owner is really wanted, and take single elements out of a collection without leaving a hole.
4. Predict `Drop` order at scope exit, make one early with `std::mem::drop`, and name the bug classes ownership removes at compile time.

## What ownership is
<!-- bite: 9cac8325-dfab-45ee-a332-4977f9be1f9c -->

[[languages/03-rust/02-language-fundamentals|Lesson 02]] left one loop standing unexplained: `for item in collection` moves the collection, and afterwards it is gone. But gone how, and why would a language refuse so ordinary a thing as using a variable twice? The missing mechanism is the rule for who a value belongs to while a program runs. Every heap value in Rust has exactly one owning name at any moment, handing the value to another name or function transfers that ownership and retires the giver, and when the owning name leaves its scope the value is cleaned up on the spot. That single discipline is how Rust frees memory safely with no garbage collector, and this lesson works it until it feels ordinary.

## Think of it like this
<!-- bite: 6a03d5f6-3f6a-461a-972c-d6d11b1447b0 -->

Think of a library book with one borrower's name on its card. Only one person holds the book at a time, so only one person can be reading, annotating or returning it. When you hand the book to a friend, your name comes off the card and theirs goes on: you cannot keep reading over their shoulder on the strength of having held it last. When the borrower is done, the book goes straight back on the shelf, at a moment everyone can see.

**Where the analogy stops working.** A borrower can photocopy the book, at visible cost in time and paper, and then two people hold two copies. Rust's copy of that move is `clone`, spelled out in the code so its cost is greppable, and the compiler enforces the card instantly: the moment ownership moves, the old name is unusable, with no grace period for finishing a sentence.

## Where we stopped
<!-- bite: da1d0a36-4241-42b4-8488-712d555a01be -->

`bill/src/main.rs` holds the [[languages/03-rust/02-language-fundamentals|lesson 02]] program: portions counted, total multiplied, dish text grown and sliced for its first word. `bill-experiments/` holds that lesson's three standalone programs. This lesson rewrites `main.rs` so the bill counter itself passes orders by value — taking, returning, cloning, iterating and dropping them — and adds two experiments of its own on moves and drops, plus a catalogue of complete programs that fail on purpose.

## Terms used in this lesson
<!-- bite: 2aad2c86-a22e-40e3-a68e-1acfbd13d2bc -->

1. **Owner**: The binding that currently holds a value and is responsible for it. A heap value has exactly one owner at a time, and the compiler tracks which name that is.
2. **Scope**: The region of code where a binding lives, from its declaration to the closing brace of its block. Leaving the scope ends the binding.
3. **Drop**: The automatic cleanup of a value when its owner goes out of scope. For a `String` that means freeing the heap buffer; for a connection it can mean closing the socket.
4. **Move**: Transferring ownership from one binding to another, invalidating the source. The value does not travel — for a `String` the three header words are copied and the old name is retired so the buffer can never be freed twice.
## Terms used in this lesson: continued
<!-- bite: fe48d962-59b0-4e8d-8930-f6a202c2b6db -->

5. **Copy**: The bitwise copying of a value whose type implements the `Copy` trait, used for plain stack data such as integers. A copied value leaves both bindings valid, because there is no heap buffer to free.
6. **Clone**: An explicit deep copy made by calling `.clone()`. Both bindings stay valid afterwards, each owning its own heap data, and the expense is visible in the source.
7. **Partial move**: Moving one field out of a struct while the remaining fields stay usable. The compiler tracks moves per field, so the struct as a whole becomes unusable but untouched `Copy` fields do not.
8. **RAII**: Resource acquisition is initialisation. A value acquires its resource when created and releases it in `drop` at scope exit, which is how files, sockets, locks and connections clean themselves up deterministically.

## The three rules
<!-- bite: a63599ed-40ba-4c5d-8c25-c9874a27be6e -->

> 1. Every value has exactly one **owner**.
> 2. There can only be one owner at a time.
> 3. When the owner goes out of scope, the value is **dropped** (freed).

That is the whole memory-management strategy. No garbage collector, no `free()`, no reference counting by default: the compiler inserts the deallocation because it knows statically where each owner dies.

```rust
// fragment — not a complete program
{
    let s = String::from("hello");   // s owns the heap allocation
    // ...
}                                     // s goes out of scope → memory freed here
```

This is C++'s RAII, promoted from a convention you follow to a rule the compiler enforces. Everything else in this lesson is those three rules meeting concrete code.

**Done when** you can recite the three rules from memory and point at the exact brace where a given binding's value is dropped.

## Move semantics
<!-- bite: 046fe377-0c68-4393-8f70-a0497c124860 -->

```rust
// fragment — not a complete program. The use of s1 fails: worked example 3 runs it whole.
let s1 = String::from("hello");
let s2 = s1;                  // s1 is MOVED into s2
println!("{}", s1);           // ERROR E0382: borrow of moved value: `s1`
```

Coming from any other language this looks broken. It is not: it is the second rule doing its job. A `String` is three words on the stack, **pointer, length, capacity**, pointing at heap data. Assigning copies those three words. If both `s1` and `s2` stayed valid, both would point at the same heap buffer, and when both went out of scope both would free it: a **double free**.

Rust's options were to copy the heap data (expensive, and silent), to reference-count it (a runtime cost you did not ask for), or to invalidate the source. It invalidates the source. The move is free, just three words copied, and the old binding is statically unusable from that line on.

## Move semantics: clone is the honest copy
<!-- bite: 5efc3cac-0737-4134-91f7-e4c0c55dd7a8 -->

To actually duplicate the data, say so:

```rust
// fragment — not a complete program
let s2 = s1.clone();     // deep copy; both valid, and the cost is VISIBLE
```

`.clone()` being explicit is a design choice: expensive operations should be greppable. A reader scanning the bill program can find every place where heap text is duplicated at a glance, which is impossible when assignment might secretly copy megabytes.

**Done when**, shown any assignment between two `String` bindings, you can say whether it was a move or a clone, and which names remain usable immediately afterwards.

## `Copy` types
<!-- bite: 4f794fd6-02f1-4a4f-82ed-cebbda44a9f4 -->

Some types do not move, they copy:

```rust
// fragment — not a complete program
let x = 5;
let y = x;
println!("{}", x);    // fine — i32 is Copy
```

A type is `Copy` if it is entirely stack data with no heap allocation and no destructor: all integers, floats, `bool`, `char`, shared references `&T`, and tuples and arrays of `Copy` types. `String`, `Vec<T>`, `Box<T>` and anything owning a resource are **not** `Copy`; that is precisely the point, since copying their headers would duplicate the pointer to one heap buffer with two owners waiting to free it.

The mental shortcut: **if dropping it needs to do work, it moves. If it is just bytes, it copies.**

## Functions move too
<!-- bite: 0c498faf-29a1-481b-b7dd-e895042be7b7 -->

Passing a value to a function is an assignment, so ownership moves with it:

```rust
// fragment — not a complete program
fn takes_ownership(s: String) { }       // s is dropped at the end of this fn

let s = String::from("hi");
takes_ownership(s);
println!("{}", s);      // ERROR — s was moved into the function
```

Returning a value moves it back out to the caller, complete in worked example 2:

```rust
// fragment — not a complete program
fn gives_ownership() -> String { String::from("hi") }   // moves out to the caller

fn takes_and_gives_back(s: String) -> String { s }      // takes, then returns it
```

## Functions move too: take and give back
<!-- bite: 73b0b860-859b-47cb-9502-9a2d2f91f261 -->

That last pattern — take ownership, hand it back so the caller can keep using it — is what people write before they learn borrowing, and it is miserable:

```rust
// fragment — not a complete program
let s1 = String::from("hi");
let (s2, len) = calculate_length(s1);      // the ugly version

fn calculate_length(s: String) -> (String, usize) {
    let length = s.len();
    (s, length)
}
```

Worked example 2 runs this ugly version whole so you can see it work, smell it, and recognise it. → [[languages/03-rust/04-borrowing-and-references|Borrowing and References]] is the fix, next lesson.

**Done when** you can trace a `String` through takes, gives and take-and-give-back calls and name its owner after every line.

## Partial moves
<!-- bite: 78087195-4cc8-4066-bc5c-3b3d5df4e83c -->

Moving a field out of a struct moves *that field*, leaving the rest usable:

```rust
// fragment — not a complete program. The whole-struct use fails: worked example 3 runs it whole.
#[derive(Debug)]
struct Person { name: String, age: u32 }

let p = Person { name: "K".into(), age: 30 };
let name = p.name;         // p.name moved out
println!("{}", p.age);     // fine — age is Copy and wasn't moved
println!("{:?}", p);       // ERROR E0382 — p as a whole is partially moved
```

Confusing the first time: the compiler tracks moves per field, not per variable. The `Copy` field survives because copying it out of the struct is not a move at all; the `String` field is gone because moving it out would otherwise leave the struct holding a pointer it no longer owns. Worked example 2 prints the surviving half so the split is observed.

## `Drop`
<!-- bite: 2fd8ec29-97f0-407c-b73c-a71589a3a353 -->

Any type can define what cleanup means by implementing `Drop`:

```rust
// fragment — not a complete program
impl Drop for Connection {
    fn drop(&mut self) {
        println!("closing connection");
    }
}
```

`drop` runs automatically when the owner goes out of scope, in **reverse declaration order**. This is deterministic: unlike a finaliser in a GC'd language, you know exactly when it runs, which worked example 1 prints with tickets.

That determinism is what makes RAII work for more than memory: file handles, sockets, mutex guards and database connections all release at a known point. There is no `try-with-resources` because there is no need for one, and no `defer` because scope exit already does it. You cannot call `.drop()` manually on a value; use `std::mem::drop(value)`, which simply takes ownership of the value and lets it fall out of scope at the end of that call — also run in worked example 1.

## Ownership and collections
<!-- bite: f1e53299-ec48-4163-919d-5145284e1003 -->

```rust
// fragment — not a complete program
let v = vec![String::from("a"), String::from("b")];

for s in v {          // MOVES v — each String is moved out
    println!("{}", s);
}
println!("{:?}", v);  // ERROR E0382: v was moved

for s in &v { }       // borrows — v still usable afterwards
for s in &mut v { }   // mutable borrow
```

`for x in collection` versus `for x in &collection` is a distinction that does not exist in most languages, and it is the most common early stumble. The first consumes the collection element by element; the second walks over borrowed elements and leaves the collection standing.

## Ownership and collections: taking one out
<!-- bite: fe4a90dd-d2b7-4e8f-94a3-50747331e7a3 -->

Indexing out of a `Vec` cannot move either, because that would leave a hole where an element used to be:

```rust
// fragment — not a complete program. The first line fails: worked example 3 runs it whole.
let s = v[0];              // ERROR E0507: cannot move out of index
let s = &v[0];             // borrow
let s = v[0].clone();      // copy
let s = v.remove(0);       // take it out, shifting the rest
let s = std::mem::take(&mut v[0]);   // swap in the default value
```

Four honest ways past the refusal, each saying what it costs: borrow it, clone it, remove it and shift, or `take` it and leave the type's default behind. Worked example 2 runs `remove` and `take` on real items.

**Done when** you can choose between those four for a `Vec<String>` and say what the vector holds afterwards in each case.

## Why this is worth the trouble
<!-- bite: b4bbf671-d0d9-4bef-8ef9-978fe9928fa0 -->

Ownership eliminates, **at compile time**:

- **Use-after-free** — you cannot use a moved value
- **Double free** — one owner, one drop
- **Dangling pointers** — a reference cannot outlive its owner, as [[languages/03-rust/05-lifetimes|Lifetimes]] will formalise
- **Data races** — mutable aliasing is forbidden, the subject of [[languages/03-rust/13-concurrency|Concurrency]] much later

That last one deserves emphasis: **a garbage collector does not prevent data races.** Java and Go are memory-safe but will happily let two threads write the same field. Rust's ownership rules were designed for memory management and turned out to solve concurrency for free, which is the language's most genuinely surprising result.

The cost is that you now think about ownership explicitly. In exchange, you think about it once, at compile time, rather than at 3am.

## The bill program now takes orders by value
<!-- bite: 5e5e7283-f74f-4f6b-9e6a-55880ccf04d4 -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. Every ownership device from the bites above appears in ordinary bill work: an order taken and returned, a clone made on purpose, items borrowed then one removed, and a ticket whose drop is audible:

```rust
struct Ticket {
    dish: String,
}

impl Drop for Ticket {
    fn drop(&mut self) {
        println!("ticket dropped: {}", self.dish);
    }
}

fn take_order(order: String) -> String {
    println!("kitchen took: {order}");
    order
}

fn main() {
    let order = String::from("jollof rice");
    let held = take_order(order);
    println!("back with counter: {held}");

    let copy_order = held.clone();
    println!("two valid copies: {held} / {copy_order}");

    let mut items = vec![
        String::from("jollof"),
        String::from("rice"),
        String::from("beans"),
    ];
    for item in &items {
        println!("item {item}");
    }
    items.push(String::from("garri"));
    println!("items now {} long", items.len());

    let first = items.remove(0);
    println!("served first: {first}, left {} items", items.len());

    let ticket = Ticket {
        dish: String::from("jollof"),
    };
    println!("ticket for {}", ticket.dish);
}
```

**Done when** the ticket line prints last, dropped exactly as `main` ends, and you can say which line moved `order`, which line cloned, and why `items` survived its loop while a by-value loop would have consumed it.

## Worked example 1: moves, Copy and audible drops
<!-- bite: 8a37bf63-f96b-4d95-ac53-ddc1d6a348bf -->

Save as `bill-experiments/move_copy_drop.rs` and run it from `bill-experiments/`:

```rust
struct Ticket {
    dish: String,
}

impl Drop for Ticket {
    fn drop(&mut self) {
        println!("dropping ticket for {}", self.dish);
    }
}

fn main() {
    let s1 = String::from("hello");
    let s2 = s1.clone();
    println!("clone: {s1} / {s2}");

    let mut s3_owned = String::from("hello");
    let s4 = std::mem::take(&mut s3_owned);
    println!("moved out by take: {s4}, left behind: '{s3_owned}'");

    // Copy types: both bindings stay valid.
    let x = 5;
    let y = x;
    println!("copy: x {x}, y {y}");

    // Drop runs in reverse declaration order at scope exit.
    println!("-- scope starts --");
    {
        let first = Ticket {
            dish: String::from("jollof"),
        };
        let second = Ticket {
            dish: String::from("rice"),
        };
        println!("tickets for {} and {}", first.dish, second.dish);
    }
    println!("-- scope ended --");

    // Explicit early drop.
    let ticket = Ticket {
        dish: String::from("beans"),
    };
    std::mem::drop(ticket);
    println!("after explicit drop");
}
```

## Worked example 1: the trace
<!-- bite: 068b4c6f-83c7-43ac-8a29-2028f6735001 -->

```text
clone: hello / hello
moved out by take: hello, left behind: ''
copy: x 5, y 5
-- scope starts --
tickets for jollof and rice
dropping ticket for rice
dropping ticket for jollof
-- scope ended --
dropping ticket for beans
after explicit drop
```

Row by row: the clone leaves both names printing `hello`, each over its own buffer; `std::mem::take` moves the text out and leaves the empty default `String` behind, printed as the empty pair of quotes; `x` and `y` both print $5$ because `i32` copies. Inside the marked scope the tickets drop rice first and jollof second — reverse declaration order, at the closing brace, before `-- scope ended --` prints. The explicit `std::mem::drop(ticket)` drops beans at that line, before `after explicit drop`, proving the early-drop spelling works exactly when you say so.

## Seeing the move
<!-- bite: 1ff7d052-da70-4b34-a570-0bb4dd52e5c6 -->

The move from the Move semantics bite, pictured: three header words copied from `s1` to `s2`, the source invalidated so the heap buffer has exactly one owner left to free it, and the clone beside it allocating its own buffer instead.

![The ownership move pictured as s1 owning a heap String with pointer length 5 and capacity 5 hello, the assignment moving the three header words to s2 and invalidating s1 so exactly one owner remains, while clone allocates a second heap buffer and both bindings stay valid](images/rust-ownership-move.svg)

## Worked example 2: functions, partial moves and collections
<!-- bite: cb991d97-f967-4a0e-b742-a66cd1489158 -->

Save as `bill-experiments/functions_partial.rs` and run it from `bill-experiments/`:

```rust
#[derive(Debug)]
struct Person {
    name: String,
    age: u32,
}

fn takes_ownership(s: String) {
    println!("took ownership of {s}, dropping it here");
}

fn gives_ownership() -> String {
    String::from("hi")
}

fn takes_and_gives_back(s: String) -> String {
    s
}

fn calculate_length(s: String) -> (String, usize) {
    let length = s.len();
    (s, length)
}

fn main() {
    let owned = String::from("hi");
    takes_ownership(owned);

    let given = gives_ownership();
    let returned = takes_and_gives_back(given);
    println!("returned {returned}");

    let s1 = String::from("hi");
    let (s2, len) = calculate_length(s1);
    println!("{s2} is {len} long");

    // Partial move: one field moves, a Copy field stays usable.
    let p = Person {
        name: String::from("K"),
        age: 30,
    };
    let name = p.name;
    println!("moved name {name}, age still {}", p.age);

    // Collections: iterate by borrow, then move one out with remove.
    let mut v = vec![String::from("a"), String::from("b")];
    for s in &v {
        println!("borrowed {s}");
    }
    let taken = v.remove(0);
    println!("removed {taken}, v is {v:?}");
    let swapped = std::mem::take(&mut v[0]);
    println!("took {swapped}, v left {v:?}");
}
```

## Worked example 2: the trace
<!-- bite: 93154360-3f9e-4bcb-98c9-f6c5b1254210 -->

```text
took ownership of hi, dropping it here
returned hi
hi is 2 long
moved name K, age still 30
borrowed a
borrowed b
removed a, v is ["b"]
took b, v left [""]
```

Ownership traced line by line: `owned` moved into `takes_ownership` and dropped inside it, which is why no later line mentions it; `given` moved into `takes_and_gives_back` and moved back out as `returned`; the ugly `calculate_length` smuggles `s1` out inside a tuple beside its length $2$, the last time you should have to write that shape. The partial move took `p.name` and left `p.age` printable at $30$. The borrowed loop printed both items and left `v` standing for `remove(0)` to serve `a` from, shifting `b` down; finally `std::mem::take` swapped `b` out and left the empty default `String` in its slot, printed as `[""]`.

## Worked example 3: four ownership refusals, on purpose
<!-- bite: 34f3b29e-bfa3-4520-9e70-88dc524699ed -->

Four complete programs, each an **intentional failure** with its real trimmed error. First, using a moved value:

```rust
fn main() {
    let s1 = String::from("hello");
    let s2 = s1;
    println!("{s2}");
    println!("{s1}");
}
```

```text
error[E0382]: borrow of moved value: `s1`
  |
2 |     let s1 = String::from("hello");
  |         -- move occurs because `s1` has type `String`, which does not implement the `Copy` trait
3 |     let s2 = s1;
  |              -- value moved here
5 |     println!("{s1}");
  |                ^^ value borrowed here after move
```

## Worked example 3: ownership refusals, continued
<!-- bite: d8f15627-f780-4525-ba4b-07359f79908a -->

Next, using a partially moved struct as a whole. This complete program is also an **intentional failure**. The `#[derive(Debug)]` keeps the print failing for exactly one reason:

```rust
#[derive(Debug)]
struct Person {
    name: String,
    age: u32,
}

fn main() {
    let p = Person {
        name: String::from("K"),
        age: 30,
    };
    let name = p.name;
    println!("{name} {}", p.age);
    println!("{p:?}");
}
```

```text
error[E0382]: borrow of partially moved value: `p`
  |
12 |     let name = p.name;
  |                ------ value partially moved here
13 |     println!("{name} {}", p.age);
14 |     println!("{p:?}");
  |                ^ value borrowed here after partial move
```

## Worked example 3: ownership refusals, continued again
<!-- bite: 0dbc290f-5f5a-4652-89f2-6dae055a4ef9 -->

Next, moving an element straight out of a vector index, which would leave a hole. This complete program is an **intentional failure**:

```rust
fn main() {
    let v = vec![String::from("a"), String::from("b")];
    let s = v[0];
    println!("{s}");
}
```

```text
error[E0507]: cannot move out of index of `Vec<String>`
  |
3 |     let s = v[0];
  |             ^^^^ move occurs because value has type `String`, which does not implement the `Copy` trait
help: consider cloning the value if the performance cost is acceptable
  |
3 |     let s = v[0].clone();
```

## Worked example 3: ownership refusals, continued once more
<!-- bite: 5f635d9d-b290-4066-834b-4709b1d42861 -->

Last in this catalogue, moving a value out from under a live borrow — the bridge to next lesson. This complete program is also an **intentional failure**:

```rust
fn main() {
    let s = String::from("hello");
    let r = &s;
    let moved = s;
    println!("{r} {moved}");
}
```

```text
error[E0505]: cannot move out of `s` because it is borrowed
  |
2 |     let s = String::from("hello");
  |         - binding `s` declared here
3 |     let r = &s;
  |             -- borrow of `s` occurs here
4 |     let moved = s;
  |                 ^ move out of `s` occurs here
5 |     println!("{r} {moved}");
  |                - borrow later used here
```

## The Rust in this lesson
<!-- bite: 4b1cfc81-7c58-4fb7-a9be-2fcdd3de67a1 -->

1. **The three rules**: Exactly one owner, one at a time, dropped at scope exit — the compiler's whole memory strategy, RAII enforced rather than conventional.
2. **Move semantics**: Assignment and passing copy the header words and invalidate the source, so one buffer can never be freed twice; the move itself is free.
3. **`clone`**: The explicit deep copy, both bindings valid afterwards, expense greppable in the source.
4. **`Copy` types**: Plain stack data — integers, floats, `bool`, `char`, shared references, tuples and arrays of them — copies instead of moving; anything that owns a resource moves.
## The Rust in this lesson: continued
<!-- bite: 730b0bad-212e-4d75-af9f-3dcbaca40e27 -->

5. **Functions move too**: Arguments take ownership, returns give it back, and take-and-give-back with a tuple smuggled out is the shape borrowing exists to replace.
6. **Partial moves**: One field moves, `Copy` fields stay usable, the struct as a whole does not; the compiler tracks moves per field.
7. **`Drop`**: Automatic cleanup in reverse declaration order at scope exit, deterministic for files, sockets, locks and connections; `std::mem::drop` for the early, explicit case.
8. **Collections**: `for x in v` consumes, `for x in &v` borrows; elements leave by borrow, clone, `remove`, or `mem::take`, never by moving out of an index.

## Common pitfalls and traps
<!-- bite: 2fce313d-4b65-4b96-b38c-6ff5aa4503bd -->

1. **Using a binding after handing it over.** Assignment, passing and by-value iteration all retire the source name. If a later line needs the value, clone it, return it, or borrow it — next lesson's topic.
2. **Expecting assignment to copy a `String` cheaply.** It moves. The cheap-looking copy either invalidates your source or, spelled `clone`, allocates a second heap buffer you now own.
3. **Writing take-and-give-back to "fix" a moved value.** Returning the argument works and stays miserable. Shorten the need: borrow the value for the duration of the call instead.
4. **Assuming a partially moved struct is half-usable as a struct.** Untouched `Copy` fields remain readable; the whole value, including its `Debug` print, is refused.
## Common pitfalls and traps: continued
<!-- bite: 127fdf9a-b633-4fd5-a93b-0d102af31ad0 -->

5. **Moving out of `v[0]`.** Indexing cannot move without leaving a hole, so it is E0507 every time. Borrow, clone, `remove`, or `take` — pick by what the vector should hold afterwards.
6. **Consuming a collection in a loop you meant to peek at.** `for s in v` takes each element and the vector with it. The borrowed form `for s in &v` leaves `v` standing.
7. **Calling `.drop()` by hand.** Manual drops are `std::mem::drop(value)`, which takes ownership and ends the scope; the method spelling is not the door the language offers.
8. **Fearing the drop of a borrowed thing.** At scope exit only the owner's cleanup runs. A function holding `&s` drops the reference, never the text, which is why [[languages/03-rust/04-borrowing-and-references|lesson 04]]'s calculate-length leaves its caller intact.
## Common pitfalls and traps: continued again
<!-- bite: fa5ba54e-a0da-4498-aaf0-d6b1ecf47ee2 -->

9. **Predicting drop order forwards.** Values drop in reverse declaration order at a scope exit, and a moved value drops wherever its new owner dies. Print the names in your head backwards before you rely on any of it.

## Check your understanding
<!-- bite: 98f98202-acd7-451f-9d49-56fbc909d736 -->

Try each one before you open the answer.

1. <!-- q: mcq id="79d08c58" -->
   Which sequence states the three ownership rules in order?

   - [ ] One owner, many owners over time by copying, dropped by the garbage collector
   - [x] Exactly one owner, one at a time, dropped when the owner goes out of scope
   - [ ] Exactly one owner, one at a time, dropped when the program ends

   <details><summary>Answer</summary>

   Exactly one owner at a time, dropped at scope exit. Ownership moves between names; it never duplicates for a heap value, and the drop happens at the closing brace of the owner's scope, not at program end.

   </details>

2. <!-- q: gap id="5d0d9b96" answers="move" accept="moved|a move" -->
   `let s2 = s1;` for two `String` bindings transfers ownership and retires `s1`. This transfer is called a ___.

   <details><summary>Answer</summary>

   A move. The three header words are copied and the source binding is invalidated, so the heap buffer keeps exactly one owner who will free it.

   </details>

3. <!-- q: exact id="ed48bd4a" answer="rice jollof" accept="rice, jollof|rice then jollof" -->
   A scope declares a ticket for jollof first and a ticket for rice second, then ends with no use after. Type the drop order, first dropped first.

   <details><summary>Answer</summary>

   Rice, then jollof. Drops run in reverse declaration order at scope exit, which is why the worked example printed the rice ticket first.

   </details>

4. <!-- q: mcq id="809c22df" -->
   Which of these types moves rather than copies on assignment?

   - [ ] `i32`
   - [ ] `bool`
   - [x] `String`
   - [ ] A tuple of two `i32`s

   <details><summary>Answer</summary>

   `String` moves, because dropping it frees a heap buffer. The integers, `bool` and a tuple of `Copy` fields are plain stack bytes, so they copy and both bindings stay valid.

   </details>

5. <!-- q: open id="ceff3ab6" -->
   Why does Rust invalidate the source binding on a move, instead of copying the heap data quietly? Answer in terms of cost and of safety.

   <details><summary>Answer</summary>

   Model answer: quietly copying the heap data could duplicate an arbitrarily large buffer at a site that reads as a three-word assignment, hiding a real cost. Invalidating the source is free — three header words copied — and keeps exactly one owner, so the buffer is freed exactly once instead of twice.

   </details>

6. <!-- q: exact id="77cad985" answer="age" accept="p.age|age field" -->
   After `let name = p.name;` where `p` holds a `String` name and a `u32` age, which field of `p` may still be read directly? Type its field name.

   <details><summary>Answer</summary>

   `age`. It is `Copy` and was never moved, so it stays readable; the `String` field moved out, and the struct as a whole is partially moved and refused.

   </details>

## Check your understanding: worked problems
<!-- bite: 1ec4a69f-f225-4118-bbe7-18a548f0bca1 -->

1. <!-- q: exact id="20517b9e" answer="30" -->
   `p` holds `name` as a `String` and `age` as $30$, a `u32`. After `let name = p.name;`, type the value of `p.age`.

   <details><summary>Answer</summary>

   $30$. The partial move took only the `String` field; the `Copy` age field is read straight out of the remainder, exactly as the worked example printed.

   </details>

2. <!-- q: exact id="34a2c119" answer="E0507" accept="e0507" -->
   `let s = v[0];` where `v` is a `Vec<String>`. Type the error code the compiler emits.

   <details><summary>Answer</summary>

   E0507, cannot move out of index. Indexing would leave a hole in the vector, so the honest exits are borrow, clone, `remove` or `mem::take`.

   </details>

3. <!-- q: mcq id="5af6f004" -->
   In one scope, tickets are declared for beans, then garri, then semo, and the scope ends. In what order do their drops print?

   - [ ] Beans, garri, semo — declaration order
   - [x] Semo, garri, beans — reverse declaration order
   - [ ] Garri, semo, beans — last declared second

   <details><summary>Answer</summary>

   Semo first, then garri, then beans. Scope-exit drops unwind newest-first, the same LIFO discipline the borrows of the next lesson rely on.

   </details>

4. <!-- q: open id="8bc1b529" -->
   A function `fn weigh(s: String) -> usize` returns `s.len()`, and the caller then prints `s`. The caller is refused. Explain why, and name the two honest respellings that keep the caller's text alive.

   <details><summary>Answer</summary>

   Model answer: passing `s` moved it into the function, and it was dropped at that function's exit, so the caller's name is a moved value. Borrow instead — `fn weigh(s: &str) -> usize` called as `weigh(&s)` — or clone for the call, `weigh` taking and dropping its own copy, at a visible allocation cost.

   </details>

## Practice — independent task
<!-- bite: d31f79a0-e5f5-4c4d-bbd5-6d0668454dc5 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Write `bill-experiments/predict_drops.rs`: declare three tickets in one scope, predict their drop order in a comment, print it, then move the middle ticket into a small inner scope and predict again before running.
2. In the `bill/` program, change `take_order` so the counter keeps its order without a return — it may not; instead, add a second function that takes the order by value, prints it, and drops it, and predict in a comment which later line breaks if you try to use the order after that call.
## Practice — independent task: continued
<!-- bite: de1e752f-0ef8-48ff-8e8f-996f807d787f -->

3. Take the first item out of the bill items three different ways across three runs of a scratch program — borrow, clone, then `remove` — printing the vector after each, and `mem::take` once to see the default left behind.
4. Say, in one sentence beside the code, which of `String`, `u32`, `Vec<u32>` and `(String, u32)` move on assignment and which copy, and why the tuple's answer follows from its fields.

**Done when** both drop predictions match the printed order, the broken use after the by-value call has been seen failing, all four element exits have been run with the vector's contents printed after each, and the move-versus-copy sentence is written in your own words.

## Your project so far
<!-- bite: 58efd3b7-67fc-47a6-8ddd-991d7c2a33a3 -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 03: orders taken and returned, an honest clone, a removed item, an audible ticket drop
bill-experiments/
├── bindings_types.rs           ← lesson 02 worked example 1: shadowing, overflow four ways, conversions, compound types
├── expressions.rs              ← lesson 02 worked example 2: if, match, block and loop as values, ranges, labelled break
├── strings_check.rs            ← lesson 02 worked example 3: owned String, borrowed slice, greet, UTF-8 counts
├── move_copy_drop.rs           ← lesson 03 worked example 1: clone, mem::take, Copy, reverse-order drops, explicit drop
└── functions_partial.rs        ← lesson 03 worked example 2: takes, gives, take-and-give-back, partial move, remove and take
```

## Tradeoffs, limits and extensions
<!-- bite: d6ae5b5a-e95a-4245-b4b6-8d3314909c47 -->

Ownership's bargain is thinking about who owns each value, once and explicitly, in exchange for never thinking about double frees, use-after-free or dangling storage again. The visible costs in this lesson are the honest ones: clones that allocate where other languages copy silently, take-and-give-back contortions before borrowing exists, and collections that refuse to hand out their innards by index. Every one of those costs is a bug class deleted at compile time, and the four refusal programmes above are the receipts — E0382 twice for moved and partially moved values, E0507 for the hole an index move would leave, and E0505 for moving out from under a borrow, which is the exact seam the next lesson opens.

## Before moving on
<!-- bite: e6de0ff3-be87-4c59-88c0-d5925c15328d -->

You can now trace a value's single owner through bindings, calls, returns, loops and drops, clone it on purpose, and predict the moment and order of its cleanup. One misery was run whole on purpose: the take-and-give-back function that measures a string and hands it home again. Borrowing removes that contortion by lending the value without moving it — the fix for everything this lesson made tedious.

**Next:** [[languages/03-rust/04-borrowing-and-references|04 — Borrowing and References]]. The one borrow rule, non-lexical lifetimes, slices, and the four patterns that get you unstuck, on the same `bill/` program.

## Related
<!-- bite: 44083bbf-b59a-46e6-a1aa-cbc442df3406 -->
- [[languages/03-rust/04-borrowing-and-references|Borrowing and References]] — using a value without taking it
- [[languages/03-rust/12-smart-pointers-and-interior-mutability|Smart Pointers]] — for when one owner isn't enough
- [[languages/03-rust/13-concurrency|Concurrency]] — where ownership pays off unexpectedly
- [[languages/02-go/13-performance-and-runtime|Go: the GC]] — the alternative deal
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 59fcd672-b04c-4c65-9850-8a0dee8e394a -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 03 `bill/` program built by cargo printed the taken-and-returned order, both clones, the borrowed items, the removed first item and the ticket dropping last; `move_copy_drop.rs` printed the clone leaving both names valid, `mem::take` leaving the empty default, and the scope dropping rice before jollof; `functions_partial.rs` printed the taken, returned and tuple-smuggled strings, the surviving age of 30 after the partial move, and the vector after `remove` and `take`. The intentional failures failed as quoted: E0382 for the use after a move and for the partially moved struct, E0507 for moving out of a vector index, and E0505 for moving out from under a live borrow. One correction against the original text: the partially-moved fragment now carries `#[derive(Debug)]`, without which the whole-struct print would fail for an unrelated missing-`Debug` reason; noted where it occurs.
- **Level:** Beginner → Intermediate. **Covers:** the idea the entire language is built on — read slowly; everything after it assumes you have it. `[reference]` material, run-verified as above; the `bill/` program remains the learner project built inside these lessons, not production experience.
