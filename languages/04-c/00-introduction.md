---
id: 396df4b5-8e8d-46a0-81f7-efb676973777
---

# Introduction to C

**C is one of the oldest programming languages still in use, and it sits underneath almost everything: operating systems, databases and other languages.**

## Before you start
<!-- bite: a02b613c-ce11-4e3b-b648-e2da71097188 -->

You need the shared programming ideas first: variables, loops and functions. [[programming-fundamentals/index|Programming Fundamentals]] teaches those, and this subject assumes them rather than repeating them.

By the end of this lesson you can:

- say in your own words what C is for;
- name the route through this subject, from how programs are built to debugging;
- say what kinds of programs you will be reading and writing along that route;
- say what to have ready before [[languages/04-c/01-installing-and-setting-up-c|lesson 01]] sets up the tools, and what you will have built by the end.

## What C is
<!-- bite: e147f27c-0e76-448a-a21b-4f360c3a507b -->

C works close to the machine, so learning it shows you how a computer really handles memory.

C is a small language from 1972 that maps almost directly onto how a machine works, and small enough to hold entirely in your head. Nearly everything else stands on it: operating system kernels, the runtimes of other languages, databases, infrastructure software and embedded systems. It is also the shared calling convention other languages speak when they call into one another, which is why reading C keeps mattering even to people who never ship it.

The other half of that picture has to be said plainly. C gives you no safety at all: no bounds checking, no automatic memory management, no protection against missing values, no strings and no collections as parts of the language. Strings are a convention built on arrays, memory is managed by hand, and the consequences of mistakes are mostly silent. [[languages/04-c/01-installing-and-setting-up-c|Lesson 01]] puts the attitude in one line to carry through the subject: learn C to understand the machine and to read the world's infrastructure, and reach for it on new projects only when you genuinely need it.

## Think of it like this
<!-- bite: aa608c2b-3b2c-4328-91e0-71edcf680fba -->

Think of lifting the cover off a machine and working on the workings directly, with your own hands and your own care. C stays close to how the machine stores and moves data, so there is very little between what you write and what the machine does. That closeness is the whole point, and it is also the whole danger: the language trusts you to be careful, all the time, in places other languages check for you.

The analogy stops at the machine's obedience. A machine part does only what the instructions say, but a compiler is allowed to assume your program is correct, and to build on that assumption in ways that surprise you when it is not. That gap has its own lesson later in the route.

## The key ideas, before you start
<!-- bite: b8f2063f-1110-4d73-b892-e73b2aa1b0b4 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **C is compiled to machine code.** Each file is compiled on its own, then linked into one program ([[languages/04-c/02-the-compilation-model|lesson 02]] and [[languages/04-c/03-headers-and-the-translation-unit|lesson 03]]).
2. **A pointer is an address.** It says where a value lives in memory, and most of C's power and danger come from it ([[languages/04-c/06-pointers|lesson 06]]).
3. **You manage memory yourself.** You ask for memory and give it back; forget, and it leaks; give it back twice, and the program breaks ([[languages/04-c/08-memory-management|lesson 08]]).
4. **Arrays and strings are just memory.** A string ends at a zero byte, and nothing checks that you stay inside the array ([[languages/04-c/07-arrays-strings-and-decay|lesson 07]]).
5. **Some mistakes have no defined result.** Undefined behaviour can seem to work today and fail tomorrow, so you learn which mistakes cause it ([[languages/04-c/11-undefined-behaviour|lesson 11]]).

## What you'll learn in this subject
<!-- bite: 7fcc4ba3-8f7e-40bc-b828-d33e9ab72625 -->

The route follows how a program is built, then types and pointers, then memory managed by hand, and finally the tooling that stands in for a safety net:

- **Set up:** [[languages/04-c/01-installing-and-setting-up-c|Installing and Setting Up C]].
- **The model:** [[languages/04-c/02-the-compilation-model|The Compilation Model]]; [[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]]; [[languages/04-c/04-the-preprocessor|The Preprocessor]].
- **Types and arrays:** [[languages/04-c/05-types-and-integers|Types and Integers]]; [[languages/04-c/06-pointers|Pointers]]; [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]].
- **Managing memory yourself:** [[languages/04-c/08-memory-management|Memory Management]]; [[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]].
- **Using it:** [[languages/04-c/10-the-standard-library|The Standard Library]]; [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]]; [[languages/04-c/12-modular-c-and-project-structure|Modular C and Project Structure]].
- **Tooling:** [[languages/04-c/13-build-systems|Build Systems]]; [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]].
- **Capstone, assembled yourself:** [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|Capstone 1]]; [[languages/04-c/16-capstone-2-the-hash-table|Capstone 2]]; [[languages/04-c/17-capstone-3-the-report-tests-and-benchmark|Capstone 3]].
- **Interview bank:** [[languages/04-c/interview/index|C — Interview Prep]], for when you can build and want to explain it under questions.

By the end, the programs in view are the ones underneath everything else: kernels, runtimes, databases, libraries other languages call into, and small systems built close to the hardware.

[[languages/04-c/01-installing-and-setting-up-c|Lesson 01]] to [[languages/04-c/06-pointers|lesson 06]] grow one small program, `menu/`, a step at a time. By the end you will have built `logwatch-c`, a standard-library-only program that reads log lines, counts them by path in a hash table you write yourself, and writes a sorted report, with its own tests and a benchmark.

**Have ready for [[languages/04-c/01-installing-and-setting-up-c|lesson 01]]:** a computer where you can install programs (Windows, macOS or Linux), a terminal you can open, and about half an hour. On Windows, [[languages/04-c/01-installing-and-setting-up-c|lesson 01]] sets up WSL, which needs a restart. [[languages/04-c/01-installing-and-setting-up-c|Lesson 01]] installs the compiler and VS Code; nothing needs installing before it.

## Check your understanding
<!-- bite: 4fb1633c-7de8-4ba1-b7c7-ade1ee1010e4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6305acf9" -->
   Which list is true of C?
   - [x] No bounds checking, no automatic memory management, and strings built by convention
   - [ ] A garbage collector, checked bounds and built-in strings
   - [ ] Exceptions and destructors that clean up for you

   <details><summary>Answer</summary>

   The first list. C leaves those responsibilities to the programmer, which is why its failure modes are silent.

   </details>

2. <!-- q: open id="21bc4f64" -->
   If C is this unforgiving, why learn it at all?

   <details><summary>Answer</summary>

   Model answer: because C sits underneath operating systems, language runtimes, databases and infrastructure software, and is the shared calling convention between languages. Reading C teaches how the machine really handles memory, even when you would not choose C for a new project.

   </details>

3. <!-- q: gap id="e5531152" answers="convention" -->
   In C, a string is a ___ built on an array, not a type of the language.

   <details><summary>Answer</summary>

   A convention.

   </details>

## Before moving on
<!-- bite: 6415c597-de2b-46b0-9909-a789f3e583d3 -->

**Done when** you can say, in your own words and without looking: what C is for, what it deliberately leaves to you, and the route through this subject in its main groups.

**Next:** [[languages/04-c/01-installing-and-setting-up-c|Installing and Setting Up C]]. It installs a C compiler and your editor, and builds the first `menu/` program with every useful warning on.

## Related
<!-- bite: 03f17667-329c-4e4c-9418-1778da566e1d -->

- [[languages/index|Languages]] — every language course, and which language suits which work.
- [[languages/04-c/01-installing-and-setting-up-c|Installing and Setting Up C]] — the next lesson: install a compiler, set up the editor, build `menu/`.

## About this lesson
<!-- bite: db11bdfb-d743-4950-9ad1-09fd4eb6e455 -->

**Level:** Beginner. **Covers:** what C is, what it is for, and the route through this subject. **Sources:** the C subject index and [[languages/04-c/01-installing-and-setting-up-c|lesson 01]].
