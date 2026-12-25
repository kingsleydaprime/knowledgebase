---
id: deb0fb82-7880-45d3-83d6-e61796249e29
---

# Pointers

**A pointer holds an address instead of a value — a note saying where the value lives, not the value itself.**

## Before you start
<!-- bite: a7f05904-f99e-4656-bee0-56130df0eb15 -->

You need [[languages/04-c/05-types-and-integers|lesson 05]]'s `menu/`: prices as `int32_t`, totals as `int64_t`, the VAT macro and the order table printing. You should be able to say what `sizeof(int)` measured on your machine and what `ptrdiff_t` counts. This lesson changes how the programme reaches its bills: by address, walked one element at a time.

After this lesson you will be able to:

1. Declare, dereference and write through a pointer, and read pointer declarations without being fooled by where the `*` sits.
2. Walk an array with pointer arithmetic, stating byte offsets from the pointed-to type and element differences as `ptrdiff_t`.
3. Use `void *`, `NULL` and pointers to pointers — including an output parameter that changes the caller's pointer.
4. Declare and call through function pointers, including a `qsort` comparator and a hand-built vtable.
5. Recognise the dangerous patterns on sight, and say which compiler warning or sanitizer would have caught each.

## What pointers are
<!-- bite: 96c9d9df-9369-44c2-b4e2-9eaf4da75062 -->

The menu programme can total its bills only because it laid them out itself, in named variables, in one file. What if the bills arrive as a row the programme must walk — element by element, stopping at the end it was given? It needs the address of the first element and a way to step to each next one. A pointer is exactly that: a variable holding an address. Pointers are at the heart of C, and most of C's power and most of its bugs come from them.

## Think of it like this
<!-- bite: 24268ee8-d203-4139-8039-bcf58be65631 -->

Think of a cloakroom ticket. The ticket is not the coat; it is a claim on the coat, with a number saying which rail position to go to. Handing someone the ticket instead of the coat lets them fetch it, wear it, or put it back — without anyone carrying coats around the building. Lose the ticket, or mix it up with another's, and you are wearing a stranger's coat or nothing at all.

**Where the analogy stops working.** A cloakroom ticket is checked by an attendant who knows the rails. A C pointer is checked by nobody: it does not know what it points at, how large that thing is, whether it still exists, or whether anyone else holds the same address. Every safeguard in this lesson — initialising to `NULL`, passing lengths alongside, checking allocations — is a discipline the programmer supplies because the ticket supplies none.

## Where we stopped
<!-- bite: cdad1c60-5500-410c-b48c-e8736052fb23 -->

`menu/` holds `prices.h`, `prices.c` and `main.c`: exact-width prices, a $64$-bit order table ($6000$, $2500$, $5400$ cents by line), the VAT macro, and a $7300$ cent one-of-each total computed from named price functions. This lesson rewrites `main.c` to gather the three prices into a `bills` array and walk it with a pointer — same total, reached by stepping — and then walks a dish name character by character to its terminating zero. Arrays proper are next lesson; here the array is only the ground a pointer walks on.

## Terms used in this lesson
<!-- bite: dd85987f-ce85-4c86-b48d-69873b604215 -->

1. **Pointer**: A variable holding the memory address of another value. `int *p` holds the address of an `int`; `*p` reads or writes the value at that address.
2. **Dereference**: Using `*p` in an expression to reach the value `p` points at. Reading it gives the value; assigning to it writes through the pointer to the original.
3. **Address-of**: The `&` operator: `&x` is the address of the variable `x`. Declaring `int *p = &x;` binds the two together.
4. **Pointer arithmetic**: Adding an integer to a pointer, which steps by whole elements of the pointed-to type: `p + 1` on an `int *` advances $4$ bytes where `int` is $4$ bytes. `a[i]` is defined as `*(a + i)`.
5. **`void *`**: A pointer to unknown type. It converts to and from any object pointer in C without a cast — and cannot be dereferenced or stepped, because its element size is unknown.
## Terms used in this lesson: continued
<!-- bite: b145ba3b-3be5-4b16-980a-36a4547e2a56 -->

6. **`NULL`**: A null pointer constant, `(void *)0` in effect: a pointer value defined to equal no address. Comparing against it tests "points at nothing"; dereferencing it is undefined behaviour.
7. **Pointer to pointer**: A pointer whose pointee is itself a pointer: `int **pp` holds the address of an `int *`. `**pp` reaches the original `int`. Passing `&p` lets a function change the caller's `p`.
8. **Function pointer**: A pointer to a function's code, declared with the name in parentheses: `int (*op)(int, int)`. Called as `op(a, b)`. C's mechanism for callbacks, comparators and vtables.

## The basics
<!-- bite: a904bf8d-e2c7-4636-8047-ddbf0a0744cb -->

```c
int x = 42;
int *p = &x;        // p holds the ADDRESS of x
printf("%d\n", *p); // 42 — dereference: "the value at that address"
*p = 100;           // writes through the pointer; x is now 100

printf("%p\n", (void *)p);   // print an address — cast to void*, use %p
```

- `&` — address-of
- `*` — in a declaration, "is a pointer"; in an expression, "dereference"

Worked example 1 runs this and prints `42`, then `100` after the write-through.

## The basics: where the star sits
<!-- bite: ab839973-e74d-4c0b-9756-f3c3e06dbe07 -->

Declaration syntax is the confusing part:

```c
int *a, b;          // a is int*, b is int  ← the * binds to the NAME
int *a, *b;         // both are pointers
```

Which is why `int *p` is the conventional spacing rather than `int* p` — it reflects what actually happens. C's declaration syntax is "declaration mirrors use", and it doesn't age well.

