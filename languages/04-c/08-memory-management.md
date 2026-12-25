---
id: adc7cfa1-0cc9-4a59-ba73-30c7bad2c12f
---

# Memory Management

**Memory management in C is asking for memory at run time and handing it back when done, by hand, with no safety net.**

## Before you start
<!-- bite: f98e08e2-2157-46a7-87ce-2bc7a22d1518 -->

You need [[languages/04-c/07-arrays-strings-and-decay|lesson 07]]'s `menu/`: `bills` counted by `sizeof` while it is still an array, and the length passed beside every pointer a function receives. You should be able to state the decay rule and its `sizeof` exception, and to say why `malloc(strlen(s))` is one byte short. This lesson trades the declared array for storage whose size is decided at run time.

After this lesson you will be able to:

1. Say where automatic, static and heap storage live, and why the stack is the wrong place for a large or caller-sized buffer.
2. Use `malloc`, `calloc`, `realloc` and `free` as contracts: check every result, grow through a temporary, null after freeing.
3. Count live allocations with a small harness and prove a leak, a clean grow, and a clean exit from the numbers.
4. Recognise the heap failure catalogue on sight — leak, double free, use-after-free, overflow, freeing the wrong pointer — with the warning or abort each one actually produced here.
5. Impose an ownership discipline: one owner per block, documented transfers, and `goto cleanup` on multi-resource error paths.

## What memory management is
<!-- bite: 9b54f2ca-9d3e-4fe3-afa4-33b321e31647 -->

A declared array has its size when the source is written. A programme taking orders does not: the night's orders might be three dishes or thirty, and the buffer must grow to fit the night, not the source. C's answer is the heap — storage the programme asks for by size at run time and must hand back itself. Forgetting the hand-back leaks; using it afterwards, or handing it back twice, corrupts. This lesson is the contracts for asking and handing back, the counting harness that proves each one, and the catalogue of how each goes wrong.

## Think of it like this
<!-- bite: c0f319f0-4895-4df6-a294-e344222c0fc1 -->

Think of hiring a hall for a party instead of using your own room. You book it for the number of guests you expect, the booking is in your name, and when the party ends you hand the keys back. Book a bigger hall mid-evening and you move the party; the old hall's keys are gone from your pocket either way. Forget to hand the keys back and the hall stays booked to you all night, every night, until the booker runs out of halls.

**Where the analogy stops working.** A hall booker checks keys, counts bookings and notices a stranger using hall $12$. C's allocator checks less than you hope: it notices some double returns, misses others entirely, and never notices anyone reading a hall after its keys were handed back. The counting harness in this lesson is the booker you build yourself.

## Where we stopped
<!-- bite: 35505bf3-cbf2-476c-b218-1a42a143bcf0 -->

`menu/` holds `prices.h`, `prices.c` and `main.c`: `bills[3]` counted by `sizeof`, totalled to $7300$ cents, with a dish label built by `snprintf`. The bills array is declared for exactly three — fine tonight, wrong the night thirty orders arrive. This lesson rewrites `main.c` to hold the orders in heap storage that starts at capacity $2$ and grows to $3$ through a checked `realloc`, printing from the heap buffer and freeing it clean.

## Terms used in this lesson
<!-- bite: 0c24cc5c-fd82-45f9-87ba-7edd4d4ac8b8 -->

1. **Heap**: Storage obtained at run time with `malloc` and its family, released with `free`. Its lifetime is managed by the programme, not by scope.
2. **Allocation failure**: `malloc` and friends returning `NULL` when the request cannot be met. An unchecked `NULL` stored through is a crash or worse.
3. **Leak**: Allocated storage the programme can no longer free, because every pointer to it was lost. A long-running programme leaks until it runs out.
4. **Use-after-free (UAF)**: Reading or writing storage after `free`. Often it "works" and prints garbage — which is worse than crashing, because nothing announces the bug.
## Terms used in this lesson: continued
<!-- bite: 29cdcf74-41a3-4b5d-beb3-639dc8474555 -->

5. **Double free**: Calling `free` twice on the same block. The allocator's bookkeeping is corrupted by the second call.
6. **Ownership**: The convention naming the one place responsible for freeing a block. C has no ownership type; the agreement is written in comments and kept by discipline.
7. **Arena**: One large allocation bumped through by pointer increments, freed all at once by resetting the bump. No per-block `free`, so whole bug classes cannot occur inside it.
8. **Stack overflow**: Writing or allocating past the stack's limit, by a huge local array or deep recursion. It faults rather than returning `NULL` — there is no failure value to check.

## Where memory lives
<!-- bite: 0364ace7-0988-4651-a316-3de15f4bddf0 -->

Four homes, one of them yours to manage:

- **Stack**: locals and parameters, freed automatically on return. Fast — one register adjustment — and small: typically $8$ MB on Linux, $1$ MB on Windows, far less on embedded.
- **Heap**: `malloc` blocks. You manage the lifetime.
## Where memory lives: static storage and text
<!-- bite: a05622b2-57f3-4d51-a5e1-a55a84df9a1d -->

- **Static storage**: globals and `static` locals for the programme's whole run — initialised ones in the data segment, uninitialised ones zeroed at start in the zero-initialised segment.
- **Text**: the machine code, read-only — string literals often live here, which is why [[languages/04-c/07-arrays-strings-and-decay|lesson 07]]'s literal write faulted.

