---
id: d5344742-6fb7-458b-b3f1-8c12c142ed66
---

# Undefined Behaviour

**Undefined behaviour is what the standard leaves unpromised: the compiler may assume it never happens and optimise on that basis.**

## Before you start
<!-- bite: b90259be-a001-4252-8b7f-2e99633bc4ee -->

You need [[languages/04-c/10-the-standard-library|lesson 10]]'s `menu/`: bills sorted through the library, text formatted and tokenised, files checked at both ends. You should be able to state [[languages/04-c/05-types-and-integers|lesson 05]]'s corrected signed/`sizeof` shape — `len < sizeof(buf)` with `len = -1` blocks the copy, while casting the bound to `int` lets $-1$ through as `SIZE_MAX` bytes — and [[languages/04-c/06-pointers|lesson 06]]'s null-after-free discipline. This lesson classifies what lies outside the contracts those lessons kept.

After this lesson you will be able to:

1. Separate implementation-defined, unspecified and undefined behaviour, with a menu example of each.
2. Explain the optimiser's licence: how assuming UB never happens deletes a `NULL` check, defeats an after-the-fact overflow check, and diverges between `-O0` and `-O2` on the recording build.
3. Walk the catalogue — memory, integers, sequencing, types, library misuse — and recognise each shape on sight.
4. Sequence modifications properly in the modern C11 sense: one modification per sequenced step, never two unsequenced writes to one variable.
5. Check before acting (`a > INT_MAX - b`), pun types with `memcpy`, and say honestly which findings tools can and cannot produce on this machine.

## What undefined behaviour is
<!-- bite: de5ea55d-3909-4cf7-b0d6-324fb23b3581 -->

Every lesson so far has kept contracts: check the allocation, pass the length, cast the byte, tokenise reentrantly. Undefined behaviour is the name for stepping outside a contract the language actually stated — reading past an array, overflowing a signed `int`, dereferencing `NULL`, modifying a variable twice in one unsequenced breath. The standard's response is not an error value or a crash. It is silence: no requirements whatsoever, and a compiler entitled to have assumed, while optimising, that the step outside never occurs. That assumption, propagated backwards, is where the strange outputs come from — wrong sums, deleted guards, code that ran at `-O0` and diverged at `-O2`. This lesson demonstrates each of those licence shapes on menu-shaped code, on the recording build, labelled recorded or modelled as the evidence dictates.

## Think of it like this
<!-- bite: 49f41e9c-65cd-45c8-9f96-9cff3732b303 -->

Think of a bridge contract that says: cross only on the planks, between the marked hours, carrying no more than the posted weight. Cross where there are no planks and the contract does not say "you will fall". It says nothing at all — the bridge company is entitled to have built the whole crossing on the assumption that nobody does that, and your falling, floating, or arriving somewhere entirely different are all equally outside the paperwork.

**Where the analogy stops working.** A bridge does not read your crossing plan backwards and redesign itself around your mistake. A compiler does exactly that: it optimises the whole programme under the assumption the contract was kept everywhere, including in statements that run before the violation in your source. The strangeness is not at the broken plank; it is in the redesigned bridge.

## Where we stopped
<!-- bite: 24abbaab-5558-4644-b8a0-c8cb5423477d -->

`menu/` holds `prices.h`, `prices.c` and `main.c`: bills sorted and receipted through the library, dishes tokenised reentrantly, total $7300$ cents. Every guard in that programme is a hand-written contract. This lesson rewrites the arithmetic and checks in their corrected forms — test before adding, bounds checked signed-first, one modification at a time — and then runs the broken forms beside them under `timeout`, so the difference between a promise kept and a licence taken is measured, not preached.

## Terms used in this lesson
<!-- bite: a3b97831-b2f8-422d-bb3a-00ca8ae35c96 -->

1. **Undefined behaviour (UB)**: Behaviour the standard does not define at all. A programme that invokes it has no defined meaning anywhere, including before the invocation. Signed overflow, null dereference and out-of-bounds access live here.
2. **Implementation-defined behaviour**: Behaviour the implementation chooses and must document. Legal everywhere, portable nowhere in particular — `sizeof(int)` is $4$ on the recording machine, and plain `char` is signed there.
3. **Unspecified behaviour**: Behaviour where the standard allows a range of outcomes without requiring documentation of which. The order of argument evaluation in a call is unspecified.
4. **Sequenced-before**: The modern C11 ordering relation between evaluations. Two modifications of one variable with no sequenced-before path between them are unsequenced together — and undefined.
## Terms used in this lesson: continued
<!-- bite: dd86064a-5488-44c9-856a-571616907011 -->

5. **Conflicting access**: A read and a write, or two writes, of the same scalar object, unsequenced relative to each other. One conflicting pair in an expression is UB, however innocent it looks.
6. **Strict aliasing**: The rule that an object may be accessed only through its own effective type, a compatible type, `char`/`unsigned char`, or an aggregate containing them. Accessing through an unrelated pointer type is UB.
7. **Effective type**: The type an object's storage currently acts as — from its declaration, or from the type of a value copied into it. Type punning must respect it, which is why `memcpy` is the sanctioned tool.
8. **Optimiser's assumption**: The licence to compile as if UB never happens. It is what deletes the check after the dereference and folds `a + b < a` to a question about `b` alone.

## The three kinds
<!-- bite: 2cddd1c1-6594-4401-8fb3-2deb2a3dcb88 -->

**Implementation-defined** — the implementation picks, and must document it. Legal, just not portable.

```c
sizeof(int)                 // 4 on most platforms, not guaranteed
char                        // signed on x86, unsigned on ARM
>> on a negative number     // arithmetic shift in practice
```

