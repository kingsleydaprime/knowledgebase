---
id: 22b1fe1f-b5ac-4103-9d69-461a05f99f3d
---

# Language Fundamentals

**Rust's basic pieces are immutable-by-default bindings, explicit types, expressions that return values, and two kinds of text, a borrowed slice and an owned String.**

## Before you start
<!-- bite: 50106ec4-7f55-4b49-9c91-36b0cf7cc97e -->

You need the `bill/` cargo project from [[languages/03-rust/01-installing-and-setting-up-rust|01 — Installing and Setting Up Rust]]: versions recorded, `src/main.rs` printing a greeting and the kitchen line, checks clean. You should be able to run `cargo run` and `cargo check` inside `bill/` and say what `println!`'s exclamation mark means. This lesson replaces the two greeting lines with a small order count, a shadowed parse, overflow choices made out loud, and text owned and borrowed.

After this lesson you will be able to:

1. Declare immutable and mutable bindings, shadow a binding to change its type, and say when `const` beats `static`.
2. Predict integer overflow under the checked, saturating, wrapping and overflowing operations, and convert between integer types explicitly.
3. Write `if`, `match`, blocks and `loop` as expressions that return values, and break out of nested loops with a label.
4. Use `&str` and `String` correctly: borrow a slice, own growable text, take `&str` in parameters, and count bytes rather than characters in UTF-8.

## What language fundamentals are
<!-- bite: 81fb5a35-5d93-4a51-aa57-b4985922ec58 -->

[[languages/03-rust/01-installing-and-setting-up-rust|Lesson 01]] ended with two `println!` lines: enough to greet, not enough to count an order. But what is a Rust program made of between the greeting and the bill? The basic pieces are the answer — the small set every Rust program uses, from a tiny tool to a web server: **bindings**, the names values live under; **types**, the shapes those names are forced to keep; **expressions**, which is nearly everything, returning values instead of merely doing things; and **text**, which comes in two kinds because Rust treats borrowed words and owned, growable words as different types. Some of those pieces work differently from other languages, text most of all, so they are worth learning carefully now, before ownership makes them load-bearing.

## Think of it like this
<!-- bite: e1e00174-a80c-4299-acc5-f961c881651c -->

Think of the tickets pinned along a kitchen pass. Each ticket is clipped under a name — table four, jollof, two portions — and while an order runs, that ticket is not scribbled on: if the order changes, a new ticket is pinned over the old one and the old name now means the new thing. A ticket that must change while it hangs says so on its face. Everything on the pass is in the standard containers, labelled the same way in every kitchen, so any cook can read any ticket.

**Where the analogy stops working.** A cook can cross out a ticket and write over it in a hurry. Rust refuses the hurry: a binding cannot quietly change from text to a number, a ticket pinned over another frees the older name at a known moment, and a byte range that cuts a letter in half is refused outright instead of served mangled. The compiler checks the tickets; it does not cook.

## Where we stopped
<!-- bite: 1968435e-bc61-4359-80d1-cbf6d09622d1 -->

`bill/src/main.rs` holds the [[languages/03-rust/01-installing-and-setting-up-rust|lesson 01]] program: hello printed, kitchen opened, nothing counted. This lesson rewrites that file around a real order — portions parsed and shadowed, a total multiplied, text grown and sliced — and adds a `bill-experiments/` folder beside `bill/` holding three standalone programs of its own: bindings and types, expressions and control flow, and strings. Each experiment is run on its own from inside `bill-experiments/` with `rustc --edition 2021 <file>.rs -o <name> && ./<name>`.

## Terms used in this lesson
<!-- bite: bd2bf593-3946-4202-a0bd-402ce2dc3d46 -->

1. **Binding**: A name attached to a value with `let`, such as `let portions = 3;`. The name is how the rest of the program refers to that value, and the binding is immutable unless `mut` says otherwise.
2. **Mutability**: Permission, written `mut`, for a binding's value to change after it is declared. In Rust it is opt-in: no `mut`, no change.
3. **Shadowing**: Re-declaring a name with a fresh `let`, which replaces the old binding and is allowed to change its type. It is a new ticket pinned over the old one, not an edit to the old ticket.
4. **Constant**: A compile-time value declared with `const`, whose type must always be written out. The compiler inlines a constant everywhere it is used.
5. **Static**: A value declared with `static`, held at one fixed memory address for the whole program. Reach for `const` unless you specifically need that address.
## Terms used in this lesson: continued
<!-- bite: 18888731-9f82-4618-ac67-bc2ebc4bae88 -->

6. **usize**: The pointer-sized unsigned integer type. Indexing and `.len()` return this type, so conversions to and from it are everyday work.
7. **Overflow**: An arithmetic result too large, or too small, for its type to hold. Rust makes what happens next your explicit choice instead of an accident.
8. **Expression**: A piece of code that evaluates to a value: `a + b`, an `if` with both arms giving values, a block whose last line has no semicolon. A statement, by contrast, does something and returns nothing.
9. **Unit type**: Written `()`, the type with exactly one zero-size value. It is what a function returns when it returns nothing, which is why `Result<(), Error>` means "can fail, produces nothing" in later lessons.
## Terms used in this lesson: continued again
<!-- bite: de1d2811-096b-45e0-b034-a29ba333727f -->

