# Rust

## What Rust is

**Rust is a programming language for fast programs that don't crash from memory mistakes.** It checks your code very strictly before it runs, so many bugs never reach your users.

A language built on a single bet: that "manual memory management *or* a garbage collector" was a false choice. Rust gets memory safety at compile time, with no GC and no runtime cost, by making ownership part of the type system.

> **The thing worth understanding above everything else:** ownership was designed to manage memory, and it turned out to eliminate **data races** for free. The borrow rule — one mutable reference *or* many immutable ones — makes a data race unrepresentable. Java and Go are memory-safe and will still let two threads corrupt a field. That accident is the most interesting result in the language's design, and it's why lesson 13 is called what it is.

## By the end you'll be able to

- explain ownership, borrowing and lifetimes, and fix the compiler errors they cause;
- model data with structs, enums, pattern matching, `Option` and `Result`;
- write generic code with traits, iterators and smart pointers;
- write threaded and async (Tokio) code that the compiler proves free of data races;
- call C through FFI, organise a crate with Cargo, test it and measure it;
- build `billroom`, an orders-file parser and report with threads and a C boundary.

## Lessons

Lessons 3, 4 and 5 are the hard part and everything after assumes them. Don't skip ahead; do expect them to take longer than the rest combined.

**Getting oriented**

0. [[languages/03-rust/00-introduction|00 — Introduction to Rust]] — what Rust is, what it is for, and the route through this subject
1. [[languages/03-rust/01-installing-and-setting-up-rust|01 — Installing and Setting Up Rust]] — install with rustup on any system, record your versions, set up VS Code with rust-analyzer, start `bill/` with `cargo`, and read your first compiler errors properly
2. [[languages/03-rust/02-language-fundamentals|02 — Language Fundamentals]] — bindings, immutability by default, shadowing, expressions-as-values, and the two string types

**The hard part — read slowly**

3. [[languages/03-rust/03-ownership|03 — Ownership]] — three rules, move semantics, `Copy`, and `Drop`. The foundation for all of it
4. [[languages/03-rust/04-borrowing-and-references|04 — Borrowing and References]] — the one rule, non-lexical lifetimes, slices, and **the four patterns that get you unstuck**
5. [[languages/03-rust/05-lifetimes|05 — Lifetimes]] — the scariest syntax, which only *describes* relationships rather than changing them. Elision means you rarely write them

**Modelling data**

6. [[languages/03-rust/06-structs-enums-and-pattern-matching|06 — Structs, Enums and Pattern Matching]] — sum types, exhaustive `match`, and making invalid states unrepresentable
7. [[languages/03-rust/07-option-and-result|07 — Option and Result]] — no null, no exceptions, and the `?` operator
8. [[languages/03-rust/08-error-handling-in-practice|08 — Error Handling in Practice]] — `thiserror` for libraries, `anyhow` for applications, and errors as HTTP responses

**Abstraction**

9. [[languages/03-rust/09-traits|09 — Traits]] — shared behaviour without inheritance, the orphan rule, static vs dynamic dispatch
10. [[languages/03-rust/10-generics-and-trait-bounds|10 — Generics and Trait Bounds]] — monomorphisation, closure traits, const generics
11. [[languages/03-rust/11-collections-and-iterators|11 — Collections and Iterators]] — the best-designed trait in the library, and why chains are as fast as loops

**When the compiler can't prove it**

12. [[languages/03-rust/12-smart-pointers-and-interior-mutability|12 — Smart Pointers and Interior Mutability]] — `Box`, `Rc`, `RefCell`, `Weak`, and moving the borrow check to runtime

**Concurrency**

13. [[languages/03-rust/13-concurrency|13 — Concurrency]] — `Send`/`Sync`, `Arc<Mutex<T>>`, channels, `rayon`, and what "fearless" does and doesn't mean
14. [[languages/03-rust/14-async-and-tokio|14 — Async and Tokio]] — futures, why the runtime isn't in the language, and the three mistakes that make async slower than blocking

**The deep end**

15. [[languages/03-rust/15-unsafe-and-ffi|15 — Unsafe and FFI]] — the five things `unsafe` actually permits, safe abstractions, and calling C
16. [[languages/03-rust/16-modules-cargo-and-testing|16 — Modules, Cargo and Testing]] — visibility, workspaces, feature flags, and testing that's mostly built in
17. [[languages/03-rust/17-macros|17 — Macros]] — `macro_rules!`, derive macros, hygiene, and when a function would do
18. [[languages/03-rust/18-performance-and-zero-cost|18 — Performance and Zero-Cost Abstractions]] — what's genuinely free, what isn't, and measuring instead of guessing