```c
int global = 5;              // DATA
int uninit;                  // BSS — zero-initialised, guaranteed

void f(void) {
    int local = 1;           // STACK — dies at return
    static int calls = 0;    // BSS — persists across calls, but scoped to f
    int *heap = malloc(4);   // the POINTER is on the stack; the 4 bytes are on the heap
}
```

**Stack allocation is nearly free; heap allocation involves an allocator, possibly a syscall, and bookkeeping.** Prefer the stack when the size is known and modest. The pointer variable is stack either way — copying it around never copies the block.

## Where memory lives: the stack overflow
<!-- bite: f86edc9f-d149-4270-b99d-82cccc4440cf -->

Overflow the stack and you get a fault, not a `NULL` you could check. This programme was run under `timeout` and dumped core with exit $139$:

```c
#include <stdio.h>
int main(void) {
    int big[10000000];
    big[0] = 1;
    big[9999999] = 2;
    printf("%d %d\n", big[0], big[9999999]);
    return 0;
}
```

Ten million `int`s are about $40$ MB where a few MB of stack live. The heap form, `malloc(10000000 * sizeof *big)`, asks instead — and can be asked, checked, and refused cleanly. Deep or unbounded recursion overflows the stack for the same reason.

## Seeing the heap block lifecycle
<!-- bite: 0496fc4a-f834-4ad6-b9b4-b0b6dc91003b -->

The states one menu orders block passes through, with the counting harness's numbers from worked example 1:

![Heap block lifecycle for the menu orders buffer: malloc gives one live block of 6 bytes checked against NULL, a checked realloc grows it to one block of 64 bytes or fails leaving the original valid, free returns it and the pointer is nulled, and the bad branches are a leak of a 100 byte block, a double free, use after free, and writing past the requested size](images/c-heap-lifecycle.svg)

## `malloc` and friends
<!-- bite: cc1f28d6-29c2-4da9-9c6f-191b8c7f0f8e -->

```c
#include <stdlib.h>

void *malloc(size_t size);              // uninitialised memory
void *calloc(size_t n, size_t size);    // n*size bytes, ZEROED, overflow-checked
void *realloc(void *p, size_t newsize); // resize; may move the block
void  free(void *p);
```

```c
int *arr = malloc(n * sizeof *arr);
if (!arr) { return -1; }                // ALWAYS check

/* use it */

free(arr);
arr = NULL;
```

The contracts, one at a time. `malloc` returns uninitialised bytes or `NULL` — read them before writing and you read garbage (failure $7$ in the catalogue below). `calloc` zeroes, and checks the multiplication `n * size` for overflow itself. `free(NULL)` is a defined no-op, which is what makes `p = NULL` after `free` — and `goto cleanup` over possibly-unallocated resources — safe patterns rather than superstition.

## `malloc` and friends: the multiplication that wraps
<!-- bite: dd0bcfa1-8dab-44de-88e8-1269e3caa940 -->

**`calloc` is the safer allocator for arrays.** It checks `n * size` for overflow; `malloc(n * size)` does not:

```c
size_t n = 0x100000001;                     // attacker-controlled
int *p = malloc(n * sizeof(int));           // multiplication WRAPS → tiny allocation
                                            // then you write n elements into it
int *p = calloc(n, sizeof(int));            // returns NULL on overflow
```

That integer-overflow-into-heap-overflow shape is a real and recurring CVE pattern. Worked example 1 runs the `calloc` half through a helper: an overflowing request (`SIZE_MAX / 2 + 1` elements at $2$ bytes) came back `NULL`, printed as $1$ for "is NULL". The lesson-04 defence for a hand multiplication is the same as everywhere: check before you multiply, or let `calloc` check for you.

## `malloc` and friends: `realloc` correctly
<!-- bite: be82ca3b-1ea2-485f-9424-1ae00949a000 -->

```c
char *tmp = realloc(buf, newsize);
if (!tmp) {
    free(buf);           // buf is STILL VALID — realloc didn't free it
    return -1;
}
buf = tmp;
```

```c
buf = realloc(buf, newsize);      // WRONG — on failure you've leaked the original
```

Assigning `realloc`'s result directly to the same pointer leaks the old block when it returns `NULL` — the original is still yours, still valid, and now unreachable. Always use a temporary. Worked example 1 grows $6$ bytes to $64$ through exactly this shape, then attempts a grow to `SIZE_MAX`: the temporary came back `NULL`, the wrapper returned $-1$, and the original contents printed intact.

`realloc` may move the block, so **every other pointer into it is now dangling.** This is C's version of iterator invalidation, and it's why growing a buffer while holding pointers into it is a bug.

## Step 1: orders start with capacity 2
<!-- bite: 1d732647-4495-4680-9a04-027868d079f4 -->

In `menu/main.c`, the three declared bills become a heap buffer started small, on purpose, so the grow in Step 2 has something to do:

```c
    size_t cap = 2;
    size_t count = 0;
    int32_t *orders = malloc(cap * sizeof *orders);
    if (!orders) { printf("alloc failed\n"); return 1; }

    orders[count++] = jollof_price_cents();
    orders[count++] = rice_price_cents();
```

