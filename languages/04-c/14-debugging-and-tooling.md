---
id: b289ca91-aefe-4f59-a518-b97fcf682fdd
---

# Debugging and Tooling

**Debugging in C is finding out which stage broke — compile, link, run, or the answer — and using the tool built for that stage instead of guessing at all four at once.**

## Before you start
<!-- bite: 4eecc329-a597-4517-ba7b-3e6604b4da2f -->

You need [[languages/04-c/13-build-systems|lesson 13]]'s `menu/` building two ways — Make and CMake both print the $7300$-cent total and pass `test_stack` — plus [[languages/04-c/08-memory-management|lesson 08]]'s catalogue of memory failures and [[languages/04-c/11-undefined-behaviour|lesson 11]]'s rule that a crash is a platform courtesy, not a definition. You should be able to rebuild `menu/` clean, touch `prices.h`, and predict the rebuild set. This lesson deliberately breaks scratch copies of that programme four different ways and diagnoses each with the real tool output from the recording machine.

After this lesson you will be able to:

1. Separate the four failure stages — compile error, link error, crash, wrong output — and reach for the matching first tool for each.
2. Read the first diagnostic, not the last: take a missing-semicolon compile error and a missing-object link error apart line by line.
3. Drive `gdb` in batch mode through a deliberate segfault: breakpoint, `print`, `next`, `bt`, until the wrapped length names the bug.
4. Trace a wrong answer with `printf` to `stderr` and an `assert`, then remove the trace and keep the fix.
5. Say honestly which tools run on the recording machine — `gdb` and `gcc -fanalyzer` do; sanitizers, Valgrind, `perf`, and the clang family do not — and never quote a report none of them produced.

## What debugging and tooling are
<!-- bite: 4c4b1779-8df5-4b7f-8aee-878b7448472e -->

Every earlier lesson kept a contract and the programme kept its promises. Debugging starts where a promise breaks, and in C the breakage rarely announces its stage: a missing object and a missing semicolon can both look like "it doesn't work". The first move is never a fix — it is naming the stage. Did the compiler reject the text? Did the linker fail to assemble objects that compiled? Did the process die at run time? Or did it finish, exit $0$, and print the wrong number? Each stage has a tool that owns it: the compiler's warnings for the first, the linker's symbol table for the second, `gdb` for the third, and tracing plus assertions for the fourth. Tooling is the set of programmes that help you do that naming honestly, and in a language with no safety net they matter more here than anywhere else.

## Think of it like this
<!-- bite: 35d780b5-05bb-4d97-ab84-f974e782804b -->

Think of a car that will not start. A mechanic does not replace parts at random — crank, listen, check whether fuel arrives, whether spark arrives, whether the starter turns. Each test splits the possibilities in half, and the cheapest test comes first. `gdb`'s backtrace is the same move: one command that says which room of the machine the failure lives in, before any deep searching begins.

**Where the analogy stops working.** A car does not redesign itself around your mistake while you test it. A C compiler optimises under the assumption that undefined behaviour never happens ([[languages/04-c/11-undefined-behaviour|lesson 11]]), so the failing run and the debugger's run can genuinely differ, and a `printf` inserted to observe a bug can change the timings or the buffer states it was meant to reveal. The tools report on the programme they were given, not on the one in your head.

## Where we stopped
<!-- bite: 8aef134e-73ac-4743-be96-b62149829dbb -->

`menu/` builds clean under Make and under CMake, `test_stack` prints `ok`, and the kept sources are correct. Nothing in this lesson rewrites them. Instead, scratch copies take four deliberate wounds: a semicolon deleted from `prices.c`, `stack.o` left off a link line, an empty-stack pop with its guard removed, and a loop that stops one bill early. Each is reproduced, named by stage, and diagnosed with the output quoted trimmed from the run — addresses and banner lines cut, facts kept.

## Terms used in this lesson
<!-- bite: e861cf5c-5312-4704-9703-d0f171d98dd9 -->

1. **Warning**: The compiler saying "this compiles, but it smells". Off by default beyond the basics, so the cheapest bug-finding in C is a flag away. `-Wall -Wextra` is the essential set; this lesson runs more.
2. **Diagnostic**: One compiler or linker message — file, line, and a sentence. The first diagnostic is usually the cause; everything after it is consequences.
3. **Breakpoint**: A point where `gdb` stops the programme before executing a line, so state can be inspected while it is still true. `break pop_buggy` sets one at a function's first line.
4. **Backtrace**: `gdb`'s list of the active calls, newest first — frame `$0$` is where execution stopped, frame below it is who called it. `bt` is the most useful command in the debugger.
## Terms used in this lesson: continued
<!-- bite: bf65792c-fed6-4c77-a4de-49ec23a636f5 -->

5. **Stack frame**: One activation of a function, holding its locals. `frame 2` switches the inspected context to a caller; `print` then reads that frame's variables.
6. **Watchpoint**: A breakpoint on a change: `watch x` stops the programme the moment `x` changes value, which names a mystery corruption's writer directly.
7. **Assert**: `assert(expr)` from `<assert.h>` — a check that aborts with a message when `expr` is false, unless `NDEBUG` erases it. A debugging tripwire, never a runtime guard.
8. **Sanitizer**: Compiler instrumentation that instruments the binary and checks memory or undefined behaviour at run time — AddressSanitizer, UndefinedBehaviorSanitizer and friends. Powerful where its runtime libraries link; a labelled fragment where they do not.
9. **Core dump**: The operating system's snapshot of a crashed process, here piped to `systemd-coredump` rather than written as a `core` file. `coredumpctl list` showed this lesson's `crash_check` crash recorded as `SIGSEGV present`.
10. **Counting harness**: [[languages/04-c/08-memory-management|Lesson 08]]'s hand-rolled allocation counter — the leak evidence that exists on this machine, where Valgrind does not.

## Four ways it breaks
<!-- bite: 6c739371-fcb2-4ea9-bf2d-743f3d3a1efd -->

