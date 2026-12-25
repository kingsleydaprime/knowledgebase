---
id: a34c1861-49e3-4d35-bcfb-421542432768
---

# Borrowing and References

**Borrowing lets code use a value through a reference without taking ownership, under one rule: one mutable reference or many immutable ones, never both at once.**

## Before you start
<!-- bite: f8b23208-845c-4124-8011-0059ac2a2e0a -->

You need the ownership programme from [[languages/03-rust/03-ownership|03 — Ownership]]: orders taken and returned by value, the ugly tuple that smuggles a string home, and the four refusals. You should be able to trace who owns a `String` argument during a call, and say why the take-and-give-back shape was miserable. This lesson replaces that shape with borrowing, states the one rule that governs it, and then works the four patterns that get you unstuck when the checker refuses your first design.

After this lesson you will be able to:

1. Pass `&str` and `&mut String` to functions that only look, or only write, and say why the caller's binding must be `mut` for the second.
2. Apply the borrow rule to any set of live references and predict the exact error code when it is broken.
3. Explain non-lexical lifetimes — a borrow ends at its last use — and use the fixed programme that pre-2018 material would have rejected.
4. Borrow slices of text and vectors with the general `&str` and `&[T]` signatures, and unstick a refused design with the right one of the four patterns.

## What borrowing is
<!-- bite: cef2ee04-cec1-406f-8727-be2f476103bc -->

[[languages/03-rust/03-ownership|Lesson 03]] ended with a function that measures a string by taking it, measuring it, and handing it home inside a tuple so the caller survives. But what if the measuring code never needed the string at all — only a look at it long enough to read its length? Borrowing is that look: a reference is a handle that lets one piece of code use a value for a while without taking ownership of it, while the owner stays exactly where [[languages/03-rust/03-ownership|lesson 03]] put it. The borrow ends, the handle vanishes, and the value was never dropped by the borrower because it was never theirs.

## Think of it like this
<!-- bite: b51e1fb0-2213-4b6f-83a9-c0a949aeb7e2 -->

Think of lending a friend your phone to make a call. They can use it, read their own message on it, and hand it back with the battery a little lower, but it is still yours: they cannot sell it, give it away, or keep it when the call ends. If you lend it with the screen shown to others for reading, several friends can look at the same photo at once; if one friend is editing a message, nobody else touches the phone until they hand it back.

**Where the analogy stops working.** A friend can promise to hand the phone back next week and forget. The compiler checks every borrow before the program runs, ends each borrow at the handle's last use rather than at a promised date, and refuses designs where a borrower might still be holding a handle after the owner has moved, changed or dropped the value. Nothing is lent on trust.

## Where we stopped
<!-- bite: ece92d27-77d2-4e6a-92e2-35d973ef139a -->

`bill/src/main.rs` holds the [[languages/03-rust/03-ownership|lesson 03]] program: an order taken and returned, a clone, items borrowed for printing and removed, a ticket dropping at the end. `bill-experiments/` holds the move and function experiments. This lesson rewrites `main.rs` so the counter measures and changes the dish by reference instead of by value, adds a slices-and-last-use experiment and a four-patterns experiment, and catalogues five complete programmes that break the borrow rule on purpose.

## Terms used in this lesson
<!-- bite: e9377605-b475-47b3-9a4b-4a1e8733023f -->

1. **Reference**: A borrowed handle to a value, written with `&`. It points at the owner's data without owning it, so dropping the handle drops nothing.
2. **Immutable reference**: A read-only borrow, written `&value`. Many immutable references to the same value may live at once, because readers cannot interfere with each other.
3. **Mutable reference**: A write borrow, written `&mut value`. Exactly one may live at a time, and only while no immutable references are live.
4. **Borrow**: One live reference to a value. A borrow is alive from its creation until its last use, which is the window the borrow rule polices.
## Terms used in this lesson: continued
<!-- bite: 4c37ede9-501b-4dfc-9b35-0ab80b02549a -->

5. **Borrow rule**: The one rule of this lesson: at any given time you can have either one mutable reference, or any number of immutable references, never both.
6. **Non-lexical lifetimes**: Also called NLL. The lifetime analysis that ends a borrow at its last use rather than at the end of the enclosing block, so a later borrow can begin sooner than the block suggests.
7. **Slice**: A borrowed view into a contiguous sequence, held as a pointer plus a length and owning nothing. `&str` is the string slice; `&[T]` is the slice of a sequence of `T`.
8. **Dangling reference**: A reference to a value that has already been dropped. Rust refuses to create one at all, which is why returning a reference to a local is a compile error.

## References
<!-- bite: abe85b62-938f-4fa7-b662-fd32c530bfc4 -->

```rust
// fragment — not a complete program
fn calculate_length(s: &String) -> usize {
    s.len()
}                        // s goes out of scope, but it doesn't own the data — nothing is dropped

let s1 = String::from("hello");
let len = calculate_length(&s1);
println!("{} is {} long", s1, len);   // s1 still usable
```

