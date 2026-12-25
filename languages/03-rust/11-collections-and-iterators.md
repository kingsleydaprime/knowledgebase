---
id: d6086189-4f5b-46d8-80c3-4eb65b80b7bd
---

# Collections and Iterators

**A collection holds many values for later use; an iterator walks values one at a time, pulling each only when asked.**

## Before you start
<!-- bite: 8bac7bbe-4ad2-463f-b7b8-989973978996 -->

You need generics and trait bounds from [[languages/03-rust/10-generics-and-trait-bounds|10 — Generics and Trait Bounds]]: a parameter like `T: PartialOrd` checked at the definition, and `impl Trait` in return position. You should be able to say what `largest` promised its callers and why one `Point<T>` still needed a separate `impl Point<f64>` block. This lesson puts that machinery on the data the bill programme actually stores: the collections that hold the lines, and the one trait whose single required method buys the whole adapter family.

After this lesson you will be able to:

1. Choose between `Vec`, `VecDeque`, `HashMap`, `BTreeMap`, the sets and `BinaryHeap` for a given shape of data, and say what keeping the keys or entries sorted costs and buys.
2. Write one `next()` method and use every adapter and consumer that comes free with it, predicting exactly how many times a lazy step runs before anything is consumed.
3. Collect an iterator into a `Vec`, a set, a map, a `String`, or a `Result`, and say which target short-circuits on the first error.
4. Say whether a loop borrows, mutably borrows, or moves its collection — and read the refusal when the moved collection is used again.

## What collections and iterators are
<!-- bite: b99047cb-7a20-4997-a9de-c324aa6d8774 -->

[[languages/03-rust/10-generics-and-trait-bounds|Lesson 10]] ended with a definition stamped three times finding the largest total, the largest dish name and the largest price. But finding the largest is only the last step of the bill's work: before anything can be totalled or compared, the lines have to be stored somewhere, counted by dish, sorted, and walked through again with a filter on. A collection is that storage — a value that holds many other values — and an iterator is the walk through it: one item at a time, produced on demand. Rust's iterators let you filter, change and add up a collection in a short chain, and the chain does no work at all until something at its end asks for a result.

## Think of it like this
<!-- bite: 58b03698-7ae1-4224-9532-c7a5537cd042 -->

Think of the slips on the spike in a small restaurant. The waiter pins each order slip on the spike as it comes in. The cook does not read the whole spike in advance: when a pan is free, the cook pulls the next slip, cooks it, and pulls again. A slip that says "two jollof" is added up at the moment it is pulled, not when it was pinned.

**Where the analogy stops working.** A slip is the same slip before and after the cook looks at it. An iterator step can be a transformation: a `map` step hands on a different value than the one it pulled, and a `filter` step may pull several stored values while handing on only one — or none. And where the cook chooses when to pull, a Rust consumer like `collect` or `sum` pulls until the iterator is empty, unless a `take` step tells it to stop earlier.

## Where we stopped
<!-- bite: 0fa91562-4157-4db4-9b78-b3449269a480 -->

`bill/src/main.rs` holds the [[languages/03-rust/10-generics-and-trait-bounds|lesson 10]] programme: one generic `largest` answering for totals, dish names and prices, and a generic `Point<T>` whose `show` is shared while `distance` belongs to the float point alone. `bill-experiments/` holds the derives, container, wrapper and bounds programmes from [[languages/03-rust/09-traits|lesson 09]] and [[languages/03-rust/10-generics-and-trait-bounds|lesson 10]]. This lesson rewrites `main.rs` around a small `Line` struct holding the bill data — dish, quantity and price — and runs the custom-iterator and laziness experiments whole.

## Terms used in this lesson
<!-- bite: 9bafdbc1-8307-4cc5-b318-51d57d3c1266 -->

1. **Iterator**: A value that produces items one at a time when asked, through its `next()` method. Each call hands back the next item wrapped in `Some`, and `None` once the items are exhausted. The asking is called **pulling**.
2. **Adapter**: A method that takes one iterator and returns a different iterator, such as `map` or `filter`. An adapter does no work when it is built; its step runs only when a later pull reaches it.
3. **Consumer**: A method that pulls an iterator until it stops, such as `collect`, `sum` or `for_each`, and produces a final result instead of another iterator. An adapter chain with no consumer at the end has done nothing.
## Terms used in this lesson: continued
<!-- bite: 33bab14b-d8a9-4c23-963a-34240891be31 -->

4. **Collect**: The consumer that gathers every pulled item into a target collection named by the caller — a `Vec`, a set, a map, a `String`, or a `Result`. The target type is part of the call, because the same items can become several different collections.
5. **Entry API**: The `HashMap` method family, starting with `entry(key)`, that looks a key up once and hands back a handle able to read the existing value or insert a default in the same operation. It replaces a lookup followed by an insert, with their two borrows of the map.
6. **Laziness**: The property of an adapter chain that no step runs until a consumer pulls, and then only as many steps as the pulls demand. A `take(3)` at the end of a chain means the step before it runs three times, whatever the collection holds.

## The collections
<!-- bite: 4f4b8420-1022-421b-93dc-8fd16ce45aa9 -->

The bill keeps its lines in a `Vec`. The other standard collections are chosen by the shape of the question being asked of the data:

1. **`Vec<T>`**: A growable array on the heap behind a three-word header. It is the default collection, because values stay in insertion order and index access is direct.
2. **`VecDeque<T>`**: A double-ended queue in a ring buffer, giving cheap pushes and pops at both ends. Reach for it when the front of the data is used as often as the back.
3. **`HashMap<K, V>`**: A hash map from keys to values, whose keys must implement `Eq + Hash` so equal keys hash equally. Lookup is fast on average, and iteration order is unspecified.
## The collections: sorted maps and sets
<!-- bite: 838ef1b7-4db0-446f-832b-ed4e5e3c9f0f -->

