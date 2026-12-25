---
id: 4f73b918-f04c-4f53-afc5-00294a94a7ce
---

# Types and Integers

**A C type fixes what a value means and how much room it takes; integers guarantee minimums, not sizes.**

## Before you start
<!-- bite: 148c1171-84a4-4973-8aee-ca8fd4894929 -->

You need [[languages/04-c/04-the-preprocessor|lesson 04]]'s `menu/`: `prices.h` and `prices.c` returning plain `int` prices, `main.c` adding VAT with a macro. You should be able to compile the three files separately and say what `sizeof` would report before you run it. This lesson replaces the assumed `int`s with measured sizes and fixed-width types.

After this lesson you will be able to:

1. Measure the size of every basic type on your own machine and explain why the standard promises only minimums.
2. Choose `int32_t`/`int64_t` and print them portably with the `<inttypes.h>` macros.
3. Trace integer promotion and the usual arithmetic conversions, including the signed/unsigned comparison, step by step.
4. Check for signed overflow before it happens, and say why the after-the-fact check is the dangerous one.

## What types and integers are
<!-- bite: 144ad0ea-5575-4405-a9ea-f3354825f13a -->

The menu programme so far trusts one thing completely: that an `int` holds a price, a count and a total, the same way, everywhere. C promises little here. What does the language actually guarantee about the whole-number types — their sizes, their ranges, what happens when two different kinds meet in one expression? That is this lesson: integers measured rather than assumed, conversions traced rather than feared, and overflow classified into the kind that is defined and the kind that is undefined behaviour. The programme's prices become `int32_t`, its totals `int64_t`, and its quantity table is computed in the open.

## Think of it like this
<!-- bite: af24e88d-2b76-409f-849c-28a1ea7a8491 -->

Think of fuel gauges and tank sizes. A rulebook might promise only "every tank holds at least four litres", while the cars in the car park variously hold $4$, $8$ or $16$. Anyone who writes a journey plan assuming $8$ everywhere eventually pours fuel onto the ground. The careful planner reads the tank stamped on each car before planning — or specifies the tank size they need and refuses cars that do not match.

**Where the analogy stops working.** A stamped tank never changes size between towns. C types can: `long` is $64$-bit on Linux and macOS and $32$-bit on Windows, so the same programme's numbers differ per platform, and the compiler will not warn you. The stamp is `sizeof`, measured on the machine you are actually building for — which is why the first worked example measures instead of quoting.

## Where we stopped
<!-- bite: d2f51d68-4cf2-447c-8436-250ddeeee209 -->

`menu/` holds `prices.h` declaring four functions returning `int`, `prices.c` defining them ($3000$, $2500$, $1800$ cents), and `main.c` printing them with a `VAT_CENTS` macro and a $7300$ cent total. This lesson changes the price types to `int32_t` and the total to `int64_t`, prints them with `<inttypes.h>` macros, and adds an order table: quantities multiplied into line totals in $64$-bit arithmetic, where a quantity can never silently overflow a $32$-bit product.

## Terms used in this lesson
<!-- bite: 73d52ba6-d2f9-4037-97d0-b6d18506fbbe -->

1. **Integer type**: A type holding whole numbers: `char`, `short`, `int`, `long`, `long long`, signed or unsigned, plus the fixed-width spellings from `<stdint.h>`.
2. **Fixed-width integer**: A `<stdint.h>` type with an exact width on every platform that provides it: `int32_t` is exactly $32$ bits of signed integer, `uint64_t` exactly $64$ unsigned. Use these whenever the width matters.
3. **`size_t`**: The unsigned integer type that `sizeof` returns and that size and count functions such as `strlen` return. Big enough to index any object; formatted with `%zu`.
4. **`ptrdiff_t`**: The signed integer type holding the difference between two pointers into one array, counted in elements. Formatted with `%td`.
5. **Integer promotion**: The automatic widening of types smaller than `int` (`char`, `short`, the 8- and 16-bit types) to `int` — or, for large unsigned values, to `unsigned int` — before arithmetic.
## Terms used in this lesson: continued
<!-- bite: 1fc46617-af79-451e-85c1-75ee04a799c8 -->

6. **Usual arithmetic conversions**: The rule set that picks one common type when operands of an arithmetic expression have different types — including converting a signed operand to unsigned when the ranks match, which is where the comparison traps live.
7. **Undefined behaviour (UB)**: Behaviour the standard does not define, which a compiler may exploit by assuming it never happens. Signed integer overflow is UB; unsigned overflow wraps and is defined.
8. **`_Bool` / `bool`**: The boolean type, $0$ for false and $1$ for true, via `<stdbool.h>` in C99 to C17 and as a keyword in C23. Any nonzero value converted to it becomes $1$.

## The basic types
<!-- bite: cc4b6c5c-086f-4b9a-b51a-8ac89ada42fe -->

```c
char        // 1 byte. SIGNEDNESS IS IMPLEMENTATION-DEFINED
short       // at least 16 bits
int         // at least 16 bits; 32 on essentially every modern platform
long        // at least 32 bits. 64 on Linux/macOS 64-bit, 32 on Windows 64-bit
long long   // at least 64 bits
float       // ~7 significant digits
double      // ~15 significant digits
_Bool/bool  // C99, via <stdbool.h>; a keyword in C23
void        // no value
```

**The standard specifies minimums, not sizes.** `int` is not guaranteed to be 32 bits. `long` is 64-bit on Linux and 32-bit on Windows 64-bit — the LP64 versus LLP64 split, and a classic source of portability bugs.

## The basic types: say the size you mean
<!-- bite: 6d5a10e1-63fa-46dd-bda1-d15ea2d9e65c -->