`&s1` creates a **reference** — a pointer that borrows the value without owning it. This is the fix for the take-and-give-back ugliness from [[languages/03-rust/03-ownership|Ownership]]: the function measures through the handle, returns a plain `usize`, and the caller's `s1` was never in danger. The bill programme below uses the general `&str` form of this signature, for reasons the slices bite gives; the mechanics are identical.

## References: writing through a borrow
<!-- bite: b98bc42e-ecb3-4b4b-99e8-64ddd5578ab8 -->

References are immutable by default:

```rust
// fragment — not a complete program. The first change fails: worked example 3 runs it whole.
fn change(s: &String) { s.push_str(" world"); }   // ERROR E0596: cannot borrow as mutable behind a & reference

fn change(s: &mut String) { s.push_str(" world"); }
let mut s = String::from("hello");
change(&mut s);
```

Note that `s` itself must be `mut` for you to take a `&mut` to it: the binding's opt-in from [[languages/03-rust/02-language-fundamentals|lesson 02]] is what licenses the write borrow, so the compiler always knows which values are allowed to change at all. A `&str` parameter borrows for reading; a `&mut String` parameter borrows for writing, exclusively, under the rule stated next.

**Done when** you can look at a signature and say whether the function may read, may write, or must take ownership — and which names the caller may still use afterwards.

## The borrowing rule
<!-- bite: 27fb05f2-659c-4ea6-8ff4-6dd30a578d91 -->

> **At any given time you can have either one mutable reference, or any number of immutable references — never both.**

```rust
// fragment — not a complete program. The mutable borrow fails while readers live: worked example 3 runs it whole.
let mut s = String::from("hello");

let r1 = &s;        // fine
let r2 = &s;        // fine — many readers
let r3 = &mut s;    // ERROR E0502: cannot borrow as mutable, already borrowed as immutable
```

```rust
// fragment — not a complete program. The second writer fails: worked example 3 runs it whole.
let r1 = &mut s;
let r2 = &mut s;    // ERROR E0499: cannot borrow as mutable more than once at a time
```

## The borrowing rule: why it exists
<!-- bite: 5af9b9ed-d4a5-4633-a1fa-9c3ab0543ace -->

This is **readers-writer locking, enforced at compile time with zero runtime cost**: exactly the discipline you would apply manually with a read-write lock, except the compiler proves you followed it and there is no lock to acquire. The rule prevents **data races** by construction. A data race needs two accesses, one of them a write, unsynchronised; Rust makes that unrepresentable, because if there is a writer there are no other references at all.

It also prevents **iterator invalidation**, the same bug in single-threaded clothing:

```rust
// fragment — not a complete program. The push fails: worked example 3 runs it whole.
let mut v = vec![1, 2, 3];
let first = &v[0];
v.push(4);                  // ERROR E0502: v is borrowed as immutable
println!("{}", first);      // ← in C++ this is a dangling pointer, because push may reallocate
```

The borrow keeps `v` frozen for exactly as long as `first` might still be read, which is the whole protection: the storage `first` points into cannot move out from under it.

## Non-lexical lifetimes
<!-- bite: e5448648-baf3-4ed2-b00f-47fd640b534f -->

A borrow ends at its **last use**, not at the end of the block. This is what makes the rule liveable:

```rust
// fragment — not a complete program. Run whole in worked example 1.
let mut s = String::from("hello");

let r1 = &s;
let r2 = &s;
println!("{} {}", r1, r2);   // last use of r1 and r2 — their borrows END HERE

let r3 = &mut s;             // fine now
println!("{}", r3);
```

The analysis behind this is called non-lexical lifetimes, or NLL for short: the compiler follows the flow of uses instead of the nesting of braces. If you read Rust material from before 2018, before NLL landed, it will describe the programme above as an error. It is not any more, and every borrow refusal in the worked examples below is judged by last use, never by block shape.

**Done when** you can point at a refused borrow and say which later use keeps the earlier borrow alive — that use, not the block, is the boundary.

## No dangling references
<!-- bite: befc068d-2d34-4d2d-89d7-db2a7a0bc301 -->

```rust
// fragment — not a complete program. The return fails: worked example 4 runs it whole.
fn dangle() -> &String {
    let s = String::from("hello");
    &s              // ERROR E0106: missing lifetime specifier — s is dropped here
}
```

The compiler refuses to return a reference to something about to be freed. In C this compiles and gives you a use-after-free. The fix is to return the owned value instead: `fn no_dangle() -> String { s }`, moving the buffer out to the caller. Why the error speaks of lifetimes, and the rare cases where you write them yourself, is [[languages/03-rust/05-lifetimes|lesson 05]]'s whole subject.

## Slices
<!-- bite: a880f1d0-5ffb-470c-b535-82c20d2b310a -->

A slice is a borrowed view into a contiguous sequence — a pointer plus a length, owning nothing:

