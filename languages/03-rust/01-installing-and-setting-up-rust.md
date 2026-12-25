---
id: d15d4d2d-862c-4044-bc0f-1af5799ccf7c
---

# Installing and Setting Up Rust

**Setting up Rust means installing the toolchain through rustup, the compiler `rustc` and the project tool `cargo`, and opening a cargo project in an editor that runs the same checks as you type, so every later lesson runs the same way on your machine.**

## Before you start
<!-- bite: be7f9b4e-8d4b-4c14-bc15-f91c5d62f2c1 -->

You need the orientation in [[languages/03-rust/00-introduction|00 — Introduction to Rust]] and the shared programming ideas in [[programming-fundamentals/index|Programming Fundamentals]]: variables, loops and functions. You should be able to open a terminal, make a folder, move into it and run a command there. No Rust is assumed yet: step 1 checks what your machine already has before anything gets installed.

After this lesson you will be able to:

1. Install Rust with rustup on Windows, macOS or Linux, including the linker each system needs, and record the versions you got.
2. Open a cargo project in VS Code with rust-analyzer, and read what its Problems panel and Run lens tell you.
3. Create the `bill/` cargo project, and run, build, check, test, format and lint the program inside it.
4. Read a real compiler error properly, naming the rule it points at instead of skimming for a line number.

## What Rust is
<!-- bite: 27b5dc46-4710-4dcc-adce-7513cbfb5139 -->

What if the compiler, not the running program, made sure no memory was ever used after it was freed? Rust is a language built on that idea. It checks memory safety while it builds your program, so it needs no garbage collector and still refuses whole classes of bugs before anything runs.

Three named tools do the work, and this lesson installs all three. `rustc` is the compiler: it turns your source into a program and refuses code that breaks the memory rules. `cargo` is the everyday tool you type: it builds, runs, tests, formats and documents the project around the compiler. `rustup` stands behind both and installs and updates the toolchain itself. The small `bill/` program you start here is the one the next four lessons carry forward, one change at a time.

## Think of it like this
<!-- bite: fb7944d8-d678-4329-9c2f-d7d989d17820 -->

Think of one careful caretaker for a small row of houses. Each house has exactly one keyholder at a time, the caretaker keeps a list of who holds which key, and nobody is handed a key to a house somebody else is still living in. When the keyholder leaves, the house is cleaned and locked before the next person moves in.

**Where the analogy stops working.** A caretaker can remember a promise and bend it. The compiler cannot: it checks the rules on every build, in the code as written, and when it refuses a design the fix is to redesign how the data is shared, not to persuade anyone. The list it keeps is not who holds keys, but who owns each value and who is only borrowing it, which is [[languages/03-rust/03-ownership|lesson 03]].

## Where we stopped
<!-- bite: c30f7613-1002-4ab2-9916-c629fa150add -->

No Rust project exists on your machine yet, and maybe no Rust either. By the end of this lesson, a folder called `bill/` will stand holding a cargo project and one runnable program that greets you and opens the kitchen, open in an editor that understands Rust. That program is this subject's running example: a small orders and bill counter, standard library only, that [[languages/03-rust/02-language-fundamentals|lesson 02]] to [[languages/03-rust/05-lifetimes|lesson 05]] each change in place.

## Terms used in this lesson
<!-- bite: 0087c4fb-1a73-4391-93e8-fca2add64d64 -->

1. **Toolchain**: The set of tools that ships together for building Rust programs — `rustc`, `cargo` and the formatter and linter beside them — installed and versioned as one family.
2. **rustc**: The Rust compiler itself. It reads your source, runs the ownership and borrow checks, and only then produces a runnable program.
3. **Cargo**: The command-line tool wrapped around the compiler. It creates projects, builds and runs them, runs tests, formats code, lints it and builds documentation.
4. **rustup**: The installer and version manager for Rust toolchains. It installs the stable toolchain, updates it, and adds components.
5. **Crate**: A Rust package: one library or one binary program with its manifest file `Cargo.toml`. The project you make below is a binary crate named `bill`.
6. **Edition**: A named set of language rules (2015, 2018, 2021, 2024) chosen per crate in `Cargo.toml`, so the language can change without breaking old code.
7. **Linker**: The program that joins compiled pieces into one runnable file. Rust uses the system's linker, which is why each operating system needs one installed.
8. **Macro**: Code that writes code. A name ending in `!`, such as `println!`, is a macro, and it can check things at compile time that a plain function cannot.

