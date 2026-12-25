# WebAssembly

## What WebAssembly is

**WebAssembly is a small set of instructions that browsers and other programs can run, so code written in C or Rust can work in a web page.**

You've probably used it without knowing. Figma, the web version of Photoshop and many browser games run on it. You rarely write it by hand. A compiler makes it from another language. But we do write it by hand first, because then nothing about it stays a mystery.

## By the end you'll be able to

- read and write small WebAssembly programs, and follow them on paper;
- pass numbers, texts and lists between JavaScript and a module;
- turn C and Rust into modules, and use them in a page;
- say when WebAssembly helps, and when plain JavaScript is faster.

You'll have made a folder called `bill`: a page that works out what a food order costs, and prints a receipt. At the end, a whole programming language will run in a page of yours.

## Before you start

You need some [[languages/13-javascript/index|JavaScript]]: functions, arrays and `await`. You need to have seen a simple [[frontend/01-foundations/00-your-first-web-page|web page]]. Lesson 4 needs a little [[languages/04-c/index|C]], and lesson 5 a little [[languages/03-rust/index|Rust]]. Lesson 8 uses the finished language from [[practicals/dynamically-typed-programming-language-in-rust/index|A Dynamically Typed Programming Language in Rust]], and you can download it if you didn't build it.

For lesson 1 you only need Node and a browser. Lessons 2, 4, 5 and 7 show how to install the rest.

## Lessons

Read them in order. Each one adds to the same folder.

### By hand

1. [[languages/17-webassembly/01-a-module-typed-by-hand/index|01 — A Module Typed by Hand]]: 41 bytes that add two numbers, in Node and in a page
2. [[languages/17-webassembly/02-the-text-format/index|02 — The Text Format]]: the same bytes in words, with the stack, choices and loops
3. [[languages/17-webassembly/03-memory/index|03 — Memory]]: handing over texts and lists, and two ways to get it wrong

### From other languages

4. [[languages/17-webassembly/04-a-module-from-c/index|04 — A Module from C]]: a compiler places the bytes for you
5. [[languages/17-webassembly/05-a-module-from-rust/index|05 — A Module from Rust]]: a tool writes the code between Rust and JavaScript

### In real use

6. [[languages/17-webassembly/06-in-a-page/index|06 — In a Page, and When It's Slower]]: a real page, and measured times against JavaScript
7. [[languages/17-webassembly/07-outside-the-browser/index|07 — Outside the Browser]]: running a module without a page, and what it may not touch
8. [[languages/17-webassembly/08-suya-in-a-page/index|08 — Capstone: Suya in a Web Page]]: your own programming language, running in a page

## Related

- [[practicals/dynamically-typed-programming-language-in-rust/index|A Dynamically Typed Programming Language in Rust]]: the language that goes into the page in lesson 8.
- [[compilers/index|Compilers]]: how a language becomes instructions.
- [[assembly/index|Assembly]]: instructions for a real chip.

## About this course

- **Level:** beginner to intermediate for lessons 1 to 3, then intermediate.
- **Written so far:** all 8 lessons, on 2026-12-25.
- **Checked:** every program ran with Node 26.15, wabt 1.0.39, clang 22.1.8, Rust 1.96.0, wasm-bindgen 0.2.131 and Wasmtime 52.0.1, and every page in Firefox 162, on Linux. The screenshots are real, and `scripts/screenshots/webassembly.mjs` takes them again.
