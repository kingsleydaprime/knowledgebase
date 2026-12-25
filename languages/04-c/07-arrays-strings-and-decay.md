---
id: c7dd0ab3-1886-46c0-9497-dbeaeef5c2e1
---

# Arrays, Strings and Decay

**An array is a row of same-typed values side by side in memory; decay turns its name into a pointer to its first element in most expressions.**

## Before you start
<!-- bite: ec00901a-c383-4b3d-b7ae-98104456b035 -->

You need [[languages/04-c/06-pointers|lesson 06]]'s `menu/`: the three bills walked by a pointer, the dish name walked to its terminating zero, and a total of $7300$ cents reached by stepping. You should be able to say what `sizeof(int)` measured on your machine in [[languages/04-c/05-types-and-integers|lesson 05]] and why a bare pointer carries no length.

After this lesson you will be able to:

1. State the decay rule and its three exceptions, and predict every `sizeof` a programme prints from them.
2. Explain why a function parameter written as an array is really a pointer, and pass the length alongside it.
3. Index a multidimensional array and say where each element sits in the one flat block.
4. Treat a string as a `char` array ending in `'\0'`: mutable copies, read-only literals, and the `+ 1` its allocation needs.
5. Copy text with `snprintf` instead of the unbounded functions, and spot the buffer overflow each avoided function invites.

## What arrays and decay are
<!-- bite: 49882974-1528-457c-ae11-0bdcc7fa9b39 -->

[[languages/04-c/06-pointers|Lesson 06]] ended by walking a `char` array whose end was a convention, not a length: step until the zero byte, print nothing for it, stop. What made that walk possible, and what makes it risky, is the subject here. An array in C is only a row of same-typed values laid out next to each other — no wrapper, no length tag, no checks. And in almost every expression its name quietly becomes a pointer to the row's first element. That conversion is decay, and once you see exactly where it happens and where it refuses to, most array surprises in C stop being surprises.

## Think of it like this
<!-- bite: a5c9a60e-961e-4eff-ae6c-6e7d73cf9b81 -->

Think of a row of numbered lockers in a cloakroom, all holding the same kind of thing. Name the row and everyone knows which end to start at. Nobody writes the row's length on the lockers, so anyone sent to empty them must be told how many there are, or they will keep opening lockers past the end of the row into a stranger's things.

**Where the analogy stops working.** Lockers are a physical row with a real end, and an attendant can see it. A C array's end exists too, but the moment its name is used as a pointer, the length is gone from the value itself. Nothing in the pointer counts the lockers for you.

## Where we stopped
<!-- bite: 5d0de1bd-6139-496d-b3f5-f1b3ca732665 -->

`menu/` holds `prices.h`, `prices.c` and `main.c`: the bills $3000$, $2500$, $1800$ walked by pointer to a $7300$ cent total, the VAT line, and `"jollof"` walked to its terminator. This lesson keeps the same total but reaches it through the array itself — its element count by `sizeof`, its name decaying where it decays — and turns the dish name into a labelled string built with `snprintf`. Allocating arrays of a size decided at run time is the next lesson's ground; here every array is declared where its size is known.

## Terms used in this lesson
<!-- bite: 53503576-83e8-497d-b12c-cfe80a1a5517 -->

1. **Array**: A row of values of one type stored next to each other. `int a[5]` is five `int`s in a row; `a[0]` is the first, `a[4]` the last.
2. **Decay**: The automatic conversion of an array's name to a pointer to its first element, which happens in almost every expression. `int *p = a;` works because `a` decays to `&a[0]`.
3. **String (in C)**: Not a type. A `char` array whose last useful byte is the terminator `'\0'`, a zero byte marking the end. `"jollof"` as an array is seven bytes: six letters and the zero.
4. **String literal**: Text written in quotes in the source, such as `"jollof"`. It lives in read-only storage; a `char *` to it must not be written through.
## Terms used in this lesson: continued
<!-- bite: 65e78e41-968a-4ecd-8665-2457a028e265 -->

5. **Contiguous**: Stored next to each other with nothing between. Array elements are contiguous, which is why one pointer can walk the whole row.
6. **Row-major**: For a multidimensional array, the layout where the last index moves fastest: all of row $0$, then all of row $1$. `grid[1][2]` sits $(1 \times 4) + 2$ elements along in a $4$-column grid.
7. **Variable-length array (VLA)**: An array whose size is computed when its block is entered, such as `int a[n];`. C11 made VLAs optional, and this lesson's advice is to avoid them: a wild size lands on the stack with no failure return to check.
8. **Element count**: The number of elements in an array, got while it is still an array by `sizeof a / sizeof a[0]`. Once the name has decayed to a pointer, this is unrecoverable from the pointer alone.

## Arrays
<!-- bite: f4089a54-90cf-40c4-8f47-2d75e5201567 -->