```c
printf("%zu\n", sizeof(int));     // %zu is the format for size_t
```

Never assume. When the size matters, say the size:

```c
#include <stdint.h>

int8_t  int16_t  int32_t  int64_t        // exact width — use these
uint8_t uint16_t uint32_t uint64_t
intptr_t uintptr_t                        // big enough to hold a pointer
int_least32_t  int_fast32_t               // at-least / fastest-at-least
```

```c
#include <inttypes.h>
printf("%" PRId64 "\n", value);           // the portable way to print an int64_t
```

**Use `stdint.h` types whenever the width matters** — file formats, network protocols, hardware registers, anything crossing an ABI. Use plain `int` for loop counters and small local arithmetic where it genuinely doesn't.

## Step 1: the prices get exact widths
<!-- bite: 24777ebc-f4c2-4def-8ef1-0ed402b589b3 -->

Replace `menu/prices.h` and `menu/prices.c`. The header now includes `<stdint.h>` itself (self-contained, [[languages/04-c/03-headers-and-the-translation-unit|lesson 03]]), each price is exactly $32$ bits, and the total — which sums values that could grow — is $64$ bits:

```c
#ifndef MENU_PRICES_H
#define MENU_PRICES_H

#include <stdint.h>

int32_t jollof_price_cents(void);
int32_t rice_price_cents(void);
int32_t beans_price_cents(void);
int64_t menu_total_cents(void);

#endif
```

```c
#include "prices.h"

static int64_t total_of(int64_t a, int64_t b) {
    return a + b;
}

int32_t jollof_price_cents(void) {
    return 3000;
}

int32_t rice_price_cents(void) {
    return 2500;
}

int32_t beans_price_cents(void) {
    return 1800;
}

int64_t menu_total_cents(void) {
    return total_of(total_of(jollof_price_cents(), rice_price_cents()),
                    beans_price_cents());
}
```

**Done when** both files compile clean under `-std=c17 -Wall -Wextra` and no price signature says plain `int` any more.

## Step 2: the order table, computed in 64-bit
<!-- bite: def74bc8-f3c9-4c78-b340-26bbe0ccb899 -->

Replace `menu/main.c`. Quantities are $32$-bit; each line total casts one operand to `int64_t` *before* multiplying, so the product is computed at $64$ bits; printing goes through the `<inttypes.h>` macros:

```c
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include "prices.h"

#define VAT_CENTS(price) (((price) * 75) / 1000)

int main(void) {
    int32_t qty_jollof = 2;
    int32_t qty_rice = 1;
    int32_t qty_beans = 3;
    int64_t line_jollof = (int64_t)qty_jollof * jollof_price_cents();
    int64_t line_rice = (int64_t)qty_rice * rice_price_cents();
    int64_t line_beans = (int64_t)qty_beans * beans_price_cents();

    printf("Mama Put menu\n");
    printf("jollof: %" PRId32 " x %" PRId32 " = %" PRId64 " cents\n",
           qty_jollof, jollof_price_cents(), line_jollof);
    printf("rice: %" PRId32 " x %" PRId32 " = %" PRId64 " cents\n",
           qty_rice, rice_price_cents(), line_rice);
    printf("beans: %" PRId32 " x %" PRId32 " = %" PRId64 " cents\n",
           qty_beans, beans_price_cents(), line_beans);
    printf("vat on one jollof: %d cents\n", VAT_CENTS(jollof_price_cents()));
    printf("one of each: %" PRId64 " cents\n", menu_total_cents());
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -c prices.c -o prices.o
gcc -std=c17 -Wall -Wextra main.c prices.o -o menu && ./menu
```

```text
Mama Put menu
jollof: 2 x 3000 = 6000 cents
rice: 1 x 2500 = 2500 cents
beans: 3 x 1800 = 5400 cents
vat on one jollof: 225 cents
one of each: 7300 cents
```

**Done when** the table prints exactly those five lines and every multiplication in the source meets an `int64_t` operand before it multiplies.

## `size_t`
<!-- bite: 9289ae68-d914-4bd1-9229-b9eea6e9d0ac -->

```c
size_t len = strlen(s);
for (size_t i = 0; i < n; i++) { }
```

`size_t` is the **unsigned** type returned by `sizeof`, `strlen`, and every standard function describing a size or count. It's big enough to index any object.

Use it for sizes and indices. But be aware of what unsigned means:

```c
for (size_t i = n - 1; i >= 0; i--) { }    // INFINITE LOOP — size_t is never < 0
```

At `i == 0`, `i--` wraps to `SIZE_MAX`. Downward loops over unsigned types are a classic hang:

```c
for (size_t i = n; i-- > 0; ) { }          // the correct idiom
```

## `size_t`: the downward idiom, run
<!-- bite: 515d9c46-2b7f-40c9-b14e-56625c987004 -->

The idiom as a complete programme. Save as `loop_check.c`:

```c
#include <stdio.h>
#include <stddef.h>

int main(void) {
    size_t n = 3;
    for (size_t i = n; i-- > 0; ) {
        printf("index %zu\n", i);
    }
    printf("done\n");
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra loop_check.c -o loop_check && ./loop_check
```

```text
index 2
index 1
index 0
done
```

The test `i-- > 0` uses the value *before* decrementing, so the body sees $2, 1, 0$ and the loop stops when the pre-decrement value is $0$ — never testing the wrapped value. The broken form above says `i >= 0`, which is always true for an unsigned type; the compiler is even entitled to warn nothing about it.

## `size_t`: seeing the wrap without hanging
<!-- bite: ec507676-94c0-4bbf-94cb-81a064ce35a1 -->

