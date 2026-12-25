---
subject_group: true
---

# Languages

## What this section is

**Each course here teaches one programming language properly: how it works, what makes it different, and how to use it well.**

All programming languages share the same basic ideas (variables, loops, functions), which [[programming-fundamentals/index|Programming Fundamentals]] teaches. But each language makes its own choices: how it handles memory, how it deals with errors, how it runs several things at once. Those choices are why a bug that's impossible in one language is common in another, and why some languages suit phones, some suit servers and some suit games.

These courses teach the language itself and its core tools. Web frameworks built on a language, such as Spring Boot for Java or FastAPI for Python, are taught in [[backend/frameworks/index|Backend: frameworks]], where they can be compared side by side.

## Which language should I learn?

- **Python:** the easiest start. Used for automation, data and AI, and backends.
- **Java or C#:** large company backends. C# is also the language of the Unity game engine.
- **Go:** simple, fast servers and cloud tools.
- **C:** to understand how computers really work underneath.
- **C++:** games, high-performance software, and anything where speed matters most.
- **Rust:** fast and safe systems software, without C's memory bugs.
- **Swift:** iPhone and Mac apps.
- **Kotlin:** Android apps.
- **Dart:** apps for phones and the web with Flutter.
- **JavaScript:** the language of the web and of Node backends. Learn this before TypeScript.
- **TypeScript:** JavaScript with types checked before it runs — the default for serious web apps. Learn JavaScript first.
- **Solidity:** smart contracts on Ethereum and other EVM blockchains. Learn the web3 basics first.
- **WebAssembly:** to run C or Rust in a web page. You rarely write it by hand. Learn some JavaScript first.

To see why companies move programs between these languages, read [[software-engineering/05-why-companies-change-languages|Why Companies Change Languages]].

If you're unsure, start with Python, and learn a second language once you're comfortable. The second one is much faster to learn than the first.

## The courses

Every course goes from beginner to advanced.

1. [[languages/01-java/index|Java]]: the language, then how the Java Virtual Machine runs it, tools, working with databases, and real systems built from two internship projects.
2. [[languages/02-go/index|Go]]: 17 lessons. Go's simple type system, handling errors as ordinary values, and running many tasks at once with goroutines and channels.
3. [[languages/03-rust/index|Rust]]: 22 lessons. Ownership (Rust's rules for who owns each piece of memory, the hard part), handling errors, traits, and safe concurrency.
4. [[languages/04-c/index|C]]: 18 lessons. How C code is compiled, pointers, managing memory by hand, and the mistakes C doesn't protect you from.
5. [[languages/05-cpp/index|C++]]: 17 lessons. Automatic clean-up of resources (RAII, the central idea), smart pointers, templates, the standard library, and which parts of modern C++ to actually use.
6. [[languages/06-python/index|Python]]: 23 lessons. How Python really stores values (the source of most Python surprises), its built-in collections and their costs, generators, decorators, type hints, and why Python is slow at some things.
7. [[languages/07-csharp/index|C#]]: 17 lessons. The .NET platform, LINQ for querying data, async code, and memory. Written because C# is Unity's language.
8. [[languages/08-swift/index|Swift]]: 16 lessons. Optionals (values that might be missing), memory management, protocols, and safe concurrency. The language for iOS.
9. [[languages/09-kotlin/index|Kotlin]]: 9 lessons. What carries over from Java, safety from missing values, and coroutines. Short, because the Java course covers the shared platform.
10. [[languages/10-dart/index|Dart]]: 10 lessons. How hot reload works, safety from missing values, and how Dart runs several things at once. Written for Flutter.
11. [[languages/11-matlab/index|MATLAB]]: 11 lessons. The environment, m-files, programming, plotting, toolboxes and symbolic maths, from the SSG 340 outline.
12. [[languages/12-r/index|R]]: 10 lessons, some still to come. The R lab for engineering statistics: basics, sampling, probability by simulation and modelling real data, from the GEG 222 outline.
13. [[languages/13-javascript/index|JavaScript]]: 27 lessons. Values, coercion, closures, prototypes and classes — and the event loop, promises and the runtime underneath, with the caveats taught as first-class content and every example run on Node. The language of the web and of half the backends in this vault.
14. [[languages/14-typescript/index|TypeScript]]: 21 lessons. A typed layer over JavaScript that vanishes at compile time — structural typing, narrowing, generics, conditional types — with every claim compiled and checked before it was printed. Assumes the JavaScript course.
15. [[languages/15-solidity/index|Solidity]]: 14 lessons. Installing Foundry, then the language for the EVM: types and checked arithmetic, storage versus memory, visibility and modifiers, events, inheritance, tokens and proxies written in Solidity, gas, and fuzz and invariant testing, with a three-part MamaTill capstone. Builds on [[web3/index|web3]], whose core lessons teach the ideas without code.
16. [[languages/17-webassembly/index|WebAssembly]]: 8 lessons, 5 still to come. The instructions that let C and Rust run in a web page: typed by hand first, then the text format and memory, with every page shown in a real screenshot.

## Practice

- [[languages/projects|Projects]]: hands-on tasks, from easy (🟢) to hard (🔴), each with a clear "done when".

## Related

- [[programming-fundamentals/index|Programming Fundamentals]]: the ideas every language shares. Start there if you're new.
- [[backend/frameworks/index|Backend: frameworks]]: the web frameworks built on these languages.
- [[dsa/index|Data Structures and Algorithms]]: the computer science underneath all of them.

---

## About this section

- **Why frameworks live elsewhere:** in August 2026 Java's Spring Boot material moved from here into [[backend/frameworks/spring-boot/index|Backend: Java]], so frameworks in different languages sit side by side. Spring's `@RestController` and Nest's `@Controller` are the same idea in different spelling, which is obvious when they share a folder.
- **Where it came from:** the Java course was checked against the [roadmap.sh Java roadmap](https://roadmap.sh/java), and its applied section comes from two real internship projects (record ID generator and direct debit sandbox). The others were written from reference sources.
- **Not covered yet:** others such as Zig and Elixir.
