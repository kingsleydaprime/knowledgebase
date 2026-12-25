---
id: caf0d517-2223-426d-9ce0-3c1cb789c54f
---

# Capstone 2: Threads, the C Boundary and the Report

**This part prices the parsed orders on scoped threads, totals them through [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s real C library, and writes the report atomically.**

## Before you start
<!-- bite: 3ef256f3-0a4c-4e47-ab20-8e56573e0241 -->

You need the capstone parser from [[languages/03-rust/19-capstone-1-the-orders-file|19 — Capstone 1: The Orders File Parser]], scoped threads and the `Send` boundary from [[languages/03-rust/13-concurrency|13 — Concurrency]], and the five `unsafe` permissions with the real C demo from [[languages/03-rust/15-unsafe-and-ffi|15 — Unsafe and FFI]]. You should be able to say why a scope may lend a thread a borrow that `spawn` may not.

After this lesson you will be able to:

1. Price every order concurrently with scoped threads borrowing the slice, keeping the file's order in the result.
2. Call the C `bill_total` and `bill_price_for` from Rust through a safe wrapper that owns every `unsafe` crossing.
3. Render the report with both the Rust total and the C total, and assert they agree in the programme's own output.
4. Write the report atomically: temp file in the same folder, flush and sync, rename over the destination.

## What enrichment and the C call are
<!-- bite: f09df584-94b3-4420-998f-480830c1279f -->

Capstone part 1 left `billroom/` reading tickets it cannot yet price. This part adds the working half of the pipeline, in the order the programme runs it: each order is priced against the macro table by a thread, the finished line totals are handed to C for a second total, and the rendered report — both totals printed side by side so any disagreement is visible at a glance — is written so that an interruption leaves either the old report or the new one, never a torn mixture.

## Think of it like this
<!-- bite: f4ed64f2-b8e1-4e20-bab7-6e227907aa02 -->

Think of the counter at close. Several hands price tickets at once, each working down its own half of the pile, and the priced tickets come back to the counter in pile order because the hands were dealt fixed stretches. The day's line totals then go into the old till calculator — a machine nobody opens, whose buttons and wiring are someone else's — and the counter compares its own sum with the till's before anything is written down.

**Where the analogy stops working.** The till does not merely add: it reads whatever numbers it is handed, in whatever units it was wired for. Hand it lengths it cannot hold and it will happily sum the wrong bytes, which is why the conversion at this boundary is written once, in one place, and checked by tests that compare its answers with the menu's.

## Where we stopped
<!-- bite: bb8fc689-f6a0-4657-a050-aec3bdbe0c3b -->

`billroom/` holds the capstone 1 stage: the workspace, `menu.rs` and `orders.rs` in the core, the thin binary printing four parsed orders, five unit tests passing. This part adds five core files and prints the final `lib.rs` and `main.rs`: `enrich.rs` for the threaded pricing, `bill_pricing.c` and `build.rs` for the C library, `ffi_pricing.rs` for its safe wrapper, and `report.rs` for rendering and the atomic write.

## Terms used in this lesson
<!-- bite: e6f63090-dfca-40ba-a3d1-20ec64061d32 -->

1. **Priced order**: An `Order` carrying its unit price and line total after enrichment — the value the threads produce and the report renders.
2. **Scoped threads**: Threads spawned inside `thread::scope`, which joins every one of them before returning, so borrows of the orders slice are sound with no clone and no shared-ownership wrapper.
3. **Safe wrapper**: A public safe function that confines `unsafe` inside a module, checks its preconditions in safe code, and records why the block is sound in a safety comment.
## Terms used in this lesson: continued
<!-- bite: c27a7c2f-9223-4954-8fe7-0d4d6d04bff1 -->

4. **Boundary conversion**: The explicit change of values from Rust's types to the C side's types at the foreign call — here `u32` prices becoming C `long` values before the call, and C's $-1$ becoming `None` after it.
5. **Atomic write**: Writing a temp file in the destination's own folder, flushing it, then renaming it over the destination in one step, so readers see the old file or the new file and no state between.

## Step 1: price the orders on scoped threads
<!-- bite: 7b59ba2d-8c6a-4ab0-8f28-93392de08259 -->

Save as `billroom/core/src/enrich.rs`. One scoped thread per order borrows the slice; handles are joined in spawn order, which is what keeps the result in file order whatever the scheduler does with the pricing itself:

```rust
//! Pricing parsed orders. Each order is priced by one scoped thread
//! borrowing the slice; handles are joined in spawn order, so the
//! result keeps the file's order whatever the scheduler does.

use crate::menu;
use crate::orders::{BillroomError, Order};
use std::thread;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PricedOrder {
    pub id: u32,
    pub dish: String,
    pub qty: u32,
    pub unit_price: u32,
    pub line_total: u32,
}

pub fn enrich_concurrent(orders: &[Order]) -> Result<Vec<PricedOrder>, BillroomError> {
    thread::scope(|s| {
        let mut handles = Vec::with_capacity(orders.len());
        for order in orders {
            handles.push(s.spawn(move || -> Result<PricedOrder, BillroomError> {
                let unit_price = menu::price_of(&order.dish).ok_or_else(|| {
                    BillroomError::UnknownDish {
                        id: order.id,
                        dish: order.dish.clone(),
                    }
                })?;
                Ok(PricedOrder {
                    id: order.id,
                    dish: order.dish.clone(),
                    qty: order.qty,
                    unit_price,
                    line_total: unit_price * order.qty,
                })
            }));
        }
        let mut priced = Vec::with_capacity(handles.len());
        for handle in handles {
            priced.push(handle.join().unwrap()?);
        }
        Ok(priced)
    })
}

#[cfg(test)]
mod tests {
    use super::enrich_concurrent;
    use crate::orders::Order;

    fn order(id: u32, dish: &str, qty: u32) -> Order {
        Order {
            id,
            dish: dish.to_string(),
            qty,
        }
    }

    #[test]
    fn enriches_in_file_order() {
        let orders = vec![order(1, "yam", 3), order(2, "jollof", 2)];
        let priced = enrich_concurrent(&orders).unwrap();
        assert_eq!(priced[0].line_total, 2400);
        assert_eq!(priced[1].line_total, 3000);
        assert_eq!(priced[0].dish, "yam");
    }

    #[test]
    fn unknown_dish_is_an_error_not_a_zero() {
        let orders = vec![order(9, "pizza", 1)];
        let err = enrich_concurrent(&orders).unwrap_err();
        assert_eq!(err.to_string(), "unknown dish for order 9: pizza");
    }
}
```

**Done when** both tests are understood: the joined vector keeps yam before jollof because the handles join in spawn order, and an unknown dish is the `UnknownDish` error — never a line priced at $0$.

## Why threads here, and the tokio check
<!-- bite: 71312c64-827c-4e7a-aa02-29b3b393fd96 -->

[[languages/03-rust/14-async-and-tokio|Lesson 14]]'s async shapes exist for work that waits: many slow replies landing on few workers. This pipeline waits on nothing — the input is a local file already read whole, and pricing is arithmetic. Before settling on threads, the cache was checked once on the authoring machine with a throwaway `tokio = { version = "1", features = ["full"] }` probe built with `cargo run --offline`: it resolved tokio $1.54.1$ from the local cache, the same version [[languages/03-rust/14-async-and-tokio|lesson 14]] ran. The verdict stands as a decision, not a limitation: the cache could support the async shape, and the programme declines it, because a runtime whose loop exists to wait has nothing to wait for here, while scoped threads borrow the slice and join in order with no dependency at all.

## Step 2: the C side, reused
<!-- bite: 1ea57378-2213-4b12-8c88-1988642018db -->

Save as `billroom/core/bill_pricing.c`. This is [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s demo library minus the doubling function the capstone never calls: a total over a price array, and a price lookup by dish name returning $-1$ for an unknown dish:

```c
#include <string.h>

long bill_total(const long *prices, int count) {
    long total = 0;
    for (int i = 0; i < count; i++) {
        total += prices[i];
    }
    return total;
}

long bill_price_for(const char *dish) {
    if (strcmp(dish, "jollof") == 0) return 1500;
    if (strcmp(dish, "beans") == 0) return 900;
    if (strcmp(dish, "yam") == 0) return 800;
    if (strcmp(dish, "salad") == 0) return 700;
    return -1;
}
```

**Done when** you can say which of the two functions the pipeline calls on every run — `bill_total`, over the priced lines — and which one exists here as the cross-check the tests use.

## Step 3: the build script, lesson 15's flags unchanged
<!-- bite: 3e947ffc-3797-4a7c-ab37-cd44fece01d4 -->

Save as `billroom/core/build.rs`. It compiles the C file with `cc`, archives it, and tells Cargo where to link it — the [[languages/03-rust/15-unsafe-and-ffi|lesson 15]] shape verbatim, `-fPIC` included, because without position-independent code the linker refuses the object:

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

**Done when** the build script is saved and you can name the three jobs it does: compile, archive, and print the two link instructions.

## Step 4: the safe wrapper
<!-- bite: 19a4988a-63c7-42c2-9e51-59f482692297 -->

Save as `billroom/core/src/ffi_pricing.rs`. Every `unsafe` crossing lives in this file, behind safety comments; the rest of the programme calls `total_via_c` and `price_via_c` as ordinary safe functions:

```rust
//! The safe face of the C pricing library. All `unsafe` lives here,
//! behind `// SAFETY:` comments; callers see ordinary functions.

use std::ffi::CString;
use std::os::raw::{c_char, c_int, c_long};

extern "C" {
    fn bill_total(prices: *const c_long, count: c_int) -> c_long;
    fn bill_price_for(dish: *const c_char) -> c_long;
}

/// Total a slice of prices by calling the C `bill_total`.
///
/// ```
/// use billroom_core::total_via_c;
/// assert_eq!(total_via_c(&[1500, 900]), 2400);
/// assert_eq!(total_via_c(&[]), 0);
/// ```
pub fn total_via_c(prices: &[u32]) -> u32 {
    if prices.is_empty() {
        return 0;
    }
    let cents: Vec<c_long> = prices.iter().map(|p| *p as c_long).collect();
    // SAFETY: `cents` is alive for the call, holds `prices.len()` values,
    // and C only reads the first `count` of them and keeps no pointer.
    let total = unsafe { bill_total(cents.as_ptr(), cents.len() as c_int) };
    total as u32
}

/// Look a dish up in the C table. Unknown dishes come back from C as
/// $-1$ — C has no `Result` — and this wrapper turns that into `None`.
pub fn price_via_c(dish: &str) -> Option<u32> {
    let c_dish = CString::new(dish).ok()?;
    // SAFETY: `c_dish` lives until after the call and its bytes are
    // NUL-terminated, which is the C string this function expects.
    let price = unsafe { bill_price_for(c_dish.as_ptr()) };
    if price < 0 {
        None
    } else {
        Some(price as u32)
    }
}

#[cfg(test)]
mod tests {
    use super::{price_via_c, total_via_c};

    #[test]
    fn c_totals_match_rust_totals() {
        assert_eq!(total_via_c(&[1500, 900, 800, 700]), 3900);
        assert_eq!(total_via_c(&[]), 0);
    }

    #[test]
    fn c_lookup_agrees_with_the_macro_table() {
        for dish in ["jollof", "beans", "yam", "salad"] {
            assert_eq!(price_via_c(dish), crate::menu::price_of(dish));
        }
        assert_eq!(price_via_c("pizza"), None);
    }
}
```

**Done when** both tests pass in your head against the printed code: the C total of the four prices is $3900$, and for every known dish the C table and the macro table return the same price.

## Step 5: rendering and the atomic write
<!-- bite: c644a89e-5b1e-4239-9808-1d6dbcbb003d -->

Save as `billroom/core/src/report.rs`. Rendering sums the Rust total from the priced lines and prints the C total beside it; the write goes to `report.tmp` in the same folder, flushes and syncs, then renames over the destination:

```rust
//! Rendering the report and writing it so a crash cannot tear it:
//! write a temp file in the same folder, flush, then rename over it.

use crate::enrich::PricedOrder;
use std::fmt::Write as _;
use std::io::Write as _;
use std::path::Path;

pub fn render_report(priced: &[PricedOrder], c_total: u32) -> String {
    let mut out = String::new();
    for p in priced {
        let _ = writeln!(
            out,
            "{} {} x{} @ {} = {}",
            p.id, p.dish, p.qty, p.unit_price, p.line_total
        );
    }
    let rust_total: u32 = priced.iter().map(|p| p.line_total).sum();
    let _ = writeln!(out, "rust total {rust_total}");
    let _ = writeln!(out, "c total {c_total}");
    out
}

pub fn write_atomic(path: &Path, text: &str) -> std::io::Result<()> {
    let mut tmp = path.to_path_buf();
    tmp.set_extension("tmp");
    let result = (|| -> std::io::Result<()> {
        let mut file = std::fs::File::create(&tmp)?;
        file.write_all(text.as_bytes())?;
        file.flush()?;
        file.sync_all()?;
        drop(file);
        std::fs::rename(&tmp, path)
    })();
    if result.is_err() {
        let _ = std::fs::remove_file(&tmp);
    }
    result
}

#[cfg(test)]
mod tests {
    use super::{render_report, write_atomic};
    use crate::enrich::PricedOrder;

    fn priced() -> Vec<PricedOrder> {
        vec![
            PricedOrder {
                id: 1,
                dish: "jollof".to_string(),
                qty: 2,
                unit_price: 1500,
                line_total: 3000,
            },
            PricedOrder {
                id: 2,
                dish: "beans".to_string(),
                qty: 1,
                unit_price: 900,
                line_total: 900,
            },
        ]
    }

    #[test]
    fn renders_both_totals() {
        let text = render_report(&priced(), 3900);
        assert!(text.contains("1 jollof x2 @ 1500 = 3000"));
        assert!(text.contains("rust total 3900"));
        assert!(text.contains("c total 3900"));
    }

    #[test]
    fn atomic_write_replaces_and_leaves_no_temp() {
        let dir = std::env::temp_dir().join(format!("billroom-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let path = dir.join("report.txt");
        write_atomic(&path, "first\n").unwrap();
        write_atomic(&path, "second\n").unwrap();
        assert_eq!(std::fs::read_to_string(&path).unwrap(), "second\n");
        assert!(!dir.join("report.tmp").exists());
        let _ = std::fs::remove_dir_all(&dir);
    }
}
```

**Done when** you can recite the write's three steps in order — temp file, flush and sync, rename — and say why step one must stay in the destination's own folder.

## Step 6: the final library root
<!-- bite: 92d1041a-f643-4f5a-8c09-b1eab79c2183 -->

Replace `billroom/core/src/lib.rs` with the final version, now declaring all five modules and re-exporting the pipeline's public face:

```rust
//! billroom-core: parse an orders file, price it concurrently, total
//! it through a small C library, and write the report atomically.
//!
//! The pipeline, in the order `app/src/main.rs` runs it:
//! `orders::parse_orders_file` reads `id,dish,qty` lines,
//! `enrich::enrich_concurrent` prices them on scoped threads,
//! `ffi_pricing::total_via_c` totals the lines in C, and
//! `report::write_atomic` renames the finished report into place.

pub mod enrich;
pub mod ffi_pricing;
pub mod menu;
pub mod orders;
pub mod report;

pub use enrich::{enrich_concurrent, PricedOrder};
pub use ffi_pricing::{price_via_c, total_via_c};
pub use orders::{parse_orders, parse_orders_file, BillroomError, Order};
pub use report::{render_report, write_atomic};
```

**Done when** the old capstone 1 root has been replaced whole, not edited by hand — the module list is the new shape of the crate.

## Step 7: the final binary
<!-- bite: dc6b0cd3-c01c-4d0e-baaa-48d5ddc878fd -->

Replace `billroom/app/src/main.rs`. It stays thin: parse, enrich, total in C, render, write, print. Every decision lives in the library:

```rust
use billroom_core::{
    enrich_concurrent, parse_orders_file, render_report, total_via_c, write_atomic,
    BillroomError,
};
use std::path::PathBuf;

fn run() -> Result<(), BillroomError> {
    let mut args = std::env::args().skip(1);
    let input = PathBuf::from(args.next().unwrap_or_else(|| "orders.txt".to_string()));
    let output = PathBuf::from(args.next().unwrap_or_else(|| "report.txt".to_string()));

    let orders = parse_orders_file(&input)?;
    let priced = enrich_concurrent(&orders)?;
    let line_totals: Vec<u32> = priced.iter().map(|p| p.line_total).collect();
    let c_total = total_via_c(&line_totals);
    let text = render_report(&priced, c_total);
    write_atomic(&output, &text).map_err(BillroomError::Io)?;
    print!("{text}");
    println!("wrote {}", output.display());
    Ok(())
}

fn main() {
    if let Err(e) = run() {
        eprintln!("Error: {e}");
        std::process::exit(1);
    }
}
```

**Done when** the binary is saved and you can trace one order — yam, quantity $3$ — through all five calls in `run`, naming the module each call belongs to.

## Worked build: eleven tests, one report, no temp file
<!-- bite: 130496e0-6e7d-498f-af36-9e25312d5492 -->

Run both commands from inside `billroom/`. The build script compiles the C library as part of the build, with the machine's `cc` — GCC $16.2.1$ on the authoring machine, the same compiler [[languages/03-rust/15-unsafe-and-ffi|lesson 15]] used:

```bash
cargo test --offline
cargo run --offline -p billroom -- orders.txt report.txt
```

## Worked build: eleven tests, one report, no temp file: the outputs
<!-- bite: a54af7dd-2488-4060-8fc1-7ac9ee55df90 -->

Eleven unit tests pass now — the capstone 1 five, plus two each from `enrich`, `ffi_pricing` and `report` — and the doc test inside `total_via_c` runs with them. The run prints the rendered report and the destination line:

```text
1 jollof x2 @ 1500 = 3000
2 beans x1 @ 900 = 900
3 yam x3 @ 800 = 2400
4 salad x1 @ 700 = 700
rust total 7000
c total 7000
wrote report.txt
```

## Worked build: eleven tests, one report, no temp file: reading it
<!-- bite: ef456967-e228-4cd5-bd50-2b905d54d040 -->

The two totals agreeing at $7000$ is the C call cross-checking the Rust arithmetic in public. Afterwards, `report.txt` holds exactly the seven printed lines above it without the last, and no `report.tmp` remains in the folder.

**Done when** eleven unit tests and the doc test pass, both totals print $7000$, and the folder shows `report.txt` with no temp file beside it.

## Seeing the boundaries
<!-- bite: 2fb73e7c-47ba-4999-93ef-960df57a6dfc -->

The two crossings pictured: orders borrowed into scoped threads and returned in file order, line totals converted and summed in C to the same $7000$, then the temp-file write and rename that make the report atomic.

![The capstone concurrency and FFI boundary pictured as parsed orders borrowed by scoped threads pricing them in file order with totals 3000 900 2400 and 700, line totals crossing to C as c_long values and the C total agreeing at 7000, then a temp file write in the same folder renamed over report.txt](images/rust-capstone-boundary.svg)

## The Rust in this lesson
<!-- bite: c704dd88-5e0f-40df-993a-1631e4e8a94a -->

1. **Borrows inside a scope**: scoped threads price `&[Order]` directly — no clone, no shared-ownership wrapper — because the scope joins them all before anything can change under them.
2. **Order by join, not by arrival**: handles joined in spawn order give file order back deterministically, whatever order the threads finished pricing in.
3. **One safe door to C**: `total_via_c` and `price_via_c` are safe signatures; the pointer arithmetic, the conversion `Vec`, and the $-1$ translation are confined to `ffi_pricing.rs`.
## The Rust in this lesson: continued
<!-- bite: 5d59cb1d-b68e-417e-a839-ce9ff3a515bf -->

4. **Both totals printed**: the report carries the Rust total and the C total as separate lines, so a boundary bug shows as a disagreement in the output, not a silent wrong number.
5. **Rename as the commit**: writing `report.tmp`, flushing it, then renaming makes the destination change in one step; a crash before the rename leaves the old report standing.
6. **The menu exists twice, tested**: the macro table and the C table both list the four prices, and a unit test asserts their agreement dish by dish — duplication made loud instead of hidden.

## Common pitfalls and traps
<!-- bite: d27d61cd-4fa8-48f0-bf2b-bef9b1e47bb2 -->

1. **Expecting thread completion order.** Threads finish when they finish. The programme joins handles in spawn order and prints that order; collecting through a channel and printing arrivals would print the scheduler's accidents.
2. **Letting the two price tables drift.** Adding a dish to the macro table but not the C table — or the reverse — leaves the totals disagreeing on that dish. The agreement test exists to catch exactly this, at test time.
## Common pitfalls and traps: continued
<!-- bite: 18433d28-0c14-4688-962b-c69e546399e5 -->

3. **Writing the report in place.** Opening the destination for writing truncates it before a byte lands; a crash then leaves nothing. The temp file holds the new contents until the rename commits them.
4. **Putting the temp file in another folder.** A rename across filesystems is a copy followed by a delete, not one step. Same folder, same filesystem, one rename.
5. **Handing C a pointer into dying storage.** The conversion `Vec` must outlive the call that reads it. In the wrapper it does — it is a local that drops after the call returns — and the safety comment says so.

## Check your understanding
<!-- bite: 63373378-ddf9-475b-a14e-d6204e3e2752 -->

Try each one before you open the answer.

1. <!-- q: mcq id="46e1589b" -->
   Why may the pricing threads borrow `orders` by reference, when `thread::spawn` would demand owned captures?
   - [ ] Because the slice is small enough to copy invisibly
   - [x] Because `thread::scope` joins every thread it spawned before returning, so the borrow cannot outlive the data
   - [ ] Because the threads only read, and reads never need ownership

   <details><summary>Answer</summary>

   The scope's guarantee does the work: while any borrowed thread is alive the scope is still on the stack, so the slice cannot be moved, dropped or changed underneath it — the same promise the capstone 1 parser relied on being unnecessary, now used.

   </details>

2. <!-- q: exact id="383caf1e" answer="2400" accept="2400" -->
   Order $3$ is yam at $800$ a portion, quantity $3$. Type its line total.

   <details><summary>Answer</summary>

   $2400$. One multiplication: $3 \times 800 = 2400$ — the third line of the printed report.

   </details>

3. <!-- q: gap id="f2016e3a" answers="spawn" accept="spawn|spawning" -->
   Handles are joined in ___ order, which is what returns the priced vector in file order.

   <details><summary>Answer</summary>

   Spawn order. The handles sit in the vector in the order the threads were created, so joining them front to back rebuilds the file's sequence regardless of finishing order.

   </details>

4. <!-- q: exact id="1dd4e66d" answer="7000" accept="7000" -->
   The four line totals are $3000$, $900$, $2400$ and $700$. Type the C total over them.

   <details><summary>Answer</summary>

   $7000$. In steps: $3000 + 900 = 3900$, then $3900 + 2400 = 6300$, then $6300 + 700 = 7000$ — the value both printed totals carry.

   </details>

5. <!-- q: mcq id="a5f53aa0" -->
   `price_via_c("pizza")` returns what, and where is that decided?
   - [ ] `Some(0)`, decided by the C table's default arm
   - [x] `None`, decided in the wrapper when C answers $-1$
   - [ ] It panics, because C cannot return an error value

   <details><summary>Answer</summary>

   `None`. C has no `Result` to return, so its convention is $-1$ for unknown; the wrapper is the one place that reads $-1$ and respells it as Rust's absence.

   </details>

6. <!-- q: open id="3f23d997" -->
   In your own words: the process is killed while `report.tmp` is being written, before the rename. What does a reader of `report.txt` see, and why?

   <details><summary>Answer</summary>

   Model answer: the old report, untouched. The destination has not been opened for writing at all — the new contents exist only in the temp file — and the rename that would commit them never ran, so the previous file stands complete. What never happens is a destination holding half of each version.

   </details>

## Check your understanding: worked problems
<!-- bite: 5db1de87-340a-40a7-9ed1-a3539b4892ff -->

1. <!-- q: exact id="cf4e0f7d" answer="3600" accept="3600" -->
   Beans cost $900$ a portion. An order asks for $4$ beans. Type the line total: $4 \times 900 = ?$.

   <details><summary>Answer</summary>

   $3600$. One multiplication: $4 \times 900 = 3600$.

   </details>

2. <!-- q: exact id="317a2e36" answer="3900" accept="3900" -->
   Two jollof at $1500$ and one beans at $900$. Type the combined total, one operation per line: $2 \times 1500 = ?$, then add $900$.

   <details><summary>Answer</summary>

   $3900$. First the multiplication: $2 \times 1500 = 3000$. Then the addition: $3000 + 900 = 3900$ — the same $3900$ [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s C demo totalled.

   </details>

3. <!-- q: mcq id="e30cb322" -->
   The atomic write fails — the temp file cannot be created — and `write_atomic` returns its error. What is true of the destination afterwards?
   - [ ] It is empty, because it was opened first
   - [x] It is unchanged, because nothing touched it before the rename, and the cleanup removes any leftover temp file
   - [ ] It holds the new report without the final line

   <details><summary>Answer</summary>

   Unchanged. The destination is only ever the rename's target; every failure before that step leaves it standing, and the error path removes the temp file so the folder is not littered.

   </details>

4. <!-- q: exact id="e4d6bb35" answer="1500" accept="1500" -->
   `price_via_c` and `price_of` agree on every table dish by test. Type the shared price for jollof.

   <details><summary>Answer</summary>

   $1500$. Both tables list jollof at $1500$ — the macro table in `menu.rs`, the C table in `bill_pricing.c` — and the agreement test is what keeps the two copies from drifting apart.

   </details>

## Practice — independent task
<!-- bite: 819437b6-a975-4be5-b48d-973d8fa2ba80 -->

In `billroom/`, without looking back at the printed tests:

1. Add a line `5,pizza,1` to a copy of the sample file and predict the binary's output and exit code before running it.
2. Change the yam quantity in a copy from $3$ to $5$ and predict both printed totals before running.
## Practice — independent task: continued
<!-- bite: 660b6603-c53e-4e1f-8fa3-ff1c3f03bdda -->

3. Run the binary twice over the unchanged sample and compare the two `report.txt` contents byte for byte with a diff command of your choosing.

**Done when** the pizza run fails with the predicted `UnknownDish` line and exit code $1$, both totals after the quantity change match your prediction, and the two reports diff clean.

## Your project so far
<!-- bite: 68196b98-b121-4961-98ce-dd9fdfe658bd -->

`bill/` and `bill-experiments/` stand as they stood at capstone 1. Inside `billroom/`, the pipeline is complete except its test suite's outer layers and its measurement, which are the next lesson: the core gained its pricing, C and report modules, and the binary now runs the whole pipeline.

```text
bill/
├── Cargo.toml                  ← lesson 16: workspace root, members core and app, resolver 2
├── core/
│   ├── Cargo.toml              ← lesson 16: the bill-core library package
│   ├── src/
│   │   ├── lib.rs              ← lesson 16: crate docs, modules menu and pricing, total_of re-export
│   │   ├── menu.rs             ← lesson 17: dish_table! generates price_of and is_known from one table
│   │   └── pricing.rs          ← lesson 16: totals, pub(crate) tip helper, panicking price, five unit tests and a doc example
│   └── tests/
│       └── report.rs           ← lesson 16: two integration tests against the public API alone
└── app/
    ├── Cargo.toml              ← lesson 16: the bill binary package, path dependency on bill-core, report-line feature
    └── src/
        └── main.rs             ← lesson 16: thin binary printing the report, one line behind the feature flag
bill-experiments/                 ← lessons 02–18: every experiment file, unchanged by the capstone
billroom/
├── Cargo.toml                  ← capstone 1: workspace root, members core and app, resolver 2
├── orders.txt                  ← capstone 1: the sample input, one comment line and four orders
├── report.txt                  ← capstone 2: the written report, produced by the worked-build run
├── core/
│   ├── Cargo.toml              ← capstone 1: the billroom-core library package, no dependencies
│   ├── build.rs                ← capstone 2: compiles bill_pricing.c with cc -fPIC, archives and links it
│   ├── bill_pricing.c          ← capstone 2: bill_total and bill_price_for, lesson 15's library minus the doubling helper
│   └── src/
│       ├── lib.rs              ← capstone 2: all five modules declared, pipeline re-exports
│       ├── menu.rs             ← capstone 1: dish_table! generates price_of and is_known, two unit tests
│       ├── orders.rs           ← capstone 1: parse_orders and parse_orders_file, BillroomError, three unit tests
│       ├── enrich.rs           ← capstone 2: scoped-thread pricing in file order, two unit tests
│       ├── ffi_pricing.rs      ← capstone 2: safe wrapper over the C calls, two unit tests and a doc example
│       └── report.rs           ← capstone 2: render_report and write_atomic, two unit tests
└── app/
    ├── Cargo.toml              ← capstone 1: the billroom binary package, path dependency on billroom-core
    └── src/
        └── main.rs             ← capstone 2: parse, enrich, total in C, render, write, print
```

## Tradeoffs, limits and extensions
<!-- bite: dd4b7fe2-e800-402f-b5fc-d51f2e900c52 -->

Threads were chosen over the async shape for a stated reason, not a default: the cache check showed tokio $1.54.1$ resolving offline, and the programme still declines it, because nothing here waits — a runtime is machinery for waiting cheaply, and adding it would be ceremony around arithmetic. The honest limits are elsewhere. The price menu now exists in two places, Rust and C, held together by a test rather than by construction; a single-sourced design would generate one side from the other, which is a practice-scale change, not capstone scope. And the C total is computed by an unoptimised C object, exactly as [[languages/03-rust/15-unsafe-and-ffi|lesson 15]] built it — what that costs, measured, is the next lesson's subject.

## Before moving on
<!-- bite: 1e58a7d8-bae1-4190-8325-4221a8ecc1af -->

`billroom/` now runs end to end: tickets read, priced in parallel in file order, totalled in C to the same $7000$, and written so no crash can tear the report. What it lacks is proof from outside the modules and a stopwatch on its own claims — integration tests against the public API, and the measured pass that [[languages/03-rust/18-performance-and-zero-cost|lesson 18]]'s discipline demands before any number is quoted.

**Next:** [[languages/03-rust/21-capstone-3-tests-measurement-and-handover|21 — Capstone 3: Tests, Measurement and Handover]]. The integration suite, the bench harness, one measured optimisation, and the handover specced for independent work.

## Related
<!-- bite: e964b597-dfee-4d21-84dd-83154dddec71 -->
- [[languages/03-rust/13-concurrency|Concurrency]] — scoped threads, spawn order, channel alternatives
- [[languages/03-rust/15-unsafe-and-ffi|Unsafe and FFI]] — the C demo this reuses, safety comments included
- [[languages/03-rust/14-async-and-tokio|Async and Tokio]] — the shape declined here, and when it is not declined
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 67cab30f-49ec-485c-861d-b0bb44df140a -->

- **Run-verified:** the stage built in this lesson was compiled and run on the authoring machine with rustc and cargo 1.96.0 in the scratch `billroom/` tree: `cargo test --offline` passed $11$ unit tests — two each from `menu`, `enrich`, `ffi_pricing` and `report`, three from `orders` — plus the one doc test on `total_via_c`; `cargo run --offline -p billroom -- orders.txt report.txt` printed the seven report lines quoted and wrote `report.txt`, with both totals at $7000$ and no `report.tmp` left in the folder. The C library was compiled by the printed `build.rs` invoking `cc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)` with `-fPIC` and no optimisation flag, [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s flags unchanged. The tokio verdict was checked once, by building a throwaway probe with `tokio = { version = "1", features = ["full"] }` under `cargo run --offline`: tokio $1.54.1$ resolved from the local cache and ran — the same version [[languages/03-rust/14-async-and-tokio|lesson 14]] ran — and the programme declines it for the stated reason that nothing here waits. `lib.rs` and `main.rs` are printed here in their final capstone versions, superseding capstone 1's.
- **Level:** Intermediate → Advanced, as capstone part 2 of 3. **Covers:** threaded enrichment, the safe FFI wrapper, and the atomic report — the working pipeline. `[reference]` material, run-verified as above; no production Rust build is claimed.