```c
int a[5];                          // uninitialised — contains garbage
int a[5] = {1, 2, 3, 4, 5};
int a[5] = {0};                    // ALL elements zero — the idiom
int a[]  = {1, 2, 3};              // size inferred: 3
int a[5] = {[2] = 30, [4] = 50};   // designated initialisers (C99)
```

The count idiom, which only works while `a` is still seen as an array:

```c
size_t n = sizeof a / sizeof a[0]; // element count
```

Arrays are contiguous, fixed in size where declared (unless a VLA), and **there is no bounds checking**:

```c
int a[5];
a[10] = 1;        // compiles, no warning promised — writes past the row
a[-1] = 1;        // also writes somewhere it should not
```

An array carries **no length information at runtime**. `sizeof` works at compile time only, and only while the compiler can see the array's declaration — which, in a function that received the array, it cannot. That sentence is the whole trap of the next section.

## Decay — the rule that explains everything
<!-- bite: 97a2158f-99c0-4cc4-95c2-716224347d78 -->

> **In almost every expression, an array's name converts to a pointer to its first element.**

```c
int a[5];
int *p = a;          // implicit — a decays to &a[0]
a[2] == *(a + 2)     // indexing IS pointer arithmetic
```

The three exceptions where an array stays an array:

1. `sizeof a` — the whole array's size in bytes.
2. `&a` — the address of the whole array, a pointer to the array rather than to its first element.
3. A string literal initialising a `char` array: `char s[] = "hello";` copies the literal's bytes, terminator included, into a real array `s` of $6$ bytes.

Everywhere else, decay. The exceptions are exactly the places where a programmer needs the array *as* an array, which is why they exist.

## Decay — the rule that explains everything: parameters
<!-- bite: d8432bff-61cb-4493-9103-7dd6deedc30b -->

Decay is why this is a trap — a fragment, not a runnable programme:

```c
void f(int arr[5]) {                      // looks like it takes an array of 5
    printf("%zu\n", sizeof arr);          // 8 — it's an int*, not an array
}

int main(void) {
    int a[5];
    printf("%zu\n", sizeof a);            // 20 — here it IS an array
    f(a);
}
```

**Arrays are never passed by value in C.** `void f(int arr[5])`, `void f(int arr[])` and `void f(int *arr)` are the *same declaration*. The `5` is documentation the compiler discards — modern gcc even warns (`-Wsizeof-array-argument`, quoted in worked example 1) when `sizeof` is taken on such a parameter.

## Decay — the rule that explains everything: pass the length
<!-- bite: 36833133-5d8b-4a97-b676-d959c0849af3 -->

The consequence, which is the root of a whole bug class:

> **A function receiving an array cannot know its size. You must pass the length.**

```c
void process(const int *arr, size_t n);       // the only correct shape
```

Every buffer overflow starts with someone not doing this, or passing the wrong $n$.

## Decay — the rule that explains everything: keeping the whole array
<!-- bite: b5306c20-3ad6-47f0-9471-988cfa9e401c -->

To keep a real array, pass a pointer to it:

```c
void f(int (*arr)[5]) { printf("%zu\n", sizeof *arr); }   // 20
f(&a);
```

Rarely used, but it's what makes `int (*)[5]` comprehensible when you meet it. Worked example 1 runs all three shapes and prints $20$, $8$ and $20$.

## Seeing the decay rule
<!-- bite: caf55322-1bb5-4256-b4b4-46d060b05480 -->

One picture for the rule: where the array survives, and where it has already become a pointer.

![Decay and its exceptions for int a 5 on the recording machine: a real array gives sizeof 20 bytes and its address is a pointer to the whole array, in most expressions the name decays to a pointer to the first element, a parameter declared as an array is that pointer so its sizeof is 8 and the length is lost, and a pointer to an array keeps the whole array size 20](images/c-array-decay.svg)

## Multidimensional arrays
<!-- bite: 49ebea7f-9c45-46db-ae68-b0913b09a0d8 -->

```c
int grid[3][4];              // 3 rows of 4 — CONTIGUOUS, row-major
grid[1][2] = 5;
```

The memory is one flat block of $12$ ints. `grid[1][2]` is `*(*(grid + 1) + 2)`, which is offset $1 \times 4 + 2 = 6$ elements along. Worked example 1 measures the whole grid: $48$ bytes, $16$ per row, and that offset of $6$.

Decay applies to the *first* dimension only, so a parameter must specify the rest:

```c
void f(int g[][4], size_t rows);      // the 4 is REQUIRED — it's the row stride
void f(int (*g)[4], size_t rows);     // identical
```

Because the block is contiguous and row-major, walking rows-then-columns touches memory in the order it is laid out, and walking columns-then-rows strides across it. No timing is claimed here — nothing was benchmarked — but the layout fact is the reason the row-wise walk is the natural one, and the reason memory layout matters at all.