The trap was run as an intentional failure: `int *a, b; b = &x;` failed with gcc's `error: assignment to ‘int’ from ‘int *’ makes integer from pointer without a cast` — `b` is a plain `int`, because the `*` attached to `a` alone. One name, one `*`.

## Pointer arithmetic
<!-- bite: 6c35466c-a72a-4906-a20d-fd4d02b9a5c3 -->

```c
int arr[5] = {10, 20, 30, 40, 50};
int *p = arr;

p + 1               // advances by sizeof(int) bytes, not 1 byte
*(p + 2)            // 30
p[2]                // identical — a[i] IS *(a + i), by definition
```

**Arithmetic scales by the pointed-to type.** `p + 1` on an `int*` moves 4 bytes; on a `char*`, 1 byte; on a `struct Foo*`, `sizeof(struct Foo)`.

Because `a[i]` is defined as `*(a + i)`, and addition commutes:

```c
arr[2] == *(arr + 2) == *(2 + arr) == 2[arr]     // all legal. 2[arr] compiles.
```

A curiosity, not advice. Worked example 1 runs it and prints four $30$s.

## Pointer arithmetic: differences and the one-past-the-end
<!-- bite: dd45674d-0979-4df3-990a-c2e5a58e9e27 -->

```c
ptrdiff_t n = p2 - p1;      // elements between them, not bytes
```

**Arithmetic is only defined within a single array** (plus one past the end). Computing a pointer outside that is UB even if you never dereference it. The one-past-the-end pointer is legal to *form* and compare, illegal to dereference — which is what makes `for (p = arr; p < arr + n; p++)` valid.

On the recording machine's `int` ($4$ bytes, [[languages/04-c/05-types-and-integers|lesson 05]]): the difference between `arr + 4` and `arr` printed as $4$ elements by `ptrdiff_t`, and the one-past-the-end pointer `arr + 5` sat $5$ elements along — formed, compared, never read. Worked example 1 prints both numbers; the bounds rule is why the walk in Step 1 stops by count, not by dereferencing the end.

## Seeing the pointer walk
<!-- bite: ed51aa9e-bcd2-4324-a775-0e6a3cad31dc -->

The walk over $\{10, 20, 30, 40, 50\}$ as one picture: each step is one element, $4$ bytes on the recording machine.

![The pointer arithmetic walk over the bill array 10 20 30 40 50: p plus 1 moves one int element, 4 bytes on the recording machine, p plus 2 reads 30 at byte offset 8, the difference between the last and first pointers is 4 elements as a ptrdiff t, and the one past the end pointer may be formed and compared but not dereferenced](images/c-pointer-walk.svg)

## Step 1: the bills go into an array and get walked
<!-- bite: 03ffc089-34ac-4b0a-b3e9-0cde46602a9e -->

Replace the order-table body of `menu/main.c` with this walk (the full file, with the string walk added, is the next-but-one bite). The array gathers the three prices; the pointer `p` starts at `bills` and steps with `p++`, reading `*p` at each stop; the loop count is passed as a plain `3`, because a bare pointer carries no length — the discipline of Practical rules, applied on day one:

```c
    int32_t bills[3] = {jollof_price_cents(), rice_price_cents(), beans_price_cents()};
    int64_t total = 0;
    int32_t *p = bills;

    for (int i = 0; i < 3; i++) {
        printf("bill %d: %" PRId32 " cents\n", i, *p);
        total += *p;
        p++;
    }
    printf("one of each, pointer-walked: %" PRId64 " cents\n", total);
```

**Done when** you can trace the three iterations by hand — `*p` reading $3000$, then $2500$, then $1800$, with `total` reaching $7300$ — before the full programme's output confirms it.

## Step 2: walk a name to its terminating zero
<!-- bite: 596b4b6b-40ee-44f1-93d1-855e0b8fb29e -->

A string in C is a `char` array ending in `'\0'` ([[languages/04-c/07-arrays-strings-and-decay|lesson 07]] teaches strings properly; here it is just a pointer walk whose stop signal is the zero byte). The step fragment:

```c
    const char *name = "jollof";
    printf("walking the name: ");
    while (*name) {
        putchar(*name);
        name++;
    }
    putchar('\n');
```

`*name` is the current letter; the loop stops when it reads the terminating `'\0'`, whose value is $0$ — false as a condition. Six letters print, the seventh iteration never prints a character, it only ends the loop.

**Done when** you can say which iteration prints the second `l`, and why no iteration prints anything for the terminator.

## The menu programme now walks
<!-- bite: 49befadb-85b2-4ced-b7f4-da6b51d10328 -->

