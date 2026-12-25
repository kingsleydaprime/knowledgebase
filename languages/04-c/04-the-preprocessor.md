---
id: 28f1282d-3bc8-4e58-931d-55631e911bb5
---

# The Preprocessor

**The preprocessor is the first stage: a text program that pastes files, replaces macros and drops code before compiling.**

## Before you start
<!-- bite: 64104315-7309-49c4-b234-625bae4abbdb -->

You need [[languages/04-c/03-headers-and-the-translation-unit|lesson 03]]'s three-file `menu/`: `prices.h`, `prices.c` and a `main.c` calling them, linked from two object files. You should be able to run `gcc -E` from [[languages/04-c/02-the-compilation-model|lesson 02]] and say which stage it stops at. This lesson gives that stage its own name and its own traps.

After this lesson you will be able to:

1. Write object-like and function-like macros with the parentheses rules that make them safe, and say why no parentheses rule fixes double evaluation.
2. Use conditional compilation deliberately — debug lines behind a macro, platform branches behind predefined names — with `gcc -E` showing what survived.
3. Stringify and token-paste with `#` and `##`, including the two-level expansion trick and the X-macro list pattern.
4. Say when to refuse a macro outright and write a `static inline` function or a `const`/`enum` instead.

## What the preprocessor is
<!-- bite: 0ca2cc91-75fc-4721-af0d-baa5b26db3e9 -->

[[languages/04-c/03-headers-and-the-translation-unit|Lesson 03]] explained that a header works because `#include` pastes it into the translation unit. Pasted by what? By a program that runs before the compiler, reads lines beginning with `#`, and hands transformed text on — a program with no idea what C is. That is the preprocessor, and this lesson is about living with it: the macros it substitutes, the conditions it honours, and the four traps that follow directly from the fact that it works on text, not meaning. The `menu/` programme gains a value-added tax macro and a debug line this lesson, and every trap is run, not just described.

## Think of it like this
<!-- bite: 2929483d-1130-4f76-93ec-0753a9934bd0 -->

Think of a photocopier with a very literal assistant. You hand over a stack of pages. The assistant pastes in any pages you stapled in by reference, swaps every occurrence of a nickname for the full name on your list, and throws away whole pages you marked "only for weekends". The assistant never reads the pages. It cannot tell a recipe from a poem; it only follows the marks.

**Where the analogy stops working.** A photocopied page keeps its wording, but macro substitution keeps nothing else either — no types, no scope, no record of what was substituted. The compiler receives the photocopy, not the original with notes. That is why a macro can break code it has never heard of, in a file it was never meant for: the assistant pastes your nickname everywhere, including over a variable that happened to share the name.

## Where we stopped
<!-- bite: a57aeb6c-8066-4431-955c-8ac427492f07 -->

`menu/` holds `prices.h`, `prices.c` and `main.c`: four price functions declared in the header, defined once each, called through prototypes, linked from two object files, printing a $7300$ cent total. This lesson rewrites `main.c` with a `VAT_CENTS` function-like macro, parenthesised the safe way, and a debug line behind `#ifdef MENU_DEBUG` — then runs the traps as standalone programmes so the failures are observed, not asserted.

## Terms used in this lesson
<!-- bite: cb5bda1f-27d5-494e-a16c-e60bd7e19bb0 -->

1. **Preprocessor directive**: A line beginning with `#` that the preprocessor acts on: `#include`, `#define`, `#ifdef`, `#pragma`. Directives are not C statements; the compiler never sees them (it sees their results).
2. **Object-like macro**: A macro replaced by fixed text with no arguments: `#define MAX_BUFFER 1024` replaces every token `MAX_BUFFER` with `1024`.
3. **Function-like macro**: A macro taking arguments in parentheses: `#define SQUARE(x) ((x) * (x))`. Each argument's text is substituted wherever the parameter appears, as many times as it appears.
4. **Expansion**: The text a macro or include becomes after substitution. `gcc -E` prints the fully expanded translation unit: the expansion is the truth about what the compiler receives.
5. **Conditional compilation**: Keeping or dropping whole regions by directives — `#if`, `#ifdef`, `#elif`, `#else`, `#endif` — before compilation. Dropped text never reaches the compiler.
## Terms used in this lesson: continued
<!-- bite: 1a3b3361-9b96-4e74-bff7-400b73e56f90 -->

6. **Stringification**: The `#` operator in a macro body, turning an argument's text into a string literal: `#define STR(x) #x` makes `STR(hello)` expand to `"hello"`.
7. **Token pasting**: The `##` operator, joining two tokens into one: `#define CONCAT(a, b) a ## b` makes `CONCAT(my_, var)` expand to `my_var`.
8. **Predefined macro**: A name the compiler defines for you: `__FILE__`, `__LINE__`, `__func__`, `__STDC_VERSION__`, and command-line ones such as `__linux__` on Linux.

## What it is
<!-- bite: 0dcf45de-23cd-4b98-abd5-7b0cdc91eafb -->

The preprocessor is a **separate program** that transforms text. It doesn't parse C, doesn't know about types or scope, and has no idea what a function is. It handles lines starting with `#`, does substitution, and hands the result to the compiler.

