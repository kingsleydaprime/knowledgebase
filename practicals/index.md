---
subject_group: true
---

# Practicals

## What this section is

**Each subject here builds one real thing in one programming language (the CPU build uses four media), from an empty folder to a working program.**

You type every file, and every file is explained. By the end you have something that runs, such as your own programming language, and you know what each line in it does.

The same thing can be built in several languages. That's on purpose. Building it again in another language shows you what that language does for you, and what it leaves to you.

## Practicals and guides

- **A guide**, in [[build-your-own-shit/index|Build Your Own]], says what your version must do: an HTTP server must read a request, send a response, and so on. It works for any language, and you write the code.
- **A practical**, here, does it with you, step by step, in one language.

Use either one first, or both side by side.

## The practicals

**A dynamically typed programming language** (guide: [[build-your-own-shit/04-your-own-language|Programming Language]])

You build a small language called Suya, with variables, choices, loops and functions that remember things. It is **dynamically typed**: a mistake such as `"rice" * 2` is found while the program runs. A **statically typed** language finds it before the program starts.

- [[practicals/dynamically-typed-programming-language-in-go/index|A Dynamically Typed Programming Language in Go]]: 4 lessons. The quickest way in, because Go looks after memory for you.
- [[practicals/dynamically-typed-programming-language-in-rust/index|A Dynamically Typed Programming Language in Rust]]: 5 lessons. The same language, where the compiler checks your work and memory is your business.
- [[practicals/dynamically-typed-programming-language-in-c/index|A Dynamically Typed Programming Language in C]]: 6 lessons. The same language, where nobody looks after memory, so you write the garbage collector yourself.
- [[practicals/dynamically-typed-programming-language-in-cpp/index|A Dynamically Typed Programming Language in C++]]: 5 lessons. The same language, where things are freed at the closing brace, until a function needs one of them later.
- [[practicals/dynamically-typed-programming-language-in-python/index|A Dynamically Typed Programming Language in Python]]: 5 lessons. The same language with the least code, where Python frees everything for you and takes its price in speed.

**A statically typed programming language** (theory: [[compilers/05-type-systems-and-checking|Type Systems and Checking]])

You give Suya types, such as `let price: number = 1500;`, and a checker that refuses a wrong program before its first line runs. It starts from a finished dynamically typed Suya.

- [[practicals/statically-typed-programming-language-in-rust/index|A Statically Typed Programming Language in Rust]]: 5 lessons. Do the dynamically typed one in Rust first, because this one continues its code.

**Your own CPU** (guide: [[build-your-own-shit/17-your-own-cpu|Your Own CPU]])

You design a 16-bit processor called PRIME-1 and build the same chip in four media: as a Python emulator, as a clickable logic circuit, in Verilog, and on a breadboard.

- [[practicals/your-own-cpu/index|Your Own CPU]]: 4 lessons. The emulator first, because it becomes the reference the other three are tested against.

**Your own shell** (guide: [[build-your-own-shit/07-your-own-shell|Shell]])

You build danfo, a small shell that runs programs, sends their output to files, joins them with pipes, and stops and carries on with Ctrl-Z and `fg`.

- [[practicals/your-own-shell-in-c/index|Your Own Shell in C]]: 8 lessons. C, because the calls that start a program on Linux were made for it.

## Related

- [[languages/index|Languages]]: learn the language first, then build with it here.
- [[compilers/index|Compilers]]: the theory behind the language builds.

---

## About this section

- **How it grows:** a build gets its folder when its lessons are written, so everything listed here is ready.
- **Pictures** in `practicals/images/` are shared by every version of the same build.