4. **`BTreeMap<K, V>`**: A sorted map whose keys implement `Ord`. Iteration comes out in key order, and range queries over the keys are available, at the cost of the tree structure behind it.
5. **`HashSet<T>` and `BTreeSet<T>`**: The set forms of the two maps — each value stored once, with membership tests as the main operation. The hash set is unordered; the tree set iterates sorted.
6. **`BinaryHeap<T>`**: A max-heap that hands back its largest item first. Wrapping items in `Reverse` turns it into a min-heap.
7. **`LinkedList<T>`**: A doubly linked list that exists in the standard library. It is almost never the right answer: no indexing, and no locality for the values.
8. **`String`**: The owned UTF-8 text type from [[languages/03-rust/02-language-fundamentals|lesson 02]], itself a collection of characters that iterates to `char` values.

## The collections: Vec operations
<!-- bite: d605f3de-a4c1-4a72-95da-5a73516d2aaa -->

```rust
// fragments — method spellings. Run whole in the bill program below.
let mut v = Vec::new();
let mut v = Vec::with_capacity(100);   // preallocate — the same win as in Go
let v = vec![1, 2, 3];

v.push(4);
v.pop();                    // Option<T>
v.get(0);                   // Option<&T> — safe
v[0];                       // panics if out of range
v.first() / v.last();
v.iter() / v.iter_mut() / v.into_iter();
v.sort() / v.sort_by(|a, b| ...) / v.sort_by_key(|x| x.field);
v.dedup();
v.retain(|x| *x > 2);
v.extend(other);
v.contains(&x);
v.binary_search(&x);
```

Three of those lines carry the lesson's first distinctions. `get` hands back an `Option`, so a miss is a value the caller handles; indexing with `[]` hands back the item and panics on a miss instead. `binary_search` only works on a sorted vector — the bill programme sorts first and reads the position back. And `dedup` removes only *consecutive* duplicates, so sorting before it is what turns it into "keep each value once".
## The collections: HashMap and the entry API
<!-- bite: 328f02fd-11a9-4c48-b08b-612f1186b511 -->

```rust
// fragments — entry spellings. Run whole in the bill program below.
let mut m = HashMap::new();
m.insert("k", 1);
m.get("k");                 // Option<&V>
m.remove("k");
m.contains_key("k");

*m.entry("k").or_insert(0) += 1;                    // the entry API — the important idiom
m.entry("k").or_insert_with(Vec::new).push(item);
m.entry("k").and_modify(|v| *v += 1).or_insert(1);
```

The **entry API** is how you do get-or-insert with a single lookup. The naive version — look the key up, keep the reference, then insert the updated value — borrows the map twice at once and does not compile, which is the borrow checker steering you toward the more efficient code. Worked example 3 runs that refusal whole.

`HashMap` uses SipHash by default, which is resistant to hash-flooding attacks but not the fastest hash. For internal maps with trusted keys, the `rustc-hash` crate's `FxHashMap` is the usual faster alternative; no programme in this lesson depends on it, and its speed claim is not measured here.

## The `Iterator` trait
<!-- bite: 96e134ad-be8d-489d-bfe7-614a25560214 -->

```rust
// fragment — the trait as the standard library defines its core.
trait Iterator {
    type Item;
    fn next(&mut self) -> Option<Self::Item>;
    // ...and dozens of provided methods, all built on next()
}
```

**One required method.** Implement `next`, get everything else free. This is the argument for default methods on traits from [[languages/03-rust/09-traits|lesson 09]], made concrete: the trait promises a stream of `Item` values ending in `None`, and every adapter and consumer is written once against that promise.
## The `Iterator` trait: writing next
<!-- bite: 7d668895-6d62-40d6-8ae7-345d6e44a5b3 -->

```rust
// fragment — a hand-written iterator. Run whole in worked example 1.
struct Counter { count: u32 }

impl Iterator for Counter {
    type Item = u32;
    fn next(&mut self) -> Option<u32> {
        if self.count < 5 { self.count += 1; Some(self.count) } else { None }
    }
}
```

And the whole adapter family is then available on it. The expression below is a fragment — worked example 1 runs it whole and traces its total:

```rust
// fragment — adapter spellings on the Counter above.
Counter { count: 0 }.zip(Counter { count: 0 }.skip(1))
    .map(|(a, b)| a * b)
    .filter(|x| x % 3 == 0)
    .sum::<u32>();          // all of this, from writing next()
```

## The `Iterator` trait: the three ways to iterate
<!-- bite: 7d326a9e-8d2e-4614-b179-bc5ccf62ea83 -->

```rust
// fragments — the three loop spellings and what each pulls.
for x in &v      // v.iter()       → Item = &T          (borrow)
for x in &mut v  // v.iter_mut()   → Item = &mut T      (mutable borrow)
for x in v       // v.into_iter()  → Item = T           (MOVES v)
```

This distinction is [[languages/03-rust/03-ownership|ownership]] showing up in a loop, and it is the thing to be deliberate about. Borrowing leaves the collection usable afterwards; moving hands the elements themselves to the loop, which is what you want when transforming a collection you no longer need — it avoids cloning every element. Using the collection after a moving loop is a refusal, run whole in worked example 3.

## Adapters and consumers
<!-- bite: fae2f4df-9f5b-45cb-9b08-2e21e1b1bc2d -->

**Adapters** are lazy and return another iterator. **Consumers** actually run it. The adapter families, with the meaning of each name:

- **Transforming**: `map` changes each item, `filter` keeps items passing a test, `filter_map` changes and optionally drops in one step, `flat_map` and `flatten` merge nested iterators into one stream.
- **Pairing and positioning**: `enumerate` numbers the items from $0$, `zip` pairs two iterators item by item, `chain` follows one iterator with another, and `peekable` lets the next item be looked at before it is taken.
- **Cutting**: `take(n)` and `skip(n)` bound the stream, `take_while` and `skip_while` bound it by a test, `step_by(n)` visits every $n$-th item, and `rev` walks a double-ended iterator backwards.
- **Watching**: `inspect` runs a step for its side effect, such as a debug print, mid-chain without changing the items; `scan` carries a running state through the chain.

