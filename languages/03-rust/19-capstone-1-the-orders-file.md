---
id: b1e4149a-ec0e-4775-a9a3-4b39fb99eac5
---

# Capstone 1: The Orders File Parser

**The capstone gathers the `bill/` spine into one finished programme, `billroom/`, starting with its workspace, macro price table, and orders-file parser.**

## Before you start
<!-- bite: a88dd885-4b40-406f-883c-ce45ddc660a9 -->

You need the `?` operator and typed failures from [[languages/03-rust/07-option-and-result|07 — Option and Result]], error enums that carry their source from [[languages/03-rust/08-error-handling-in-practice|08 — Error Handling in Practice]], the workspace layout from [[languages/03-rust/16-modules-cargo-and-testing|16 — Modules, Cargo and Testing]], and declarative macros from [[languages/03-rust/17-macros|17 — Macros]]. You should be able to say what `cargo test` runs in a workspace and what a `macro_rules!` repetition expands to.

After this lesson you will be able to:

1. Lay out the `billroom/` workspace: one root manifest, a `billroom-core` library, and a thin `billroom` binary.
2. Parse an orders file of `id,dish,qty` lines into `Order` values, skipping blanks and comments.
3. Report a malformed line as a typed error carrying its line number and text, through `?` and a hand-written conversion.
4. Generate `price_of` and `is_known` from one macro table, so the two lookups cannot disagree.

## What the capstone is
<!-- bite: 8fd0618a-cc4c-4c60-86d3-3985fb2d8972 -->

Eighteen lessons built one mechanism at a time on the same `bill/` programme, and [[languages/03-rust/18-performance-and-zero-cost|18 — Performance and Zero-Cost Abstractions]] closed by naming what a language subject still owes: a larger build at the end that assembles everything taught, with the filling-in left to the learner. That build is `billroom/`. It reads a file of orders, prices them in parallel, totals them through a small C library, and writes a report nobody can catch half-written. This part lays its foundations: the workspace, the price table, the parser, and a binary that prints what it read, nothing more yet.

## Think of it like this
<!-- bite: 599abc4e-b298-4f21-8b30-e903f4f1fabe -->

Think of the counter ticket pad in a busy restaurant. Each ticket is one line: which table, which dish, how many. The tickets stack through the shift, and at close the counter reads the pile top to bottom, prices every line, and writes the day's takings on one sheet. A ticket that cannot be read is not guessed at: it is held up, with its place in the pile named, so a person can fix the handwriting.

**Where the analogy stops working.** A person reading tickets can ask the cook what a smudge means. The parser cannot: every malformed line comes back as a typed error with its line number, and fixing it means fixing the file, never loosening the parser to guess.

## Where we stopped
<!-- bite: 92a12307-d036-4922-bfe6-eeea0bbc9b76 -->

`bill/` is the [[languages/03-rust/18-performance-and-zero-cost|lesson 18]] workspace — `core/` holding `bill-core` with its macro-generated menu, `app/` holding the thin binary, the full suite green — and `bill-experiments/` holds every experiment file from [[languages/03-rust/02-language-fundamentals|lesson 02]] to [[languages/03-rust/18-performance-and-zero-cost|lesson 18]]. The capstone does not rewrite that workspace; it gathers its mechanisms into a new programme beside it. By the end of the three capstone lessons, `bill/`'s parser errors, macro table, scoped threads, real C call, workspace layout and measured bench all run inside one `billroom/` tree.

## Terms used in this lesson
<!-- bite: 1fa64639-780b-41e2-a274-58fb65e350bf -->

1. **Orders file**: The text input `billroom/` reads. One order per line as `id,dish,qty`, with blank lines and lines starting with `#` allowed and skipped.
2. **Parser**: The code that turns the file's text into `Order` values, or stops at the first line it cannot read and says which line that was.
3. **Error enum**: One enum type whose variants are the ways this crate can fail — a file that cannot be read, a line with the wrong shape, a number that does not parse, a dish nobody stocks.
4. **Line number**: The $1$-based position of a line in the file, kept in every syntax error so the person fixing the file knows where to look.
## Terms used in this lesson: continued
<!-- bite: d04c513e-81b3-421b-b85e-cf5965e4324b -->

5. **Macro table**: One `dish_table!` invocation listing each dish and price once, expanding into both `price_of` and `is_known`, so the two functions can never disagree about the menu.
6. **Workspace member**: One package under the root manifest. `billroom/` has two: the library `billroom-core` and the binary `billroom` that depends on it by path.

