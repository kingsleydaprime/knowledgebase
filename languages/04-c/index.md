# C

## What C is

**C is one of the oldest programming languages still in use, and it sits underneath almost everything: operating systems, databases and other languages.** It works close to the machine, so learning it shows you how a computer really handles memory.

A language from 1972 that is still underneath everything you use. Small enough to hold entirely in your head, close enough to the machine that reading it teaches you what the machine does, and unsafe enough that it has generated most of the security industry.

> **C beside [[languages/03-rust/index|Rust]]:** C gives you no safety at all. No bounds checks, no ownership, no lifetimes, no null protection, no destructors, no strings, no collections. There is you, and there is what the machine does. That's why **~70% of serious vulnerabilities in large C/C++ codebases are memory-safety bugs** — not because C programmers are careless, but because the language provides no mechanism to be careful *with*.
>
> Learn C to understand the machine and to read the world's infrastructure. Reach for it on new projects only when you genuinely need it.

## By the end you'll be able to

- explain how a C programme is compiled, preprocessed and linked, one translation unit at a time;
- use pointers, arrays, strings and structs, and manage memory with `malloc` and `free` without leaks;
- spot undefined behaviour and explain why the optimiser can delete your checks;
- split a project into modules and build it with Make or CMake;
- debug with gdb and compiler warnings;
- build `logwatch-c`, a log pipeline with its own hash table, report, tests and benchmark.

## Lessons

**The model**

0. [[languages/04-c/00-introduction|00 — Introduction to C]] — what C is, what it is for, and the route through this subject
1. [[languages/04-c/01-installing-and-setting-up-c|01 — Installing and Setting Up C]] — install a compiler on any system, record your version, set up VS Code with the C/C++ extension, build the `menu/` greeting with warnings on, and see a bug only the warnings catch
2. [[languages/04-c/02-the-compilation-model|02 — The Compilation Model]] — the four-stage pipeline stopped and inspected, compiler vs linker errors, static vs dynamic linking
3. [[languages/04-c/03-headers-and-the-translation-unit|03 — Headers and the Translation Unit]] — **the lesson that makes C make sense.** Why `.h`/`.c` exists at all, declaration vs definition, include guards, `static`, and opaque types
4. [[languages/04-c/04-the-preprocessor|04 — The Preprocessor]] — text substitution that knows no C, the four macro traps, and conditional compilation

**The type system, such as it is**

5. [[languages/04-c/05-types-and-integers|05 — Types and Integers]] — sizes that aren't fixed, integer promotion, and the signed/unsigned comparison that has caused real CVEs
6. [[languages/04-c/06-pointers|06 — Pointers]] — addresses, arithmetic, `void *`, function pointers, and every way they go wrong
7. [[languages/04-c/07-arrays-strings-and-decay|07 — Arrays, Strings and Decay]] — the decay rule, why a function can't know an array's size, and strings as a convention rather than a type

**Managing memory yourself**

8. [[languages/04-c/08-memory-management|08 — Memory Management]] — stack/heap/static, `malloc`/`free`, the full catalogue of failures, ownership discipline, and `goto cleanup`
9. [[languages/04-c/09-structs-unions-and-layout|09 — Structs, Unions and Layout]] — padding and alignment, flexible array members, tagged unions built by hand, bitfields

**Using it**

10. [[languages/04-c/10-the-standard-library|10 — The Standard Library]] — how little there is, and which parts are traps
11. [[languages/04-c/11-undefined-behaviour|11 — Undefined Behaviour]] — not "unpredictable output" but a licence for the compiler to assume your code can't do what it does. **Read this one properly**
12. [[languages/04-c/12-modular-c-and-project-structure|12 — Modular C and Project Structure]] — the conventions that substitute for language features

**Tooling**

13. [[languages/04-c/13-build-systems|13 — Build Systems]] — `make` from first principles, CMake, and the real state of C dependency management
14. [[languages/04-c/14-debugging-and-tooling|14 — Debugging and Tooling]] — sanitizers, Valgrind, `gdb`, perf, fuzzing. **In a language with no safety net, the tooling is the safety net**

**Capstone — `logwatch-c`, assembled independently beside `menu/`**