```rust
// fragment — not a complete program. Run whole in worked example 1.
let s = String::from("hello world");
let hello: &str = &s[0..5];
let world: &str = &s[6..11];

let v = vec![1, 2, 3, 4, 5];
let part: &[i32] = &v[1..3];
```

`&str` **is** a string slice — which is why string literals have that type. They are slices into the binary's static data, borrowed from storage that never moves and never drops.

## Slices: the general signature
<!-- bite: b4daa144-99ec-4d9d-a5db-2443e25af4a3 -->

Slices are why these signatures, written here with their real bodies deferred to worked example 1, are the right ones:

```rust
// fragments — signatures only; the bodies are the worked example's
fn first_word(s: &str) -> &str        // accepts &String, &str, and literals
fn sum(nums: &[i32]) -> i32           // accepts &Vec<i32> and &[i32; 5]
```

Taking `&str` and `&[T]` rather than `&String` and `&Vec<T>` makes a function strictly more general, at no cost: every owned text and every owned sequence can lend a slice, and a literal already is one. This is standard advice and you should follow it.

## Slices: the borrow stays alive
<!-- bite: 683d106f-2326-4961-97ad-260202186982 -->

Because a slice borrows, it keeps the borrow rule alive across the whole collection:

```rust
// fragment — not a complete program. The clear fails: worked example 4 runs it whole.
let mut s = String::from("hello world");
let word = first_word(&s);
s.clear();                  // ERROR E0502: cannot borrow as mutable, `word` still borrows it
println!("{}", word);
```

Which is precisely the bug this prevents — `word` would otherwise point into a cleared buffer.

**Done when** you can say, for any `&str` or `&[T]` parameter, every kind of caller it accepts that the `&String` or `&Vec<T>` spelling would refuse.

## Fighting the borrow checker — the four patterns that unstick you
<!-- bite: 0d2d3ee0-7367-48f4-b912-1a927eea128d -->

Everyone gets stuck. Almost always it is one of these four shapes, worked whole in worked example 2.

**1. Shorten the borrow.** The commonest fix. Extract the value you need so the borrow ends:

```rust
// fragment — not a complete program
// stuck
if let Some(v) = map.get("k") { map.insert("k".to_string(), v + 1); }   // map borrowed, then mutated

// fixed — the borrow ends at the semicolon
let v = map.get("k").copied();
if let Some(v) = v { map.insert("k2".to_string(), v + 1); }
```

Copying the looked-up number out costs one word. Copying a whole `String` out costs a heap allocation; both end the borrow, and the price difference is why the value's type matters when you choose this pattern.

## Fighting the borrow checker: patterns two and three
<!-- bite: 5ca185e0-c1b0-47de-bb74-138a88ffddf8 -->

**2. Restructure to avoid simultaneous borrows.** Compute first, mutate second:

```rust
// fragment — not a complete program
let to_remove: Vec<_> = items.iter().filter(|i| i.stale).map(|i| i.id).collect();
for id in to_remove { items.retain(|i| i.id != id); }
```

The collecting pass borrows `items` to read it; the mutating pass runs after that borrow is over. Two honest passes replace one impossible simultaneous pass.

## Fighting the borrow checker: pattern three, split it
<!-- bite: befce049-eaca-4507-926f-5622b5297ee9 -->

**3. Split the borrow.** The compiler tracks fields separately, so borrowing two different fields is allowed — but it cannot see through a method call:

```rust
// fragment — not a complete program
let a = &mut s.field_one;
let b = &s.field_two;         // fine — different fields

// but s.get_one() and s.get_two() both borrow ALL of s
let (a, b) = s.split_at_mut(i);   // slices provide explicit splitting methods
```

Direct field borrows split cleanly because the compiler can name each field's borrow separately. A method that returns references to two fields of `self` hides that split, which is why slices grow explicit splitting methods like `split_at_mut` — run whole in worked example 2.

## Fighting the borrow checker: pattern four, last
<!-- bite: 0e771de6-acb1-4e57-a195-fa3d09f32782 -->

**4. Use interior mutability — last, not first.** `RefCell` moves the check to runtime; `Rc` and `Arc` allow multiple owners. These are real tools, and [[languages/03-rust/12-smart-pointers-and-interior-mutability|Smart Pointers]] teaches them properly. Reaching for them early usually means you skipped a simpler restructuring, so the order of this list is the advice.

> The honest framing: **the borrow checker is usually right.** When it rejects your code, the design generally has aliasing that would be a latent bug elsewhere. When it is genuinely wrong, it is because the analysis is conservative — and those cases are rarer than your frustration suggests. Clone your way past it while learning; come back and remove the clones later.

## The bill program now borrows
<!-- bite: b6a53133-31b1-4e93-a94e-892f11ca9025 -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. The counter now measures through `&str`, changes through `&mut String`, and finds the first word through a slice it returns — no order is taken, none is given back:

```rust
fn calculate_length(s: &str) -> usize {
    s.len()
}

fn change(s: &mut String) {
    s.push_str(" rice");
}

fn first_word(s: &str) -> &str {
    let bytes = s.as_bytes();
    for (i, &b) in bytes.iter().enumerate() {
        if b == b' ' {
            return &s[..i];
        }
    }
    s
}

fn main() {
    let mut dish = String::from("jollof");
    println!("{} is {} bytes long", dish, calculate_length(&dish));
    change(&mut dish);
    println!("after change: {dish}");

    let order = String::from("jollof rice beans");
    let word = first_word(&order);
    println!("first word: {word}");

    let mut prices = vec![3000, 2500, 1800];
    println!("first price {}", prices[0]);
    prices.push(1000);
    println!("prices now {prices:?}");

    let many_readers = (&dish, &dish);
    println!("both readers see: {} / {}", many_readers.0, many_readers.1);
    dish.push_str(" beans");
    println!("one writer later: {dish}");
}
```

**Done when** `dish` prints as `jollof rice beans` at the end — measured, changed, read twice, then written once, in that order, with the readers' last use before the final write — and you can point at the line where each borrow ended.

## Worked example 1: last-use borrows and slices
<!-- bite: 3cec3617-db1d-4b9b-925b-1588237e5fcc -->

Save as `bill-experiments/nll_slices.rs` and run it from `bill-experiments/`:

```rust
fn first_word(s: &str) -> &str {
    let bytes = s.as_bytes();
    for (i, &b) in bytes.iter().enumerate() {
        if b == b' ' {
            return &s[..i];
        }
    }
    s
}

fn sum(nums: &[i32]) -> i32 {
    let mut total = 0;
    for n in nums {
        total += *n;
    }
    total
}

fn main() {
    // NLL: the immutable borrows end at their last use.
    let mut s = String::from("hello");
    let r1 = &s;
    let r2 = &s;
    println!("{r1} {r2}");
    let r3 = &mut s;
    r3.push_str(" world");
    println!("{r3}");

    // Slices: a borrowed view, pointer plus length.
    let text = String::from("hello world");
    let hello: &str = &text[0..5];
    let world: &str = &text[6..11];
    println!("{hello} / {world}");

    let v = vec![1, 2, 3, 4, 5];
    let part: &[i32] = &v[1..3];
    println!("part {part:?}");

    println!("first_word {}", first_word(&text));
    println!("first_word literal {}", first_word("beans rice"));
    println!("sum vec {}", sum(&v));
    println!("sum array {}", sum(&[10, 20, 30]));
    println!("sum part {}", sum(part));
}
```

## Worked example 1: the trace
<!-- bite: 76cf6ba0-daea-4bc9-ae7c-1237a0ecad48 -->

```text
hello hello
hello world
hello / world
part [2, 3]
first_word hello
first_word literal beans
sum vec 15
sum array 60
sum part 5
```

The NLL rows are the first three lines: both readers print at their last use, their borrows end at that semicolon, and only then may `r3` take the write borrow and grow the text to `hello world`. The slice rows follow the range arithmetic: bytes $0..5$ give `hello`, bytes $6..11$ give `world`, and indices $1..3$ of the vector give $[2, 3]$. Then the general signatures earn their keep in four calls: `first_word` accepts both `&text` and the literal `"beans rice"`, and `sum` accepts the whole vector ($1 + 2 + 3 + 4 + 5 = 15$), a fresh array literal ($10 + 20 + 30 = 60$) and the part slice ($2 + 3 = 5$) without a single `&Vec` or array-specific spelling.

## Seeing the borrow rule
<!-- bite: d0a82b1a-2dd3-4d61-b7fd-d6e741f3ddfb -->

The four states from the borrowing-rule bite as one picture: the two compilable states, the two named refusals with their error codes, and the last-use ending that makes the compilable writer reachable after the readers.

![The borrow rule pictured as many immutable references compiling together and one mutable reference compiling alone, beside the two rejected states where a mutable borrow beside live readers fails with error E0502 and two simultaneous mutable borrows fail with error E0499, with borrows ending at their last use under non lexical lifetimes](images/rust-borrow-rule.svg)

## Worked example 2: the four patterns, running
<!-- bite: f1ab2c37-892c-45e1-9355-4d98c4798d74 -->

Save as `bill-experiments/four_patterns.rs` and run it from `bill-experiments/`:

```rust
use std::collections::HashMap;

#[derive(Debug)]
struct Item {
    id: u32,
    stale: bool,
}

#[derive(Debug)]
struct Order {
    dish: String,
    price: u32,
}

fn main() {
    // Pattern 1: shorten the borrow by copying the value out.
    let mut map: HashMap<String, u32> = HashMap::new();
    map.insert("jollof".to_string(), 3000);
    let v = map.get("jollof").copied();
    if let Some(v) = v {
        map.insert("rice".to_string(), v + 1);
    }
    println!("rice price {:?}", map.get("rice"));

    // Pattern 2: compute first, mutate second.
    let mut items = vec![
        Item { id: 1, stale: true },
        Item { id: 2, stale: false },
        Item { id: 3, stale: true },
    ];
    let to_remove: Vec<u32> = items
        .iter()
        .filter(|i| i.stale)
        .map(|i| i.id)
        .collect();
    for id in &to_remove {
        items.retain(|i| i.id != *id);
    }
    println!("kept {items:?}");

    // Pattern 3: split the borrow across fields and slices.
    let mut order = Order {
        dish: String::from("jollof"),
        price: 3000,
    };
    let dish_ref: &mut String = &mut order.dish;
    let price_ref: &u32 = &order.price;
    dish_ref.push_str(" rice");
    println!("split fields: {dish_ref} at {price_ref}");

    let mut nums = vec![1, 2, 3, 4];
    let (left, right) = nums.split_at_mut(2);
    left[0] = 10;
    right[1] = 40;
    println!("split_at_mut {nums:?}");

    // Pattern 4 territory (named, run in lesson 12): a clone ends the
    // simultaneous borrow honestly, at a visible cost.
    let borrowed = map.get("jollof").copied();
    map.insert("beans".to_string(), borrowed.unwrap_or(0));
    println!("beans price {:?}", map.get("beans"));
}
```

## Worked example 2: the trace
<!-- bite: c0595757-aace-4eff-9fa4-30e17c032130 -->

```text
rice price Some(3001)
kept [Item { id: 2, stale: false }]
split fields: jollof rice at 3000
split_at_mut [10, 2, 3, 40]
beans price Some(3000)
```

Pattern 1 copied the price $3000$ out of the map, ending the borrow at the semicolon, then inserted rice at $3000 + 1 = 3001$. Pattern 2 collected the stale ids $1$ and $3$ in a read-only first pass, then retained only the fresh item with id $2$ in the mutating second pass. Pattern 3 borrowed `order.dish` mutably and `order.price` immutably at the same time — legal because the compiler tracks fields separately — then borrowed two halves of one vector mutably through `split_at_mut`, writing $10$ into the first slot and $40$ into the last. The final lines name pattern 4's honest interim step: copying the value out to end the borrow is a clone-shaped cost paid openly while the proper restructuring is still being found.

## Worked example 3: borrow-rule refusals, on purpose
<!-- bite: f7f8285d-16ed-41a8-ba91-1c83262af77c -->

Five complete programmes in this catalogue, each an **intentional failure**. First, two simultaneous mutable borrows:

```rust
fn main() {
    let mut s = String::from("hello");
    let r1 = &mut s;
    let r2 = &mut s;
    println!("{r1} {r2}");
}
```

```text
error[E0499]: cannot borrow `s` as mutable more than once at a time
  |
3 |     let r1 = &mut s;
  |              ------ first mutable borrow occurs here
4 |     let r2 = &mut s;
  |              ^^^^^^ second mutable borrow occurs here
5 |     println!("{r1} {r2}");
  |                -- first borrow later used here
```

## Worked example 3: borrow-rule refusals, continued
<!-- bite: bbf3417e-09b1-4651-aaa3-e9e2417dd17e -->

Next, a mutable borrow taken while immutable borrows are still live. This complete program is also an **intentional failure**:

```rust
fn main() {
    let mut s = String::from("hello");
    let r1 = &s;
    let r2 = &s;
    let r3 = &mut s;
    println!("{r1} {r2} {r3}");
}
```

```text
error[E0502]: cannot borrow `s` as mutable because it is also borrowed as immutable
  |
3 |     let r1 = &s;
  |              -- immutable borrow occurs here
4 |     let r2 = &s;
5 |     let r3 = &mut s;
  |              ^^^^^^ mutable borrow occurs here
6 |     println!("{r1} {r2} {r3}");
  |                -- immutable borrow later used here
```

## Worked example 3: borrow-rule refusals, continued again
<!-- bite: 03819a72-d078-4e34-ac31-23d4dea99127 -->

Next, the iterator-invalidation push from the why-it-exists bite, run whole. This complete program is also an **intentional failure**:

```rust
fn main() {
    let mut v = vec![1, 2, 3];
    let first = &v[0];
    v.push(4);
    println!("{first}");
}
```

```text
error[E0502]: cannot borrow `v` as mutable because it is also borrowed as immutable
  |
3 |     let first = &v[0];
  |                  - immutable borrow occurs here
4 |     v.push(4);
  |     ^^^^^^^^^ mutable borrow occurs here
5 |     println!("{first}");
  |                ----- immutable borrow later used here
```

## Worked example 3: borrow-rule refusals, continued once more
<!-- bite: 4e26a053-4230-40ff-8083-80485d7978bf -->

Last in this catalogue, writing through a read-only reference. This complete program is also an **intentional failure**:

```rust
fn change(s: &String) {
    s.push_str(" world");
}

fn main() {
    let s = String::from("hello");
    change(&s);
}
```

```text
error[E0596]: cannot borrow `*s` as mutable, as it is behind a `&` reference
  |
2 |     s.push_str(" world");
  |     ^ `s` is a `&` reference, so it cannot be borrowed as mutable
help: consider changing this to be a mutable reference
  |
1 | fn change(s: &mut String) {
```