10. **String slice**: Written `&str`, a borrowed view of text: a pointer and a length over bytes owned elsewhere. A string literal has this type.
11. **Owned String**: Written `String`, growable text on the heap with a pointer, a length and a capacity. It owns its bytes and can be pushed onto; a slice cannot.
12. **Character**: In Rust this means a Unicode scalar value, stored in a `char` of four bytes. Counting characters in UTF-8 text is a scan, not a lookup, because each character takes a variable number of bytes.

## Bindings
<!-- bite: f09f066f-c40a-480b-9601-5316cb536997 -->

```rust
// fragment — not a complete program
let x = 5;              // immutable
let mut y = 5;          // mutable
const MAX_PORTIONS: u32 = 100;   // compile-time constant, type REQUIRED, screaming case
static KITCHEN_NAME: &str = "mama-put"; // one fixed address; lives for the whole program
```

`const` is inlined everywhere it is used; `static` is a single location in memory. Constants are named in screaming case by convention, and their type is never inferred — the compiler needs to know the size of the thing it is about to copy around.

**Done when** you can point at each line above and say which kind of name it declares, and whether its value may change afterwards.

## Bindings: shadowing
<!-- bite: 4d01d327-4ad8-42b3-8cac-edba5a325cbf -->

**Shadowing** re-declares a name with `let`, which is different from mutation:

```rust
// fragment — not a complete program
let spaces = "   ";
let spaces = spaces.len();   // now a usize — the TYPE changed
```

This is idiomatic and genuinely useful for the parse-and-rebind pattern:

```rust
// fragment — not a complete program
let input = "42";
let input: i32 = input.trim().parse().expect("not a number");
```

You do not end up with `input_str` and `input_num` in scope, and the old binding cannot be used by accident, because after the second `let` the name means only the number. Mutation could never do this: `let mut` keeps one type for the binding's whole life.

**Done when** you can explain, in one sentence each, why shadowing may change a type and mutation may not.

## Types
<!-- bite: 748ffda6-6018-4013-978e-2029b359a1cb -->

```rust
// fragment — not a complete program
i8 i16 i32 i64 i128 isize      // signed; i32 is the default integer
u8 u16 u32 u64 u128 usize      // unsigned
f32 f64                         // f64 is the default float
bool
char                            // 4 bytes, one Unicode scalar value — not a byte
```

`usize` is pointer-sized and is what indexing and `.len()` return. You will convert to and from it constantly, and the conversions below are how.

## Types: overflow, said out loud
<!-- bite: 3f7bcf62-898c-42ef-b5e8-5a02fbdcecf3 -->

**Integer overflow is a panic in debug builds and wraps in release builds.** That difference is deliberate: the panic catches bugs while you develop, and the wrap avoids a runtime check in production. When you actually want a behaviour, these four methods say so in the code:

```rust
// fragment — not a complete program
a.checked_add(b)      // Option<T> — None on overflow
a.saturating_add(b)   // clamps at the type's max
a.wrapping_add(b)     // explicit wraparound
a.overflowing_add(b)  // (result, did_it_overflow)
```

Worked example 1 runs all four on `200u8` plus `100u8`, where three different answers are correct because three different behaviours were asked for.

**Done when** you can predict the result of each of the four operations on `200u8` plus `100u8` before running anything.

## Types: no implicit conversion
<!-- bite: 5efe02a7-b60f-4bb6-917d-8a4a231a9208 -->

**No implicit conversion at all**, same as Go:

```rust
// fragment — not a complete program
let a: i32 = 5;
let b: i64 = a;            // ERROR — E0308, mismatched types (run in worked example 4)
let b: i64 = a.into();     // infallible conversion, preferred where it exists
let b: i64 = i64::from(a); // the same conversion, named directly
```

`as` casts are the blunt alternative: `300u32 as u8` quietly truncates to `44`, keeping only the low byte. Prefer `into`, `from` and the fallible `try_into` — which returns a `Result` for conversions that can fail, handled in [[languages/03-rust/07-option-and-result|Option and Result]] — because they encode whether the conversion can fail instead of hiding it.

## Types: compound types
<!-- bite: 72bb59f4-566a-4af0-b214-63d1bd5a4456 -->

```rust
// fragment — not a complete program
let tup: (i32, f64, char) = (1, 2.0, 'x');
let (a, b, c) = tup;        // destructuring
let first = tup.0;

let arr: [i32; 5] = [1, 2, 3, 4, 5];   // fixed size, on the STACK; size is part of the type
let zeros = [0; 10];                    // ten zeros
let slice: &[i32] = &arr[1..3];         // a borrowed view — lesson 04 in full
```

`()` is the **unit type** from the terms list: one value, zero size. It is what functions return when they return nothing, and it is the reason a signature like `Result<(), Error>` can mean "can fail, produces nothing" without inventing a dummy return type.

## Functions and expressions
<!-- bite: 7e4d44dc-9837-4b58-904e-aac940f8d3cd -->

