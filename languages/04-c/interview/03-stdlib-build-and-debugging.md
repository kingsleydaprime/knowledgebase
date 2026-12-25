---
id: dd88fa29-046b-4ce8-a349-3332ed97ef05
kind: interview-bank
---

# C Interview Questions: Stdlib, Build and Debugging

The tooling round: the small standard library and its traps, the build described twice (Make and CMake), and diagnosing failures by stage with tools that actually run. Code was compiled and run under gcc 16.2.1 with `-std=c17 -Wall -Wextra` on the recording machine; crashes ran under `timeout` with exits stated. Two honesty labels recur: `clang` is absent here (checked once, `clang not found`), so every clang diagnostic is labelled absent rather than quoted; and sanitizer builds fail to link on this machine (missing runtime libraries, the linker error is quoted in the debugging lesson), so no sanitizer report appears anywhere below — leak evidence is the counting harness's.

## The standard library and its traps

### The `qsort` comparator contract
<!-- q: interview id="98ef7838" level="intermediate" hot="2" -->

Write me a comparator for `int` bills and sort them. What does the return value promise, what is the classic broken version, and what does the cast have to do with it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The comparator receives pointers to elements (`void *` in, cast back) and returns negative when the first precedes the second, zero when equal, positive when it follows — `qsort` reads only the sign.
- The safe integer shape compares without arithmetic: `(x > y) - (x < y)` yields $-1/0/1$ and cannot overflow at any `int` values.
- The classic broken version returns `x - y`: for values near the extremes the subtraction itself overflows — signed overflow, undefined behaviour — and the order it produces is whatever the optimiser left behind.
- Elements are `void *` because the library is generic over element size: the caller supplies the size and the comparator that knows the real type, and casting wrongly is the caller's undefined behaviour.
- Stability is not promised: equal elements may end in any order, so a sort whose ties carry meaning needs its tiebreak inside the comparator (the menu bills $3000, 1800, 2500, 3000$ sort to $1800, 2500, 3000, 3000$ below).

```c
static int by_int(const void *a, const void *b) {
    int x = *(const int *)a;
    int y = *(const int *)b;
    return (x > y) - (x < y);
}

int bills[] = {3000, 1800, 2500, 3000};
qsort(bills, 4, sizeof bills[0], by_int);
for (int i = 0; i < 4; i++) {
    printf("%d ", bills[i]);
}
printf("\n");
```

```text
1800 2500 3000 3000
```

**Follow-up:** Your comparator returns `x - y` and the tests pass for a year. What input breaks it, and why did the tests miss it?

**Detail worth adding:** Any pair whose difference leaves `int` range — a negative bill beside a near-`INT_MAX` one. Test data drawn from realistic prices never approaches the extremes, so the overflow sleeps until an adversarial or merely large value arrives; the comparison form is correct for every input at the same cost ([[languages/04-c/10-the-standard-library|The Standard Library]]).

**Revise:** [[languages/04-c/10-the-standard-library|The Standard Library]].

</details>

### `strtok` and the string it keeps in hiding
<!-- q: interview id="33641620" level="intermediate" hot="1" -->

Tokenise `"jollof,rice,beans"` while also tokenising a spice string inside the same loop. What breaks with `strtok`, what does `strtok_r` change, and what is `strtok_r`'s legal status?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `strtok` keeps the scan position in static storage inside the library: a second tokenisation started mid-loop resets that shared cursor, and the outer scan resumes in the wrong string — the interleaving below is impossible with it.
- `strtok_r` takes a caller-owned save pointer per scan, so two interleaved tokenisations proceed independently; the run prints `jollof hot`, then `rice mild`, then `beans`.
- `strtok_r` is POSIX, not ISO C: under strict `-std=c17` it is undeclared until `_POSIX_C_SOURCE` is defined (the run below defines it before the includes), which the compiler reports as an implicit-declaration error if you forget.
- Both write `'\0'` over delimiters in the tokenised buffer — the input is modified, so tokenise a copy, never a literal.
- Thread-safety shape: the `_r` variant's state is the caller's, so concurrent calls on separate buffers need no lock; `strtok`'s hidden state is the hazard, not threads as such.

