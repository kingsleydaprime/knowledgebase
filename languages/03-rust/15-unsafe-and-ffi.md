---
id: 00ba724f-71cf-4dd8-b9b1-414206052934
---

# Unsafe and FFI

**Unsafe Rust is Rust with five extra powers switched on inside a block you must justify; FFI is calling code written in another language, usually C, across that same boundary.**

## Before you start
<!-- bite: 0b6c4a8b-b515-428c-bcde-7748687d8797 -->

You need smart pointers and what they hide from [[languages/03-rust/12-smart-pointers-and-interior-mutability|12 — Smart Pointers and Interior Mutability]], the `Send`/`Sync` boundary from [[languages/03-rust/13-concurrency|13 — Concurrency]], and `Pin` from [[languages/03-rust/14-async-and-tokio|14 — Async and Tokio]]. You should be able to say what a `Box<T>` promises on the outside and what it must be doing underneath. This lesson opens that floor: the raw pointer underneath the smart pointer, the promise every `unsafe` block makes, and the door to C.

After this lesson you will be able to:

1. Name the five things `unsafe` permits, and say what it leaves switched on.
2. Dereference a raw pointer inside a justified `unsafe` block and write a `# Safety` contract for your own `unsafe fn`.
3. Wrap raw operations in a small safe abstraction, with the invariant checked in safe code and the `unsafe` confined behind it.
4. Call a real C library from Rust, pass strings both ways, and export a Rust function for C to call.

## What unsafe and FFI are
<!-- bite: 9b8c4bf4-acae-497e-a052-1efb4bb203ee -->

[[languages/03-rust/14-async-and-tokio|Lesson 14]] ended by naming the floor under everything so far: the `unsafe` contracts inside every smart pointer, and the raw pointer the thread boundary refused to vouch for. So what is that floor made of? `unsafe` does **not** turn off the borrow checker, disable ownership, or make Rust into C. Ownership, borrowing, lifetimes and type checking all still apply. It unlocks exactly five additional abilities, listed below, and the compiler takes your word on the invariants those abilities need. FFI — the foreign function interface — is what happens when the code on the other side of one of those abilities is C: Rust hands over pointers and types, and C answers in a convention both sides must agree on exactly.

You need them for low-level work, like talking to hardware or using an old C library. This lesson shows what `unsafe` really allows, how to keep it small and safe, and how the bill's prices cross into C and back.

## Think of it like this
<!-- bite: 67844c56-ecbd-4088-8031-f4aff8bab010 -->

Think of a restaurant kitchen with a staff-only door into the cold store. Through the normal serving hatch, every order gets checked by the pass: wrong ticket, it comes back. Through the staff door, a cook can grab anything, in any quantity, with nobody checking the list — fast, and your responsibility. A good head chef holds the only key, checks every ticket at the boundary in ordinary daylight, and only then steps through the door to fetch. The cooks who eat never see the door at all.

**Where the analogy stops working.** The cold store cannot punish you for a wrong handful beyond tonight's soup. Rust can: break the promise inside `unsafe` and the result is undefined behaviour, where the optimiser has already assumed you told the truth and compiled accordingly — wrong answers, corrupted memory, or nothing visibly wrong at all. And unlike the chef, the compiler does not watch you inside the door; your `// SAFETY:` comment is the whole audit trail.

## Where we stopped
<!-- bite: 53861c5c-8a55-41ee-b684-0890ce1cf4e7 -->

`bill/src/main.rs` holds the [[languages/03-rust/14-async-and-tokio|lesson 14]] programme: the async fetches over Tokio, the joined pair, the spawned task, the selected price, and the report total — now with a raw-pointer section added at the end of this lesson, touching the price list through a bare pointer and totalling it through an `unsafe fn`. `bill-experiments/` holds every earlier experiment file, and this lesson adds a safe-abstraction programme, a five-powers programme, and a real C project.

## Terms used in this lesson
<!-- bite: 3d01122f-5df5-4e8a-ba7f-182eb7cc2f89 -->

1. **Raw pointer**: A pointer carrying no guarantees — written `*const T` for a read-only one and `*mut T` for a writable one. Creating one from a reference is safe; only dereferencing it needs `unsafe`, because that is where it can go wrong.
2. **Undefined behaviour**: What happens when an `unsafe` promise is broken. The program's behaviour is no longer anything the language specifies — the optimiser assumed the promise held and generated code on that basis, so the failure can be a crash, a silent wrong answer, or code that only breaks under optimisation.
3. **Safe abstraction**: A small module whose public functions are safe to call, with the `unsafe` confined inside and the invariants checked at the boundary in safe code. `Vec`, `String`, `Rc` and `Mutex` are all safe abstractions over `unsafe` internals.
## Terms used in this lesson: continued
<!-- bite: 9d65098a-b26a-49fc-8a3e-2529de658269 -->

4. **Unsafe function**: A function marked `unsafe fn` whose caller must uphold preconditions the function cannot check. The contract is documented under a `# Safety` heading, and calling it requires an `unsafe` block at the call site.
5. **Foreign function interface**: This is also known as **FFI**. It is the agreed boundary where Rust calls code written in another language — usually C — using that language's calling convention and types, declared in an `extern "C"` block.
6. **Boundary strings**: The two string types where Rust meets C. `CString` owns a NUL-terminated copy for handing to C, and `CStr` borrows one that C owns. Rust strings carry a length and are UTF-8; C strings are bytes ending at the first NUL.

## What `unsafe` means
<!-- bite: d5632c58-38a5-452b-aeb9-994ac1c028a8 -->

It unlocks exactly **five** additional abilities:

1. Dereference a raw pointer
2. Call an `unsafe` function or method (including any FFI function)
3. Access or modify a mutable `static`
4. Implement an `unsafe` trait (`Send`, `Sync`)
5. Access fields of a `union`