The recording machine measured `sizeof(int)` as $4$ and treats plain `char` as signed; both are its documented choices, and code may rely on the *documentation*, never on the value travelling.

**Unspecified** — the implementation picks, needn't document it, may vary.

```c
f(g(), h());                // which of g and h runs first
a[i++] + a[i]               // ordering within the expression
```

The second line is worse than unspecified when it bites (see Sequencing) — the example shape warns you to look, and worked example 3 shows where it crosses into undefined.

## The three kinds: undefined
<!-- bite: 3c587740-b43f-4055-a388-a513719b4bc6 -->

**Undefined** — the standard imposes **no requirements whatsoever**. The programme is meaningless.

```c
int x = INT_MAX; x + 1;     // signed overflow
*(int *)NULL;               // null dereference
arr[10] on int arr[5];      // out of bounds
```

## Seeing the three kinds and the licence
<!-- bite: 1aec49e6-fb87-4adf-a8ac-40743f9c9d99 -->

The classification, and the one licence that turns violations into strange-but-successful runs:

![Undefined behaviour in three kinds and one licence: implementation defined choices like sizeof int measured 4 here, unspecified order like argument evaluation, undefined behaviour with no requirements at all such as signed overflow, and the compiler assuming undefined behaviour never happens which on this build answered an overflow check wrongly and diverged a wide shift between O0 and O2](images/c-ub-sequencing.svg)

## What "undefined" actually licenses
<!-- bite: c9879219-1719-4b8b-acf1-d8db57f2952d -->

The crucial misconception: people read UB as "you'll get a weird value" or "it'll crash". Neither is the rule.

> The compiler is entitled to **assume undefined behaviour never happens**, and optimise on that assumption.

That assumption propagates backwards through your code and deletes things.

```c
int f(int *p) {
    int x = *p;              // dereference — so p CANNOT be null, or this is UB
    if (p == NULL) return 0; // therefore this branch is dead
    return x;
}
```

The compiler removes the null check entirely. It reasoned: "the dereference happened, so `p` isn't null, so the comparison is always false." Your safety check is gone, and the compiler was correct to remove it.

## What "undefined" actually licenses: the check, in assembly
<!-- bite: c302662e-0965-4e09-8d10-00c48b177707 -->

That deletion was inspected, not inferred. The complete programme below calls `f` only on a valid pointer, so running it is defined and prints $42$. Compiled to assembly with `gcc -S` at `-O0`, function `f` contained the comparison back to $0$ (`cmpq $0, -24(%rbp)`); at `-O2` the function was inlined and no such comparison survived anywhere:

```c
#include <stdio.h>
#include <stddef.h>

static int f(int *p) {
    int x = *p;
    if (p == NULL) return 0;
    return x;
}

int main(void) {
    int v = 42;
    printf("f(&v)=%d\n", f(&v));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra nullcheck_ub.c -o nullcheck_ub && ./nullcheck_ub
gcc -std=c17 -Wall -Wextra -O2 nullcheck_ub.c -o nullcheck_ub_o2 && ./nullcheck_ub_o2
```

```text
f(&v)=42
f(&v)=42
```

## What "undefined" actually licenses: the assembly evidence
<!-- bite: 3691d3af-f55f-4f16-8193-10c728042a8a -->

Both runs agree — on a valid input they must. The evidence is in the assembly: at `-O2` there was no null comparison left to argue with. Calling `f(NULL)` would dereference first anyway, which is the fragment's point: a guard written after the dereference it guards is no guard at all. Check first, dereference second — the sequence is the contract.

## What "undefined" actually licenses: the overflow check
<!-- bite: e5f94b53-d77f-4ac6-b9f5-73fd26d4c944 -->

```c
int add_overflows(int a, int b) {
    return a + b < a;        // "overflow check"
}
```

Signed overflow is UB, so `a + b` cannot overflow, so `a + b < a` is false whenever `b >= 0`. GCC is entitled to compile this to `return b < 0;`. The check does not work. Worked example 2 runs it with runtime inputs: on the recording build it answered $0$ — "no overflow" — for `INT_MAX` plus $1$ at both `-O0` and `-O2`, while the pre-check beside it answered $1$ correctly. Recorded on this build; the licence, not the $0$, is the portable fact.

```c
for (int i = 0; i <= n; i++) { }    // if n == INT_MAX, i++ overflows → UB
                                     // compiler may assume the loop terminates,
                                     // and generate code that doesn't
```

This is why "it worked at `-O0` and broke at `-O2`" is a classic C bug report. The behaviour didn't change; the optimiser started relying on an assumption you'd violated all along.

**UB is not a runtime event. It's a property of the programme.** Code containing UB has no defined meaning *anywhere*, including the parts before it runs.

## The catalogue
<!-- bite: 5ba231b2-1930-45d4-a4dd-37c7e24bf6f7 -->

The ones you'll actually hit, each either run in this subject's lessons or labelled fragment:

**Memory**

```c
*p                    // p uninitialised, NULL, freed, or out of bounds
arr[i]                // i outside [0, n)
free(p); *p;          // use-after-free
free(p); free(p);     // double free
return &local;        // dangling stack pointer
memcpy(dst, src, n)   // overlapping regions — use memmove
```

Run-verified across the subject: null dereference and literal writes faulted at $139$; double free aborted at $134$; use-after-free printed garbage and exited $0$; the dangling-local warning is `-Wreturn-local-addr` ([[languages/04-c/06-pointers|lesson 06]]).

## The catalogue: integers
<!-- bite: c8035745-fd24-4d44-82e8-673a60f3e2fd -->

**Integers**