15. [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|15 — Capstone 1: The logwatch-c Pipeline]] — counting allocator, the one accepted log-line shape, an owned-copy parser, and sequential stub-file fetch (concurrency deferred to the named pthreads gap)
16. [[languages/04-c/16-capstone-2-the-hash-table|16 — Capstone 2: The Hash Table]] — hash table implemented from scratch: stated collision policy, doubling at load 3/4, growth and collisions measured on stated workloads
17. [[languages/04-c/17-capstone-3-the-report-tests-and-benchmark|17 — Capstone 3: The Report, Tests and Benchmark]] — atomic temp-plus-rename report, assert test programme, Make and CMake both actually used, one measured optimisation pass with its workload attached

**Interview bank:** [[languages/04-c/interview/index|C Interview Bank]] — 32 questions in three rounds (the language and pointers; memory layout and undefined behaviour; stdlib, build and debugging).

## The two lessons that matter most

If you read nothing else:

- **[[languages/04-c/03-headers-and-the-translation-unit|03 — Headers and the Translation Unit]]**, because the compiler sees one `.c` file and nothing else, and every convention in C follows from that. It also makes C++, FFI boundaries, and half of every build error comprehensible.
- **[[languages/04-c/11-undefined-behaviour|11 — Undefined Behaviour]]**, because the common mental model is wrong. UB isn't a runtime accident; it's a property of the program that lets the optimiser delete your null checks. It explains "worked at `-O0`, broke at `-O2`" permanently.

## Where the frameworks are

`languages/` teaches the language; `backend/frameworks/` teaches the frameworks:

### → **[[backend/frameworks/c-sockets/index|backend/frameworks/c-sockets/]]** — libmicrohttpd, Kore, Ulfius, civetweb

Including when a C web server is a real answer and when it's a bad idea.

## C, Rust and Go side by side

The comparison is the fastest way to see what each is for:

| | C | [[languages/02-go/index\|Go]] | [[languages/03-rust/index\|Rust]] |
|---|---|---|---|
| Memory | manual `malloc`/`free` | GC | compile-time ownership |
| Safety | none | memory-safe, races possible | memory-safe, races impossible |
| Learning curve | small language, endless pitfalls | days | weeks to months |
| Compile speed | very fast | very fast | slow |
| Runtime | none | GC + scheduler | none |
| Dependencies | no package manager | modules | cargo |
| Best for | kernels, embedded, ABI boundaries | services, infra tooling | systems where safety must be proven |

C's remaining unassailable niches: **the ABI everything speaks**, targets with no other toolchain, and the tens of millions of existing lines.

## About this subject

- **Level:** beginner to advanced.
- **Sources:** cross-referenced against [roadmap.sh C++](https://roadmap.sh/cpp) and the C standard. No real C project sits behind these lessons yet; the first one belongs in [[project-ideas|Project Ideas]]. C is where building matters most, because its failures are silent.
- **Checked:** every complete programme was compiled and run under gcc 16.2.1 with `-std=c17 -Wall -Wextra`; the Make, CMake and gdb builds were run, and incremental rebuilds were checked command by command. Sanitizers and Valgrind were not available, so those examples are marked as fragments, with the real linker failure quoted. The capstone was built and then extracted back from the lesson text to check it matches.
- **Not covered yet:** concurrency (pthreads, C11 `<threads.h>`, atomics and the memory model; partly in [[os/fundamentals|OS Fundamentals]]); signals and async-signal-safety; embedded C (freestanding builds, linker scripts, `volatile` registers; next to [[hardware/index|hardware/]]); C23 in depth.

## Related
- [[practicals/dynamically-typed-programming-language-in-c/index|A Dynamically Typed Programming Language in C]] — use C to build a small programming language and its garbage collector, in six lessons
- [[languages/03-rust/index|Rust]] — the language built to replace this one
- [[languages/index|Languages]] — the language/framework split rule
- [[os/index|Operating Systems]] — written in C, all of them
- [[cybersecurity/06-attacks-and-threats/04-password-malware-and-exploits|Exploits]] — where C's failure modes lead
- [[languages/05-cpp/index|C++]] — C with classes, templates and RAII