If you want to *see* the wrap without hanging, this guarded demonstration programme does it safely — the `guard` counter is the only thing standing between it and the infinite loop, and it exists for the demonstration only. Save as `wrap_check.c`:

```c
#include <stdio.h>
#include <stddef.h>

int main(void) {
    size_t i = 0;
    int guard = 0;
    for (;;) {
        printf("i=%zu\n", i);
        if (guard++ >= 1) break;
        i--;
    }
    printf("wrapped value: %zu\n", (size_t)-1);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra wrap_check.c -o wrap_check && timeout 3 ./wrap_check; echo exit:$?
```

```text
i=0
i=18446744073709551615
wrapped value: 18446744073709551615
exit:0
```

At `i == 0` the decrement wraps to `SIZE_MAX` — $18446744073709551615$ on the recording machine — and the guard stops the demonstration there. Do not run the unguarded form from the `size_t` bite, with or without `timeout`: `timeout` bounds the damage, it does not make the loop finish.

## Integer promotion
<!-- bite: 8daaedbf-2f60-4165-808f-17e8a51d10b3 -->

Any type smaller than `int` is **promoted to `int`** before arithmetic. This is automatic, invisible, and surprises people constantly.

```c
char a = 100, b = 100;
char c = a + b;              // a and b promote to int → 200 → truncated back to char
                             // char is often signed, so this is -56
```

```c
uint8_t x = 200, y = 100;
if (x + y > 255) { }         // TRUE — promoted to int, so 300 > 255. No wraparound.
```

The second one catches people who expect 8-bit wraparound. It doesn't happen in the expression; it happens on assignment back to `uint8_t`. Worked example 2 runs both, with the assigned-back value $44$ ($300 - 256$) printed beside the promoted sum $300$.

## The usual arithmetic conversions
<!-- bite: 5296ff40-7304-4d44-a6fe-f7b882c0cac7 -->

When operands differ, the compiler converts them to a common type. The rule that bites:

> **If one operand is unsigned and the other is signed of the same rank, the signed operand converts to unsigned.**

```c
int i = -1;
unsigned u = 1;
if (i < u) printf("less\n");
else       printf("NOT less\n");     // ← this prints
```

`-1` becomes `UINT_MAX`. This is not a compiler bug; it's the standard.

## The usual arithmetic conversions: the realistic shape, corrected
<!-- bite: 38fb1f4a-c573-4f0b-af4c-eeea4e3b38df -->

The realistic version is usually told with a length arriving from elsewhere:

```c
int len = get_length();              // returns -1 on error
if (len < sizeof(buffer)) {          // sizeof is size_t — UNSIGNED
    memcpy(buffer, src, len);        // -1 becomes SIZE_MAX → catastrophic overflow
}
```

That telling has the direction wrong, and this batch checked it by running it: with `len = -1` and a $16$-byte buffer, `len < sizeof(buffer)` is **false** — `-1` converts to the huge `SIZE_MAX`, which is not less than $16$ — so the guard *blocks* the copy, as worked example 3 prints. Still a bug, but a different one: a check that silently rejects an error value for the wrong reason, and that flips to permissive the moment anyone "fixes" the warning by casting the bound to `int`. *That* is the catastrophic shape: `len < (int)sizeof(buffer)` is a signed comparison, $-1$ passes it, and `memcpy` then receives `(size_t)len` $=$ $18446744073709551615$ bytes. Worked example 3 prints the converted length without ever copying.

## The usual arithmetic conversions: the defence
<!-- bite: 1993aab6-a195-480d-8643-7010ab36c082 -->

**This exact shape has produced real CVEs.** The defence: compile with `-Wsign-compare` (included in `-Wextra`), keep sizes in `size_t` throughout, and check `< 0` *before* comparing against anything unsigned. The check must come first because after conversion the negative value no longer looks negative at all.

## Overflow
<!-- bite: fb537b35-118d-499f-a174-bb0fbdfb8db4 -->

**Signed overflow is undefined behaviour.** Unsigned overflow wraps, and is well-defined.

```c
int x = INT_MAX;
x + 1;                    // UNDEFINED — anything may happen

unsigned y = UINT_MAX;
y + 1;                    // 0 — defined, modular arithmetic
```

"Undefined" isn't academic. The optimiser is allowed to *assume it cannot happen*:

```c
if (x + 1 < x) { /* overflow check */ }    // compiler deletes this — it "can't" be true
```

The correct check tests before the operation:

```c
if (a > INT_MAX - b) { /* would overflow */ }

// or use the builtins (GCC/Clang)
if (__builtin_add_overflow(a, b, &result)) { /* overflowed */ }
```

## Overflow: what is run here, and what is fragment
<!-- bite: 978e33fb-4125-4256-a052-5180cda75062 -->

Worked example 4 runs the correct check in both forms: `add_overflows(INT_MAX, 1)` answers $1$ without ever computing the overflowing sum, and `__builtin_add_overflow` reports the same. The *incorrect* check above is a fragment, deliberately not run as a programme: its behaviour is undefined, so any output printed for it would be a story about one compiler build, not a fact language learners can rely on — at `-O0` the recording machine's earlier probe printed the wrapped $-2147483648$ for `INT_MAX + 1`, and an optimiser is entitled to produce something entirely different, including deleting the check.