```rust
// fragment — not a complete program
fn add(a: i32, b: i32) -> i32 {
    a + b       // no semicolon = this is the return value
}
```

Parameter types are always required; return types are required unless the function returns `()`. There is no inference across function boundaries — deliberate, so a signature is a stable contract a reader can trust without reading the body.

## Functions and expressions: almost everything returns a value
<!-- bite: 9f14c44d-d897-4dae-87e0-8f719a9bef8a -->

**Almost everything is an expression**, which is the single most pleasant thing about the syntax:

```rust
// fragment — not a complete program
let x = if cond { 5 } else { 6 };          // if is an expression

let y = match n {
    0 => "zero",
    _ => "other",
};

let z = {                                   // a block is an expression
    let a = 3;
    a * a
};

let w = loop {
    counter += 1;
    if counter == 10 { break counter * 2; }  // loop can return a value
};
```

## Functions and expressions: both arms must agree
<!-- bite: d0f48a35-fe40-44df-aa61-4c615f37b506 -->

Both arms of an `if` must have the same type — there is no truthiness and no implicit coercion, so `if 1` is an error rather than "true". This eliminates the ternary operator by making it unnecessary. `return` exists for early exit, but the trailing-expression form is idiomatic for the final value.

## Functions and expressions: the never type
<!-- bite: 4a0713ef-d2ae-472c-940e-d81f05ab5f21 -->

```rust
// fragment — not a complete program
fn forever() -> ! { loop { } }
```

`!` means "never returns". `panic!`, `std::process::exit` and infinite loops have this type, and `!` coerces to anything — which is why a `match` arm that panics can stand where a real value is expected:

```rust
// fragment — not a complete program
let x = match n {
    Some(v) => v,
    None => panic!("nothing"),   // ! coerces to the type of v
};
```

Worked example 2 runs that match with a real value so the coercion is observed, not just asserted.

## Control flow
<!-- bite: 9aca7ae0-25af-424e-be42-6883c1d7026f -->

```rust
// fragment — not a complete program
if x > 5 { } else if x > 2 { } else { }     // no parentheses; braces mandatory

loop { break; }
while cond { }
for i in 0..10 { }          // exclusive range
for i in 0..=10 { }         // inclusive
for item in &collection { }  // borrow
for item in collection { }   // MOVES the collection — you can't use it after
```

There is no C-style `for`. Ranges and iterators cover it, and `for item in collection` moving the collection is your first real encounter with [[languages/03-rust/03-ownership|ownership]], next lesson's whole subject.

## Control flow: labelled breaks
<!-- bite: fb7e4713-6dea-46b7-8fd9-09401fc986b6 -->

**Labels** break out of nested loops, naming the loop you mean instead of the innermost one:

```rust
// fragment — not a complete program
'outer: for i in 0..10 {
    for j in 0..10 {
        if i * j > 50 { break 'outer; }
    }
}
```

Without the label, `break` would leave only the inner loop and the outer one would carry on. Worked example 2 runs this shape and prints how far it got.

**Done when** you can say which loop each `break` in your own nested loop would exit, label included.

## Strings, which surprise everyone
<!-- bite: 23907364-cd8e-4da9-8ac2-eb66eb8e021a -->

Two types, and you need both:

```rust
// fragment — not a complete program
let s: &str = "hello";              // string SLICE — borrowed, fixed, often static
let mut owned: String = String::from("hello");  // OWNED, growable, heap-allocated
owned.push_str(" world");

let slice: &str = &owned;               // String derefs to &str automatically
let owned_again: String = slice.to_string();
```

A `String` is three words on the stack — pointer, length, capacity — pointing at heap data it owns. A `&str` slice is two words, pointer and length, pointing at text owned elsewhere: a literal baked into the binary, or bytes inside a `String`. [[languages/03-rust/03-ownership|Lesson 03]] puts a picture on exactly this shape.

## Strings: the parameter advice
<!-- bite: 54ea8e5b-d32e-4dd6-910f-cc086c3c3790 -->

**Take `&str` in function parameters, return `String`.** A `&str` accepts both a literal and a borrowed `String`, so it is the more general parameter type. This is the single most common piece of Rust API advice, and worked example 3 calls the same greeting function with a literal, a name and a borrowed `String`:

```rust
// fragment — not a complete program
fn greet(name: &str) -> String {    // good
    format!("Hello, {name}!")        // inline format args, captured by name
}
```

Returning a fresh `String` from `format!` gives the caller owned text it may grow, while the parameter borrows without taking — borrowing proper is [[languages/03-rust/04-borrowing-and-references|lesson 04]], and this advice is why its signatures look the way they do.

## Strings: bytes are not characters
<!-- bite: 7c1fa4d3-9f57-4af6-8eb8-9bf6fac3a630 -->

Strings are **UTF-8 and cannot be indexed by integer**:

```rust
// fragment — not a complete program
let s = String::from("héllo");
let c = s[0];              // ERROR — E0277, str cannot be indexed by an integer (worked example 4)
s.len()                    // 6 — BYTES, not characters
s.chars().nth(1)           // Option<char> — O(n), because UTF-8 is variable-width
s.chars().count()          // 5
&s[0..3]                   // byte slice "hé" — valid, both ends on char boundaries
&s[0..2]                   // byte slice split inside 'é' — PANICS at runtime (worked example 4)
```