```c
INT_MAX + 1           // signed overflow (unsigned wraps — that's defined)
x / 0                 // division by zero
x % 0
1 << 32               // shift >= the width of the type
1 << -1               // negative shift
-1 << 1               // shifting a negative value left (UB in C17)
INT_MIN / -1          // overflows
```

## The catalogue: sequencing, types, library
<!-- bite: 3d480703-0bff-4e5b-8c05-ae40d725be98 -->

**Sequencing**

```c
i = i++ + 1;          // multiple unsequenced modifications
a[i] = i++;
printf("%d %d", i++, i++);
```

## The catalogue: types and lifetime
<!-- bite: cf9e44db-8339-40f8-9b5d-4438e5df21ad -->

**Types and lifetime**

```c
*(float *)&int_var;              // strict aliasing violation
p[0] = 'X' on a char *p = "lit"; // modifying a string literal
printf("%d", 3.14);              // format/argument mismatch
```

## The catalogue: library misuse
<!-- bite: 263fdbb8-49fb-4286-b2c6-e789ffc4807c -->

**Library misuse**

```c
strcpy(small_buf, long_string);   // overflow
strlen(unterminated);             // reads until it finds a zero, somewhere
printf(user_input);               // format string vulnerability
```

Integer catalogue runs beyond the fragments above: `INT_MAX + 1` with runtime inputs printed the wrapped $-2147483648$ at both optimisation levels on this build (recorded, not promised — the standard licenses anything, including that); `INT_MIN / -1` as a constant printed $-2147483648$ with gcc's `integer overflow in expression of type ‘int’` warning; division by zero faulted with the arithmetic-fault signal (worked example 2's crash). The wide shift is the one clean `-O0`/`-O2` divergence reproduced here, worked example 2 below. Sequencing is worked example 3; strict aliasing is worked example 4, labelled modelled because no divergence could be reproduced.

## Strict aliasing
<!-- bite: e9f8f76f-07ac-43d7-a18f-59248feea553 -->

The one that surprises experienced programmers:

> An object may only be accessed through a pointer to its own type, a compatible type, or `char`/`unsigned char` (or an aggregate containing such elements, through its effective type).

```c
float f = 1.0f;
uint32_t bits = *(uint32_t *)&f;      // UB — strict aliasing violation
```

It usually "works" — until the optimiser assumes the `float*` and `uint32_t*` can't refer to the same memory, reorders the accesses, and produces nonsense.

## Strict aliasing: the `memcpy` answer
<!-- bite: 47e66777-170a-4ed6-a70d-e3b66703d9b5 -->

```c
uint32_t bits;
memcpy(&bits, &f, sizeof bits);        // correct, portable, and compiles to zero instructions
```

`memcpy` is the right answer for type punning. Every compiler recognises the pattern and emits nothing. A `union` is also explicitly allowed in C (though not C++).

`-fno-strict-aliasing` disables the optimisation. The Linux kernel builds with it, because too much existing code violates the rule. Worked example 4 is the honest status here: the `-Wstrict-aliasing` warning at `-O2` is real and quoted, three punning shapes were run at `-O0` and `-O2`, and **none diverged on the recording build** — so in this lesson aliasing is taught as a modelled rule with measured warnings, not as a demonstrated divergence. The rule stands on the standard; the demo stands on a warning.

## Why C has UB at all
<!-- bite: c0ea0302-4192-4ce6-afcf-8b26415eb9c7 -->

It isn't an oversight. UB exists to allow:

- **Performance.** No bounds checks, no null checks, no overflow checks. Adding them costs, and C's premise is that you don't pay for what you don't use.
- **Portability across strange hardware.** C targets machines with 9-bit bytes, no unaligned access, and unusual pointer representations. Nailing down behaviour would exclude them.
- **Optimisation.** Signed overflow being UB lets the compiler assume $i + 1 > i$, enabling loop transformations that are otherwise unsound.

The bargain: **the programmer guarantees they never invoke UB, and in exchange gets a compiler that assumes it.**

## Why C has UB at all: the bargain aged
<!-- bite: 06ba38bd-7b14-48ef-86f1-42f94da84c0e -->

That bargain was reasonable in 1972 and has aged badly, because humans don't keep the guarantee across millions of lines. The measured result is the 70% memory-safety figure — the share of serious vulnerabilities in large C/C++ codebases that are memory-safety bugs, cited since the subject's opening as the framing fact, not a number measured here. This is the entire reason [[languages/03-rust/index|Rust]] exists: same performance, but the guarantee is checked rather than assumed.

## Finding it
<!-- bite: 3b0aecbe-e6ec-440a-b823-17c4191e0fa4 -->

UB isn't a compiler error, because it's usually undecidable at compile time. So you need runtime tools:

```bash
# UndefinedBehaviorSanitizer — catches overflow, bad shifts, misalignment, and more
gcc -fsanitize=undefined -fno-omit-frame-pointer -g prog.c && ./a.out

# AddressSanitizer — out of bounds, use-after-free, double free, leaks
gcc -fsanitize=address -g prog.c && ./a.out

# Both at once
gcc -fsanitize=address,undefined -g prog.c

# Valgrind — no recompile needed; slower and finds slightly different things
valgrind --leak-check=full --track-origins=yes ./prog
```

## Finding it: what this machine could not run
<!-- bite: a9df481a-d6cc-4d8b-975f-8907f818b47d -->

Those commands are **labelled fragments for a machine that has the libraries**. On the recording machine they were attempted once and failed to link — real diagnostics, trimmed:

```text
/usr/bin/ld.bfd: cannot find /usr/lib64/libasan.so.8.0.0: No such file or directory
/usr/bin/ld.bfd: cannot find /usr/lib64/libubsan.so.1.0.0: No such file or directory
collect2: error: ld returned 1 exit status
```