## Worked example 4: a dangling return and a cleared slice, on purpose
<!-- bite: d0fcbd70-c725-4c03-8459-f995ab20401a -->

Two more **intentional failures** complete the catalogue. First, returning a reference to a local:

```rust
fn dangle() -> &String {
    let s = String::from("hello");
    &s
}

fn main() {
    println!("{}", dangle());
}
```

```text
error[E0106]: missing lifetime specifier
  |
1 | fn dangle() -> &String {
  |                ^ expected named lifetime parameter
  = help: this function's return type contains a borrowed value, but there is no value for it to be borrowed from
help: instead, you are more likely to want to return an owned value
  |
1 - fn dangle() -> &String {
1 + fn dangle() -> String {
```

## Worked example 4: dangling refusals, continued
<!-- bite: 2c3f1bf7-38a6-4d98-84b0-ab48c7e55531 -->

Last, clearing text out from under a live first-word slice. This complete program is also an **intentional failure**:

```rust
fn first_word(s: &str) -> &str {
    let bytes = s.as_bytes();
    for (i, &b) in bytes.iter().enumerate() {
        if b == b' ' {
            return &s[..i];
        }
    }
    s
}

fn main() {
    let mut s = String::from("hello world");
    let word = first_word(&s);
    s.clear();
    println!("{word}");
}
```

```text
error[E0502]: cannot borrow `s` as mutable because it is also borrowed as immutable
  |
13 |     let word = first_word(&s);
  |                           -- immutable borrow occurs here
14 |     s.clear();
  |     ^^^^^^^^^ mutable borrow occurs here
15 |     println!("{word}");
  |                ---- immutable borrow later used here
```

**Done when** you have run all six refusals, can match each to its error code from memory — E0499, E0502 three times over for three different shapes, E0596, E0106 — and can say which later use extended each borrow past the refused line.

## The Rust in this lesson
<!-- bite: 3ac2b798-bdd1-47ef-8cb7-75220b5990de -->

1. **References**: `&value` borrows for reading, `&mut value` borrows for writing, and dropping the handle drops nothing because the handle owns nothing.
2. **The borrow rule**: One mutable reference or many immutable ones, never both — readers-writer locking proved at compile time with no lock and no runtime cost.
3. **Data-race freedom by construction**: With a writer live there are no other references, so the two-accesses-one-write shape of a data race cannot be written; iterator invalidation is the same refusal in one thread.
4. **Non-lexical lifetimes**: Borrows end at their last use, not at the block's end — the analysis that makes the rule liveable and that pre-2018 material predates.
## The Rust in this lesson: continued
<!-- bite: 2b9945bc-5e8d-43a1-b5e2-a46bdac06cbf -->

5. **No dangling references**: A reference to a dying local is refused at compile time; return the owned value instead.
6. **Slices**: `&str` and `&[T]` are pointer-plus-length borrows over existing data; literals are slices into static storage.
7. **General signatures**: Take `&str` and `&[T]` and accept literals, slices and borrowed owned values alike, at no cost.
8. **The four patterns**: Shorten the borrow by copying out; restructure into compute-then-mutate passes; split borrows across fields or with `split_at_mut`; reach for interior mutability and shared ownership last of all.

## Common pitfalls and traps
<!-- bite: 4a7c498f-d467-424c-b986-ea11c0142a21 -->

1. **Forgetting the binding must be `mut` for a `&mut`.** `change(&mut s)` is refused before the call if `s` was declared plain. The write borrow is licensed at the declaration, not at the call.
2. **Reading a refusal by its block instead of its last use.** When E0502 fires, find the later use underlined in the error. That use is the borrow's true end, and shortening or moving it is usually the whole fix.
3. **Taking `&String` and `&Vec<T>` parameters habitually.** Each such signature refuses some callers the slice spelling admits for free. Default to `&str` and `&[T]`; narrow only when the function truly needs the owned type's own methods.
## Common pitfalls and traps: continued
<!-- bite: f3cc7880-31ea-4cf1-b95f-1910cbe1a313 -->

4. **Mutating a collection while an element borrow or iterator is live.** The push-while-borrowed refusal is iterator invalidation caught early. Copy the element out, shorten the borrow, or restructure the passes.
5. **Expecting a method to split borrows it hides.** Two accessor calls borrow all of `self` each time; direct field borrows and explicit splitters like `split_at_mut` are the split the compiler can see.
6. **Clearing or replacing text a slice still points into.** The slice keeps its borrow alive across the collection. Use the slice before the mutation, or own the word outright.
## Common pitfalls and traps: continued again
<!-- bite: 25ecf7c8-2495-437e-a032-e7cba257d97f -->

7. **Reaching for `clone` or `RefCell` as the first response.** Both work and both cost — an allocation, or a runtime check. The four patterns are ordered: shorten, restructure, split, and only then interior mutability.
8. **Trusting pre-2018 descriptions of the borrow rule.** Material from before non-lexical lifetimes describes legal last-use programmes as errors. Judge by your compiler's output on your version, which you recorded in [[languages/03-rust/01-installing-and-setting-up-rust|lesson 01]].