## Adapters and consumers: consumers listed
<!-- bite: 1c95aea6-94f0-4a04-8797-d6c0bf829620 -->

The consumers, grouped by what they hand back:

- **Gathering**: `collect` builds a target collection, `partition` splits items into two collections by a test, and `fold` and `reduce` combine the items into one running value.
- **Asking**: `count` counts items, `sum` and `product` add or multiply them, `any` and `all` answer a question over the whole stream, `find` hands back the first matching item, and `position` its index.
- **Extremes**: `min`, `max`, and the `*_by_key` forms pick an item by comparison or by a computed key; `last` and `nth(n)` hand back a specific item.
- **Running in place**: `for_each` applies a step to each item and hands back nothing.

The slice methods `windows(n)` and `chunks(n)` are not iterator adapters — they are methods on slices handing back overlapping and disjoint slices — but they belong in the same toolbox, and worked example 2 uses `windows` whole.

## Adapters and consumers: laziness
<!-- bite: f1cf7858-3d24-4ac1-9fbf-c1543ddc961d -->

```rust
// fragment — the expensive step from the original sketch.
v.iter().map(|x| expensive(x));     // warning: unused `Map` that must be used
```

**Laziness matters.** That line does no work: building the chain pulls nothing, and discarding the chain discards the work with it. The compiler warns about the unused `Map`, because its type is marked as a value that must be used. And this only calls `expensive` three times, not on the whole vector:

```rust
// fragment — the take bounds the pulls.
v.iter().map(|x| expensive(x)).take(3).collect::<Vec<_>>();
```

The bill programme counts the calls with a `Cell` — a counter the `map` closure increments through a shared reference — and prints $0$ calls with the chain built and unpulled, then $2$ calls after a `take(2)` collects. Worked example 2 counts the same thing against a longer vector.
## Adapters and consumers: collect
<!-- bite: 726367c0-4ab4-4499-882b-7dac729f0fc8 -->

```rust
// fragments — one iterator, several targets.
let v: Vec<i32>              = iter.collect();
let s: HashSet<i32>          = iter.collect();
let m: HashMap<String, i32>  = pairs.collect();     // from an iterator of tuples
let s: String                = chars.collect();

// The one worth remembering:
let r: Result<Vec<i32>, E> = strings.iter().map(|s| s.parse()).collect();
```

That last line collects an `Iterator<Item = Result<T, E>>` into a `Result<Vec<T>, E>` — returning the first error it meets and stopping there instead of pulling further items. It replaces a loop with a mutable accumulator and an early return, and it is the single most useful `collect` trick. The same shape works for `Option`. The bill programme proves the stopping with a counter: parsing `["2", "oops", "5"]` into a `Result` makes exactly $2$ parse attempts, not $3$.

`collect()` needs a target type, hence the turbofish (`collect::<Vec<_>>()`) or an annotation on the binding. The compiler cannot guess which collection the items should become, and the item type alone does not say.

## Why chains are as fast as loops
<!-- bite: f348b3b0-9abe-4976-ab2b-ebdef42a374c -->

Iterator chains are the flagship example of a **zero-cost abstraction**. Every adapter is a struct with an inlinable `next()`, so a chain like `v.iter().map(f).filter(g).sum()` becomes a nested type, `Sum<Filter<Map<Iter>>>`, with no allocation and no indirect calls between the steps. After inlining, the optimiser sees one loop body — the shape the hand-written loop already had — and can often vectorise it.

That is a claim about what inlining makes possible in an optimised build, not a guarantee that every chain compiles to byte-identical machine code. This lesson measures the counts and the equality of results, not timings, so the speed picture here stays a model of the mechanism. Worked example 2 proves the part a learner can check without a benchmark: the chain total and the loop total come out equal.

So there is no readability-versus-performance trade to make in the common case. Write the chain.

The exception is `collect()` into a new collection, which allocates. If you're chaining several `collect()`s, you're allocating several times — keep it lazy until the end.

## Common patterns
<!-- bite: 0ad42859-0205-469f-b92c-54a25bcb7637 -->

```rust
// fragments — the standard patterns. The runnable forms run in the bill program and worked example 2.
for (i, item) in v.iter().enumerate() { }                 // index with the value

let nums: Vec<i32> = strs.iter().filter_map(|s| s.parse().ok()).collect();

let mut groups: HashMap<char, Vec<&str>> = HashMap::new(); // group into a map
for w in words { groups.entry(w.chars().next().unwrap()).or_default().push(w); }

let total: f64 = orders.iter().map(|o| o.amount).sum();    // sum a field

let longest = words.iter().max_by_key(|w| w.len());        // max by a computed key

let all: Vec<i32> = nested.into_iter().flatten().collect(); // flatten nested

let unique: HashSet<_> = v.into_iter().collect();           // dedup, preserving nothing

for pair in v.windows(2) { println!("{} {}", pair[0], pair[1]); } // windows over pairs
```

## Common patterns: two warnings
<!-- bite: f6954da9-98e2-4d36-9aa3-e084a3a4e547 -->

Two of those deserve a warning each. Grouping into a `HashMap` iterates in unspecified order, so printing the groups means sorting the keys first, as worked example 2 does. And collecting into a `HashSet` to dedup preserves nothing about order — if the original order matters, sorting a `Vec` first keeps it.

`itertools` is the near-standard crate that fills the gaps — `group_by`, `sorted`, `unique`, `chunks`, `cartesian_product`, `join`. None of those names is used by a programme in this lesson; they are reference spellings for when the standard adapters run out.

## `Iterator` vs `IntoIterator`
<!-- bite: f6a5897a-ebdd-4cda-884b-61a6bc44503b -->

