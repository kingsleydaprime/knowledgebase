---
id: 93e62880-d24a-4074-b6c5-1072465ea70f
---

# A Full Stack and a Leak

**Rust keeps your memory safe, but how much you use and when you give it back are still your job.**

## Before you start
<!-- bite: c7e3a448-247c-4ae4-b9ef-f6c1aeceae06 -->

You need Suya with functions, from [[practicals/dynamically-typed-programming-language-in-rust/04-following-the-compiler/index|Following the Compiler]].

After this lesson you will be able to:

- explain why deep recursion can crash a Rust program, and prevent it;
- explain how `Rc` can leak memory;
- compare what Go and Rust each did for us.

## What is left to go wrong
<!-- bite: 005ef713-c690-48f5-83eb-0f278984a944 -->

Suya has names, choices, loops and functions, and every test passes. So is it finished?

Two problems are hiding. Both are about memory, and neither is a mistake in the logic. The first crashes the program. The second makes no noise at all.

## Think of it like this
<!-- bite: 27806135-8968-4718-8796-62925d9f111e -->

Every time you stop one job to do another, you put a plate on a pile to remind you where you were. Finish the job, and the plate comes off. That pile is the **stack**.

Now suppose each job makes you start another, and none ever finishes. The pile reaches the ceiling and falls. That is the first problem.

The second is different: two plates in the cupboard, each with a note saying "don't throw away, the other one needs me". Nobody eats from them, and nobody can throw them away.

Where the picture stops working: you can see the pile growing. A program gives no warning before the stack is full.

## Where we stopped
<!-- bite: 659add45-0eec-404d-b262-8a6a0020b3af -->

`orders.suya` runs, and each table keeps its own count.

## Step 1: the stack runs out
<!-- bite: a7144465-87a3-42d5-a1a6-781a85d86d37 -->

`interp.rs` allows 1,000 calls inside each other, so a Suya function that calls itself for ever should give a neat message. Add this to the list in `mistakes`, in `src/tests.rs`:

```rust
        (
            "fn f() { return f(); } f();",
            "line 1: f called itself too many times",
        ),
```

`cargo test` gave us this instead:

```text
thread 'tests::mistakes' has overflowed its stack
fatal runtime error: stack overflow, aborting
```

## Step 1: why it ran out
<!-- bite: b3d7eddc-d6c3-40d3-8610-89a2073529c8 -->

Each Suya call is several Rust calls inside each other, and each one takes space on the **stack**. Rust's stack has a fixed size: 2 MB for a new thread, and usually 8 MB for the main one on Linux. A test runs in a new thread, so it ran out before our limit was reached. Running the same program normally just fitted, which is worse: the bug was there, and we couldn't see it.

> **A stack overflow is an error that occurs when a program uses more call stack memory than is available.**

Go's stack grows by itself, so the Go version never showed this. Rust makes us choose.

![With a 2 MB or 4 MB stack the program crashed before 1,000 calls, and with 8 MB or more it reached the limit and gave our message](../../images/suya-rust-stack.svg)

## Step 2: ask for enough stack
<!-- bite: b04ea00c-6ec2-4881-a745-1265e3ffb919 -->

We measured it: in a debug build, 1,000 calls overflowed 4 MB and fitted in 8 MB. We ask for 64 MB to leave plenty of room. The system only hands over the part that gets used.

Replace `src/main.rs` with this:

```rust
mod ast;
mod env;
mod error;
mod interp;
mod lexer;
mod parser;
#[cfg(test)]
mod tests;
mod token;
mod value;

use std::io::Write;
use std::{env as system, fs, process, thread};

/// Room for 1,000 Suya calls inside each other. Rust threads get 2 MB unless we ask.
const STACK: usize = 64 * 1024 * 1024;

/// Takes source code all the way to its output.
fn run(source: &str, out: impl Write + Send) -> Result<(), error::Error> {
    let work = || {
        let program = parser::parse(lexer::lex(source)?)?;
        interp::Interp::new(out).run(&program, &env::Env::new(None))?;
        Ok(())
    };
    thread::scope(|scope| {
        let builder = thread::Builder::new().stack_size(STACK);
        let worker = builder
            .spawn_scoped(scope, work)
            .expect("could not start a thread");
        worker.join().expect("the interpreter itself crashed")
    })
}

fn main() {
    let Some(path) = system::args().nth(1) else {
        eprintln!("usage: cargo run program.suya");
        process::exit(2);
    };
    let source = fs::read_to_string(&path).unwrap_or_else(|problem| {
        eprintln!("{path}: {problem}");
        process::exit(1);
    });
    if let Err(mistake) = run(&source, std::io::stdout()) {
        eprintln!("{mistake}");
        process::exit(1);
    }
}
```

Run `cargo test` again. Now the runaway function gets its message: `line 1: f called itself too many times`.