```c
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <string.h>

char dishes[] = "jollof,rice,beans";
char spice[] = "hot:mild";
char *outer_save = NULL;
char *inner_save = NULL;
char *dish = strtok_r(dishes, ",", &outer_save);
char *heat = strtok_r(spice, ":", &inner_save);
printf("%s %s\n", dish, heat);
dish = strtok_r(NULL, ",", &outer_save);
heat = strtok_r(NULL, ":", &inner_save);
printf("%s %s\n", dish, heat);
dish = strtok_r(NULL, ",", &outer_save);
printf("%s\n", dish);
```

```text
jollof hot
rice mild
beans
```

**Follow-up:** The interviewer says tokenisers are for toys — what do you reach for on untrusted input?

**Detail worth adding:** A parser with stated bounds: length-checked fields, explicit error returns, and no mutation of the input buffer. `strtok` family functions return `NULL` at end of input and skip delimiter runs silently, which hides malformed records a log parser or protocol reader must count ([[languages/04-c/10-the-standard-library|The Standard Library]]).

**Revise:** [[languages/04-c/10-the-standard-library|The Standard Library]].

</details>

### Buffered stdout, a crash, and the line that never arrived
<!-- q: interview id="cd1863e1" level="intermediate" hot="2" -->

A programme prints a total, then aborts on an assert. The total never reaches the terminal, but a diagnostic printed earlier did. Explain, and state the encoding/content honesty rules for stdio.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `stdout` is buffered: when it is not a terminal, output sits in a buffer until flush, normal exit, or the buffer fills; `abort()` ends the process without flushing, so the buffered total is discarded (the run below: the stdout file is empty, exit $134$).
- `stderr` is unbuffered by the standard: the diagnostic line reaches the terminal immediately, which is why traces meant to survive a crash belong there — [[languages/04-c/14-debugging-and-tooling|lesson 14]]'s wrong-total trace survived its assert exactly this way.
- C stdio moves bytes; it does not transcode. Encoding is the caller's contract: write the bytes your format states (UTF-8 if you say UTF-8), and locale-aware wide functions are a separate, opt-in part of the library, not a default that silently corrupts.
- `fflush` before a deliberate crash, or writing the evidence to `stderr`, are the two honest fixes; hoping the flush happens is the third, dishonest one.
- A failed `fprintf` returns a negative value and sets `errno`; checking return values is how a full disk becomes an error instead of a silently truncated report.

```c
printf("this stdout line is buffered\n");
fprintf(stderr, "this stderr line is seen\n");
abort();
```

```text
(stderr file) this stderr line is seen
(stdout file) <empty>
exit:134   (signal 6, under timeout; the buffer was never flushed)
```

**Follow-up:** On the developer's terminal the total *did* appear before the abort. Why did production lose it?

**Detail worth adding:** A terminal makes `stdout` line-buffered, so each newline flushed; a pipe or file makes it fully buffered, so nothing left before `abort()`. The developer and production were running different buffering regimes of the same standard — the code never changed, the destination did ([[languages/04-c/10-the-standard-library|The Standard Library]]).

**Revise:** [[languages/04-c/10-the-standard-library|The Standard Library]].

</details>

## Describing the build twice

### Touch a header: what rebuilds, and who knew?
<!-- q: interview id="6fab0017" level="intermediate" hot="2" -->