```bash
gcc -E main.c | less        # see exactly what the compiler will actually receive
```

Run that once on a real file. It's the fastest way to stop being confused by macros.

## `#include`
<!-- bite: a3a133f2-89fa-4b06-b670-68590220fbdd -->

```c
#include <stdio.h>     // search system include paths (/usr/include, then -I paths)
#include "myheader.h"  // search the current directory first, then system paths
```

Literally pastes the file's contents at that point. Covered in [[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]].

## `#define`
<!-- bite: 8084932a-a8b6-4c21-a2cf-22243ea0fbe2 -->

### Object-like macros

```c
#define MAX_BUFFER 1024
#define PI 3.14159265358979
#define DEBUG_MODE
```

Every occurrence of the token is replaced. `MAX_BUFFER` has no type, occupies no memory, and doesn't exist by the time the compiler runs.

**Prefer `const` or `enum` for constants:**

```c
#define MAX 1024              // no type, invisible to the debugger
const int max = 1024;         // typed, scoped, debuggable
enum { MAX = 1024 };          // typed, and usable as an array size / case label
```

`const int` can't be used as an array size in C89 or as a `case` label ever, which is why the `enum` trick exists. In C23, `constexpr` finally fixes this properly.

## `#define`: function-like macros, and the enum trick run
<!-- bite: fe3ef267-3754-441e-a5c1-a862ffd66abe -->

```c
#define SQUARE(x) ((x) * (x))
#define MAX(a, b) ((a) > (b) ? (a) : (b))
```

Note the parentheses. They are not decorative.

The enum trick is run-verified: `enum { MAX_DISHES = 3 };` followed by `int prices[MAX_DISHES] = {3000, 2500, 1800};` compiled clean and printed the array size and last element, `3 1800`. The `const` version at file scope could not: gcc rejected `int prices[MAX_DISHES] = {...}` with a file-scope `const int` size as `error: variably modified 'prices' at file scope`, because a `const int` is not a constant expression in C — unlike the enum constant, which is. A local `const int n = 3;` also cannot label a `case`; the enum constant can, and the run printed `three`. Prefer `const` where a typed, scoped value is what you want; reach for `enum` where the language demands a compile-time constant.

## The four macro traps
<!-- bite: 5ab44d86-a145-4307-9407-9a6945a21a74 -->

**1. Missing parentheses around the whole body**

```c
#define SQUARE(x) x * x
SQUARE(2 + 3)       // expands to: 2 + 3 * 2 + 3  →  11, not 25
```

**2. Missing parentheses around each parameter**

```c
#define DOUBLE(x) (x * 2)
DOUBLE(3 + 1)       // (3 + 1 * 2) → 5, not 8
```

Rule: **wrap the whole body in parentheses, and wrap every parameter.**

```c
#define SQUARE(x) ((x) * (x))
```

Worked examples 1 and 2 run both traps, the fix, and the resulting `gcc -E` line.

## The four macro traps: double evaluation and the dangling if
<!-- bite: d204c449-c8c7-43bd-aa48-958e2746e81e -->

**3. Double evaluation** — the trap parentheses don't fix

```c
#define MAX(a, b) ((a) > (b) ? (a) : (b))

MAX(i++, j++)          // one of them increments TWICE
MAX(expensive(), 5)    // expensive() may run twice
```

The argument text is substituted, so it appears — and executes — wherever the parameter appears. There's no way to fix this within the macro. It's the single strongest argument for using functions instead. Worked example 1 runs it: `MAX(i++, j++)` leaves `i` at $11$ and `j` at $22$ — `j` incremented twice, once in the comparison and once as the chosen branch.

## The four macro traps: the dangling if
<!-- bite: 7586a7b0-9e77-4506-8c70-21c978273bf3 -->

**4. Multi-statement macros and dangling `if`**

```c
#define SWAP(a, b) int t = a; a = b; b = t;

if (x) SWAP(p, q);     // only the FIRST statement is inside the if
```

That form — a declaration first — is not even a statement gcc accepts after `if` without braces: the run failed with `error: expected expression before 'int'`, after warning `macro expands to multiple statements` with the note `some parts of macro expansion are not guarded by this 'if' clause`. With a predeclared `t`, the same shape runs and shows the guard leaking: `if (0) SWAP_BAD(p, q);` still executed `p = q;` and `q = t;`, printing `p 2 q 999` for `p = 1, q = 2, t = 999`. The idiom that fixes it:

```c
#define SWAP(a, b) do { int t = (a); (a) = (b); (b) = t; } while (0)
```

`do { ... } while(0)` makes the macro a single statement that still requires a semicolon after it. If you see this in real code, that's why. The guarded version was run: under `if (0)` the values stayed `p 1 q 2`; under `if (!flag)` they swapped to `p 2 q 1`.

## The four macro traps: use a function instead
<!-- bite: 7b1f34f6-16d6-4568-9b1f-54afb065a53b -->

> **Use a function unless you genuinely can't.** `static inline` gives you the performance with none of these problems, and it type-checks. Reach for a macro when you need type-genericity, token pasting, stringification, or conditional compilation — not to avoid a function call.