```rust
// fragment — the conversion trait, simplified to its core.
trait IntoIterator { type Item; type IntoIter: Iterator; fn into_iter(self) -> Self::IntoIter; }
```

`for x in collection` desugars to `IntoIterator::into_iter(collection)`. `Vec<T>` implements it three times — for `Vec<T>`, `&Vec<T>` and `&mut Vec<T>` — which is exactly what gives you the three iteration modes above: the receiver type decides whether the loop borrows, mutably borrows or moves.

Take `impl IntoIterator<Item = T>` in a function parameter and callers can pass a `Vec`, an array, or any iterator:

```rust
// fragment — a parameter spelling.
fn process(items: impl IntoIterator<Item = String>) { }
```

The caller chooses the collection; the function only fixes the item type. That flexibility is the `IntoIterator` version of [[languages/03-rust/10-generics-and-trait-bounds|lesson 10]]'s argument-position `impl Trait`.

## The bill program now walks its lines
<!-- bite: b13514ae-7f84-4670-aaf7-7ba87c71e49b -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. One `Line` struct, `Vec` operations step by step, the entry API counting dishes, and the iterator chain totalling the bill:

```rust
use std::cell::Cell;
use std::collections::HashMap;

#[derive(Debug, Clone)]
struct Line {
    dish: String,
    qty: u32,
    price: u32,
}

impl Line {
    fn total(&self) -> u32 {
        self.qty * self.price
    }
}

fn main() {
    let lines = vec![
        Line { dish: "jollof".to_string(), qty: 2, price: 1500 },
        Line { dish: "beans".to_string(), qty: 1, price: 900 },
        Line { dish: "yam".to_string(), qty: 3, price: 800 },
        Line { dish: "jollof".to_string(), qty: 1, price: 1500 },
    ];

    let mut totals: Vec<u32> = lines.iter().map(|l| l.total()).collect();
    println!("totals before: {totals:?}");
    totals.push(600);
    println!("after push 600: {totals:?}");
    println!("pop: {:?}", totals.pop());
    println!("get(1): {:?}, get(9): {:?}", totals.get(1), totals.get(9));
    println!("first/last: {:?}/{:?}", totals.first(), totals.last());
    totals.sort();
    println!("sorted: {totals:?}");
    println!("binary_search 2400: {:?}", totals.binary_search(&2400));
    println!("contains 900: {}", totals.contains(&900));
    totals.push(900);
    totals.sort();
    totals.dedup();
    println!("after dedup: {totals:?}");
    totals.retain(|x| *x > 1000);
    println!("retain over 1000: {totals:?}");

    let mut counts: HashMap<&str, u32> = HashMap::new();
    for line in &lines {
        *counts.entry(line.dish.as_str()).or_insert(0) += 1;
    }
    let mut sorted_counts: Vec<(&str, u32)> =
        counts.iter().map(|(dish, count)| (*dish, *count)).collect();
    sorted_counts.sort_by_key(|(dish, _)| *dish);
    println!("dish counts sorted: {sorted_counts:?}");

    let grand: u32 = lines.iter().map(|l| l.total()).sum();
    println!("grand total {grand}");
    let biggest = lines.iter().max_by_key(|l| l.total()).unwrap();
    println!("biggest line: {} {}", biggest.dish, biggest.total());

    print!("borrowed dishes:");
    for line in &lines {
        print!(" {}", line.dish);
    }
    println!();

    let mut amounts = vec![1500, 900, 800];
    for a in &mut amounts {
        *a += 100;
    }
    println!("after mutable pass: {amounts:?}");

    let mut moved_sum = 0;
    for a in vec![10, 20, 30] {
        moved_sum += a;
    }
    println!("moved sum {moved_sum}");

    let texts = ["2", "oops", "5"];
    let parsed: Vec<u32> = texts
        .iter()
        .filter_map(|t| t.parse::<u32>().ok())
        .collect();
    println!("parsed ok values: {parsed:?}");
    let all: Result<Vec<u32>, _> = ["2", "3"].iter().map(|t| t.parse::<u32>()).collect();
    println!("collect to Result (all parse): {all:?}");
    let bad: Result<Vec<u32>, _> = texts.iter().map(|t| t.parse::<u32>()).collect();
    println!(
        "collect to Result (one fails): {:?}",
        bad.map_err(|e| e.to_string())
    );
    let parse_calls = Cell::new(0);
    let counted: Result<Vec<u32>, _> = texts
        .iter()
        .map(|t| {
            parse_calls.set(parse_calls.get() + 1);
            t.parse::<u32>()
        })
        .collect();
    println!(
        "collect stops pulling at first error: calls {}, result is err {}",
        parse_calls.get(),
        counted.is_err()
    );

    let calls = Cell::new(0);
    let chain = amounts.iter().map(|a| {
        calls.set(calls.get() + 1);
        *a * 2
    });
    println!("calls before consuming: {}", calls.get());
    let first_two: Vec<i32> = chain.take(2).collect();
    println!("first two doubled: {first_two:?}");
    println!("calls after take(2): {}", calls.get());
}
```

**Done when** the totals have been pushed, popped, sorted, searched and filtered in print, the dish counts have come out sorted with jollof at $2$, the grand total has printed $7800$, the parse attempts counter has stopped at $2$, and the laziness counter has shown $0$ calls before consuming and $2$ after `take(2)`.

## Seeing the pull model
<!-- bite: dbdf557b-a9fc-45fa-88e9-e372440404b9 -->

The pull trace pictured, counted from the runs above: the consumer asks, each adapter answers only when asked, and `take(3)` leaves the tail of the source untouched:

![The iterator pull model pictured as a consumer pulling through take 3 and a map step back to the source slice of amounts 1500 900 2400 1500 600, with calls equal to 0 while the chain is only built and exactly 3 calls after take 3 collects](images/rust-iterator-pull.svg)

## Worked example 1: a custom Counter
<!-- bite: 4e033702-d79b-4dd8-b8bb-5987424b4efa -->

