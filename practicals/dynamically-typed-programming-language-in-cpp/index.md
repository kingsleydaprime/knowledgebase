# A Dynamically Typed Programming Language in C++

## What this subject is

**You write the Suya language in C++, and let the closing brace clean up after you, until one small function shows you where that stops working.**

The stages are the same as in any language: cut the code into words, build a tree, walk the tree. What changes is who frees the memory. In C++ you decide who **owns** each thing, and when the owner goes, the thing goes too.

## By the end you'll be able to

- describe tokens, trees and values with `std::variant` and `std::visit`;
- choose between a view, a plain pointer, `unique_ptr` and `shared_ptr`;
- find a dead variable and a leak with AddressSanitizer;
- explain why counting owners can't free a circle.

## Before you start

C++ up to exceptions, from [[languages/05-cpp/index|the C++ subject]]. You don't need the Go, Rust or C version first. You need GCC 13 or newer, and Make.

## Lessons

Read them in order. Each one adds files to the same project.

1. [[practicals/dynamically-typed-programming-language-in-cpp/01-a-view-of-the-text/index|01 — A View of the Text]]: tokens as variants, and text that is lent but never copied
2. [[practicals/dynamically-typed-programming-language-in-cpp/02-a-tree-that-frees-itself/index|02 — A Tree That Frees Itself]]: one owner for every branch
3. [[practicals/dynamically-typed-programming-language-in-cpp/03-cleaning-up-at-the-brace/index|03 — Cleaning Up at the Brace]]: values, scopes and running programs, with nothing freed by hand
4. [[practicals/dynamically-typed-programming-language-in-cpp/04-when-the-brace-is-too-early/index|04 — When the Brace Is Too Early]]: functions and closures, a pointer to a dead scope, and shared owners
5. [[practicals/dynamically-typed-programming-language-in-cpp/05-the-circle-nobody-frees/index|05 — The Circle Nobody Frees]]: a leak that owners can't stop, and Go, Rust, C and C++ side by side

## Related

- [[build-your-own-shit/04-your-own-language|Programming Language guide]]: what any language must cover, and where to go after closures.
- [[practicals/index|Practicals]]: this language built in other languages.
- [[practicals/dynamically-typed-programming-language-in-c/index|A Dynamically Typed Programming Language in C]]: the same language, with every byte looked after by hand.

## About this subject

- **Level:** intermediate for three lessons, then advanced.
- **Checked:** every program ran with GCC 16.2 on Linux, and its output is printed as it came. Every stage was also run under AddressSanitizer, UndefinedBehaviorSanitizer and Valgrind.
- **Not covered:** lists, modules, bytecode, types, and a collector that runs while the program does.