**Done when** you can say why `cap` is a variable and not the literal $3$: the programme is demonstrating the grow, and a capacity the caller chooses is the whole point of heap storage.

## Step 2: grow through a temporary, then free and null
<!-- bite: 966ed618-5b3f-4253-b78d-4b0295f81362 -->

```c
    int32_t *grown = realloc(orders, 3 * sizeof *orders);
    if (!grown) { free(orders); printf("grow failed\n"); return 1; }
    orders = grown;
    orders[count++] = beans_price_cents();
```

On failure the original is freed by hand in the error branch and the programme exits; on success `orders` takes the new block and the third order lands in it. The free-and-null at the end of the complete programme is Step $1$'s contract closed: `free(orders); orders = NULL;`.

**Done when** you can trace both branches: which pointer is freed if `realloc` fails, and why the success branch must not free anything.

## The menu programme now stores orders on the heap
<!-- bite: f9614865-6a26-4973-ac46-7216d4a92806 -->

```c
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdlib.h>
#include "prices.h"

int main(void) {
    size_t cap = 2;
    size_t count = 0;
    int32_t *orders = malloc(cap * sizeof *orders);
    if (!orders) { printf("alloc failed\n"); return 1; }

    orders[count++] = jollof_price_cents();
    orders[count++] = rice_price_cents();

    int32_t *grown = realloc(orders, 3 * sizeof *orders);
    if (!grown) { free(orders); printf("grow failed\n"); return 1; }
    orders = grown;
    orders[count++] = beans_price_cents();

    int64_t total = 0;
    for (size_t i = 0; i < count; i++) {
        printf("order %zu: %" PRId32 " cents\n", i, orders[i]);
        total += orders[i];
    }
    printf("dynamic total: %" PRId64 " cents\n", total);
    free(orders);
    orders = NULL;
    printf("orders freed, orders is NULL: %d\n", orders == NULL);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra main.c prices.o -o menu && ./menu
```

```text
order 0: 3000 cents
order 1: 2500 cents
order 2: 1800 cents
dynamic total: 7300 cents
orders freed, orders is NULL: 1
```

Same $7300$ cents, now from storage sized at run time. **Done when** the total came from the grown buffer and the last line proves the pointer was nulled after the free.

## Every way this goes wrong
<!-- bite: 8d4f70ca-1599-4bff-be42-e5f018c88882 -->

**1. Memory leak** — allocated, never freed. The counting harness in worked example 1 proves one: after a deliberate lost allocation it reports $2$ blocks and $164$ bytes live, where $100$ of those bytes have no owner left. Not immediately fatal, and fatal eventually for a long-running process.

```c
void f(void) {
    char *p = malloc(100);
    if (error) return;      // leaked
    free(p);
}
```

## Every way this goes wrong: use-after-free and double free
<!-- bite: 062f7983-dc8c-4dca-a02b-08f02d0980cd -->

**2. Use-after-free** — using memory you've returned. Worked example 3 reads a freed block: on the recording build it printed non-text garbage bytes and exited $0$ — the allocator had already overwritten the block's head with its own bookkeeping. Often "works" — which is worse, because nothing announces it. An attacker who can control what gets allocated there can control what your programme reads or calls; this is the basis of a large fraction of modern browser and kernel exploits.

**3. Double free** — freeing twice. Worked example 3 frees twice and the run aborted: glibc printed `free(): double free detected in tcache 2`, exit $134$. `p = NULL` after `free` makes the second one a harmless no-op.

## Every way this goes wrong: items 4 to 8
<!-- bite: 68506b1a-f44b-4945-80c5-8548e148e29f -->

**4. Buffer overflow** — writing past the end. `strcpy(buf, "much longer than ten bytes")` into a $10$-byte heap block survived on the recording build but corrupted the output beyond recognition; writing $100000$ bytes in one `memset` aborted with `malloc(): corrupted top size`, exit $134$. Both runs, with their `-Wstringop-overflow` warnings, are in worked example 3. → [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]]

**5. Freeing a non-heap pointer.** `free(&x)` on a stack variable and `free(p + 5)` on an interior pointer both aborted with `free(): invalid pointer`, exit $134$, each with gcc's `-Wfree-nonheap-object` warning quoted in the trace bite. The pointer handed to `free` must be the original `malloc` result, unmoved.

## Every way this goes wrong: items 6 to 8
<!-- bite: 99a05dc3-7a6b-4bf9-96be-bcfe6dc8c6b8 -->

**6. Dangling stack pointer.**

```c
int *f(void) {
    int x = 5;
    return &x;             // x is gone the moment f returns
}
```

**7. Uninitialised read.** `malloc` doesn't zero: read a fresh block before writing and you print whatever was there. `calloc` if you need zeros — worked example 1 prints three of them.

**8. Mismatched allocator.** Memory from a library's allocator must be freed by that library's `free`. Crossing an FFI boundary, this is a real hazard. → [[languages/03-rust/15-unsafe-and-ffi|Rust FFI]]

## Ownership discipline
<!-- bite: 5fb6f9f3-1c53-47ec-80a6-626230825fd5 -->

C has no ownership system, so you impose one by convention. The rules that make a codebase survivable:

**1. Every allocation has exactly one owner** — one place responsible for freeing it.