## Check your understanding
<!-- bite: 5007a874-210e-4a6d-89bd-d83af2edde5e -->

Try each one before you open the answer.

1. <!-- q: mcq id="71056b8c" -->
   Which set of simultaneous borrows of one `String` is legal?

   - [ ] Two `&mut` references
   - [x] Three `&` references, all only reading
   - [ ] One `&mut` reference and one `&` reference

   <details><summary>Answer</summary>

   Three immutable references. Readers never interfere with each other, while a writer must be alone: two writers are E0499, and a writer beside live readers is E0502.

   </details>

2. <!-- q: gap id="1dc339ed" answers="last use" accept="their last use|last-use" -->
   Under non-lexical lifetimes, a borrow ends at its ___ rather than at the end of its block.

   <details><summary>Answer</summary>

   Its last use. That is what lets a mutable borrow begin right after the final read of the immutable ones, as worked example 1 prints.

   </details>

3. <!-- q: exact id="e943151e" answer="E0502" accept="e0502" -->
   `let first = &v[0];` then `v.push(4);` then `println!("{first}");`. Type the error code for the refused push.

   <details><summary>Answer</summary>

   E0502, cannot borrow as mutable because it is also borrowed as immutable. The later use of `first` keeps its borrow alive across the push, which is iterator invalidation refused early.

   </details>

4. <!-- q: mcq id="1e2d2ae8" -->
   A function declares `fn change(s: &String)` and tries `s.push_str(" world")`. What happens?

   - [ ] It works, because `String` methods may mutate through any reference
   - [x] Compilation fails with E0596: the value is behind a `&` reference and cannot be borrowed as mutable
   - [ ] It compiles and panics when called

   <details><summary>Answer</summary>

   Compilation fails with E0596. Writing requires `&mut String` in the signature and a `mut` binding at the caller, which is exactly the compiler's suggested fix.

   </details>

5. <!-- q: exact id="06b8c2c5" answer="5" -->
   `sum` adds the elements of a slice. Called with the slice `[2, 3]` from a five-element vector. Type the returned total.

   <details><summary>Answer</summary>

   $5$. The slice covers indices $1$ and $2$, the values $2$ and $3$, and $2 + 3 = 5$.

   </details>

6. <!-- q: open id="5dc6bccb" -->
   A design is refused because a map lookup's result is still borrowed while the map is inserted into. Which of the four patterns fixes it first, and what does the fix look like?

   <details><summary>Answer</summary>

   Model answer: pattern 1, shorten the borrow. Copy the looked-up value out — `let v = map.get("jollof").copied();` — so the borrow ends at that semicolon, and only then insert. Interior mutability and cloning the map would both be later, costlier resorts.

   </details>

## Check your understanding: worked problems
<!-- bite: e749c358-6f3c-4687-b0ab-d24a834c968c -->

1. <!-- q: exact id="d2849a84" answer="E0499" accept="e0499" -->
   Two `&mut` references to one `String` are created and both are printed afterwards. Type the error code.

   <details><summary>Answer</summary>

   E0499, cannot borrow as mutable more than once at a time. The second write borrow is refused at its creation because the first is still live for its later print.

   </details>

2. <!-- q: exact id="2105f2a6" answer="hello" -->
   `first_word` scans for the first space byte. Called with `"hello world"`. Type the returned slice.

   <details><summary>Answer</summary>

   `hello`. The scan finds the space at byte $5$ and returns the slice up to it, bytes $0..5$ of the borrowed text.

   </details>

3. <!-- q: mcq id="d873152f" -->
   A stale-item collector reads `items` to gather ids, then removes those items from `items`. Which pattern is this?

   - [ ] Pattern 3, split the borrow across fields
   - [x] Pattern 2, restructure to avoid simultaneous borrows — compute first, mutate second
   - [ ] Pattern 4, interior mutability

   <details><summary>Answer</summary>

   Pattern 2. The read pass ends before the mutating pass begins, so the two borrows never overlap — the restructure worked example 2 runs with `retain`.

   </details>

4. <!-- q: open id="0b4e333a" -->
   `let word = first_word(&s);` is followed by `s.clear();` and only then `println!("{word}");`. Explain which line the error underlines as the borrow's true end, and give the two honest fixes.

   <details><summary>Answer</summary>

   Model answer: the final print is the last use that keeps `word`'s borrow — and therefore the freeze on `s` — alive across the clear, so the error is E0502 at the clear. Either print or consume `word` before clearing, ending the borrow, or copy the word out with `to_string()` if it must survive the clear as owned text.

   </details>

