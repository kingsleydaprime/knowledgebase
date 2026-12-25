---
id: 8cf946e8-7601-406c-bef0-2f07fecfc539
---

# Modules, Cargo and Testing

**Modules split a Rust project into parts with doors between them, Cargo builds the parts and fetches their libraries, and tests check the code before users do.**

## Before you start
<!-- bite: 0f6b75fa-7013-4bb7-b677-01e50558df16 -->

You need `cargo run` from [[languages/03-rust/01-installing-and-setting-up-rust|01 — Installing and Setting Up Rust]], `Result` and the `?` operator from [[languages/03-rust/07-option-and-result|07 — Option and Result]], and the `Send` boundary from [[languages/03-rust/13-concurrency|13 — Concurrency]]. You should be able to say why a test that returns a `Result` stops at its first error. This lesson takes the bill out of its single file: into a library crate with modules behind visibility doors, a thin binary on top, a feature flag, and a test suite in three kinds.

After this lesson you will be able to:

1. Split code across modules and files, and choose between `pub`, `pub(crate)` and private for each item.
2. Restructure a package into a workspace of a library crate and a binary crate sharing one lockfile.
3. Gate extra behaviour behind a feature flag and switch it from the command line.
4. Run unit tests inside the code, integration tests against the public API, and doc tests inside the documentation — and read each refusal.

## What modules, Cargo and testing are
<!-- bite: a24dfd4a-1113-4ea0-b802-8fdfe2a9a11e -->

Fifteen lessons made the bill grow inside one `main.rs` and a folder of experiment files. That shape worked while each idea arrived alone; it stops working the moment the programme must be tested from outside, because integration tests and benchmarks can only link against a library, never against a binary. Modules are the split: named parts of a crate, each file or inline block a namespace with its own visibility rules. Cargo is the build tool that knows which crate is which, fetches dependencies, compiles the workspace in parallel and runs the tests. Testing is the check built into that same tool — unit tests beside the code they inspect, including private items; integration tests in `tests/` against the public API alone; doc tests inside the documentation, so examples cannot rot. Every Rust project you start uses all three, and this lesson restructures the bill to use them for real.

## Think of it like this
<!-- bite: 086b8c43-5f02-48eb-bf53-36ef3a084314 -->

Think of the restaurant split into stations. The pantry shelf is open to every cook in the kitchen; the chef's recipe book is open only to the kitchen staff, never the dining room; and the counter hatch is the one place customers are served, where the menu alone decides what they may ask for. Cargo is the porter who takes each station's order list, fetches what is missing from market, and calls stations in an order that lets several cook at once. A tasting spoon at each station — before anything reaches the pass — is the test: small, quick, and aimed at that station's own dish.

**Where the analogy stops working.** Rust's doors are checked at compile time, by paths in the code, not by locks at runtime: a private item is unreachable because the name does not resolve from outside, not because anyone is refused at a hatch. The doors are also one-way in a surprising direction — a child module can always see its parent's private items, but the parent cannot see the child's. And a test runs the real code, not a taste of it: there is no smaller, safer copy of the dish.

## Where we stopped
<!-- bite: aee81e5e-b797-4620-936c-4f274ee26348 -->