## Step 1: the workspace root and the two manifests
<!-- bite: 8e1ddc75-4dd1-4a91-ab48-a9374c4b7cd0 -->

The layout is [[languages/03-rust/16-modules-cargo-and-testing|lesson 16]]'s, unchanged in shape: a root manifest naming the members, a library package, and a thin binary package. Save the root first, as `billroom/Cargo.toml`:

```toml
[workspace]
members = ["core", "app"]
resolver = "2"
```

Then `billroom/core/Cargo.toml` — no dependencies at all, because the core is standard library plus the C library [[languages/03-rust/20-capstone-2-threads-the-c-boundary-and-the-report|lesson 20]] adds:

```toml
[package]
name = "billroom-core"
version = "0.1.0"
edition = "2021"
```

And `billroom/app/Cargo.toml`, depending on the core by path:

```toml
[package]
name = "billroom"
version = "0.1.0"
edition = "2021"

[dependencies]
billroom-core = { path = "../core" }
```

**Done when** the three manifests are saved and `cargo metadata` from inside `billroom/` runs without complaint.

## Step 2: the orders file
<!-- bite: cdd9d28a-9b73-4e41-a543-e4fd96b8e251 -->

Save the sample input as `billroom/orders.txt`:

```text
# id,dish,qty
1,jollof,2
2,beans,1
3,yam,3
4,salad,1
```

The contract is exact, and the parser below is written to it: the first line is a comment naming the columns, blank lines are allowed anywhere, and every other line is three comma-separated fields — a numeric id, a dish name, a numeric quantity. Spaces around fields are trimmed. A line that is not three fields, or whose id or quantity is not a number, stops the parse at that line.

**Done when** the file is saved with its comment line and four orders.

## Step 3: the macro price table
<!-- bite: 95083cd3-9585-48b8-8f74-1179f270cf98 -->

Save as `billroom/core/src/menu.rs`. One invocation generates both lookups from the four rows, exactly as [[languages/03-rust/17-macros|lesson 17]]'s bill menu worked:

```rust
//! The dish price table. One table generates both lookups, so they
//! cannot disagree with each other.

macro_rules! dish_table {
    ($($dish:literal => $price:expr),+ $(,)?) => {
        pub fn price_of(dish: &str) -> Option<u32> {
            match dish {
                $( $dish => Some($price), )+
                _ => None,
            }
        }

        pub fn is_known(dish: &str) -> bool {
            matches!(dish, $($dish)|+)
        }
    };
}

dish_table! {
    "jollof" => 1500,
    "beans" => 900,
    "yam" => 800,
    "salad" => 700,
}

#[cfg(test)]
mod tests {
    use super::{is_known, price_of};

    #[test]
    fn prices_come_from_the_table() {
        assert_eq!(price_of("jollof"), Some(1500));
        assert_eq!(price_of("yam"), Some(800));
        assert_eq!(price_of("pizza"), None);
    }

    #[test]
    fn known_matches_price() {
        assert!(is_known("beans"));
        assert!(!is_known("pizza"));
        assert_eq!(is_known("salad"), price_of("salad") == Some(700));
    }
}
```

**Done when** the two unit tests in the file are understood line by line: the macro stamps four `match` arms and four `matches!` alternatives from the one table.

## Step 4: the parser and its error enum
<!-- bite: 57bbb086-1234-49a4-ae36-73c2e8be0850 -->

Save as `billroom/core/src/orders.rs`. Syntax lives here and dish checking does not: the parser accepts any non-empty dish name, because knowing the menu is the next lesson's pricing step, not the reader's job.

```rust
//! Reading the orders file: one order per line as `id,dish,qty`.
//! Blank lines and lines starting with `#` are skipped. Syntax errors
//! carry the line number; dish names are checked later, at enrichment.

use std::fmt;
use std::path::Path;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u32,
    pub dish: String,
    pub qty: u32,
}

#[derive(Debug)]
pub enum BillroomError {
    Io(std::io::Error),
    BadLine { line: usize, text: String },
    BadNumber { line: usize, field: &'static str, text: String },
    UnknownDish { id: u32, dish: String },
}

impl fmt::Display for BillroomError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            BillroomError::Io(e) => write!(f, "reading orders: {e}"),
            BillroomError::BadLine { line, text } => {
                write!(f, "bad line {line}: {text}")
            }
            BillroomError::BadNumber { line, field, text } => {
                write!(f, "bad {field} on line {line}: {text}")
            }
            BillroomError::UnknownDish { id, dish } => {
                write!(f, "unknown dish for order {id}: {dish}")
            }
        }
    }
}

