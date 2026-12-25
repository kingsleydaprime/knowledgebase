# A Dynamically Typed Programming Language in Rust

## What this subject is

**You write the Suya language in Rust, and let the compiler tell you what you forgot.**

The stages are the same as in any language: cut the code into words, build a tree, walk the tree. What changes is how Rust makes you think. A tree needs boxes, a shared scope needs an owner, and memory doesn't look after itself.

## By the end you'll be able to

- describe tokens, trees and values with enums;
- explain why a tree needs `Box` and a shared scope needs `Rc` and `RefCell`;
- add a feature by following the compiler's errors;
- find and fix a stack overflow, and explain a memory leak.

## Before you start

Rust up to smart pointers, from [[languages/03-rust/index|the Rust subject]]. You don't need the Go version first.

## Lessons

Read them in order. Each one adds files to the same project.

1. [[practicals/dynamically-typed-programming-language-in-rust/01-words-that-carry-their-values/index|01 — Words That Carry Their Values]]: tokens as enums, and reading text without copying it
2. [[practicals/dynamically-typed-programming-language-in-rust/02-a-tree-in-boxes/index|02 — A Tree in Boxes]]: a tree of enums, and why it needs boxes
3. [[practicals/dynamically-typed-programming-language-in-rust/03-sharing-a-scope/index|03 — Sharing a Scope]]: running programs, with `Rc` and `RefCell` around the names
4. [[practicals/dynamically-typed-programming-language-in-rust/04-following-the-compiler/index|04 — Following the Compiler]]: functions and closures, one compiler error at a time
5. [[practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/index|05 — A Full Stack and a Leak]]: a stack that runs out, a memory leak, and Go and Rust side by side

## Related

- [[languages/17-webassembly/08-suya-in-a-page/index|Capstone: Suya in a Web Page]]: this language, running in a browser.
- [[build-your-own-shit/04-your-own-language|Programming Language guide]]: what any language must cover, and where to go after closures.
- [[practicals/index|Practicals]]: this language built in other languages.
- [[build-your-own-shit/18-your-own-compiler|Compiler guide]]: turning a language into machine code.

## About this subject

- **Level:** intermediate, with an advanced last lesson.
- **Checked:** every program ran on Rust 1.96, and its output is printed as it came.
- **Not covered:** lists, modules, bytecode and types.