That's the complete list. Everything else about the language is unchanged. What `unsafe` really means is: **"I have personally verified the invariants the compiler can't."** It's a promise to the compiler, and the compiler takes you at your word.

## Seeing the five powers
<!-- bite: 049ecb88-1a8a-4c7e-ad22-bebf0dfa4c2c -->

The five powers pictured against everything that stays checked — ownership, borrowing, lifetimes and types never switch off:

![The five powers unsafe permits pictured as dereferencing a raw pointer, calling an unsafe function including FFI calls, touching a mutable static, implementing an unsafe trait and reading a union field, with ownership borrowing lifetimes and type checking shown still enforced around all five](images/rust-unsafe-five.svg)

## Undefined behaviour
<!-- bite: 49a36d44-013d-43cf-ad04-ae6b08ada81b -->

Breaking the promise gives you **undefined behaviour** — and Rust's UB is as unforgiving as C's. Not "a crash", but "the optimiser assumed this couldn't happen and generated code accordingly."

The rules you must uphold in `unsafe`:

- No dangling or unaligned pointer dereferences
- No aliasing violations — you cannot have a `&mut T` alongside any other live reference to the same data, even created through raw pointers
- No data races
- No invalid values — a `bool` that isn't 0 or 1, an out-of-range enum discriminant, an uninitialised reference
- No breaking the invariants of safe abstractions you're building on

The aliasing rule is the one that catches experienced C programmers. Rust's optimiser relies on `&mut T` being genuinely unique far more aggressively than a C compiler relies on `restrict`.

## The safe-abstraction pattern
<!-- bite: aeae399b-b8f9-45fc-b414-63163e45a12a -->

Idiomatic Rust doesn't spread `unsafe` around. It confines it inside a small, audited module and exposes a **safe API** whose invariants are checked at the boundary:

```rust
// fragment — the shape of the pattern. The runnable version is worked example 1.
pub fn split_at_mut(slice: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
    let len = slice.len();
    let ptr = slice.as_mut_ptr();
    assert!(mid <= len);                      // the invariant, checked in SAFE code

    unsafe {
        (
            slice::from_raw_parts_mut(ptr, mid),
            slice::from_raw_parts_mut(ptr.add(mid), len - mid),
        )
    }
}
```

## The safe-abstraction pattern: the argument
<!-- bite: bbfe7363-e599-456b-9855-bd0af6d71cac -->

Why the assert earns the block. Two `&mut` into one slice is something the borrow checker cannot prove is disjoint. The `assert!` establishes it, the `unsafe` block acts on it, and callers never see any of it. This exact function is in the standard library.

That's the whole model: `Vec`, `String`, `Rc`, `Mutex` and the rest are all safe abstractions over `unsafe` internals. **The point of `unsafe` isn't to write unsafe code — it's to build safe things the compiler couldn't have verified.**

## The safe-abstraction pattern: the comment
<!-- bite: 3a487bde-949c-4387-b95f-71e20b4088a8 -->

The comment is part of the pattern, not decoration on it. By convention, every `unsafe` block carries a `// SAFETY:` comment explaining why it's sound. Clippy can enforce this (`clippy::undocumented_unsafe_blocks`).

```rust
// fragment — the comment convention, on the block worked example 1 runs whole.
// SAFETY: mid <= len is asserted above, so both ranges are in bounds and disjoint.
unsafe { /* ... */ }
```

## `unsafe fn`
<!-- bite: ffdb297f-dbbf-4aa7-82ea-c3f94cf41827 -->

```rust
// fragment — the contract shape. A runnable version is in worked example 1.
/// # Safety
/// `ptr` must be valid, aligned, and point to `len` initialised elements.
pub unsafe fn from_parts(ptr: *const u8, len: usize) -> &'static [u8] { }
```

Marking a function `unsafe` means **the caller** must uphold preconditions the function can't check. Document them under a `# Safety` heading — that's the universal convention and rustdoc renders it. The function body may still use safe checks internally; `unsafe` on the signature only moves the stated preconditions to the caller.

## Calling C from Rust
<!-- bite: d3929913-4afb-428a-94e4-e28957651d2d -->

```rust
// fragment — the classic spelling for a system library. Not run in this lesson;
// worked example 3 links a small C library of our own instead.
#[link(name = "m")]
extern "C" {
    fn sqrt(x: f64) -> f64;
    fn abs(input: i32) -> i32;
}

fn main() {
    let r = unsafe { sqrt(4.0) };
}
```

Every FFI call is `unsafe` — the compiler has no idea what C will do with the pointers you hand it. The `extern "C"` block declares names, signatures and the C calling convention; the `unsafe` at each call site is you promising the pointers and lengths you passed are what C expects.

Exposing Rust to C is the reverse, run whole in worked example 4:

```rust
// fragment — the shape. Worked example 4 builds and links the real thing.
#[no_mangle]                                   // keep the symbol name
pub extern "C" fn add(a: i32, b: i32) -> i32 { a + b }
```

## Calling C: strings, types and layout
<!-- bite: 60c820e4-0cb4-411a-8455-97e25fc36756 -->

```rust
// fragments — the two directions. Worked example 3 runs both spellings whole.
use std::ffi::{CStr, CString};
use std::os::raw::{c_char, c_int, c_void};

// Rust String → C string
let c = CString::new("hello").unwrap();       // adds the NUL; errors on interior NULs
unsafe { c_function(c.as_ptr()); }

// C string → Rust
let s = unsafe { CStr::from_ptr(ptr) }.to_str().unwrap();
```