impl std::error::Error for BillroomError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            BillroomError::Io(e) => Some(e),
            _ => None,
        }
    }
}

impl From<std::io::Error> for BillroomError {
    fn from(e: std::io::Error) -> Self {
        BillroomError::Io(e)
    }
}

pub fn parse_orders(text: &str) -> Result<Vec<Order>, BillroomError> {
    let mut orders = Vec::new();
    for (index, raw) in text.lines().enumerate() {
        let line = index + 1;
        let trimmed = raw.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        let parts: Vec<&str> = trimmed.split(',').collect();
        if parts.len() != 3 {
            return Err(BillroomError::BadLine {
                line,
                text: trimmed.to_string(),
            });
        }
        let id: u32 = parts[0].trim().parse().map_err(|_| BillroomError::BadNumber {
            line,
            field: "id",
            text: parts[0].trim().to_string(),
        })?;
        let qty: u32 = parts[2].trim().parse().map_err(|_| BillroomError::BadNumber {
            line,
            field: "quantity",
            text: parts[2].trim().to_string(),
        })?;
        let dish = parts[1].trim();
        if dish.is_empty() {
            return Err(BillroomError::BadLine {
                line,
                text: trimmed.to_string(),
            });
        }
        orders.push(Order {
            id,
            dish: dish.to_string(),
            qty,
        });
    }
    Ok(orders)
}

pub fn parse_orders_file(path: &Path) -> Result<Vec<Order>, BillroomError> {
    let text = std::fs::read_to_string(path)?;
    parse_orders(&text)
}

#[cfg(test)]
mod tests {
    use super::parse_orders;

    #[test]
    fn parses_orders_and_skips_comments() {
        let text = "# id,dish,qty\n1,jollof,2\n\n2,beans,1\n";
        let orders = parse_orders(text).unwrap();
        assert_eq!(orders.len(), 2);
        assert_eq!(orders[0].dish, "jollof");
        assert_eq!(orders[1].qty, 1);
    }

    #[test]
    fn bad_quantity_names_its_line() {
        let err = parse_orders("1,jollof,two\n").unwrap_err();
        assert_eq!(err.to_string(), "bad quantity on line 1: two");
    }

    #[test]
    fn a_line_with_two_fields_is_bad() {
        let err = parse_orders("1,jollof\n").unwrap_err();
        assert_eq!(err.to_string(), "bad line 1: 1,jollof");
    }
}
```

**Done when** you can point at the three unit tests and say which variant each failure returns, and why the `From` impl is what lets `parse_orders_file` write `?` on the file read.

## Step 5: the library root, for now
<!-- bite: 12bb992f-b365-43fc-ad50-3f1748e57eb0 -->

Save as `billroom/core/src/lib.rs`. It declares only the two modules that exist after this lesson and re-exports their public items; [[languages/03-rust/20-capstone-2-threads-the-c-boundary-and-the-report|lesson 20]] prints the final version with the new modules added.

```rust
//! billroom-core, at the end of capstone lesson 1: the macro price
//! table and the orders-file parser. Pricing, threads, the C call
//! and the report arrive in the next lesson.

pub mod menu;
pub mod orders;

pub use menu::{is_known, price_of};
pub use orders::{parse_orders, parse_orders_file, BillroomError, Order};
```

**Done when** the library compiles on its own with `cargo check -p billroom-core` from inside `billroom/`.

## Step 6: the thin binary that prints what it read
<!-- bite: 1c5cfd5f-7461-445e-b8a5-16dc029f5189 -->

Save as `billroom/app/src/main.rs`. It is deliberately small — read the file, print the orders, stop — because the pricing stages are the next lesson's assembly, and a foundation that cannot run is not a foundation:

```rust
use billroom_core::{parse_orders_file, BillroomError};
use std::path::PathBuf;

fn run() -> Result<(), BillroomError> {
    let input = PathBuf::from(
        std::env::args()
            .nth(1)
            .unwrap_or_else(|| "orders.txt".to_string()),
    );
    let orders = parse_orders_file(&input)?;
    for order in &orders {
        println!("{} {} x{}", order.id, order.dish, order.qty);
    }
    println!("{} orders", orders.len());
    Ok(())
}