## Strings: bytes are not characters, continued
<!-- bite: fd3791e4-cdce-4cda-91c6-23f8b650a2b1 -->

This is the same reality as Go's strings, enforced harder: Go lets you index and get a byte, Rust refuses the operation. Annoying at first, correct in the end — indexing a UTF-8 string by "character" is an $O(n)$ operation and the API should not pretend otherwise. Note the corrected range in the last lines: on `"héllo"` the slice `0..1` is perfectly valid, because byte $1$ falls between `h` and `é`; the range that splits a character is `0..2`, ending inside the two-byte `é` at bytes $1$ to $3$.

**Done when** you can state, for `"héllo"`, its byte length, its character count, and which of `0..1` and `0..2` is a legal slice — before running anything.

## Comments and docs
<!-- bite: 0273bf6c-a0a3-402b-b0c2-a34f828fbe22 -->

```rust
// fragment — not a complete program
// line comment

/// Doc comment for the item BELOW. Markdown. Code blocks here are run as tests.
/// ```
/// assert_eq!(mylib::add(2, 2), 4);
/// ```
fn add(a: i32, b: i32) -> i32 { a + b }

//! Doc comment for the ENCLOSING item — used at the top of a module or crate
```

`///` documents the next item; `//!` documents the module or crate it sits in. In library code, code blocks inside doc comments are **compiled and run by `cargo test`** as doctests — documentation that cannot go stale, because the test run breaks when it does. The same idea as Go's example tests, taken further: here the example is inside the doc comment itself, so the explanation and its proof travel together.

## The bill program now counts an order
<!-- bite: d8725a5f-02dd-4f54-8238-b6d7ce2ca61e -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. It is the [[languages/03-rust/01-installing-and-setting-up-rust|lesson 01]] program grown by exactly this lesson's pieces and nothing else — no ownership tricks beyond the string it builds itself:

```rust
const VAT_PERCENT: u32 = 0;

fn main() {
    // Bindings and shadowing: parse, then rebind as a number.
    let input = "3";
    let input: u32 = input.trim().parse().expect("not a number");
    let mut portions = input;
    portions += 2;
    let price_cents: u32 = 3000;
    let total = portions * price_cents;

    // Expressions as values, and a small counting loop.
    let label = if portions > 4 { "large order" } else { "order" };
    let mut count = 0;
    for _i in 0..portions {
        count += 1;
    }

    // Strings: own one, borrow a slice of it, greet by name.
    let mut dish = String::from("jollof");
    dish.push_str(" rice");
    let first_word: &str = &dish[0..6];
    let greeting = format!("Hello, {first_word}!");
    println!("{greeting}");
    println!("{label}: {portions} portions of {dish}");
    println!("total cents: {total} (vat {VAT_PERCENT}%)");
    println!("counted: {count}");
}
```

**Done when** it prints the greeting for jollof, the large-order label at $5$ portions, a total of $15000$ cents, and the counted $5$ — then you can point at the shadowing line, the `if` expression and the borrowed `first_word` slice and name each one.

## Worked example 1: bindings, overflow and conversions
<!-- bite: 49b9c2ac-8bcb-4374-b9b6-df87f12b04b9 -->

Save as `bill-experiments/bindings_types.rs` and run it from `bill-experiments/`:

```bash
rustc --edition 2021 bindings_types.rs -o bindings_types && ./bindings_types
```

```rust
const MAX_PORTIONS: u32 = 100;
static KITCHEN_NAME: &str = "mama-put";

fn main() {
    let x = 5;
    let mut y = 5;
    println!("y starts {y}");
    y = 6;
    println!("x {x}, y {y}");

    // Shadowing changes the type; mutation cannot.
    let spaces = "   ";
    let spaces = spaces.len();
    println!("spaces len {spaces}");

    let input = "42";
    let input: i32 = input.trim().parse().expect("not a number");
    println!("parsed {input}");

    // Overflow handling, said out loud.
    let a: u8 = 200;
    let b: u8 = 100;
    println!("checked {}", a.checked_add(b).map_or("None".to_string(), |v| v.to_string()));
    println!("saturating {}", a.saturating_add(b));
    println!("wrapping {}", a.wrapping_add(b));
    let (wrapped, overflowed) = a.overflowing_add(b);
    println!("overflowing {wrapped} overflowed {overflowed}");
    println!("300u32 as u8 {}", 300u32 as u8);

    // Conversions are explicit.
    let n32: i32 = 5;
    let n64: i64 = i64::from(n32);
    println!("n64 {n64}");

    // Compound types.
    let tup: (i32, f64, char) = (1, 2.0, 'x');
    let (ta, tb, tc) = tup;
    let arr: [i32; 5] = [1, 2, 3, 4, 5];
    let zeros = [0; 3];
    let slice: &[i32] = &arr[1..3];
    println!("tup {ta} {tb} {tc} first {}", tup.0);
    println!("arr {arr:?} zeros {zeros:?} slice {slice:?}");
    println!("const {MAX_PORTIONS}, static {KITCHEN_NAME}");
}
```