In a Make build with `-MMD -MP`, I touch `include/demo/a.h`. Which objects recompile? Then the same question for the menu project in [[languages/04-c/13-build-systems|lesson 13]], and explain where Make's knowledge came from.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Exactly the dependents: objects whose translation units include the header — in the scratch run below, touching `a.h` recompiles `main.o` and `a.o` only, and `b.o` is untouched; touching `b.h` recompiles `main.o` and `b.o`.
- Make did not know that from the Makefile alone: `-MMD` makes the compiler emit a `.d` file per object naming every header it actually opened, `-MP` adds dummy targets so a deleted header cannot break the build, and `-include` pulls those files in.
- [[languages/04-c/13-build-systems|Lesson 13]]'s measured menu sets match the shape: touching `prices.h` rebuilt `main.o` and `prices.o`; touching `stack.h` rebuilt `main.o` and `stack.o` (plus `test_stack.o` under CMake, which tracks the test target too).
- The relink always follows a recompiled object: the binary depends on all objects, so one rebuilt object newer than the binary relinks it even when other objects stand.
- Hand-maintained header lists in the Makefile rot silently — a missed dependency builds stale objects that look exactly like success.

```bash
touch include/demo/a.h && make -n
```

```text
gcc -std=c17 -Wall -Wextra -Iinclude -MMD -MP -c src/main.c -o build/main.o
gcc -std=c17 -Wall -Wextra -Iinclude -MMD -MP -c src/a.c -o build/a.o
gcc build/main.o build/a.o build/b.o -o demo
```

**Follow-up:** `make -n` printed the rebuild set but you touched the header, ran only the dry run, and the next real build rebuilt *more* than expected. Why?

**Detail worth adding:** Timestamps: a dry run changes no output files, so the header stays newer than every object; the next touch (or the same touch, still unresolved) keeps matching the rule. [[languages/04-c/13-build-systems|Lesson 13]]'s protocol is to run the real build after each touch so each measured set is taken from an up-to-date tree ([[languages/04-c/13-build-systems|Build Systems]]).

**Revise:** [[languages/04-c/13-build-systems|Build Systems]].

</details>

### CMake targets and the out-of-source habit
<!-- q: interview id="31760eda" level="intermediate" hot="1" -->

Why describe a C project to CMake as targets instead of file lists, configure into a separate folder, and what two settings did the recording machine force into [[languages/04-c/13-build-systems|lesson 13]]'s file?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Targets carry their own properties: `target_include_directories(lib PUBLIC include)` gives the library and everything linking it the include path, while `PRIVATE` compile options stay with the target that owns them — no folder-wide flag spray.
- Out-of-source (`cmake -S . -B build`) keeps generated files in `build/`, so the source tree stays clean and the same sources can be configured twice without either polluting the other.
- `CMAKE_C_EXTENSIONS OFF` was forced by evidence: without it the recorded compile line read `-std=gnu17` (the GNU dialect); with the standard required and extensions off, it reads `-std=c17`, the dialect this subject compiles with everywhere.
- `CMAKE_EXPORT_COMPILE_COMMANDS ON` writes `compile_commands.json`, whose first line carries `-std=c17` — the file editor tooling (clangd, absent here) reads to learn include paths and defines.
- The capstone in [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|lesson 15]]–[[languages/04-c/17-capstone-3-the-report-tests-and-benchmark|lesson 17]] used exactly this shape: a `logwatch` library target, the `logwatch-c` executable, a bench executable, and `ctest` passing its one test (run below, from that build).

```bash
cmake -S . -B build-cmake
cmake --build build-cmake -j4
ctest --test-dir build-cmake --output-on-failure
```

```text
-- Configuring done
[100%] Built target logwatch-c
1/1 Test #1: logwatch .........................   Passed
100% tests passed, 0 tests failed out of 1
(compile_commands.json first entry carries -std=c17; paths trimmed)
```

**Follow-up:** CMake is a generator, Make is an executor. What does that buy, and what does it cost in debugging?

**Detail worth adding:** One description targets Makefiles, Ninja, or IDE projects across platforms — the portability win. The cost is indirection: the file you debug (`build/Makefile`) is generated, so fixes belong in `CMakeLists.txt` and a re-configure, never in hand-edits to generated output ([[languages/04-c/13-build-systems|Build Systems]]).

