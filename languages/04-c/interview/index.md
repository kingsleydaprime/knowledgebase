---
id: 14a7ed95-98ea-49d8-bedb-2453fba13e37
kind: reference
---

# C — Interview Prep

Question bank from the [[languages/04-c/index|C course]], built for the way C is actually screened: can you read what the compiler and linker saw, predict the layout and the undefined behaviour, and diagnose a failure by stage?

Format: the question, what a **strong answer covers**, and the **detail worth adding** that separates memorised from understood.

## Files
1. [[languages/04-c/interview/01-the-language-and-pointers|01 — The Language and Pointers]] — the compilation pipeline from `nm` evidence, headers and link errors read live, the signed/`sizeof` guard (lesson 04's corrected shape), decay exceptions, `const` placement, pointer arithmetic units, dangling/use-after-free/double-free shapes, struct versus parallel arrays, measured sizes, promotion, string literal mutability, and the three meanings of `static`
2. [[languages/04-c/interview/02-memory-layout-and-ub|02 — Memory Layout and Undefined Behaviour]] — `malloc` contracts and failure handling, the checked `realloc` grow, measured padding and offsets, strict aliasing with modelled-versus-measured labelling, sequencing, signed overflow pre-checks, `sizeof` versus `strlen`, flexible array members, lifetimes, and tagged unions
3. [[languages/04-c/interview/03-stdlib-build-and-debugging|03 — Stdlib, Build and Debugging]] — `qsort` comparator contracts, `strtok_r` and its POSIX status, stdio buffering and encodings, Make header-touch rebuild sets, CMake targets out-of-source, reading the first diagnostic (clang absent, labelled), a real `gdb` batch session, the `NDEBUG` assert trap, counting-harness leak evidence, and warnings that ran

## The three answers that matter most

If you prepare nothing else:

1. **"Walk me through what happens to a C file before it runs."** (01, Walk me through what happens) — the pipeline is the whole subject in one question, and its follow-up ("which stage's information is missing?") is where memorised stages come apart.
2. **"The `len < sizeof(buffer)` guard — who is right?"** (01, The signed/`sizeof` guard) — the fastest way to learn whether a candidate has run the conversion or only heard the folklore, because this subject's own run proved the folklore backwards.
3. **"The empty pop segfaults — your first five minutes with `gdb`?"** (03, The empty pop batch session) — tests whether diagnosis is a method (name the stage, one batch session, two prints) or a hope, and the `SIZE_MAX` wrap is the fact that proves it.

## Where the rest lives

| Round | Bank |
|---|---|
| C++ (the language C becomes) | [[languages/05-cpp/index\|C++ course]] |
| Operating systems (C's home ground) | [[os/index\|Operating Systems]] |
| Databases (C internals underneath) | [[databases/index\|Databases]] |
| Algorithms | [[dsa/interview/index\|DSA interview prep]] |
| Every interview bank | [[INTERVIEW\|Interview Prep]] |

## About this bank

- **Checked:** every code block was compiled and run under gcc 16.2.1 with `-std=c17 -Wall -Wextra`. Deliberate failures quote the real diagnostic, trimmed; crashes ran under `timeout` with their exit codes stated. Sanitizer builds would not link and Valgrind was not available, so no output from either appears.

## Related
- [[languages/04-c/index|C course map]]
- [[languages/04-c/14-capstone-1-the-logwatch-c-pipeline|14 — Capstone 14 — Logwatch-c pipeline]] — the build these questions rehearse
- [[languages/01-java/interview/index|Java interview prep]] — the contrast: a hosted runtime versus inspecting the machine yourself