## Worked example 1: the trace
<!-- bite: 47386fc7-69d1-4b48-abc2-69e4eafb9386 -->

One change at a time, as printed:

```text
y starts 5
x 5, y 6
spaces len 3
parsed 42
checked None
saturating 255
wrapping 44
overflowing 44 overflowed true
300u32 as u8 44
n64 5
tup 1 2 x first 1
arr [1, 2, 3, 4, 5] zeros [0, 0, 0] slice [2, 3]
const 100, static mama-put
```

## Worked example 1: the trace, read row by row
<!-- bite: 91a33a74-3219-46c7-88d6-aa8c1cce5a57 -->

Read the overflow block against the formula rows. $200 + 100 = 300$, and a `u8` holds at most $255$: one row at a time, `checked_add` refuses and gives `None`; `saturating_add` clamps to $255$; `wrapping_add` keeps $300 - 256 = 44$; `overflowing_add` reports that same $44$ plus the flag `true`; and the cast `300u32 as u8` truncates to the same $44$ silently, which is why the lesson steers you to the named conversions. The shadowed `spaces` reads $3$ because the name now holds the `usize` length, and the tuple destructures to `1 2.0 x` while `tup.0` still reads the first field directly.

## Worked example 2: expressions and control flow
<!-- bite: 6e679d2b-65ca-44a0-9bc7-14b5ab31b11a -->

Save as `bill-experiments/expressions.rs` and run it from `bill-experiments/`:

```rust
fn add(a: i32, b: i32) -> i32 {
    a + b
}

fn forever() -> ! {
    loop {}
}

fn describe(n: i32) -> &'static str {
    match n {
        0 => "zero",
        1..=9 => "small",
        _ => "other",
    }
}

fn main() {
    println!("add {}", add(2, 3));

    let cond = true;
    let x = if cond { 5 } else { 6 };
    let n = 0;
    let y = match n {
        0 => "zero",
        _ => "other",
    };
    let z = {
        let a = 3;
        a * a
    };
    let mut counter = 0;
    let w = loop {
        counter += 1;
        if counter == 10 {
            break counter * 2;
        }
    };
    println!("x {x}, y {y}, z {z}, w {w}");

    // The never type coerces: panic! can stand where an i32 is expected.
    let maybe: Option<i32> = Some(7);
    let v: i32 = match maybe {
        Some(v) => v,
        None => panic!("nothing"),
    };
    println!("v {v}, describe {}", describe(3));

    // Control flow: ranges, both kinds, and labelled breaks.
    let mut total = 0;
    for i in 0..4 {
        total += i;
    }
    println!("0..4 total {total}");
    let mut total2 = 0;
    for i in 0..=3 {
        total2 += i;
    }
    println!("0..=3 total {total2}");

    let mut hits = 0;
    'outer: for i in 0..10 {
        for j in 0..10 {
            if i * j > 50 {
                hits += 1;
                break 'outer;
            }
        }
    }
    println!("labelled break after hits {hits}");
    let _never = forever;
    println!("forever has type fn() -> ! (not called)");
}
```

## Worked example 2: the trace
<!-- bite: a0ee457c-6395-4cf1-a12a-96a02fbed53b -->

```text
add 5
x 5, y zero, z 9, w 20
v 7, describe small
0..4 total 6
0..=3 total 6
labelled break after hits 1
forever has type fn() -> ! (not called)
```

Each expression landed where a statement would have left a hole: `x` took the `5` arm, `y` matched `0`, the block ended at $3 \times 3 = 9$ with no semicolon, and the `loop` handed back $10 \times 2 = 20$ at its `break`. The never-type arm never ran: `maybe` held `Some(7)`, so `v` is $7$, and the `panic!` arm merely had to *type-check* as an `i32`, which `!` coercion grants. Both ranges total $0 + 1 + 2 + 3 = 6$, the exclusive `0..4` visiting the same four values as the inclusive `0..=3`. The labelled break fired once, at $i = 6$ and $j = 9$ where $54 > 50$ first holds, and left both loops at once; taking the reference to `forever` without calling it is what the last line reports, so nothing hangs.

## Seeing the String on the stack and heap
<!-- bite: 057452b9-7692-4b66-9dad-c55aa474305e -->

The two text types from the strings bites, pictured: the owned header with its capacity, the slice without one, and the byte count that makes indexing by character a refusal rather than a lookup.

![A String pictured as a pointer length and capacity triple on the stack pointing at the heap bytes hello with length 5 and capacity 5, beside a string slice pictured as a pointer and length only with no capacity borrowing into existing data, and the word héllo needing 6 bytes for 5 characters so a byte offset can split a character](images/rust-string-anatomy.svg)

## Worked example 3: strings owned and borrowed
<!-- bite: 50d5c710-3a28-4759-af08-51606b5ce750 -->

Save as `bill-experiments/strings_check.rs` and run it from `bill-experiments/`:

```rust
fn greet(name: &str) -> String {
    format!("Hello, {name}!")
}

fn main() {
    let literal: &str = "hello";
    let mut owned: String = String::from("hello");
    owned.push_str(" world");
    println!("literal {literal}");
    println!("owned {owned}");

    let slice: &str = &owned;
    let again: String = slice.to_string();
    println!("slice {slice}, again {again}");
    println!("greet {}", greet("Ada"));
    println!("greet owned {}", greet(&owned));

    let s = String::from("héllo");
    println!("bytes len {}", s.len());
    println!("chars {}", s.chars().count());
    println!("second char {:?}", s.chars().nth(1));
    println!("bytes 0..3 {}", &s[0..3]);
}
```

## Worked example 3: the trace
<!-- bite: cdd9723b-9238-4349-80b0-3e7ad2deadc5 -->

```text
literal hello
owned hello world
slice hello world, again hello world
greet Hello, Ada!
greet owned Hello, hello world!
bytes len 6
chars 5
second char Some('é')
bytes 0..3 hé
```

One `greet` function, two kinds of caller: a literal works, and `&owned` works, because a `String` dereferences to `&str` where a slice is wanted — the parameter advice from the strings bite, observed. The `héllo` rows are the UTF-8 lesson in four lines: $6$ bytes, $5$ characters, the second character is `é` reached by scanning with `chars().nth(1)`, and the byte slice `0..3` gives `hé` because byte $3$ is exactly the end of the two-byte `é`.

## Worked example 4: two refusals and a panic, on purpose
<!-- bite: 1ca82693-6968-4c7e-ba66-ca336bcf91f3 -->

Three complete programs here, each labelled with what it must do. First, an **intentional failure** (it must not compile) — indexing text by integer:

```rust
fn main() {
    let s = String::from("héllo");
    let c = s[0];
    println!("{c}");
}
```

```text
error[E0277]: the type `str` cannot be indexed by `{integer}`
  |
3 |     let c = s[0];
  |               ^ string indices are ranges of `usize`
  = help: the trait `SliceIndex<str>` is not implemented for `{integer}`
```

## Worked example 4: two refusals, continued
<!-- bite: 70439678-b273-4451-bb78-059cc7a9c932 -->

Second, the conversion the types bite refused, also an **intentional failure** (it must not compile), with the compiler's suggested fix in its output:

```rust
fn main() {
    let a: i32 = 5;
    let b: i64 = a;
    println!("{b}");
}
```

```text
error[E0308]: mismatched types
  |
3 |     let b: i64 = a;
  |            ---   ^ expected `i64`, found `i32`
help: you can convert an `i32` to an `i64`
  |
3 |     let b: i64 = a.into();
```

## Worked example 4: the panic, on purpose
<!-- bite: f50d3137-3c8b-4138-99fa-04cfaf07dc4e -->

Third, a program that compiles and then **panics at runtime on purpose** — an intentional runtime failure, splitting the `é` with an end byte of $2$:

```rust
fn main() {
    let s = String::from("héllo");
    let part = &s[0..2];
    println!("{part}");
}
```

```text
thread 'main' panicked at src/main.rs:3:18:
end byte index 2 is not a char boundary; it is inside 'é' (bytes 1..3 of string)
```

The thread identifier and source path in that panic line vary by run and file; the message about the boundary is the claim. Indexing refuses at compile time, slicing a split character refuses at runtime, and counting characters refuses to be $O(1)$ at all — three faces of the same variable-width reality.

## The Rust in this lesson
<!-- bite: 4d9ca953-8007-4b20-8ce3-7bf024b1ff81 -->

1. **Bindings**: `let` immutable by default, `let mut` where a value changes, `const` with a required type inlined everywhere, `static` at one fixed address.
2. **Shadowing**: A fresh `let` replaces a name and may change its type — the parse-and-rebind pattern that mutation cannot express.
3. **Types**: Signed and unsigned integers with `i32` and `f64` as defaults, `usize` from indexing and `.len()`, `bool`, and `char` as four bytes holding one Unicode scalar.
4. **Overflow said out loud**: `checked_add`, `saturating_add`, `wrapping_add` and `overflowing_add`, against a debug-panic and release-wrap default you did not ask for.
5. **Explicit conversion**: No implicit conversion anywhere; `into`/`from`/`try_into` over the truncating `as` cast.
6. **Compound types**: Tuples with destructuring and `.0` fields, fixed-size arrays with the size in the type, borrowed slices, and the zero-size unit type `()`.
## The Rust in this lesson: continued
<!-- bite: f0b2e59c-4c3a-4760-8d56-d8576c575f26 -->

7. **Expressions as values**: `if`, `match`, blocks and `loop` all return values; both `if` arms must agree in type, with no truthiness anywhere.
8. **The never type**: `!` for code that cannot return, coerced into any arm that needs a value — `panic!` included.
9. **Control flow**: Brace-mandatory `if` with no parentheses, exclusive and inclusive ranges, `for` that borrows with `&` or moves without it, and labelled loop breaks.
10. **Two text types**: `&str` borrowed and two words wide, `String` owned, growable and three words wide; take `&str`, return `String`.
11. **UTF-8 honesty**: Byte lengths, character scans, no integer indexing, and byte slices that panic when they split a character.
12. **Docs as tests**: `///` for the next item and `//!` for the enclosing module, with library doctest blocks run by `cargo test`.

