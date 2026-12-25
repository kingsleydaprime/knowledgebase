---
id: ccf50d5a-985f-4e95-9305-c7702d6b27c1
kind: interview-bank
---

# Rust Interview Questions: Traits, Errors and Generics

The second round tests promises: what a trait may promise for foreign types, how errors are typed so callers can react, and what generics stamp out at compile time. Each question links back to the note in [[languages/03-rust/index|the Rust course]] that teaches it.

## Traits and dispatch

### The orphan rule
<!-- q: interview id="f05aeb2d" level="beginner" hot="1" -->

You try to implement a standard-library trait for a standard-library type. What stops you, and what is the standard way around it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The orphan rule: an impl is allowed only if the trait or the type belongs to your crate — coherent promises need one owner.
- `impl Display for Vec<String>` owns neither, and rustc refuses it with E0117 before reading any body.
- The refusal protects the ecosystem: two crates could otherwise supply competing impls for the same pair, and no caller could tell which one a build would pick.
- The workaround is a newtype: wrap the foreign type in a struct of your own, and implement the trait for the wrapper, which you do own.
- The wrapper compiles to its inner value — the dance buys the impl at the cost of one named layer.

```rust
use std::fmt::Display;
impl Display for Vec<String> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result { write!(f, "x") }
}
// error[E0117]: only traits defined in the current crate can be
// implemented for types defined outside of the crate
```

**Follow-up:** Your crate defines the trait but not the type. Does the impl go through?

**Detail worth adding:** Yes — owning either side suffices. That asymmetry is the whole rule: the promise needs a single accountable author, in the trait's crate or the type's, and a wrapper is how you become that author for a foreign type ([[languages/03-rust/09-traits|note 09]]).

**Revise:** [[languages/03-rust/09-traits|Traits]].

</details>

### Static vs dynamic dispatch
<!-- q: interview id="b5bc5965" level="intermediate" hot="2" -->

Generic functions or `dyn Trait` — what does each compile to, and what did measuring say?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Static dispatch monomorphises: one specialised copy of the body per concrete type used, at the call sites the compiler can see — inlinable, with no lookup at runtime.
- Dynamic dispatch keeps one copy behind a vtable: a data pointer and a table of function pointers, one indirect jump per call, and heterogeneous collections become possible — one boxed list can hold an `Article` beside an `Order`.
- The copy counts are asserted, not measured: [[languages/03-rust/09-traits|lesson 09]]'s bill calls stamped two static copies for `Order` and `Article` against one dynamic copy.
- Measured honestly, the difference was below the harness's resolution at trivial call sizes — generic and `dyn` calls both rounded under $1$ ns/op in [[languages/03-rust/18-performance-and-zero-cost|lesson 18]]'s pairs, the totals trading places between runs.
- So the cost shape is modelled where it was not measured: the vtable jump and lost inlining are mechanisms, real when the call dominates a profile, noise when it does not.

**Follow-up:** When does the dynamic form win despite the lookup?

**Detail worth adding:** When heterogeneity is the point — a collection whose element type is not known until runtime cannot be a generic instantiation at all. You pay the lookup to hold unlike types side by side, and that is a capability purchase, not a performance accident ([[languages/03-rust/09-traits|note 09]]).

**Revise:** [[languages/03-rust/09-traits|Traits]].

</details>

### Object safety
<!-- q: interview id="d87de58a" level="intermediate" hot="2" -->

`Box<dyn Bad>` is refused with E0038. What fact did the trait object forget, and which methods cause it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A trait object erases the concrete type: the vtable must be buildable without knowing which type it describes.
- A method returning `Self` cannot be stored in that table — the entry would need the very type the object forgot — and the compiler says so at the box, E0038, not dyn compatible.
- Generic methods fail the same way: a vtable entry cannot take a type parameter the erasure discarded.
- The repair shapes: take `&self` and return concrete data, or keep the type static with generics instead of erasing it.
- The native async trait method is the same shape in modern dress: an unnamed future per impl cannot enter a vtable, which is why the boxed spelling exists.

