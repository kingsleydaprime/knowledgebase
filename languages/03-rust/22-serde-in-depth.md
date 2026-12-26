---
id: aae3a289-d3a6-4739-9116-5fdd8365ef1d
---

# Serde in depth

**Serde is Rust's serialisation framework: `Serialize` turns data into bytes, `Deserialize` turns bytes back into data, and the derive macros write the impls for you — so the shape you define in code is the shape that crosses the boundary.**

## Before you start
<!-- bite: ee53ab83-977d-4fea-ab15-eea98300605a -->

You need structs and enums from [[languages/03-rust/06-structs-enums-and-pattern-matching|06 — Structs, Enums and Pattern Matching]], `Result` and `?` from [[languages/03-rust/07-option-and-result|07 — Option and Result]], error types from [[languages/03-rust/08-error-handling-in-practice|08 — Error Handling in Practice]], and Cargo dependencies from [[languages/03-rust/16-modules-cargo-and-testing|16 — Modules, Cargo and Testing]]. You should be able to write a `struct Order` and say what `#[derive(...)]` does. This lesson adds `serde` and `serde_json` to `bill/`, writes the orders out as JSON, and reads them back.

## What serde is
<!-- bite: 31ece487-3823-4ae5-94ed-8ad41d9cf465 -->

Serialisation is the act of turning an in-memory value into something you can store or send — a file, a socket response, a message on a queue — and deserialisation is the trip back. Rust's standard library does not do either for you: there is no `JSON.stringify` and no `JSON.parse` built in. Serde fills that gap as a framework, not a single format:

- **`serde::Serialize`** — the trait a type implements so serde can write it out.
- **`serde::Deserialize`** — the trait a type implements so serde can build it from input.
- **`serde::derive`** — the proc-macro plugin that generates both impls from a type's definition.
- **`serde_json`** — one concrete format implementation, turning Rust values into JSON text and back.

The framework is format-agnostic: the same derived `Serialize` impl can write JSON, TOML, MessagePack or CSV, because serde talks to each format through its own `Serializer` trait. You only pay for the formats you import.

## Think of it like this
<!-- bite: 40ebc2d0-dde6-43a8-bc8d-3b6f7c26ad30 -->

Think of the kitchen dockets. An order exists on the screen as a Rust value — fields for id, dish, quantity, price. To print it on the kitchen printer, someone has to transcribe it line by line into the printer's format, and to read yesterday's dockets back, someone has to parse each line back into fields. Serde is the transcription rule written once: derive it on the `Order` struct, and every format gets the same transcription for free. The risk is the reverse direction: a docket missing the "quantity" line, or with "quantity" spelled "qty", must not silently become zero — serde makes those mismatches errors by default.

## Where we stopped
<!-- bite: 655eb6f6-aff0-4e8b-abba-e697ba23c3ce -->

`bill/src/main.rs` holds the program from [[languages/03-rust/07-option-and-result|lesson 07]]: `find_order`, `parse_quantity`, `total_for`, and a hard-coded `orders` vector printed with `println!`. Nothing crosses process boundaries yet. This lesson adds `serde` and `serde_json` to `Cargo.toml`, derives `Serialize`/`Deserialize` on `Order`, writes `orders.json`, reads it back, and round-trips a whole day's orders.

## Terms used in this lesson
<!-- bite: 7f49e40b-ac95-4e77-904c-515ec5923995 -->

1. **Serialisation**: Turning an in-memory value into a byte representation — here, JSON text — that can be stored or transmitted.
2. **Deserialisation**: Rebuilding an in-memory value from bytes, checking that the bytes match the type as they go.
3. **`Serialize` / `Deserialize`**: The two serde traits. A type that implements `Serialize` can be written out; one that implements `Deserialize` can be read in.
4. **Derive macro**: `#[derive(Serialize, Deserialize)]` generates both impls from the struct or enum definition, field by field and variant by variant.
5. **Round-trip**: Serialize a value, then deserialize the output, and confirm you get an equal value back — the basic correctness test for any serialisation code.

## Deriving the traits
<!-- bite: 3ba5c728-fc8a-40e2-920c-7ebe554c2186 -->

Add the dependencies to `bill/Cargo.toml`:

```toml
[dependencies]
serde = { version = "1.0", features = ["derive"] }
serde_json = "1.0"
```

Then derive on the `Order` struct:

```rust
use serde::{Serialize, Deserialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
struct Order {
    id: u64,
    dish: String,
    quantity: u32,
    price_cents: u32,
}
```

Deriving `Serialize` produces one `impl Serialize for Order` that writes each field in declaration order. Deriving `Deserialize` produces one `impl Deserialize<'de> for Order` that reads each field and returns an error if any is missing or the wrong type. The generated code is ordinary Rust — you can read it with `cargo expand` if you want — and it is specialised to this exact struct, so there is no reflection cost at runtime.

Serialise a single order to a JSON string:

```rust
let order = Order { id: 7, dish: "jollof rice".to_string(), quantity: 2, price_cents: 1500 };
let json = serde_json::to_string(&order)?;
println!("{json}");
// {"id":7,"dish":"jollof rice","quantity":2,"price_cents":1500}
```

And read it back:

```rust
let back: Order = serde_json::from_str(&json)?;
assert_eq!(back, order); // needs Debug + PartialEq — add them to the derive
```

`serde_json::to_string` returns `Result<String, serde_json::Error>`, and `from_str` returns `Result<T, serde_json::Error>`, so both need `?` or a match. Serde treats a malformed document as an error, not a silent guess — a missing `quantity` fails to deserialize rather than becoming zero.

## Enums and tagging
<!-- bite: 9ab63161-8ca5-48e6-989e-7d4431dd05ae -->

Enums serialise as objects by default, with an externally tagged shape:

```rust
#[derive(Serialize, Deserialize)]
enum OrderStatus {
    Pending,
    Preparing,
    Ready,
    Served,
    Cancelled,
}

// serialises as "Pending", "Preparing", … — a plain string
```

For richer enums with data, serde offers internally tagged, adjacently tagged and externally tagged representations. The externally tagged form (the default) wraps each variant in its own key:

```rust
#[derive(Serialize, Deserialize)]
enum DishKind {
    Jollof { spice_level: u8 },
    Beans,
}

// Jollof { spice_level: 3 } -> {"Jollof":{"spice_level":3}}
// Beans                    -> {"Beans":null}
```

Use `#[serde(rename = "…")]` on a field or variant to control the key name, `#[serde(skip)]` to leave a field out of both directions, and `#[serde(default)]` to fill a missing field with `Default::default()` instead of failing. `#[serde(deny_unknown_fields)]` makes reading strict: any key in the JSON that has no matching field is an error, which is how you catch typos like `"qty"` instead of `"quantity"` at the boundary.

## A whole day's orders
<!-- bite: f68cb1e3-2190-4ebf-8744-85b6cfdafffc -->

Replace `bill/src/main.rs` with a program that keeps a day's orders in a `Vec<Order>`, writes them to `orders.json`, then reads the file back and reprints the total:

```rust
use serde::{Deserialize, Serialize};
use std::fs::{File, OpenOptions};
use std::io::{BufReader, BufWriter};
use std::path::Path;

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
struct Order {
    id: u64,
    dish: String,
    quantity: u32,
    price_cents: u32,
}

fn total(orders: &[Order]) -> u32 {
    orders.iter().map(|o| o.quantity * o.price_cents).sum()
}

fn save(orders: &[Order], path: &Path) -> Result<(), serde_json::Error> {
    let file = OpenOptions::new().create(true).write(true).truncate(true).open(path)?;
    let writer = BufWriter::new(file);
    serde_json::to_writer_pretty(writer, orders)
}

fn load(path: &Path) -> Result<Vec<Order>, serde_json::Error> {
    let file = File::open(path)?;
    let reader = BufReader::new(file);
    serde_json::from_reader(reader)
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let orders = vec![
        Order { id: 7, dish: "jollof rice".to_string(), quantity: 2, price_cents: 1500 },
        Order { id: 8, dish: "beans".to_string(), quantity: 1, price_cents: 900 },
    ];

    save(&orders, Path::new("orders.json"))?;
    let back: Vec<Order> = load(Path::new("orders.json"))?;

    println!("saved {} orders, total {}", back.len(), total(&back));
    for o in &back {
        println!("  {} x {} @ {} = {}", o.quantity, o.dish, o.price_cents, o.total_cents());
    }
    Ok(())
}

impl Order {
    fn total_cents(&self) -> u32 {
        self.quantity * self.price_cents
    }
}
```

Run with `cargo run` from `bill/`. The program prints both orders and the day's total, and `orders.json` sits beside `src/` as plain text you can open and edit by hand — then the program reads the edited version back.

## Check your understanding
<!-- bite: ec506124-ff8e-49bc-b1da-0c2ac4e2bc85 -->

1. <!-- q: mcq id="placeholder" -->
   `#[derive(Serialize, Deserialize)]` on a struct with a field named `quantity`, given JSON containing `"qty": 2` instead. What happens on `from_str`?

   - [ ] It reads `qty` into `quantity`, because serde matches similar names
   - [x] It returns an error: the field `quantity` is missing, and `qty` is unknown
   - [ ] It sets `quantity` to `0` and ignores `qty`

   <details><summary>Answer</summary>
   By default serde rejects unknown fields (`qty`) and requires every non-`default`/`skip` field (`quantity`), so the document fails to deserialize. Add `#[serde(deny_unknown_fields)]` to make this strictness explicit, or `#[serde(rename = "qty")]` on the field if the wire name really is `qty`.
   </details>