## Step 1: Install Rust with rustup
<!-- bite: f23a3e7b-7a5d-4536-afde-de9c7ee40e0f -->

First check, do not assume: run `rustc --version` and `cargo --version`. If both print, go straight to step 2. If either says "command not found", install with **rustup**, the one supported route on every system. Don't use your distribution's `rustc` package: it lags behind and can't add components.

- **Windows:** download and run `rustup-init.exe` from [rustup.rs](https://rustup.rs). Rust needs Microsoft's C++ build tools for linking; when the installer offers to install Visual Studio's build tools, accept.
- **macOS:** run `xcode-select --install` first (it brings the linker), then the script below.
- **Linux:** install a C compiler first (`sudo apt install build-essential` or `sudo dnf install gcc`), then the script:

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Accept the default install. Then add the formatter, the linter and the editor's language server, and open a **new** terminal (open ones don't see the `PATH` change):

```bash
rustup component add clippy rustfmt rust-analyzer
```

If the version commands still fail in a new terminal, the files are there but `PATH` doesn't reach `~/.cargo/bin` (Windows: `%USERPROFILE%\.cargo\bin`).

**Done when** a new terminal prints a version for both `rustc --version` and `cargo --version`.

## Step 2: Record your versions, and what each version brought
<!-- bite: 207066e2-6489-4813-9b99-19022877b41b -->

```bash
rustc --version
cargo --version
rustup update        # later, any time: move to the newest stable
```

On this course's machine they printed `rustc 1.96.0 (ac68faa20 2026-05-25)` and `cargo 1.96.0 (30a34c682 2026-05-25)`; yours print your own. Write those lines down: later claims about error codes and formatting are claims about *that* version. Stable Rust ships every six weeks, and editions bundle the bigger changes:

| Version | Brought |
|---|---|
| 1.0 (2015) | the stable language, edition 2015 |
| 1.31 (2018) | **edition 2018**: simpler module paths, smarter borrow checking |
| 1.39 (2019) | `async`/`await` |
| 1.56 (2021) | **edition 2021**: closures capture only the fields they use |
| 1.65 (2022) | `let … else`, generic associated types |
| 1.75 (2023) | `async fn` in traits |
| 1.85 (2025) | **edition 2024**, which `cargo new` now writes |
| 1.88 (2025) | `if let` chains (edition 2024) |

**Done when** your two version lines are written down and you can name the edition a new project gets.

## Step 3: Set up your editor: VS Code and rust-analyzer
<!-- bite: f37ef3a4-b549-4362-a7c9-f1c6711462cc -->