```rust
trait Bad { fn clone_self(&self) -> Self; }
// error[E0038]: the trait `Bad` is not dyn compatible
// ...because method `clone_self` references the `Self` type
```

**Follow-up:** Why does the error fire at the `Box<dyn Bad>` annotation rather than inside the impl?

**Detail worth adding:** Because the impl is fine — calling `clone_self` on a concrete `Bad` knows its `Self`. The promise that breaks is only the erasure's: a table entry must be written once for all implementors, and `Self` is the one thing erasure threw away ([[languages/03-rust/09-traits|note 09]]).

**Revise:** [[languages/03-rust/09-traits|Traits]].

</details>

### Associated types vs generic parameters
<!-- q: interview id="4069e968" level="intermediate" hot="1" -->

A trait needs a second type. When is it an associated type, and when a generic parameter?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An associated type is fixed once per implementation: `type Item;` inside the trait, one impl per type means one associated type per type — `Iterator::Item` is the specimen, because an iterator yields exactly one kind of item.
- A generic parameter may vary per impl: `From<T>` converts from many types, so a type gets many impls, one per source.
- The test is multiplicity: could this type legitimately promise two different values for the slot? If no, associated; if yes, generic.
- Choosing wrong is expensive in both directions — generic `Item` lets one iterator claim to yield two types, associated `T` in `From` forbids a second conversion source.
- Supertraits and blanket impls ride along: a blanket impl over every `Display` type is how `ToString` exists for all of them, sparingly used because it occupies ground other impls might want.

**Follow-up:** `Iterator` used a generic parameter for its item type instead. What breaks first?

**Detail worth adding:** The one-item-kind promise vanishes: the same iterator type could implement `Iterator<Item = A>` and `Iterator<Item = B>`, and a consumer holding it by trait could no longer know what `next()` yields — the type system would have a hole exactly where the trait was meant to close one ([[languages/03-rust/09-traits|note 09]]).

**Revise:** [[languages/03-rust/09-traits|Traits]].

</details>

## Errors

### Error enums: hand-written, then generated
<!-- q: interview id="a53c6c7a" level="intermediate" hot="1" -->

Your library needs its own error type. What are the three pieces of plumbing, and what does generating them buy?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A library error is an enum whose variants are the promise callers match on: not-found, bad input, IO failure — each carrying the data its handling needs.
- Three pieces make it an error: a `Display` message a human can read, a `source()` wiring to the wrapped cause, and a `From` conversion so `?` turns inner errors into your enum at the boundary.
- The capstone's hand-written `BillroomError` writes all three explicitly: `bad quantity on line 3: two` is a message, the `Io` source is the operating system error, the `From` impl is what lets one `?` cross.
- `thiserror` generates the same three from attributes — `#[error(...)]` writes the message, `#[from]` wires conversion and source together — deleting the middle third of the file while keeping the enum matchable.
- The versions that ran in this subject's lessons were `thiserror` 2.0.21, resolved offline from the local cache; the generation changes ceremony, never the type's matchability.

**Follow-up:** The hand-written version repeated the underlying message inside its own sentence and also as the source. What is wrong with that, beyond tidiness?

**Detail worth adding:** The same words appear twice in a printed chain and drift apart the first time one copy is edited. The generated version stops its message at `reading bill` and trusts whoever prints the chain to walk the source — one statement of each fact ([[languages/03-rust/08-error-handling-in-practice|note 08]]).

**Revise:** [[languages/03-rust/08-error-handling-in-practice|Error Handling in Practice]].

</details>

### Box<dyn Error>, anyhow, thiserror: choosing by consumer
<!-- q: interview id="4627e60a" level="intermediate" hot="2" -->