2. <!-- q: gap id="placeholder" answers="to_writer_pretty|to_writer" -->
   To write a `Vec<Order>` as indented JSON into a `BufWriter`, call `serde_json::___`.

   <details><summary>Answer</summary>
   `to_writer_pretty`. `serde_json::to_writer` writes compact JSON; `_pretty` adds indentation so the file is human-readable.
   </details>

3. <!-- q: mcq id="placeholder" -->
   Which attribute lets a missing JSON field keep its default value instead of failing?

   - [ ] `#[serde(skip)]`
   - [x] `#[serde(default)]`
   - [ ] `#[serde(deny_unknown_fields)]`

   <details><summary>Answer</summary>
   `#[serde(default)]`. `skip` omits the field entirely, and `deny_unknown_fields` rejects extra keys — neither fills a missing one.
   </details>

4. <!-- q: open id="placeholder" -->
   In your own words: why does deserialising a `Vec<Order>` return `Result` rather than a plain `Vec<Order>`?

   <details><summary>Answer</summary>
   Model answer: the bytes might not match the type — a field missing, a number where text is expected, or text that is not valid JSON at all. Because serde cannot invent a lawful order out of garbage, it returns `Result` and lets the caller decide what to do with the failure.
   </details>

## Practice — independent task
<!-- bite: 062cd49c-b0ce-4159-86bf-fa9c55466e02 -->

In `bill/`, without looking back at the worked example:

1. Add `#[serde(deny_unknown_fields)]` to `Order`, write a file with an extra unknown key, run `cargo run`, and confirm the program reports an error instead of silently ignoring the key. Then remove the attribute and confirm the same file now loads.
2. Add a `customer: String` field to `Order`, give it `#[serde(default)]`, write JSON without a `customer` key, and confirm the loaded orders have an empty-string customer.
3. Write `bill-experiments/serde_roundtrip.rs`: serialize a `Vec<Order>` to a string, deserialize it, and assert equality; run it with `rustc` from `bill-experiments/`.

**Done when** the unknown-key file errors then loads, missing customers default to `""`, and the round-trip experiment asserts equal and runs clean.

## Your project so far
<!-- bite: 23fcfea7-39bc-453d-ad89-3c3680a671c2 -->

```text
bill/
├── Cargo.toml          ← lesson 01: manifest; now also lists serde and serde_json
├── src/main.rs         ← this lesson: save/load orders.json, round-trips a day's orders
└── orders.json         ← this lesson: produced by save(), consumed by load()
bill-experiments/
├── …                   ← lessons 02–07 experiments
└── serde_roundtrip.rs  ← this lesson's practice task
```

## Tradeoffs, limits and extensions
<!-- bite: 5c92fea5-b8a4-48b1-b367-a88d6cda6679 -->

Derived serde is concise and fast, but it is an all-or-nothing reflection of the Rust type shape: rename a field and old JSON files break unless you add `rename` attributes. The derive also generates code at compile time, which is lesson 17's proc-macro cost again — every type that derives `Serialize` pays a small compile-time fraction. For hand-written control (field-level encryption, custom date formats, streaming), implement `Serialize`/`Deserialize` manually instead of deriving; serde's visitor pattern is the escape hatch, and it is the same machinery the macros generate. The format boundary is where corruption enters: always validate after deserialising (lengths, ranges, required business rules), because a well-typed JSON document can still hold an impossible order.

## Before moving on
<!-- bite: 996ad5b7-e8a2-4426-ba42-9e56b26c2046 -->

The bill now crosses the process boundary as JSON: orders go out to `orders.json` and come back typed, with missing and unknown fields handled explicitly rather than guessed at. Serde is the last of the "standard library leaves a gap" pairs in this subject — `Option`/`Result` for absence and failure, `serde` for storage and transmission.

**Next:** [[languages/03-rust/23-no-std-embedded|23 — `no_std` and Embedded]]. Running Rust without the standard library, and how it connects to [[hardware/index|hardware/]].

## Related
<!-- bite: 7a4a3f0a-4915-4092-8252-60e7073d54a0 -->

- [[languages/03-rust/06-structs-enums-and-pattern-matching|Structs, Enums and Pattern Matching]] — the types serde derives on
- [[languages/03-rust/08-error-handling-in-practice|Error Handling in Practice]] — `Result` and `?`, which serde functions return
- [[languages/03-rust/17-macros|Macros]] — the derive macro that generates the impls
- [[hardware/index|hardware/]] — where `no_std` Rust runs (next lesson)
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 9b0a454f-4d15-4e56-a887-51501ca0bd36 -->

- **Run-verified:** the `bill/` program was written against serde 1.0 and serde_json 1.0; the crate downloads were not available on the authoring machine at authoring time, so `cargo run` was not executed here, and every `to_string`/`from_str` claim follows serde's documented behaviour. Treat the program as a labelled fragment until it is run.
- **Level:** Intermediate. **Covers:** serde derive, `serde_json` reading/writing, enum tagging, `rename`/`skip`/`default`/`deny_unknown_fields`, round-trip correctness.