## The four macro traps: the swap, run
<!-- bite: daae81cd-30b7-42c7-acdf-66f51625bda2 -->

The two programmes behind the trap 4 paragraphs, printed whole so you can run both. First the bad form, with `t` predeclared so it parses (the declaration-first form quoted above does not). Save as `swap_bad_check.c`:

```c
#include <stdio.h>
#define SWAP_BAD(a, b) t = (a); (a) = (b); (b) = t;
int main(void) {
    int p = 1, q = 2, t = 999;
    if (0) SWAP_BAD(p, q);
    printf("p %d q %d t %d\n", p, q, t);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra swap_bad_check.c -o swap_bad_check && ./swap_bad_check
```

```text
p 2 q 999 t 999
```

gcc also warned, trimmed: `warning: macro expands to multiple statements [-Wmultistatement-macros]`, with the note `some parts of macro expansion are not guarded by this 'if' clause`. Only `t = (a)` sat under the `if (0)`; `p = q` and `q = t` ran anyway, which is how `p` became $2$ and `q` became $999$.

## The four macro traps: the swap, fixed and run
<!-- bite: b5e737ca-f1b4-46ef-8549-5a3dabd352eb -->

The `do { } while (0)` form as a complete programme. Save as `swap_good_check.c`:

```c
#include <stdio.h>
#define SWAP(a, b) do { int t = (a); (a) = (b); (b) = t; } while (0)
int main(void) {
    int p = 1, q = 2;
    int flag = 0;
    if (flag) SWAP(p, q);
    printf("after if0 good swap p %d q %d\n", p, q);
    if (!flag) SWAP(p, q);
    printf("after if1 good swap p %d q %d\n", p, q);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra swap_good_check.c -o swap_good_check && ./swap_good_check
```

```text
after if0 good swap p 1 q 2
after if1 good swap p 2 q 1
```

Under `if (0)` nothing changed; under `if (!flag)` the swap happened. Single statement, guard complete.

## Step 1: the menu programme gains VAT, safely
<!-- bite: 000c107c-15aa-405a-8640-eac75fb1f479 -->

Replace `menu/main.c`. The macro is function-like with every parameter and the whole body parenthesised, and the debug line sits behind `#ifdef` with the line number the preprocessor itself supplies:

```c
#include <stdio.h>
#include "prices.h"

#define VAT_CENTS(price) (((price) * 75) / 1000)

int main(void) {
    int price = jollof_price_cents();
    printf("jollof: %d cents\n", price);
    printf("vat: %d cents\n", VAT_CENTS(price));
    printf("total: %d cents\n", menu_total_cents());
#ifdef MENU_DEBUG
    printf("debug build: %s:%d in %s\n", __FILE__, __LINE__, __func__);
#endif
    return 0;
}
```

Build it from `prices.o` as before, normally and then with the debug macro defined from the command line:

```bash
gcc -std=c17 -Wall -Wextra -c prices.c -o prices.o
gcc -std=c17 -Wall -Wextra main.c prices.o -o menu && ./menu
gcc -std=c17 -Wall -Wextra -DMENU_DEBUG main.c prices.o -o menu && ./menu
```

## Step 1: what the two builds printed
<!-- bite: ec340fcf-6290-4f7d-a9c5-a43414bf3407 -->

```text
jollof: 3000 cents
vat: 225 cents
total: 7300 cents
jollof: 3000 cents
vat: 225 cents
total: 7300 cents
debug build: main.c:12 in main
```

The normal build never contains the debug `printf` — preprocessing dropped it. The `-DMENU_DEBUG` build kept it, and `__LINE__` reported the line the listing actually puts it on.

**Done when** both builds run clean and only the second prints the debug line, ending `main.c:12 in main` for the listing as printed.

## Conditional compilation
<!-- bite: f32490ba-1c81-42e0-b5da-f0ee9c516d5f -->

```c
#ifdef DEBUG
    printf("x = %d\n", x);
#endif

#ifndef NDEBUG
    /* assert-style checks */
#endif

#if defined(__linux__)
    #include <sys/epoll.h>
#elif defined(__APPLE__)
    #include <sys/event.h>
#elif defined(_WIN32)
    #include <windows.h>
#else
    #error "unsupported platform"
#endif

#if VERSION >= 2
#endif
```

## Conditional compilation: define it on the command line
<!-- bite: aede6eb9-9bc7-4c70-b930-16ce7d52967c -->

```bash
gcc -DDEBUG main.c            # define DEBUG from the command line
gcc -DVERSION=3 main.c
gcc -DNDEBUG main.c           # disables assert()
```

This is C's portability mechanism, and it's how one codebase targets Linux, macOS, Windows and an embedded board. It's also how codebases become unreadable — deeply nested `#ifdef`s produce code where no single configuration is visible on the page.

## Conditional compilation: keep it in one layer
<!-- bite: fb1f3502-4114-40c7-af3a-3a7a74f6f826 -->

**The discipline that keeps it sane:** push platform differences behind a common interface in a few files rather than scattering `#ifdef` through business logic.