## Common pitfalls and traps
<!-- bite: d2fa7a9c-ca02-4a54-b7b0-d08d42031df4 -->

1. **Confusing shadowing with mutation.** Shadowing pins a new binding that may change type; mutation edits one binding whose type never changes. If you find yourself naming `input_str` and `input_num`, you wanted the shadow.
2. **Expecting the old binding to survive a shadow.** After `let spaces = spaces.len();` the text is gone from that name. Keep the old value under its own name if you still need it.
3. **Reaching for `as` to convert.** `300u32 as u8` silently truncates to $44$. `into`, `from` and `try_into` say whether the conversion can fail; `as` says nothing.
4. **Doing plain `+` on values that might overflow, in release.** Debug builds panic, release builds wrap, and neither is the behaviour you meant. Ask for checked, saturating, wrapping or overflowing by name.
## Common pitfalls and traps: continued
<!-- bite: a3431453-bbfd-4632-8249-f39b3217c5b6 -->

5. **Treating `len()` as a character count.** On `"héllo"` it answers $6$, the byte count. Characters are a scan with `chars()`, and indexing text by integer does not compile at all.
6. **Slicing text at a byte offset you fronted.** Range ends must land on character boundaries or the program panics at runtime, as worked example 4 shows. Find boundaries with `char_indices` or pattern searches when the text is not ASCII you control.
7. **Writing `if (cond)` from C habit, or `if 1` from Python habit.** Parentheses are not wanted and braces are mandatory, and there is no truthiness: the condition must be a `bool`.
8. **Forgetting which loop a `break` leaves.** In nested loops `break` exits the innermost one. Name the loop with a label when the outer exit is the one you mean.

## Check your understanding
<!-- bite: b08728cc-4a78-4291-bde8-0f7a215807f6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="490bcb4d" -->
   Which statement about shadowing is correct?

   - [ ] Shadowing edits the existing value in place, like mutation
   - [x] Shadowing declares a new binding over the old name, and the type may change
   - [ ] Shadowing is an error unless the first binding was declared `mut`

   <details><summary>Answer</summary>

   Shadowing is a fresh `let` under the same name. Because it is a new binding, its type may differ — text shadowed by its own length is the lesson's example — which mutation can never do.

   </details>

2. <!-- q: exact id="23834a4b" answer="44" -->
   `200u8` plus `100u8` through `wrapping_add`. Type the result.

   <details><summary>Answer</summary>

   $44$. The true sum is $300$, and wrapping modulo $256$ keeps $300 - 256 = 44$. The same $44$ appears from `overflowing_add` and from the truncating cast, which is why the named operations are preferred.

   </details>

3. <!-- q: gap id="78e552b1" answers="immutable" -->
   A binding declared with plain `let` and no `mut` is ___ by default, and must be shadowed or declared `mut` to change.

   <details><summary>Answer</summary>

   Immutable. The compiler needs to know what can change before borrowing rules apply, so mutability is opt-in at the declaration.

   </details>

4. <!-- q: mcq id="7c179539" -->
   On `"héllo"`, which count does `s.len()` return?

   - [ ] $5$, one per character
   - [x] $6$, one per byte, because `é` takes two UTF-8 bytes
   - [ ] It fails to compile, because the text is not ASCII

   <details><summary>Answer</summary>

   $6$ bytes. `len()` counts bytes; characters are counted by scanning with `chars().count()`, which returned $5$ in the worked example.

   </details>

5. <!-- q: exact id="06c0adad" answer="const" accept="const|a const" -->
   You need a compile-time portion limit whose value should be copied to each use site, with no need for one fixed address. Which declaration keyword fits: `const` or `static`? Type the word.

   <details><summary>Answer</summary>

   `const`. It is inlined everywhere it is used and requires its type to be written. `static` exists for the rarer case where one fixed address is the point.

   </details>

6. <!-- q: open id="ae931234" -->
   Why is `&str` the more general parameter type than `&String`, in your own words?

   <details><summary>Answer</summary>

   Model answer: a `&str` parameter accepts a string literal, a slice of text, and a borrowed `String` through dereferencing, so one signature serves every caller. A `&String` parameter refuses the literal and the slice, narrowing the function for no benefit — which is why the standard advice is take `&str`, return an owned `String`.

   </details>

## Check your understanding: worked problems
<!-- bite: e7a6d73f-1567-40a1-97f9-6d7eab75c061 -->

1. <!-- q: exact id="2802e430" answer="None" accept="none" -->
   `let a: u8 = 200; let b: u8 = 100;` then `a.checked_add(b)`. Type what the call returns.

   <details><summary>Answer</summary>

   `None`. The sum $200 + 100 = 300$ exceeds the `u8` maximum of $255$, and `checked_add` reports that as `None` instead of producing a value.

   </details>

2. <!-- q: exact id="337c493a" answer="6" -->
   The string `"wörld"` is counted with `.len()`. Type the byte count.

   <details><summary>Answer</summary>

   $6$. The letters `w`, `r`, `l`, `d` take one byte each and `ö` takes two UTF-8 bytes: $4 + 2 = 6$ bytes for $5$ characters.

   </details>

