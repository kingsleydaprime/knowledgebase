# A Statically Typed Programming Language in Rust

## What this subject is

**You give the Suya language types, and a checker that refuses a wrong program before its first line runs.**

You start from the finished dynamic Suya. It finds a mistake such as `"rice" * 2` only when it gets to that line. You add one new part between the parser and the evaluator, and from then on the mistake is found before anything runs.

## By the end you'll be able to

- write a type checker that walks a tree and works out types instead of values;
- check names, functions, closures, and a `return` on every path;
- say which mistakes types can't find;
- show correct programs that a checker refuses, and explain why it must.

## Before you start

Finish [[practicals/dynamically-typed-programming-language-in-rust/index|A Dynamically Typed Programming Language in Rust]] first, because this subject continues its code. If you've built Suya in another language, you can also download those finished files and start from there.

## Lessons

Read them in order. Each one adds to the same project.

1. [[practicals/statically-typed-programming-language-in-rust/01-a-mistake-nobody-ran/index|01 — A Mistake Nobody Ran]]: a line that never runs, and a checker that finds its mistake
2. [[practicals/statically-typed-programming-language-in-rust/02-names-that-keep-their-type/index|02 — Names That Keep Their Type]]: `let price: number`, and types that nobody had to write
3. [[practicals/statically-typed-programming-language-in-rust/03-a-promise-on-every-path/index|03 — A Promise on Every Path]]: functions, calls, and a `return` that can't be forgotten
4. [[practicals/statically-typed-programming-language-in-rust/04-a-function-is-a-type-too/index|04 — A Function Is a Type Too]]: functions handed around, and a program that fools the checker
5. [[practicals/statically-typed-programming-language-in-rust/05-what-is-left-and-the-price/index|05 — What's Left, and the Price]]: a lighter evaluator, its speed measured, and correct programs we refuse

## Related

- [[compilers/05-type-systems-and-checking|Type Systems and Checking]]: the theory behind it.
- [[build-your-own-shit/04-your-own-language|Programming Language guide]]: what any language must cover.
- [[practicals/index|Practicals]]: Suya in other languages.

## About this subject

- **Level:** intermediate.
- **Checked:** every program ran on Rust 1.96, and its output is printed as it came. About 8,500 random programs that the checker accepted printed the same on the dynamic version.
- **Not covered:** generics, a type for a value that may be missing, lists, and machine code.