**Revise:** [[languages/04-c/13-build-systems|Build Systems]].

</details>

## Reading diagnostics, driving the debugger

### Two diagnostics walk in: the first one is the bug
<!-- q: interview id="5cffaa7f" level="beginner" hot="2" -->

A compile prints forty lines of errors. Where do you start, and what do you make of a teammate's clang warnings pasted into the notes on this machine?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Start at the first diagnostic: cascades are consequences of the first failure, so fix line $2$'s missing semicolon (quoted below, exit $1$) and recompile — most of the forty lines re-decide themselves.
- File, line, column, severity, then the underlined caret: the compiler points at the token it choked on, which for `expected ';' before '}'` is the brace, not the line you forgot to terminate.
- Warnings are findings, not noise: `-Wall -Wextra` is the essential set, and widening (`-Wshadow`, `-Wconversion`, `-Wsign-compare`) surfaces the shadowed variable and the signed/unsigned comparison before they become incidents.
- clang is absent on the recording machine (`clang not found`, checked once): clang-specific diagnostics cannot be quoted from here, only described as labelled material — a pasted clang warning from this machine would be invented, and the honest move is to rerun under gcc or say which machine produced it.
- The linker's diagnostics are the second stage's evidence: `undefined reference` lines name the symbol and the object that needs it, which is a shopping list, not a language complaint.

```c
static int price(void) {
    return 3000
}
```

```text
semi_check.c:2:16: error: expected ';' before '}' token
    2 |     return 3000
      |                ^
```

**Follow-up:** Why not just add `-w` and silence the forty lines?

**Detail worth adding:** Because the first line was the only real bug and the silence buries the next real one: [[languages/04-c/14-debugging-and-tooling|lesson 14]]'s warning programme ran correctly-looking output (`bump=5`) from a shadowed variable the warning had already named. `-Werror` in CI makes the policy mechanical — warnings stop the build before they become folklore ([[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]]).

**Revise:** [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]].

</details>

### The empty pop: a gdb batch session, start to finish
<!-- q: interview id="6700fe99" level="intermediate" hot="2" -->

`stack_pop` on an empty stack segfaults. Walk me through your first five minutes with `gdb`, no interactive session, and say what each command proves.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Name the stage first: the process died, so the tool is the debugger — build with `-g -O0` so lines map to source, run under `timeout` (exit $139$, signal $11$) and never bare.
- One batch session carries the whole diagnosis: break at the suspect function, `print` the length before the decrement ($0$ — the empty stack, faithfully reported), `next` over it, `print` again.
- After one `next` the length reads $18446744073709551615$: an unsigned `size_t` stepped below zero wraps to `SIZE_MAX`, and the next line dereferences through a `NULL` base — the fault is decided before `bt` prints.
- `bt` confirms the anatomy: frame $0$ `pop_buggy` at the dereference line, frame $1$ `main` at the call — addresses trimmed in the quote, facts kept.
- The fix is the guard restored — refuse the empty pop before the decrement — and the session, re-run, shows the refusal instead of the wrap.

```bash
gcc -std=c17 -Wall -Wextra -g -O0 crash_check.c -o crash_check
timeout 3 ./crash_check; echo exit:$?          # exit:139
gdb -q -batch -ex "set debuginfod enabled off" -ex "break pop_buggy" -ex run \
  -ex "print s->len" -ex next -ex bt -ex "print s->len" ./crash_check
```

```text
Breakpoint 1, pop_buggy (...) at crash_check.c:12
12	    s->len--;
$1 = 0
13	    *out = s->data[s->len];
#0  pop_buggy (...) at crash_check.c:13
#1  <addr> in main () at crash_check.c:20
$2 = 18446744073709551615
(backend banner and addresses trimmed)
```

**Follow-up:** Why batch mode over an interactive session for this? And what changes at `-O2`?