3. <!-- q: exact id="66d6bf88" answer="2 3" accept="2,3|[2, 3]" -->
   `let arr: [i32; 5] = [1, 2, 3, 4, 5];` then `let slice: &[i32] = &arr[1..3];`. Type the slice contents, space-separated.

   <details><summary>Answer</summary>

   $2$ and $3$. The range $1..3$ is exclusive at the end, so it covers indices $1$ and $2$ of the array: the values $2$ and $3$.

   </details>

4. <!-- q: open id="db548d4f" -->
   `&s[0..1]` and `&s[0..2]` are both written against `s = String::from("héllo")`. One is legal and one panics. Say which is which, and why, counting bytes one at a time.

   <details><summary>Answer</summary>

   Model answer: `0..1` is legal and gives `"h"`, because byte $1$ is the boundary between the one-byte `h` and `é`. `0..2` panics, because byte $2$ falls inside `é`, which occupies bytes $1$ and $2$ of the six-byte string. A slice end must land on a character boundary.

   </details>

## Practice — independent task
<!-- bite: 533b0e63-2023-4305-9fea-2e0aecaf5f0d -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. In `bill-experiments/predict_overflow.rs`, predict in a comment the result of each of the four overflow operations on `250u8` plus `10u8`, then print all four and compare.
2. In the `bill/` program, extend the counting loop to also print a `match` description of the portion count — zero, small, or large — using a `match` expression assigned to a binding.
3. Count the bytes and characters of `"jollof"` and of `"héllo"` in `bill-experiments/text_counts.rs`, and print the second character of each by scanning. Predict the second character of `"héllo"` in a comment before running.
4. Change one range end in a copy of the strings experiment to split the `é`, run it, read the panic message, and fix the range back onto a boundary.

**Done when** all four overflow predictions match the printed results, the bill program prints its match description, both text counts match your predictions, and the split-character panic has been seen and repaired.

## Your project so far
<!-- bite: 3c4afbc7-03cf-4f9c-92a3-1890c684367a -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 02: counts an order — shadowed parse, multiplied total, borrowed first word
bill-experiments/
├── bindings_types.rs           ← lesson 02 worked example 1: shadowing, overflow four ways, conversions, compound types
├── expressions.rs              ← lesson 02 worked example 2: if, match, block and loop as values, ranges, labelled break
└── strings_check.rs            ← lesson 02 worked example 3: owned String, borrowed slice, greet, UTF-8 counts
```

## Tradeoffs, limits and extensions
<!-- bite: ac032d84-c70d-45b9-b16c-3539f0a09caa -->

The fundamentals bargain is explicitness everywhere: types written where other languages infer them, overflow behaviour named instead of inherited, conversions spelled instead of coerced, and text split into a two-word borrow and a three-word owner so slicing and growing never pretend to be the same operation. The cost shows up as ceremony — `usize` conversions, `chars()` scans, `mut` written only where change is real — and it buys the compiler the information the next three lessons spend: it cannot check ownership over values whose mutability it had to guess. The `for` loop that moves its collection was left standing in a fragment above on purpose; enforcing what that move means is the whole next lesson.

## Before moving on
<!-- bite: 65c9b254-2baa-417f-8c4f-86faf47395ed -->

The pieces are in place: bindings you can shadow, overflow you must name, expressions that hand back values, control flow with labelled exits, and text in its two honest shapes with byte counts you can predict. One question was deliberately left audible in every fragment: when a value moves — into another binding, into a function, out of a loop — who owns it afterwards, and who is allowed to use it? That mechanism is next, and everything after it assumes it.

**Next:** [[languages/03-rust/03-ownership|03 — Ownership]]. The three rules, move semantics, `Copy`, `Drop` and partial moves, proved on the same `bill/` program.

## Related
<!-- bite: 6cb7c52f-f0db-4647-9dd2-05b8810eb44c -->
- [[languages/03-rust/03-ownership|Ownership]] — why `for item in collection` consumes it
- [[languages/03-rust/06-structs-enums-and-pattern-matching|Structs, Enums and Pattern Matching]] — where `match` gets serious
- [[languages/02-go/02-language-fundamentals|Go: Language Fundamentals]] — the same ground, different trade-offs
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: f54dc90d-a064-4f2c-b2bc-bb3b709d6ec5 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 02 `bill/` program built by cargo printed the jollof greeting, the large-order label at 5 portions, the 15000-cent total and the counted 5; `bindings_types.rs` (overflow four ways on 200 plus 100: None, 255, 44, and 44 with the overflow flag true), `expressions.rs` (the loop returning 20, both ranges totalling 6, the labelled break firing once) and `strings_check.rs` (byte length 6 and character count 5 on héllo) all printed exactly as traced. The intentional failures failed as quoted: E0277 for integer indexing into a string, E0308 for the implicit i64 conversion, and a runtime panic for the byte slice 0..2 splitting the é — where the original snippet's 0..1 is valid on that string, corrected in the text. The doctest shape in the comments bite is a fragment shown for library code; no doctest was claimed for the binary crate here.
- **Level:** Beginner. **Covers:** bindings, the type system, expressions-as-values, and the control flow you use before ownership makes sense.