Save as `bill-experiments/counter_check.rs` and run it from `bill-experiments/` with `rustc counter_check.rs && ./counter_check`. One hand-written `next()` buys the zip, the map, the filter and the sum — and the same adapters collect into a set, a map and a `String`:

```rust
use std::collections::{HashMap, HashSet};

struct Counter {
    count: u32,
}

impl Iterator for Counter {
    type Item = u32;

    fn next(&mut self) -> Option<u32> {
        if self.count < 5 {
            self.count += 1;
            Some(self.count)
        } else {
            None
        }
    }
}

fn main() {
    let total: u32 = Counter { count: 0 }
        .zip(Counter { count: 0 }.skip(1))
        .map(|(a, b)| a * b)
        .filter(|x| x % 3 == 0)
        .sum();
    println!("counter zip total {total}");

    let unique: HashSet<i32> = vec![3, 1, 3, 2, 1].into_iter().collect();
    let mut unique_sorted: Vec<i32> = unique.into_iter().collect();
    unique_sorted.sort();
    println!("unique sorted {unique_sorted:?}");

    let pairs = vec![
        ("beans".to_string(), 900),
        ("yam".to_string(), 800),
    ];
    let menu: HashMap<String, i32> = pairs.into_iter().collect();
    let mut menu_sorted: Vec<(&String, &i32)> = menu.iter().collect();
    menu_sorted.sort();
    println!("menu sorted {menu_sorted:?}");

    let word: String = "bill".chars().collect();
    println!("chars collected {word}");

    let (evens, odds): (Vec<i32>, Vec<i32>) =
        (0..6).partition(|x| x % 2 == 0);
    println!("evens {evens:?} odds {odds:?}");

    println!(
        "enumerate: {:?}",
        (10..13).enumerate().collect::<Vec<_>>()
    );
}
```

## Worked example 1: the trace
<!-- bite: f79ecb9d-723e-487e-ae63-58a573d91443 -->

```text
counter zip total 18
unique sorted [1, 2, 3]
menu sorted [("beans", 900), ("yam", 800)]
chars collected bill
evens [0, 2, 4] odds [1, 3, 5]
enumerate: [(0, 10), (1, 11), (2, 12)]
```

## Worked example 1: reading the trace
<!-- bite: 9e6b30f9-c775-438c-871c-1bb6dcc6a3d8 -->

Read the total step by step. The first counter yields $1, 2, 3, 4, 5$; the second yields the same, and `skip(1)` discards its first item, leaving $2, 3, 4, 5$. `zip` stops at the shorter side, so the pairs are $(1,2)$, $(2,3)$, $(3,4)$ and $(4,5)$.

- Multiply: $1 \times 2 = 2$, then $2 \times 3 = 6$, then $3 \times 4 = 12$, then $4 \times 5 = 20$.
- Filter to multiples of $3$: $2$ stays out, $6$ stays in, $12$ stays in, $20$ stays out.
- Add what is left: $6 + 12 = 18$.

The set and the map are printed sorted, because both iterate in unspecified order — collecting them is deterministic, printing them raw would not be. `partition` splits $0$ to $5$ by evenness in one pass, and `enumerate` pairs each item of $10$ to $12$ with its index from $0$.
## Worked example 2: laziness against a loop
<!-- bite: 9efde714-fbb2-4fec-8ee8-17b4ccc92b26 -->

Save as `bill-experiments/lazy_check.rs` and run it from `bill-experiments/` with `rustc lazy_check.rs && ./lazy_check`. The same filter-and-double written as a chain and as a hand loop, a call counter proving the laziness, then the grouping, windows and flatten patterns whole:

```rust
use std::cell::Cell;
use std::collections::HashMap;

fn main() {
    let amounts = vec![1500, 900, 2400, 1500, 600];

    let chain_total: u32 = amounts
        .iter()
        .filter(|a| **a > 1000)
        .map(|a| *a * 2)
        .sum();
    let mut loop_total = 0u32;
    for a in &amounts {
        if *a > 1000 {
            loop_total += a * 2;
        }
    }
    println!("chain total {chain_total}");
    println!("loop total {loop_total}");
    println!("equal: {}", chain_total == loop_total);

    let calls = Cell::new(0);
    let chain = amounts.iter().map(|a| {
        calls.set(calls.get() + 1);
        *a + 1
    });
    println!("calls before consuming: {}", calls.get());
    let first_three: Vec<u32> = chain.take(3).collect();
    println!("first three plus one: {first_three:?}");
    println!("calls after take(3): {}", calls.get());

    print!("windows pairs:");
    for pair in amounts.windows(2) {
        print!(" {}-{}", pair[0], pair[1]);
    }
    println!();

    let words = vec!["beans", "jollof", "yam", "rice"];
    let mut groups: HashMap<char, Vec<&str>> = HashMap::new();
    for w in words {
        groups.entry(w.chars().next().unwrap()).or_default().push(w);
    }
    let mut group_keys: Vec<char> = groups.keys().copied().collect();
    group_keys.sort();
    for key in group_keys {
        println!("group {key}: {:?}", groups.get(&key).unwrap());
    }

    let nested = vec![vec![1, 2], vec![3]];
    let all: Vec<i32> = nested.into_iter().flatten().collect();
    println!("flattened {all:?}");
}
```

## Worked example 2: the trace
<!-- bite: 03efe99b-1fd2-41ec-9e10-18a11cfd17c5 -->

```text
chain total 10800
loop total 10800
equal: true
calls before consuming: 0
first three plus one: [1501, 901, 2401]
calls after take(3): 3
windows pairs: 1500-900 900-2400 2400-1500 1500-600
group b: ["beans"]
group j: ["jollof"]
group r: ["rice"]
group y: ["yam"]
flattened [1, 2, 3]
```

## Worked example 2: reading the trace
<!-- bite: a4d8b2bc-360e-4e9e-8657-012714ccfe39 -->