**2. Document ownership transfer in the API.** Whether a function takes ownership, returns ownership, or borrows should be stated:

```c
/* Returns a newly allocated string; caller must free(). */
char *build_path(const char *dir, const char *file);

/* Borrows `s`; does not retain it. */
void log_line(const char *s);

/* Takes ownership of `node`; frees it on failure. */
int list_append(List *l, Node *node);
```

## Ownership discipline: same level, paired functions
<!-- bite: ab08064a-c293-4471-b4b8-6ccfe3eded30 -->

**3. Allocate and free at the same level.** If a function allocates, its caller frees — or it provides an explicit destructor. **4. Pair constructor and destructor:**

```c
Stack *stack_create(size_t cap);
void   stack_destroy(Stack *s);       // frees everything stack_create allocated
```

## Ownership discipline: `goto cleanup`
<!-- bite: ed4d5577-e789-4e8d-8bd0-a94e0bcb94fe -->

**5. `goto cleanup` for error paths.** This is the one place `goto` is idiomatic C and genuinely better than the alternatives: one exit label, every resource released there, `free(NULL)` making the early-entry cases safe. Worked example 2 is this pattern, complete and run on both its paths.

## Ownership discipline: `goto cleanup`, the fragment
<!-- bite: 4b2af202-847c-4294-9c5f-ca49d08310d0 -->

```c
int process(const char *path) {
    int rc = -1;
    FILE *f = NULL;
    char *buf = NULL;

    f = fopen(path, "r");
    if (!f) goto cleanup;

    buf = malloc(SIZE);
    if (!buf) goto cleanup;

    if (do_work(f, buf) != 0) goto cleanup;

    rc = 0;
cleanup:
    free(buf);          // free(NULL) is safe, so this is fine even on early failure
    if (f) fclose(f);
    return rc;
}
```

Without it you get either nested `if`s five deep or the same cleanup duplicated at every return. The kernel uses this pattern throughout.

## Ownership discipline: `goto cleanup`, the comparison
<!-- bite: aeb6ae76-a99c-4869-89bc-0876893f8ac1 -->