The mismatch to keep in mind: **Rust strings are UTF-8 with a length; C strings are NUL-terminated bytes.** `CString` owns and adds the NUL, `CStr` borrows. Converting back can fail on invalid UTF-8, which is why `to_str()` returns a `Result`. The C integer types have their own names in `std::os::raw`, spelled with a c prefix — because C's `long` is not the same width on every platform, and the FFI declaration must match the C side exactly.

## Calling C: layout
<!-- bite: 944b62ce-13f3-4eb2-b038-2fee5a772bd1 -->

Struct layout needs its own agreement. `#[repr(C)]` guarantees C-compatible struct layout — Rust reorders fields for packing by default:

```rust
// fragment — the layout guarantee. Not run; no C struct crosses in this lesson.
#[repr(C)]
struct Point { x: f64, y: f64 }
```

## Calling C: ownership and tooling
<!-- bite: 77d68630-9251-47f2-8711-8837f9e7509e -->

**Ownership across the boundary is the hard part.** Who frees what? A pointer Rust hands to C must not be dropped while C holds it (`std::mem::forget` or `Box::into_raw`), and memory C allocated must be freed by C's `free`, not Rust's allocator.

```rust
// fragment — handing ownership over, and taking it back. Not run in this lesson.
let boxed = Box::new(data);
let ptr = Box::into_raw(boxed);        // Rust forgets it; C now owns it
// later, to reclaim:
let boxed = unsafe { Box::from_raw(ptr) };   // Rust owns it again; drops normally
```

## Calling C: tooling
<!-- bite: 952a1326-7cf9-4edf-8c65-402790477b75 -->

The tooling that writes these declarations for you, in the standard shape:

```bash
# fragments — the standard spelling. Neither tool was available offline on
# the machine this lesson was run on, so no generated output is claimed here.
cargo add bindgen --build      # generate Rust bindings FROM C headers
cargo add cbindgen --build     # generate C headers FROM Rust
```

Nobody transcribes headers by hand. `bindgen` in a `build.rs` is the standard approach, and it's how `-sys` crates work — the convention being a `foo-sys` crate with raw bindings plus a `foo` crate with a safe wrapper over it. Worked example 3 shows the hand-declared version in full, because with three small functions the declaration is shorter than the tooling.

## The bill program now touches raw parts
<!-- bite: 5bd0cba0-777a-4c7e-a343-29afe672e287 -->

The manifest is unchanged from [[languages/03-rust/14-async-and-tokio|lesson 14]] — `tokio = { version = "1", features = ["full"] }`. Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. The async report is [[languages/03-rust/14-async-and-tokio|lesson 14]]'s; the last lines are this lesson's addition: a price list touched through a raw pointer, and totalled through an `unsafe fn` whose contract the call site has just made true.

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

/// # Safety
/// `ptr` must point to at least `len` initialised `i32` values that stay
/// alive and unmoved for the whole call.
unsafe fn total_from_raw(ptr: *const i32, len: usize) -> i32 {
    let mut total = 0;
    for i in 0..len {
        // SAFETY: the caller guarantees `ptr.add(i)` is in bounds for every
        // i in 0..len, per this function's Safety contract.
        total += unsafe { *ptr.add(i) };
    }
    total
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

    let mut prices = vec![1500, 900, 800, 700];
    let ptr = prices.as_mut_ptr();

    // SAFETY: index 2 is inside the live `prices` allocation, which is
    // still owned by this function and holds an initialised i32 there.
    unsafe { *ptr.add(2) = 750 };
    println!("raw prices {prices:?}");

    // SAFETY: `prices` is alive, unmoved, and holds `prices.len()`
    // initialised i32 values, which is exactly the contract above.
    let raw_total = unsafe { total_from_raw(prices.as_ptr(), prices.len()) };
    println!("raw total {raw_total}");
}
```

**Done when** the async trace ends as it did in [[languages/03-rust/14-async-and-tokio|lesson 14]] with the report total at $3900$, and the raw lines then show the price list with yam rewritten to $750$ through the pointer and a raw total of $3850$ from the `unsafe fn`.

## Worked example 1: the safe abstraction, whole
<!-- bite: e21c0844-2078-44ef-83f7-d995f519577a -->

Save as `bill-experiments/split_check.rs` and run it from `bill-experiments/` with `rustc --edition 2021 split_check.rs && ./split_check`. One safe function built on raw parts, one `unsafe fn` with its contract written down, and a `main` that discharges the contract out loud:

```rust
use std::slice;

pub fn split_prices_mut(slice: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
    let len = slice.len();
    assert!(mid <= len, "mid {mid} out of range for len {len}");
    let ptr = slice.as_mut_ptr();

    // SAFETY: mid <= len is asserted above, so both ranges are in bounds
    // and disjoint, and together they cover exactly the input slice.
    unsafe {
        (
            slice::from_raw_parts_mut(ptr, mid),
            slice::from_raw_parts_mut(ptr.add(mid), len - mid),
        )
    }
}

/// # Safety
/// `ptr` must point to at least `len` initialised `i32` values that stay
/// alive and unmoved for the whole call.
pub unsafe fn total_from_raw(ptr: *const i32, len: usize) -> i32 {
    let mut total = 0;
    for i in 0..len {
        // SAFETY: the caller guarantees `ptr.add(i)` is in bounds for every
        // i in 0..len, per this function's Safety contract.
        total += unsafe { *ptr.add(i) };
    }
    total
}

