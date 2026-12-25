# A Dynamically Typed Programming Language in C

## What this subject is

**You write the Suya language in C, and then the garbage collector that C doesn't have.**

The stages are the same as in any language: cut the code into words, build a tree, walk the tree. What changes is that nobody looks after memory for you. You decide where each thing lives, you find out why "when can I free this?" is a hard question, and you build the answer.

## By the end you'll be able to

- describe tokens, trees and values with slices and tagged unions;
- choose between an arena, `free` and a garbage collector;
- write a mark and sweep collector, and explain what a root is;
- find a memory bug that the normal tests miss.

## Before you start

C up to undefined behaviour, from [[languages/04-c/index|the C subject]]. You don't need the Go or Rust version first. You need GCC and Make.

## Lessons

Read them in order. Each one adds files to the same project.

1. [[practicals/dynamically-typed-programming-language-in-c/01-words-that-point/index|01 — Words That Point]]: tokens as slices, without asking for any memory
2. [[practicals/dynamically-typed-programming-language-in-c/02-one-struct-many-shapes/index|02 — One Struct, Many Shapes]]: a tree of tagged unions, freed in one go
3. [[practicals/dynamically-typed-programming-language-in-c/03-asking-for-memory/index|03 — Asking for Memory]]: values, scopes and running programs
4. [[practicals/dynamically-typed-programming-language-in-c/04-when-can-you-free-it/index|04 — When Can You Free It?]]: functions and closures, and a `free` that goes wrong
5. [[practicals/dynamically-typed-programming-language-in-c/05-finding-what-is-still-used/index|05 — Finding What Is Still Used]]: a mark and sweep garbage collector
6. [[practicals/dynamically-typed-programming-language-in-c/06-the-bug-the-tests-missed/index|06 — The Bug the Tests Missed]]: a stress test, a forgotten root, and Go, Rust and C side by side

## Related

- [[build-your-own-shit/04-your-own-language|Programming Language guide]]: what any language must cover, and where to go after closures.
- [[practicals/index|Practicals]]: this language built in other languages.
- [[compilers/11-garbage-collection|Garbage Collection]]: the theory behind lessons 5 and 6.

## About this subject

- **Level:** intermediate for three lessons, then advanced.
- **Checked:** every program ran with GCC 16.2 on Linux, and its output is printed as it came.
- **Not covered:** lists, modules, bytecode and types.