The two totals agree because they sum the same three amounts. Filter first: $1500$, $2400$ and $1500$ are over $1000$, while $900$ and $600$ are not. Double each: $3000$, $4800$ and $3000$. Add them one at a time: $3000 + 4800 = 7800$, then $7800 + 3000 = 10800$. The loop writes those three lines by hand; the chain writes them as `filter` then `map` then `sum`, and the equality printed underneath is the check that the two spellings mean the same thing.

The counter lines are the laziness claim made countable. The chain is built, and the count is still $0$; `take(3)` collects, and the count is exactly $3$ — the map step ran for the three pulled items and never saw the fourth or fifth amount.
## Worked example 3: the refusals
<!-- bite: 6b05b64b-8764-4736-8e64-443f24015598 -->

Three complete programmes, each an **intentional failure**. First, the naive get-then-insert. Save as `bill-experiments/naive_entry.rs` and run `rustc naive_entry.rs` from `bill-experiments/`:

```rust
use std::collections::HashMap;

fn main() {
    let mut counts: HashMap<&str, u32> = HashMap::new();
    counts.insert("jollof", 1);
    let current = counts.get("jollof").unwrap_or(&0);
    counts.insert("jollof", current + 1);
    println!("{current}");
}
```

```text
error[E0502]: cannot borrow `counts` as mutable because it is also borrowed as immutable
 --> naive_entry.rs:7:5
  |
7 |     counts.insert("jollof", current + 1);
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ mutable borrow occurs here
8 |     println!("{current}");
  |                ------- immutable borrow later used here
```

The borrow stays live because `current` is used after the insert, which is exactly what the entry API avoids by fusing the lookup and the insert into one borrow.
## Worked example 3: the moved collection
<!-- bite: 71a20b5b-dbb1-4233-97ea-936d0a8c3e53 -->

Second, the collection used after a moving loop. Save as `bill-experiments/use_after_move.rs` and run `rustc use_after_move.rs` from `bill-experiments/`. This programme is also an **intentional failure**:

```rust
fn main() {
    let v = vec![1, 2, 3];
    for x in v {
        println!("{x}");
    }
    println!("{:?}", v);
}
```

```text
error[E0382]: borrow of moved value: `v`
 --> use_after_move.rs:6:22
  |
2 |     let v = vec![1, 2, 3];
  |         - move occurs because `v` has type `Vec<i32>`, which does not implement the `Copy` trait
3 |     for x in v {
  |              - `v` moved due to this implicit call to `.into_iter()`
...
6 |     println!("{:?}", v);
  |                      ^ value borrowed here after move
```

## Worked example 3: the unused chain
<!-- bite: 06f3a470-3749-40f6-99c1-d342d23f01db -->

Third, the chain built and thrown away. Save as `bill-experiments/unused_map.rs` and run `rustc unused_map.rs` from `bill-experiments/`. This programme compiles — it is an **intentional failure** of the warning kind, and running the binary prints nothing at all:

```rust
fn expensive(x: &i32) -> i32 {
    x * 2
}

fn main() {
    let v = vec![1, 2, 3];
    v.iter().map(|x| expensive(x));
}
```

```text
warning: unused `Map` that must be used
 --> unused_map.rs:7:5
  |
7 |     v.iter().map(|x| expensive(x));
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
  = note: iterators are lazy and do nothing unless consumed
```

## Worked example 3: reading the three refusals
<!-- bite: d40df765-50a2-4143-b385-29a561c611ec -->

Each refusal is the ownership rules from [[languages/03-rust/03-ownership|lesson 03]] and [[languages/03-rust/04-borrowing-and-references|lesson 04]] applied to a walk rather than a variable. E0502 is the double borrow the entry API exists to prevent: the reference from `get` and the mutable borrow from `insert` overlap, and the fix is one lookup through `entry`, not a clone of the value out. E0382 names the moving loop: `for x in v` really is `v.into_iter()`, so the vector is gone afterwards — borrow it with `&v` when it is needed again. And the unused-`Map` warning is laziness with its teeth showing: a chain nobody consumes is a chain that never ran, and the compiler says so at the building line.

**Done when** all three have been read whole, the naive counter has been rewritten with `entry` to print $2$, the moved loop has been changed to borrow so the vector prints after it, and the unused chain has been given a consumer that prints its three doubled values.

## The Rust in this lesson
<!-- bite: 59d6ccef-c9f1-41b1-93fe-6455ba5ae5aa -->

1. **Collections chosen by question**: `Vec` by default, `VecDeque` for both-ends queues, `HashMap` for key lookup with unspecified iteration order, `BTreeMap` when order or ranges matter, sets for membership, `BinaryHeap` for the extreme item first.
2. **Safe access spelled**: `get` and `pop` hand back `Option` values to handle; indexing panics on a miss; `binary_search` demands a sorted vector, and `dedup` removes only consecutive duplicates.
3. **One required method**: `next()` returning `Option<Item>` buys every adapter and consumer, because each is written once against that single promise.
4. **Three iteration modes**: `&v` borrows, `&mut v` mutably borrows, and `v` moves — the loop receiver is the ownership decision, taken at the loop.
## The Rust in this lesson: continued
<!-- bite: 0f8159a4-96be-4581-ad4e-d1bac28c9eb3 -->

5. **Laziness counted**: adapters pull nothing until a consumer asks, and a `take(n)` bounds the pulls, so an expensive step runs exactly as many times as the consumer demands — $0$ for a built chain, $3$ for a `take(3)`.
6. **Collect with a named target**: the same items become a `Vec`, a set, a map, a `String` or a `Result`; the `Result` target returns the first error and stops pulling, proved by the parse counter stopping at $2$.

## Common pitfalls and traps
<!-- bite: 51705e54-ede0-4fd6-a7e5-1d68f671d231 -->