**Detail worth adding:** Batch mode is the reproducible form: the same seven commands replay the diagnosis on any machine, which is how the session above was recorded for the lesson. At `-O2` inlining thins the line mapping and variables may live only in registers, so the length you print may be the optimiser's version — that is why the diagnostic build is `-O0` with `-g` ([[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]]).

**Revise:** [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]].

</details>

### The assert that vanishes: `-DNDEBUG`
<!-- q: interview id="024dac2c" level="intermediate" hot="2" -->

A total computes $4300$ where $7300$ is expected. With asserts on, the programme aborts; built with `-DNDEBUG`, it prints the wrong total and exits $0$. Explain the trap and the rule it implies.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `assert(expr)` from `<assert.h>` expands to a check that prints the failing expression and calls `abort()` — unless `NDEBUG` is defined, in which case it expands to nothing at all, a debugging tripwire rather than runtime code.
- The recorded shape below: the assert fires (exit $134$, signal $6$) with the `stdout` total line lost to buffering, the `stderr` trace surviving; under `-DNDEBUG` the same wrong $4300$ prints and the exit is $0$ — the assert was the only loud failure.
- Correctness checks that must always hold are written out in full (`if (...) return -1;`), never as asserts, because a build flag must not be able to delete your guard.
- Side effects inside `assert` (`assert(pop(&x))`) are the darker trap: they vanish too, taking the behaviour the rest of the programme depended on.
- Trace to `stderr`, assert while debugging, then delete the trace and keep the fix — [[languages/04-c/14-debugging-and-tooling|lesson 14]]'s loop condition from `len > 1` to `len > 0`.

```c
int total = 1800 + 2500;
printf("total=%d\n", total);
assert(total == 7300);
printf("assert passed\n");
```

```text
assert_check: assert_check.c:7: main: Assertion `total == 7300' failed.   exit:134
(-DNDEBUG build) total=4300 / assert passed / exit:0
```

**Follow-up:** Your release build defines `NDEBUG` globally. A data-corruption guard disappears. Who should have caught it, and how does the checklist prevent it?

**Detail worth adding:** The guard's author, at the moment of writing: asserts are for invariants the developer believes always true and wants violated loudly during development. Anything reachable from untrusted input or allocator failure gets an explicit branch with an error return, reviewed as runtime code ([[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]]).

**Revise:** [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]].

</details>

### Leak evidence when Valgrind does not exist
<!-- q: interview id="0067bb86" level="intermediate" hot="1" -->

`which valgrind` finds nothing on this machine, and sanitizer builds fail to link. How do you prove a leak — or its absence — with what does run?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Build the booker yourself: wrap the allocation calls ([[languages/04-c/08-memory-management|lesson 08]]'s counting harness, run below) so every block adds its bytes and every free subtracts; a leak is then a number that refuses to return to $0$, not a feeling.
- The recorded harness numbers: $1$ block $6$ bytes after the kept allocation, $2$ blocks $106$ bytes after a deliberate $100$-byte loss, and after freeing the kept block $1$ block $100$ bytes remains — the lost hundred, counted exactly.
- The same instrument proves absence: [[languages/04-c/08-memory-management|lesson 08]]'s full trace ends $0$ blocks, $0$ bytes after both frees, and the capstone's `lw_` counters assert the same at every `main` exit.
- The harness counts only calls routed through it — the lesson's own caveat — so it is evidence about your code paths, not about library internals.
- Inventing a Valgrind report here would be fabrication: Valgrind is absent (`which valgrind` finds nothing, checked once) and the sanitizer linker failure is quoted in the debugging lesson instead of a report being paraphrased.

```c
static void *tmalloc(size_t bytes) {
    void *p = malloc(bytes);
    if (p) {
        live_blocks += 1;
        live_bytes += (long long)bytes;
    }
    return p;
}

char *kept = tmalloc(6);
printf("after kept alloc: %ld blocks %lld bytes\n", live_blocks, live_bytes);
char *lost = tmalloc(100);
lost = NULL;
printf("after deliberate leak (pointer lost): %ld blocks %lld bytes\n",
       live_blocks, live_bytes);