`-fsanitize=undefined` catches signed overflow at runtime, and `-ftrapv` traps on it; neither is on by default. On the recording machine both were unavailable in practice — sanitizer builds failed to link because the runtime libraries are not installed there ([[languages/04-c/02-the-compilation-model|lesson 02]]) — so sanitizer output is not quoted anywhere in this lesson; those commands are fragments for a machine that has the libraries. Compare with [[languages/03-rust/02-language-fundamentals|Rust]], which panics on overflow in debug builds and wraps in release, and gives you `checked_add`/`saturating_add`/`wrapping_add` to say what you meant. C makes you write the check yourself and punishes you with UB if you get it wrong.

## `char` signedness
<!-- bite: 55c4f583-7e92-4a63-b96f-fe458d64b3b8 -->

```c
char c = 200;             // implementation-defined: -56 on x86, 200 on ARM
```

Plain `char` is signed on x86 and unsigned on ARM. It's a distinct type from both `signed char` and `unsigned char`.

This matters for `<ctype.h>`:

```c
char c = get_byte();
if (isalpha(c)) { }       // UB if c is negative — isalpha takes an int that must be
                          // representable as unsigned char, or EOF
if (isalpha((unsigned char)c)) { }   // correct
```

**Use `unsigned char` for raw bytes**, `char` only for text, and cast when passing to `<ctype.h>`. Run on the recording machine (x86, signed `char`): byte $200$ stored in a `char` printed $-56$, as an `unsigned char` it printed $200$, and `isalpha` of the unsigned byte printed $0$ (not a letter) while `isalpha('A')` printed $1$ in boolean form. The negative-`char` call to `isalpha` is a fragment above, labelled UB: glibc's table happens to tolerate a range of negatives, but the standard's contract is unsigned char or EOF, and the cast is one word long.

## Casts and conversions
<!-- bite: 52937e17-376c-4984-a7e7-110becd0b199 -->

```c
int i = (int)3.99;             // 3 — truncation TOWARD ZERO, not rounding
double d = (double)a / b;      // force floating-point division
```

```c
int a = 7, b = 2;
double r = a / b;              // 3.0 — integer division happens FIRST
double r = (double)a / b;      // 3.5
```

## Casts and conversions: casting away const
<!-- bite: bfec8854-7b39-46ef-80da-3daa6fd7a947 -->

**Beware casting away `const`:**

```c
const char *s = "literal";
char *m = (char *)s;
m[0] = 'X';                    // UB — string literals are usually read-only. Segfault.
```

Casting is telling the compiler you know better. It's right sometimes, and it silences the diagnostic either way. [[languages/04-c/06-pointers|Lesson 06]] runs this exact shape under `timeout` as a deliberate crash (exit $139$, SIGSEGV) and quotes the `discards 'const' qualifier` warning the same assignment produces *without* the cast; here it stays a labelled fragment so the rule is seen before the crash.

## Floating point
<!-- bite: c7094a20-24db-407f-8da8-900a7a4094a5 -->

```c
0.1 + 0.2 == 0.3          // FALSE — binary floating point can't represent 0.1 exactly
```

Not a C problem; IEEE 754 everywhere. Compare with a tolerance:

```c
#include <math.h>
if (fabs(a - b) < 1e-9) { }
```

Special values: `INFINITY`, `NAN`, and `-0.0`. **`NAN != NAN` is true**, which is why `isnan(x)` exists and why floats only implement partial ordering (a fact [[languages/03-rust/09-traits|Rust encodes]] as `PartialOrd` without `Ord`).

**Never use floating point for money.** Use integer cents, or a decimal library.

## Floating point: run it
<!-- bite: 512d246f-8d78-4899-9c61-c74f9f2f210a -->

Run as a complete programme (`float_check.c`, linked with `-lm` for `fabs` on this machine):

```c
#include <stdio.h>
#include <math.h>

int main(void) {
    printf("0.1+0.2 == 0.3 : %d\n", 0.1 + 0.2 == 0.3);
    printf("%.17g %.17g\n", 0.1 + 0.2, 0.3);
    printf("close tolerance: %d\n", fabs((0.1 + 0.2) - 0.3) < 1e-9);
    double nanv = NAN;
    printf("NAN != NAN: %d isnan: %d\n", nanv != nanv, isnan(nanv));
    long cents = 2 * 3000L + 2500;
    printf("cents total: %ld\n", cents);
    return 0;
}
```

```text
0.1+0.2 == 0.3 : 0
0.30000000000000004 0.29999999999999999
close tolerance: 1
NAN != NAN: 1 isnan: 1
cents total: 8500
```

The two printed values differ in the sixteenth digit, which is the whole story: $0.1 + 0.2$ and $0.3$ are nearby binary approximations, not the same one. The menu programme's own defence is on its last line — $8500$ cents computed in integers.

## `const`, `volatile`, `restrict`
<!-- bite: 9adb3aa9-c529-4bd7-a207-e147b73b98d3 -->

```c
const int x = 5;                  // x can't be modified
const char *p;                    // pointer to const char — can't modify *p
char *const p;                    // const pointer — can't reassign p
const char *const p;              // both
```

Read declarations **right to left**: `const char *const p` is "p is a const pointer to a const char".

`const` on a parameter documents that the function won't modify what's pointed at, and lets callers pass string literals safely:

```c
size_t my_strlen(const char *s);      // correct: takes const
```

## `const`, `volatile`, `restrict`: the other two
<!-- bite: 0814947d-d3b7-4e1f-9827-b610ca321187 -->

```c
volatile int *reg = (volatile int *)0x40021000;
```

`volatile` tells the compiler the value may change outside the program's control — so don't cache it in a register or optimise reads away. Correct for memory-mapped hardware registers and signal handlers. **It is not a threading primitive** — it provides no atomicity and no memory ordering, and using it for that is a well-known mistake. → [[hardware/03-embedded-systems|Embedded Systems]]