fn main() {
    if let Err(e) = run() {
        eprintln!("Error: {e}");
        std::process::exit(1);
    }
}
```

**Done when** the binary is saved and you can say which line reads the path argument and which line turns a parse failure into exit code $1$.

## Worked build: five tests and four orders
<!-- bite: 83fc8d9a-76e2-497f-babe-d67c587ba0a7 -->

Run both commands from inside `billroom/`:

```bash
cargo test --offline
cargo run --offline -p billroom -- orders.txt
```

## Worked build: five tests and four orders: the outputs
<!-- bite: 2d2a7dac-e8ec-4df8-b0bc-795807382f71 -->

The test run ends with the library's five unit tests passing — two from `menu`, three from `orders` — and zero integration or doc tests so far, because neither kind exists yet. The run prints the four orders in file order and then their count:

```text
1 jollof x2
2 beans x1
3 yam x3
4 salad x1
4 orders
```

A missing file stops through the `Io` variant on the error stream, exit code $1$:

```text
Error: reading orders: No such file or directory (os error 2)
```

**Done when** five tests pass, the four orders print as above, and the missing-file run has been seen failing with that exact line.

## Seeing the pipeline so far
<!-- bite: f0959db2-dea4-48b2-b5d5-5ccbbffeb8fa -->

The text file, the parser, the four orders and the price table pictured: the comment line is skipped by rule, errors stop at their own line, and the macro table stands ready for the pricing step.

![The capstone pipeline pictured as orders.txt with its comment line read by parse_orders which skips blank and comment lines and keeps line numbers, into four orders jollof beans yam and salad in file order, a bad line stopping with bad quantity on line 1 two, and the macro price table jollof 1500 beans 900 yam 800 salad 700 beside them](images/rust-capstone-pipeline.svg)

## The Rust in this lesson
<!-- bite: 861f8438-26b4-4ba8-b555-d7c089936076 -->

1. **A workspace of two crates**: the root names `core` and `app`, the library holds every mechanism, and the binary stays a thin caller over the public API.
2. **Syntax separated from meaning**: `parse_orders` checks shape and numbers only; whether a dish exists is decided later, where the menu lives.
3. **Errors that name their line**: `BadLine` and `BadNumber` carry the $1$-based line number and the offending text, so a person can find the fault in the file without a debugger.
## The Rust in this lesson: continued
<!-- bite: 83bcca74-d8a6-48df-9a18-768214ccc0bf -->

4. **Hand-written error plumbing**: `Display` writes the message, `source()` exposes the wrapped `io::Error`, and the `From` impl is what makes `?` convert at the read.
5. **One macro table, two functions**: `dish_table!` stamps `price_of` and `is_known` from a single list, deleting the disagreement between them by construction.
6. **Comments and blanks by rule**: lines starting with `#` and empty lines are skipped before any field logic runs, which is what makes the header and spacing free.

## Common pitfalls and traps
<!-- bite: de274917-3594-42bb-9d18-c97551b0671d -->

1. **Checking dishes inside the parser.** The parser would then need the menu, and a syntax test would fail for a pricing reason. Shape first, meaning second, each where it belongs.
2. **Losing the line number.** An error that says only "bad quantity" sends a person hunting through the whole file. The line number and the offending text are the fault's address; keep both.
3. **Guessing at malformed lines.** Skipping a line that does not parse feels forgiving and silently drops an order. The parser stops, names the line, and the file gets fixed.
## Common pitfalls and traps: continued
<!-- bite: fc410bad-9a45-4a07-abc7-e4208a3347db -->

4. **Writing the two lookups by hand.** Two hand-written functions over one menu drift apart the first time a dish is added to one and not the other. The macro table is the single place the menu exists.
5. **Making the binary do library work.** Parsing logic placed in `main.rs` cannot be unit-tested or integration-tested. The binary prints; the library decides.

## Check your understanding
<!-- bite: f863d0a2-00ba-45d2-9138-07f5434727e7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bcc36f93" -->
   The workspace root `Cargo.toml` names `core` and `app` as members. What does that buy over two unrelated packages?
   - [x] The binary crate and library crate share one `target/` and one lockfile, and build together by path dependency
   - [ ] The core crate is compiled only when the app asks for it by name
   - [ ] The two crates become one crate with two roots

   <details><summary>Answer</summary>

   One workspace, two packages: a shared lockfile and build directory, with the app depending on `billroom-core` by path — the [[languages/03-rust/16-modules-cargo-and-testing|lesson 16]] shape, reused unchanged.

   </details>