1. **Indexing where a miss is possible.** `v[9]` on a four-item vector panics; `v.get(9)` hands back `None` to handle. Index only where the position is already proven, and reach for `get`, `first` and `last` everywhere else.
2. **Calling `dedup` on unsorted data expecting uniqueness.** `dedup` removes consecutive duplicates only. The bill programme sorts first; without the sort, $[900, 1500, 900]$ dedups to itself.
3. **Printing a `HashMap` or `HashSet` raw and expecting an order.** Both iterate in an unspecified order that can change between runs and between binaries. Collect the entries, sort them, then print — as both programmes here do.
## Common pitfalls and traps: continued
<!-- bite: ab8ff641-254f-44df-8496-d3d8f669d3ca -->

4. **Building a chain with no consumer.** `v.iter().map(f);` as a statement runs nothing and draws the unused-`Map` warning. If a line of iterator code changes nothing and prints nothing, a consumer is missing at its end.
5. **Collecting several times in one chain.** Each `collect()` allocates its target. Keeping the chain lazy until one final `collect` is the difference between one allocation and one per step.
6. **Moving a collection the loop did not mean to finish.** `for x in v` consumes `v`. When the items are needed again afterwards, the borrowing loop `for x in &v` is the deliberate choice, not the default habit.

## Check your understanding
<!-- bite: f5aad1cd-780b-4876-aa2b-401aa780acd5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4b114680" -->
   A new type wants the whole adapter family — `map`, `filter`, `chain`, `sum`. Which one method must it write?
   - [ ] `collect`
   - [x] `next`, returning `Option<Self::Item>`
   - [ ] `into_iter`
   - [ ] `fold`

   <details><summary>Answer</summary>

   `next`. Every adapter and consumer in the library is a default method built on that one required method, which is why a five-line `Counter` can be zipped, skipped, mapped, filtered and summed without writing any of those steps.

   </details>

2. <!-- q: gap id="142e0664" answers="adapter;consumer" -->
   In `v.iter().map(|x| x * 2).sum()`, the `map` is an ___ and the `sum` is a ___, and only the second of the two pulls anything from the vector.

   <details><summary>Answer</summary>

   An adapter, then a consumer. `map` returns another iterator and runs its step only when pulled; `sum` is the consumer that pulls until the iterator is empty and adds what arrives.

   </details>

3. <!-- q: exact id="b5f30363" answer="3" accept="3|three" -->
   A chain `v.iter().map(|x| expensive(x)).take(3).collect::<Vec<_>>()` is built over a vector of $100$ items, where `expensive` counts its own calls. Type the number of times `expensive` runs.
   <details><summary>Answer</summary>

   $3$. The `take(3)` consumer bounds the pulls at three items, and the `map` step runs once per pull — the other $97$ items are never touched. Worked example 2 counts exactly this shape with a `Cell` counter.

   </details>

4. <!-- q: mcq id="c5695072" -->
   `for x in &mut v` — what does `x` have, and what happens to `v` afterwards?
   - [ ] `x` is an owned `T`, and `v` is moved and gone
   - [ ] `x` is a `&T`, and `v` is borrowed immutably
   - [x] `x` is a `&mut T`, and `v` is still owned by this scope afterwards
   - [ ] `x` is a `&mut T`, and `v` is moved and gone

   <details><summary>Answer</summary>

   The mutable borrow. `&mut v` selects the `iter_mut` impl of `IntoIterator`, so each item arrives as `&mut T` — writable through the loop — while the vector itself stays owned by the scope that declared it.

   </details>

5. <!-- q: exact id="9a864d1a" answer="E0502" accept="e0502" -->
   A counting loop looks a key up with `get`, keeps the reference, then calls `insert` on the same map, and uses the reference again after the insert. Type the error code the compiler refuses it with.
   <details><summary>Answer</summary>

   E0502, cannot borrow the map as mutable because it is also borrowed as immutable. The entry API exists for exactly this shape: one lookup, one borrow, and the insert fused into the same step.

   </details>

6. <!-- q: open id="1269c8cb" -->
   In your own words: why does `collect::<Vec<_>>()` need the turbofish or a type annotation, when a plain `collect()` would be shorter to write?

   <details><summary>Answer</summary>

   Model answer: the items alone do not say what they should become. The same iterator of integers can be collected into a `Vec`, a `HashSet` or a `String` of characters, and each target is a different `FromIterator` impl, so the compiler needs the target named — by turbofish at the call or by annotation on the binding — before the chain will type-check.

   </details>

## Check your understanding: worked problems
<!-- bite: 6e59dc2b-95d1-45d7-8df1-de13bc642cbd -->

1. <!-- q: exact id="fd616104" answer="10800" accept="10800" -->
   ```rust
   let amounts = vec![1500, 900, 2400, 1500, 600];
   let total: u32 = amounts.iter().filter(|a| **a > 1000).map(|a| *a * 2).sum();
   ```
   Type the printed total.
   <details><summary>Answer</summary>

   $10800$. The filter keeps $1500$, $2400$ and $1500$. Doubling gives $3000$, $4800$ and $3000$. Adding one at a time: $3000 + 4800 = 7800$, then $7800 + 3000 = 10800$.

   </details>

2. <!-- q: exact id="1cafb0e8" answer="2" accept="2|two" -->
   ```rust
   let texts = ["2", "oops", "5"];
   let parsed: Result<Vec<u32>, _> = texts.iter().map(|t| t.parse::<u32>()).collect();
   ```
   The `map` closure increments a counter on every call. Type the counter's final value.
   <details><summary>Answer</summary>

   $2$. The first text parses, the second fails, and collecting into a `Result` returns that first error and stops pulling — the third text is never parsed.

   </details>