## Practice — independent task
<!-- bite: 295d843f-78fa-41ee-9c40-b4c6c30d16ee -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Write `bill-experiments/predict_borrows.rs`: set up one `String`, take two immutable borrows, print them, then predict in a comment whether a `&mut` afterwards compiles — print the outcome as your programme's own comment-versus-result check by running it both ways in scratch copies.
2. In the `bill/` program, change the first-word finder to also return the rest of the order as a second slice, printing both, and say in one sentence which borrows of `order` are live at the print.
## Practice — independent task: continued
<!-- bite: 75b9d58f-8429-49da-8746-3ca0c50f66b5 -->

3. Take the stuck map pattern from the patterns bite — a lookup held across an insert — as a scratch programme, watch it refuse, then fix it with pattern 1 and run the fixed version.
4. Break the fixed version a second way: hold a `&mut` dish reference across a read of the whole dish, watch E0502, and fix it by moving the read after the write borrow's last use.

**Done when** the borrow prediction matched both runs, the bill program prints word and rest from one order, the stuck map programme has been seen refusing and then fixed by shortening, and the held-writer version has been seen refusing and repaired by reordering.

## Your project so far
<!-- bite: 894bd9ff-42cc-4503-9f2d-f56ae1f66724 -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 04: measures, changes and reads the dish by reference; first word as a slice
bill-experiments/
├── bindings_types.rs           ← lesson 02 worked example 1: shadowing, overflow four ways, conversions, compound types
├── expressions.rs              ← lesson 02 worked example 2: if, match, block and loop as values, ranges, labelled break
├── strings_check.rs            ← lesson 02 worked example 3: owned String, borrowed slice, greet, UTF-8 counts
├── move_copy_drop.rs           ← lesson 03 worked example 1: clone, mem::take, Copy, reverse-order drops, explicit drop
├── functions_partial.rs        ← lesson 03 worked example 2: takes, gives, take-and-give-back, partial move, remove and take
├── nll_slices.rs               ← lesson 04 worked example 1: last-use borrows, text and vector slices, general signatures
└── four_patterns.rs            ← lesson 04 worked example 2: shorten, restructure, split fields and slices, clone-out last
```

## Tradeoffs, limits and extensions
<!-- bite: ef2542b5-8e24-4c81-9b10-a130c5200f54 -->

Borrowing's bargain is the aliasing discipline of readers-writer locking paid once, at compile time, with zero runtime cost — and the refusal, also at compile time, of every design where a writer and a reader might overlap. The cost is real design pressure: simultaneous borrows across a method call are refused even when safe, some graphs and doubly-linked shapes fight the single-writer rule until interior mutability moves the check to runtime, and the four patterns are maintenance, not magic. What this lesson deliberately did not do is name the scopes the checker was comparing: the error codes told you *that* a borrow outlived its welcome, and [[languages/03-rust/05-lifetimes|lesson 05]] gives those windows their names, so the rare signatures that must spell the relationship out stop looking like incantations.

## Before moving on
<!-- bite: 1dbb0dde-a528-4553-91a3-1b8c2202e8fb -->

You can now lend a value to readers and one writer in turn, end borrows at their last use, slice text and sequences through general signatures, and shorten, restructure or split a design the checker refuses. Every refusal so far was proved locally, inside one function. The moment a chosen return borrows from one of two inputs, the compiler must be told which relationship the result depends on — and that telling is the next lesson.

**Next:** [[languages/03-rust/05-lifetimes|05 — Lifetimes]]. Lifetimes as relationship-describers, the elision rules that usually write them for you, and `'static`, on the same `bill/` programme.

## Related
<!-- bite: c29978ab-150a-49dd-9325-f1c94222458e -->
- [[languages/03-rust/05-lifetimes|Lifetimes]] — the annotations that appear when borrows cross function boundaries
- [[languages/03-rust/03-ownership|Ownership]] — the rules being relaxed here
- [[languages/03-rust/12-smart-pointers-and-interior-mutability|Smart Pointers]] — escape hatches, used deliberately
- [[languages/03-rust/13-concurrency|Concurrency]] — the same rule preventing data races
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 124e729d-4eac-4bf6-9aab-8f2fc563aa5a -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 04 `bill/` program built by cargo printed the measured, changed and finally grown dish from `jollof` to `jollof rice beans`; `nll_slices.rs` printed the readers ending at their last use before the writer grew the text, the two text slices, and `sum` answering 15, 60 and 5 for a vector, an array and a part slice; `four_patterns.rs` printed the shortened map lookup at 3001, the single kept item, both split borrows, and the clone-out at 3000, with map lookups printed by key rather than by whole-map debug so no hash ordering is promised. The intentional failures failed as quoted: E0499 for two simultaneous writers, E0502 for the writer beside live readers, the push under a borrowed element, and the clear under a live slice, E0596 for writing through a `&` reference, and E0106 for the dangling return. The signature fragments in the slices bite are labelled fragments; their bodies live whole in worked example 1.
- **Level:** Beginner → Intermediate. **Covers:** using a value without taking it, the one rule that governs everything, and how to actually get past the borrow checker. `[reference]` material, run-verified as above; the `bill/` program remains the learner project built inside these lessons, not production experience.