Any editor works; this course uses [VS Code](https://code.visualstudio.com) because its Rust support is free and complete.

1. Install VS Code, open the Extensions view (`Ctrl+Shift+X`, macOS `Cmd+Shift+X`), and install **rust-analyzer** by The Rust Programming Language.
2. Open the `bill/` folder from step 4 once it exists: **File → Open Folder…** (or `code .` from inside it). rust-analyzer only wakes up in a folder with a `Cargo.toml`.
3. Optional but worth it: in Settings, turn on **Editor: Format On Save**, so saving runs `rustfmt`.

A short tour of what you opened:

- **Explorer** (left): your files. `target/` appears after the first build; leave it alone.
- **Status bar** (bottom): `rust-analyzer` with a spinner while it indexes the project the first time.
- **Run | Debug** (grey links above `fn main`): runs the program in the editor's terminal.
- **Terminal** (`` Ctrl+` ``): opens inside `bill/`, where every command in this lesson runs.
- **Problems** (`Ctrl+Shift+M`): every error `cargo check` finds, refreshed each time you save.

**Done when** the Run link shows above `fn main` and the integrated terminal starts in `bill/`.

## Step 4: Create the bill project
<!-- bite: 90f6b37e-f96c-497b-a030-2fb09add5a67 -->

Make the folder that carries the next five lessons, and let cargo create the project inside it:

```bash
cargo new bill
cd bill
```

`cargo new bill` writes a `Cargo.toml` manifest naming the package `bill` with `edition = "2024"`, a `src/main.rs` holding a starter program, and nothing else. From this point, `cargo run` builds and runs the program in this folder. Now open `bill/` in VS Code (step 3).

**Done when** `Cargo.toml` stands in `bill/` and `src/main.rs` stands beside it, and your terminal is inside `bill/`.

## Step 5: The cargo commands, and two habits
<!-- bite: 6911321c-3a8b-4464-977c-8496d6ade50d -->

The nine commands you will type most often are these:

```bash
cargo build                  # debug build -> target/debug/
cargo build --release        # optimised -> target/release/ (always benchmark this one)
cargo run                    # build and run
cargo check                  # type-check WITHOUT code generation — much faster, use constantly
cargo test
cargo fmt                    # rustfmt; non-negotiable, like gofmt
cargo clippy                 # the linter, and it is unusually good
cargo doc --open             # generate and view docs for you AND your dependencies
cargo tree                   # dependency graph
```

**Run `cargo check` after every few lines.** It skips code generation, so it is several times faster than `cargo build`, and while you are fighting the type system that is all you need. **Take clippy seriously.** It catches real bugs and teaches idiom; a clean clippy run is part of "it compiles" in this subject from here on. [[languages/03-rust/01-installing-and-setting-up-rust|Lesson 01]] to [[languages/03-rust/05-lifetimes|lesson 05]] use no external crates, so nothing needs downloading and every program runs offline.

## Worked example 1: hello, built and run three ways
<!-- bite: a8ec445d-0c9a-4921-9322-293c3b6dd0e4 -->

In `bill/`, replace the starter `src/main.rs` with this complete program, then run the commands under it from inside `bill/`:

```rust
fn main() {
    println!("hello");
    println!("bill: kitchen open");
}
```

```bash
cargo run
cargo build
./target/debug/bill
cargo build --release
./target/release/bill
```

Predict before you run: `cargo run` builds, then prints two lines; the debug build prints nothing and leaves `target/debug/bill`; running that binary prints the same two lines again; the release build and its binary do the same. On the authoring machine every run printed exactly:

```text
hello
bill: kitchen open
```

## Worked example 2: the toolchain checks the same program
<!-- bite: 74ddb3d3-9072-4dff-8f5f-8f8ca6375971 -->

A program that runs is not yet a program that passes. Run the checking half of the command family on the same `bill/` folder:

```bash
cargo check
cargo test
cargo fmt -- --check
cargo clippy
```

`cargo check` printed `Checking bill v0.1.0` and finished with no errors. `cargo test` on a project with no tests yet succeeded and reported `running 0 tests` with `0 passed` — the honest output for lesson 01, not an error. `cargo fmt -- --check` printed nothing, meaning the file already matches rustfmt's one fixed style, and `cargo clippy` found nothing to warn about. One tool family did all of that, and `rustc` underneath did the compiling:

![The Rust toolchain commands map showing rustup supplying the toolchains while cargo runs and builds the bill program, checks it without code generation, tests it with zero tests in the first lesson, formats and lints it, and rustc compiles underneath them all](images/rust-toolchain.svg)

**Done when** all four commands have finished cleanly in your `bill/` folder and you can say which one you would run while fighting the type system, and why.

## Worked example 3: three surprises, failing on purpose
<!-- bite: 7d8e61fe-1586-4502-b4c1-747b99939b6a -->

Three things about Rust surprise newcomers, and each is the compiler explaining itself early: variables can't change unless you say `mut`, a function's last expression is its return value, and `println!` is a macro that checks its format string while building. Each program below is complete and an **intentional failure**. Run them one at a time as scratch files outside `bill/` with `rustc --edition 2024 <file>.rs`, read the trimmed real error, then delete the file. First, assigning to an immutable binding:

```rust
fn main() {
    let x = 5;
    x = 6;
    println!("{x}");
}
```

```text
error[E0384]: cannot assign twice to immutable variable `x`
  |
2 |     let x = 5;
  |         - first assignment to `x`
3 |     x = 6;
  |     ^^^^^ cannot assign twice to immutable variable
```

The fix it suggests: write `let mut x = 5;` when the value is meant to change. Mutability is opt-in, the reverse of nearly every other language.

## Worked example 3: the semicolon and the macro
<!-- bite: 26010d0f-c0e5-4fbe-afbb-5e8d9937dc42 -->

Next, a semicolon on the last line turns the value into a statement and throws it away:

```rust
fn add(a: i32, b: i32) -> i32 {
    a + b;
}

fn main() {
    println!("{}", add(2, 3));
}
```

```text
error[E0308]: mismatched types
  |
1 | fn add(a: i32, b: i32) -> i32 {
  |    ---                    ^^^ expected `i32`, found `()`
2 |     a + b;
  |          - help: remove this semicolon to return this value
```

Last, `fn main() { println!("{}", ); }` stops the build with `error: 1 positional argument in format string, but no arguments were given`. No error code there: the macro itself caught it, at compile time all the same.

**Read the errors properly.** The first line names the rule, the underlines point at every line involved, and the help line often gives the fix. `rustc --explain E0308` prints a full write-up with examples for any code.

**Done when** you have seen all three errors, can say in one sentence each why the compiler stopped, and have deleted the three scratch files.

## The Rust in this lesson
<!-- bite: b4db7f22-1a9a-4448-b5f6-80745d5d5a0d -->

1. **`rustc --version` and `cargo --version`**: The check-and-record habit. Your recorded lines are the versions every later lesson's claims are about.
2. **`rustup`**: Installs and updates the toolchain (`rustup update`), and adds components such as clippy, rustfmt and rust-analyzer.
3. **`cargo new bill`**: Creates the project — `Cargo.toml` manifest plus `src/main.rs` — that the next four lessons change in place.
4. **`cargo run`, `cargo build`, `cargo build --release`**: Run it, build the debug binary in `target/debug/`, or build the optimised binary in `target/release/` that you benchmark.
5. **`cargo check`**: Type-checks with no code generation. The fast loop while you are learning, tried after every few lines.
6. **`cargo test`, `cargo fmt`, `cargo clippy`**: The checking half of the same tool — tests, the one fixed formatting, and a linter that catches real bug patterns.
7. **`println!` and immutable-by-default bindings**: The macro exclamation mark with compile-time format checking, `let` versus `let mut`, and the trailing expression that returns without a semicolon.

## Common pitfalls and traps
<!-- bite: 2299d3e5-dd0b-4af0-a2ca-9180a7f4d3f6 -->

1. **Installing Rust without a linker.** The build fails with `linker 'cc' not found` (or `link.exe` on Windows). Install the system's C tools from step 1 and build again.
2. **Assuming a version instead of recording one.** Run both version commands, write the lines down, and check again when something surprises you.
3. **Skimming an error for its line number.** Read the first line for the rule, then every underlined line, then the suggestion.
4. **Adding a semicolon to the last line of a function.** `a + b;` returns `()` and fails with E0308. The trailing expression is the return value.
5. **Adding `mut` everywhere.** Add it where a value genuinely changes, and nowhere else: the borrow checker needs to know what can change.
6. **Running cargo from the wrong folder.** `cargo run` builds the project you are standing in. If the output is not your program, check where you are.
7. **Benchmarking the debug build.** Timings that matter come from `cargo build --release` and `target/release/`.

## Check your understanding
<!-- bite: 92c41747-3960-473b-8dd8-e92031a2e1ee -->

Try each one before you open the answer.

1. <!-- q: mcq id="8e18f0e2" -->
   Rust's claim against the old choice between manual memory management and a garbage collector is that:

   - [ ] Manual memory is always faster, so the collector was unnecessary
   - [x] Memory safety can be checked at compile time, with no garbage collector and no runtime cost for the check
   - [ ] A garbage collector is required for safety in every case

   <details><summary>Answer</summary>

   Memory safety at compile time, with no garbage collector. Ownership in the type system is how Rust makes that claim, and it also rules out data races that a garbage collector permits.

   </details>

2. <!-- q: exact id="f82df834" answer="cargo check" accept="cargo check|cargo check ." -->
   Which cargo command type-checks a program without generating code, so you can run it constantly while learning?

   <details><summary>Answer</summary>

   `cargo check`. It skips code generation, so it is several times faster than `cargo build`, and while you are fighting the type system that is all you need.

   </details>

3. <!-- q: gap id="f9738727" answers="rustup" -->
   The tool that installs Rust toolchains, updates them and adds components is named ___.

   <details><summary>Answer</summary>

   `rustup`. It stands behind `rustc` and `cargo`, installs the components beside them, and is the one install route on every operating system.

   </details>

4. <!-- q: mcq id="ff3f7318" -->
   `let x = 5;` followed by `x = 6;` inside `main`. What happens?

   - [ ] The program runs and prints 6
   - [x] Compilation fails with E0384, cannot assign twice to immutable variable
   - [ ] The program runs and prints 5, silently ignoring the assignment

   <details><summary>Answer</summary>

   Compilation fails. Bindings are immutable by default, and changing one needs `let mut x = 5;` written at the declaration.

   </details>

5. <!-- q: open id="ae10ca49" -->
   In your own words: what does a Rust compiler error message usually give you that a skimmed line number does not?

   <details><summary>Answer</summary>

   Model answer: the rule itself in its first line, every source line the rule involves underlined in its place, and often a suggested fix. The message is deliberately written as the explanation of what you got wrong, so reading it fully teaches the concept while you fix the code.

   </details>

6. <!-- q: exact id="ee803db5" answer="macro" accept="macro|a macro" -->
   `println!` ends with an exclamation mark because it is a what, rather than a function? Type the one word.

   <details><summary>Answer</summary>

   A macro. Macros check their format strings at compile time, which is why a missing argument is a build failure instead of a runtime surprise.

   </details>

7. <!-- q: mcq id="2b14894b" -->
   You installed Rust with rustup on a fresh Linux machine, and `cargo run` fails with `linker 'cc' not found`. What is missing?

   - [ ] A newer Rust version, so run `rustup update`
   - [x] The system's C tools, which bring the linker Rust uses
   - [ ] The rust-analyzer component

   <details><summary>Answer</summary>

   The linker. Rust compiles your code itself but joins the pieces with the system's linker, so Linux needs `build-essential` or `gcc`, macOS needs `xcode-select --install`, and Windows needs Microsoft's C++ build tools.

   </details>

8. <!-- q: exact id="61564939" answer="2024" -->
   On Rust 1.85 or newer, which edition does `cargo new` write into `Cargo.toml`?

   <details><summary>Answer</summary>

   2024. The edition is chosen per crate, so an older crate can stay on 2021 while yours uses the newer rules.

   </details>

## Check your understanding: worked problems
<!-- bite: 16ac7345-0625-4aae-8028-ca50516766f9 -->

1. <!-- q: exact id="e1f64ad3" answer="E0308" accept="e0308" -->
   A function promises `-> i32` and its body ends with `a + b;` semicolon included. Type the error code the compiler emits.

   <details><summary>Answer</summary>

   E0308, mismatched types. The semicolon discards the `i32` and the body implicitly returns `()` where `i32` was promised, and the compiler even suggests removing the semicolon.

   </details>

2. <!-- q: exact id="d17e42ac" answer="target/release/bill" accept="target/release/bill|release/bill" -->
   Standing in `bill/`, you run `cargo build --release`. Name the binary it leaves, as a path from `bill/`.

   <details><summary>Answer</summary>

   `target/release/bill`. The `--release` flag builds the optimised binary there instead of in `target/debug/`, and that is the binary any timing claim must come from.

   </details>

3. <!-- q: mcq id="24dc1ece" -->
   `cargo test` runs in the brand-new `bill/` project of this lesson, which has no tests. What is the honest outcome?

   - [ ] It fails, because a project must have tests before it may build
   - [x] It succeeds and reports running 0 tests, 0 passed
   - [ ] It formats the source files as a side effect

   <details><summary>Answer</summary>

   It succeeds and reports zero tests. Testing is built into the same tool, and an empty test suite is a fact to state, not an error to hide.

   </details>

4. <!-- q: open id="470466c4" -->
   A teammate says: "I added the semicolon to the last line, nothing else changed, and now the function returns 0 at runtime every time." Pick the statement apart using what the compiler actually does here.

   <details><summary>Answer</summary>

   Model answer: in Rust the program cannot run at all. The trailing `a + b;` discards the value, so the body returns `()` where `i32` was promised and the build fails with E0308 before anything executes. There is no runtime behaviour to observe, which is exactly the protection the claim is about.

   </details>

## Practice — independent task
<!-- bite: 9e211937-3bb1-4ab3-8101-d189e8676702 -->

In your own `bill/` folder, without looking back at the worked examples:

1. Record your `rustc --version` and `cargo --version` lines in a note beside the project, then run `rustup component list --installed` and write down whether clippy and rustfmt are among them.
2. Break the program on purpose: change `println!("hello");` into something that assigns to an immutable binding, run `cargo run`, and read the whole error. Then fix it the compiler's way and run again.
3. Add the `add` function from worked example 3 with the stray semicolon, save, and find E0308 in the Problems panel before you run anything. Remove the semicolon and check again.
4. Run `cargo check`, `cargo test`, `cargo fmt -- --check` and `cargo clippy`, then build both profiles and run both binaries.

**Done when** your recorded version lines exist, both broken versions have been seen failing and then fixed, the four checking commands finish cleanly, and both the debug and release binaries have printed the greeting.

## Your project so far
<!-- bite: b9e989a7-c79b-4705-98ae-21de71fd9ebd -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 01: prints hello, then bill: kitchen open
```

The `target/` folder from the builds is build output, not source, so it is not part of the project you carry forward — rebuild it any time with `cargo build`.

## Tradeoffs, limits and extensions
<!-- bite: 1885171a-2257-4ed3-b2dd-7809e8e71930 -->

Before Rust you picked one of two deals. **Manual memory**, in C and C++, gives full control and no runtime cost, and you personally guarantee no pointer outlives its data; Microsoft and Google have both reported that roughly 70% of their serious security bugs are memory-safety bugs. **A garbage collector**, in Java, Go, Python and JavaScript, guarantees it for you at the cost of pauses and a heavier runtime. Rust's claim is that this was a false choice: if it compiles, that whole category of bug is gone, data races included.

The price is real: a front-loaded learning curve (expect [[languages/03-rust/03-ownership|lesson 03]] to [[languages/03-rust/05-lifetimes|lesson 05]] to take longest), fights with the borrow checker that usually mean the design is wrong, slow builds on large projects, and data structures like cyclic graphs that need [[languages/03-rust/12-smart-pointers-and-interior-mutability|smart pointers]].

| | Go | Rust |
|---|---|---|
| Memory safety | garbage collector | compile-time ownership |
| Learning curve | days | weeks to months |
| Compile speed | very fast | slow |
| Best for | services, infra tooling | systems, latency-critical, embedded |

Pick [[languages/02-go/index|Go]] when the team and the deadline matter more than the last 10% of performance; pick Rust when a crash, a pause or a memory bug is unacceptable. Rust is weak for quick prototypes and scripts, where the safety buys little.

## Before moving on
<!-- bite: 0a69da29-c808-4b43-bae4-ac10b6fdb9be -->

The toolchain stands: your versions are recorded, `bill/` is a cargo project open in an editor that checks it as you save, and one command family runs, builds, checks, tests, formats and lints the same program — and refuses your first three deliberate mistakes with explanations worth reading. What the program is made of is next: the bindings, types, expressions, control flow and text underneath the greeting you just printed.

**Next:** [[languages/03-rust/02-language-fundamentals|02 — Language Fundamentals]]. Bindings and shadowing, the numeric types with their overflow choices, expressions as values, control flow, and the two string types, added to the same `bill/` program.

## Related
<!-- bite: b556aff4-af46-4cad-bac2-af9dad9aa58a -->
- [[languages/03-rust/00-introduction|Introduction to Rust]] — what Rust is for, and the route through this subject
- [[languages/03-rust/02-language-fundamentals|Language Fundamentals]] — the pieces your program is built from
- [[languages/03-rust/03-ownership|Ownership]] — the idea everything else rests on
- [[languages/03-rust/04-borrowing-and-references|Borrowing and References]] — where you write and read borrow errors yourself
- [[languages/03-rust/16-modules-cargo-and-testing|Modules, Cargo and Testing]] — the toolchain in depth
- [[languages/02-go/01-installing-and-setting-up-go|Installing and Setting Up Go]] — the other one-tool toolchain
- [[backend/frameworks/axum/index|Rust Backends]] — Axum and Actix
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 4c3b0839-b0f2-4171-9529-91477ea8f176 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0 (the exact version strings are in step 2), standard library only — the `bill/` program built by cargo and run as both the debug and release binaries printed `hello` and `bill: kitchen open`; `cargo check`, `cargo test` (running 0 tests), `cargo fmt -- --check` and `cargo clippy` all finished cleanly; `cargo new` wrote `edition = "2024"`. The three intentional-failure programs failed as quoted (E0384, E0308, and the macro's format-string error), first run with `--edition 2021`; the errors are the same under 2024. The install routes for Windows, macOS and Linux distributions other than the author's, and the VS Code steps, are instructions for your machine written from each tool's documentation, not exercised here.
- **Level:** Beginner. Installing Rust, its toolchain, and an editor set up to match. The `bill/` program is the learner project built inside these lessons.

*Sources: rustup.rs and the Rust installation guide, the Rust release notes and Edition Guide, the rust-analyzer manual.*