tfree(kept, 6);
printf("after freeing the kept block: %ld blocks %lld bytes (the lost 100 stays counted)\n",
       live_blocks, live_bytes);
```

```text
after kept alloc: 1 blocks 6 bytes
after deliberate leak (pointer lost): 2 blocks 106 bytes
after freeing the kept block: 1 blocks 100 bytes (the lost 100 stays counted)
```

**Follow-up:** The harness says $0$/$0$ at exit. Can anything still be wrong?

**Detail worth adding:** Yes — double-free and use-after-free do not move the counters (the block leaves the count once, at the first free), and a block freed through a path the harness never saw is invisible to it. Counting proves ownership discipline; `gcc -fanalyzer` and, on machines that link them, the sanitizers cover the paths counting cannot ([[languages/04-c/08-memory-management|Memory Management]]).

**Revise:** [[languages/04-c/08-memory-management|Memory Management]].

</details>

### Warnings that ran, and the bug they were pointing at
<!-- q: interview id="8fa4aaa2" level="intermediate" hot="1" -->

This programme compiles, runs, and prints `beans whole=3 bump=5`. The compiler printed three warnings. Which line was the actual bug, and what does the fixed programme print?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The shadow is the bug: the inner `copy` hides the outer one inside its block, `(void)copy` discards it, and `return copy` hands back the untouched outer value — `-Wshadow` names line $6$ and the output $5$ instead of $6$ proves it.
- The conversion warning is a legal-but-lossy narrowing (`double` $3.99$ to `int` $3$): writing `(int)price` declares the intention the warning was asking for.
- The discarded-qualifier warning marks `char *dish` initialised from a `const char[]` literal: readable here, writable in type only — the literal-write crash from the first round is the other end of this warning.
- Warnings are not errors by default, so the programme ran: `-Werror` in CI is the policy that turns this class of bug into a build failure at sight.
- The fix (rename the inner variable and assign it out, cast the conversion, declare the pointer `const`) compiles warning-free and `bump` returns $6$ — the shadow, not the arithmetic, was the bug.

```c
static int bump(int value) {
    int copy = value;
    {
        int copy = value + 1;
        (void)copy;
    }
    return copy;
}
double price = 3.99;
int whole = price;
char *dish = "beans";
printf("%s whole=%d bump=%d\n", dish, whole, bump(5));
```

```text
warn_check.c:6:13: warning: declaration of 'copy' shadows a previous local [-Wshadow]
warn_check.c:14:17: warning: conversion from 'double' to 'int' may change value [-Wfloat-conversion]
warn_check.c:15:18: warning: initialization discards 'const' qualifier from pointer target type [-Wdiscarded-qualifiers]
beans whole=3 bump=5
```

**Follow-up:** The fixed programme prints `bump=6`. Summarise the method, not the fix.

**Detail worth adding:** Read each warning as a question the compiler could not answer itself — did you mean shadowing, narrowing, discarding? — then make the code answer it in text (rename, cast, qualify) rather than silencing the flag. That is also why [[languages/04-c/14-debugging-and-tooling|lesson 14]] widens the flag set beyond `-Wall -Wextra` for serious builds ([[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]]).

**Revise:** [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]].

</details>

## Related
- [[languages/04-c/index|C course map]]
- [[languages/04-c/interview/01-the-language-and-pointers|The Language and Pointers]] — the first round
- [[languages/04-c/interview/02-memory-layout-and-ub|Memory Layout and Undefined Behaviour]] — the middle round

*Source: [reference] — code run under gcc 16.2.1 `-std=c17 -Wall -Wextra` (widened flags where the question says so) on the recording machine; clang diagnostics are labelled absent, Make/CMake/gdb evidence is from real runs in [[languages/04-c/13-build-systems|lesson 13]]–[[languages/04-c/14-debugging-and-tooling|lesson 14]] and the capstone build, and no sanitizer or Valgrind output is quoted because neither runs here.*