2. <!-- q: exact id="5c609ab6" answer="4" accept="4|four" -->
   `parse_orders` runs over the sample file — a comment line, then jollof, beans, yam and salad lines. Type how many `Order` values it returns.

   <details><summary>Answer</summary>

   $4$. The comment line is skipped by rule before any field logic, and the four remaining lines each parse into one order.

   </details>

3. <!-- q: gap id="51c5846f" answers="BadNumber" accept="BadNumber" -->
   A line reads `2,beans,two`. The parser stops with the variant ___ carrying line $2$ and the text `two`.

   <details><summary>Answer</summary>

   `BadNumber`, with field `quantity`. The three fields are present, so it is not a `BadLine`; the quantity field fails to parse, and the error names the line and the text that failed.

   </details>

4. <!-- q: mcq id="18438de5" -->
   Why does the parser accept `9,pizza,1` without complaint?
   - [ ] Because unknown dishes are priced at $0$ later
   - [x] Because dish checking is pricing's job, not the parser's — the parser checks shape and numbers only
   - [ ] Because `pizza` is in the macro table

   <details><summary>Answer</summary>

   The split is deliberate: syntax in the parser, meaning at enrichment. `pizza` parses cleanly and is refused later, by the step that owns the menu, with an `UnknownDish` error naming the order.

   </details>

5. <!-- q: exact id="0561d76e" answer="reading orders: No such file or directory (os error 2)" accept="reading orders: No such file or directory (os error 2)" -->
   The binary runs with a missing input path and the error prints through the `Io` variant. Type the `Error:` line's message, without the `Error:` prefix.

   <details><summary>Answer</summary>

   `reading orders: No such file or directory (os error 2)`. The `From` impl wrapped the operating system's error in `Io`, and its `Display` is the wording the run printed.

   </details>

6. <!-- q: open id="da0aeede" -->
   In your own words: what does generating both lookups from one macro table guarantee that two hand-written functions cannot, and what is the cost of the guarantee?

   <details><summary>Answer</summary>

   Model answer: there is exactly one list of dishes, so `price_of("pizza")` returning `None` and `is_known("pizza")` returning `false` are the same fact from the same source — the table is price $1500$ for jollof in both stamps or in neither. The cost is indirection: a reader must expand the macro in their head to see the two functions, where hand-written bodies can be read directly.

   </details>

## Check your understanding: worked problems
<!-- bite: 8a3f743b-e48e-42e5-a789-720bbd31fa32 -->

1. <!-- q: exact id="8a7a1f70" answer="4000" accept="4000" -->
   Yam costs $800$ a portion in the macro table. An order asks for $5$ yam. Type the line total the pricing step will compute: $5 \times 800 = ?$.

   <details><summary>Answer</summary>

   $4000$. One multiplication: $5 \times 800 = 4000$.

   </details>

2. <!-- q: exact id="ce1b9294" answer="bad quantity on line 3: two" accept="bad quantity on line 3: two" -->
   The text is three lines: `# menu`, then `1,jollof,2`, then `2,beans,two`. Type the parser error's message.

   <details><summary>Answer</summary>

   `bad quantity on line 3: two`. Line $1$ is a comment and line $2$ parses, so the failure lands on line $3$ — the comment counts in the numbering, which is why the person fixing the file looks at the third line down.

   </details>

3. <!-- q: exact id="16ebca14" answer="2900" accept="2900" -->
   One jollof at $1500$ and two salads at $700$ each. Type the combined total: $1500 + 2 \times 700 = ?$, working one operation per line.

   <details><summary>Answer</summary>

   $2900$. First the multiplication: $2 \times 700 = 1400$. Then the addition: $1500 + 1400 = 2900$.

   </details>

4. <!-- q: mcq id="c399f438" -->
   `is_known("pizza")` runs against the macro-generated functions. What does it return, and why?
   - [ ] `true`, because pizza dishes are handled by a default arm
   - [x] `false`, because no table row matches, and the same table drives `price_of` returning `None`
   - [ ] `true`, because `matches!` with a wildcard always succeeds

   <details><summary>Answer</summary>

   `false`. The generated `matches!` lists exactly the four table dishes, and `pizza` is none of them — the same absence that makes `price_of` fall through to `None`.

   </details>

## Practice — independent task
<!-- bite: 6d5b886a-48f6-4eae-9556-9b93a09cc39d -->

In `billroom/`, without looking back at the printed tests:

1. Add a fifth order line to a copy of the sample file — your choice of dish from the table — and predict the binary's five printed lines before running it.
2. Write three malformed inputs in scratch files: a two-field line on line $2$, a non-numeric id, and an empty dish field. Predict each error's variant and line before running, then run each through the binary.
## Practice — independent task: continued
<!-- bite: f2cc2a7e-fc83-4ff8-8e75-5460fe34f45b -->