```c
// platform.h  — one clean interface
int platform_poll(int fd, int timeout_ms);

// platform_linux.c, platform_macos.c — the #ifdefs live here, or in the build
```

## Conditional compilation: predefined macros and a logging macro
<!-- bite: 09cfe16b-6a9f-4715-ad15-bed63c289d79 -->

Common predefined macros:

```c
__FILE__      // current filename       __LINE__      // current line number
__DATE__      // compile date            __TIME__      // compile time
__func__      // enclosing function name (C99; technically not a macro)
__STDC_VERSION__   // 201112L for C11, 201710L for C17
```

## Conditional compilation: a logging macro, run
<!-- bite: 14e97c2b-2637-460c-ba9c-8579bd233115 -->

These make a logging macro genuinely useful. Save as `log_check.c` and run it — the `LOG` call sits on line $7$ of the listing as printed, and the macro's own line number reporting proves it:

```c
#include <stdio.h>
#include <errno.h>
#include <string.h>

#define LOG(fmt, ...) fprintf(stderr, "[%s:%d %s] " fmt "\n", __FILE__, __LINE__, __func__, ##__VA_ARGS__)
int main(void) {
    LOG("connection failed: %s", strerror(ENOENT));
    printf("std version %ld\n", (long)__STDC_VERSION__);
    return 0;
}
```

```text
[log_check.c:7 main] connection failed: No such file or directory
std version 201710
```

`__VA_ARGS__` is variadic macro arguments; `##__VA_ARGS__` is a GCC/Clang extension that eats the trailing comma when there are no variadic arguments. C23 standardises this as `__VA_OPT__`.

## Conditional compilation: a macro redefined
<!-- bite: a5ce78f6-94ef-4d70-a03b-25c2a610ba5c -->

One warning from the run: if you define `VERSION` in the source and also pass `-DVERSION=3`, gcc warns `'VERSION' redefined` and the source definition wins — guard command-line macros with `#ifndef`, as worked example 3 does.

## Stringify and paste
<!-- bite: b6b0c3f1-9408-42af-944f-0ad452edf1c4 -->

```c
#define STR(x) #x                 // # turns the argument into a string literal
#define XSTR(x) STR(x)            // the two-level trick, so macros get expanded first
#define CONCAT(a, b) a ## b       // ## pastes tokens together

STR(hello)          // "hello"
STR(MAX_BUFFER)     // "MAX_BUFFER"   ← not expanded!
XSTR(MAX_BUFFER)    // "1024"         ← expanded, then stringified
CONCAT(my_, var)    // my_var
```

The two-level `XSTR` idiom exists because `#` and `##` suppress expansion of their operands. It's obscure and you'll need it exactly when you're stringifying a macro value. Worked example 4 runs all four lines and prints them.

## Stringify and paste: the X-macro list
<!-- bite: da387c0f-a73c-4196-b8ed-40f703401129 -->

Token pasting powers the X-macro pattern, which is C's answer to code generation:

```c
#define COLORS  X(RED) X(GREEN) X(BLUE)

#define X(name) name,
enum Color { COLORS };                       // RED, GREEN, BLUE,
#undef X

#define X(name) #name,
const char *color_names[] = { COLORS };      // "RED", "GREEN", "BLUE",
#undef X
```

One list, and the enum and its names can't drift apart. Ugly, effective, and still the standard trick — it's what you use where Rust would use a `derive` macro. Worked example 4 runs the dish version of this pattern.

## `#pragma`
<!-- bite: 4088e22b-7954-4801-bee6-e9b17ed6f432 -->

```c
#pragma once                    // include guard
#pragma pack(1)                 // no struct padding → 08-structs-unions-and-layout
#pragma GCC diagnostic ignored "-Wunused-variable"
```

Compiler-specific directives. `#pragma once` is the only one you'll use routinely.

## Why this is C's weakest feature
<!-- bite: d68af920-8602-4785-9d06-5069b7d6d156 -->

The preprocessor operates on **tokens, not syntax**. It has no notion of scope, type, or the surrounding code. Consequences:

- **Macros ignore scope.** `#define max 10` breaks every variable named `max` in every file that includes you. This is why macro names are `SCREAMING_CASE` — a naming convention doing a language's job.
- **Debuggers see the expansion, not your macro.** Stepping through macro-heavy code is unpleasant.
- **Errors point at the expansion**, often somewhere baffling.
- **No type checking.** A macro will happily produce garbage for the wrong type.

## Why this is C's weakest feature: read the message, not the macro
<!-- bite: 698fa774-acd6-4594-8686-eccba6b56434 -->