And `which valgrind` finds nothing there (checked once, exit $1$ from `which`). So no sanitizer report and no valgrind report is quoted anywhere in this subject — an earlier draft of this section printed a sample `runtime error: signed integer overflow` line as if it were output; it was not output from this machine, and it is gone. What *was* measured instead: the `-Wall -Wextra` warnings quoted through the catalogue (`-Wuse-after-free`, `-Wstringop-overflow`, `-Wsequence-point`, `-Wstrict-aliasing`, `-Wsign-compare`), the assembly inspection above, and the bounded recorded runs. **These tools are dynamic** — they only find bugs on paths that actually execute. That's why sanitizers plus a decent test suite plus fuzzing is the standard combination, and why it's still weaker than a compile-time guarantee.

## Finding it: static analysis
<!-- bite: ad675a05-8faf-4ff4-a42f-fc7b02ba7321 -->

Static analysis catches a different slice:

```bash
gcc -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Wstrict-prototypes
clang --analyze prog.c
cppcheck --enable=all prog.c
scan-build make
```

## The rules
<!-- bite: 5e253d26-0dd3-4b27-b59a-15fb990c316a -->

1. **Turn on `-Wall -Wextra`, and `-Werror` in CI.** Many UB patterns produce warnings nobody enabled.
2. **Run ASan and UBSan on your test suite.** In CI, not occasionally — on a machine that has their runtime libraries.
3. **Check *before* you act.** `if (a > INT_MAX - b)`, not `if (a + b < a)`.
4. **`memcpy` for type punning.** Never a pointer cast.
5. **Don't modify a variable twice in one expression.**
6. **Never index without knowing the bound.**
7. **Don't reason from "it works."** UB that appears to work is the dangerous kind — it means the optimiser hasn't exploited it *yet*, and a compiler upgrade can turn a working program into a broken one.

> The mental model worth keeping: **the compiler is not trying to run your program. It's trying to run a program that behaves like yours on all inputs where your program is defined.** Where you invoked UB, it owes you nothing at all.

## Step 1: check before adding, in the menu
<!-- bite: e8551bc7-ddb9-4a16-abb5-63c01f8372a5 -->

In `menu/main.c` the total is guarded by a pre-check that never computes an overflowing sum, and the price bits are read by `memcpy`:

```c
static int add_overflows(int32_t a, int32_t b) {
    if (b > 0) return a > INT32_MAX - b;
    if (b < 0) return a < INT32_MIN - b;
    return 0;
}
```

**Done when** you can trace `add_overflows(INT32_MAX, 1)` to $1$ without the overflowing addition ever being evaluated — the subtraction `INT32_MAX - b` is safe by construction.

## Step 2: one modification per statement
<!-- bite: 91b96e81-b9ea-446a-9c8d-cc9b8205c16e -->

The walk counts with a plain increment statement between iterations, sequenced by the `;` — never a second modification hiding in the loop's other expressions:

```c
    while (i < nbills) {
        total += bills[i];
        i++;
    }
```

**Done when** you can point at the sequence points doing the work: the end of each full expression, where the increment is complete before the condition is tested again.

## The menu programme now keeps every promise
<!-- bite: 0bbb83b9-1574-46b9-8df6-1c13cf14094a -->

```c
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <limits.h>
#include <string.h>
#include "prices.h"

static int add_overflows(int32_t a, int32_t b) {
    if (b > 0) return a > INT32_MAX - b;
    if (b < 0) return a < INT32_MIN - b;
    return 0;
}

int main(void) {
    int32_t bills[3] = {jollof_price_cents(), rice_price_cents(), beans_price_cents()};
    printf("add 3000 + 2500 would overflow int32? %d\n", add_overflows(3000, 2500));
    printf("add INT32_MAX + 1 would overflow int32? %d\n", add_overflows(INT32_MAX, 1));

    float factor = 1.0f;
    uint32_t bits;
    memcpy(&bits, &factor, sizeof bits);
    printf("float 1.0 bits via memcpy: %08" PRIx32 "\n", bits);

    size_t nbills = sizeof bills / sizeof bills[0];
    int64_t total = 0;
    size_t i = 0;
    while (i < nbills) {
        total += bills[i];
        i++;
    }
    printf("checked total: %" PRId64 " cents after %zu sequenced steps\n", total, i);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra main.c prices.o -o menu && ./menu
```

```text
add 3000 + 2500 would overflow int32? 0
add INT32_MAX + 1 would overflow int32? 1
float 1.0 bits via memcpy: 3f800000
checked total: 7300 cents after 3 sequenced steps
```