3. Add one dish of your own to the macro table in a scratch copy — not in `billroom/` itself yet — and run the menu tests to see which assertion names your dish.

**Done when** the five-line prediction matches the run, all three malformed inputs fail with the predicted variant and line number, and the table experiment shows exactly which test assertions mention the new dish.

## Your project so far
<!-- bite: dff5a0e9-26b1-4f35-8440-3bbcbc2d6400 -->

The bill workspace from [[languages/03-rust/16-modules-cargo-and-testing|lesson 16]] to [[languages/03-rust/18-performance-and-zero-cost|lesson 18]] stands unchanged beside the new capstone tree. `billroom/` gathers its mechanisms: every file below is either the [[languages/03-rust/16-modules-cargo-and-testing|lesson 16]] workspace shape, [[languages/03-rust/17-macros|lesson 17]]'s macro table, or [[languages/03-rust/07-option-and-result|lesson 07]]–[[languages/03-rust/08-error-handling-in-practice|lesson 08]]'s parser-with-errors, assembled into one programme.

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
├── core/
│   ├── Cargo.toml              ← capstone 1: the billroom-core library package, no dependencies
│   └── src/
│       ├── lib.rs              ← capstone 1: menu and orders modules for now, pricing modules next lesson
│       ├── menu.rs             ← capstone 1: dish_table! generates price_of and is_known, two unit tests
│       └── orders.rs           ← capstone 1: parse_orders and parse_orders_file, BillroomError, three unit tests
└── app/
    ├── Cargo.toml              ← capstone 1: the billroom binary package, path dependency on billroom-core
    └── src/
        └── main.rs             ← capstone 1: thin binary printing the parsed orders
```

## Tradeoffs, limits and extensions
<!-- bite: 12aa84c6-b0e1-4374-8c9c-8fb6add1f3f1 -->

The parser's bargain is strictness now for certainty later: a file that is wrong in any line fails whole, at the first bad line, with its address attached — no order is ever silently dropped or guessed. The price is that the format has no quoting, no escaped commas and no header detection beyond the comment rule; a dish name containing a comma cannot be written at all. That is a named limit of a four-field ticket format, not an oversight to patch mid-capstone: the enrichment and report stages below assume exactly this contract, and widening it is a Practice-scale change, not a foundation one.

## Before moving on
<!-- bite: c71b344c-633d-4250-b4fa-c65037abba68 -->

`billroom/` now reads its orders file into typed values, with errors that name their line and a menu that exists in exactly one place. What it cannot do yet is the interesting half: price the orders in parallel, total them in C, and write a report a crash cannot tear. Those steps assemble [[languages/03-rust/13-concurrency|lesson 13]] and [[languages/03-rust/15-unsafe-and-ffi|lesson 15]] onto this foundation.

**Next:** [[languages/03-rust/20-capstone-2-threads-the-c-boundary-and-the-report|20 — Capstone 2: Threads, the C Boundary and the Report]]. Scoped-thread enrichment, the safe FFI wrapper over [[languages/03-rust/15-unsafe-and-ffi|lesson 15]]'s C library, and the atomic report write.

## Related
<!-- bite: 885eb674-211b-4b3a-8746-84c84a3225e6 -->
- [[languages/03-rust/07-option-and-result|Option and Result]] — the `?` chain the parser is built on
- [[languages/03-rust/08-error-handling-in-practice|Error Handling in Practice]] — the error enum design, hand-written here
- [[languages/03-rust/17-macros|Macros]] — the table pattern behind `dish_table!`
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: b2fdad9c-3a8c-4330-9b5c-44b46b961651 -->

- **Run-verified:** the stage built in this lesson was compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only, in a scratch `billroom/` tree before printing: `cargo test --offline` passed the five unit tests (two menu, three orders), `cargo run --offline -p billroom -- orders.txt` printed the four orders and their count exactly as quoted, and a missing input printed `Error: reading orders: No such file or directory (os error 2)` with exit code $1$. The next two capstone lessons print later versions of `lib.rs` and `main.rs`; where a file is printed twice across the capstone, the later printing is the final one.
- **Level:** Intermediate → Advanced, as capstone part 1 of 3. **Covers:** assembling the workspace, macro table and typed parser the rest of the capstone stands on. `[reference]` material, run-verified as above; no production Rust build is claimed.