Every later language replaced it: [[languages/03-rust/17-macros|Rust's macros]] operate on the AST, are hygienic (they can't capture your variables), and are type-checked after expansion. C++ added templates, `constexpr`, and eventually modules to displace three of the preprocessor's four jobs.

Knowing the preprocessor is still necessary, because you'll read a lot of code that leans on it. The practical habit that follows from all four consequences: when macro behaviour surprises you, stop guessing and expand — `gcc -E` shows the exact text the compiler received, which is what worked example 2 does for the traps.

## Practical rules
<!-- bite: 61239ffa-6369-4462-8689-34a2534c2918 -->

1. **`static inline` function over a function-like macro**, always, unless you need type-genericity or token tricks.
2. **Parenthesise the body and every parameter** when you must write one.
3. **`do { } while (0)`** for multi-statement macros.
4. **`const` or `enum` over `#define`** for constants.
5. **Confine `#ifdef` to a platform layer.** Don't scatter it.
6. **`gcc -E` when confused.** The expansion is the truth.

## Worked example 1: traps 1, 2 and 3, run
<!-- bite: ad2d779f-1cbc-4626-8334-0cf6eb8db4ab -->

Save as `macro_traps.c` and run it. Three traps in one programme, each printed beside its fixed version where one exists:

```c
#include <stdio.h>
#define SQUARE_BAD(x) x * x
#define SQUARE(x) ((x) * (x))
#define DOUBLE_BAD(x) (x * 2)
#define MAX(a, b) ((a) > (b) ? (a) : (b))
int main(void) {
    int i = 10, j = 20;
    int r = MAX(i++, j++);
    printf("bad square %d good square %d bad double %d\n", SQUARE_BAD(2 + 3), SQUARE(2 + 3), DOUBLE_BAD(3 + 1));
    printf("MAX result %d i %d j %d\n", r, i, j);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra macro_traps.c -o macro_traps && ./macro_traps
```

## Worked example 1: the trace
<!-- bite: ebd6c73c-f7d2-48dc-94ae-5122f5696ebc -->

```text
bad square 11 good square 25 bad double 5
MAX result 21 i 11 j 22
```

One trap at a time: `SQUARE_BAD(2 + 3)` expanded to `2 + 3 * 2 + 3`, which precedence reads as $2 + (3 \times 2) + 3 = 11$; the parenthesised `SQUARE` gave $25$. `DOUBLE_BAD(3 + 1)` expanded to `(3 + 1 * 2)`, which reads as $3 + (1 \times 2) = 5$, not $8$. Then `MAX(i++, j++)` with `i = 10, j = 20`: the comparison `i++ > j++` evaluates both once ($10 > 20$, false; `i` becomes $11$, `j` becomes $21$), the false branch evaluates `j++` again ($j$ becomes $22$, result $21$). Parentheses fixed traps 1 and 2. Nothing fixes trap 3 inside a macro — the argument text simply appears twice.

## Worked example 2: the expansion, from gcc -E itself
<!-- bite: a6f9f822-4243-4c94-bff5-880cdb968da0 -->

Run on the same `macro_traps.c`. The preprocessor's output, one line pulled from the preprocessed text exactly as the recording machine printed it:

```bash
gcc -std=c17 -E macro_traps.c | grep 'bad square'
```

```text
printf("bad square %d good square %d bad double %d\n", 2 + 3 * 2 + 3, ((2 + 3) * (2 + 3)), (3 + 1 * 2));
```

Before: your three macro calls. After: bare arithmetic with the arguments spliced in — the bad square unguarded, the good square carrying its parentheses with it, the bad double guarded only around the whole `(x * 2)`, which is why its parameter's `+` binds outside the `*`. This line is the whole of traps 1 and 2, visible.

## Seeing macro expansion
<!-- bite: 03bb19e7-1f25-421e-940b-739d7d6fcb6d -->

The same three expansions from real `gcc -E` output, pictured before and after:

![Macro expansion before and after from the real preprocessed run: the unparenthesised square of 2 plus 3 expands to 2 plus 3 times 2 plus 3 and reads as 11, the parenthesised square of 2 plus 3 expands to the bracketed product and reads as 25, and the unguarded double of 3 plus 1 expands inside one pair of brackets and reads as 5 instead of 8](images/c-macro-expansion.svg)

## Worked example 3: conditional compilation, three builds
<!-- bite: a22f4eb0-17e9-44c6-a0af-f0963826337b -->

Save as `cond_check.c`. `VERSION` is guarded so a command-line definition is honoured instead of redefined:

```c
#include <stdio.h>
#ifndef VERSION
#define VERSION 1
#endif
int main(void) {
#if defined(MENU_DEBUG)
    printf("debug on\n");
#else
    printf("debug off\n");
#endif
#if VERSION >= 2
    printf("version 2+\n");
#else
    printf("version 1\n");
#endif
#if defined(__linux__)
    printf("linux branch\n");
#elif defined(__APPLE__)
    printf("apple branch\n");
#else
    printf("other branch\n");
#endif
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra cond_check.c -o cond_check && ./cond_check
gcc -std=c17 -Wall -Wextra -DMENU_DEBUG cond_check.c -o cond_check && ./cond_check
gcc -std=c17 -Wall -Wextra -DVERSION=3 cond_check.c -o cond_check && ./cond_check
```

## Worked example 3: the trace
<!-- bite: c00fd037-8188-47ac-8e06-9eaaa95a233a -->

Three builds, three outputs, one source:

```text
debug off        (default)
version 1
linux branch
debug on         (-DMENU_DEBUG)
version 1
linux branch
debug off        (-DVERSION=3)
version 2+
linux branch
```

Each build's preprocessor kept a different subset of the same file and dropped the rest before compiling — the compiler only ever saw one branch per `#if`. The platform selector is the same mechanism with compiler-defined macros: on a machine with neither `__linux__` nor `__APPLE__` defined, the `#else` branch's `#error "unsupported platform"` fires instead, and the run that forced exactly that (both macros undefined with `-U`) failed with `error: #error "unsupported platform"` — an intentional-failure diagnostic, real and trimmed. That is the point of `#error`: a configuration the codebase refuses to compile, stated in the preprocessor because only the preprocessor runs early enough to refuse it.

## Worked example 4: stringify, paste, and the X-macro menu list
<!-- bite: 283d4fd3-a52a-4664-a645-8fbe7f6307ec -->

Save as `stringify_check.c`. The cast of the Stringify bite — `STR`, `XSTR`, `CONCAT` — plus the dish list as an X-macro, all in one programme:

```c
#include <stdio.h>
#define STR(x) #x
#define XSTR(x) STR(x)
#define MAX_BUFFER 1024
#define CONCAT(a, b) a ## b
#define DISHES X(jollof) X(rice) X(beans)
int main(void) {
    int my_var = 42;
    printf("STR: %s XSTR: %s\n", STR(MAX_BUFFER), XSTR(MAX_BUFFER));
    printf("CONCAT: %d\n", CONCAT(my_, var));
#define X(name) name,
    enum Dish { DISHES };
#undef X
#define X(name) #name,
    const char *dish_names[] = { DISHES };
#undef X
    printf("names: %s %s %s count %d beans enum %d\n", dish_names[0], dish_names[1], dish_names[2], 3, beans);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra stringify_check.c -o stringify_check && ./stringify_check
```

## Worked example 4: the trace
<!-- bite: fea79428-65e7-4bba-b755-932f88ede5fd -->

```text
STR: MAX_BUFFER XSTR: 1024
CONCAT: 42
names: jollof rice beans count 3 beans enum 2
```

One operation at a time: `STR(MAX_BUFFER)` stringifies the argument *before* expansion, so the `#` suppresses the macro and the result is the literal text `MAX_BUFFER`. `XSTR(MAX_BUFFER)` expands through `STR` first, so the macro becomes $1024$ and then stringifies to `"1024"`. `CONCAT(my_, var)` pastes to the identifier `my_var` and reads the variable holding $42$. Then the X-macro: the single `DISHES` list, replayed through three different `X` definitions, produced the enum (`beans` is $2$ — the third enumerator, zero-based) and the names array from the same source tokens, so the two lists cannot drift apart. [[languages/04-c/07-arrays-strings-and-decay|Lesson 07]] will use real strings; here the machinery is the point.

## The C in this lesson
<!-- bite: 5ddfe6b4-7506-4700-97d3-cc4cbc5947c1 -->

1. **Text, not syntax**: the preprocessor substitutes tokens and pastes files; it has no scope, no types and no memory of macros once expanded. `gcc -E` is how you see what it actually did.
2. **Parenthesise everything**: the whole body and every parameter, or precedence rewrites your meaning — traps 1 and 2, visible in one expanded line.
3. **Double evaluation has no macro fix**: any argument named twice in a body runs twice. `MAX(i++, j++)` printed `j` incremented twice; a function would run each argument once.
4. **Conditional compilation as configuration**: `#ifdef` for debug detail, `#if VERSION >= 2` for feature sets, predefined `__linux__`/`__APPLE__` for platforms, `#error` to refuse the rest — each proven by a separate build of one source.
5. **Stringify and paste, two-level**: `#` and `##` suppress expansion of their operands, so `XSTR` exists to expand first and stringify second; the X-macro replays one list into an enum and its names from a single source.

## Common pitfalls and traps
<!-- bite: 2f97ac19-a551-4da7-82c0-7f751a5e118b -->

1. **An unparenthesised macro body.** `x * x` with argument `2 + 3` reads as `2 + 3 * 2 + 3`. The parentheses are the macro.
2. **Unparenthesised parameters.** `(x * 2)` with `3 + 1` reads as `3 + 1 * 2`. Guard the whole body *and* every parameter.
3. **Side-effect arguments in macros.** Arguments are text, substituted per occurrence: `MAX(i++, j++)` increments `j` twice, and `MAX(expensive(), 5)` may call twice. Use a function.
4. **Multi-statement macros without `do { } while (0)`.** Only the first statement sits under an `if`; the rest run unguarded — or, with a declaration first, do not parse at all.
5. **Redefining a command-line macro in the source.** `-DVERSION=3` against a bare `#define VERSION 1` warns `redefined` and the source wins. Guard with `#ifndef`.
## Common pitfalls and traps: continued
<!-- bite: 52e8dcf6-7622-4d93-a20f-ba24dd6e3f76 -->

6. **Constants that need a type or a constant expression.** A `#define` has neither; a file-scope `const int` is not a constant expression either (`variably modified at file scope`). Use `const` for values, `enum` for array sizes and `case` labels.
7. **Stringifying a macro expecting its value.** `STR(MAX_BUFFER)` is `"MAX_BUFFER"`, not `"1024"` — `#` suppresses expansion. Go through `XSTR`.
8. **Scattering `#ifdef` through logic.** Deeply nested conditionals leave no single configuration visible on the page. Push platform differences behind one interface and a few files.

## Check your understanding
<!-- bite: bb8affb0-915f-4636-97a9-ba12da4fdd9e -->

Try each one before you open the answer.

1. <!-- q: mcq id="4bf9933a" -->
   What does the preprocessor know about the code it transforms?

   - [x] Nothing about C syntax, types or scope — it substitutes text on lines starting with `#`
   - [ ] The type of every variable, so macros can be checked
   - [ ] Which functions call which, from the symbol table

   <details><summary>Answer</summary>

   Nothing. It pastes includes, replaces macros and drops conditional text, then hands the result to the compiler — which is why macros ignore scope and break strangers' variables.

   </details>

2. <!-- q: exact id="58097be6" answer="25" -->
   `#define SQUARE(x) ((x) * (x))`. Type the value of `SQUARE(2 + 3)`.

   <details><summary>Answer</summary>

   $25$. The expansion is `((2 + 3) * (2 + 3))`, and each parenthesised argument sums first: $5 \times 5 = 25$.

   </details>

3. <!-- q: gap id="1d5f9c5f" answers="expand" -->
   `STR(MAX_BUFFER)` gives `"MAX_BUFFER"`. To get `"1024"` you must ___ the macro before stringifying, which is what `XSTR` does.

   <details><summary>Answer</summary>

   Expand. `#` suppresses expansion of its operand, so the two-level `XSTR` expands `MAX_BUFFER` to `1024` first and stringifies second.

   </details>

4. <!-- q: mcq id="c3bffab1" -->
   `r = MAX(i++, j++)` with `i = 10, j = 20` and `#define MAX(a, b) ((a) > (b) ? (a) : (b))`. What are `i` and `j` afterwards?

   - [ ] `i` $11$, `j` $21$ — each argument happens once
   - [x] `i` $11$, `j` $22$ — `j` appears in the comparison and in the chosen branch, so it increments twice
   - [ ] `i` $12$, `j` $20$ — the losing argument happens twice

   <details><summary>Answer</summary>

   `i` $11$, `j` $22$. The comparison evaluates both once, then the chosen branch evaluates its argument again. Argument text is substituted per occurrence; there is no macro-level fix.

   </details>

5. <!-- q: open id="595ee39b" -->
   Why does a multi-statement macro end in `do { ... } while (0)`?

   <details><summary>Answer</summary>

   Model answer: it makes the whole macro a single statement, so an `if` guards all of it and a trailing semicolon is required exactly as after any other statement. Without it, only the first expanded statement sits under the `if` — the rest run unguarded, as the bad-swap run printed.

   </details>

6. <!-- q: exact id="c12f4469" answer="enum" -->
   You need a named compile-time constant usable as an array size at file scope and as a `case` label. Type the keyword construct that provides it, since a file-scope `const int` does not.

   <details><summary>Answer</summary>

   `enum`. An enumerator is a constant expression; a `const int` in C is not, which is why the file-scope array was rejected as variably modified.

   </details>

## Check your understanding: worked problems
<!-- bite: 566127c2-b4e6-4719-b103-01ab9e728b7d -->

1. <!-- q: exact id="3a544d85" answer="5" -->
   `#define DOUBLE_BAD(x) (x * 2)`. Type the value of `DOUBLE_BAD(3 + 1)`.

   <details><summary>Answer</summary>

   $5$. The expansion is `(3 + 1 * 2)`: the whole-body parentheses are inside the body `(x * 2)`, but the parameter is unguarded, so `*` binds to the `1` first: $3 + 2 = 5$, not $8$.

   </details>

2. <!-- q: exact id="2dfd5ddd" answer="11" -->
   `#define SQUARE_BAD(x) x * x`. Type the value of `SQUARE_BAD(2 + 3)`.

   <details><summary>Answer</summary>

   $11$. The expansion `2 + 3 * 2 + 3` reads by precedence as $2 + 6 + 3 = 11$ — the missing body parentheses let the argument's `+` escape the multiplication.

   </details>

3. <!-- q: exact id="faa7194c" answer="1024" -->
   With `#define STR(x) #x`, `#define XSTR(x) STR(x)` and `#define MAX_BUFFER 1024`, a programme prints `XSTR(MAX_BUFFER)` as a string. Type the text it prints.

   <details><summary>Answer</summary>

   `1024`. `XSTR` expands its argument first — `MAX_BUFFER` becomes `1024` — and only then does `STR` stringify. The one-level `STR(MAX_BUFFER)` would print `MAX_BUFFER`.

   </details>

4. <!-- q: open id="572c798d" -->
   A build defines `VERSION` as $1$ in the source with a bare `#define VERSION 1`, then compiles with `-DVERSION=3`. The version branch taken is still the $1$ branch. Why, and what is the fix?

   <details><summary>Answer</summary>

   Model answer: gcc warns `'VERSION' redefined` when the source directive meets the command-line definition, and the source definition wins, so the preprocessor still tests $1$. Guarding the source definition with `#ifndef VERSION` leaves an empty slot the command line fills, and `-DVERSION=3` then selects the $2+$ branch — the three-build trace in worked example 3.

   </details>

## Practice — independent task
<!-- bite: b41bdb9c-1313-41ca-91bf-0199920cd0d0 -->

In `menu/` and a scratch folder:

1. In `macro_traps.c`, change the `MAX` line to use fresh variables `a = 5, b = 5`. Predict `a`, `b` and the result before running — watch which branch `5 > 5` chooses, and which argument is evaluated twice. Then run and compare.
2. Write the bad swap with a predeclared `t = 777` and `if (0)`, predict `p` and `q`, run it, and read the `-Wmultistatement-macros` note. Then convert it to the `do { } while (0)` form and re-predict.
3. Run `gcc -E` on your `cond_check` builds with and without `-DMENU_DEBUG`, and grep the preprocessed output for `debug on` in both. State in one sentence what the compiler received in each case.
4. Extend the X-macro dish list with `suya`, and predict the new `suya` enum value and the names line before running `stringify_check.c` again.

**Done when** both predictions in tasks 1 and 2 match the runs, the `gcc -E` greps show the debug text present in exactly one build, and the extended dish list prints `suya` with the enum value you predicted.

## Your project so far
<!-- bite: 80d92fc4-0019-4ec2-a34f-0175a5c29836 -->

```text
menu/
├── main.c                  ← lesson 04: VAT_CENTS macro (fully parenthesised) and a MENU_DEBUG line behind #ifdef
├── prices.h                ← lesson 03: guarded declarations of the four price functions — the interface
└── prices.c                ← lesson 03: definitions, exactly once each; static helper total_of stays private
```

The standalone checks from this lesson (`macro_traps.c`, `cond_check.c`, `stringify_check.c`, `log_check.c`) are scratch experiments, not part of the kept programme.

## Tradeoffs, limits and extensions
<!-- bite: 04954ef7-8b54-421f-acd6-b1c1e2fa5092 -->

The preprocessor earns its keep in exactly three places — including files, configuring builds, and generating parallel lists — and is a liability everywhere else, because text substitution cannot see types, scope or its own expansions after the fact. Debugging follows the expansion, errors point at spliced text, and a macro's name collision breaks files that never asked for it. The honest limits of this lesson: `#pragma pack` and diagnostic pragmas are named, not taught (pack belongs with struct layout in [[languages/04-c/09-structs-unions-and-layout|lesson 09]]), and `__VA_OPT__` is mentioned as the C23 standard form of the `##__VA_ARGS__` extension without being exercised, C23 being thin in this subject by its own stated gaps. Everything else above was run: expand first, argue second.

## Before moving on
<!-- bite: 68687b96-1ede-4c8a-aff0-dc1428193f72 -->

You have seen the stage that pastes headers and splices macros, with `gcc -E` as the witness. But the programme still trusts `int` to hold any price it will ever meet, on any machine it will ever run on, and C promises almost nothing about sizes. What `int` guarantees, what wraps, what converts silently, and what is undefined when it overflows, is next.

**Next:** [[languages/04-c/05-types-and-integers|05 — Types and Integers]]. Sizes that are measured, not promised; promotion and signed/unsigned conversion; and the overflow rules that make checks a discipline.

## Related
<!-- bite: 86c62ddf-3540-4ff7-bd45-67303e14d67b -->

- [[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]] — `#include`, in depth
- [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]] — what a careless macro can produce
- [[languages/03-rust/17-macros|Rust: Macros]] — hygienic, AST-based, type-checked
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 58bfd7f9-b8e3-43e8-86d3-ee60bea58d10 -->