Note the `bills[i]` read is sequenced before `i++` by the statement boundary, and the bounds test `i < nbills` is signed-correct (`size_t` against a count that came from `sizeof`, never from a signed length that could be $-1$ — worked example 1's shape, next). **Done when** all four lines match the run and you can name the promise each line keeps.

## Worked example 1: the signed/`sizeof` shape, corrected form run
<!-- bite: f6bee984-89f7-400f-8939-a9d93d6d81b8 -->

Save as `menu_sign_check.c`. This is [[languages/04-c/05-types-and-integers|lesson 05]]'s corrected shape carried whole — the bound comparison blocks, the signed-cast comparison passes, and the copy is never performed:

```c
#include <stdio.h>
#include <stddef.h>

int main(void) {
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
gcc -std=c17 -Wall -Wextra menu_sign_check.c -o menu_sign_check && ./menu_sign_check
```

```text
len blocked by sizeof check
signed check passes; as size_t len is 18446744073709551615 bytes - copy NOT done
warning: comparison of integer expressions of different signedness: ‘int’ and ‘long unsigned int’ [-Wsign-compare]
```

One line at a time. `len < sizeof(buf)`: the usual conversions convert $-1$ to `SIZE_MAX`, $18446744073709551615$, which is not less than $16$ — blocked, the correction to the usual telling, proved by the run and by the `-Wsign-compare` warning naming the conversion. `len < (int)sizeof(buf)` compares signed against signed, $-1 < 16$ is true, and the printed `(size_t)len` is the length a `memcpy` argument would then receive: the catastrophic shape, demonstrated by printing it and never copying a byte. The defence stands where [[languages/04-c/05-types-and-integers|lesson 05]] put it: check `len < 0` first, in signed territory, before anything unsigned is compared.

## Worked example 2: the overflow check that answers wrong
<!-- bite: c2718262-dc77-480d-9507-57e7e0069aad -->

Save as `ovfcheck_ub.c`. Runtime inputs, so nothing is constant-folded away before the argument is tested:

```c
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

static int wrong(int a, int b) { return a + b < a; }
static int right(int a, int b) {
    if (b > 0) return a > INT_MAX - b;
    if (b < 0) return a < INT_MIN - b;
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    int a = atoi(argv[1]);
    int b = atoi(argv[2]);
    printf("wrong %d right %d\n", wrong(a, b), right(a, b));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -O0 ovfcheck_ub.c -o ovfcheck_o0 && ./ovfcheck_o0 2147483647 1
gcc -std=c17 -Wall -Wextra -O2 ovfcheck_ub.c -o ovfcheck_o2 && ./ovfcheck_o2 2147483647 1
```

## Worked example 2: the trace — recorded, not promised
<!-- bite: 2d4376b3-42f7-4c80-b81e-a151af16e740 -->

```text
wrong 0 right 1
wrong 0 right 1
```

At both optimisation levels on the recording build, the after-the-fact check answered $0$ — "no overflow" — for `INT_MAX` plus $1$, while the pre-check answered $1$. A wrapped-sum world would have printed `wrong 1` ($-2147483648 < 2147483647$); the compiler, entitled to assume the sum cannot overflow when $b > 0$, folded the question to one about `b` and answered that instead. This is a recorded outcome of UB on one build, quoted so the licence has a face — the next compiler may produce a third answer, and all of them are conforming. The same build printed the wrapped sum itself for a bare `INT_MAX + 1` with runtime inputs, at both levels: the check's deletion, not the sum, is the demonstration.

## Worked example 2: the wide shift diverges
<!-- bite: d7f11027-7742-432f-bec2-1901ba2c8848 -->

The catalogue's one reproduced `-O0`/`-O2` divergence. Save as `shift_ub.c` — a constant shift, so the optimiser sees the width:

```c
#include <stdio.h>
int main(void) {
    int x = 1;
    int s = 32;
    printf("%d\n", x << s);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -O0 shift_ub.c -o shift_o0 && ./shift_o0
gcc -std=c17 -Wall -Wextra -O2 shift_ub.c -o shift_o2 && ./shift_o2
```

```text
1
0
```

Shifting $1$ left by $32$ in a $32$-bit `int` is UB (shift count must be less than the width). The `-O0` build printed $1$ — the hardware's masked shift count ($32 \bmod 32 = 0$) leaking through — and the `-O2` build printed $0$. Neither is promised; the pair is recorded on this build as the shape "worked at `-O0`, changed at `-O2`" takes when you catch it. With the shift taken from `argv` instead, both levels printed $1$ in a companion run — the divergence needs the constant in view, which is itself the lesson about optimisers.

## Worked example 2: division by zero
<!-- bite: e5fed8a0-fa15-4d1d-a508-055484d19dc1 -->

Division by zero, the loud one. Save as `div0_crash.c`, run under `timeout`:

```c
#include <stdio.h>
int main(void) {
    int x = 5;
    volatile int z = 0;
    printf("%d\n", x / z);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra div0_crash.c -o div0_crash && timeout 3 ./div0_crash; echo exit:$?
```

```text
timeout: the monitored command dumped core
exit:136
```

Exit $136$ is $128 + 8$: signal $8$, the arithmetic-fault signal. **Deliberate crash.** Of the catalogue's integer shapes, this is the one that reliably announces itself — enjoy the courtesy, and do not mistake it for a check.

## Worked example 3: sequencing, broken and fixed
<!-- bite: c5519317-7a48-4596-99b5-f295198630e6 -->

Save as `seq_bad_check.c`. Deliberate UB, run whole, warning quoted:

```c
#include <stdio.h>
int main(void) {
    int i = 1;
    printf("%d %d i=%d\n", i++, i++, i);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra seq_bad_check.c -o seq_bad_check && ./seq_bad_check
```

```text
warning: operation on ‘i’ may be undefined [-Wsequence-point]
2 1 i=3
```

## Worked example 3: sequencing, the C11 wording
<!-- bite: 69aa85f2-774b-4da7-916e-8792a97dcea4 -->

The modern C11 wording replaces the old sequence-point rule: evaluations are *sequenced-before* one another by statement boundaries, `;`, `&&`/`||`/`?:` and friends, and *unsequenced* otherwise. In one `printf` call, the three argument evaluations are unsequenced relative to each other (only unspecified order — no sequenced-before path). Two `i++` unsequenced modifications of one scalar, plus a read of `i` unsequenced against both, is a conflicting-access violation: UB. The recorded output read the increments right-to-left ($2$, then $1$) at both `-O0` and `-O2` on this build — recorded, not promised, and a different compiler may print `1 2` with full conformance, because no answer is defined.

## Worked example 3: sequencing, the fixed form
<!-- bite: 2611ba02-271b-404a-9298-28332fa4ad94 -->

The fix spends a statement per modification, sequencing each `i++` before the next use:

```c
#include <stdio.h>
int main(void) {
    int i = 1;
    int a = i++;
    int b = i++;
    printf("%d %d i=%d\n", a, b, i);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra seq_good_check.c -o seq_good_check && ./seq_good_check
```

```text
1 2 i=3
```

Now every modification is sequenced-before the next statement reads `i`, and $1$, $2$, $3$ is defined on every conforming compiler. The same shape was caught live in the standard-library lesson, where `printf(..., parse_long(...), v)` read `v` unsequenced against the call that wrote it and printed $0$ — argument order is unspecified, and a read racing a write in one call is the bug in modern dress.

## Worked example 4: strict aliasing, modelled honestly
<!-- bite: ae119934-40d6-46ab-a914-8f695dccb321 -->

Save as `alias_check.c`. The punning form and the sanctioned form, side by side:

```c
#include <stdio.h>
#include <stdint.h>
#include <string.h>

static float pun_skip(void) {
    float f = 1.0f;
    uint32_t bits = *(uint32_t *)&f;
    return (float)(bits >> 16);
}
static float pun_memcpy(void) {
    float f = 1.0f;
    uint32_t bits;
    memcpy(&bits, &f, sizeof bits);
    return (float)(bits >> 16);
}

int main(void) {
    printf("alias pun %.1f memcpy pun %.1f\n", pun_skip(), pun_memcpy());
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -O0 alias_check.c -o alias_o0 && ./alias_o0
gcc -std=c17 -Wall -Wextra -O2 alias_check.c -o alias_o2 && ./alias_o2
```

```text
alias pun 16256.0 memcpy pun 16256.0
alias pun 16256.0 memcpy pun 16256.0
```

## Worked example 4: strict aliasing, the verdict
<!-- bite: 68e7b4b9-29b7-452a-8796-412677848a89 -->

The `-O2` build added, trimmed: `warning: dereferencing type-punned pointer will break strict-aliasing rules [-Wstrict-aliasing]`. And that is all: **no divergence was reproduced** — three punning shapes were run at `-O0` and `-O2` during the writing of this lesson and every one printed the expected bits at both levels, including this one. So strict aliasing stands here as a modelled rule backed by a real warning and the standard's text, not as a demonstrated `-O2` failure. The `memcpy` twin needs no such caveat: it is defined, and both builds treated it identically. When a pun matters, write the copy; when you meet the warning, believe it even on a build where the numbers still come out right.

## The C in this lesson
<!-- bite: de6a7266-9b7c-4660-b542-02e2ea3df75d -->

1. **Three kinds**: implementation-defined ($4$-byte `int` here, documented), unspecified (argument order), undefined (no requirements — the licence).
2. **The licence demonstrated**: a null check deleted in `-O2` assembly after a dereference, an after-the-fact overflow check answering wrong ($0$ for `INT_MAX + 1`) at both levels while the pre-check answered $1$, and a constant wide shift printing $1$ at `-O0`, $0$ at `-O2`.
3. **Catalogue with evidence grades**: memory shapes run (faults $139$, aborts $134$, one quiet garbage read); integers run (wrapped sum recorded, fault signal $136$); sequencing run (warning, recorded output, defined fix); aliasing modelled (warning real, divergence not reproduced).
4. **Corrected shapes carried**: signed length checked before any `sizeof` comparison (`SIZE_MAX` printed, copy never done), overflow checked before adding, one modification per sequenced statement.
5. **Tooling honesty**: sanitizer commands are fragments — the recording machine cannot link them (`libasan`/`libubsan` missing) and has no Valgrind — so the measured evidence is warnings, assembly, and bounded runs.

## Common pitfalls and traps
<!-- bite: b186efef-5a97-4800-a1a1-96cdb4c50d40 -->

1. **Checking after acting.** A guard placed after the dereference, addition or index it guards is deleted or defeated by the assumption that the guarded act was safe. Check first; the order in the source is the contract.
2. **Reasoning from "it works."** The wrapped sum printed $-2147483648$ here, the wide shift printed $1$ at `-O0`, the aliasing puns printed correctly at both levels. None of those prints is evidence about the next compiler, the next optimisation level, or the next input.
## Common pitfalls and traps: continued
<!-- bite: f63917df-e323-4f52-87b9-bee236fa9634 -->

3. **Two modifications in one expression.** `i++` twice, a read racing a write in one call — unsequenced conflicting access is UB in C11's wording, whatever the old "sequence point" phrasing suggested. `gcc`'s `-Wsequence-point` warning names the line.
4. **Casting to pun types.** The warning appeared at `-O2` here and the numbers still matched; the rule does not care. `memcpy` through properly typed objects is the portable pun.
5. **Quoting tool output a machine never produced.** A sanitizer line invented for illustration reads, to a learner, as a measurement. If the runtime libraries are missing, the lesson says so and quotes the linker instead.
6. **Treating a crash as the definition.** The fault signal at $136$ and SIGSEGV at $139$ are this platform's courtesies. The definition is the absence of one.

## Check your understanding
<!-- bite: a132d3d7-17c8-4f6a-9395-fc1f17039ee2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="53a2bab9" -->
   `f` dereferences `p`, then tests `p == NULL`. At `-O2` on the recording build, what happened to the test?

   - [ ] It still runs and protects the dereference
   - [x] Assembly inspection showed no null comparison survived — the optimiser assumed the dereference proved `p` non-null
   - [ ] The programme fails to compile

   <details><summary>Answer</summary>

   The `-O0` assembly kept `cmpq $0`, the `-O2` build inlined `f` with no comparison at all. Dereferencing first makes the later guard dead by the optimiser's reasoning — check first, dereference second.

   </details>

2. <!-- q: exact id="1a736ca2" answer="136" -->
   A division-by-zero under `timeout` reports `exit:136`. The convention is $128$ plus the signal number. Type the signal number.

   <details><summary>Answer</summary>

   $8$: $136 - 128 = 8$, the arithmetic-fault signal the hardware raised for the `x / 0` in worked example 2.

   </details>

3. <!-- q: gap id="923ac2f7" answers="before" -->
   The correct overflow test asks `a > INT_MAX - b` ___ adding, because the after-the-fact form `a + b < a` evaluates the overflowing sum first.

   <details><summary>Answer</summary>

   Before. Signed overflow is UB, so the after-the-fact check's own sum is the violation — worked example 2 recorded it answering $0$ (no overflow) for `INT_MAX` plus $1$.

   </details>

4. <!-- q: open id="247c2e8c" -->
   `printf("%d %d i=%d\n", i++, i++, i);` — classify the violation in C11 terms and give the defined rewrite's output for `i = 1`.

   <details><summary>Answer</summary>

   Model answer: the argument evaluations are unsequenced relative to each other, so two modifications of `i` (and a read) conflict without a sequenced-before path — undefined behaviour, warned as `-Wsequence-point` operation on `i`. The rewrite, `int a = i++; int b = i++;` then printing `a`, `b`, `i`, is defined and prints `1 2 i=3` on every conforming compiler.

   </details>

5. <!-- q: mcq id="872d87a1" -->
   Three aliasing pun shapes at `-O0` and `-O2` on the recording build all printed the expected bits. What may this lesson honestly claim about strict aliasing?

   - [x] The rule is standard text with a real `-Wstrict-aliasing` warning at `-O2`; no divergence was reproduced here, so it is labelled modelled
   - [ ] Aliasing puns are safe because they worked
   - [ ] The `-O2` build proves the optimiser changed the answer

   <details><summary>Answer</summary>

   The first. A working pun is the dangerous kind of UB — the optimiser has not exploited it yet. The lesson claims the warning and the rule, and says plainly that its runs did not diverge.

   </details>

6. <!-- q: exact id="0cca79fc" answer="18446744073709551615" -->
   In worked example 1, the signed-cast check passes for `len = -1`. Type the length, as `size_t`, that a `memcpy` argument would then receive — the copy was printed, never performed.

   <details><summary>Answer</summary>

   $18446744073709551615$ bytes: $(size_t)(-1)$ is `SIZE_MAX` on this machine. The `len < sizeof(buf)` form blocked the same $-1$ — the corrected shape checks `< 0` first, in signed territory.

   </details>

## Check your understanding: worked problems
<!-- bite: e270fb85-eff3-4638-b3e3-cf0f3572e64a -->

1. <!-- q: exact id="20a0777e" answer="1" -->
   `right(INT_MAX, 1)` from worked example 2 uses the pre-check. Type its return value.

   <details><summary>Answer</summary>

   $1$: $b > 0$, and `INT_MAX` exceeds `INT_MAX - 1`, so the sum would overflow — answered without ever computing it. Beside it, `wrong(INT_MAX, 1)` printed $0$ on the recording build.

   </details>

2. <!-- q: exact id="e5d01804" answer="0" -->
   `1 << 32` as a constant expression, compiled `-O2` on the recording build, printed which value in worked example 2?

   <details><summary>Answer</summary>

   $0$ — against $1$ at `-O0`, the recorded divergence. Neither output is promised by the standard; the shift count reaching the type width is UB.

   </details>

3. <!-- q: gap id="543f5c92" answers="unsequenced" -->
   Two `i++` evaluations in one `printf` argument list have no sequenced-before path between them, so they are ___ relative to each other.

   <details><summary>Answer</summary>

   Unsequenced. Unguarded conflicting access between unsequenced evaluations is UB in C11's wording — the `-Wsequence-point` warning in worked example 3 names the shape.

   </details>

4. <!-- q: open id="4919e8d6" -->
   A reviewer finds `if (p == NULL) return 0;` written after `int x = *p;`. What do you tell them, citing this lesson's measurement?

   <details><summary>Answer</summary>

   Model answer: the guard is dead by construction — the dereference before it is UB for null `p`, so the optimiser is entitled to assume `p` is non-null and delete the test, which assembly inspection at `-O2` showed happening on this build (`-O0` kept its `cmpq`). Move the test before the dereference; a check after the act it checks is decoration.

   </details>

## Practice — independent task
<!-- bite: d75f0da3-3209-4c5a-9c25-67ebe293890a -->

In `menu/` and a scratch folder:

1. Run `ovfcheck_ub.c` with $40$ and $2$, and with an overflowing negative pair, recording `wrong` and `right` at both levels. Predict `right` before each run.
2. Compile `shift_ub.c` at `-O0`, `-O1`, `-O2` and `-Os`, recording each output, and restate which level's answer (if any) you would defend in review — and why the correct answer is "none".
## Practice — independent task: continued
<!-- bite: 6a6aecb6-842a-4ee6-bbf0-f09a71567490 -->

3. Rewrite `seq_bad_check.c` in the defined form, then deliberately reintroduce one unsequenced read (`printf` printing `a` beside `i++`) and capture gcc's warning.
4. Attempt the sanitizer build of `div0_crash.c` on your machine. If the runtime libraries are missing, quote the linker error verbatim in your notes instead of any invented report; if they exist, run it and record the first `runtime error` line.

**Done when** both `right` predictions matched with the `wrong` column recorded at each level, the shift outputs are tabulated with the "none defended" statement, the sequenced rewrite prints `1 2 i=3` warning-free while the re-broken version warns, and your sanitizer attempt ends in real quoted output — a report or a linker error, not a paraphrase.

## Your project so far
<!-- bite: 22834cd7-b407-4511-ad65-b1a338ce8195 -->

```text
menu/
├── main.c                  ← lesson 11: pre-checked adds, memcpy punning, sequenced walk
├── prices.h                ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
└── prices.c                ← lesson 05: definitions at exact widths; static helper total_of in int64_t
```

The standalone checks (`menu_sign_check.c`, `ovfcheck_ub.c`, `shift_ub.c`, `div0_crash.c`, `seq_bad_check.c`, `seq_good_check.c`, `alias_check.c`, `nullcheck_ub.c`) are scratch experiments, several of them deliberate UB run under `timeout` only, and are not part of the kept programme. The kept `menu/main.c` is the version with every promise in the catalogue kept.

## Tradeoffs, limits and extensions
<!-- bite: 0dbf79cc-904f-41a4-b97e-92f513eff18f -->

UB buys the optimiser its stride — no checks it must insert, no ranges it must preserve — and charges the programmer a guarantee machine-checked nowhere. The honest evidence budget of this lesson: signed-overflow-check failure and the constant-shift divergence were reproduced on the recording build; the null-check deletion was observed in assembly; sequencing was warned and recorded; strict aliasing was warned but its divergence was *not* reproduced, so it is labelled modelled. Sanitizers and Valgrind would catch much of the catalogue dynamically, but neither runs on the recording machine — sanitizer builds fail to link for missing `libasan`/`libubsan`, and Valgrind is absent — so their material here is labelled fragments, and the measured half is warnings, assembly and bounded runs. Concurrency UB (data races under threads), signals and embedded targets remain named gaps; a data race is UB of the same family, awaiting its own lesson this subject does not yet have.

## Before moving on
<!-- bite: 075c9f9f-e2aa-463f-be5f-d0020f79219c -->

The menu programme now keeps its promises by construction — checked before acting, sequenced one modification at a time, punned through `memcpy` — and can say, for each catalogue shape, whether its evidence is a reproduction, a warning, an assembly listing or a modelled rule. The next ground is organising this much C into modules a larger programme can survive: headers, opaque types, and the conventions that substitute for the features the language does not have.

**Next:** [[languages/04-c/12-modular-c-and-project-structure|12 — Modular C and Project Structure]]. The module pattern, error-handling conventions, and testing a C programme that has outgrown one file.

## Related
<!-- bite: b0e6a379-5da0-4796-aa28-2e7dce2aa62d -->
- [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]] — the sanitizers in depth
- [[languages/04-c/05-types-and-integers|Types and Integers]] — signed overflow, promotion
- [[languages/04-c/08-memory-management|Memory Management]] — the memory-related half
- [[languages/03-rust/15-unsafe-and-ffi|Rust: Unsafe]] — the same UB, confined to blocks you opt into
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 4b90112e-bb60-4165-9da2-9d62ad73e20c -->