fn main() {
    let mut prices = vec![1500, 900, 800, 700];
    let (first, rest) = split_prices_mut(&mut prices, 2);
    println!("first half {first:?}");
    rest[0] = 850;
    println!("rest half {rest:?}");

    // SAFETY: `prices` is alive, unmoved, and holds `prices.len()`
    // initialised i32 values, which is exactly the contract above.
    let total = unsafe { total_from_raw(prices.as_ptr(), prices.len()) };
    println!("total from raw {total}");
    println!("total from slice {}", prices.iter().sum::<i32>());
}
```

## Worked example 1: the trace
<!-- bite: cce9741f-07ca-418d-bed0-ef881a89e048 -->

```text
first half [1500, 900]
rest half [850, 700]
total from raw 3950
total from slice 3950
```

Read it as the pattern's diary. The split is the operation the borrow checker cannot prove disjoint, made safe by the `assert!` before the block and the `// SAFETY:` comment inside it. Writing $850$ through `rest[0]` is ordinary safe indexing on the returned half. The raw total and the slice total then agree at $3950$ — $1500 + 900 + 850 + 700$ — because the contract the `unsafe fn` demanded is exactly what the call site had in hand. Callers of `split_prices_mut` discharged nothing and saw no `unsafe` at all; that invisibility is the point.

## Worked example 2: the other three powers
<!-- bite: 9456e932-64c3-4281-a315-ff193cf22a20 -->

Save as `bill-experiments/five_more.rs` and run it from `bill-experiments/` with `rustc --edition 2021 five_more.rs && ./five_more`. The raw dereference and the `unsafe fn` call were power $1$ and $2$ in the bill programme and worked example 1; this programme runs the remaining three — mutable `static`, unsafe trait, union field — in one small file:

```rust
static mut SERVED: i32 = 0;

#[allow(dead_code)]
union Price {
    as_int: i32,
    as_float: f32,
}

unsafe trait KitchenTagged {
    fn keeper_name(&self) -> &'static str;
}

struct BillCounter;

unsafe impl KitchenTagged for BillCounter {
    fn keeper_name(&self) -> &'static str {
        "the bill counter"
    }
}

fn main() {
    // Permission 3: access a mutable static.
    // SAFETY: this programme is single-threaded and SERVED is only touched here.
    let served = unsafe {
        SERVED += 1;
        SERVED += 1;
        SERVED
    };
    println!("served count {served}");

    // Permission 5: access a field of a union.
    let price = Price { as_int: 1500 };
    // SAFETY: the active field read back is `as_int`, the one just written.
    let value = unsafe { price.as_int };
    println!("union price as int {value}");

    // Permission 4: implement an unsafe trait. The unsafe impl is the
    // programmer's promise that the type really satisfies the trait's rules.
    let counter = BillCounter;
    println!("tagged: {}", counter.keeper_name());
}
```

## Worked example 2: the reading
<!-- bite: d6003e97-0be1-468f-9ed4-cfc847ebcfed -->

The three powers, printed in the order the programme touched them:

```text
served count 2
union price as int 1500
tagged: the bill counter
```

Each power is visibly fenced. The static is touched only inside its block, and copied out before printing so no shared reference to a mutable static is ever formed. The union is read back through the field that was written — reading the other field would be the promise broken. And the `unsafe impl` is the compiler asking a human question: are you sure this type satisfies the trait's rules? For `Send` and `Sync` that question is about threads; here it is a teaching trait, and the shape is identical.

## Worked example 3: calling real C
<!-- bite: e311259a-0400-4ee8-b0eb-0bd43926a8ed -->

This one needs a project and a C compiler. The machine this lesson was run on has one: `cc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`. Create `bill-experiments/bill-ffi/` with `src/`, and save these four files. `Cargo.toml` first — no dependencies at all:

```toml
[package]
name = "bill-ffi"
version = "0.1.0"
edition = "2021"
```

The C side, `bill_pricing.c` — a total, an in-place doubling, and a price lookup by dish name:

```c
#include <string.h>

long bill_total(const long *prices, int count) {
    long total = 0;
    for (int i = 0; i < count; i++) {
        total += prices[i];
    }
    return total;
}

void bill_double(long *prices, int count) {
    for (int i = 0; i < count; i++) {
        prices[i] *= 2;
    }
}

long bill_price_for(const char *dish) {
    if (strcmp(dish, "jollof") == 0) return 1500;
    if (strcmp(dish, "beans") == 0) return 900;
    if (strcmp(dish, "yam") == 0) return 800;
    if (strcmp(dish, "salad") == 0) return 700;
    return -1;
}
```

The build script compiles it with `cc` and archives it into a static library Rust links:

```rust
use std::process::Command;

fn main() {
    println!("cargo:rerun-if-changed=bill_pricing.c");
    let out = std::env::var("OUT_DIR").unwrap();
    let obj = format!("{out}/bill_pricing.o");
    let lib = format!("{out}/libbill_pricing.a");

    let status = Command::new("cc")
        .args(["-fPIC", "-c", "bill_pricing.c", "-o", &obj])
        .status()
        .unwrap();
    assert!(status.success(), "cc failed to compile bill_pricing.c");

    let status = Command::new("ar")
        .args(["rcs", &lib, &obj])
        .status()
        .unwrap();
    assert!(status.success(), "ar failed to archive bill_pricing.o");

    println!("cargo:rustc-link-search=native={out}");
    println!("cargo:rustc-link-lib=static=bill_pricing");
}
```

The `-fPIC` flag is load-bearing: without position-independent code the linker refuses the object with a relocation error, which is the first failure this programme produced before the flag went in. Then `src/main.rs`, where every crossing is fenced with its reason:

```rust
use std::ffi::CString;
use std::os::raw::{c_char, c_int, c_long};

extern "C" {
    fn bill_total(prices: *const c_long, count: c_int) -> c_long;
    fn bill_double(prices: *mut c_long, count: c_int);
    fn bill_price_for(dish: *const c_char) -> c_long;
}

#[no_mangle]
pub extern "C" fn bill_tip(amount: c_long, percent: c_long) -> c_long {
    amount * percent / 100
}

fn main() {
    let mut prices: Vec<c_long> = vec![1500, 900, 800, 700];

    // SAFETY: `prices` is alive and holds four c_long values; C only reads
    // the first `count` of them and keeps no copy of the pointer.
    let total = unsafe { bill_total(prices.as_ptr(), prices.len() as c_int) };
    println!("C total {total}");

    // SAFETY: same live allocation, and the C writes stay inside the
    // four elements Rust passed in.
    unsafe { bill_double(prices.as_mut_ptr(), prices.len() as c_int) };
    println!("doubled in C {prices:?}");

    for dish in ["jollof", "pizza"] {
        let c_dish = CString::new(dish).unwrap();
        // SAFETY: `c_dish` lives until after the call and its bytes are
        // NUL-terminated, which is the C string this function expects.
        let price = unsafe { bill_price_for(c_dish.as_ptr()) };
        println!("C price for {dish} {price}");
    }

    println!("tip from Rust export {}", bill_tip(3900, 10));
}
```

## Worked example 3: running it
<!-- bite: 7350bed4-3c85-4c73-b167-7671779307ab -->

Run `cargo run` from inside `bill-experiments/bill-ffi/`. The build script runs `cc` for you; the link then pulls the archive in:

```text
C total 3900
doubled in C [3000, 1800, 1600, 1400]
C price for jollof 1500
C price for pizza -1
tip from Rust export 390
```

Every line is the C side answering. The total is the same $3900$ the Rust side computes, now summed in C. The doubling happened inside `bill_double`: Rust passed a mutable pointer and C wrote through it, then Rust printed its own vector and saw C's edits. The string lines show the `CString` spelling earning its keep — `CString::new` guarantees the NUL terminator C reads to, and an unknown dish comes back as $-1$ rather than a Rust error, because C has no `Result`. The last line calls this crate's own `#[no_mangle]` export; the next worked example proves that symbol from the other side.
## Worked example 4: C calling Rust
<!-- bite: 8b0ece09-4c8a-4b6b-b480-87181ed157f8 -->

Create `bill-experiments/bill-export/` with `src/`. Its whole library is one exported function:

```toml
[package]
name = "bill-export"
version = "0.1.0"
edition = "2021"

[lib]
crate-type = ["staticlib"]
```

```rust
#[no_mangle]
pub extern "C" fn bill_tip(amount: i64, percent: i64) -> i64 {
    amount * percent / 100
}
```

Save this as `bill-export/src/lib.rs` (the manifest above as `bill-export/Cargo.toml`), save the driver as `bill-export/driver.c`:

```c
#include <stdio.h>

long bill_tip(long amount, long percent);

int main(void) {
    printf("C driver got tip %ld\n", bill_tip(3900, 10));
    return 0;
}
```

Build the static library, then link the C driver against it:

```bash
cargo build --release          # from inside bill-export/
cc driver.c -Ltarget/release -lbill_export -lpthread -ldl -lm -o driver
./driver
```

```text
C driver got tip 390
```

The C driver has never seen Rust source — it declared `bill_tip` by hand, the way any C program would, and linked the archive `cargo build` produced. The tip is $3900 \times 10 / 100 = 390$, computed by the Rust function. The extra link flags (`-lpthread -ldl -lm`) are the Rust runtime's own dependencies travelling with the archive; that they are needed at all is the honest price of the staticlib shape, and they are platform-specific where the `extern "C"` declaration is not.
## Worked example 5: stepping outside the block
<!-- bite: 6baf7dc2-1f87-4450-aa1b-a346cff0930d -->

Two complete programmes, each an **intentional failure** of the compile-time kind — no undefined behaviour is ever run. First, the dereference written outside any `unsafe` block. Save as `bill-experiments/deref_outside.rs` and run `rustc --edition 2021 deref_outside.rs` from `bill-experiments/`:

```rust
fn main() {
    let prices = vec![1500, 900, 800, 700];
    let ptr = prices.as_ptr();
    let first = unsafe { *ptr };
    println!("first price {first}");
    let second = *ptr.add(1);
    println!("second price {second}");
}
```

## Worked example 5: the refusal
<!-- bite: f0be0a67-e22a-47bc-85e3-a5dd5fbc1d75 -->

The compiler's answer to the bare dereference:

```text
error[E0133]: dereference of raw pointer is unsafe and requires unsafe function or block
 --> deref_outside.rs:6:18
  |
6 |     let second = *ptr.add(1);
  |                  ^^^^^^^^^^^ dereference of raw pointer
  |
  = note: raw pointers may be null, dangling or unaligned; they can violate aliasing rules and cause data races: all of these are undefined behavior
```

The first dereference, inside its block, is fine. The second steps outside and the compiler refuses at the exact expression — both the dereference and the `add` call are powers on the list, and each needs the block.

## Worked example 5: the contract call outside a block
<!-- bite: 963cbefb-9a8b-46eb-a813-99a85173f4b6 -->

Second, the `unsafe fn` called bare. Save as `bill-experiments/call_outside.rs` and run it the same way. This programme is also an **intentional failure**:

```rust
/// # Safety
/// `ptr` must point to at least `len` initialised `i32` values.
pub unsafe fn total_from_raw(ptr: *const i32, len: usize) -> i32 {
    let mut total = 0;
    for i in 0..len {
        // SAFETY: the caller guarantees the range, per the contract above.
        total += unsafe { *ptr.add(i) };
    }
    total
}

fn main() {
    let prices = vec![1500, 900, 800, 700];
    let total = total_from_raw(prices.as_ptr(), prices.len());
    println!("total {total}");
}
```

## Worked example 5: the contract refusal
<!-- bite: 3d77d21e-4a22-46f3-bbff-e956eb09eac2 -->

And its answer to the bare contract call:

```text
error[E0133]: call to unsafe function `total_from_raw` is unsafe and requires unsafe function or block
  --> call_outside.rs:14:17
   |
14 |     let total = total_from_raw(prices.as_ptr(), prices.len());
   |                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ call to unsafe function
```

## Worked example 5: reading the two refusals
<!-- bite: e60e498f-b03b-4abd-a7b9-fccdf8e7da37 -->

Both refusals are E0133, and both are the promise mechanism working as designed. The compiler is not refusing the operation — it is refusing to let the operation happen *unacknowledged*. Inside the block, the programmer worded the `// SAFETY:` comment; outside it, there is no acknowledgement to audit. That is why the fix is never "turn the check off" (there is no switch) but "write the block and say why it is sound".

**Done when** both failures have been reproduced, each bare call has been wrapped in its `unsafe` block with a `// SAFETY:` comment naming the invariant, and the safe abstraction from worked example 1 is the code you reach for instead of either.

## When `unsafe` is justified
<!-- bite: 4edccb78-3db8-494a-ba1d-a2efe6feedbb -->

- **FFI** — unavoidable
- **Building a data structure the borrow checker can't express** — intrusive lists, arenas, lock-free structures
- **A measured performance win** — skipping a bounds check in a proven-hot loop, after profiling
- **Hardware and embedded** — memory-mapped registers
- **Implementing `Send`/`Sync`** for a type whose safety you're guaranteeing manually

## When it isn't
<!-- bite: 86122957-3b74-4842-b5f3-809bd86ea751 -->

- **Getting past the borrow checker.** If you're using `unsafe` because the compiler said no, you almost certainly have the bug it was describing.
- **Assumed performance.** Bounds checks are usually elided by the optimiser already. Measure first — the win is often zero. [[languages/03-rust/18-performance-and-zero-cost|Lesson 18]] measures exactly this and finds the `prices[i]` loop and the unchecked loop tying on its workload.
- **Convenience.** `Rc<RefCell<T>>`, an arena, or a redesign is nearly always the better answer.

## Tools
<!-- bite: 69b2b49d-e508-40da-8f0d-61e2b32bcf38 -->

```bash
# fragments — listed for the workspace where unsafe is written. None of these
# was run for this lesson: they need a nightly toolchain, and only stable
# 1.96.0 is installed on the machine the programmes above were run on.
cargo +nightly miri test        # interpreter that DETECTS undefined behaviour
cargo +nightly careful test
RUSTFLAGS="-Z sanitizer=address" cargo +nightly test
cargo geiger                    # count unsafe in your dependency tree
```

**Miri is the important one.** It interprets your program and catches UB — out-of-bounds access, use-after-free, alignment violations, data races — that normal testing sails past. If you write `unsafe`, run Miri over its tests. It's slow and it will find things.

## The Rust in this lesson
<!-- bite: 2672b0e4-01cd-48ce-9c1a-41f9ebb6a95d -->

1. **`unsafe` grants exactly five powers** and switches nothing else off: dereference a raw pointer, call an `unsafe` function, touch a mutable `static`, implement an `unsafe` trait, read a union field. Ownership, borrowing and lifetimes apply inside the block exactly as outside it.
2. **The block is a promise, audited by a comment**: every `unsafe` block carries a `// SAFETY:` line saying which invariant the programmer verified, and every `unsafe fn` carries a `# Safety` section the caller must make true.
3. **Safe abstractions are the product**: the invariant is checked in safe code, the raw work confined behind it, and callers see an ordinary safe API — `split_prices_mut` in worked example 1 is the whole pattern in one function.
## The Rust in this lesson: continued
<!-- bite: 330c828a-5266-42db-88a7-c618fbb0eb9c -->

4. **FFI is a contract in two type systems**: `extern "C"` declarations name the C signatures, the c-prefixed raw types match C's widths, and `CString`/`CStr` bridge the length-counted Rust string and the NUL-terminated C string.
5. **Ownership crosses the boundary only by agreement**: who frees what is decided by the programmer, enforced by nothing on the C side, and the `-fPIC` flag in the build script is part of that agreement with the linker.
6. **Breaking the promise is undefined behaviour**: the optimiser compiled on your word, so failures are compile-time refusals when you step outside the block (E0133) and silent corruption when you lie inside it.

## Common pitfalls and traps
<!-- bite: 11defda3-59c6-477f-a8ca-bb2e091ff96b -->

1. **Using `unsafe` to win an argument with the borrow checker.** The compiler's refusal is usually the bug report. Fight it with restructuring ([[languages/03-rust/04-borrowing-and-references|lesson 04]]'s four patterns), `Rc<RefCell<T>>`, or a redesign — not a raw pointer that silences the one tool that caught the error.
2. **Writing the block without the comment.** An `unsafe` block with no `// SAFETY:` line is an unauditable promise. Six months later nobody, including its author, can tell which invariant it rested on.
3. **Leaking the pointer past the owner.** Handing C a pointer into a `Vec` that Rust then drops or reallocates is the classic FFI crash. The pointer's validity ends where the owner's does, on both sides of the boundary.
## Common pitfalls and traps: continued
<!-- bite: 04e58cac-1a22-473e-891a-fe1a6663ac61 -->

4. **Creating references from raw parts that alias.** Two `&mut` slices built from overlapping raw ranges compile cleanly and are undefined behaviour the moment both are live. The disjointness has to be proved by you, the check has to live in safe code, and the ranges must never overlap.
5. **Reading the wrong union field.** A union holds one active field at a time; reading another is the promise broken in its purest form, and the corrupted value will look plausible. Write and read through the same field, as worked example 2 does.
6. **Skipping Miri because tests pass.** Ordinary tests exercise the paths you remembered; Miri interprets the program under the abstract machine and catches the aliasing and lifetime violations you forgot. If the lesson's stable-only machine cannot run it, that is a reason to install nightly where `unsafe` is real work, not a reason the check is optional.