`Box<dyn Error>`, `anyhow`, `thiserror` — when is each the right error type?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `thiserror` in libraries: callers must distinguish failures, so the enum stays typed, named and matchable — your error type is part of your public API.
- `anyhow` in binaries: at the top of the stack nobody matches on your error; erasure buys context layers, `bail!` for condition-noticed failures, and one `?` that accepts everything.
- `Box<dyn Error>` is the zero-dependency spelling of the same erasure for small programmes and `fn main` returns — fine, and strictly less than `anyhow`, which adds context and chain printing besides.
- The split composes: a binary using `anyhow` happily consumes libraries using `thiserror`, and erasure belongs at the top of the stack, never inside a library whose callers need variants.
- The versions run for this subject's lessons: `thiserror` 2.0.21 and `anyhow` 1.0.104, both resolved offline from the local cargo cache.

**Follow-up:** An erased error went in as a plain `io::Error`. How does top-level code recover that fact when it must?

**Detail worth adding:** Through the reserve door: `anyhow`'s `downcast_ref::<io::Error>()` answers when the type asked for is the type that went in — erasure is a one-way door with one typed keyhole kept. And `Box<dyn Error>`'s downcast is the same idea with less ceremony around it ([[languages/03-rust/08-error-handling-in-practice|note 08]]).

**Revise:** [[languages/03-rust/08-error-handling-in-practice|Error Handling in Practice]].

</details>

### Designing ? propagation
<!-- q: interview id="955e0c0b" level="beginner" hot="1" -->

What does designing around `?` actually consist of, beyond writing the operator?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `?` converts and returns in one step — but only if a `From` impl connects the inner error to your function's error type, so the conversion is designed before the operator is written.
- Each layer converts to its own error type: the parse failure becomes the loader's variant at the boundary where the two meet, carrying the line number the lower layer could not know.
- Context is attached where the attempt is named: `anyhow`'s `.context(...)` says what was being done when it failed, and the capture records the creation site, not the propagation path.
- `ok_or` and `ok_or_else` turn absence into an error value at the exact spot it is noticed, so a missing order fails as typed data instead of a panic.
- The reading habit: a printed chain reads top-down from the creation line — the frames below are only callers that ran it.

**Follow-up:** A backtrace names your `.context` line as the first frame of your code and `main` below it. Which line created the error?

**Detail worth adding:** The context line itself — wrapping is conversion into the erased error, and the capture happens there. Creating errors where they happen, not where they are noticed upstairs, is what makes the chain's first frame worth reading ([[languages/03-rust/08-error-handling-in-practice|note 08]]).

**Revise:** [[languages/03-rust/07-option-and-result|Option and Result]].

</details>

## Generics

### Monomorphisation: counted copies, labelled costs
<!-- q: interview id="323ab18a" level="intermediate" hot="1" -->

Generics are said to be zero-cost. What is actually stamped, and what was measured versus modelled?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Monomorphisation stamps one specialised copy of a generic body per concrete instantiation — [[languages/03-rust/10-generics-and-trait-bounds|lesson 10]]'s calls produced seven distinct copies in all: three for `largest`, two for the const-generic `sum`, two for `Point::show`.
- Each copy is ordinary concrete code the optimiser can inline and specialise, with no boxing and no vtable — that mechanism part of "zero cost" is provable from how compilation proceeds.
- The copies are asserted by counting the calls; binary size beyond the count was not measured in those lessons, and claiming a size from a count would be dressing a model as a measurement.
- Measured separately in [[languages/03-rust/18-performance-and-zero-cost|lesson 18]], generic calls against `dyn` calls at trivial sizes both rounded under $1$ ns/op — so at that call size there was no measurable difference to report, and the text labels the vtable cost modelled until a profile earns it.
- The real price shape is the other side: compile time and code size grow with instantiations, paid once at build time instead of per call.

**Follow-up:** A colleague says generics are free, full stop. What two questions turn that slogan into a checkable claim?