- **Run-verified:** every complete programme here was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only — the menu programme's VAT build (vat $225$ cents, and `debug build: main.c:12 in main` under `-DMENU_DEBUG`, line 12 as listed), `macro_traps.c` printing `11 25 5` and `MAX result 21 i 11 j 22`, the `gcc -E` expansion line quoted verbatim, `cond_check.c` across three builds (debug off/on, version $1$ then $2+$, linux branch throughout), `log_check.c` printing `[log_check.c:7 main] …` on stderr and `std version 201710`, and `stringify_check.c` printing `MAX_BUFFER`/`1024`, the pasted `my_var` value $42$, and the X-macro names with `beans` as enumerator $2$. Intentional failures quoted from real diagnostics, trimmed and labelled: the declaration-first bad swap (`expected expression before 'int'` alongside the `-Wmultistatement-macros` note; the predeclared-`t` form running to `p 2 q 999`), the `#error "unsupported platform"` refusal with both platform macros undefined, and the file-scope `const int` array size rejected as variably modified (the `enum` form printing `3 1800`). The platform-interface and `#pragma pack` listings are labelled fragments/extensions, not run programmes.
- **Level:** Beginner → Intermediate. **Covers:** A text substitution engine that runs before the compiler, knows nothing about C, and will happily generate nonsense. `[reference]` material, run-verified as above; no production C project stands behind these notes yet.