## `const`, `volatile`, `restrict`: restrict on its own
<!-- bite: 373bcb56-43a6-41dd-9745-1a72941c3da8 -->

```c
void copy(int *restrict dst, const int *restrict src, size_t n);
```

`restrict` promises the pointers don't alias, letting the compiler optimise aggressively. Lie and you get UB. This is what Rust's `&mut` uniqueness gives the optimiser for free and permanently.

Both listings are fragments: there is no hardware register to read and no aliasing pointer pair to copy from in the menu programme, so nothing here claims a run. What *is* run-verified about `const` pointers — the write-through-a-`const char *` error and the discarding-`const` warning — lives in [[languages/04-c/06-pointers|lesson 06]], where pointers are the subject.

**Done when** you can read `const char *const p` right to left without pausing, and say which of the four spellings forbids which operation.

## Worked example 1: every size, measured
<!-- bite: dea4e72d-1079-4f9d-b951-065cd37934ae -->

Save as `sizes_check.c` and run it. Every complete programme in this lesson is compiled with `-std=c17 -Wall -Wextra`:

```c
#include <stdio.h>
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

int main(void) {
    printf("char %zu\n", sizeof(char));
    printf("signed char %zu\n", sizeof(signed char));
    printf("unsigned char %zu\n", sizeof(unsigned char));
    printf("short %zu\n", sizeof(short));
    printf("int %zu\n", sizeof(int));
    printf("long %zu\n", sizeof(long));
    printf("long long %zu\n", sizeof(long long));
    printf("float %zu\n", sizeof(float));
    printf("double %zu\n", sizeof(double));
    printf("long double %zu\n", sizeof(long double));
    printf("bool %zu\n", sizeof(bool));
    printf("void* %zu\n", sizeof(void *));
    printf("size_t %zu\n", sizeof(size_t));
    printf("ptrdiff_t %zu\n", sizeof(ptrdiff_t));
    printf("int32_t %zu\n", sizeof(int32_t));
    printf("uint64_t %zu\n", sizeof(uint64_t));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra sizes_check.c -o sizes_check && ./sizes_check
```

## Worked example 1: the measured table
<!-- bite: 646e6160-69f0-4913-b2d4-14ebcc8bc8a2 -->

```text
char 1
signed char 1
unsigned char 1
short 2
int 4
long 8
long long 8
float 4
double 8
long double 16
bool 1
void* 8
size_t 8
ptrdiff_t 8
int32_t 4
uint64_t 8
```

These are the **recording machine's** answers (linux/amd64, gcc 16.2.1), printed here because measuring is the method, not because the numbers travel. `long` $8$ on this machine is $4$ on 64-bit Windows (the LLP64 side of the split above); `int32_t` $4$ and `uint64_t` $8$ are the same everywhere they exist, which is the entire point of the fixed-width types. Run the programme on your machine and your table is the lesson's table, whatever it says.

## Seeing the measured sizes
<!-- bite: 6d3f7749-9a24-43fa-88b9-a85db3f7fd62 -->

The measured values from worked example 1 as one picture, labelled as measured:

![Measured type sizes in bytes on the recording machine: char signed char and unsigned char are 1, short is 2, int is 4, long and long long are both 8, float is 4, double is 8, long double is 16, bool is 1, and a void pointer, size t and ptrdiff t are each 8, with int32 t at 4 and uint64 t at 8, values measured there and not promised anywhere else](images/c-type-sizes.svg)

## Worked example 2: promotion and casts, run
<!-- bite: e00fbe4d-06ca-4c5e-bc1b-5db05e15f611 -->

Save as `promo_check.c`:

```c
#include <stdio.h>
#include <stdint.h>

int main(void) {
    char a = 100, b = 100;
    char c = (char)(a + b);
    printf("char sum printed as int: %d\n", (int)c);
    printf("char sum expression: %d\n", a + b);

    uint8_t x = 200, y = 100;
    printf("uint8 sum > 255: %d sum %d\n", x + y > 255, x + y);
    unsigned char u = (unsigned char)(x + y);
    printf("uint8 assigned back: %d\n", u);

    int ia = 7, ib = 2;
    double r1 = ia / ib;
    double r2 = (double)ia / ib;
    printf("int division as double: %.1f cast: %.1f trunc: %d\n", r1, r2, (int)3.99);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra promo_check.c -o promo_check && ./promo_check
```

## Worked example 2: the trace
<!-- bite: c2dca4f4-6498-4f06-81b9-b79b85f33115 -->

```text
char sum printed as int: -56
char sum expression: 200
uint8 sum > 255: 1 sum 300
uint8 assigned back: 44
int division as double: 3.0 cast: 3.5 trunc: 3
```

One conversion at a time: `a + b` promotes both `char`s to `int` and yields $200$; assigning back to `char` (signed on this machine) converts $200$ to $-56$, which is what the first line prints while the bare expression still reads $200$. `x + y` promotes the `uint8_t`s to `int`: $300$, so the comparison against $255$ is true with no wraparound anywhere; assigning back to `unsigned char` wraps modulo $256$ to $44$. Then the casts: `ia / ib` divides in integers first ($3$), and only the assignment sees a `double`, giving $3.0$; casting `ia` before dividing gives $3.5$; casting $3.99$ to `int` truncates toward zero to $3$.

## Worked example 3: signed meets unsigned, run
<!-- bite: c70894c6-53a2-4345-abd3-d064301de5b8 -->

Save as `sign_check.c`. Compiling it produces two `-Wsign-compare` warnings (from `-Wextra`) — quoted trimmed in the trace bite — and then the programme runs:

```c
#include <stdio.h>
#include <stddef.h>

int main(void) {
    int i = -1;
    unsigned u = 1;
    if (i < u) printf("less\n");
    else printf("NOT less\n");

    char buf[16];
    int len = -1;
    if (len < sizeof(buf)) printf("len passes sizeof check\n");
    else printf("len blocked by sizeof check\n");
    if (len < (int)sizeof(buf))
        printf("signed check passes; as size_t len is %zu bytes - copy NOT done\n", (size_t)len);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra sign_check.c -o sign_check && ./sign_check
```

## Worked example 3: the trace, warnings included
<!-- bite: 182a2012-fe1d-408e-80f6-17c58c347029 -->

```text
NOT less
len blocked by sizeof check
signed check passes; as size_t len is 18446744073709551615 bytes - copy NOT done
```

The warnings the compile printed, trimmed to their verdicts:

```text
sign_check.c:7:11: warning: comparison of integer expressions of different signedness: ‘int’ and ‘unsigned int’ [-Wsign-compare]
sign_check.c:12:13: warning: comparison of integer expressions of different signedness: ‘int’ and ‘long unsigned int’ [-Wsign-compare]
```

One line at a time: $i < u$ converts $-1$ to `UINT_MAX`, which is not less than $1$ — `NOT less`. `len < sizeof(buf)` converts $-1$ to `SIZE_MAX`, not less than $16$ — blocked, the correction to the usual telling proved by a run. `len < (int)sizeof(buf)` compares signed against signed, $-1 < 16$ is true, and the printed `(size_t)len` shows what a `memcpy` length argument would have received: $18446744073709551615$ bytes. That copy is never performed here; the print is the demonstration, bounded and safe. The defence stands: check `len < 0` first, in signed territory, before anything unsigned is compared.

## Worked example 4: overflow, checked before it happens
<!-- bite: bd6fa5e4-0c92-420d-9405-7e0ee36698c2 -->

Save as `overflow_check.c`:

```c
#include <stdio.h>
#include <limits.h>

static int add_overflows(int a, int b) {
    if (b > 0) return a > INT_MAX - b;
    if (b < 0) return a < INT_MIN - b;
    return 0;
}

int main(void) {
    printf("INT_MAX plus 1 would overflow: %d\n", add_overflows(INT_MAX, 1));
    printf("40 plus 2 would overflow: %d\n", add_overflows(40, 2));
    printf("INT_MIN minus 1 would overflow: %d\n", add_overflows(INT_MIN, -1));
    unsigned y = UINT_MAX;
    printf("unsigned wrap: %u\n", y + 1);
    int r = 0;
    int ov = __builtin_add_overflow(INT_MAX, 1, &r);
    printf("builtin overflow flag: %d\n", ov);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra overflow_check.c -o overflow_check && ./overflow_check
```

## Worked example 4: the trace
<!-- bite: 3a3c70f1-9a06-4d77-8f46-2b99f560b5cc -->

```text
INT_MAX plus 1 would overflow: 1
40 plus 2 would overflow: 0
INT_MIN minus 1 would overflow: 1
unsigned wrap: 0
builtin overflow flag: 1
```

The check never computes a sum that overflows: for $b > 0$ it asks whether $a$ exceeds `INT_MAX - b`, a subtraction that is itself safe; for $b < 0$ it mirrors at `INT_MIN`. `INT_MAX` plus $1$ fails the test ($1$), $40$ plus $2$ passes it ($0$), and `INT_MIN` minus $1$ fails ($1$). Unsigned arithmetic needs no check: `UINT_MAX + 1` wraps to $0$, defined. The builtin agrees with the hand-written test — same answer, less code, at the price of a GCC/Clang-specific spelling. And the after-the-fact shape `x + 1 < x` remains a fragment: by the time it evaluates, UB has already occurred, and the optimiser is licensed to assume the branch is dead.

## The C in this lesson
<!-- bite: 35698682-d021-44d3-9990-eacb0687efd9 -->

1. **Minimums, not sizes**: `int` is at least $16$ bits, `long` at least $32$; measure with `sizeof` and say exact widths with `<stdint.h>` wherever a size crosses a boundary.
2. **Promotion before arithmetic**: sub-`int` types widen first, so $100 + 100$ in `char` is $200$ in the expression and $-56$ only after assignment back.
3. **Signed converts to unsigned at equal rank**: $-1 < 1u$ is false, and $-1$ against a `sizeof` bound is blocked — until a signed cast of the bound lets it through as `SIZE_MAX` bytes.
4. **Two overflows, two rules**: unsigned wraps by definition; signed overflow is undefined behaviour, so the check goes *before* the operation (`a > INT_MAX - b`), never after.
5. **Money in integer cents**: floating point cannot represent $0.1 + 0.2$ as $0.3$; the menu totals stay exact because they never leave `int64_t`.

## Common pitfalls and traps
<!-- bite: 35cfba0e-3ebf-48e1-a5f5-49bb864467da -->

1. **Assuming `int` is $32$ bits and `long` is $64$.** The standard guarantees minimums only; `long` is $32$-bit under LLP64. Measure, or use `int64_t`.
2. **Expecting 8-bit wraparound in the expression.** `uint8_t` operands promote to `int`: $200 + 100 = 300$, and the wrap to $44$ happens only on assignment back.
3. **Comparing a signed length against `sizeof`.** The conversion makes $-1$ the largest unsigned value — blocked here, but cast the bound to `int` to silence the warning and $-1$ sails through as `SIZE_MAX` bytes.
4. **Checking overflow after adding.** `x + 1 < x` evaluates the overflow first; signed overflow is UB and the check itself may be optimised away. Test before, or use `__builtin_add_overflow`.
5. **Passing a plain `char` holding a byte $\geq 128$ to `<ctype.h>`.** On signed-`char` machines the value is negative and the call is UB. Cast to `unsigned char`.
## Common pitfalls and traps: continued
<!-- bite: 95e635bd-6b7e-4a06-83f5-fc0576305942 -->

