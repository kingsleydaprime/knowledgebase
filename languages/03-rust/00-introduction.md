---
id: e612eafc-0375-4a78-a7d9-39195d28ebf1
---

# Introduction to Rust

**Rust is a programming language for fast programs that do not crash from memory mistakes.**

## Before you start
<!-- bite: 30e9868f-6176-49d4-b023-3a29a519c80c -->

You need the shared programming ideas first: variables, loops and functions. [[programming-fundamentals/index|Programming Fundamentals]] teaches those, and this subject assumes them rather than repeating them.

By the end of this lesson you can:

- say in your own words what Rust is for;
- name the route through this subject, and say which early part is the hard part;
- say what kinds of programs you will be writing along that route;
- say what to have ready before [[languages/03-rust/01-installing-and-setting-up-rust|lesson 01]] sets up the tools, and what you will have built by the end.

## What Rust is
<!-- bite: d2ef29cf-a063-41f3-8f89-6711cb1449e8 -->

Rust checks your code very strictly before it runs, so many bugs never reach your users.

Rust is built on one bet: that the old choice between managing memory by hand and accepting a garbage collector was a false choice. Instead, ownership is part of the type system, so memory safety is checked before the program runs, with no garbage collector and no running cost paid for that check. The same rules have a second result: the rule that allows one writer or many readers, but never both together, makes data races impossible to write in ordinary safe code.

That shape suits systems software, tools where speed matters, embedded work, game engines and services where a pause, a crash or a memory bug is genuinely unacceptable. It is deliberately not the quickest way to prototype or to script. [[languages/03-rust/01-installing-and-setting-up-rust|Lesson 01]] is blunt about the price: a real learning curve, slow building on large projects, and designs that sometimes fight the ownership rules.

## Think of it like this
<!-- bite: 3155f5c3-b3d8-4f2f-bd3c-c4e70233df5f -->

Think of a strict proofreader who will not let a manuscript go to the printer until every page is accounted for. Someone has to own each page, nobody else can quietly rewrite a page that somebody else is still reading, and missing pages are treated as a serious problem rather than a surprise later. Rust's checker is strict in a similar spirit about memory: who owns each piece of data is stated, and sharing follows rules.

The analogy stops where a proofreader would stop. The checker does not understand what your program means, only the ownership relationships you have written. When it refuses a design, the fix is often to redesign the data sharing itself, which is why the early part of this subject feels like learning a new way to think, not just new spelling.

## The key ideas, before you start
<!-- bite: 7dab282a-1bc1-4ed4-ad39-c923820c48e8 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Every value has one owner.** When the owner goes out of scope, the value is freed, with no garbage collector ([[languages/03-rust/03-ownership|lesson 03]]).
2. **Borrowing: many readers or one writer.** You can lend a value out, and the compiler checks the rule before the program runs ([[languages/03-rust/04-borrowing-and-references|lesson 04]]).
3. **No null and no exceptions.** A value that might be missing is an Option, and a result that might fail is a Result, so you have to deal with both ([[languages/03-rust/07-option-and-result|lesson 07]] and [[languages/03-rust/08-error-handling-in-practice|lesson 08]]).
4. **Traits describe shared behaviour.** Different types can promise the same abilities, such as being printed or compared ([[languages/03-rust/09-traits|lesson 09]]).
5. **The same rules make threads safe.** Ownership and borrowing stop two threads changing the same data at once, at compile time ([[languages/03-rust/13-concurrency|lesson 13]]).

## What you'll learn in this subject
<!-- bite: 40977b91-4064-45a6-87ab-8d52d859c46a -->

The route starts with orientation, spends its hardest stretch on ownership, and only then moves through modelling data, abstraction, concurrency and the deep end:

- **Set up:** [[languages/03-rust/01-installing-and-setting-up-rust|Installing and Setting Up Rust]].
- **Getting oriented:** [[languages/03-rust/02-language-fundamentals|Language Fundamentals]].
- **The hard part:** [[languages/03-rust/03-ownership|Ownership]]; [[languages/03-rust/04-borrowing-and-references|Borrowing and References]]; [[languages/03-rust/05-lifetimes|Lifetimes]].
- **Modelling data:** [[languages/03-rust/06-structs-enums-and-pattern-matching|Structs, Enums and Pattern Matching]]; [[languages/03-rust/07-option-and-result|Option and Result]]; [[languages/03-rust/08-error-handling-in-practice|Error Handling in Practice]].
- **Abstraction:** [[languages/03-rust/09-traits|Traits]]; [[languages/03-rust/10-generics-and-trait-bounds|Generics and Trait Bounds]]; [[languages/03-rust/11-collections-and-iterators|Collections and Iterators]]; [[languages/03-rust/12-smart-pointers-and-interior-mutability|Smart Pointers and Interior Mutability]].
- **Concurrency and the deep end:** [[languages/03-rust/13-concurrency|Concurrency]]; [[languages/03-rust/14-async-and-tokio|Async and Tokio]]; [[languages/03-rust/15-unsafe-and-ffi|Unsafe and FFI]]; [[languages/03-rust/16-modules-cargo-and-testing|Modules, Cargo and Testing]]; [[languages/03-rust/17-macros|Macros]]; [[languages/03-rust/18-performance-and-zero-cost|Performance and Zero-Cost Abstractions]].
- **Capstone, assembled yourself:** [[languages/03-rust/19-capstone-1-the-orders-file|Capstone 1]]; [[languages/03-rust/20-capstone-2-threads-the-c-boundary-and-the-report|Capstone 2]]; [[languages/03-rust/21-capstone-3-tests-measurement-and-handover|Capstone 3]].
- **Interview bank:** [[languages/03-rust/interview/index|Rust Interview Prep]], for when you can build and want to explain it under questions.

[[languages/03-rust/01-installing-and-setting-up-rust|Lesson 01]] to [[languages/03-rust/18-performance-and-zero-cost|lesson 18]] grow one small program, `bill/`, a step at a time. By the end you will have built `billroom/`, which reads a file of orders, prices them on several threads, totals them through a small C library, and writes a report nobody can catch half-written: tested from outside and timed. That is the kind of program Rust is chosen for, where memory mistakes and threads that trip over each other must be designed out rather than patched later.

**Have ready for [[languages/03-rust/01-installing-and-setting-up-rust|lesson 01]]:** a computer where you can install programs (Windows, macOS or Linux), a terminal you can open, and about half an hour. [[languages/03-rust/01-installing-and-setting-up-rust|Lesson 01]] installs Rust, the linker it needs and VS Code; nothing needs installing before it.

Read in order, and expect the early ownership lessons to take longer than the rest combined. Nothing here installs anything or asks you to write code.

## Check your understanding
<!-- bite: aa89ae1d-f36a-4fdc-812e-3368022bb7ff -->

Try each one before you open the answer.

1. <!-- q: mcq id="6eab3326" -->
   What claim is Rust built on?
   - [x] Memory safety can be checked before running, without a garbage collector
   - [ ] Memory must always be managed entirely by hand
   - [ ] A garbage collector is the only safe option

   <details><summary>Answer</summary>

   Memory safety can be checked before running, without a garbage collector. Ownership in the type system is how Rust makes that claim.

   </details>

2. <!-- q: open id="e806dc66" -->
   The borrow rule allows either one mutable reference or many immutable references, never both at once. Why does that rule also rule out data races?

   <details><summary>Answer</summary>

   Model answer: a data race needs at least one writer working alongside another access to the same data. The borrow rule makes that combination impossible to write in safe code, so the race cannot be represented at all.

   </details>

3. <!-- q: gap id="27db32ab" answers="ownership" -->
   Rust gets memory safety at build time by making ___ part of its type system.

   <details><summary>Answer</summary>

   Ownership.

   </details>

## Before moving on
<!-- bite: c66a555d-e8e6-4b2d-a93c-4a70496b7647 -->

**Done when** you can say, in your own words and without looking: what Rust is for, why [[languages/03-rust/03-ownership|lesson 03]] to [[languages/03-rust/05-lifetimes|lesson 05]] are the stretch to take slowly, and the kinds of programs this subject is aiming at.

**Next:** [[languages/03-rust/01-installing-and-setting-up-rust|Installing and Setting Up Rust]]. It installs Rust and its editor support, starts the `bill/` program, and shows you how to read the compiler's first refusals.

## Related
<!-- bite: f59370ea-78a2-4a49-a249-60120697c2d8 -->

- [[languages/index|Languages]] — every language course, and which language suits which work.
- [[languages/03-rust/01-installing-and-setting-up-rust|Installing and Setting Up Rust]] — the next lesson: install Rust, set up the editor, start `bill/`.

## About this lesson
<!-- bite: 8e5869c4-e9aa-453a-b7a5-494a5265e472 -->

**Level:** Beginner. **Covers:** what Rust is, what it is for, and the route through this subject. **Sources:** the Rust subject index and [[languages/03-rust/01-installing-and-setting-up-rust|lesson 01]].
