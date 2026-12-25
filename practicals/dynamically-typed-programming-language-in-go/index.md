# A Dynamically Typed Programming Language in Go

## What this subject is

**You write a small programming language called Suya, and the program that runs it is written in Go.**

A language is a program that reads text and does what the text says. You'll build that program in three stages: cut the code into words, build a tree that shows what belongs together, then walk the tree and do the work.

## By the end you'll be able to

- explain what it means for a language to be "built with Go";
- write a lexer, a parser and an evaluator;
- add variables, choices, loops, functions and closures to a language;
- run your own `.suya` programs, with mistakes reported on the right line.

## Before you start

Go up to errors, from [[languages/02-go/index|the Go subject]]. You need nothing about how languages are made.

## Lessons

Read them in order. Each one adds files to the same project.

1. [[practicals/dynamically-typed-programming-language-in-go/01-cutting-code-into-words/index|01 — Cutting Code into Words]]: what a language really is, and cutting code into tokens
2. [[practicals/dynamically-typed-programming-language-in-go/02-building-the-tree/index|02 — Building the Tree]]: a parser that knows `*` goes before `+`
3. [[practicals/dynamically-typed-programming-language-in-go/03-running-programs/index|03 — Running Programs]]: variables, scopes, choices and loops, and your first real Suya program
4. [[practicals/dynamically-typed-programming-language-in-go/04-functions-that-remember/index|04 — Functions That Remember]]: functions, recursion and closures

## Related

- [[build-your-own-shit/04-your-own-language|Programming Language guide]]: what any language must cover, and where to go after closures.
- [[practicals/index|Practicals]]: this language built in other languages.
- [[build-your-own-shit/18-your-own-compiler|Compiler guide]]: turning a language into machine code.

## About this subject

- **Level:** intermediate.
- **Checked:** every program ran on Go 1.26, and its output is printed as it came.
- **Not covered:** lists, modules, bytecode and types.