**Detail worth adding:** Free compared to what hand-written version, on which workload — and measured with what harness, in which profile? [[languages/03-rust/18-performance-and-zero-cost|Lesson 18]]'s discipline is the answer's spine: assert equal totals, time in release with `black_box`, report the inequality only if it held across runs ([[languages/03-rust/18-performance-and-zero-cost|note 18]]).

**Revise:** [[languages/03-rust/10-generics-and-trait-bounds|Generics and Trait Bounds]].

</details>

### Const generics, at honest scope
<!-- q: interview id="0c1a5179" level="advanced" hot="0" -->

What does a const generic parameter buy, and what are its limits in the forms this subject ran?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `sum::<3>` and `sum::<2>` are different instantiations: the length is part of the type, so arrays of different lengths are different types with separately specialised bodies — two copies from one definition in [[languages/03-rust/10-generics-and-trait-bounds|lesson 10]].
- The $670$ and $110$ totals were run whole: the three-element and two-element sums each stamped their own copy, no runtime length anywhere.
- What it buys is length in the type system: a matrix with dimensions, a fixed buffer whose size a caller can rely on statically.
- The honest limits: the const argument must be a concrete const expression at the call, each distinct value stamps another copy, and the machinery around it — thin wrappers, `?Sized` bounds, `PhantomData` markers for types that only borrow a parameter — is supporting cast, not the headline.
- Like all generics here, cost is the count: copies asserted from calls, compile-time price paid per distinct length used.

**Follow-up:** Why not make length an ordinary runtime `usize` parameter instead?

**Detail worth adding:** Because then the length leaves the type: `[u32; 3]` and `[u32; 2]` values could be passed where each other belongs, and the compiler could no longer keep a $3$-row matrix argument from meeting a $2$-row one. The const parameter keeps the length where the type checker can use it ([[languages/03-rust/10-generics-and-trait-bounds|note 10]]).

**Revise:** [[languages/03-rust/10-generics-and-trait-bounds|Generics and Trait Bounds]].

</details>

### Choosing the bound's shape
<!-- q: interview id="a2a48351" level="intermediate" hot="1" -->

Inline bounds, `where` clauses, `impl Trait` in argument and return position — how do you choose?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Inline `T: Trait` and `where` clauses state the same bound; the `where` form earns its place when several bounds would crowd the signature past reading.
- `impl Trait` in argument position is anonymous generics — a caller-friendly spelling that still monomorphises, one copy per concrete type.
- `impl Trait` in return position hides one concrete type behind the promise: callers may use the trait methods and nothing else about the type.
- The return-position limit is the trap that teaches the rule: two different iterator branches under one `impl Trait` return are refused with E0308, because the hidden type must be exactly one — and the compiler's own suggestion is the boxed `dyn` form.
- Closure trait bounds have their own ladder the subject ran whole: `Fn` callable many times, `FnMut` resuming state, `FnOnce` consuming once — a closure passed where `Fn` was bounded and it only implements `FnOnce` is refused before bodies matter.

**Follow-up:** Why does the two-branch iterator return fail, when both branches satisfy the same trait?

**Detail worth adding:** Because return-position `impl Trait` promises one unnamed concrete type, and two branches are two types — the signature cannot mean "either". Boxing behind `dyn` is the honest spelling of either, at the vtable price the dispatch question already priced ([[languages/03-rust/10-generics-and-trait-bounds|note 10]]).

**Revise:** [[languages/03-rust/10-generics-and-trait-bounds|Generics and Trait Bounds]].

</details>

## Related
- [[languages/03-rust/index|the Rust course]]
- [[languages/03-rust/interview/01-ownership-and-borrowing|Ownership and Borrowing]] — the first round
- [[languages/03-rust/interview/03-concurrency-async-and-unsafe|Concurrency, Async and Unsafe]] — where bounds become thread boundaries
- [[languages/03-rust/interview/index|Rust interview prep]]

*Source: `[reference]` — assembled Dec 2026; the crate versions named are the ones this subject's lessons ran offline, and every programme quoted was run on rustc 1.96.0.*