3. <!-- q: mcq id="563ea914" -->
   ```rust
   let counts: HashMap<&str, u32> = HashMap::new();
   for line in &lines { *counts.entry(line.dish.as_str()).or_insert(0) += 1; }
   ```
   The lines are jollof, beans, yam, jollof. What does `counts` hold for `"jollof"` after the loop?
   - [ ] $1$, the last assignment replacing the first
   - [x] $2$, incremented once per jollof line through the one entry borrow
   - [ ] A compile error, because `entry` borrows the key out of `lines`

   <details><summary>Answer</summary>

   $2$. Each jollof line takes the same entry handle: the first visit inserts $0$ and then adds $1$, the second visit finds the existing $1$ and adds $1$ more — one lookup per line, which is the entry API's whole point.

   </details>

4. <!-- q: exact id="7eb64d01" answer="5" accept="5|five" -->
   ```rust
   let v = vec![900, 1500, 2400, 3000];
   v.sort();
   println!("{}", v.binary_search(&2400).unwrap());
   ```
   Type the printed position.
   <details><summary>Answer</summary>

   $2$. Sorted, the values are $900$ at $0$, $1500$ at $1$, $2400$ at $2$ and $3000$ at $3$, and the search reports the position where $2400$ sits.

   </details>

## Practice — independent task
<!-- bite: 4984a0a6-ddb7-41fc-8adf-38a12b087623 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Write `bill-experiments/my_counter.rs` from scratch: a `Counter` capped at $3$ instead of $5$, collected into a `Vec` and printed.
2. Count three dish names in a `HashMap` using only the entry API, then print the counts sorted by dish name.
3. In a copy of `lazy_check.rs`, change the `take(3)` to `take(2)` and predict the call count before running.
## Practice — independent task: continued
<!-- bite: 2a8baf81-2bf0-470b-8ad7-d2c81892f90e -->

4. Parse `["4", "oops", "9"]` into a `Result<Vec<u32>, _>` with a counting closure, and confirm the count stops at the failing text.

**Done when** your counter has collected three values from one hand-written `next()`, the entry-API counts print sorted with the repeated dish at its correct total, the `take(2)` counter reads $2$ as predicted, and the parse count has stopped at $2$ on the bad text.

## Your project so far
<!-- bite: 76655db4-ae71-4949-9148-940f6708ae31 -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 11: Line data in a Vec, operations, entry-API counts, iterator totals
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
└── lazy_check.rs               ← lesson 11 worked example 2: chain equals loop, call counter, windows, grouping, flatten
```

## Tradeoffs, limits and extensions
<!-- bite: cf0c9781-21b6-45e2-bc27-5df0c1c42ec3 -->

Chains and loops trade in opposite directions. A chain states the steps as a pipeline a reader can scan in one breath, and it cannot forget to update an accumulator by hand; a loop states the accumulation explicitly, which is easier to step through in a debugger and easier to cut short with a `break`. The laziness that makes chains cheap also hides work: a chain built three lines above its consumer reads as dead code until the consumer pulls, which is why the unused-`Map` warning exists.

The collection choices trade the same way. `HashMap` buys speed with unspecified order, so anything printed or compared downstream pays a sort. `BTreeMap` buys order and ranges with a tree's constant factor. And `collect()` is the one allocating step in an otherwise allocation-free chain — the discipline is to stay lazy until the single collection that the rest of the programme actually needs.

## Before moving on
<!-- bite: a1775178-f428-493e-8d6b-a6a69cb395c6 -->

The bill data now has a home and a walk: lines stored in a `Vec`, dishes counted through one entry borrow per line, totals and biggest lines read off chains whose steps provably ran the counted number of times, and the three ownership refusals — double borrow, moved collection, unused chain — each answered by the idiom that replaces it. What the walk cannot yet do is share the walking between two workers at once: the till and the kitchen both wanting the same live bill is a sharing problem a single owner cannot express, and that is where the smart pointers come in.

**Next:** [[languages/03-rust/12-smart-pointers-and-interior-mutability|12 — Smart Pointers and Interior Mutability]]. `Box`, `Rc` and `RefCell` — several owners for one bill, with the borrow check moved to runtime where the compiler cannot see it.

## Related
<!-- bite: b6e3e2b2-1c6b-44f9-8994-733bc4217514 -->
- [[languages/03-rust/09-traits|Traits]] — default methods, which `Iterator` exploits fully
- [[languages/03-rust/18-performance-and-zero-cost|Performance and Zero-Cost Abstractions]] — why the chains are free
- [[languages/03-rust/03-ownership|Ownership]] — `iter` vs `into_iter`
- [[dsa/02-data-structures/03-hash-maps|Hash Maps]] and [[dsa/02-data-structures/07-heaps|Heaps]] — what is underneath these
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 20f63fc5-cbf9-4f46-bad8-33a6d02c9e09 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 11 `bill/` program printed the `Vec` steps ending in the retained $[1500, 2400, 3000]$, the sorted dish counts with jollof at $2$, the grand total $7800$, the parse counts stopping at $2$, and the laziness counter at $0$ then $2$; `counter_check.rs` printed the zip total $18$, the sorted set and map, the collected word and the partition; `lazy_check.rs` printed both totals at $10800$ and the call counter at $0$ then $3$. The intentional failures failed as quoted: E0502 for the naive get-then-insert counter, E0382 for the vector used after its moving loop, and the unused-`Map` warning for the chain with no consumer (that programme compiles and prints nothing). The pull-model picture counts calls from these actual runs — $0$ built, $3$ taken — asserted in the diagram script. Corrections against the original text: the Counter zip sketch is summed whole here at $18$ (the skipped second counter shortens the zip to four pairs); the claim that chains compile to the same machine code as loops is softened to the inlining mechanism, modelled rather than timed, since no benchmark was run; and `dedup` is stated as consecutive-only, with the sort before it doing the uniqueness work. The `FxHashMap` and `itertools` names are reference spellings only, not run here.
- **Level:** Intermediate. **Covers:** The standard collections, and the `Iterator` trait — the best-designed thing in the standard library and the reason Rust reads like a high-level language. `[reference]` material, run-verified as above; the `bill/` programme remains the learner project built inside these lessons, not production experience.