The complete `menu/main.c` after Steps 1 and 2, with the VAT line kept. Save it whole and run it (with `prices.o` from [[languages/04-c/05-types-and-integers|lesson 05]]'s Step 1 build):

```c
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include "prices.h"

#define VAT_CENTS(price) (((price) * 75) / 1000)

int main(void) {
    int32_t bills[3] = {jollof_price_cents(), rice_price_cents(), beans_price_cents()};
    int64_t total = 0;
    int32_t *p = bills;

    printf("Mama Put menu\n");
    for (int i = 0; i < 3; i++) {
        printf("bill %d: %" PRId32 " cents\n", i, *p);
        total += *p;
        p++;
    }
    printf("one of each, pointer-walked: %" PRId64 " cents\n", total);
    printf("vat on jollof: %d cents\n", VAT_CENTS(jollof_price_cents()));

    const char *name = "jollof";
    printf("walking the name: ");
    while (*name) {
        putchar(*name);
        name++;
    }
    putchar('\n');
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -c prices.c -o prices.o
gcc -std=c17 -Wall -Wextra main.c prices.o -o menu && ./menu
```

```text
Mama Put menu
bill 0: 3000 cents
bill 1: 2500 cents
bill 2: 1800 cents
one of each, pointer-walked: 7300 cents
vat on jollof: 225 cents
walking the name: jollof
```

**Done when** the programme prints those seven lines, and the total came from walking `bills` rather than from `menu_total_cents()`.

## `void *`
<!-- bite: 79f413fc-ea3f-488d-8f7e-745c23aa7103 -->

```c
void *generic;                    // a pointer to unknown type
int *p = malloc(10 * sizeof *p);  // malloc returns void*, converts implicitly in C
```

`void *` converts to and from any object pointer without a cast in C. It's how `malloc`, `memcpy` and `qsort` are type-agnostic — and it's a total hole in the type system, since nothing checks you got it right.

You **cannot dereference or do arithmetic on `void *`** — its size is unknown. (GCC allows `void*` arithmetic as an extension, treating it as `char*`; don't rely on it.) The dereference was run as an intentional failure with `-pedantic`: `error: void value not ignored as it ought to be`, preceded by `warning: dereferencing 'void *' pointer`. The arithmetic form compiled only with `warning: pointer of type 'void *' used in arithmetic [-Wpointer-arith]` — an extension, labelled as such wherever it appears.

## `void *`: sizeof *p, and cast nothing
<!-- bite: 08314354-3ef4-4818-9997-a0ac6cf19826 -->

```c
// Don't cast malloc's result in C. It's unnecessary, and it hides a missing
// #include <stdlib.h>, which used to cause real bugs.
int *p = malloc(n * sizeof *p);          // good — note sizeof *p, not sizeof(int)
```

`sizeof *p` rather than `sizeof(int)` means changing `p`'s type doesn't silently break the allocation. Use it. Worked example 2 allocates exactly this way (`malloc(3 * sizeof *buf)`), and [[languages/04-c/08-memory-management|lesson 08]] teaches allocation itself; here `void *` is only the doorway.

## `NULL`
<!-- bite: 50f89802-b13e-4965-b1a7-eb5b6754a483 -->

```c
int *p = NULL;
if (p == NULL) { }
if (!p) { }                  // equivalent, and common
```

`NULL` is a null pointer constant. **Dereferencing it is undefined behaviour** — in practice a segfault on a hosted OS, because page zero is unmapped. On embedded targets with no MMU, it may silently read address 0 and continue with garbage, which is far worse.

```c
free(p);
p = NULL;        // defensive: prevents use-after-free and makes double-free a no-op
```

`free(NULL)` is explicitly a no-op, so setting to `NULL` after freeing is safe and worth doing. Worked example 4 runs a deliberate `NULL` dereference under `timeout` and quotes its exit signal; worked example 2 runs the `free`/`NULL` sequence safely.

## `NULL`: check what can fail
<!-- bite: 8705b6f5-ad02-4376-afa1-47965a53beb0 -->

**Always check the result of anything that can return `NULL`:**

```c
FILE *f = fopen(path, "r");
if (!f) { perror("fopen"); return -1; }

char *buf = malloc(n);
if (!buf) { return -1; }
```

The absence of `Option<T>` means nothing forces this. It's the discipline C asks of you and the one people skip. This listing is a fragment — `fopen` belongs to the standard-library lesson (09) — but the shape is the one worked example 2 uses for its allocation: test immediately, return an error, never store through an unchecked pointer.

## Pointers to pointers
<!-- bite: 1e9a11ac-f16a-4e69-9ead-223f06765095 -->

```c
int x = 5;
int *p = &x;
int **pp = &p;
**pp = 10;                 // x is now 10
```

Two real uses:

**Output parameters** — modifying the caller's pointer:

```c
int alloc_buffer(char **out, size_t n) {
    char *p = malloc(n);
    if (!p) return -1;
    *out = p;              // write through, so the CALLER's pointer changes
    return 0;
}

char *buf;
if (alloc_buffer(&buf, 128) != 0) { /* handle */ }
```

## Pointers to pointers: arrays of pointers
<!-- bite: 2928f22a-66e7-40bc-9b9d-84c4ddb21e16 -->

**Arrays of pointers** — `char **argv` is the canonical example:

```c
int main(int argc, char **argv) {
    for (int i = 0; i < argc; i++) printf("%s\n", argv[i]);
}
```

C is strictly **pass-by-value**. Passing a pointer lets a function modify what it points at; passing a pointer *to* a pointer lets it modify the pointer itself.

## Pointers to pointers: the output parameter, run
<!-- bite: 17f10cdb-372f-4883-8289-a169e2fbc24c -->

Worked example 2 contains the running version: `alloc_dish(char **out)` allocates, copies `"jollof"` through two walking pointers, and writes the new pointer through `*out` so the caller's `dish` changes from `NULL` to the buffer — then the caller frees it and sets `dish = NULL`, printing `dish is NULL now: 1`. The fragment above is the general shape; the worked example is the same shape with the allocation checked and the copy loop shown.

## Function pointers
<!-- bite: c3f3cca8-c4a5-48d5-abf6-9a6ae1fc3f97 -->

```c
int add(int a, int b) { return a + b; }

int (*op)(int, int) = add;     // declaration: name in the middle, parens mandatory
int r = op(2, 3);              // call it
int r = (*op)(2, 3);           // same thing; the older spelling
```

The parentheses around `*op` are required — without them, `int *op(int, int)` declares a *function returning* `int*`.

Almost always worth a `typedef`:

```c
typedef int (*BinaryOp)(int, int);
BinaryOp op = add;
```

## Function pointers: typedef, qsort, and the hand-built vtable
<!-- bite: 4fdc5b85-9cac-465b-843a-1d6ce7a33567 -->

Function pointers are C's mechanism for polymorphism, callbacks, and dispatch tables:

```c
// The standard library's sorting hook
int cmp(const void *a, const void *b) {
    return (*(const int *)a) - (*(const int *)b);   // note: this subtraction can overflow
}
qsort(arr, n, sizeof(int), cmp);
```

```c
// A vtable, by hand — this is what C++ virtual methods compile to
struct Shape {
    double (*area)(const struct Shape *);
    void   (*draw)(const struct Shape *);
};
```

That struct-of-function-pointers pattern is how you get interfaces in C, and it's exactly what [[languages/03-rust/09-traits|`dyn Trait`]] and a C++ vtable are underneath. Writing it by hand once makes dynamic dispatch permanently unmysterious. Worked example 3 runs all three: a `BinaryOp` typedef dispatching add and multiply, a `qsort` comparator — written overflow-safely as `(x > y) - (x < y)` instead of the subtraction in the fragment — and a `Shape` vtable answering `square area 9.00` and `circle area 12.57`.

## `const` with pointers
<!-- bite: 16aa2a3f-e555-41cd-af5e-687f94931634 -->

```c
const char *p;          // pointer to const char — can't write *p, CAN reassign p
char *const p;          // const pointer to char — can write *p, can't reassign p
const char *const p;    // neither
```

**Read right to left.** `const char *const p` = "p is a const pointer to a const char".

The first form is the one you write constantly — a function that reads but doesn't modify:

```c
size_t my_strlen(const char *s);
void print_all(const int *arr, size_t n);
```

Taking `const` is free documentation, lets callers pass literals, and occasionally helps the optimiser.

## `const` with pointers: read-only, run
<!-- bite: 538df1d2-2d90-4e09-8327-2a3f43e8f0e3 -->

The reading function as a complete programme. Save as `const_check.c`:

```c
#include <stdio.h>
#include <stddef.h>

static int sum_bills(const int *arr, size_t n) {
    int total = 0;
    for (size_t i = 0; i < n; i++) total += arr[i];
    return total;
}

int main(void) {
    const int bills[3] = {3000, 2500, 1800};
    printf("sum: %d\n", sum_bills(bills, 3));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra const_check.c -o const_check && ./const_check
```

```text
sum: 7300
```

Inside `sum_bills`, `arr[i] = ...` would not compile — the pointed-at values are `const int` there — while reassigning the local `arr` parameter itself would. The write-through error and the warning for discarding the qualifier are quoted in worked example 4.

## Why pointers are dangerous
<!-- bite: 88f2ff9c-dfd4-4416-9801-79083daa789e -->

Everything C's reputation rests on. All of these compile without warning:

```c
int *p;                      // uninitialised — points at garbage
*p = 5;                      // UB

int *p = malloc(4);
free(p);
*p = 5;                      // use-after-free

int *dangling(void) {
    int x = 5;
    return &x;               // returns a pointer to a dead stack frame
}

int arr[5];
arr[10] = 1;                 // out of bounds; no check exists

free(p); free(p);            // double free — heap corruption
```

There is **no runtime check for any of this**. The pointer doesn't know what it points at, how big it is, whether it's still valid, or whether anyone else holds it.

## Why pointers are dangerous: what Rust does instead
<!-- bite: 8bd0b3c5-54ef-413c-a3cf-31293e9d01cd -->

This is the entire motivation for [[languages/03-rust/03-ownership|Rust's ownership system]]:

| C failure | What Rust does |
|---|---|
| use-after-free | ownership — you can't use a moved value |
| dangling pointer | lifetimes — a reference can't outlive its owner |
| double free | one owner, one drop |
| buffer overrun | bounds-checked slices |
| null dereference | no null; `Option<T>` |
| data race | the borrow rule |

The tools that catch these in C — ASan, Valgrind — are runtime and only find bugs on paths you actually execute. → [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]]

## Why pointers are dangerous: what the warnings actually said
<!-- bite: 9e164d53-ce2c-4382-9b1b-951481e99b18 -->

The catalogue above is a fragment — deliberately: executing each pattern is undefined behaviour, so there is no output to print for it. What *was* run, on the recording machine with `-Wall -Wextra`, were the compile-time halves, each a real diagnostic trimmed:

- Uninitialised pointer use: `warning: 'p' is used uninitialized [-Wuninitialized]` (and the plain run segfaulted under `timeout`, exit $139$ — recorded, not promised).
- Use-after-free and double free: `warning: pointer 'p' used after 'free' [-Wuse-after-free=]`; the plain double-free run aborted with glibc's `free(): double free detected in tcache 2` under `timeout`, exit $134$.
- Returning a local's address: `warning: function returns address of local variable [-Wreturn-local-addr]`; that plain run also segfaulted under `timeout` (exit $139$) on this build — again recorded, never part of the language contract.
## Why pointers are dangerous: the one with no warning
<!-- bite: fc9a3c2c-c5e0-4ecc-bb0e-979dd8de615c -->

- Out-of-bounds `arr[10]`: no warning at all; the plain run printed a garbage integer. This is the one with no compiler help, which is why it heads the safety literature.

AddressSanitizer and UBSan would name each of these precisely at run time — but on the recording machine `-fsanitize=address,undefined` failed to link (missing runtime libraries, [[languages/04-c/02-the-compilation-model|lesson 02]]), so no sanitizer report is quoted in this subject's batches. The commands are fragments for a machine that has the libraries; the warnings above are measured.

## Worked example 1: basics and arithmetic, run
<!-- bite: f94c4987-45f3-4b4f-989b-5b7eb5f4cad4 -->

Save as `basics_check.c`:

```c
#include <stdio.h>
#include <stddef.h>

int main(void) {
    int x = 42;
    int *p = &x;
    printf("through pointer: %d\n", *p);
    *p = 100;
    printf("x after write-through: %d\n", x);

    int arr[5] = {10, 20, 30, 40, 50};
    int *q = arr;
    printf("%d %d %d %d\n", *(q + 2), q[2], 2[arr], *(2 + arr));
    printf("diff elements %td\n", (q + 4) - q);
    printf("one past end offset %td\n", (arr + 5) - arr);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra basics_check.c -o basics_check && ./basics_check
```

## Worked example 1: the trace
<!-- bite: 466a9ca0-a4b1-42c9-aefa-67831273165f -->

```text
through pointer: 42
x after write-through: 100
30 30 30 30
diff elements 4
one past end offset 5
```

One operation at a time: `*p` reads the $42$ `p` points at; `*p = 100` writes through, so `x` itself prints $100$. Then the four spellings of the third element — `*(q + 2)`, `q[2]`, `2[arr]`, `*(2 + arr)` — all print $30$, because `q[2]` *is* `*(q + 2)` by definition and addition commutes. The difference `(q + 4) - q` prints $4$: `ptrdiff_t` counts elements, not the $16$ bytes between them. And `(arr + 5) - arr` prints $5$: the one-past-the-end pointer exists, $5$ elements along, formable and comparable — and the one pointer in this programme that must never be dereferenced. (Addresses were not printed: `%p` values vary per run by design. Print one yourself and watch them change between runs.)

## Worked example 2: the universal pointer, NULL, and the output parameter
<!-- bite: 59c65ba7-31bd-44bc-bb30-11dd49bb7649 -->

Save as `void_check.c`. Allocation details belong to [[languages/04-c/08-memory-management|lesson 08]]; the pointer shapes are this lesson's subject:

```c
#include <stdio.h>
#include <stdlib.h>

static int alloc_dish(char **out) {
    char *p = malloc(7);
    if (!p) return -1;
    const char *src = "jollof";
    char *dst = p;
    while ((*dst++ = *src++)) { }
    *out = p;
    return 0;
}

int main(void) {
    int x = 5;
    int *p = &x;
    int **pp = &p;
    **pp = 10;
    printf("x after **pp = 10: %d\n", x);

    int *buf = malloc(3 * sizeof *buf);
    if (!buf) { printf("alloc failed\n"); return 1; }
    buf[0] = 3000;
    buf[1] = 2500;
    buf[2] = 1800;
    printf("buf total: %d\n", buf[0] + buf[1] + buf[2]);
    free(buf);
    buf = NULL;
    free(buf);
    printf("free after NULL assignment: safe\n");

    char *dish = NULL;
    if (alloc_dish(&dish) == 0) {
        printf("dish: %s\n", dish);
        free(dish);
        dish = NULL;
    }
    printf("dish is NULL now: %d\n", dish == NULL);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra void_check.c -o void_check && ./void_check
```

## Worked example 2: the trace
<!-- bite: 4bcc9d3b-e5bb-4f06-9fea-182511bc5a0c -->

```text
x after **pp = 10: 10
buf total: 7300
free after NULL assignment: safe
dish: jollof
dish is NULL now: 1
```

Each pointer shape in turn: `**pp = 10` walks two addresses and writes the original `x`. `malloc` returned a `void *` assigned to `int *` with no cast — the implicit conversion in action — and `sizeof *buf` sized the request from the pointer's own type. `free(buf)` then `buf = NULL` then `free(buf)` again: the second free is the defined no-op, which is the whole point of nulling after freeing. Finally the output parameter: `alloc_dish(&dish)` receives the address of the caller's `dish`, allocates, copies six letters and the terminator through the walking pair `dst`/`src`, and writes the result through `*out` — so `dish` moves from `NULL` to the buffer in the caller, prints `jollof`, and is freed and nulled again.

## Worked example 3: function pointers, run
<!-- bite: 87ed3390-faa0-477d-b654-4b134ab3d306 -->

Save as `fnptr_check.c`:

```c
#include <stdio.h>
#include <stdlib.h>

typedef int (*BinaryOp)(int, int);

static int add(int a, int b) { return a + b; }
static int mul(int a, int b) { return a * b; }
static int calc(BinaryOp op, int a, int b) { return op(a, b); }

static int cmp_ints(const void *a, const void *b) {
    int x = *(const int *)a;
    int y = *(const int *)b;
    return (x > y) - (x < y);
}

struct Shape {
    const char *name;
    double (*area)(const struct Shape *);
    double side;
    double radius;
};

static double square_area(const struct Shape *s) { return s->side * s->side; }
static double circle_area(const struct Shape *s) { return 3.14159 * s->radius * s->radius; }

int main(void) {
    BinaryOp op = add;
    printf("add 2 3: %d\n", op(2, 3));
    printf("calc mul 2 3: %d\n", calc(mul, 2, 3));

    int ints[3] = {3000, 1800, 2500};
    qsort(ints, 3, sizeof ints[0], cmp_ints);
    printf("sorted: %d %d %d\n", ints[0], ints[1], ints[2]);

    struct Shape shapes[2] = {
        {"square", square_area, 3.0, 0.0},
        {"circle", circle_area, 0.0, 2.0},
    };
    for (int i = 0; i < 2; i++) {
        printf("%s area %.2f\n", shapes[i].name, shapes[i].area(&shapes[i]));
    }
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra fnptr_check.c -o fnptr_check && ./fnptr_check
```

## Worked example 3: the trace
<!-- bite: a88d9a83-cac8-4157-a49f-bcb8c6912e84 -->

```text
add 2 3: 5
calc mul 2 3: 6
sorted: 1800 2500 3000
square area 9.00
circle area 12.57
```

One mechanism at a time: `op` holds `add`'s address and `op(2, 3)` calls through it — $5$. `calc` receives `mul` as an argument and calls it the same way — $6$. `qsort` receives `cmp_ints` as a `void *`-typed library's callback: it passes addresses of elements (hence the casts back to `const int *`), and the comparator's answer sign orders the array to `1800 2500 3000` — note the safe `(x > y) - (x < y)` in place of the overflow-prone subtraction in the fragment, which can wrap for extremes like `INT_MAX` minus a negative. Then the vtable: each `Shape` carries its own function's address in the `area` slot, and `shapes[i].area(&shapes[i])` dispatches per element — $3.0 \times 3.0 = 9.00$ for the square, $3.14159 \times 2.0 \times 2.0 = 12.57$ for the circle. Add a `draw` slot and this struct *is* a C++ vtable, by hand.

## Worked example 4: the const and type errors, seen failing
<!-- bite: 25d34510-8da5-4e9d-bea7-a8324c5201b6 -->

Three short **intentional failures**, real gcc 16 diagnostics trimmed to their verdict lines. Writing through a `const char *`:

```c
int main(void) {
    const char *s = "jollof";
    s[0] = 'X';
    return 0;
}
```

```text
const_write.c:3:10: error: assignment of read-only location ‘*s’
```

Initialising a `double *` from an `int *`:

```c
#include <stdio.h>
int main(void) {
    int x = 5;
    double *d = &x;
    printf("%f\n", *d);
    return 0;
}
```

```text
incompat.c:4:17: error: initialization of ‘double *’ from incompatible pointer type ‘int *’ [-Wincompatible-pointer-types]
```

And the quiet one — discarding the qualifier compiles, with only a warning:

```c
#include <stdio.h>
int main(void) {
    const char *s = "jollof";
    char *m = s;
    printf("%s\n", m);
    return 0;
}
```

```text
discard.c:4:15: warning: initialization discards ‘const’ qualifier from pointer target type [-Wdiscarded-qualifiers]
```

## Worked example 4: deliberate crash, run it yourself with timeout
<!-- bite: 751eb0ca-e742-4c13-95a0-38009f825b3f -->

This programme dereferences `NULL`. It is undefined behaviour by the standard and a segfault in practice on the recording machine. **Deliberate crash, run it yourself with timeout** — the `timeout` wrapper is what keeps a crashing programme from ever touching your session:

```c
#include <stddef.h>
#include <stdio.h>
int main(void) {
    int *p = NULL;
    printf("%d\n", *p);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra null_crash.c -o null_crash && timeout 3 ./null_crash; echo exit:$?
```

```text
timeout: the monitored command dumped core
exit:139
```

Exit $139$ is $128 + 11$: the shell reports a signalled process as $128$ plus the signal number, and signal $11$ is SIGSEGV. The same shape written through a cast-away-`const` string literal (`m[0] = 'X'` after casting `"jollof"` to `char *`) also dumped core with exit $139$ under `timeout` on the recording machine — string literals live in read-only pages. Both are deliberate crashes, labelled as such: the lesson is the discipline that prevents them, not the crash.

## Practical rules
<!-- bite: c01de4cb-80f4-4245-8ffe-6387bc95df0c -->

1. **Initialise every pointer.** To `NULL` if nothing else.
2. **Set to `NULL` after `free`.**
3. **Check every allocation and every `fopen`.**
4. **`const` on any pointer parameter you don't modify.**
5. **Never return a pointer to a local.**
6. **Pass the length alongside the pointer.** A bare pointer carries no size, and every buffer overflow starts there.
7. **`sizeof *p` over `sizeof(Type)`** in allocations.

## The C in this lesson
<!-- bite: e77cc8dc-7adb-47ec-a305-9a500df9add5 -->

1. **Dereference and write-through**: `*p` reads, `*p = v` writes the original — the pair every other pointer idiom is built from.
2. **Arithmetic scaled by type**: `p + 1` steps one element (`sizeof` bytes), differences count elements as `ptrdiff_t`, and the one-past-the-end pointer may be formed but never read.
3. **`void *` as the universal doorway**: implicit conversions both ways for allocation and library callbacks — and no dereference, no arithmetic, without a cast back to a sized type.
4. **`NULL` discipline**: initialise to it, check against it, null after freeing so the second `free` is a defined no-op; dereferencing it is UB that segfaults in practice (exit $139$ under `timeout`, run-verified).
5. **Pointers to pointers for output parameters**: `&caller_pointer` lets a callee change the caller's pointer itself — how `alloc_dish` delivered its buffer.
6. **Function pointers and vtables**: one `typedef` (`BinaryOp`) covers dispatch, `qsort` comparators, and struct-of-pointers tables that are C++ vtables and `dyn Trait` underneath — all run in worked example 3.

## Common pitfalls and traps
<!-- bite: cad439b7-c025-4f4c-a014-f945592a0877 -->

1. **Reading `int *a, b;` as two pointers.** The `*` binds to `a` alone; `b` is an `int`, and gcc says so with an incompatible-assignment error.
2. **Stepping a `void *`, or dereferencing one.** The size is unknown; gcc errors on the dereference and warns (extension) on the arithmetic. Cast back first.
3. **Dereferencing `NULL`.** Undefined behaviour; a segfault (exit $139$ under `timeout`) on hosted systems, silent garbage on targets without memory protection. Check first.
4. **Arithmetising outside the array.** Forming a pointer beyond one-past-the-end is UB even unread; `arr[10]` on a five-element array read garbage with no warning at all.
5. **Casting away `const` to write.** Discarding the qualifier warns (`-Wdiscarded-qualifiers`); writing through a string literal faults. The cast silences the last diagnostic that could have helped.
## Common pitfalls and traps: continued
<!-- bite: af3f2ba3-a190-4435-bee6-9b7a646476ba -->

6. **Forgetting the parentheses in a function-pointer declaration.** `int *op(int, int)` declares a function returning `int *`; `int (*op)(int, int)` declares the pointer you meant.
7. **A comparator written as a subtraction.** `*(int *)a - *(int *)b` overflows at the extremes and can return the wrong sign. Use `(x > y) - (x < y)`.
8. **Returning a pointer to a local.** The frame dies on return; the pointer dangles. gcc warns (`-Wreturn-local-addr`), and the plain run segfaulted — but the warning, not the crash, is the portable fact.
9. **Using a pointer after `free` instead of nulling it.** `free(p); p = NULL;` makes the mistake a defined no-op on the second free and a clean `NULL` check everywhere else. Forgetting leaves `-Wuse-after-free` as your only — optional — warning.

## Check your understanding
<!-- bite: 301ea255-1347-4530-b02d-accade24c5c4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="11aeaf92" -->
   `int x = 42; int *p = &x; *p = 100;`. What does `x` hold afterwards?

   - [ ] $42$ — the write went to a copy
   - [x] $100$ — the write went through the pointer to `x` itself
   - [ ] The address of `p`

   <details><summary>Answer</summary>

   $100$. `*p = 100` writes the value at the address `p` holds, which is `x`'s own storage — worked example 1 printed exactly that.

   </details>

2. <!-- q: exact id="e913e04e" answer="30" -->
   `int arr[5] = {10, 20, 30, 40, 50}; int *p = arr;`. Type the value of `p[2]`.

   <details><summary>Answer</summary>

   $30$. `p[2]` is `*(p + 2)` by definition — the third element — and all four spellings printed $30$ in the run.

   </details>

3. <!-- q: gap id="97014f94" answers="elements" -->
   Subtracting two pointers into one array, `p2 - p1`, yields a `ptrdiff_t` counted in ___ , not bytes.

   <details><summary>Answer</summary>

   Elements. On the recording machine the byte distance was $16$ and the `ptrdiff_t` difference printed $4$ — one per `int`.

   </details>

4. <!-- q: mcq id="bdb7bfa4" -->
   `const char *s = "jollof"; s[0] = 'X';` — what does gcc 16 do with this under `-std=c17 -Wall -Wextra`?

   - [x] Error: `assignment of read-only location '*s'`
   - [ ] Warning only; the write succeeds since literals are writable
   - [ ] It replaces the literal silently

   <details><summary>Answer</summary>

   Error. The pointed-at `char` is `const`, so the write is rejected at compile time — the one dangerous pattern in this lesson the compiler refuses outright.

   </details>

5. <!-- q: open id="3b7106b6" -->
   Why does `alloc_dish` take a `char **` rather than a `char *`?

   <details><summary>Answer</summary>

   Model answer: C passes arguments by value, so a `char *` parameter could only change the local copy of the pointer. Passing `&dish` — a `char **` — lets the function write through `*out` and change the caller's own `dish` variable to the newly allocated buffer.

   </details>

6. <!-- q: exact id="6f1f9016" answer="const pointer to a const char" accept="a const pointer to a const char|const pointer to const char" -->
   Read `const char *const p` aloud in the right-to-left form. Type what `p` is.

   <details><summary>Answer</summary>

   A const pointer to a const char: `p` itself cannot be reassigned to point elsewhere, and `*p` cannot be written through this pointer.

   </details>

## Check your understanding: worked problems
<!-- bite: cacdf0b9-2c02-424d-ad70-be4010fc58f4 -->

1. <!-- q: exact id="e860b353" answer="12.57" -->
   A circle shape in the vtable programme has `radius` $2.0$ and its `area` function returns $3.14159 \times radius \times radius$. Type the printed area, to two decimal places as printed.

   <details><summary>Answer</summary>

   $12.57$. One operation at a time: $2.0 \times 2.0 = 4.0$, then $3.14159 \times 4.0 = 12.56636$, printed with `%.2f` as $12.57$ — the run's exact line.

   </details>

2. <!-- q: exact id="5f83f562" answer="7300" -->
   `int *buf` holds $\{3000, 2500, 1800\}$ in its three slots. Type the sum `buf[0] + buf[1] + buf[2]`.

   <details><summary>Answer</summary>

   $7300$. $3000 + 2500 = 5500$, then $5500 + 1800 = 7300$ — the total worked example 2 printed from its allocated buffer.

   </details>

3. <!-- q: exact id="06d0b79c" answer="11" -->
   A programme dies under `timeout` after dereferencing `NULL` and the shell reports `exit:139`. The exit convention is $128$ plus the signal number. Type the signal number.

   <details><summary>Answer</summary>

   $11$: $139 - 128 = 11$, and signal $11$ is SIGSEGV — the segmentation fault a `NULL` dereference produces on a hosted system.

   </details>

4. <!-- q: open id="7e2e198a" -->
   `int arr[5] = {10, 20, 30, 40, 50}; int *p = arr + 5;` — `p` is formed but never dereferenced. Is the programme's use of `p` legal, and what single operation on `p` would make it undefined?

   <details><summary>Answer</summary>

   Model answer: legal. The one-past-the-end pointer may be formed and compared (it is what makes `p < arr + 5` loops valid), and the offset `(arr + 5) - arr` printed $5$ in the run. Dereferencing it — `*p` or `p[0]` — reads past the array and is undefined behaviour.

   </details>

## Practice — independent task
<!-- bite: 5d082eb5-20af-4f36-af9a-35633567739d -->

In `menu/` and a scratch folder:

1. Extend the menu walk: add a fourth bill ($3500$) by pricing it in `prices.c` (declare it in `prices.h` in [[languages/04-c/03-headers-and-the-translation-unit|lesson 03]]'s style), grow `bills` to four elements, and change the loop bound. Predict the new pointer-walked total before running. Pass the count as a named `size_t` variable rather than a literal, so the length travels with the pointer.
2. In `basics_check.c`, print the byte offset of `arr + 3` from `arr` computed as `(arr + 3) - arr` times `sizeof(int)`, and predict the number before running.
## Practice — independent task: continued
<!-- bite: e65bbe4f-48af-43a8-babd-756471464701 -->

3. Write the comparator for `qsort` over `int32_t` bills using the safe `(x > y) - (x < y)` form, sort a copy of the bills descending (swap the comparison), and print the order.
4. Reproduce the `discards 'const' qualifier` warning from a five-line scratch programme, then fix it properly by taking the parameter as `const char *` — do not silence it with a cast. (Do not run the write-through-to-literal version except under `timeout`, as in worked example 4.)

**Done when** the four-bill walk prints your predicted total with the count carried in a `size_t`, the byte-offset prediction matched, the descending sort prints your predicted order, and the const warning is gone by construction rather than by cast.

## Your project so far
<!-- bite: 97f7fd6b-d91c-4f69-9327-dbc5c85d7c54 -->

```text
menu/
├── main.c                  ← lesson 06: bills array walked by pointer, dish name walked to its terminator, VAT line kept
├── prices.h                ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
└── prices.c                ← lesson 05: definitions at exact widths; static helper total_of in int64_t
```

The standalone checks (`basics_check.c`, `void_check.c`, `fnptr_check.c`, `const_check.c`, and the deliberate-crash `null_crash.c`) are scratch experiments, not part of the kept programme. `null_crash.c` exists to be run under `timeout` only.

## Tradeoffs, limits and extensions
<!-- bite: de714422-78b3-4c71-aaff-7d065d5bcca3 -->

Pointers buy the walk — over data laid out elsewhere, in sizes the caller chooses, through function tables the compiler dispatches at run time — and the price is that nothing about the pointee is carried, checked or owned by the pointer itself. Every safeguard in this lesson is a convention: lengths passed alongside, `NULL` checks written by hand, `const` placed by discipline, frees paired by memory. The honest limits of the batch so far: allocation itself (what `malloc` buys, every way `free` fails) is [[languages/04-c/08-memory-management|lesson 08]], strings as a convention on arrays is [[languages/04-c/07-arrays-strings-and-decay|lesson 07]], and the sanitizer reports that would name each dangerous pattern precisely were unavailable on the recording machine (missing runtime libraries) — their commands are fragments, and the compiler warnings quoted here are the measured half. Concurrency, signals and embedded targets remain named gaps, not covered ground.

## Before moving on
<!-- bite: e70a8084-8947-40ee-b2fc-e29473e7c4ca -->

The programme can now reach its data through addresses, walk it by stepping, hand it to functions read-only, and dispatch through function pointers — and it has seen, quoted and measured exactly how each of those goes wrong. One shape of data has been walked but not yet understood: the `char` array whose end is a convention, not a length. Why arrays decay to pointers in function parameters, and what a string library can and cannot promise, is next.

**Next:** [[languages/04-c/07-arrays-strings-and-decay|07 — Arrays, Strings and Decay]]. The decay rule, why a function cannot know an array's size, and strings as a convention built on arrays.

## Related
<!-- bite: 55a83fec-76c3-4856-843d-adb45ef00532 -->

- [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]] — where pointers and arrays blur
- [[languages/04-c/08-memory-management|Memory Management]] — the heap, and every way to lose it
- [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]] — the consequences
- [[languages/03-rust/03-ownership|Rust: Ownership]] — the systematic fix
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: c28a81e1-ce7d-4670-857b-c68dbdd5752f -->

- **Run-verified:** every complete programme here was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only — the menu programme pointer-walking `bills` ($3000$, $2500$, $1800$; total $7300$ cents) and walking `"jollof"` to its terminator, `basics_check.c` (write-through to $100$, four spellings of the third element all $30$, element difference $4$, one-past-the-end offset $5$), `void_check.c` (`**pp` write to $10$, allocated buffer total $7300$, safe `NULL` re-free, output-parameter dish printing `jollof` and ending `NULL`), `fnptr_check.c` (add $5$, multiply $6$, qsort order `1800 2500 3000`, vtable areas `9.00` and `12.57`), and `const_check.c` (read-only sum $7300$). Intentional failures quoted from real diagnostics, trimmed and labelled: `int *a, b` assignment error, read-only-location error through `const char *`, incompatible pointer types error, discards-`const` warning, and `void *` dereference error under `-pedantic` (with the arithmetic form compiling only as a warned extension). Deliberate crashes run under `timeout` in a child invocation and labelled as such: `NULL` dereference and write-through-cast string literal each dumped core with exit $139$; the uninitialised-pointer, dangling-pointer and double-free plain runs exited $139$, $139$ and $134$ respectively on that build, with their `-Wuninitialized`, `-Wreturn-local-addr` and `-Wuse-after-free` warnings quoted — recorded outcomes of undefined behaviour, not promises. Sanitizer builds were attempted once and failed to link (missing ASan/UBSan runtime libraries on the recording machine), so sanitizer reports are not quoted; those commands are labelled fragments. Addresses printed with `%p` vary per run and no run's address is claimed.
- **Level:** Beginner → Intermediate. **Covers:** A variable holding an address. Simple to state, and the thing everything else in C is built from. `[reference]` material, run-verified as above; no production C project stands behind these notes yet.