**Lab:** the finished files are in [`labs/rust/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/labs/rust) beside this lesson.

## The leak
<!-- bite: c9e03590-fc80-49aa-84f6-c8e9b0185a9e -->

Here is the circle again. When you write `fn f() {}`, the scope gets a name `f`. The value of `f` holds an arrow back to that scope.

![The scope holds the function f, and f points back to the scope, so each keeps the other's count at 1](../../images/suya-rust-cycle.svg)

`Rc` frees a value when its count reaches zero. But the scope waits for the function, and the function waits for the scope. Neither count ever gets there.

> **A reference cycle is a group of values that refer to one another, so that their reference counts never reach zero and their memory is never freed.**

We checked by printing a line whenever a scope is freed. For `{ let a = 1; }` it printed. For `{ let a = 1; fn f() {} }` it never did.

## The leak: does it matter?
<!-- bite: ae972457-7caf-4873-94e6-97621dcfd3ab -->

So is Rust unsafe? No. Leaking wastes memory, but nothing reads or writes the wrong place. For a short script, it doesn't matter: the system takes everything back at the end. For a server that runs for months, it would. That is why languages have a [[compilers/11-garbage-collection|garbage collector]], which can find a circle nobody points to.

## Your project so far
<!-- bite: 7c9a0bc8-83a6-48f7-8549-28132e5bbe72 -->

```text
suya/
├── Cargo.toml      ← the project's name and settings
├── fizzbuzz.suya   ← choices and loops
├── orders.suya     ← functions that remember
├── price.suya      ← your first Suya program
└── src/
    ├── ast.rs      ← the pieces of the tree
    ├── env.rs      ← scopes: where names and values live
    ├── error.rs    ← a mistake, with its line
    ├── interp.rs   ← walks the tree, calls functions
    ├── lexer.rs    ← cuts text into tokens
    ├── main.rs     ← runs a .suya file with a big stack
    ├── parser.rs   ← builds the tree
    ├── tests.rs    ← checks whole programs
    ├── token.rs    ← what a token is
    └── value.rs    ← what a Suya value can be
```

`cargo build --release` makes one fast file, `target/release/suya`, that you can give to somebody.

## Go and Rust, side by side
<!-- bite: c549f77f-44dd-493b-9428-8f927741ece7 -->

| | Go version | Rust version |
|---|---|---|
| A piece of the tree | any type, told apart by a type switch | an enum |
| Forgetting a case | found when the program runs | the compiler refuses |
| A mistake in a Suya program | `panic`, caught in one place | `Result` and `?` |
| Sharing a scope | a plain pointer | `Rc` and `RefCell` |
| Circles in memory | the garbage collector cleans them | they leak |
| Very deep calls | the stack grows | you choose the size |

Go was quicker to write. Rust made us think about things Go was handling for us. This is the same trade companies make, and now you've felt it with your own hands.

## Common pitfalls and traps
<!-- bite: 7a359967-7ac9-49ab-8003-1f27d61a7ce4 -->

1. **Testing deep recursion only with `--release`.** With a 2 MB stack, our runaway test crashed in a debug build and passed in a release build.
2. **Setting the limit without measuring.** 1,000 was only a number until we checked that 1,000 calls fit.
3. **Thinking Rust can't leak.** It prevents wrong memory use, not waste.

## Check your understanding
<!-- bite: cf6a63a0-acce-405d-b4c4-0d49fc8837fc -->

Try each one before you open the answer.

1. <!-- q: gap id="dc85975c" answers="cycle|circle|loop;zero|0" -->
   A scope and a function that point to each other form a reference ___. Their counts never reach ___, so `Rc` never frees them.

   <details><summary>Answer</summary>

   A reference cycle, and zero.

   </details>

2. <!-- q: open id="c24d7fdc" -->
   Why did 1,000 nested Suya calls crash the Rust version at first, but not the Go version?

   <details><summary>Answer</summary>

   Model answer: each Suya call uses several calls in the host language, and those take stack space. A Rust thread's stack has a fixed size, so it ran out before the limit was reached. Go makes its stack bigger when needed.

   </details>

3. <!-- q: open id="668825a5" -->
   A friend says, "Rust has no memory leaks." What would you tell them?

   <details><summary>Answer</summary>

   Model answer: Rust stops you from using memory wrongly, such as reading it after it is freed. It doesn't promise that all memory is freed. Two `Rc` values that point to each other are never freed, and that is allowed in safe Rust.

   </details>

## Practice — independent task
<!-- bite: 8d6cbf98-f3eb-47b2-8000-7d906d38faa6 -->

Find the real limit on your own computer.

1. Change `STACK` to 8 MB and run the tests. Then try 6, 5 and 4.
2. Write down the smallest size that passes in a debug build, then in a release build (`cargo test --release`).
3. Put `STACK` back to 64 MB.

Then write a longer Suya program that you would really use, such as one that splits a bill between friends.

**Done when** you have both numbers, can say why they differ, and your own program runs.

## Before moving on
<!-- bite: fc793d13-27cd-4f92-935d-042cd2184dcc -->

You're ready when you can draw the circle between a scope and its function, and say who would clean it up in Go.

**Next:** [[build-your-own-shit/18-your-own-compiler|Your Own Compiler]]. Suya still walks its tree each time. A compiler turns the tree into real machine code, once.

## Related
<!-- bite: 45cf24e8-9c03-43f8-8ea0-bdc4f29503df -->

- [[software-engineering/05-why-companies-change-languages|Why Companies Change Languages]]: the Go and Rust trade in real companies.
- [[compilers/11-garbage-collection|Garbage Collection]]: how circles get cleaned.

## About this lesson
<!-- bite: 845bf6d8-04e4-48a4-badb-2da892db13ae -->

**Level:** Advanced. Part 5 of 5 on writing a language in Rust. **Checked:** all the code ran on Rust 1.96, and the output is what it printed. The stack sizes were measured on Linux with a debug build, so yours may differ.