| Stage | Symptom | First tool | This lesson |
|---|---|---|---|
| Compile | diagnostics, no object file | read the first error; widen warnings | missing semicolon, worked example 4 |
| Link | undefined references, no binary | check the objects and symbols given | `stack.o` omitted, worked example 4 |
| Run | process dies, signal exit | `gdb` batch `bt` | empty pop segfault, worked example 2 |
| Answer | exits $0$, wrong number | `printf` trace to `stderr`, `assert` | early-stop loop, worked example 3 |

## Compile with warnings on
<!-- bite: d4f5e827-96c6-4136-89f6-d9e4be0f4b5b -->

The cheapest bug-finding available, and it's off by default:

```bash
gcc -std=c17 -Wall -Wextra -Wpedantic -Wshadow -Wconversion \
    -Wstrict-prototypes -Wwrite-strings -Wcast-qual -Wformat=2 \
    -g -O2 main.c -o main
```

| Flag | Catches |
|---|---|
| `-Wall -Wextra` | the essential set — always on |
| `-Wshadow` | an inner variable hiding an outer one |
| `-Wconversion` | implicit narrowing conversions |
| `-Wstrict-prototypes` | `f()` where you meant `f(void)` |
| `-Wwrite-strings` | assigning a literal to `char *` |
| `-Wcast-qual` | casting away `const` |
| `-Wformat=2` | `printf` format mismatches, non-literal format strings |
| `-Werror` | make them all fatal — correct for CI |

## Worked example 1: three warnings, run
<!-- bite: 95052f62-63b7-4d6b-a183-5fd42f0d2358 -->

Save as `warn_check.c`. It runs — warnings are not errors — and every warning below is on a line a reader can point at:

```c
#include <stdio.h>

static int bump(int value) {
    int copy = value;
    {
        int copy = value + 1;
        (void)copy;
    }
    return copy;
}

int main(void) {
    double price = 3.99;
    int whole = price;
    char *dish = "beans";
    printf("%s whole=%d bump=%d\n", dish, whole, bump(5));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -Wpedantic -Wshadow -Wconversion \
    -Wstrict-prototypes -Wwrite-strings -Wcast-qual -Wformat=2 \
    -g -O2 warn_check.c -o warn_check && ./warn_check
```

```text
warn_check.c:6:13: warning: declaration of ‘copy’ shadows a previous local [-Wshadow]
    int copy = value + 1;
warn_check.c:14:17: warning: conversion from ‘double’ to ‘int’ may change value [-Wfloat-conversion]
    int whole = price;
warn_check.c:15:18: warning: initialization discards ‘const’ qualifier from pointer target type [-Wdiscarded-qualifiers]
    char *dish = "beans";
beans whole=3 bump=5
```

## Worked example 1: the trace and the fix
<!-- bite: 96726a29-caed-46ab-8152-1b837470f49c -->

One operation per warning. Line $6$: the inner `copy` shadows the outer one, so `return copy` hands back the outer $5$ and the incremented value is discarded — should `bump(5)` give $5$ or $6$? The warning exists because the author of the inner line almost certainly meant $6$. Line $14$: `double` $3.99$ narrows silently to int $3$; the conversion is legal and lossy, so it must be written `(int)price` to show it is meant. Line $15$: a string literal is `const char[]`, and `char *dish` throws that `const` away — the pointer may be read (it is, safely, here) but never written through, whatever the type claims.

The fixed form renames the shadow, casts the conversion, and declares the pointer `const`. Save as `warn_fixed.c`, same flags:

```c
#include <stdio.h>

static int bump(int value) {
    int copy = value;
    {
        int inner = copy + 1;
        copy = inner;
    }
    return copy;
}

int main(void) {
    double price = 3.99;
    int whole = (int)price;
    const char *dish = "beans";
    printf("%s whole=%d bump=%d\n", dish, whole, bump(5));
    return 0;
}
```

```text
<no warnings>
beans whole=3 bump=6
```

No warnings, and `bump` now returns $6$ because the incremented value escapes the block — the shadow was the bug, and the other two warnings were its neighbours. **Done when** you can say, per warning, what the compiler feared and what the fix declares instead.

## Sanitizers
<!-- bite: 644754f9-9a78-49ca-9dc7-2a0d60b81990 -->

The single highest-value tool in modern C. They instrument the binary at compile time. These commands are **labelled fragments for a machine that has the libraries**:

```bash
# AddressSanitizer — memory errors
gcc -fsanitize=address -fno-omit-frame-pointer -g -O1 prog.c && ./a.out

# UndefinedBehaviorSanitizer
gcc -fsanitize=undefined -fno-omit-frame-pointer -g prog.c && ./a.out

# Both — the normal combination
gcc -fsanitize=address,undefined -fno-omit-frame-pointer -g -O1 prog.c

# ThreadSanitizer — data races. Incompatible with ASan; run separately
gcc -fsanitize=thread -g prog.c

# MemorySanitizer — reads of uninitialised memory. Clang only
clang -fsanitize=memory -fno-omit-frame-pointer -g prog.c
```

**ASan finds:** heap and stack buffer overflow, use-after-free, use-after-return, use-after-scope, double free, invalid free, and memory leaks at exit.

**UBSan finds:** signed overflow, bad shifts, misaligned access, null dereference, out-of-bounds indexing where the bound is known, invalid enum and bool values.

## Sanitizers: costs and options
<!-- bite: c01adbb3-305b-4d46-853a-928809ad7f29 -->

**Costs (reference figures, not measured here):** ASan is ~2× slower and ~3× memory; UBSan is cheap; TSan is ~10× and heavy. All are dev/CI tools, not production. `-O1` is the recommended level (`-O0` is very slow, `-O2` can inline away frames).

Useful runtime options, likewise fragments here:

```bash
ASAN_OPTIONS=detect_leaks=1:abort_on_error=1 ./prog
UBSAN_OPTIONS=print_stacktrace=1 ./prog
```

> **Run your test suite under `-fsanitize=address,undefined` in CI.** If you take one thing from this note, take this. It converts a class of silent corruption into a loud, located failure — on a machine that links it.

## Sanitizers: what this machine could not run
<!-- bite: 1c244929-400e-40c4-a847-0242743f49ce -->

Attempted once on the recording machine, against a programme that compiles and runs clean without the flags:

```bash
gcc -std=c17 -Wall -Wextra -fsanitize=address,undefined -g logger_check.c -o logger_san
```

```text
/usr/bin/ld.bfd: cannot find /usr/lib64/libasan.so.8.0.0: No such file or directory
/usr/bin/ld.bfd: cannot find /usr/lib64/libubsan.so.1.0.0: No such file or directory
collect2: error: ld returned 1 exit status
```

That linker failure, trimmed to its three lines, is the whole sanitizer evidence this subject possesses. No sanitizer report is quoted anywhere in it: the sample `AddressSanitizer: heap-buffer-overflow` block earlier drafts of this material printed was illustrative text, never output from a run, and it is gone rather than relabelled. `clang` is likewise absent (`clang not found`), so the MemorySanitizer command above cannot start. Where a sanitizer report would matter in the worked examples below, the lesson takes the dynamic evidence that does exist — a real `gdb` backtrace, a real `-fanalyzer` path, a real counting harness.

## Valgrind
<!-- bite: d734c451-5a1a-4e37-ad7f-7eacb554fcc0 -->

Runs an unmodified binary under an emulated CPU — no recompilation needed, catches slightly different things, ~20× slower. The command shape, fragment here because the tool is absent (`which valgrind` finds nothing, exit $1$, checked once):

```bash
valgrind --leak-check=full --show-leak-kinds=all --track-origins=yes ./prog
```

`--track-origins=yes` tells you where an uninitialised value came from, which is its best feature. An invented `Invalid write of size 4` block once stood in this section as if it were output; it was not, and it has been removed for the same reason the sanitizer sample was.

## Valgrind: the rest of the suite
<!-- bite: 176cb675-c7a5-4eba-b98a-490330b5e7cd -->

Other tools in the suite, all fragments here:

```bash
valgrind --tool=callgrind ./prog     # call graph profiling; view with kcachegrind
valgrind --tool=helgrind ./prog      # race detection
valgrind --tool=massif ./prog        # heap profiling over time
```

**ASan vs Valgrind (reference comparison, neither run here):** ASan is faster and catches stack overflows and use-after-return, which Valgrind misses. Valgrind needs no recompile and catches uninitialised reads that ASan doesn't. Use ASan routinely; reach for Valgrind when ASan comes up empty — on a machine that has either.

Leak evidence on this machine is [[languages/04-c/08-memory-management|lesson 08]]'s counting harness instead: $1$ block $6$ bytes, grown to $1$ block $64$ bytes, a deliberately lost $100$ bytes reading $2$ blocks $164$ bytes, then $0$ and $0$. Those numbers were measured. No Valgrind number in this subject was.

## `gdb`
<!-- bite: 8bf966c7-4cf2-4837-8042-eb4bb24f5b53 -->

`gdb` is present on the recording machine (GNU gdb 18.1), and the session in worked example 2 was driven in batch mode exactly as printed. The command table below is reference material for the interactive debugger — not every line was driven here, and the ones that were are marked by the worked example:

```bash
gcc -g -O0 prog.c -o prog        # -g for symbols, -O0 so the code matches the source
gdb ./prog
gdb --args ./prog arg1 arg2
gdb -p 1234                       # attach to a running process
```

```text
(gdb) run                     r
(gdb) break main              b main
(gdb) break prog.c:42         b prog.c:42
(gdb) break f if x > 100      conditional breakpoint
(gdb) next                    n     step OVER
(gdb) step                    s     step INTO
(gdb) finish                        run until this function returns
(gdb) continue                c
```

## `gdb`: inspecting state, reference
<!-- bite: 9beaacbe-0986-424e-b4a2-af6574fdebd6 -->

```text
(gdb) print x                 p x
(gdb) print *ptr
(gdb) print arr[0]@10               print 10 elements from arr[0]
(gdb) x/16xb ptr                    examine 16 bytes in hex
(gdb) ptype var                     what type is this
(gdb) info locals
(gdb) backtrace               bt    THE MOST USEFUL COMMAND
(gdb) frame 2                       switch stack frame
(gdb) watch x                       break when x CHANGES
(gdb) layout src                    text-mode layout — source alongside the prompt
```

`print arr[0]@10` and `watch` are the two most under-used commands. A watchpoint on a variable being mysteriously corrupted takes you straight to the writer.

## Seeing a crash diagnosed
<!-- bite: 7e6a84ca-c610-46b6-800c-83a5ad9bc6b5 -->

The four stages and their first tools, as a flow — the picture the worked examples walk through one stage at a time:

![Crash diagnosis from lesson 14 runs: a missing semicolon is a compile error naming the line, a link without stack object is undefined references to the stack functions, an empty stack pop segfaults with exit 139 and gdb shows the length wrapping from 0 to the largest size t value in the pop buggy frame, and a wrong total reaching 4300 with one bill left is traced on stderr and caught by an assert abort before the fix reaches 7300](images/c-debug-session.svg)

## Worked example 2: the empty pop crashes
<!-- bite: 70824bb3-4f56-46a6-8306-067cc69c12ee -->