## Check your understanding
<!-- bite: 5790569e-65d1-4760-addb-9ab6e3812c7e -->

Try each one before you open the answer.

1. <!-- q: exact id="eb036604" answer="5" accept="5|five" -->
   Type the number of additional abilities an `unsafe` block unlocks beyond safe Rust.
   <details><summary>Answer</summary>

   $5$. Dereferencing a raw pointer, calling an `unsafe` function or method, accessing a mutable `static`, implementing an `unsafe` trait, and accessing a union field — the complete list, with ownership and borrowing still in force.

   </details>

2. <!-- q: mcq id="2c18e028" -->
   What does marking a function `unsafe fn` change?
   - [ ] The compiler stops checking ownership inside its body
   - [x] The caller must uphold preconditions the function cannot check, documented under `# Safety`, and must call it from an `unsafe` block
   - [ ] The function may ignore the borrow rules of its arguments

   <details><summary>Answer</summary>

   Only the contract moves. The body is still fully checked Rust; what changes is that the caller now owes the stated preconditions and acknowledges them with an `unsafe` block at the call site.

   </details>

3. <!-- q: gap id="0f49bb6d" answers="raw pointer" accept="raw pointer|raw-pointer" -->
   Creating a ___ from a reference is safe in Rust; only dereferencing it requires `unsafe`.
   <details><summary>Answer</summary>

   A raw pointer. `prices.as_ptr()` and `as_mut_ptr()` carry no guarantees and need no block — the danger starts at the dereference, which is exactly where the block is demanded.

   </details>

4. <!-- q: exact id="947b0c7c" answer="E0133" accept="e0133" -->
   A raw-pointer dereference is written outside any `unsafe` block in a plain `fn main`. Type the error code.
   <details><summary>Answer</summary>

   E0133, dereference of raw pointer is unsafe and requires unsafe function or block. The compiler is refusing the unacknowledged operation, not the operation itself.

   </details>

5. <!-- q: mcq id="08330e14" -->
   Why do FFI calls always sit inside `unsafe` blocks?
   - [ ] Because C functions are slower than Rust functions
   - [x] The compiler cannot know what C does with the pointers and lengths it is handed, so the caller promises they are correct
   - [ ] Because extern blocks are unstable syntax

   <details><summary>Answer</summary>

   The `extern "C"` declaration is a claim about another language's code, which the Rust compiler cannot verify. The `unsafe` block at each call is the programmer vouching that the pointers, lengths and strings match what C expects.

   </details>

6. <!-- q: open id="d8eadc56" -->
   In your own words: what is a safe abstraction over `unsafe`, and where does the invariant get checked in one?
   <details><summary>Answer</summary>

   Model answer: a small module whose public functions are safe to call, with the `unsafe` confined inside it. The invariant is checked at the boundary in safe code — the `assert!(mid <= len)` in `split_prices_mut` — and the `// SAFETY:` comment inside records why the confined block is sound. Callers never see `unsafe` and can break nothing by using the API incorrectly, because misuse is refused by safe checks or the type system before the block is reached.

   </details>

## Check your understanding: worked problems
<!-- bite: 492d1e4a-a11e-4221-8b71-5a3b14412517 -->

1. <!-- q: exact id="5a184d48" answer="3850" accept="3850" -->
   ```rust
   let prices = vec![1500, 900, 800, 700];
   // SAFETY soundness given; index 2 written through the raw pointer.
   unsafe { *prices.as_mut_ptr().add(2) = 750 };
   println!("{}", prices.iter().sum::<i32>());
   ```
   Type the printed total.
   <details><summary>Answer</summary>

   $3850$. Adding one at a time: $1500 + 900 = 2400$, then $2400 + 750 = 3150$, then $3150 + 700 = 3850$ — the bill programme's raw total.

   </details>

2. <!-- q: exact id="c0ca5243" answer="390" accept="390" -->
   ```rust
   #[no_mangle]
   pub extern "C" fn bill_tip(amount: i64, percent: i64) -> i64 {
       amount * percent / 100
   }
   ```
   A C driver calls `bill_tip(3900, 10)`. Type the returned tip.
   <details><summary>Answer</summary>

   $390$. One operation per line: $3900 \times 10 = 39000$, then $39000 / 100 = 390$ — the value worked example 4's C driver printed.

   </details>

3. <!-- q: exact id="dc9627ab" answer="2" accept="2|two" -->
   A programme increments a `static mut` counter twice inside one `unsafe` block, starting from $0$, on a single thread. Type the counter's value afterwards.
   <details><summary>Answer</summary>

   $2$. Two increments from $0$: $0 + 1 = 1$, then $1 + 1 = 2$ — worked example 2's served count.

   </details>

4. <!-- q: mcq id="b6c60760" -->
   ```rust
   let total = total_from_raw(prices.as_ptr(), prices.len());
   ```
   where `total_from_raw` is an `unsafe fn`. What does the compiler do?
   - [x] Refuses it with E0133 — the call needs an `unsafe` block
   - [ ] Runs it, since the pointers came from safe code
   - [ ] Warns once and compiles

   <details><summary>Answer</summary>

   E0133. An `unsafe fn` call is one of the five powers and is refused outside a block however the arguments were produced — the acknowledgement, not the provenance, is what the block records.

   </details>

## Practice — independent task
<!-- bite: 92db3fe0-7445-4b96-badf-a0a6f0f2ce2d -->

In `bill-experiments/`, without looking back at the worked examples:

1. Write your own safe `split_prices_mut`-style function over a different slice, with the bound asserted in safe code and a `// SAFETY:` comment inside.
2. Give a `total_from_raw` of your own a `# Safety` contract, then call it correctly from an `unsafe` block — and once, deliberately, without one, so you have met E0133 yourself.
3. Add a fourth function to `bill_pricing.c` (say, counting dishes above a price), declare it in `extern "C"`, and call it from Rust.
## Practice — independent task: continued
<!-- bite: bba4be70-8efb-45ef-9e86-7afde5f86f7b -->

4. Call the exported `bill_tip` from the C driver with a different amount and percent, and predict the printed tip first.

**Done when** your split function's halves are provably disjoint from its assert alone, your bare call has produced E0133 and its wrapped twin has printed the right total, the new C function has answered from Rust, and your predicted tip matches the driver's print.

## Your project so far
<!-- bite: fb140159-9853-4b1a-bde6-026fd661af83 -->

```text
bill/
├── Cargo.toml                  ← lesson 14: tokio 1.54.1 resolved and added as a full-featured dependency
└── src/main.rs                 ← lesson 15: async report, then raw-pointer rewrite and raw total
```

## Your project so far: the experiments
<!-- bite: 7caf2130-ea6a-4cf1-b276-d5a7210ab051 -->

```text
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
├── const_check.rs             ← lesson 10 worked example 3: const sum stamps, Matrix, thin-wrapper read_orders, ?Sized, PhantomData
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
├── async-traits/               ← lesson 14 worked example 3: native and boxed async traits, bounded stream, try_join_all
├── split_check.rs              ← lesson 15 worked example 1: safe split over raw parts, unsafe fn with its contract discharged
├── five_more.rs                ← lesson 15 worked example 2: mutable static, unsafe trait impl, union field, each fenced
├── bill-ffi/                   ← lesson 15 worked example 3: bill_pricing.c compiled by build.rs, called from Rust both ways
├── bill-export/                ← lesson 15 worked example 4: Rust staticlib exporting bill_tip, driven from C
├── deref_outside.rs            ← lesson 15 worked example 5: raw dereference outside a block, refused with E0133
└── call_outside.rs             ← lesson 15 worked example 5: unsafe fn called bare, refused with E0133
```

## Tradeoffs, limits and extensions
<!-- bite: 2376459b-157b-41fc-a67c-298abe94a2aa -->

`unsafe` trades a compile-time guarantee for a programmer's word, and the trade is worth making exactly where the compiler cannot see the invariant: across a language boundary, inside a data structure whose disjointness only the algorithm knows, or at a hardware register. In exchange the code acquires a proof obligation no test fully discharges — normal runs cannot distinguish sound `unsafe` from lucky `unsafe`, which is why Miri exists and why the `// SAFETY:` comment is treated as part of the code.

The honest boundary of this lesson is its scale. The C library is three functions and the scratch pointer work is a four-element vector; both are the real mechanisms at toy size. What does not transfer from here without further care is allocation ownership across the boundary (who frees a C-allocated string, and with which `free`), alignment and layout for C structs larger than a pair of doubles, and any `unsafe` spanning threads, where the aliasing and race rules interact. Those are the same rules, larger stakes.

## Before moving on
<!-- bite: ae5186e3-fc93-4076-8554-d9ecd4056bbd -->

The bill now reaches below its own floor and back: a safe split over raw parts, a mutable static and a union fenced one power at a time, prices summed and doubled inside real C, and a tip computed by Rust for a C driver that never saw the source. Every refusal along the way was E0133 at an unacknowledged boundary — the compiler demanding the promise in writing. One thing this lesson never did was organise the growing pile: fourteen lessons of single files and one binary crate. Putting the bill into modules, a workspace and tests is the next lesson's work.

**Next:** [[languages/03-rust/16-modules-cargo-and-testing|16 — Modules, Cargo and Testing]]. Visibility, workspaces and feature flags for the bill, and the test suite that catches all of the above before the compiler has to.

## Related
<!-- bite: da76fbec-d077-4e71-94c0-20deb634a641 -->
- [[languages/03-rust/12-smart-pointers-and-interior-mutability|Smart Pointers]] — safe abstractions built on this
- [[languages/03-rust/13-concurrency|Concurrency]] — `Send`/`Sync` as unsafe traits
- [[languages/03-rust/18-performance-and-zero-cost|Performance]] — measure before reaching for `unsafe`
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: bfb07f74-ef33-4343-968a-c6b115e9c688 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0 — the lesson 15 `bill/` programme (Tokio **1.54.1** resolved offline from the local cargo cache, async trace as in [[languages/03-rust/14-async-and-tokio|lesson 14]], raw prices `[1500, 900, 750, 700]`, raw total $3850$), `split_check.rs` and `five_more.rs` with the standard library alone, and a real C+Rust FFI build: `bill_pricing.c` compiled by a `build.rs` invoking `cc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, linked and called from Rust (C total $3900$, doubled in C, C price $1500$ and $-1$), plus the reverse direction genuinely linked — a C driver calling the Rust staticlib's `bill_tip` and printing $390$. The intentional failures behaved as quoted: E0133 for the raw dereference outside a block and E0133 for the bare `unsafe fn` call. Corrections and limits against the original text: the FFI snippet's system-library spelling is kept as a labelled fragment (the run demo links our own small C library instead); `bindgen`/`cbindgen` were not available offline (checked: no such binaries on this machine), so the tooling stays a labelled fragment with no claimed output; Miri and the sanitizer tools need a nightly toolchain and only stable 1.96.0 is installed, so they are listed, not run; and the first FFI link failed without `-fPIC` (relocation error), which is why the flag is in the printed build script and named in the text.
- **Level:** Advanced. **Covers:** What `unsafe` actually permits, why it isn't a way out of the borrow checker, and calling C from Rust. `[reference]` material, run-verified as above; the `bill/` programme remains the learner project built inside these lessons, not production experience.