`bill/` is one package: `Cargo.toml` with Tokio, and `src/main.rs` holding the async report plus [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s raw-pointer lines. `bill-experiments/` holds every experiment file so far, including [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s C project. This lesson replaces the single package with a workspace — `core/` holding the library crate `bill-core` (`menu`, `pricing`, and their unit tests and doc example) and `app/` holding the thin `bill` binary with a feature flag — then runs the whole suite: unit, integration and doc tests, straight and with the ignored test switched on.

## Terms used in this lesson
<!-- bite: f555d232-ff87-4e23-8324-b65da951c3a7 -->

1. **Module**: A named namespace inside a crate — a group of items with a path, like `bill_core::pricing`. A module can live inline in a block, in its own file, or in its own directory.
2. **Visibility**: The rule deciding from where an item may be named. Everything is private by default; `pub` opens an item to its whole crate's users, `pub(crate)` only to code inside the same crate, and the stricter levels narrow it further.
3. **Crate**: A single compilation unit — one binary or one library. A crate is what Cargo compiles and links as one piece.
## Terms used in this lesson: continued
<!-- bite: fb4c5b91-abf0-4fee-9913-aedf6f5cb195 -->

4. **Package**: One `Cargo.toml`. A package contains at most one library crate and any number of binary crates.
5. **Workspace**: A set of packages under one top-level manifest, sharing one `Cargo.lock` and one `target/` directory, with dependency versions declared once at the root.
6. **Feature flag**: A named switch in a package's manifest that turns optional code on or off at compile time, selected on the command line with `--features`. Code behind it is compiled only when the flag is set.

## Modules
<!-- bite: 5e1791de-dfe3-44aa-aba6-56df969d3b92 -->

A module is a namespace. Unlike [[languages/02-go/12-modules-and-project-layout|Go]], where a package *is* a directory, Rust decouples them — modules can be inline, in a file, or in a directory.

## Modules: the layout spellings
<!-- bite: dbdea5ed-a2e0-4f0a-9dc1-3d00a6858b9b -->

The spellings, in one fragment:

```rust
// fragment — the layout spellings. Worked example 1 runs the inline forms whole;
// the bill workspace below runs the file forms.
mod network;                    // loads src/network.rs OR src/network/mod.rs

pub mod http {                  // inline module
    pub fn get() { }
    fn internal() { }           // private to this module

    pub mod headers {
        pub fn parse() { }
    }
}

use http::headers::parse;       // bring into scope
use http::{get, headers};
use std::collections::{HashMap, HashSet};
use std::io::Result as IoResult;
pub use http::get;              // RE-EXPORT — part of your public API
```

Modern layout uses `network.rs` plus a `network/` directory for submodules. The old `mod.rs` convention still works and you'll see both.

## Modules: visibility
<!-- bite: 22c8ce63-fb86-4989-8e16-a987c932e12b -->

The doors between modules are set item by item. **Everything is private by default**, including to parent modules — stricter than most languages.

```rust
// fragment — the five levels, in widening order.
pub fn f() { }              // public
pub(crate) fn g() { }       // visible within this crate only
pub(super) fn h() { }       // visible to the parent module
pub(in crate::a::b) fn i()  // visible within a specific path
fn j() { }                  // this module and its children
```

**`pub(crate)` is the workhorse.** It's how you share across your crate without committing to a public API — the equivalent of Go's `internal/`, but per-item and finer-grained.

Note that a child module can always see its parent's private items; the reverse isn't true.

```rust
// fragments — the three ways to spell a path.
use crate::network::http;       // absolute, from the crate root
use self::helpers::x;           // relative to here
use super::sibling;             // parent module
```

## Crates and packages
<!-- bite: 5575dc99-0b1a-4afd-a2e9-819cb8d6785d -->

- **Crate** — a compilation unit. One binary or one library.
- **Package** — one `Cargo.toml`. Contains at most one library crate and any number of binaries.

```text
myproject/
├── Cargo.toml
├── src/
│   ├── lib.rs          ← the library crate root
│   ├── main.rs         ← a binary crate root
│   └── bin/
│       └── tool.rs     ← another binary: cargo run --bin tool
├── tests/              ← integration tests, each file its own crate
├── benches/            ← benchmarks
└── examples/           ← compiled and checked by `cargo test`
```

A very common shape is `lib.rs` holding all the logic with a thin `main.rs` that calls it — because integration tests and benchmarks can only use the *library*, not the binary.

## Cargo
<!-- bite: 2fcdb217-e271-4861-8c6a-5d5ae365d27b -->

```toml
# fragment — a full-featured manifest shape. Not the bill's: this lesson's
# workspace manifests are printed whole below, with no dependencies to fetch.
[package]
name = "myservice"
version = "0.1.0"
edition = "2021"

[dependencies]
serde = { version = "1.0", features = ["derive"] }
tokio = { version = "1", features = ["full"] }
anyhow = "1.0"
local = { path = "../local" }
gh = { git = "https://github.com/x/y", tag = "v1.0" }

[dev-dependencies]
criterion = "0.5"            # tests and benches only

[profile.release]
opt-level = 3
lto = true                   # link-time optimisation — meaningfully faster, slower to build
codegen-units = 1            # better optimisation, slower build
strip = true                 # strip symbols; much smaller binary
```

## Cargo: versions and commands
<!-- bite: c8e4837b-238c-481a-96f8-c63f6233755b -->

The manifest above is the shape; these are the commands that act on it:

```bash
# fragments — the everyday commands. The ones this lesson runs are given
# with their real output below; the rest are the standard spellings.
cargo add serde --features derive
cargo update
cargo tree -d                    # find DUPLICATE versions of a dependency
cargo build --release
cargo install cargo-edit cargo-watch cargo-nextest
```

**`"1.0"` means `>=1.0.0, <2.0.0`** — caret semantics by default, like npm. `Cargo.lock` pins exact versions; **commit it for binaries, and for libraries too these days** (the old advice against it has been reversed).

## Cargo: feature flags
<!-- bite: 8078692e-6ff8-48f4-abcc-a5fee0a6f3ba -->

Switches on top of the manifest. **Feature flags** are Rust's conditional compilation and a genuine strength:

```toml
# fragment — the flag-wiring shape. The bill's real flag is printed whole below.
[features]
default = ["json"]
json = ["dep:serde_json"]
full = ["json", "tls"]
```

```rust
// fragment — the code side of a flag.
#[cfg(feature = "json")]
pub mod json;
```

They're also the main cause of long compile times — `tokio = { features = ["full"] }` pulls in far more than most projects use. Narrowing features is the cheapest build-time win available.

## Cargo: workspaces
<!-- bite: 9b1813d0-27ff-448b-999b-80a0774a51cd -->

Many packages under one root. The workspaces shape:

```toml
# fragment — the workspace root shape. The bill's real root is printed whole below.
[workspace]
members = ["api", "core", "cli"]
resolver = "2"

[workspace.dependencies]
serde = "1.0"                 # members write: serde = { workspace = true }
```

One `Cargo.lock`, one `target/` directory, shared dependency versions. This is how any non-trivial Rust project is laid out, and splitting into crates is also the main lever for **parallel compilation** — crates build concurrently, modules within a crate do not.

## The bill program now lives in a workspace
<!-- bite: ef3abcff-0271-4f57-85fe-9b3cb78e14ec -->

Replace the single `bill/` package with this layout. Every file below is printed whole, in the order to save it. The workspace root manifest first — a virtual manifest with no package of its own:

```toml
[workspace]
members = ["core", "app"]
resolver = "2"
```

```toml
[package]
name = "bill-core"
version = "0.1.0"
edition = "2021"
```

```toml
[package]
name = "bill"
version = "0.1.0"
edition = "2021"

[dependencies]
bill-core = { path = "../core" }

[features]
report-line = []
```

Save the first as `bill/Cargo.toml`, the second as `bill/core/Cargo.toml`, the third as `bill/app/Cargo.toml`. The library crate's root declares its modules and re-exports the one function the app needs — the re-export is part of bill-core's public API, so `app/` can write `bill_core::total_of`:

```rust
//! Bill core — the library crate of the bill workspace.
//!
//! Prices live in `menu`, totals live in `pricing`. The binary crate in
//! `app/` is the thin shell that prints a report from here, so the logic
//! can be tested from outside without running the binary.

pub mod menu;
pub mod pricing;

pub use pricing::total_of;
```

Save that as `bill/core/src/lib.rs`. Then `bill/core/src/menu.rs` — prices, plus a unit test living in the same file as the code it tests:

```rust
/// Price of one dish. Unknown dishes cost 0 here; callers that must
/// refuse unknown dishes use `crate::pricing::price_or_panic` instead.
pub fn price_of(dish: &str) -> u32 {
    match dish {
        "jollof" => 1500,
        "beans" => 900,
        "yam" => 800,
        "salad" => 700,
        _ => 0,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn known_and_unknown_prices() {
        assert_eq!(price_of("jollof"), 1500);
        assert_eq!(price_of("pizza"), 0);
    }
}
```

## The bill workspace: pricing, with its tests inside
<!-- bite: aaf3ccb2-8616-45a4-a6f0-0bbdd1d0f50b -->

Save as `bill/core/src/pricing.rs`. This one file carries all three testing patterns the language builds in — a plain assertion test, a `should_panic` test, a test returning `Result`, and an ignored slow test — plus the `pub(crate)` helper that only same-crate code may call, and a doc example that `cargo test` will run as a test:

```rust
use crate::menu::price_of;

/// Total price of `dishes`. Unknown dishes count as 0.
///
/// # Examples
/// ```
/// assert_eq!(bill_core::pricing::total_of(&["jollof", "yam"]), 2300);
/// ```
pub fn total_of(dishes: &[&str]) -> u32 {
    dishes.iter().map(|dish| price_of(dish)).sum()
}

pub(crate) fn total_with_tip(dishes: &[&str], tip_percent: u32) -> u32 {
    let subtotal = total_of(dishes);
    subtotal + subtotal * tip_percent / 100
}

/// Subtotal and total with a 10% tip, as a pair.
pub fn totals_with_ten_percent_tip(dishes: &[&str]) -> (u32, u32) {
    (total_of(dishes), total_with_tip(dishes, 10))
}

/// Price of one dish, panicking on an unknown dish.
pub fn price_or_panic(dish: &str) -> u32 {
    match dish {
        "jollof" => 1500,
        "beans" => 900,
        "yam" => 800,
        "salad" => 700,
        other => panic!("unknown dish {other}"),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn four_dishes_total() {
        assert_eq!(total_of(&["jollof", "beans", "yam", "salad"]), 3900);
    }

    #[test]
    fn tip_is_ten_percent_more() {
        assert_eq!(total_with_tip(&["jollof", "beans", "yam", "salad"], 10), 4290);
    }

    #[test]
    fn with_result() -> Result<(), String> {
        if total_of(&["jollof"]) == 1500 {
            Ok(())
        } else {
            Err("jollof price changed".into())
        }
    }

    #[test]
    #[should_panic(expected = "unknown dish pizza")]
    fn panics_on_unknown_dish() {
        price_or_panic("pizza");
    }

    #[test]
    #[ignore]
    fn slow_report() {
        assert_eq!(total_of(&["jollof", "beans"]), 2400);
    }
}
```

## The bill workspace: the thin app, and tests from outside
<!-- bite: 12ba5d89-8948-40b7-92b6-8c4de411dafa -->

The binary crate, save as `bill/app/src/main.rs`. It does almost nothing — that is the shape working as intended — and its one luxury is the `report-line` feature from the manifest: a second printed line that exists only when the flag is set.

```rust
use bill_core::total_of;

fn main() {
    let dishes = ["jollof", "beans", "yam", "salad"];
    println!("report total {}", total_of(&dishes));

    #[cfg(feature = "report-line")]
    println!("report: {} dishes, total {}", dishes.len(), total_of(&dishes));
}
```

And the integration tests, save as `bill/core/tests/report.rs`. A file in `tests/` is its own crate: it sees only bill-core's public API, exactly like an outside user. That restriction is a feature — it is worked example 3's refusal, turned into design pressure.

```rust
use bill_core::menu::price_of;
use bill_core::pricing::{total_of, totals_with_ten_percent_tip};

#[test]
fn public_api_totals_four_dishes() {
    assert_eq!(total_of(&["jollof", "beans", "yam", "salad"]), 3900);
    assert_eq!(
        totals_with_ten_percent_tip(&["jollof", "beans", "yam", "salad"]),
        (3900, 4290)
    );
}

#[test]
fn public_api_prices_yam() {
    assert_eq!(price_of("yam"), 800);
}
```

## The bill workspace: running it
<!-- bite: 3a047f9a-c253-4cd5-922d-7717a85208b5 -->

Run from inside `bill/`:

```bash
cargo run -p bill
cargo run -p bill --features report-line
cargo test
```

```text
report total 3900
report total 3900
report: 4 dishes, total 3900
```

## The bill workspace: the suite counted
<!-- bite: 46f7a607-3b18-45b6-8065-5a5806e7c835 -->

The test half of that run, as printed by `cargo test`:

```text
running 6 tests
test menu::tests::known_and_unknown_prices ... ok
test pricing::tests::slow_report ... ignored
test pricing::tests::four_dishes_total ... ok
test pricing::tests::tip_is_ten_percent_more ... ok
test pricing::tests::with_result ... ok
test pricing::tests::panics_on_unknown_dish - should panic ... ok

test result: ok. 5 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out

running 2 tests
test public_api_totals_four_dishes ... ok
test public_api_prices_yam ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out

   Doc-tests bill_core

running 1 test
test core/src/pricing.rs - pricing::total_of (line 6) ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

## The bill workspace: the count and the finish line
<!-- bite: b8c0ba88-232b-4d9e-861e-144c9eb9588e -->

Count the suite as it ran: $6$ unit tests with $5$ passed and $1$ ignored, $2$ integration tests passed, $1$ doc test passed — $8$ passed in all, plus the ignored one. `cargo test -- --ignored` runs that ninth test (`slow_report`) on its own. The feature flag shows in the run lines exactly as compiled: without `--features report-line` the second line does not exist, because the code behind `#[cfg(feature = "report-line")]` was never compiled into the binary.

**Done when** `bill/` holds the workspace above, `cargo run -p bill` prints the one total line, the flagged run prints both, and `cargo test` ends with the three `test result: ok` lines counted here.
## Seeing the workspace
<!-- bite: 91e87e5c-db72-44f1-93ac-8d23a84339a3 -->

The bill's new shape pictured — one workspace root, a library crate with its modules and tests, and the thin app that depends on it by path:

![The bill workspace pictured as a workspace root manifest holding members core and app, the core library crate with lib menu pricing and its tests folder, and the app binary crate depending on the core by path and printing a report](images/rust-module-workspace.svg)

## Testing
<!-- bite: c3334309-4778-4562-b2f7-91ac529602e4 -->

**Unit tests live in the same file as the code**, in a `#[cfg(test)] mod tests`. That's idiomatic, not a compromise — it lets them test private functions, which most languages can't. The `pricing.rs` above is the pattern whole: `#[cfg(test)]` means the module is compiled only during `cargo test`, `use super::*` brings the code under test into scope, and inside it sit the four shapes worth knowing:

```rust
// fragments — the assertion spellings, all exercised by the tests above.
assert!(cond);
assert_eq!(a, b);
assert_ne!(a, b);
assert!(cond, "custom message with {value}");
```

The assertion macros print both values on failure, so there's no assertion-library debate like [[languages/02-go/11-testing-and-benchmarking|Go's]]. A test may also return a `Result` (used in `with_result` above: the first `Err` fails the test with that message), carry `#[should_panic(expected = "…")]` when a panic is the expected behaviour, or carry `#[ignore]` to run only under `--ignored` — all three run whole in the bill suite just counted.

## Testing: integration tests and commands
<!-- bite: d5118196-cb72-412a-bba7-f1489b5a7fbb -->

From inside the code to outside the crate. **Integration tests** go in `tests/`, one crate per file, and can only use your public API — which is a useful forcing function for API design. The `report.rs` above is the shape whole: import the crate by name, call only `pub` items, assert.

```bash
# fragments — the everyday spellings. `cargo test` and `-- --ignored` ran
# above with their real output; the rest are the standard forms.
cargo test
cargo test -- --nocapture       # show println! output
cargo test adds                 # filter by name
cargo test -- --test-threads=1  # tests run in PARALLEL by default
cargo test --doc                # just the doc tests
```

Tests run in parallel by default — the opposite of most frameworks — which is only safe because of `Send`/`Sync`. Shared mutable state between tests won't compile.

## Testing: the ecosystem crates
<!-- bite: f497f439-cf37-4693-88d0-2ef28fd7ea67 -->

Beyond the built-in harness, the lanes the ecosystem adds:

```rust
// fragments — named landscape, not run in this lesson. Criterion is lesson
// 18's subject, where its absence from this machine's crate cache is stated.
proptest / quickcheck    // property-based testing
insta                    // snapshot testing — excellent for parsers and serialisers
mockall                  // mocking, when you can't hand-roll a fake
rstest                   // parameterised tests and fixtures
criterion                // statistical benchmarking → 18-performance
cargo-nextest            // a much faster test runner
```

Hand-rolled fakes work as well as they do in Go — implement the trait with a test struct. Reach for `mockall` only for large traits.

## Worked example 1: visibility doors in one file
<!-- bite: 793e2cdd-b143-4335-b838-859cc58a74da -->

Save as `bill-experiments/visibility_check.rs` and run it from `bill-experiments/` with `rustc --edition 2021 visibility_check.rs && ./visibility_check`. Two inline modules, three visibility levels called from three places:

```rust
mod kitchen {
    pub fn price_of(dish: &str) -> u32 {
        match dish {
            "jollof" => 1500,
            "beans" => 900,
            "yam" => 800,
            "salad" => 700,
            _ => 0,
        }
    }

    pub(crate) fn total_of(prices: &[u32]) -> u32 {
        prices.iter().sum()
    }

    fn secret_recipe() -> &'static str {
        "cardamom"
    }

    pub fn kitchen_secret() -> &'static str {
        secret_recipe()
    }
}

mod front {
    use crate::kitchen::price_of;

    pub(crate) fn menu_total(dishes: &[&str]) -> u32 {
        dishes.iter().map(|dish| price_of(dish)).sum()
    }
}

fn main() {
    let dishes = ["jollof", "beans", "yam", "salad"];
    let prices: Vec<u32> = dishes.iter().map(|dish| kitchen::price_of(dish)).collect();
    println!("prices {prices:?}");
    println!("crate-visible total {}", kitchen::total_of(&prices));
    println!("front total {}", front::menu_total(&dishes));
    println!("kitchen says {}", kitchen::kitchen_secret());
}
```

Both `kitchen_secret` and `front::menu_total` are `pub(crate)` or `pub` doorways over private code — `secret_recipe` itself is called only inside `kitchen`, by the public function that fronts it.

## Worked example 1: the trace
<!-- bite: 6b837397-05d9-4c04-a14f-01f86905c42e -->

```text
prices [1500, 900, 800, 700]
crate-visible total 3900
front total 3900
kitchen says cardamom
```

Three callers, three doors. `main` reads the `pub` price through the kitchen's public face. The `pub(crate)` total is callable from anywhere in this one crate — `main` and `front` alike — but would vanish for an outside crate. And the secret reaches `main` only as the return value of the `pub` function whose whole job is to hand it over; the private original was never named outside its module.

## Worked example 2: the doors refusing
<!-- bite: 8838018c-bbf0-496c-944f-4c72794ce025 -->

Two complete programmes, each an **intentional failure**. First, the private function named from outside its module. Save as `bill-experiments/private_fail.rs` and run `rustc --edition 2021 private_fail.rs` from `bill-experiments/`:

```rust
mod kitchen {
    fn secret_recipe() -> &'static str {
        "cardamom"
    }

    pub fn kitchen_secret() -> &'static str {
        secret_recipe()
    }
}

fn main() {
    println!("secret: {}", kitchen::secret_recipe());
}
```

## Worked example 2: the refusal
<!-- bite: 848bc9ad-30bd-490c-90c1-921303503d12 -->

The compiler's answer to naming the private original:

```text
error[E0603]: function `secret_recipe` is private
  --> private_fail.rs:12:37
   |
12 |     println!("secret: {}", kitchen::secret_recipe());
   |                                     ^^^^^^^^^^^^^ private function
```

`kitchen_secret`, the public doorway, compiles fine; the refusal is only for naming the private original. Widen the item, or add a doorway — those are the only two repairs the language offers, and the refusal says which name it is protecting.

## Worked example 2: the crate door refusing from outside
<!-- bite: 730f70f4-a222-4704-bdd5-0034b16287ad -->

Second, an integration test reaching for a `pub(crate)` item. Save temporarily as `bill/core/tests/bad_api.rs` in the workspace above and run `cargo test --test bad_api` from `bill/`. This file is an **intentional failure** and is deleted after:

```rust
use bill_core::pricing::total_with_tip;

#[test]
fn sneaks_crate_item() {
    assert_eq!(total_with_tip(&["jollof"], 10), 1650);
}
```

## Worked example 2: the crate refusal, read
<!-- bite: a2f010d5-4fb6-41e6-8895-3295aed0c348 -->

The same refusal, one boundary further out:

```text
error[E0603]: function `total_with_tip` is private
  --> core/tests/bad_api.rs:1:25
   |
1 | use bill_core::pricing::total_with_tip;
   |                         ^^^^^^^^^^^^^^ private function
   |
   = note: the function `total_with_tip` is defined here
  --> core/src/pricing.rs:13:1
```

The same E0603, one boundary further out. Inside pricing's own unit tests the call is legal — `pub(crate)` and same-crate — which is why `tip_is_ten_percent_more` passed in the suite above. From an integration crate it is private, and the repair the suite already uses is the public wrapper `totals_with_ten_percent_tip`.

**Done when** both refusals have been reproduced, the temporary `bad_api.rs` has been deleted, and `cargo test` in `bill/` is green again with its three `ok` lines.

## Documentation
<!-- bite: 6630e92c-7199-4690-bea2-afa001a70fa2 -->

```rust
// fragment — the doc spellings. The bill's pricing.rs above runs its own
// `# Examples` block whole, as the doc-test line in the suite output shows.
//! Crate-level docs, at the top of lib.rs

/// Adds two numbers.
///
/// # Examples
/// ```
/// assert_eq!(mylib::add(2, 2), 4);
/// ```
///
/// # Panics
/// Panics if the result overflows.
///
/// # Errors
/// Returns `Err` if the input is negative.
pub fn add(a: i32, b: i32) -> i32 { a + b }
```

## Documentation: building and running the examples
<!-- bite: 98ee1eef-d0b1-4848-95e4-d309622f697a -->

The commands that render those docs and run their examples:

```bash
# fragments — the two doc commands. `cargo doc` was run on bill-core for this
# lesson (without --open, on a headless machine) and built its HTML pages.
cargo doc --open        # your crate AND all dependencies, offline
cargo test --doc        # run the examples
```

**Doc examples are compiled and run as tests.** Documentation that can't rot, because CI fails when it does. The `# Panics`, `# Errors` and `# Safety` headings are universal conventions worth following — [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s `# Safety` contract is the same family.

`#![warn(missing_docs)]` at the crate root enforces documentation on public items.

## The Rust in this lesson
<!-- bite: 2402472a-7bd2-4a3d-a507-ddc639b9a53c -->

1. **Modules are namespaces with doors**: everything starts private, `pub` opens an item to the crate's users, `pub(crate)` shares it inside the crate without publishing it, and a child module can see its parent's private items while the reverse is false.
2. **A package is a manifest, a crate is a compilation**: at most one library per package, any number of binaries, and the library-plus-thin-binary shape exists because tests and benchmarks can only link the library.
3. **Cargo pins and switches**: `Cargo.lock` fixes exact versions, caret `"1.0"` means at least $1.0.0$ and below $2.0.0$, and feature flags gate code at compile time behind `#[cfg(feature = "…")]`.
## The Rust in this lesson: continued
<!-- bite: cf6a9fe1-a1ba-4f7a-bb62-2864c67ed878 -->

4. **A workspace shares the root**: one lockfile, one `target/`, versions declared once — and crates, unlike modules, compile in parallel.
5. **Testing is built in, in three kinds**: unit tests beside the code (private items included), integration tests in `tests/` against the public API alone, and doc tests inside the documentation; all run in parallel by default.
6. **Visibility refusals are design feedback**: E0603 at a crate boundary means the public API needs a doorway — in the bill, the `pub(crate)` helper got a public wrapper instead of a wider door.

## Common pitfalls and traps
<!-- bite: efb5fbf9-28ac-4e33-a249-aa94234bfae0 -->

1. **Making everything `pub` to stop fighting the compiler.** Each `pub` is a promise to every future version of the crate. Start private, widen to `pub(crate)` when a sibling needs it, and publish only the doorway the API truly offers.
2. **Putting logic in `main.rs` and wondering why tests cannot reach it.** Integration tests link the library crate; a binary-only package has nothing for them to link. The thin-binary shape is not ceremony — it is what makes the logic testable from outside.
3. **Testing through `pub(crate)` items from `tests/`.** The integration crate is outside your crate and the call is E0603, however reasonable the test looks. Either the item earns a public doorway, or the test moves inside as a unit test.
## Common pitfalls and traps: continued
<!-- bite: b3e67094-b9b8-4ede-baec-2f889d482904 -->

4. **Leaving the default feature set fat.** `"full"`-style flags pull in far more than most projects use and are the main cause of long compile times. Narrow them; the ledger is visible in `Cargo.toml`.
5. **Sharing mutable state between parallel tests.** Tests run in parallel by default and their harness shares a process. Global mutable state makes failures order-dependent; `Send`/`Sync` keep the type system honest, but shared files and ports still collide by hand.
6. **Writing doc examples that stopped compiling.** They are tests — `cargo test` runs them and CI fails on rot. If an example is decorative only, it belongs in prose, not in a fenced block under `# Examples`.

## Check your understanding
<!-- bite: 5ad5ea94-32f1-4800-99af-f60c681a04bd -->

Try each one before you open the answer.

1. <!-- q: exact id="95b6743f" answer="2" accept="2|two" -->
   The bill workspace's `core/tests/report.rs` holds integration tests. Type how many `#[test]` functions it contains.
   <details><summary>Answer</summary>

   $2$. `public_api_totals_four_dishes` and `public_api_prices_yam` — the two that ran as the integration line of the suite, $2$ passed.

   </details>

2. <!-- q: mcq id="c7e12dce" -->
   An item with no visibility modifier — plain `fn helper()` — is callable from where?
   - [ ] Anywhere in the crate, like `pub(crate)`
   - [x] Only inside its own module and that module's children
   - [ ] From any crate that depends on this one

   <details><summary>Answer</summary>

   Private by default, stricter than most languages: the module itself and its descendants. Widening to `pub(crate)` or `pub` is a deliberate, item-by-item decision.

   </details>

3. <!-- q: gap id="18fe5d11" answers="crate" accept="crate" -->
   `pub(crate)` makes an item visible within this ___ only, without committing it to the public API.
   <details><summary>Answer</summary>

   The crate. It is the workhorse level: siblings inside bill-core share the item, while an integration test crate — a different crate — is refused with E0603.

   </details>

4. <!-- q: exact id="d8f39aeb" answer="E0603" accept="e0603" -->
   An integration test imports a `pub(crate)` function from the library. Type the error code.
   <details><summary>Answer</summary>

   E0603, function is private. The `pub(crate)` boundary is a crate boundary, and a file in `tests/` is its own crate on the far side of it.

   </details>

5. <!-- q: mcq id="6e342e6f" -->
   What does `cargo run -p bill --features report-line` change about the binary?
   - [x] The `#[cfg(feature = "report-line")]` line is compiled in and prints the extra report line
   - [ ] A runtime setting is switched and the same binary behaves differently
   - [ ] Cargo downloads the report-line crate

   <details><summary>Answer</summary>

   Features are compile-time conditional compilation. Without the flag the gated code is never compiled and the line cannot print; with it, the code is part of the binary.

   </details>

6. <!-- q: open id="6717d8f9" -->
   In your own words: why does Rust put integration tests in their own crates, and what design pressure does that create?
   <details><summary>Answer</summary>

   Model answer: a `tests/` file is a separate crate that links only the library's public API, exactly as an outside user would. The pressure is honesty about the doorway: anything the test needs must be `pub`, so a missing doorway shows up as E0603 at test-writing time rather than as a private back channel — and the fix (a deliberate public wrapper, as with `totals_with_ten_percent_tip`) improves the API instead of leaking internals.

   </details>

## Check your understanding: worked problems
<!-- bite: 71ccd552-365b-4957-a852-3ad829645ea5 -->

1. <!-- q: exact id="364a4786" answer="4290" accept="4290" -->
   ```rust
   let total = total_with_tip(&["jollof", "beans", "yam", "salad"], 10);
   ```
   Inside bill-core the subtotal is $3900$ and the tip is $10\%$. Type the returned total.
   <details><summary>Answer</summary>

   $4290$. One operation per line: the tip is $3900 \times 10 / 100 = 390$, then $3900 + 390 = 4290$ — the `tip_is_ten_percent_more` assertion.

   </details>

2. <!-- q: gap id="0dca922d" answers="2.0.0" accept="2.0.0|2" -->
   The version requirement `"1.0"` means at least $1.0.0$ and strictly below ___.
   <details><summary>Answer</summary>

   $2.0.0$. Caret semantics: the leftmost non-zero component is fixed, so `"1.0"` admits $1.0.0$ up to but not including $2.0.0$ — and `Cargo.lock` then pins which of those was built.

   </details>

3. <!-- q: exact id="9fb3d5f9" answer="5" accept="5|five" -->
   The bill's unit-test run prints `running 6 tests` and `test result: ok. 5 passed; 0 failed; 1 ignored`. Type the number of unit tests that passed.
   <details><summary>Answer</summary>

   $5$. Six ran, one was ignored (`slow_report`), and $6 - 1 = 5$ passed — the ignored test runs only under `-- --ignored`.

   </details>

4. <!-- q: mcq id="22c20644" -->
   ```rust
   pub use pricing::total_of;
   ```
   in `core/src/lib.rs`. What does this line do for the app crate?
   - [ ] Copies the function's code into the app
   - [x] Re-exports it so the app can write `bill_core::total_of` — the re-export joins bill-core's public API
   - [ ] Marks the function `pub(crate)` for the whole workspace

   <details><summary>Answer</summary>

   A `pub use` is a doorway: the same item, reachable at the shorter path, and part of the lib's public surface. The app's `use bill_core::total_of;` is legal because of exactly this line.

   </details>

## Practice — independent task
<!-- bite: dd37fcd1-532f-4502-9196-2f4bd0f7f4b7 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Add a unit test inside `pricing.rs` proving the tip total for one dish, calling the `pub(crate)` helper directly.
2. Try the same call from `core/tests/report.rs` body (not the shipped file), reproduce E0603, then fix it with the public wrapper — and delete nothing that shipped.
3. Toggle the `report-line` feature both ways and predict each run's lines before running.
## Practice — independent task: continued
<!-- bite: b47dd7c7-cbf1-4220-a4ba-b5ce9c7ef8e0 -->

4. Write a doc example in `menu.rs` on `price_of` and watch it appear in the doc-test count.

**Done when** your unit test runs inside the crate, your integration attempt has met E0603 and been repaired through the public API, both feature runs match your predictions, and `cargo test` shows one more doc test than the $8$ passed counted in this lesson.

## Your project so far
<!-- bite: 8346b8c6-9f58-45f0-9df3-deafddfd943d -->

```text
bill/
├── Cargo.toml                  ← lesson 16: workspace root, members core and app, resolver 2
├── core/
│   ├── Cargo.toml              ← lesson 16: the bill-core library package
│   ├── src/
│   │   ├── lib.rs              ← lesson 16: crate docs, modules menu and pricing, total_of re-export
│   │   ├── menu.rs             ← lesson 16: price_of table, unknown dishes 0, one unit test
│   │   └── pricing.rs          ← lesson 16: totals, pub(crate) tip helper, panicking price, five unit tests and a doc example
│   └── tests/
│       └── report.rs           ← lesson 16: two integration tests against the public API alone
└── app/
    ├── Cargo.toml              ← lesson 16: the bill binary package, path dependency on bill-core, report-line feature
    └── src/
        └── main.rs             ← lesson 16: thin binary printing the report, one line behind the feature flag
```

## Your project so far: the experiments
<!-- bite: 3c3ba18b-bf53-4fed-b65b-65679a70fe77 -->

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
├── const_check.rs              ← lesson 10 worked example 3: const sum stamps, Matrix, thin-wrapper read_orders, ?Sized, PhantomData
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
├── call_outside.rs             ← lesson 15 worked example 5: unsafe fn called bare, refused with E0133
├── visibility_check.rs         ← lesson 16 worked example 1: pub, pub(crate) and private doors called from three places
└── private_fail.rs             ← lesson 16 worked example 2: private function named from outside, refused with E0603
```

## Tradeoffs, limits and extensions
<!-- bite: c963f572-46f7-452a-a097-9c842704c8a5 -->

Modules trade a flat namespace for doors you must maintain: every widening is API, and the discipline is mostly social — the compiler enforces the doors you built, not the ones you should have. Workspaces trade one-package simplicity for shared versions and parallel builds, and make sense exactly when the crates are developed together; a published library plus its consumers is the opposite shape and belongs in separate repositories. Feature flags trade compile-time choice for a matrix of configurations to keep compiling — every flag doubles the states a test suite must cover, which is why the flag here gates a print line and nothing load-bearing.

The honest boundary of this lesson is its dependency list: empty. The workspace, the flags and all three test kinds ran with the standard library alone, so nothing here measured what dependency fetching, version unification or a fat `"full"` feature set actually cost. Those costs are real and named in the Cargo section; they are simply not the bill's yet.

## Before moving on
<!-- bite: bc4f8516-8771-478c-bb01-c214db5fdc0e -->

The bill now stands in a workspace: a library with doors at three levels, a binary thin enough to read at a glance, a feature flag switching one line at compile time, and $8$ passing tests across three kinds with a ninth ignored — each refusal along the way (E0603 at both boundaries) having produced a doorway instead of a wider door. One piece of everyday Rust the bill still lacks is the code that writes code: `println!` has appeared in every lesson so far without once being explained. Opening that box is the next lesson's work.

**Next:** [[languages/03-rust/17-macros|17 — Macros]]. `macro_rules!`, hygiene, and a derive macro built for real over the bill's own types.

## Related
<!-- bite: 32d9d8e0-da4e-40ca-8273-413ae77afcdf -->
- [[languages/03-rust/18-performance-and-zero-cost|Performance]] — release profiles and benchmarking
- [[languages/02-go/12-modules-and-project-layout|Go: Modules and Layout]] — a different packaging model
- [[devops/05-ci-cd/08-ci-pipelines|CI Pipelines]] — wiring `cargo test`, `clippy` and `fmt` into gates
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: a4aff26e-ff20-426d-b5fc-54585297dbf9 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0 — `visibility_check.rs` and the intentional `private_fail.rs` (E0603) with the standard library alone; the restructured `bill/` workspace (`bill-core` library plus thin `bill` binary, standard library only, no dependencies to fetch) run as printed: `cargo run -p bill` one line, `--features report-line` two lines, and `cargo test` with $5$ unit tests passed and $1$ ignored, $2$ integration tests passed, $1$ doc test passed; `cargo test -- --ignored` ran the ignored ninth test green; `cargo doc` (without `--open`, headless) built bill-core's pages. The temporary integration-test refusal was run for real and removed: E0603 for `total_with_tip` from `core/tests/bad_api.rs`, as quoted. Corrections and limits against the original text: the manifest, feature-wiring and workspace sketches are kept as labelled fragments (the runnable versions are the bill workspace's own manifests); the testing-command list and ecosystem crates are fragments or named landscape, not run; and the original `mod.rs` discussion is carried as prose fact, with the file-form modules demonstrated by the workspace itself.
- **Level:** Intermediate. **Covers:** Code organisation, the package manager, and a testing story that's mostly built in. `[reference]` material, run-verified as above; the `bill/` programme remains the learner project built inside these lessons, not production experience.