Save as `crash_check.c`. This is [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s `stack_pop` with its empty check deleted and the struct exposed so the fault needs no second file — the minimum programme that pops an empty stack:

```c
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

struct Stack {
    int *data;
    size_t len;
    size_t cap;
};

static int pop_buggy(struct Stack *s, int *out) {
    s->len--;
    *out = s->data[s->len];
    return 0;
}

int main(void) {
    struct Stack s = {NULL, 0, 0};
    int v = 0;
    int rc = pop_buggy(&s, &v);
    printf("rc=%d v=%d len=%zu\n", rc, v, s.len);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -g -O0 crash_check.c -o crash_check
timeout 3 ./crash_check; echo exit:$?
```

```text
timeout: the monitored command dumped core
exit:139
```

## Worked example 2: gdb batch session
<!-- bite: 8c7de0f5-4bd0-4077-abc9-fb9916af86d3 -->

Exit $139$ is $128 + 11$: signal $11$, segmentation fault. **Deliberate crash** — run it only under `timeout`, as above. Now the batch session (addresses trimmed; the banner and thread lines cut):

```bash
gdb -q -batch \
  -ex "set debuginfod enabled off" \
  -ex "break pop_buggy" \
  -ex run \
  -ex "print s->len" \
  -ex "print s->cap" \
  -ex next \
  -ex bt \
  -ex "print s->len" \
  ./crash_check
```

```text
Breakpoint 1 at <addr>: file crash_check.c, line 12.
Breakpoint 1, pop_buggy (s=<addr>, out=<addr>) at crash_check.c:12
12	    s->len--;
$1 = 0
$2 = 0
13	    *out = s->data[s->len];
#0  pop_buggy (s=<addr>, out=<addr>) at crash_check.c:13
#1  <addr> in main () at crash_check.c:20
$3 = 18446744073709551615
```

## Worked example 2: reading the session
<!-- bite: 068074ca-6bc9-46e0-8361-503461e65258 -->

Predict before running: at the breakpoint, before any decrement, `len` is $0$ — the empty stack, faithfully reported. One `next` executes `s->len--` and stops at line $13$, before the dereference. Now `len` reads $18446744073709551615$: an unsigned `size_t` stepped below zero wraps to the largest value, `SIZE_MAX`. The next line dereferences `data[SIZE_MAX]` through a `NULL` base — the fault is already decided before `bt` prints it. The backtrace confirms the anatomy: frame $0$ is `pop_buggy` at line $13$, frame $1$ is its caller `main` at line $20$. No guesswork survived contact with one breakpoint and two prints.

## Worked example 2: the fix
<!-- bite: 5a5a487a-7699-4274-9915-84a662bdd7ae -->

The fix is [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s guard restored: `if (!s || !out || s->len == 0) return -1;` before the decrement makes the empty pop a reported refusal instead of a wrapped index. **Done when** your batch session shows `$1 = 0$` before, `$3 = 18446744073709551615$` after one `next`, and both frames — and you can say which single line of the guard prevents the wrap.

### Core dumps

```bash
ulimit -c unlimited                       # enable them for this shell
cat /proc/sys/kernel/core_pattern         # where they go (often piped to systemd-coredump)
coredumpctl list && coredumpctl gdb       # systemd systems
gdb ./prog core                            # or load one directly
(gdb) bt full
```

On the recording machine the pattern pipes to `systemd-coredump` (`|/usr/lib/systemd/systemd-coredump ...`), so no `core` file appears in the folder; `coredumpctl list` instead showed the `crash_check` SIGSEGV recorded `present` (18.5K) among that day's crashes, trimmed here to the one line that matters. A crash in production with a core dump is a solved problem. Without one you're reading logs.

## Worked example 3: the wrong total, traced
<!-- bite: dcc8e067-9c9f-4f83-95f0-eecf1038875a -->

Stages one to three pass; the programme exits and lies. Save as `wrong_check.c` in `menu/` (it includes the lesson-11 header and links the lesson-11 source):

```c
#include "menu/stack.h"

#include <assert.h>
#include <inttypes.h>
#include <stdio.h>

int main(void) {
    int bills[3] = {3000, 2500, 1800};
    Stack *s = stack_create(0);
    if (!s) return 1;
    for (size_t i = 0; i < 3; i++) {
        if (stack_push(s, bills[i]) != 0) return 1;
    }
    int64_t total = 0;
    int v = 0;
    while (stack_len(s) > 1 && stack_pop(s, &v) == 0) {
        fprintf(stderr, "pop %d len now %zu\n", v, stack_len(s));
        total += v;
    }
    printf("total %" PRId64 " cents len left %zu\n", total, stack_len(s));
    assert(total == 7300);
    stack_destroy(s);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -Iinclude wrong_check.c src/stack.c -o wrong_check && ./wrong_check; echo exit:$?
```

```text
pop 1800 len now 2
pop 2500 len now 1
wrong_check: wrong_check.c:21: main: Assertion `total == 7300' failed.
exit:134
```

## Worked example 3: reading the trace, and the fix
<!-- bite: 645a4ece-e3a9-4ba9-9925-ba9faf3a4814 -->

The trace is on `stderr` by design, and it earns that choice twice. First, the two `pop` lines survive the abort: `assert` failing calls `abort()`, which does not flush `stdout`, so the `total` line printed just before the assert was lost — run with `2>/dev/null` and nothing reaches the terminal at all. A trace meant to survive a crash belongs on `stderr`. Second, the numbers indict the loop condition directly: pops of $1800$ and $2500$ sum to $4300$, and "len now $1$" says one bill — the $3000$ at the bottom — never popped. `stack_len(s) > 1` stops one iteration early; the resumable invariant was "pop until empty", i.e. `> 0`.

## Worked example 3: under the no-assert build
<!-- bite: 83fba0a3-0b62-4cd1-a4d6-b766274379fe -->

```bash
gcc -std=c17 -Wall -Wextra -DNDEBUG -Iinclude wrong_check.c src/stack.c -o wrong_nd && ./wrong_nd; echo exit:$?
```

Rebuilt with `-DNDEBUG`, the assert vanishes and the run completes, printing the lost line at last:

```text
pop 1800 len now 2
pop 2500 len now 1
total 4300 cents len left 1
exit:0
```

That is [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s warning wearing a different coat: the assert was the only thing turning a wrong answer into a loud failure, and one flag silences it. The fix changes `> 1` to `> 0`, the trace adds the third pop, and the total reaches $7300$ with `len left 0` — run it, confirm, then delete the trace lines and keep the loop: a `printf` left behind is a programme that narrates itself in production. **Done when** the fixed, trace-free programme prints `total 7300 cents len left 0` and you can explain why the trace had to be on `stderr` to be seen at all.

## Worked example 4: compile error, then link error
<!-- bite: 7380ae8e-8bfe-4348-b708-af68f0648a10 -->

Two stages, one scratch copy of `menu/`, each breakage one character or one omitted object. First the compile error: in `src/prices.c`, delete the semicolon after `return 3000`:

```bash
gcc -std=c17 -Wall -Wextra -Iinclude -c src/prices.c -o prices.o
```

```text
src/prices.c: In function ‘jollof_price_cents’:
src/prices.c:8:16: error: expected ‘;’ before ‘}’ token
    8 |     return 3000
      |                ^
```

Read the first diagnostic only: line $8$, column $16$, expected `;` — and gcc even underlines where it belongs. Everything below that in a longer output would be consequences. Restore the semicolon, compile all three objects, then commit the link error: join them without `stack.o`:

```bash
gcc main.o prices.o -o menu_broken
```

```text
/usr/bin/ld.bfd: main.o: in function `main':
main.c:(.text+0x26): undefined reference to `stack_create'
/usr/bin/ld.bfd: main.c:(.text+0x5b): undefined reference to `stack_push'
collect2: error: ld returned 1 exit status
```

## Worked example 4: reading the two errors
<!-- bite: c61b6993-0dc5-4a48-b95e-118ba943708c -->

The link error is a shopping-list failure, not a language failure: `main.o` compiled clean because `main.c` only *declares* its stack calls ([[languages/04-c/03-headers-and-the-translation-unit|lesson 03]]), and the linker now needs definitions that `prices.o` does not contain — the five `stack_` symbols from [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s `nm` evidence are exactly the `U` list it cannot satisfy. The fix names the stage: add the missing object, `gcc main.o prices.o stack.o -o menu`, and the same sources link. **Done when** you can say, for each of the two failures, the stage's name, the first line that proves it, and the one-command fix — before running anything.

## Profiling
<!-- bite: 4a0968f8-386a-4905-9856-b08e363c8852 -->

```bash
perf stat ./prog                             # cycles, instructions, cache misses, IPC
perf record -g ./prog && perf report         # sampling profiler with call graphs
perf top                                      # live

gprof                                         # older, needs -pg; largely superseded
valgrind --tool=callgrind ./prog              # exact counts, very slow
```

Flame graphs, which are the most readable form:

```bash
perf record -F 99 -g ./prog
perf script | stackcollapse-perf.pl | flamegraph.pl > out.svg
```

`perf` is absent on the recording machine (`perf not found`; `gprof`'s toolchain likewise unused here), so every command above is a labelled fragment and no IPC, cache-miss, or flame-graph figure is quoted. The advice survives the absence: `perf stat` first — if IPC is low and cache misses are high, the problem is memory layout, not algorithm. → [[languages/04-c/09-structs-unions-and-layout|Structs and Layout]]

## Worked example 5: gcc -fanalyzer catches the double free
<!-- bite: bc166bf0-5b7a-437d-8053-da6d1fa44035 -->

Save as `dfree_fa.c` and compile — do not run it outside `timeout`:

```c
#include <stdlib.h>
int main(void) {
    int *p = malloc(sizeof *p);
    if (!p) return 1;
    free(p);
    free(p);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -fanalyzer dfree_fa.c -o dfree_fa
```

```text
dfree_fa.c:6:5: warning: pointer ‘p’ used after ‘free’ [-Wuse-after-free=]
    free(p);
dfree_fa.c:6:5: warning: double-‘free’ of ‘p’ [CWE-415] [-Wanalyzer-double-free]
    free(p);
note: <event diagram trimmed: allocated at line 3, first free at line 5, second free at line 6>
```

## Worked example 5: the trace, and what -fanalyzer is
<!-- bite: ed9ac20c-92e3-4a84-a51a-5a414934548f -->

The compiler exits $0$ — warnings, not errors — but it has already walked the path: allocated at line $3$, first `free` at line $5$, second at line $6$, each event numbered in the full output (trimmed here to its two warning lines and one summary note). Run under `timeout`, the binary confirms what the analyzer promised: `free(): double free detected in tcache 2`, exit $134$. Static analysis earns its place in the workflow precisely because it found this on a path — and in a programme this small the execution path is the only one. **Done when** you can quote both warning lines and say which of the two `free` calls each one blames.

## Static analysis
<!-- bite: cb315ea0-7c3a-4d14-b5c7-c7e918bca92d -->

Finds bugs without running the program, so it isn't limited to executed paths:

```bash
clang --analyze prog.c
scan-build make                    # clang analyzer over a whole build
cppcheck --enable=all --inconclusive src/
gcc -fanalyzer prog.c              # GCC 10+; genuinely good now
clang-tidy prog.c -- -Iinclude
```

`gcc -fanalyzer` catches double-free, use-after-free, leaks and null dereferences at compile time, with a path explanation. It's worth turning on — and on this machine it is the one static tool that ran: worked example 5 is its recorded output, and a null-dereference probe (`int *p = NULL; return *p;`) drew `warning: dereference of NULL ‘p’ [CWE-476] [-Wanalyzer-null-dereference]` with its own event listing, trimmed. The other four commands are labelled fragments: `clang`, `cppcheck`, `scan-build` and `clang-tidy` are all absent here (`not found` each), so no output from any of them is quoted.

## Fuzzing
<!-- bite: 2021f39f-0335-4724-bd37-7408c480a1f0 -->

For anything that parses untrusted input, this finds bugs nothing else will:

```bash
# libFuzzer (clang)
clang -fsanitize=fuzzer,address,undefined fuzz_target.c -o fuzzer
./fuzzer corpus/ -max_total_time=60
```

```c
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    parse(data, size);        // ASan+UBSan catch anything it triggers
    return 0;
}
```

Fragment, doubly: `clang` is absent and the sanitizer libraries do not link, so no fuzzing run exists here. The shape is still the lesson: one entry point that feeds bytes to the parser, sanitizers instrumenting every run, a corpus directory growing by saved crashes. AFL++ is the other standard option. Fuzzing plus sanitizers is how the serious C projects — OpenSSL, curl, SQLite — actually stay alive; OSS-Fuzz runs this continuously against hundreds of them.

## Editor tooling
<!-- bite: 28c30373-ec04-441e-9738-ac4388b746e9 -->

```bash
# generate compile_commands.json, which clangd reads
cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
bear -- make            # for Make-based builds
```

`clangd` gives you go-to-definition, find-references, inline diagnostics and refactoring in any LSP editor. **This is a large quality-of-life difference** and it needs `compile_commands.json` — without it, clangd doesn't know your include paths or defines and half its features degrade. The CMake half ran in [[languages/04-c/13-build-systems|lesson 13]]: `build/compile_commands.json` exists there with `-std=c17` lines for all four translation units. `bear` is absent here, so the Make half is a fragment; `clangd` and `clang-format` are absent as well, and the formatting command below was not run:

```bash
clang-format -i src/*.c        # formatting; .clang-format at the project root
```

## The workflow that actually works
<!-- bite: 4202b3ff-7993-41c8-90b3-682e126d6add -->

1. **Name the stage.** Compile diagnostic, undefined reference, signal exit, or wrong number — the four stages split every failure before any tool is chosen.
2. **Warnings maximal**, `-Werror` in CI
3. **`gcc -fanalyzer` / `clang-tidy`** in CI — the first runs here (worked example 5); the second is a fragment on this machine
4. **Every test under ASan + UBSan**, always — the right target, unrunnable here until the runtime libraries link; the plain tests and counting harness carry the evidence meanwhile
## The workflow that actually works: continued
<!-- bite: 5ff41a5d-7b94-45cd-b635-0fa30936e723 -->

5. **Valgrind** when ASan finds nothing and something's still wrong — absent here, replaced by the counting harness until it exists
6. **`gdb`** for a specific crash — start with `bt`; here, a batch breakpoint and two `print`s named the wrapped length before any stepping
7. **Fuzz anything that parses untrusted input** — fragment here (no clang, no sanitizers), shape preserved above
8. **`perf stat` before optimising anything** — fragment here (`perf` absent); the order of operations is still the advice

None of this is optional in the way it might be in a memory-safe language. C gives you no guarantees, so the tooling is where the guarantees come from — and a C project without sanitizers in CI is shipping bugs it could have found for free, once its machine can link them.

## Step 1: break a scratch copy, name both stages
<!-- bite: 28b7737c-c5f1-4ee9-9476-750127b2bf3d -->

Copy `menu/` to a scratch folder. Delete the semicolon after `return 3000` in `src/prices.c` and compile that one file; restore it, compile the three objects, and link without `stack.o`. Write down the first diagnostic line of each before looking at the rest.

**Done when** you can name each stage, quote its first line, and state its one-command fix — recompile with the semicolon back, relink with `stack.o` given.

## Step 2: drive the gdb batch session
<!-- bite: 48112a50-eda1-4646-a7da-33ee9675efa4 -->

Build `crash_check.c` with `-g -O0`, run it under `timeout` and record the exit, then run the batch session from worked example 2 against your own binary. Predict `len` at the breakpoint and after one `next` before running.

**Done when** your session shows both lengths, both frames, and the guard line whose restoration prevents the wrap.

## Step 3: trace the wrong total, fix, remove the trace
<!-- bite: 8e57b8ca-f313-4334-b4ce-0413429834f7 -->

Run `wrong_check.c`, read the `stderr` trace before the assert message, and say which bill is missing and why. Rebuild with `-DNDEBUG` and record what the assert's absence lets through. Apply the `> 0` fix, confirm $7300$, then delete the trace lines.

**Done when** the trace below survives in your notes only: the kept programme prints `total 7300 cents len left 0` with no `fprintf(stderr, ...)` remaining.

## The C in this lesson
<!-- bite: 76ec180b-5aae-44b5-b149-af6abb2620c8 -->

1. **Four stages, four tools**: first diagnostic for compile, symbol list for link, `bt` for crashes, `stderr` trace plus `assert` for wrong answers — each worked example is one stage's native evidence.
2. **Warnings run**: `-Wshadow`, `-Wfloat-conversion`, and `-Wdiscarded-qualifiers` on `warn_check.c`, all fixed warning-free with `bump` changing $5$ to $6$ because the shadow — not the arithmetic — was the bug.
3. **`gdb` driven**: breakpoint at `pop_buggy`, `len` $0$ before, $18446744073709551615$ after one `next`, frames at lines $13$ and $20$ — the wrap from `len--` on an empty stack, named by inspection.
4. **Wrong output traced**: pops $1800$ then $2500$ on `stderr`, $4300$ with one bill left, assert abort $134$; under `-DNDEBUG` the same wrong total exits $0$ — the assert was the only loud failure, and `stderr` was the only trace that survived it.
5. **Tooling honesty**: `gdb` 18.1 and `gcc -fanalyzer` ran (double-free path quoted trimmed); sanitizers fail to link (`libasan`/`libubsan` missing, quoted), Valgrind/`perf`/clang/cppcheck/bear are absent — so their material is labelled fragments and leak evidence is [[languages/04-c/08-memory-management|lesson 08]]'s counting harness.

## Common pitfalls and traps
<!-- bite: e7deb783-a32b-4378-b4a0-a3fa7d40d41b -->

1. **Reading the last diagnostic.** Cascades follow the first error; the missing semicolon at line $8$ is the bug, and the forty lines after it are its echo. Fix the first, recompile, let the rest re-decide themselves.
2. **Treating a link error as a compile error.** Undefined references mean declarations outran definitions — the fix is objects on the link line, not edits to the calling code.
3. **Running crash programmes bare.** Every deliberate crash here ran under `timeout`; a hang or a core-spamming loop without it turns an experiment into a cleanup chore.
4. **Tracing to `stdout`.** The abort discarded the buffered total line; the `stderr` trace survived. Diagnostics meant to survive a crash do not go through `stdout`.
## Common pitfalls and traps: continued
<!-- bite: 2bc9afc6-ec13-4270-8924-9c7d9efba9bf -->

5. **Leaving the trace in.** A `printf` added to find a bug and kept afterwards narrates in production, perturbs timing, and buries real output. Trace, fix, delete the trace.
6. **Shipping asserts as guards.** Under `-DNDEBUG` the wrong-total programme exited $0$ with the wrong answer. Asserts are tripwires for development builds; correctness checks that must hold always are written out in full.
7. **Inventing tool output.** A sanitizer or Valgrind report quoted from imagination reads as a measurement. If the tool cannot link or is absent, the lesson quotes the linker instead — as this one does, three lines, trimmed.

## Check your understanding
<!-- bite: 5dfca627-f1de-472e-b7c2-94cb95349412 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5b94cde2" -->
   A build prints `undefined reference to 'stack_create'` and exits $1$. Which stage failed, and what is the first fix to try?

   - [ ] Compile stage — add a declaration to the header
   - [x] Link stage — give the linker the object that defines `stack_create` (`stack.o`)
   - [ ] Run stage — attach `gdb` and set a breakpoint

   <details><summary>Answer</summary>

   Link stage. `main.c` compiled because the header declares the functions; the linker needs `stack.o` on the line to satisfy the symbols. Recompiling the caller changes nothing.

   </details>

2. <!-- q: exact id="5dfd9fdc" answer="11" -->
   The empty-pop crash under `timeout` reports `exit:139`. The convention is $128$ plus the signal number. Type the signal number.

   <details><summary>Answer</summary>

   $11$: $139 - 128 = 11$, segmentation fault — the dereference of `data[SIZE_MAX]` through a null base in `pop_buggy`.

   </details>

3. <!-- q: gap id="5fbf2d41" answers="stderr" -->
   The wrong-total trace writes to ___, which is why two pop lines reached the terminal even after `assert` aborted the process.

   <details><summary>Answer</summary>

   `stderr`. The `total` line on `stdout` was buffered and discarded by the abort; the unbuffered trace on `stderr` survived to indict the loop condition.

   </details>

4. <!-- q: open id="d115f414" -->
   At the `pop_buggy` breakpoint `print s->len` shows $0$. After one `next`, what does it show, and what single line of [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s `stack_pop` prevents that value?

   <details><summary>Answer</summary>

   Model answer: $18446744073709551615$, `SIZE_MAX` — the unsigned wrap of `len--` below zero. The guard `if (!s || !out || s->len == 0) return -1;`, tested before the decrement, refuses the empty pop so the wrap never happens.

   </details>

5. <!-- q: mcq id="d1e251fc" -->
   `wrong_check` is rebuilt with `-DNDEBUG`. What changes?

   - [ ] The loop condition fixes itself
   - [x] The assert vanishes; the wrong $4300$ total prints and the programme exits $0$
   - [ ] The trace moves from `stderr` to `stdout`

   <details><summary>Answer</summary>

   The second. `NDEBUG` erases `assert`, and with it the only loud failure — recorded run: `total 4300 cents len left 1`, exit $0$. Guards that must always hold are written explicitly, never as asserts.

   </details>

6. <!-- q: exact id="d5f42423" answer="4300" -->
   The trace shows pops of $1800$ and $2500$ cents, then the loop stops with one bill left. Type the total the programme computed, in cents.

   <details><summary>Answer</summary>

   $4300$: $1800 + 2500 = 4300$, and the un-popped $3000$ at the bottom is exactly the $7300 - 4300$ the assert was guarding.

   </details>

## Check your understanding: worked problems
<!-- bite: 0c955486-bc18-4526-a9d3-8626e50ad9a1 -->

1. <!-- q: gap id="d6039536" answers="7300" -->
   After the fix (`stack_len(s) > 0`), the trace pops $1800$, $2500$ and $3000$. The asserted total is ___ cents.

   <details><summary>Answer</summary>

   $7300$: $1800 + 2500 + 3000 = 7300$, with `len left 0` — the condition that was stopping one pop early now runs the stack empty.

   </details>

2. <!-- q: exact id="df300c12" answer="18446744073709551615" -->
   In the `gdb` batch session, `s->len` is $0$ at the breakpoint. One `next` executes `s->len--` on that `size_t`. Type the value `print s->len` then shows.

   <details><summary>Answer</summary>

   $18446744073709551615$: unsigned wrap below zero gives `SIZE_MAX`, the recorded `$3` value — and the subscript `s->data[s->len]` dereferenced on the next line.

   </details>

3. <!-- q: mcq id="e3c13c9f" -->
   `gcc -fanalyzer` on the double-free programme printed two warnings naming line $6$. Which call does `double-‘free’` blame?

   - [ ] The `malloc` that allocated `p`
   - [x] The second `free(p)` — the first at line $5$ was already recorded
   - [ ] The `return 0` after both frees

   <details><summary>Answer</summary>

   The second `free(p)`. The analyzer's path runs allocation (line $3$), first free (line $5$), second free (line $6$) — and the run agreed: double free detected, exit $134$ under `timeout`.

   </details>

4. <!-- q: open id="e784ae1f" -->
   A teammate pastes a polished AddressSanitizer report into the project notes from a tutorial. What do you check before believing it, citing this lesson's evidence?

   <details><summary>Answer</summary>

   Model answer: whether the recording machine can link a sanitizer build at all — here it cannot, failing with `cannot find /usr/lib64/libasan.so.8.0.0` (and `libubsan`) and `collect2: error`, quoted in this lesson. A report from a machine that was never run is illustrative text, not a measurement; rerun the build here and quote the linker, or produce the report on a machine where it links.

   </details>

## Practice — independent task
<!-- bite: 9aafad60-93ff-4b0c-8244-6ce2ad74fd88 -->

In a scratch copy of `menu/` and the scratch programmes above:

1. Reproduce both worked-example-4 failures from the printed edits, quoting each first diagnostic line in your notes.
2. Write your own two-line `gdb` batch script (breakpoint, two prints, `bt`) for `crash_check.c` and record your predicted lengths before running.
3. Rebuild `wrong_check.c` under `-DNDEBUG`, record the $4300$ exit-$0$ run, then apply the fix and delete the trace.
4. Compile `dfree_fa.c` with `-fanalyzer`, quote both warning lines, and run the binary only under `timeout`.
5. Attempt the sanitizer build of any one programme above. If the libraries are missing, quote the linker error in your notes instead of any report.

**Done when** all four stages have been reproduced and named with real quoted output, your batch session predicted both lengths correctly, the fixed programme prints $7300$ trace-free, and your sanitizer attempt ends in real quoted output — a report or a linker error, not a paraphrase.

## Your project so far
<!-- bite: 7668d59d-64be-4950-9aa6-31fd5be7c061 -->

```text
menu/
├── CMakeLists.txt          ← lesson 13: prices and stack libraries, menu and test_stack executables, extensions off
├── Makefile                ← lesson 13: pattern rule, -MMD -MP deps, phony all/clean/test
├── include/
│   └── menu/
│       ├── prices.h          ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
│       └── stack.h           ← lesson 12: opaque Stack with the five stack functions
├── src/
│   ├── main.c                ← lesson 12: bills pushed, popped 1800 2500 3000, both totals 7300
│   ├── prices.c              ← lesson 05: definitions at exact widths; static helper total_of in int64_t
│   └── stack.c               ← lesson 12: struct Stack defined here only; static grow doubles from 8
├── tests/
│   └── test_stack.c          ← lesson 12: plain main, assert-driven, prints ok
└── third_party/              ← empty: vendored code lands here when a build needs it
```

The kept programme is unchanged from [[languages/04-c/13-build-systems|lesson 13]] — every breakage in this lesson happened in scratch copies (`crash_check.c`, `wrong_check.c`, `warn_check.c`, `warn_fixed.c`, `dfree_fa.c`, and the wounded `menu/` copy), which are experiments, not project files. The conversion of the C subject's lessons is complete at this point: the beast-tier work that follows this thread — a capstone assembling the whole subject and an interview bank — is named in "Before moving on", and neither exists yet.

## Tradeoffs, limits and extensions
<!-- bite: 53d45613-9083-4da1-b611-ce9d5d8cd685 -->

The evidence budget of this lesson is uneven by machine, and says so: `gdb` batch diagnosis and `gcc -fanalyzer` are measured (a wrapped length, two frame lines, a double-free path); warnings are measured; `printf` tracing is measured. Sanitizers, Valgrind, `perf`, clang-tidy, `bear`, and libFuzzer are absent or unlinkable here, so everything under their names is a labelled fragment whose commands are right and whose outputs are unclaimed — leak evidence remains [[languages/04-c/08-memory-management|lesson 08]]'s counting harness. Dynamic tools only find bugs on executed paths; static analysis reaches further and still reported nothing on the warning programme. Optimisation-level caveats apply to step-through debugging itself: the figures here were taken at `-O0` with `-g` because at `-O2` the mapping from machine code back to lines thins out. Concurrency tooling (threads, data-race detectors), signals, embedded targets, and newer language revisions remain named gaps. What follows this conversion in the languages thread is the beast-tier phase — a capstone project and a C interview bank — and the honest starting point is that no C capstone and no C interview bank exist in this vault yet: the project ideas live in [[languages/projects|Projects]], and the interview bank is an owed artefact, not a finished one.

## Before moving on
<!-- bite: 481b8279-8cbf-437e-96be-5b4b72048b83 -->

The menu programme can now fail in four named ways and be diagnosed in each: the first diagnostic names the compile error, the symbol list names the missing object, one batch session names the wrapped length, and a `stderr` trace names the bill the loop forgot. That closes the lesson-by-lesson conversion of the C subject.

**Next:** the beast-tier phase for C — a capstone that assembles the whole subject into one independent build, and a C interview bank. Both are still to be written; the project ideas they draw on are collected in [[languages/projects|Projects]], and until that bank exists, the honest statement is that C has no interview bank in this vault yet.

## Related
<!-- bite: f9926942-9123-4576-b30a-99f2322c4b18 -->

- [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]] — what these tools detect
- [[languages/04-c/08-memory-management|Memory Management]] — the bug classes
- [[languages/04-c/13-build-systems|Build Systems]] — wiring the flags in
- [[devops/05-ci-cd/08-ci-pipelines|CI Pipelines]] — where sanitizers belong
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 12c15326-ee24-472c-9e57-dbce029fcb24 -->

- **Run-verified:** `gdb` (GNU gdb 18.1) driven in batch mode on `crash_check.c` (`-g -O0`): breakpoint `len` $0$, cap $0$, one `next`, `len` $18446744073709551615$, frames `pop_buggy` line $13$ and `main` line $20$, addresses trimmed; the same binary under `timeout` exited $139$ (signal $11$), and `coredumpctl list` recorded its SIGSEGV `present`. `gcc -fanalyzer` on `dfree_fa.c`: both warnings quoted trimmed, event diagram summarised in one note line; the compiled binary under `timeout` aborted $134$ with `free(): double free detected in tcache 2`; a null-dereference probe drew the quoted `-Wanalyzer-null-dereference` warning. Warnings: `warn_check.c` under the full flag set printed the three quoted warnings and ran (`beans whole=3 bump=5`); `warn_fixed.c` printed none (`bump=6`). Wrong output: `wrong_check.c` trace on `stderr`, assert abort $134$ with the `stdout` total line lost; under `-DNDEBUG` it printed `total 4300 cents len left 1` and exited $0$; fixed to `> 0` it printed $7300$ with `len left 0`. Compile/link stage: missing-semicolon error and omitted-`stack.o` undefined references reproduced from scratch edits during writing (worked example 4's commands are the learner-side edits they came from) and quoted trimmed. Toolchain verdicts, checked once each: `gdb` present, `valgrind`/`clang`/`perf`/`cppcheck`/`bear`/`scan-build`/`clang-format` absent; sanitizer builds fail to link (`libasan.so.8.0.0`/`libubsan.so.1.0.0` missing, quoted trimmed).
- **Corrections to the source material, verified by running it:** the sample AddressSanitizer and Valgrind report blocks the source printed as output were never produced on this machine — sanitizer builds do not link and Valgrind is absent — so no sanitizer or Valgrind report is quoted anywhere; those blocks are removed, not relabelled, and the tools' material stands as labelled fragments with the real linker failure quoted once. The `gdb` command table is now labelled reference material, with only the batch session (and core-dump presence) claimed as driven. The profiling and editor-tooling commands are fragments here (`perf`, `bear`, `clangd`, `clang-format` absent); the `compile_commands.json` claim rests on [[languages/04-c/13-build-systems|lesson 13]]'s recorded CMake generation. Leak evidence remains [[languages/04-c/08-memory-management|lesson 08]]'s counting harness, as it was in batches 1–2.
- **Level:** Intermediate → Advanced. **Covers:** In a language with no safety net, the tooling *is* the safety net. This is the note that most changes whether your C works. `[reference]` material, run-verified as above; the C subject's lesson conversion is complete here, and its capstone and interview bank do not exist yet.