- **Run-verified:** every complete programme here was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only — the menu programme (pre-checks $0$/$1$, `memcpy` bits `3f800000`, checked total $7300$ in $3$ sequenced steps), `menu_sign_check.c` (blocked by the `sizeof` comparison, passes under the signed cast with `SIZE_MAX` printed and never copied, one `-Wsign-compare` warning quoted trimmed), `ovfcheck_ub.c` (`wrong 0 right 1` for `INT_MAX`, $1$ at both `-O0` and `-O2` with runtime inputs — recorded outcome of UB), `shift_ub.c` (constant `1 << 32` printed $1$ at `-O0` and $0$ at `-O2` — the reproduced divergence; with an `argv` shift both levels printed $1$), `div0_crash.c` (deliberate crash under `timeout`, fault-signal exit $136$), `seq_bad_check.c` (`-Wsequence-point` warning quoted trimmed, recorded output `2 1 i=3` at both levels) and `seq_good_check.c` (defined output `1 2 i=3`), `nullcheck_ub.c` (prints $42$ at both levels on valid input; assembly inspection showed the null comparison present at `-O0` and inlined away at `-O2`), and `alias_check.c` (punning and `memcpy` twins both printing $16256.0$ at both levels, `-Wstrict-aliasing` warning at `-O2` quoted trimmed). Companion probes run and recorded in the text: a bare runtime `INT_MAX + 1` printed the wrapped $-2147483648$ at both levels, and constant `INT_MIN / -1` printed $-2147483648$ with a `-Woverflow` warning — both recorded outcomes of UB, never promised. **Corrections to the source material, verified by running it:** the sample sanitizer `runtime error` line the source printed as output was not output from any machine tried here — sanitizer builds fail to link (`cannot find /usr/lib64/libasan.so.8.0.0`, `libubsan.so.1.0.0`; quoted trimmed) and `which valgrind` finds nothing — so sanitizer/valgrind material is labelled fragments and no report is quoted. Strict aliasing is labelled modelled: three punning shapes ran at `-O0`/`-O2` without diverging on this build. The signed/`sizeof` telling is the corrected lesson-04 shape throughout: the comparison to `sizeof` blocks $-1$, the signed cast is the catastrophic form, and the copy is demonstrated by printing `SIZE_MAX`, never performed.
- **Level:** Intermediate → Advanced. **Covers:** The most misunderstood thing about C. Not "unpredictable output" — a licence for the compiler to assume your code cannot do what it does. `[reference]` material, run-verified as above; no production C project stands behind these notes yet.