## Multidimensional arrays: an array of pointers
<!-- bite: 7ebf1ac8-ca22-4acb-94ad-d99272ddf6a0 -->

An "array of pointers" is a genuinely different thing:

```c
int *rows[3];               // 3 pointers, each to a separately allocated row — NOT contiguous
```

## Strings are a convention
<!-- bite: 6bca8d30-e28e-41aa-9d15-a67c0a72114e -->

**C has no string type.** A "string" is a `char` array whose end is marked by a `'\0'` byte.

```c
char s[] = "hello";        // 6 bytes: 'h','e','l','l','o','\0' — MUTABLE copy
char *p  = "hello";        // pointer to a string LITERAL — read-only, do not modify
const char *p = "hello";   // correct: say so
```

The first line copies the literal into your own array — exception three of decay, in action — so writing `s[0] = 'H'` writes your copy and printed `Hello` in worked example 1. The second line points into read-only storage.

**Always declare string-literal pointers `const char *`.** C++ requires it; C allows the unsafe form for historical reasons.

The NUL terminator means:

- **Length is $O(n)$** — `strlen` walks until it finds the zero.
- **A string cannot contain a zero byte**, which is why binary data needs a pointer + length.
- **Lose the terminator and every string function runs off the end** looking for one.

## Strings are a convention: the literal bite back
<!-- bite: 1b2cbec9-4aaf-4786-9429-852237a74578 -->

Casting the `const` away and writing is undefined behaviour.

## Strings are a convention: the deliberate crash
<!-- bite: 2ba2da7b-29a0-42fa-88d4-4fb6b8f118dd -->

This programme does exactly that, deliberately, under `timeout`:

```c
#include <stdio.h>
int main(void) {
    char *p = (char *)"jollof";
    p[0] = 'X';
    printf("%s\n", p);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra litcrash.c -o litcrash && timeout 3 ./litcrash; echo exit:$?
```

```text
timeout: the monitored command dumped core
exit:139
```