6. **Casting away `const` and writing through it.** String literals are read-only; the write is UB and segfaults in practice. The cast silences the one warning that could have helped.
7. **Dividing integers into a `double`.** The division happens in integers first: `7 / 2` is $3$, so the result is $3.0$. Cast an operand: `(double)7 / 2` is $3.5$.
8. **Comparing floats for equality.** $0.1 + 0.2 == 0.3$ is false; compare with a tolerance (`fabs(a - b) < 1e-9`), and keep money in integer cents.
9. **Trusting `volatile` for threads.** It forbids caching a value; it gives no atomicity and no ordering. That job belongs to the concurrency lessons this subject has not yet written.

## Check your understanding
<!-- bite: 7d536d81-d8f7-4cf2-9b86-a2ba02335197 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4f434228" -->
   What does the C standard guarantee about the size of `int`?

   - [x] At least $16$ bits — the exact size is measured, not assumed
   - [ ] Exactly $32$ bits on every platform
   - [ ] Exactly $64$ bits on every 64-bit platform

   <details><summary>Answer</summary>

   At least $16$ bits. The standard sets minimums; `sizeof` measures the machine in front of you, which is why worked example 1 starts by printing.

   </details>

2. <!-- q: exact id="a3eb7dfd" answer="300" -->
   `uint8_t x = 200, y = 100;`. Type the value of the expression `x + y`.

   <details><summary>Answer</summary>

   $300$. Both operands promote to `int` before the addition, so the sum is computed at `int` width — the wraparound to $44$ happens only if the result is assigned back to a `uint8_t`.

   </details>

3. <!-- q: gap id="4cf83428" answers="unsigned" -->
   In `i < u` with `int i = -1` and `unsigned u = 1`, the signed operand converts to ___ before the comparison, so the result is false.

   <details><summary>Answer</summary>

   Unsigned. At equal rank the signed operand converts to the unsigned type: $-1$ becomes `UINT_MAX`, which is not less than $1$.

   </details>

4. <!-- q: mcq id="3b78c564" -->
   Which check correctly detects that `a + b` would overflow a signed `int`, for positive `b`?

   - [ ] `if (a + b < a)` — test after adding
   - [x] `if (a > INT_MAX - b)` — test before adding
   - [ ] `if (b < 0)` — sign of the addend alone decides

   <details><summary>Answer</summary>

   Test before. `a + b < a` evaluates the overflow first, which is undefined behaviour the optimiser may assume away; `a > INT_MAX - b` never overflows and answers the same question safely.

   </details>

5. <!-- q: open id="ed2fdf8f" -->
   Why must a byte held in a plain `char` be cast to `unsigned char` before `isalpha`?

   <details><summary>Answer</summary>

   Model answer: plain `char` is signed on x86, so a byte of $200$ becomes $-56$; `isalpha` accepts only values representable as `unsigned char`, or EOF, so passing $-56$ is undefined behaviour. The cast restores the byte value $0$–$255$ the function contract expects.

   </details>

6. <!-- q: exact id="d32d0995" answer="false" accept="0" -->
   `0.1 + 0.2 == 0.3` evaluated in C. Type `true` or `false`.

   <details><summary>Answer</summary>

   `false`. The run printed $0.30000000000000004$ and $0.29999999999999999$ at seventeen digits — nearby binary approximations, not equal values. Compare with a tolerance, or keep money in integer cents.

   </details>

## Check your understanding: worked problems
<!-- bite: 92eb5752-0543-4ea4-8ae8-df2cd55a24cd -->

1. <!-- q: exact id="cbd2d5d4" answer="-56" -->
   On the recording machine, `char a = 100, b = 100; char c = a + b;`. Type the value of `(int)c`.

   <details><summary>Answer</summary>

   $-56$. The expression promotes to `int` and yields $200$; assigning $200$ back to a signed `char` converts it to $-56$ ($200 - 256$). The run printed exactly that.

   </details>

2. <!-- q: exact id="93080437" answer="18446744073709551615" -->
   `int len = -1;` is converted to `size_t` on the recording machine. Type the resulting value.

   <details><summary>Answer</summary>

   $18446744073709551615$, which is `SIZE_MAX` there ($2^{64} - 1$). That is the length a `memcpy` would receive if a signed check let $-1$ through — printed in worked example 3, never copied.

   </details>

3. <!-- q: exact id="d9e00d7e" answer="3.5" -->
   `double r = (double)7 / 2;`. Type the value of `r`.

   <details><summary>Answer</summary>

   $3.5$. The cast converts $7$ to `double` before the division, so the division is floating-point: $7.0 / 2 = 3.5$. Without the cast, `7 / 2` is integer division ($3$) and `r` would be $3.0$.

   </details>

4. <!-- q: open id="c0eb1ab2" -->
   `unsigned y = UINT_MAX; y + 1` and `int x = INT_MAX; x + 1` — one wraps to a defined value, the other is undefined behaviour. State which is which and why the difference exists.

   <details><summary>Answer</summary>

   Model answer: unsigned `y + 1` wraps modulo $2^{32}$ to $0$ by definition — modular arithmetic is the unsigned contract. Signed `x + 1` overflows the representable range, which the standard leaves undefined, licensing the optimiser to assume it never happens. Hence wrap-aware code checks unsigned freely but must check signed *before* adding.

   </details>