**The honest gaps — written, labelled, not yet run**
19. [[languages/03-rust/19-capstone-1-the-orders-file|19 — Capstone 1: The Orders File Parser]] — the `billroom/` workspace, the macro price table, and a parser whose errors name their line
20. [[languages/03-rust/20-capstone-2-threads-the-c-boundary-and-the-report|20 — Capstone 2: Threads, the C Boundary and the Report]] — scoped-thread pricing, the safe wrapper over the real C library, and the atomic report write
21. [[languages/03-rust/21-capstone-3-tests-measurement-and-handover|21 — Capstone 3: Tests, Measurement and Handover]] — integration tests, the measured optimisation pass, and the handover specced for independent work

**The gaps filled in this conversion**
22. [[languages/03-rust/22-serde-in-depth|22 — Serde in Depth]] — `Serialize`/`Deserialize`, `serde_json`, round-trip correctness, enum tagging
23. [[languages/03-rust/23-no-std-embedded|23 — `no_std` and Embedded]] — `core` vs `alloc`, the panic handler, target triples, the bridge to [[hardware/index|hardware/]]
24. [[languages/03-rust/24-advanced-types|24 — Advanced Types]] — GATs, HRTBs and the typestate pattern

- [[languages/03-rust/interview/index|Rust Interview Prep]] — 32 questions in three rounds (ownership and borrowing; traits, errors and generics; concurrency, async and unsafe), each with a strong-answer checklist, a follow-up, and a link back to the lesson that teaches it

## Where the frameworks are

`languages/` teaches the language; `backend/frameworks/` teaches the frameworks:

### → **[[backend/frameworks/axum/index|backend/frameworks/axum/]]** — Axum, Actix Web, `tower`

## Where Rust shines

Rust is worth its cost when the program's own work is the slow part, when a pause hurts, or when a memory mistake is dangerous. For an ordinary backend that mostly waits for a database, it changes little. [[software-engineering/05-why-companies-change-languages|Why Companies Change Languages]] works through the numbers and four real moves.

## Rust vs Go

They're often presented as competitors and mostly aren't.

| | [[languages/02-go/index\|Go]] | Rust |
|---|---|---|
| Memory safety | GC | compile-time ownership |
| Learning curve | days | weeks to months |
| Compile speed | very fast | slow |
| Concurrency | goroutines, blocking style, no colouring | async/await + threads, colouring |
| Errors | `if err != nil` | `Result` + `?` |
| Best for | services, infra tooling, team throughput | systems, latency-critical, embedded |

**Go optimises for the team; Rust optimises for the machine and the compiler's ability to prove things.** Pick Go when the deadline and the headcount matter more than the last 10%. Pick Rust when a pause, a crash, or a memory bug is genuinely unacceptable.

## About this subject

- **Level:** beginner to advanced.
- **Sources:** cross-referenced against [roadmap.sh Rust](https://roadmap.sh/rust). A full project after the capstone: [[practicals/dynamically-typed-programming-language-in-rust/index|A Dynamically Typed Programming Language in Rust]], in five lessons, and then [[practicals/statically-typed-programming-language-in-rust/index|A Statically Typed Programming Language in Rust]], which adds types to it in five more.
- **Checked:** every complete programme was compiled and run on rustc 1.96.0, and intentional failures quote real compiler output. thiserror, anyhow, tokio and a real C FFI demo were run offline. Benchmark claims are measured pairs, or labelled modelled where they were not measured.
- **Not covered yet:** WebAssembly. `serde` in depth (lesson 22), `no_std`/embedded (lesson 23) and advanced types (GATs, HRTBs, typestate, lesson 24) are now written — each labelled as not yet run on the authoring machine.

## Related
- [[backend/frameworks/axum/index|Rust Backends]] — Axum and Actix
- [[languages/index|Languages]] — the language/framework split rule
- [[languages/02-go/index|Go]] · [[languages/01-java/index|Java]] — the other language courses
- [[practicals/dynamically-typed-programming-language-in-rust/index|A Dynamically Typed Programming Language in Rust]] — use Rust to build a small programming language
- [[practicals/statically-typed-programming-language-in-rust/index|A Statically Typed Programming Language in Rust]] — add a type checker to that language