Exit $139$ is $128 + 11$, signal $11$, SIGSEGV. **Deliberate crash, run it yourself with timeout** — the `timeout` wrapper keeps a crashing programme from touching your session. The wording to keep is not "literals segfault" (that is this machine's arrangement, also seen in [[languages/04-c/06-pointers|lesson 06]]) but "modifying a string literal is undefined behaviour, and the `const` is what stops you at compile time."

## `<string.h>`, and which functions to avoid
<!-- bite: 10179a0c-7f7e-47b1-9458-9727bc953c3b -->

```c
size_t strlen(const char *s);
char  *strcpy(char *dst, const char *src);          // no bounds check
char  *strncpy(char *dst, const char *src, size_t n); // may not NUL-terminate
char  *strcat(char *dst, const char *src);          // no bounds check
int    strcmp(const char *a, const char *b);        // 0 if equal
char  *strchr(const char *s, int c);
char  *strstr(const char *h, const char *n);
void  *memcpy(void *dst, const void *src, size_t n);   // regions must NOT overlap
void  *memmove(void *dst, const void *src, size_t n);  // overlap is fine
void  *memset(void *s, int c, size_t n);
int    memcmp(const void *a, const void *b, size_t n);
```

`strcpy` and `strcat` cannot know the destination's size — a pointer arrives with no length, decay again — so they copy until the source's zero byte, whatever lies past the buffer.

## `<string.h>`, and which functions to avoid: copying safely
<!-- bite: 0f7b2a2d-9e31-4c6a-b8d5-2f4e6a1c9d3b -->

**This is the buffer overflow**, and it is the single most exploited bug class in the history of computing. Overflow a stack buffer and you can overwrite the saved return address, redirecting execution to code of the attacker's choosing.

`strncpy` is the classic wrong fix — worked example 2 prints its last byte as $57$, the digit `9`, not a zero: when the source is longer than $n$ it truncates *without* a NUL, and a following `%s` keeps reading. `strncpy` was designed for fixed-width records, not for safe copying.

## `<string.h>`, and which functions to avoid: the safe copy
<!-- bite: 36d33599-e79b-4c77-9df3-bdf764ddf0a0 -->

**What to use:**

```c
snprintf(buf, sizeof buf, "%s", src);    // always NUL-terminates; portable; use this

strlcpy(dst, src, sizeof dst);           // BSD/glibc; truncates AND terminates
strlcat(dst, src, sizeof dst);
```

The `strlcpy` pair is a labelled fragment here: on the recording machine it needed `-D_DEFAULT_SOURCE` under `-std=c17` to be declared at all, and then printed `dst=[hell] n=11` for a $5$-byte buffer — run-verified there, not portable C17. `snprintf` is the portable answer for both copy and concatenate. It returns the length it *wanted* to write, so you can detect truncation:

```c
int n = snprintf(buf, sizeof buf, "%s/%s", dir, file);
if (n < 0 || (size_t)n >= sizeof buf) { /* truncated */ }
```

## `<string.h>`, and which functions to avoid: `fgets` instead of `gets`
<!-- bite: 58fd6547-4718-4283-86ff-3868336f967e -->

**Never use `gets`.** It was removed from the language in C11 because there is no safe way to call it. Use `fgets`:

```c
char line[256];
if (fgets(line, sizeof line, stdin)) {
    line[strcspn(line, "\n")] = '\0';   // fgets KEEPS the newline; strip it
}
```

That last listing is a fragment — the running version belongs to the standard-library lesson — but the strip-the-newline line is the part everyone forgets.

## The `sizeof` trap
<!-- bite: f760dc8d-f430-49c8-b42e-411f725b4db8 -->

```c
void f(char *buf) {
    snprintf(buf, sizeof buf, "...");   // WRONG — sizeof a pointer is 8
}
```

`sizeof buf` inside the function is the pointer's size, not the buffer's. Decay again. This is why buffer size must be a parameter:

```c
void f(char *buf, size_t bufsz) {
    snprintf(buf, bufsz, "...");
}
```

`sizeof buf` is only correct where `buf` is a declared array in scope.

## Off-by-one, and the `+ 1`
<!-- bite: 0244af6d-60d6-4f9a-ba87-86730eef6f25 -->

```c
char *dup = malloc(strlen(s));          // WRONG — no room for '\0'
char *dup = malloc(strlen(s) + 1);      // correct
strcpy(dup, s);
```

Forgetting `+ 1` for the terminator is probably the most common single C bug. `strdup` does it for you and is in POSIX (and C23). Worked example 2 allocates exactly the `+ 1` form and prints the byte count it needed.

## Unicode
<!-- bite: a5567480-8309-492c-8af3-6a9c9f73a8e5 -->

`char` is a byte. A UTF-8 code point is $1$–$4$ bytes, so `strlen("héllo")` is $6$ — bytes, not characters. Worked example 1 prints exactly that $6$: the `é` is two bytes.

C's standard library has essentially no UTF-8 support. `wchar_t` is $2$ bytes on Windows and $4$ on Linux and is best avoided. In practice: treat strings as UTF-8 bytes, use a library (ICU, utf8proc) if you need real text processing, and never index into a string by "character".

Both [[languages/02-go/02-language-fundamentals|Go]] and [[languages/03-rust/02-language-fundamentals|Rust]] make strings UTF-8 by definition and refuse or discourage byte indexing. C gives you bytes and no opinion.

## Step 1: the bills counted by `sizeof`
<!-- bite: e1785714-48cd-46e8-a3c4-e1e21715303c -->

In `menu/main.c`, replace the hard-coded walk bound with the count idiom, used while `bills` is still a real array in `main`:

```c
    int32_t bills[3] = {jollof_price_cents(), rice_price_cents(), beans_price_cents()};
    size_t nbills = sizeof bills / sizeof bills[0];
    int64_t total = 0;
    for (size_t i = 0; i < nbills; i++) {
        total += bills[i];
    }
```

**Done when** you can say why this `sizeof` is honest here and the same line inside a helper taking `int32_t *bills` would silently give $8$ divided by $4$, which is $2$, not $3$.

## Step 2: a dish name you may change, and a label built safely
<!-- bite: 8314a8a5-9efb-4e8b-a4af-277b0baf9825 -->

```c
    char dish[] = "jollof";
    dish[0] = 'J';
    char label[64];
    int n = snprintf(label, sizeof label, "%s: %" PRId64 " cents for one of each", dish, total);
```

`dish` is your own array (decay exception three), so the write is legal; `label` gets its size from a real array in scope, so `sizeof label` is $64$ here — and would be $8$ the moment this code moved into a function taking `char *label`.

**Done when** you can predict `n` before running: it is the length the full label wanted, terminator excluded.

## The menu programme now counts and labels
<!-- bite: 9bfbd576-bae7-44fd-b9ad-c52399feb699 -->

The complete `menu/main.c` after Steps 1 and 2. Save it whole and run it (with `prices.o` built as in [[languages/04-c/06-pointers|lesson 06]]):

```c
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <string.h>
#include "prices.h"

int main(void) {
    int32_t bills[3] = {jollof_price_cents(), rice_price_cents(), beans_price_cents()};
    size_t nbills = sizeof bills / sizeof bills[0];
    int64_t total = 0;
    for (size_t i = 0; i < nbills; i++) {
        total += bills[i];
    }
    char dish[] = "jollof";
    dish[0] = 'J';
    char label[64];
    int n = snprintf(label, sizeof label, "%s: %" PRId64 " cents for one of each", dish, total);
    printf("bills count %zu total %" PRId64 "\n", nbills, total);
    printf("dish copy: %s (sizeof %zu, strlen %zu)\n", dish, sizeof dish, strlen(dish));
    printf("label: %s\n", label);
    printf("snprintf wanted %d label capacity %zu\n", n, sizeof label);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra main.c prices.o -o menu && ./menu
```

```text
bills count 3 total 7300
dish copy: Jollof (sizeof 7, strlen 6)
label: Jollof: 7300 cents for one of each
snprintf wanted 34 label capacity 64
```

**Done when** the output shows count $3$ from the idiom, copy size $7$ against length $6$, and `n` at $34$ with room to spare at $64$.

## Worked example 1: decay, measured
<!-- bite: ea265128-d2ac-4c9a-9119-c1a455c4ee71 -->

Save as `decay_check.c`. Compiling it produces one intentional warning, quoted trimmed in the trace bite:

```c
#include <stdio.h>
#include <string.h>
#include <stddef.h>

static void f_param(int arr[5]) {
    printf("param sizeof arr: %zu\n", sizeof arr);
}
static void f_ptr(int (*arr)[5]) {
    printf("ptr-to-array sizeof *arr: %zu\n", sizeof *arr);
}

int main(void) {
    int a[5] = {10, 20, 30, 40, 50};
    printf("sizeof a: %zu\n", sizeof a);
    printf("sizeof &a: %zu\n", sizeof &a);
    printf("a+1 elem diff: %td\n", (a + 1) - a);
    f_param(a);
    f_ptr(&a);
    printf("count via size: %zu\n", sizeof a / sizeof a[0]);

    int grid[3][4] = {{1, 2, 3, 4}, {5, 6, 7, 8}, {9, 10, 11, 12}};
    printf("sizeof grid: %zu row: %zu elem: %zu\n",
           sizeof grid, sizeof grid[0], sizeof grid[0][0]);
    printf("grid[1][2]=%d offset elems %td\n", grid[1][2], &grid[1][2] - &grid[0][0]);

    char s[] = "hello";
    printf("sizeof s: %zu strlen: %zu s=%s\n", sizeof s, strlen(s), s);
    s[0] = 'H';
    printf("mutated copy: %s\n", s);
    const char *p = "hello";
    printf("sizeof p: %zu strlen p: %zu\n", sizeof p, strlen(p));
    printf("utf8 bytes strlen: %zu\n", strlen("héllo"));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra decay_check.c -o decay_check && ./decay_check
```

## Worked example 1: the trace, warning included
<!-- bite: 4736ae0a-98a7-4a9e-b57a-bd4f8bb8dfda -->

```text
sizeof a: 20
sizeof &a: 8
a+1 elem diff: 1
param sizeof arr: 8
ptr-to-array sizeof *arr: 20
count via size: 5
sizeof grid: 48 row: 16 elem: 4
grid[1][2]=7 offset elems 6
sizeof s: 6 strlen: 5 s=hello
mutated copy: Hello
sizeof p: 8 strlen p: 5
utf8 bytes strlen: 6
```

The compile also printed, trimmed to its verdict:

```text
warning: ‘sizeof’ on array function parameter ‘arr’ will return size of ‘int *’ [-Wsizeof-array-argument]
```

## Worked example 1: the trace, warning included: the numbers
<!-- bite: 64266f7f-c9b7-4e5a-bfca-756bf968d36f -->

One number at a time: in `main`, `a` is an array, so $5 \times 4 = 20$ bytes. `&a` is a pointer (to the whole array), and a pointer measured $8$ on this machine. Inside the parameter function, decay already happened at the call: `arr` is an `int *`, so $8$. Inside the pointer-to-array function, `*arr` is the whole array again, so $20$. The count idiom gives $5$ only in `main`. The grid is one block: $48$ bytes, $16$ a row, and `grid[1][2]` — value $7$ — sits $6$ elements along, $1 \times 4 + 2$. The copy `s` holds $6$ bytes against a length of $5$, takes the write, and prints `Hello`; the pointer `p` measures $8$ while pointing at the same $5$ letters plus terminator. And `"héllo"` measures $6$ bytes, because `é` is two.

## Worked example 2: copying without the overflow
<!-- bite: be4c9154-7ccc-4e28-a492-0450a5daf541 -->

Save as `string_copy_check.c`:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int build_label(char *dst, size_t cap, const char *src) {
    int n = snprintf(dst, cap, "%s", src);
    if (n < 0 || (size_t)n >= cap) return -1;
    return 0;
}

int main(void) {
    char buf[10];
    const char *src = "0123456789abc";
    strncpy(buf, src, sizeof buf);
    printf("strncpy last byte: %d (NUL is 0)\n", (unsigned char)buf[9]);

    char small[32];
    printf("build_label long src rc: %d\n",
           build_label(small, sizeof small, "hello world"));
    char tiny[5];
    printf("build_label tiny buffer rc: %d contents [%s]\n",
           build_label(tiny, sizeof tiny, "hello world"), tiny);

    const char *dish = "jollof";
    char *dup = malloc(strlen(dish) + 1);
    if (!dup) return 1;
    strcpy(dup, dish);
    printf("dup needs %zu bytes, got: %s\n", strlen(dish) + 1, dup);
    free(dup);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra string_copy_check.c -o string_copy_check && ./string_copy_check
```

## Worked example 2: the trace
<!-- bite: f57278ac-a46a-40cd-924c-88c66f2c170b -->

```text
strncpy last byte: 57
build_label long src rc: 0
build_label tiny buffer rc: -1 contents [hell]
dup needs 7 bytes, got: jollof
```

`strncpy` with $n = 10$ into a $10$-byte buffer copied ten source bytes and no terminator: byte $9$ is $57$, the digit `9`. `build_label` with room returns $0$; with a $5$-byte buffer `snprintf` still terminates (`hell`) but reports it wanted $11$ characters, so the wrapper returns $-1$ — truncation detected, not silent. The allocation asks for $6 + 1 = 7$ bytes, and the one `strcpy` in the programme is safe precisely because the destination's size is known to the byte.

## Worked example 3: the `strcpy` overflow, crashing
<!-- bite: 1e78d65e-07ae-4391-8a51-20aa2f040917 -->

Save as `strcpy_stack.c`. This is the overflow from the `<string.h>` section, as a complete programme, run under `timeout`:

```c
#include <stdio.h>
#include <string.h>
int main(void) {
    char buf[10];
    printf("about to strcpy into 10-byte buf\n");
    fflush(stdout);
    strcpy(buf, "this is much longer than ten bytes");
    printf("survived [%s]\n", buf);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra strcpy_stack.c -o strcpy_stack && timeout 3 ./strcpy_stack; echo exit:$?
```

```text
warning: ‘__builtin_memcpy’ writing 35 bytes into a region of size 10 overflows the destination [-Wstringop-overflow=]
about to strcpy into 10-byte buf
timeout: the monitored command dumped core
exit:139
```

The warning is the compiler measuring the source literal against the known destination — exactly the measurement `strcpy` itself cannot make. The run then segfaulted, exit $139$, recorded on this build: the words past byte $10$ overwrote the stack frame, saved return address included. **Deliberate crash.** A smaller overflow can survive and corrupt quietly, which is worse, not better — the crash is the lucky mismatch between this string and this frame.

## The C in this lesson
<!-- bite: 9085a02d-74a6-4740-bfc4-0705cd4f4b0d -->

1. **Decay with three exceptions**: name to first-element pointer almost everywhere; `sizeof`, `&`, and literal-to-array initialisation keep the array.
2. **Parameters are pointers**: `arr[5]`, `arr[]` and `int *arr` are one declaration; the length travels as a separate `size_t`, or it does not travel at all.
3. **Multidimensional decay**: first dimension only, so `int g[][4]` keeps the row stride $4$ and `grid[1][2]` is element $6$ of one flat block.
4. **Strings are a convention**: a mutable array copy you own, a read-only literal you point at with `const char *`, and a terminator every length-measuring function depends on.
5. **Bounded copying**: `snprintf` with its return value checked, buffer sizes passed beside pointers, and the `+ 1` in every string allocation.

## Practical rules
<!-- bite: 95d4d644-6837-47da-b1f2-563832074602 -->

1. **Always pass the buffer size** alongside a pointer.
2. **`snprintf` over `strcpy`/`strcat`/`sprintf`.** Never `gets`.
3. **`const char *` for string literals.**
4. **Remember the `+ 1`.**
5. **`sizeof arr` only where `arr` is a real array in scope.**
6. **Check `snprintf`'s return value** if truncation matters.
7. **`memmove` when regions might overlap.**

## Common pitfalls and traps
<!-- bite: 75c2d6d7-15c4-4333-a147-b77735e7078e -->

1. **Trusting `sizeof` on a parameter.** It is $8$, the pointer, every time — gcc warns (`-Wsizeof-array-argument` when the parameter is spelled as an array), and the count idiom then divides $8$ by an element size and invents a wrong length with no error.
2. **Writing through a string literal.** `char *p = "lit"; p[0] = 'X';` is undefined behaviour; on the recording machine it segfaulted. The fix is one word: `const char *`, or a real copy `char s[] = "lit"`.
## Common pitfalls and traps: continued
<!-- bite: 5decd203-1123-41ba-b8a3-5663d10e188e -->

3. **Reaching for `strncpy` as the safe copy.** It truncates without terminating when the source is too long — byte $57$ where the zero should be, measured in worked example 2.
4. **Indexing by "character" in UTF-8 text.** `strlen("héllo")` is $6$ bytes; index $2$ is the second byte of `é`, not a letter boundary you can print.
5. **Allocating `strlen(s)` bytes for a copy of `s`.** The terminator needs its byte: $+1$, always.
6. **Confusing `int *rows[3]` with a grid.** Three pointers to separate allocations agree with `int rows[3][4]` in no layout sense; only the second is one flat, row-major block.

## Check your understanding
<!-- bite: ed17aa35-d320-4f99-a97f-678689d34572 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1fa6a531" -->
   In `int *p = a;` where `a` is `int a[5]`, why does no cast appear?

   - [ ] `p` becomes a copy of the whole array
   - [x] `a` decays to `&a[0]`, an `int *`, which is what `p` declares
   - [ ] C copies arrays into pointers when they share a name

   <details><summary>Answer</summary>

   Decay. In almost every expression the array's name converts to a pointer to its first element, so the declaration type-checks with nothing written.

   </details>

2. <!-- q: exact id="f0457ac0" answer="8" -->
   `void f(int arr[5])` prints `sizeof arr`. On the recording machine, type the number it prints.

   <details><summary>Answer</summary>

   $8$. The parameter decayed at the call, so `arr` is an `int *` there — worked example 1 printed $8$ inside `f_param` against $20$ in `main`.

   </details>

3. <!-- q: mcq id="63722295" -->
   Which expression keeps the array an array?

   - [ ] `a + 0`
   - [ ] `*a`
   - [x] `sizeof a`

   <details><summary>Answer</summary>

   `sizeof a` is one of the three exceptions, with `&a` and literal-to-array initialisation. `a + 0` and `*a` both go through the decayed pointer.

   </details>

4. <!-- q: gap id="33af5255" answers="const char" -->
   A pointer to a string literal should be declared ___ * so the compiler rejects writes through it.

   <details><summary>Answer</summary>

   `const char`. Writing through the literal is undefined behaviour — the deliberate crash in this lesson segfaulted at exit $139$ on the recording machine — and the qualifier turns that run-time fault into a compile-time error.

   </details>

5. <!-- q: open id="a879cd11" -->
   Why must a function that receives an array also receive its length, in one or two sentences?

   <details><summary>Answer</summary>

   Model answer: decay turns the array into a pointer to its first element, and a pointer carries no length, so the callee cannot know where the row ends from the pointer alone. Passing `size_t n` alongside is the only correct shape; every overflow from a missing or wrong $n$ starts here.

   </details>

6. <!-- q: exact id="19371ffa" answer="6" -->
   Type the value of `strlen("héllo")` when `é` is stored as two UTF-8 bytes.

   <details><summary>Answer</summary>

   $6$: five letters, but six bytes, because `é` takes two. Worked example 1 printed $6$ — C counts bytes, never characters.

   </details>

## Check your understanding: worked problems
<!-- bite: 2fd54934-09e1-4413-a029-38fd2959dd2d -->

1. <!-- q: exact id="2de0f7d7" answer="6" -->
   `int grid[3][4]` holds values $1$ to $12$ in row-major order. Type the element offset of `grid[1][2]` from `grid[0][0]`, in elements.

   <details><summary>Answer</summary>

   $6$ elements: one whole row of $4$, then $2$ more — $1 \times 4 + 2 = 6$. Worked example 1 printed offset $6$ (and value $7$ at that offset).

   </details>

2. <!-- q: exact id="912d6401" answer="48" -->
   On the recording machine `int` is $4$ bytes. Type `sizeof grid` for `int grid[3][4]`, in bytes.

   <details><summary>Answer</summary>

   $48$: $3 \times 4$ elements $\times$ $4$ bytes $= 48$ — the run's first grid line.

   </details>

3. <!-- q: exact id="17cf561d" answer="6" -->
   `char tiny[5]; int n = snprintf(tiny, sizeof tiny, "%s", "jollof");`. Type the value of `n`.

   <details><summary>Answer</summary>

   $6$. `snprintf` returns the length it wanted to write, excluding the terminator — $6$ letters — which is how the wrapper in worked example 2 detects truncation ($6 \geq 5$).

   </details>

4. <!-- q: gap id="52fae77b" answers="6" -->
   `char s[] = "hello";` — `sizeof s` is ___ bytes: five letters plus the terminator.

   <details><summary>Answer</summary>

   $6$: five letters plus `'\0'` is $6$ bytes, which is what worked example 1 printed for `sizeof s` — one more than `strlen(s)` at $5$.

   </details>

## Practice — independent task
<!-- bite: f6987885-2fe5-472f-bbc9-f81e04302d16 -->

In `menu/` and a scratch folder:

1. Change `bills` in `menu/main.c` to four elements by adding a fourth price function in the lesson-04 style, and confirm the `sizeof` count picks it up with no bound edited by hand. Predict the new count and total before running.
2. In `decay_check.c`, add a `char *` parameter and print `sizeof` on it, then compare with the array parameter case. Predict both numbers first.
## Practice — independent task: continued
<!-- bite: bfe2956b-627c-4f49-bb08-732e2a45ca6f -->

3. Rewrite `build_label` to also concatenate a suffix with a second `%s`, then feed it a source too long for the buffer and check the truncation return path fires.
4. Reproduce the literal-write crash under `timeout` from a five-line scratch programme, then fix it two ways — `const char *`, and a real `char s[]` copy — and say which one the compiler now protects.

**Done when** the four-bill programme prints your predicted count and total, both `sizeof` predictions matched, the truncation path returned your predicted code, and the fixed literal programme compiles with the qualifier doing the protecting.

## Your project so far
<!-- bite: 16060857-faf5-429c-8716-260badaab705 -->

```text
menu/
├── main.c                  ← lesson 07: bills counted by sizeof, dish copy mutated, label built with snprintf
├── prices.h                ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
└── prices.c                ← lesson 05: definitions at exact widths; static helper total_of in int64_t
```

The standalone checks (`decay_check.c`, `string_copy_check.c`, and the deliberate-crash `litcrash.c` and `strcpy_stack.c`) are scratch experiments, not part of the kept programme. The crash programmes exist to be run under `timeout` only.

## Tradeoffs, limits and extensions
<!-- bite: 4ee73614-f3d2-4aae-8a7e-9c0e757fac2e -->

Arrays plus decay buy the walk — over data laid out elsewhere, in rows the caller chooses — at the price of carrying no length, which every API in this lesson then passes by hand beside the pointer. The honest limits: a VLA can be sized from a run-time value and lands on the stack with nothing to check, so it is named and avoided here rather than exercised; real UTF-8 text work needs a library this subject does not build; and a pointer-plus-length pair is still two values a caller can disagree about, the gap a slice type closes by construction in other languages. The row-major cache remark in the multidimensional section is a layout fact, not a measurement — no benchmark was run for it.

## Before moving on
<!-- bite: b6a54987-f5a1-47dc-b092-c570023449bc -->

The programme can now count a real array, decay it knowingly, copy text within bounds, and say exactly where each string byte lives. One thing it still cannot do: decide the size of its storage when the food arrives — three dishes today, thirty tomorrow. Asking the heap for memory of a size known only at run time, and handing it back without leaking, double-freeing or using it after free, is next.

**Next:** [[languages/04-c/08-memory-management|08 — Memory Management]]. `malloc`, `calloc`, `realloc` and `free` as contracts, with the heap failures demonstrated under a counting harness.

## Related
<!-- bite: b76acc80-4df2-44b3-aabf-0047a9fe36f7 -->
- [[languages/04-c/06-pointers|Pointers]] — what arrays decay into
- [[languages/04-c/08-memory-management|Memory Management]] — allocating for strings
- [[cybersecurity/06-attacks-and-threats/04-password-malware-and-exploits|Exploits]] — where buffer overflows lead
- [[languages/03-rust/04-borrowing-and-references|Rust: Slices]] — a pointer that carries its length
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: fdc78b76-4792-4f4c-a88b-38ba87e97b5f -->

- **Run-verified:** every complete programme here was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only — the menu programme (`bills count 3 total 7300`, copy size $7$ against length $6$, label wanted $34$ of $64$), `decay_check.c` (`sizeof a` $20$, `&a` $8$, parameter $8$ with the quoted `-Wsizeof-array-argument` warning, pointer-to-array $20$, grid $48$/$16$ with offset $6$, copy `Hello`, `héllo` $6$ bytes), and `string_copy_check.c` (`strncpy` last byte $57$, `snprintf` truncation return $-1$ with `hell` kept). Deliberate crashes run under `timeout` in child invocations and labelled as such: writing through a cast string literal and the `strcpy` stack overflow each dumped core with exit $139$, the overflow's `-Wstringop-overflow` warning quoted trimmed. The `strlcpy` pair was run on this machine only with `-D_DEFAULT_SOURCE` and is labelled a fragment. **Corrections to the source material, verified by running it:** the unsourced "easy $5$–$10\times$ difference" for row-major iteration is dropped to a layout statement with no timing claimed, since no benchmark was run. Sanitizer builds fail to link on the recording machine (missing runtime libraries, [[languages/04-c/02-the-compilation-model|lesson 02]]), so no sanitizer output is quoted.
- **Level:** Beginner → Intermediate. **Covers:** Arrays that turn into pointers when you're not looking, and strings that are bytes with a convention — which is where most of the security industry comes from. `[reference]` material, run-verified as above; no production C project stands behind these notes yet.