## Practice — independent task
<!-- bite: c92157d2-d83e-4034-a1bc-6255276baeb4 -->

In `menu/` and a scratch folder:

1. Run `sizes_check.c` on your machine and write your own table beside the lesson's. Note any type whose size differs from the recording machine's and say which guarantee still held.
2. In `promo_check.c`, change the `char` pair to $120$ and $120$. Predict the expression value and the assigned-back `char` value before running.
3. In `sign_check.c`, replace the signed-cast block with the correct first check — `if (len < 0)` reporting the error — and confirm no `-Wsign-compare` warning remains for that line.
4. Add a quantity line total that would overflow a $32$-bit product if computed in `int32_t` (a quantity in the millions at $3000$ cents), compute it in `int64_t` in the menu programme, and print it through `PRId64`.

**Done when** your own size table is written down with differences named, both predictions in task 2 matched the run, the sign check compiles warning-free with the error handled first, and the large line total prints the `int64_t` answer.

## Your project so far
<!-- bite: 9bba40fa-599e-40ff-a800-dd40a811f1b8 -->

```text
menu/
├── main.c                  ← lesson 05: order table in int64_t line totals, PRId32/PRId64 printing, VAT macro kept
├── prices.h                ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
└── prices.c                ← lesson 05: definitions at exact widths; static helper total_of in int64_t
```

The standalone checks (`sizes_check.c`, `promo_check.c`, `sign_check.c`, `overflow_check.c`, `loop_check.c`, `float_check.c`) are scratch experiments, not part of the kept programme.

## Tradeoffs, limits and extensions
<!-- bite: bf4804fc-5f12-4c1d-9631-ea44d271de22 -->

Fixed-width types buy certainty at the boundary — files, networks, interfaces — and cost verbosity inside ordinary code, which is why loop counters stay plain `int` while money and sizes take exact types. Promotion and the usual arithmetic conversions are the price of C's old convenience: every mixed expression silently widens or converts, and the signed-to-unsigned rule turns the most natural error check (`len < sizeof(buf)`) into a semantics trap that runs correctly for the wrong reason. The honest limits here: `volatile` and `restrict` are explained and fragment-shown, not exercised — registers and aliasing proofs belong to embedded and optimisation work this subject does not yet cover, and concurrency (pthreads, atomics, signals) is a named gap with no lesson. Sanitizer-based overflow detection likewise needs runtime libraries the recording machine lacks; the checks above are the portable defence.

## Before moving on
<!-- bite: 09266329-22cb-483a-b92f-2a53ebc82d95 -->

Prices now have exact widths, totals cannot silently overflow a $32$-bit product, and conversions are traced instead of feared. But every value so far is reached by name, directly. The moment code must walk a table it did not lay out in one place — today’s bills in an array, tomorrow’s in a buffer from elsewhere — it needs the address of the first element and the arithmetic to step through the rest. That is pointers, and it is where C's power and its bugs both live.

**Next:** [[languages/04-c/06-pointers|06 — Pointers]]. Addresses, arithmetic that scales by type, `void *`, `NULL`, pointers to pointers, function pointers — and the dangerous-pattern catalogue.

## Related
<!-- bite: 62c630f1-4622-4a59-9d6c-3e4555fd167d -->

- [[languages/04-c/06-pointers|Pointers]] — where these types get interesting
- [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]] — signed overflow and friends, in full
- [[languages/03-rust/02-language-fundamentals|Rust: Fundamentals]] — fixed-width types and explicit overflow handling
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 509e751c-8070-4743-9554-e6859fbd7e66 -->

- **Run-verified:** every complete programme here was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only (plus `-lm` for the floating-point check) — the menu order table (`6000`, `2500`, `5400`, vat $225$, one-of-each $7300$), `sizes_check.c` (the full measured table quoted: `int` $4$, `long` $8$, `long double` $16$, `size_t`/`ptrdiff_t` $8$), `promo_check.c` (`-56` assigned back from a $200$ expression, `uint8` sum $300$ wrapping to $44$ on assignment, $3.0$ versus $3.5$, truncation to $3$), `sign_check.c` (two real `-Wsign-compare` warnings quoted trimmed; `NOT less`, blocked by the `sizeof` check, passes under the signed cast with `(size_t)len` printed as $18446744073709551615$ and never copied), `overflow_check.c` (pre-checks and `__builtin_add_overflow` agreeing), `float_check.c` (`0.1 + 0.2 == 0.3` false at seventeen digits, tolerance true, `NAN != NAN` true, cents total $8500$), `loop_check.c` (indices $2, 1, 0$), and the downward-loop wrap demonstration under an explicit guard. **Corrections to the source material, verified by running it:** the usual telling of the signed/`sizeof` guard is backwards — `len < sizeof(buffer)` with `len = -1` is false and blocks the copy; the catastrophic shape is the signed-cast bound — and the after-the-fact overflow check `x + 1 < x` is left a labelled fragment, since executing signed overflow is undefined behaviour whose observed wrap at `-O0` proves nothing. Sanitizer overflow detection could not be run (missing runtime libraries on the recording machine, [[languages/04-c/02-the-compilation-model|lesson 02]]) and is described as a fragment. The `volatile`/`restrict` and cast-away-`const` listings are labelled fragments; their run-verified diagnostics appear in [[languages/04-c/06-pointers|lesson 06]].
- **Level:** Beginner → Intermediate. **Covers:** Types whose sizes aren't fixed, promotion rules that fire silently, and the signed/unsigned comparison that has caused real CVEs. `[reference]` material, run-verified as above; no production C project stands behind these notes yet.