Note this is C reinventing, by hand and by discipline, what [[languages/03-rust/03-ownership|Rust's `Drop`]] and C++'s RAII do automatically:

| | C | Rust |
|---|---|---|
| Free | manual `free()` | automatic at scope exit |
| Double free | UB, exploitable | impossible — one owner |
| Use-after-free | UB, exploitable | impossible — compile error |
| Leak | easy | possible but hard |
| Ownership | a comment | the type system |

## Custom allocation strategies
<!-- bite: b6c87909-4c78-4a55-aeba-c5861cd7c88f -->

Worth knowing, because they sidestep whole categories of the above:

**Arena / bump allocator** — allocate from a big block by moving a pointer, free everything at once:

```c
typedef struct { char *base; size_t used, cap; } Arena;

void *arena_alloc(Arena *a, size_t n) {
    n = (n + 15) & ~(size_t)15;          // align to 16
    if (a->used + n > a->cap) return NULL;
    void *p = a->base + a->used;
    a->used += n;
    return p;
}
```

Allocation is a pointer bump; there is no individual `free`, so **no use-after-free, no double free, no leaks** inside the arena — you reset the whole arena. Perfect for per-request or per-frame lifetimes, which is why compilers, game engines and web servers use them. The complete programme is worked example 3's neighbour below, run and printed.

## Custom allocation strategies: pools and stack allocation
<!-- bite: 69514e76-437b-4ada-aa9c-1aad5b79f8da -->

**Pool allocator** — fixed-size blocks from a free list. $O(1)$, no fragmentation, ideal for many same-sized objects. A concept here, not run: the lesson's measured ground is the arena and the counting harness.

**Stack allocation with VLAs or `alloca`** — avoid both. VLAs can't fail gracefully and blow the stack on attacker-controlled sizes; `alloca` is worse. C11 made VLAs optional for good reason.

## Worked example 1: the counting harness
<!-- bite: 701cab0e-1d18-484f-a2cf-26041de14d14 -->

Save as `heap_count_check.c`. The harness is three wrappers and two counters: every `tmalloc` adds a block and its bytes, every `tfree` subtracts, and `grow` adjusts by the size difference only when `realloc` succeeds:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static long live_blocks = 0;
static long live_bytes = 0;

static void *tmalloc(size_t n) {
    void *p = malloc(n);
    if (p) { live_blocks++; live_bytes += (long)n; }
    return p;
}
static void tfree(void *p, size_t n) {
    if (p) { live_blocks--; live_bytes -= (long)n; }
    free(p);
}
static int grow(char **p, size_t old_n, size_t new_n) {
    char *tmp = realloc(*p, new_n);
    if (!tmp) return -1;
    *p = tmp;
    live_bytes += (long)new_n - (long)old_n;
    return 0;
}
static void *try_calloc(size_t n, size_t sz) { return calloc(n, sz); }

int main(void) {
    char *orders = tmalloc(6);
    if (!orders) return 1;
    strcpy(orders, "jollof");
    printf("after alloc: blocks %ld bytes %ld\n", live_blocks, live_bytes);

    if (grow(&orders, 6, 64) != 0) { tfree(orders, 6); return 1; }
    strcpy(orders, "jollof-rice-beans");
    printf("after grow: blocks %ld bytes %ld orders %s\n",
           live_blocks, live_bytes, orders);

    size_t huge_n = SIZE_MAX;
    int grow_rc = grow(&orders, 64, huge_n);
    printf("grow to SIZE_MAX rc: %d orders still: %s\n", grow_rc, orders);

    char *leaked = tmalloc(100);
    printf("after leaked alloc: blocks %ld bytes %ld\n", live_blocks, live_bytes);
    tfree(leaked, 100);
    tfree(orders, 64);
    printf("after frees: blocks %ld bytes %ld\n", live_blocks, live_bytes);

    int *z = calloc(3, sizeof *z);
    if (!z) return 1;
    printf("calloc zeros: %d %d %d\n", z[0], z[1], z[2]);
    free(z);

    void *huge = try_calloc(SIZE_MAX / 2 + 1, 2);
    printf("overflowing calloc is NULL: %d\n", huge == NULL);
    if (huge) free(huge);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra heap_count_check.c -o heap_count_check && ./heap_count_check
```

## Worked example 1: the trace
<!-- bite: 8cb44d01-b055-44ca-a2ff-2be81644d442 -->

```text
after alloc: blocks 1 bytes 6
after grow: blocks 1 bytes 64 orders jollof-rice-beans
grow to SIZE_MAX rc: -1 orders still: jollof-rice-beans
after leaked alloc: blocks 2 bytes 164
after frees: blocks 0 bytes 0
calloc zeros: 0 0 0
overflowing calloc is NULL: 1
```

Count it line by line: $1$ block, $6$ bytes. Grow succeeds: still $1$ block — `realloc` replaces, it does not add — at $64$ bytes, contents intact. Grow to `SIZE_MAX` fails: return $-1$, and `orders still: jollof-rice-beans` on the next line, the temporary-pointer contract keeping the original alive and reachable. The leaked $100$ bytes sit in the counters as $2$ blocks, $164$ bytes = $64 + 100$ — that line is what a leak looks like when you can count it; the programme then frees it by hand purely so the demonstration exits clean, which a real leak loop never does. After both frees: $0$, $0$. `calloc`'s three ints are $0$. And the overflowing `calloc` returned `NULL` — $1$ — exactly the check `malloc(n * size)` cannot make for itself. No `valgrind` was run for any of this: `which valgrind` finds nothing on the recording machine, so the harness above is the leak evidence, and no valgrind output is quoted anywhere in this lesson.

## Worked example 2: `goto cleanup`, both paths run
<!-- bite: 1a00d9d4-a7e1-474a-88cb-fac51ebc2cc3 -->

Save as `cleanup_check.c`:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int process(const char *path) {
    int rc = -1;
    FILE *f = NULL;
    char *buf = NULL;
    f = fopen(path, "w");
    if (!f) goto cleanup;
    buf = malloc(64);
    if (!buf) goto cleanup;
    snprintf(buf, 64, "jollof: 3000 cents");
    fprintf(f, "%s\n", buf);
    rc = 0;
cleanup:
    free(buf);
    if (f && fclose(f) != 0) rc = -1;
    return rc;
}

int main(void) {
    printf("good path rc: %d\n", process("cleanup-orders.txt"));
    printf("bad path rc: %d\n", process("/nonexistent-dir-xyz/orders.txt"));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra cleanup_check.c -o cleanup_check && ./cleanup_check
```

## Worked example 2: the trace
<!-- bite: bb419b9e-df2e-47da-8339-a583510cd8d7 -->

```text
good path rc: 0
bad path rc: -1
```

The good path acquires the file, allocates, writes, sets `rc = 0`, and falls through the label freeing both resources. The bad path's `fopen` fails, jumps straight to `cleanup`, where `free(NULL)` is the no-op that makes the unallocated `buf` safe to release and the `if (f)` guard skips the close. One exit label served both paths — and every path in between, had the allocation failed a line later.

## Worked example 3: the arena, run
<!-- bite: c3e30ea6-f67d-4e0f-9baf-cae4b4f8b812 -->

Save as `arena_check.c`:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { char *base; size_t used, cap; } Arena;

static void *arena_alloc(Arena *a, size_t n) {
    n = (n + 15) & ~(size_t)15;
    if (a->used + n > a->cap) return NULL;
    void *p = a->base + a->used;
    a->used += n;
    return p;
}

int main(void) {
    Arena a;
    a.cap = 64;
    a.used = 0;
    a.base = malloc(a.cap);
    if (!a.base) return 1;
    char *x = arena_alloc(&a, 7);
    char *y = arena_alloc(&a, 7);
    if (!x || !y) { free(a.base); return 1; }
    strcpy(x, "jollof");
    strcpy(y, "rice");
    printf("%s %s used %zu\n", x, y, a.used);
    a.used = 0;
    printf("after reset used %zu cap %zu\n", a.used, a.cap);
    free(a.base);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra arena_check.c -o arena_check && ./arena_check
```

```text
jollof rice used 32
after reset used 0 cap 64
```

Each $7$-byte request rounds up to a $16$-byte stride, so two allocations leave `used` at $32$ — the alignment tax the one-liner in the fragment pays openly. Reset sets `used` to $0$ and the whole arena is reusable; the single `free(a.base)` at the end is the only free in the programme, which is the point.

## Worked example 4: double free, deliberately
<!-- bite: 9423b517-9f70-4a3d-a604-fb716dedb363 -->

Save as `doublefree_crash.c`. Deliberate crash, under `timeout`:

```c
#include <stdlib.h>
#include <stdio.h>
int main(void) {
    char *p = malloc(10);
    if (!p) return 1;
    p[0] = 'x';
    free(p);
    printf("first free done\n");
    fflush(stdout);
    free(p);
    printf("second free done\n");
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra doublefree_crash.c -o doublefree_crash && timeout 3 ./doublefree_crash; echo exit:$?
```

```text
warning: pointer ‘p’ used after ‘free’ [-Wuse-after-free=]
first free done
free(): double free detected in tcache 2
timeout: the monitored command dumped core
exit:134
```

Exit $134$ is $128 + 6$, signal $6$, the abort signal — glibc caught the second free and aborted. The warning is real and trimmed; the abort text is this allocator's, recorded, not a language promise. `fflush` before the bad line is what guarantees "first free done" survives to be quoted.

## Worked example 4: the rest of the crash catalogue
<!-- bite: c1f5e892-2028-4ce0-aa37-c934fafc5181 -->

Three more recorded shapes, each its own small programme run the same way. Use-after-free: allocate, copy `"jollof"`, `free`, then print through the pointer — gcc warned `pointer ‘p’ used after ‘free’`, and the run printed non-text garbage bytes and exited $0$ on the recording build.

## Worked example 4: the rest of the crash catalogue: wrong pointers
<!-- bite: 8f2eca14-d5b6-4c75-a216-2a59b7460090 -->

Freeing the wrong pointer: `free(&x)` on a stack `int`, and `free(p + 5)` interior, each warned `'free’ called on unallocated object` / `with nonzero offset 5` (`-Wfree-nonheap-object`) and aborted with `free(): invalid pointer`, exit $134$.

## Worked example 4: the overflow programme
<!-- bite: 938c6e21-db8d-4596-a826-21165c6f6dee -->

Heap overflow at scale:

```c
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
int main(void) {
    char *buf = malloc(10);
    if (!buf) return 1;
    printf("writing 100000 bytes into 10-byte heap buf\n");
    fflush(stdout);
    memset(buf, 'A', 100000);
    printf("survived\n");
    free(buf);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra bigoverflow.c -o bigoverflow && timeout 3 ./bigoverflow; echo exit:$?
```

```text
warning: ‘memset’ writing 100000 bytes into a region of size 10 overflows the destination [-Wstringop-overflow=]
writing 100000 bytes into 10-byte heap buf
malloc(): corrupted top size
exit:134
```

Same $134$, different wreckage: the write ran through the allocator's `top` chunk metadata until `free`'s neighbour check caught it. **All deliberate crashes, labelled as such.** The portable facts are the warnings and the contracts; the exits and messages are what this build did, quoted so you recognise the shape, never promised.

## The C in this lesson
<!-- bite: 6a4e1ddc-698e-4123-af7a-ede053da72cb -->

1. **Four homes**: stack (automatic, small, faults when overrun), heap (asked for, checked, handed back), static (whole run), text (read-only).
2. **Contracts**: `malloc` uninitialised or `NULL`; `calloc` zeroed and overflow-checked; `realloc` through a temporary, original valid on failure; `free(NULL)` a no-op, so null-after-free is safe discipline.
3. **Counting evidence**: the harness proved $6 \to 64$ bytes in one block, a failed grow keeping contents, a $100$-byte leak as $2$ blocks/$164$ bytes, and a clean $0$/$0$ exit.
4. **Failure catalogue, measured**: double free and bad free abort at $134$ with named warnings; use-after-free printed garbage and exited $0$; a $100000$-byte overflow aborted at $134$.
5. **Ownership by convention**: one owner, documented transfers, constructor/destructor pairs, `goto cleanup`, and arenas where lifetimes come in groups.

## Rules
<!-- bite: 11d6f55b-4b65-44f6-9fc0-1caf9ea139ff -->

1. **Check every allocation.**
2. **`p = NULL` after `free`.**
3. **`calloc` for arrays** — it checks the multiplication.
4. **Temporary for `realloc`.**
5. **One owner per allocation, documented.**
6. **`goto cleanup` for multi-resource error paths.**
7. **Count your allocations while learning the discipline; use sanitizers and Valgrind where the machine has them.** Neither was available on the recording machine — sanitizer builds fail to link and `which valgrind` finds nothing — so both are named here, not quoted. Their ground is the tooling lesson at the end of the subject.
8. **Consider an arena** when lifetimes are naturally grouped.

## Common pitfalls and traps
<!-- bite: caad1d3f-df67-45bc-845a-31c8865b6d8f -->

1. **Assigning `realloc` straight back.** `buf = realloc(buf, n)` leaks the still-valid original on failure. The temporary is the whole fix, and worked example 1's failed grow printed the surviving contents to prove it.
2. **Forgetting the check.** `NULL` from an allocation is not an edge case; it is the documented failure return, and storing through it is the crash the check exists to prevent.
## Common pitfalls and traps: continued
<!-- bite: 26add168-e4a2-4098-a4c1-be9ece7517c0 -->

3. **Freeing a moved pointer.** `p += 5; free(p)` frees an interior address — aborted at $134$ here, with `-Wfree-nonheap-object` naming the nonzero offset.
4. **Reading freed memory because it "still works".** The UAF run exited $0$ printing garbage; exit $0$ is not evidence of correctness, it is the absence of a witness.
5. **Hand-rolling `n * sizeof *p` with attacker-sized $n$.** The product wraps before `malloc` ever sees it. `calloc(n, sizeof *p)` checks the multiplication for you.
6. **Returning a pointer into a block another function grew.** After a successful `realloc` the old address is dangling even though the contents survive at the new one.

## Check your understanding
<!-- bite: bfb6fec0-769a-4639-86ca-cce30889e178 -->

Try each one before you open the answer.

1. <!-- q: mcq id="88cf267f" -->
   `buf = realloc(buf, newsize);` fails internally. What is true afterwards?

   - [x] The original block is still valid, and its address is lost — a leak
   - [ ] The original block was freed, so nothing is lost
   - [ ] `buf` holds a smaller valid block

   <details><summary>Answer</summary>

   The original is still valid — a failed `realloc` frees nothing — but the assignment overwrote its only pointer with `NULL`. That is a leak, and exactly why the temporary-pointer shape exists.

   </details>

2. <!-- q: exact id="a651afc1" answer="134" -->
   A deliberate double-free under `timeout` ends with the shell reporting `exit:134`. The convention is $128$ plus the signal number. Type the signal number.

   <details><summary>Answer</summary>

   $6$: $134 - 128 = 6$, the abort signal — glibc's abort on the second free in worked example 4.

   </details>

3. <!-- q: gap id="4f7aa0e0" answers="NULL" -->
   After `free(p)`, assigning `p = ___` makes any second `free(p)` a defined no-op, because freeing `NULL` is safe.

   <details><summary>Answer</summary>

   `NULL`. `free(NULL)` does nothing by contract, so the null-after-free habit turns a double free into a harmless second call.

   </details>

4. <!-- q: open id="b861f2a2" -->
   Why does a use-after-free that prints garbage and exits $0$ worry a reviewer more, not less, than one that crashes?

   <details><summary>Answer</summary>

   Model answer: the crash at least announces the bug; the quiet run propagates corrupted bytes as if they were data, and an allocator reuse can later turn the same read into attacker-controlled values. Exit $0$ proved nothing about the block's validity.

   </details>

5. <!-- q: mcq id="ea2ab7b6" -->
   Which allocation asks the allocator to check the `n * size` multiplication itself?

   - [ ] `malloc(n * sizeof *p)`
   - [ ] `malloc(n * sizeof(int))`
   - [x] `calloc(n, sizeof *p)`

   <details><summary>Answer</summary>

   `calloc`. It computes the product with overflow checking and returns `NULL` on overflow — worked example 1's $1$ for "is NULL" — where the `malloc` forms wrap first and ask for the wrong size confidently.

   </details>

6. <!-- q: exact id="36f0b26c" answer="164" -->
   The harness reports $2$ live blocks totalling $164$ bytes after a $64$-byte orders buffer and one leaked allocation. Type the leaked allocation's size in bytes.

   <details><summary>Answer</summary>

   $100$: $164 - 64 = 100$ — the deliberate leak the harness counted before the programme freed it by hand to exit clean.

   </details>

## Check your understanding: worked problems
<!-- bite: d5207e8b-6198-4c1a-8afd-e1d1f151cd16 -->

1. <!-- q: exact id="cdc668dd" answer="32" -->
   An arena with $16$-byte alignment strides serves two requests of $7$ bytes each. Type the value of `used` afterwards, in bytes — the run in worked example 3 is the model.

   <details><summary>Answer</summary>

   $32$: each request rounds $7$ up to $16$, and $16 + 16 = 32$ — the printed `used 32` line.

   </details>

2. <!-- q: exact id="52828e84" answer="7300" -->
   The grown orders buffer holds $3000$, $2500$ and $1800$ cents. Type the total the menu programme printed.

   <details><summary>Answer</summary>

   $7300$: $3000 + 2500 = 5500$, then $5500 + 1800 = 7300$ — the heap total, same as the declared array's.

   </details>

3. <!-- q: gap id="2d1e4f0d" answers="-1" -->
   `grow` to `SIZE_MAX` returned ___ from the wrapper, while the original contents "jollof-rice-beans" printed intact on the next line.

   <details><summary>Answer</summary>

   $-1$. The temporary-pointer shape kept the original reachable and valid, so a failed grow is a reported error, not a leak or a loss.

   </details>

4. <!-- q: open id="3169e29b" -->
   A `goto cleanup` label calls `free(buf)` where `buf` was never allocated because `fopen` failed first. Why is that safe, and what guards the matching `fclose`?

   <details><summary>Answer</summary>

   Model answer: `buf` was initialised to `NULL` and `free(NULL)` is a defined no-op, so the early jump is harmless. The `fclose` instead needs an explicit `if (f)` guard, because closing `NULL` is not defined — worked example 2 ran exactly that bad path to `rc: -1` cleanly.

   </details>

## Practice — independent task
<!-- bite: 6b16c325-c991-4528-b769-36172f5cd75a -->

In `menu/` and a scratch folder:

1. Grow the menu orders buffer twice — capacity $2 \to 3 \to 4$ — adding a fourth price in the lesson-04 style, still through temporaries, with `count` carried beside the pointer. Predict the printed total before running.
2. Extend the counting harness with a `tcalloc` wrapper and switch the orders allocation to it. Confirm the counters still return to $0$ blocks, $0$ bytes.
## Practice — independent task: continued
<!-- bite: 16a696d9-096b-48c5-8551-a85548ceda5e -->

3. Reproduce the grow-failure line: attempt a grow to a size your wrapper cannot satisfy, and print the original contents afterwards to prove they survived.
4. Run the double-free programme under `timeout`, then fix it by nulling after the first free and confirm the second free is now silent and the exit is $0$ — without a cast or a warning suppressed.

**Done when** the four-order total matches your prediction from the grown buffer, counters end at zero, the failed grow left contents intact, and the fixed double-free programme exits $0$ with no `-Wuse-after-free` warning.

## Your project so far
<!-- bite: 6527deda-3966-43a6-9795-ffa631fadfc4 -->

```text
menu/
├── main.c                  ← lesson 08: orders on the heap, grown realloc-through-temporary, freed and nulled
├── prices.h                ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
└── prices.c                ← lesson 05: definitions at exact widths; static helper total_of in int64_t
```

The standalone checks (`heap_count_check.c`, `cleanup_check.c`, `arena_check.c`, and the deliberate-crash `doublefree_crash.c` and `bigoverflow.c`) are scratch experiments, not part of the kept programme. The crash programmes exist to be run under `timeout` only. No `valgrind` run exists to list: the tool is absent on the recording machine.

## Tradeoffs, limits and extensions
<!-- bite: 9e00e618-5826-467c-a5fb-cbd41819c614 -->

The heap buys run-time sizing and pays with a lifetime contract nothing enforces: every block needs an owner, a check, a matching free and a null, written by hand, forever. The counting harness is a teaching instrument, not a tracking allocator for production — it counts only calls routed through it. The pool allocator is described, not run; an arena covers the grouped-lifetime case this programme actually has. Sanitizer and Valgrind reports would name the catalogue's dynamic half precisely, but sanitizer builds fail to link on the recording machine (missing runtime libraries) and Valgrind is not installed, so both remain named tools with unquoted output here — their proper ground is the tooling lesson, on a machine that has them.

## Before moving on
<!-- bite: 4bca32a3-acdd-4d81-870a-daa0a1ce1e72 -->

The orders now live in storage sized at run time, grown safely, counted, and freed clean. But each order is still three loose values — a price here, a name there, a count carried separately. Grouping them into one record the programme can pass around whole, and knowing exactly how that record is laid out in memory, is next.

**Next:** [[languages/04-c/09-structs-unions-and-layout|09 — Structs, Unions and Layout]]. One `Order` record, its measured padding and offsets, unions, and flexible array members.

## Related
<!-- bite: 6feefe11-4452-44b3-9c1a-d337837628fc -->
- [[languages/04-c/06-pointers|Pointers]] — what you're managing
- [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]] — what these bugs formally are
- [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]] — ASan and Valgrind
- [[languages/03-rust/03-ownership|Rust: Ownership]] — this discipline, enforced
- [[os/fundamentals|OS Fundamentals]] — virtual memory underneath
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 687f4f9e-1c94-450f-999c-548cfd31ba4e -->

- **Run-verified:** every complete programme here was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only — the menu programme (orders $3000$/$2500$/$1800$ from a heap buffer grown $2 \to 3$ through a temporary, total $7300$, freed and nulled), `heap_count_check.c` ($1$ block $6$ bytes $\to$ $1$ block $64$ bytes, failed grow to `SIZE_MAX` returning $-1$ with contents intact, deliberate leak counted at $2$ blocks/$164$ bytes then freed to $0$/$0$, `calloc` zeros, overflowing `calloc` `NULL`), `cleanup_check.c` (good path $0$, bad path $-1$ through the label), `arena_check.c` (two $7$-byte requests at `used 32`, reset to $0$), and a $40$ MB stack array that dumped core at exit $139$ under `timeout`. Deliberate crashes run under `timeout` in child invocations and labelled as such: double free aborted with `free(): double free detected in tcache 2` at exit $134$ (`-Wuse-after-free` quoted trimmed), the $100000$-byte heap `memset` aborted with `malloc(): corrupted top size` at exit $134$ (`-Wstringop-overflow` quoted), freeing a stack address and an interior pointer each aborted with `free(): invalid pointer` at exit $134$ (`-Wfree-nonheap-object` quoted), and a use-after-free read printed non-text garbage bytes and exited $0$ on this build — recorded, never promised. **Tooling verdict, checked once:** `which valgrind` finds nothing on the recording machine, so no valgrind output is quoted and the counting harness carries the leak evidence; sanitizer builds fail to link (missing ASan/UBSan runtime libraries, [[languages/04-c/02-the-compilation-model|lesson 02]]), so sanitizer commands remain labelled fragments there. The pool allocator is described, not run.
- **Level:** Intermediate. **Covers:** The storage regions, `malloc`/`free`, and a catalogue of every way this goes wrong — because it's the same list that fills the CVE database. `[reference]` material, run-verified as above; no production C project stands behind these notes yet.
