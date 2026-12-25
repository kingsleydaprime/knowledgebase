---
id: 364b6e31-f2b3-4ab0-93a0-2bee948aa41d
---

# The Standard Library

**The standard library is the guaranteed set of C functions — I/O, text, memory, maths, time — deliberately small, traps included.**

## Before you start
<!-- bite: ee4cc403-e8f9-4259-ab25-e82aad607175 -->

You need [[languages/04-c/09-structs-unions-and-layout|lesson 09]]'s `menu/`: `Order` records with measured layout, copied whole and passed by pointer. You should be able to build text with `snprintf` inside a known buffer, check an allocation before storing through it, and say why a `void *` comparator must cast back before reading. This lesson tours what the library gives the menu programme instead of hand-rolled versions of each.

After this lesson you will be able to:

1. Format safely with `snprintf`, read lines with `fgets`, and write and re-read a file with checked `fopen`/`fclose`.
2. Sort and search with `qsort` and `bsearch` through an overflow-safe comparator, run whole.
3. Parse integers with `strtol` — digits, trailing garbage and range all distinguished — instead of `atoi`.
4. Tokenise with `strtok_r` and say why plain `strtok` corrupts a nested scan, demonstrated.
5. Say which generators are safe for what: `rand` seeded for teaching runs, a CSPRNG for anything secret, never `rand` for keys.
6. Use `math.h`, `time.h`, `ctype.h`, `errno.h` and variadic functions correctly enough to avoid their named traps: `-lm` portability, static buffers, the `unsigned char` cast, checking `errno` only after failure.

## What the standard library is
<!-- bite: c71ffd8f-2fb6-4584-9385-fa320802952e -->

Every programme so far has already used it: `printf` since the first menu, `malloc` since the heap lesson, `strlen` and `snprintf` since strings. The standard library is that layer — the functions the C standard itself specifies, present in every conforming implementation, with contracts exact enough to run against. It is also, deliberately, little: no collections, no string type, no error type worth the name. Knowing exactly what is there, and which of its corners bite, is most of using C day to day.

## Think of it like this
<!-- bite: 44192173-9e12-459f-b292-0e0792303be2 -->

Think of the cutlery drawer in a small kitchen: knives, forks, spoons, a ladle, nothing fancy — and one drawer knife that is really a razor if you grab it wrong. You cook everything with what is there, you learn which blade needs care, and when the meal needs a food processor you go and buy one.

**Where the analogy stops working.** Cutlery does not change its contract between kitchens, but library functions have failure returns you must read, buffers whose sizes you must supply, and platform cousins (POSIX, glibc extensions) under the same names. The drawer is specified; the hands still have to be careful.

## Where we stopped
<!-- bite: 0984c671-0ce3-4909-aa4c-af804db21a2c -->

`menu/` holds `prices.h`, `prices.c` and `main.c`: three `Order` records totalling $7300$ cents, layout measured at $16$ bytes each. The programme still prints by hand and keeps its bills in declaration order. This lesson sorts them through the library, builds its receipt line with `snprintf`, tokenises the dish list with the reentrant tokenizer, and writes orders to a file and back.

## Terms used in this lesson
<!-- bite: db4e25f7-9b36-4d9e-9749-abadb6a629b9 -->

1. **Standard library**: The functions and headers the C standard guarantees — `<stdio.h>`, `<stdlib.h>`, `<string.h>`, `<math.h>`, `<time.h>`, `<errno.h>` and the rest. `printf` is one of them; every programme here is already using it.
2. **Stream**: An open file abstraction, `FILE *`, that `stdio` functions read and write through. `stdin`, `stdout` and `stderr` are the pre-opened streams.
3. **Format string**: The literal "%d cents" style template `printf` family functions parse for conversions, each demanding a matching argument type.
4. **Comparator**: A function `int cmp(const void *, const void *)` returning negative, zero or positive, by which `qsort` and `bsearch` order elements they cannot see the type of.
## Terms used in this lesson: continued
<!-- bite: 44a0aae4-19e0-45c4-9fd7-c6e45527b671 -->

5. **Token**: One piece of a string cut at delimiter characters, as `strtok` returns it. The delimiters themselves are overwritten with `'\0'`.
6. **Reentrant**: Safe to call again while a previous call is still in progress, because its state lives with the caller. `strtok_r` keeps state in a `char **` you supply; `strtok` keeps it in a hidden static.
7. **CSPRNG**: A cryptographically secure pseudo-random number generator, safe for keys and tokens. `rand` is not one, however it is seeded.
8. **Errno**: The thread-local integer `<errno.h>` sets on failure, read through `strerror`/`perror` only after a function has reported one.

## How small it is
<!-- bite: 9baa0ddf-4c69-4d90-af53-ad5665d907d2 -->

There are no collections, no strings, no hash maps, no JSON, no networking, no threads before C11, no sorting beyond `qsort`, and no error type. The C standard library is roughly: I/O, string-and-memory functions, allocation, math, time, and a handful of utilities.

Everything else you either write or take as a dependency — which is why every large C project has its own vector, its own hash table, and its own string builder. That duplication is a real cost of the language. The tour below stays inside what is there, run whole in menu terms, with the traps named where the run or the warning earns them.

## Seeing the library over the menu
<!-- bite: 5cfe4675-59a1-4c94-9ddf-66484dfb9052 -->

One map of the tour: which header serves which part of the menu programme.

![The standard library mapped over the menu programme: stdio formats the receipt and handles the orders file, stdlib sorts and searches the bills, parses numbers and owns allocation, string and memory functions tokenise the dish list and copy bytes, math and time serve calculations and timestamps, and errno reports failures after the fact](images/c-stdlib-map.svg)

## `<stdio.h>`
<!-- bite: b5eff572-baf5-453d-a1ed-e9830d082d42 -->

```c
printf("%s is %d\n", name, age);
fprintf(stderr, "error: %s\n", msg);
snprintf(buf, sizeof buf, "%d", n);        // the safe formatter
sprintf(buf, "%d", n);                      // no bound — avoid

int n = scanf("%d", &x);                    // returns items matched — CHECK IT
fgets(line, sizeof line, stdin);            // safe line input
```

**Format specifiers:**

```text
%d %i   int              %u    unsigned
%ld     long             %lld  long long
%zu     size_t           %f %g  double
%c      char             %s    char* (NUL-terminated)
%p      void*            %x %o  hex / octal
%%      a literal %
%-10s   left-align in 10  %.2f  two decimals   %*d  width from an argument
%" PRId64 "  int64_t (from <inttypes.h>)
```

## `<stdio.h>`: what goes wrong
<!-- bite: d4eac42f-257f-42b3-a40c-8083821ce4d4 -->

**Mismatched specifiers are undefined behaviour**, not a conversion:

```c
printf("%d\n", 3.14);          // UB — reads the wrong bytes
printf("%s\n", 42);            // UB — treats 42 as an address. Segfault.
```

Both were compiled and run here. The first printed a garbage integer (recorded run: $773488456$ — a bit pattern read off the wrong register, not a conversion of $3.14$). The second segfaulted under `timeout`, exit $139$. `-Wformat` (in `-Wall`) caught both at compile time with real diagnostics, trimmed:

```text
warning: format ‘%d’ expects argument of type ‘int’, but argument 2 has type ‘double’ [-Wformat=]
warning: format ‘%s’ expects argument of type ‘char *’, but argument 2 has type ‘int’ [-Wformat=]
```

## `<stdio.h>`: the format-string trap
<!-- bite: 824663d4-a36d-4406-b02b-36537a5f7d28 -->

**Never pass user input as the format string:**

```c
printf(user_input);            // FORMAT STRING VULNERABILITY
printf("%s", user_input);      // correct
```

Run with the format string `"%x %x"`, the wrong form printed two hex addresses read from the argument registers — values that change per run, quoted here only as a shape — while the correct form printed the literal `%x %x`. `%n` in a format string *writes* to memory, so a user-controlled format is an arbitrary-write primitive; this was a major exploit class through the 2000s.

## `<stdio.h>`: files
<!-- bite: 947b287c-694e-4c09-8bdd-fd77ae48cbcf -->

```c
FILE *f = fopen("data.txt", "r");        // "r" "w" "a" "r+" "w+" "rb" ...
if (!f) { perror("fopen"); return -1; }

fgets(buf, sizeof buf, f);
fread(buf, 1, n, f);
fwrite(buf, 1, n, f);
fprintf(f, "...");
fseek(f, 0, SEEK_END); long size = ftell(f); rewind(f);
fclose(f);                                // check the return value if you wrote data
```

`FILE *` is an opaque handle — the standard library's own example of the pattern the modular-C lesson builds by hand. Worked example 1 writes the menu orders to a file, reads them back line by line, then tries a missing file and lets `perror` speak.

## `<stdio.h>`: files, buffering
<!-- bite: a22d0fed-db1f-4d70-93ea-b3c1f0ce12ab -->

**Buffering matters.** `stdout` is line-buffered to a terminal and **fully buffered to a pipe or file** — which is why output vanishes when you redirect and the programme crashes before flushing:

```c
fflush(stdout);
setvbuf(stdout, NULL, _IONBF, 0);      // unbuffered
```

`stderr` is unbuffered, which is why debug output belongs there. **Check `fclose`.** Data can still be in a buffer; a failed flush surfaces there and nowhere else.

## `<stdlib.h>`
<!-- bite: 30369cde-1c8e-49a4-8be7-6f76389c66d5 -->

```c
malloc calloc realloc free                 // memory lesson

int   atoi(const char *s);                 // no error detection at all
long  strtol(const char *s, char **end, int base);   // use this

exit(EXIT_SUCCESS); exit(EXIT_FAILURE);
atexit(cleanup_fn);
abort();                                    // no cleanup, raises SIGABRT

qsort(base, n, size, cmp);
bsearch(key, base, n, size, cmp);

int r = rand();                             // NOT for anything security-related
srand(time(NULL));

char *v = getenv("HOME");                   // may be NULL
system("ls");                               // shell injection if any input is user-controlled
```

## `<stdlib.h>`: parsing with `strtol`
<!-- bite: f34ee4de-955d-476a-bcd5-126a40b19d57 -->

**`atoi` cannot report failure** — it returns $0$ for both `"0"` and `"banana"`. Use `strtol`:

```c
errno = 0;
char *end;
long v = strtol(s, &end, 10);
if (end == s)                { /* no digits */ }
else if (*end != '\0')       { /* trailing garbage */ }
else if (errno == ERANGE)    { /* out of range */ }
```

Verbose, and it's the only way to parse an integer correctly in C. Worked example 2 runs all three branches plus the `atoi` contrast.

## `<stdlib.h>`: `rand` is not a CSPRNG
<!-- bite: 32829b41-6587-41ff-89aa-c954e7ae9ac5 -->

**`rand()` is not a CSPRNG.** Seeded with $42$ on the recording machine it printed $1483128881$, $708592740$, $71876166$ — reproducible there, which is the teaching point and the security failure in one: anyone who knows the seed knows the sequence. For anything security-relevant use a CSPRNG supplied by the platform (`getrandom` on Linux, `arc4random_buf` on BSD/macOS — on the recording glibc it needed `-D_DEFAULT_SOURCE` under `-std=c17` to be declared, then ran; the values are random by design and none is claimed) or read `/dev/urandom`. `srand(42)` sequences are also implementation-specific: the numbers above are this libc's, recorded, not a portable promise.

## `<string.h>`
<!-- bite: 1977568c-eec1-47fa-8691-66cf4d938667 -->

Covered in [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]]. The summary:

- **Use:** `snprintf`, `memcpy`, `memmove`, `memset`, `strlen`, `strcmp`, `strchr`, `strstr`
- **Avoid:** `strcpy`, `strcat`, `sprintf` (no bounds), `strncpy` (may not terminate), `gets` (removed from the language)

`memset` for zeroing secrets is a trap — the optimiser deletes a write to memory that's about to be freed. Use `memset_s` (C11 Annex K), `explicit_bzero`, or a `volatile` function pointer. Worked example 3 runs the use-list whole, tokeniser included.

## `<string.h>`: `strtok` and the nested scan
<!-- bite: ecb925c2-4d3f-48c1-89ee-83b1008bac81 -->

```c
char *tok = strtok(line, ",");
while (tok) { tok = strtok(NULL, ","); }
```

`strtok` remembers where it stopped in a hidden static — every call, on every string, shares that one place. Nested tokenising therefore corrupts the outer scan. Run, not asserted:

```c
#include <stdio.h>
#include <string.h>
int main(void) {
    char outer[] = "jollof,rice,beans";
    char inner[] = "a;b;c";
    char *ot = strtok(outer, ",");
    printf("outer1 %s\n", ot);
    char *it = strtok(inner, ";");
    printf("inner1 %s\n", it);
    ot = strtok(NULL, ",");
    printf("outer next after inner (broken): %s\n", ot ? ot : "(null)");
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra strtok_nested.c -o strtok_nested && ./strtok_nested
```

```text
outer1 jollof
inner1 a
outer next after inner (broken): b;c
```

## `<string.h>`: `strtok_r`, the reentrant form
<!-- bite: d02fa4ef-4ef6-480b-9bd2-c942c776134d -->

Resuming the outer scan returned the inner string's next token, `b;c` — the static state was overwritten mid-scan. The fix is `strtok_r`, which takes the state explicitly (`char **saveptr`, yours to keep per scan) and is therefore reentrant across nested scans and threads. It is POSIX, not ISO C: under `-std=c17` on the recording machine it needed `#define _POSIX_C_SOURCE 200809L` before the includes to be declared at all — without the macro, gcc's implicit-declaration error named `strtok` as the suggestion. The menu programme at the end of the teaching sections uses `strtok_r` with that macro line in place.

## `<errno.h>`
<!-- bite: 571a6eea-7af5-4850-9672-b749353acbd9 -->

```c
#include <errno.h>

errno = 0;                     // reset BEFORE the call
FILE *f = fopen(path, "r");
if (!f) {
    fprintf(stderr, "fopen: %s\n", strerror(errno));
    perror("fopen");           // prints "fopen: No such file or directory"
}
```

C's error mechanism: a thread-local global integer, set by library functions on failure.

Two rules: **only check `errno` after a function has indicated failure** (a successful call may set it anyway), and **reset it to $0$ first** if the function you're calling doesn't have an unambiguous failure return. Worked example 1's missing-file branch ran exactly this: `fopen` returned `NULL`, then `perror` printed `fopen missing: No such file or directory`.

Compared to [[languages/03-rust/07-option-and-result|`Result<T, E>`]] or even [[languages/02-go/05-errors|Go's error returns]], this is genuinely bad: it's easy to ignore, easy to clobber with an intervening call, and carries no context.

## `<math.h>`
<!-- bite: 01a1837f-ab72-4d32-affb-890a87fc1901 -->

```c
sqrt pow fabs floor ceil round trunc fmod
sin cos tan asin acos atan atan2
exp log log2 log10
isnan(x) isinf(x) fmin fmax
M_PI                            // POSIX, not ISO C — define your own for portability
```

**Link with `-lm`** on Linux, or you may get `undefined reference to 'sqrt'` — a classic first linker error on older setups. Correction from the recording machine: glibc $2.43$ there linked the maths programme *without* `-lm` just as happily as with it, both runs printing the same values. Keep `-lm` in portable build commands; do not be surprised when a modern glibc does not need it. `M_PI` is likewise not ISO C: define your own constant if you compile with `-std=c17` strict conventions (the recording build hides it without a feature macro). Worked example 4 runs the set.

## `<time.h>`
<!-- bite: 6dd9057b-3298-448a-b138-594a137b6508 -->

```c
time_t now = time(NULL);
struct tm *lt = localtime(&now);          // returns a STATIC buffer — not thread-safe
localtime_r(&now, &tm_buf);               // POSIX reentrant version — prefer it

char buf[64];
strftime(buf, sizeof buf, "%Y-%m-%d %H:%M:%S", &tm);

clock_t start = clock();                  // CPU time, not wall time
clock_gettime(CLOCK_MONOTONIC, &ts);      // POSIX — use MONOTONIC for measuring elapsed time
```

`CLOCK_MONOTONIC` doesn't jump when NTP adjusts the clock. Measuring elapsed time with `CLOCK_REALTIME` produces negative durations occasionally, which is a genuinely confusing bug. The reentrant half was run in worked example 4's companion programme below: its output is a shape, not a claim — a $19$-character `YYYY-MM-DD HH:MM:SS` buffer (recorded run: year bytes `2026`), and a monotonic read succeeding, with no seconds value promised because wall time is the one output here that refuses to repeat.

## Other headers
<!-- bite: 77234e25-7e97-42c7-b23c-a4975a94a7a6 -->

```c
<stdbool.h>   bool, true, false                    (C99)
<stdint.h>    int32_t, uint64_t, ...               → types lesson
<inttypes.h>  PRId64 and friends, for printing them
<stddef.h>    size_t, ptrdiff_t, NULL, offsetof
<limits.h>    INT_MAX, CHAR_BIT, ...
<float.h>     DBL_EPSILON, ...
<assert.h>    assert(cond) — compiled out by -DNDEBUG
<ctype.h>     isalpha, isdigit, toupper — CAST THE ARGUMENT to unsigned char
<signal.h>    signal handling
<stdarg.h>    variadic functions
<threads.h>   C11 threads — poorly supported; everyone uses pthreads
```

```c
assert(ptr != NULL);           // a DEVELOPMENT check — disappears in release builds
```

**Assertions are for bugs, not for validation.** They vanish under `-DNDEBUG`, so anything that must hold in production needs a real check. Never put a side effect inside one. Run as a pair on the recording machine: a programme asserting `x > 10` for `x = 5` aborted with `Assertion 'x > 10' failed`, exit $134$, while the same source built with `-DNDEBUG` printed `reached x=5` and exited $0$ — the check was compiled out entirely. Deliberate abort, labelled: run that pair under `timeout`.

## Other headers: ctype and the cast
<!-- bite: 08d93098-5722-4c87-94e7-6bce7bb618f5 -->

The `<ctype.h>` cast was run too (worked example 4's companion): bytes $65$, $97$, $53$, $200$ through `isalpha`/`isdigit`/`toupper` as `unsigned char` printed alpha $1/1/0/0$, digit $0/0/1/0$, upper $65/65/53/200$ — the byte $200$ correctly not a letter, where a signed plain `char` would have passed a negative value the contract forbids.

## Other headers: variadic functions
<!-- bite: 23207636-3b72-4204-adfb-8b761436040a -->

```c
#include <stdarg.h>

int sum(int count, ...) {
    va_list args;
    va_start(args, count);
    int total = 0;
    for (int i = 0; i < count; i++) total += va_arg(args, int);
    va_end(args);
    return total;
}
```

**Completely type-unsafe** — `va_arg` trusts the type you name, and there's no way to know how many arguments were passed. That's why `printf` needs a format string and why a wrong specifier is UB. Use them for logging wrappers and little else. The run: `sum(4, 1, 2, 3, 4)` printed $10$ and `sum(0)` printed $0$ — the count parameter is the only thing standing between the loop and reading arguments that were never passed.

## POSIX, which is where the real work is
<!-- bite: ce06b181-4c3e-4e7e-999f-8c7c30a3df14 -->

The C standard has no files-as-descriptors, no networking, no processes, no threads. On Unix that's POSIX:

```c
<unistd.h>     read write close fork exec pipe dup2 sleep getpid
<fcntl.h>      open, O_RDONLY, O_CREAT
<sys/socket.h> socket bind listen accept connect send recv
<sys/stat.h>   stat, mkdir, permissions
<pthread.h>    pthread_create, mutexes, condition variables
<dirent.h>     opendir, readdir
<sys/mman.h>   mmap
```

This is what [[os/fundamentals|OS Fundamentals]] and [[networking/09-sockets-and-the-network-api|the sockets note]] cover, and it's what you'll actually use to build anything real. `strtok_r`, `localtime_r`, `clock_gettime` and `arc4random_buf` from this lesson are already POSIX/glibc citizens wearing standard-library clothes — each needed its feature macro or flag on the recording machine, which is the tell. Concurrency proper (pthreads, atomics, signals) remains a named gap with no lesson here. Portability to Windows means a compatibility layer or a library.

## Step 1: the receipt line, formatted safely
<!-- bite: 8a080cfa-31ca-4887-a3f5-a07afe08198e -->

In `menu/main.c` the bills are sorted by the library instead of printed in declaration order, and the receipt is built in a known buffer:

```c
    qsort(bills, 3, sizeof bills[0], cmp_ints);
    char receipt[64];
    int n = snprintf(receipt, sizeof receipt,
                     "sorted bills: %" PRId32 " %" PRId32 " %" PRId32,
                     bills[0], bills[1], bills[2]);
```

**Done when** you can predict `n` — the wanted length — before the complete programme prints it, and say which check would catch a too-small `receipt`.

## Step 2: the dish list, tokenised reentrantly
<!-- bite: d2813ac8-9f86-40ed-b098-42c86a63c1e7 -->

```c
#define _POSIX_C_SOURCE 200809L
    char dishes[] = "jollof,rice,beans";
    char *save = NULL;
    char *tok = strtok_r(dishes, ",", &save);
    while (tok) {
        printf(" %s", tok);
        tok = strtok_r(NULL, ",", &save);
    }
```

The macro must precede every `#include`. **Done when** you can say where the scan state lives in this version — in `save`, on your stack — against the nested-scan corruption above.

## The menu programme now uses the library
<!-- bite: 9415b6bc-2a9e-43ee-82b6-db79c6d42235 -->

```c
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>
#include "prices.h"

static int cmp_ints(const void *a, const void *b) {
    int32_t x = *(const int32_t *)a;
    int32_t y = *(const int32_t *)b;
    return (x > y) - (x < y);
}

int main(void) {
    int32_t bills[3] = {jollof_price_cents(), rice_price_cents(), beans_price_cents()};
    qsort(bills, 3, sizeof bills[0], cmp_ints);
    char receipt[64];
    int n = snprintf(receipt, sizeof receipt,
                     "sorted bills: %" PRId32 " %" PRId32 " %" PRId32,
                     bills[0], bills[1], bills[2]);
    printf("%s\n", receipt);
    printf("snprintf wanted %d capacity %zu\n", n, sizeof receipt);

    char dishes[] = "jollof,rice,beans";
    char *save = NULL;
    char *tok = strtok_r(dishes, ",", &save);
    printf("dishes:");
    while (tok) {
        printf(" %s", tok);
        tok = strtok_r(NULL, ",", &save);
    }
    putchar('\n');
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra main.c prices.o -o menu && ./menu
```

```text
sorted bills: 1800 2500 3000
snprintf wanted 28 capacity 64
dishes: jollof rice beans
```

**Done when** the sort is ascending through the safe comparator, `n` is $28$ of $64$, and the three dishes printed from a tokeniser whose state you own.

## Worked example 1: files, written and read back
<!-- bite: 1ec73fda-aea5-488e-972b-675312c868b2 -->

Save as `file_check.c`:

```c
#include <stdio.h>
#include <string.h>

int main(void) {
    FILE *f = fopen("orders.txt", "w");
    if (!f) { perror("fopen"); return 1; }
    fprintf(f, "jollof 3000\nrice 2500\n");
    if (fclose(f) != 0) { perror("fclose"); return 1; }

    f = fopen("orders.txt", "r");
    if (!f) { perror("fopen r"); return 1; }
    char line[64];
    while (fgets(line, sizeof line, f)) {
        line[strcspn(line, "\n")] = '\0';
        printf("read: %s\n", line);
    }
    fclose(f);

    FILE *missing = fopen("no-such-file-xyz.txt", "r");
    printf("missing is null? %d\n", missing == NULL);
    if (!missing) perror("fopen missing");
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra file_check.c -o file_check && ./file_check
```

## Worked example 1: the trace
<!-- bite: 047877f7-9b89-4b72-92fd-027624baad82 -->

```text
read: jollof 3000
read: rice 2500
missing is null? 1
fopen missing: No such file or directory
```

The write path checks `fclose` — where a buffered flush failure would surface. The read loop strips each `fgets` newline with `strcspn`, the fragment from [[languages/04-c/07-arrays-strings-and-decay|lesson 07]] now earning its keep. The missing file returns `NULL`, and only then is `errno` read: `perror` printed the message with the `fopen missing:` prefix. (`orders.txt` is left in the working folder as the run's artefact; delete it freely.)

## Worked example 2: sort, search and parse
<!-- bite: 65257f14-d089-4cb1-b121-10c87c404806 -->

Save as `stdlib_check.c`:

```c
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>

static int cmp_ints(const void *a, const void *b) {
    int x = *(const int *)a;
    int y = *(const int *)b;
    return (x > y) - (x < y);
}
static int parse_long(const char *s, long *out) {
    errno = 0;
    char *end = NULL;
    long v = strtol(s, &end, 10);
    if (end == s) return -1;
    if (*end != '\0') return -2;
    if (errno == ERANGE) return -3;
    *out = v;
    return 0;
}

int main(void) {
    int bills[4] = {3000, 1800, 2500, 3000};
    qsort(bills, 4, sizeof bills[0], cmp_ints);
    printf("sorted: %d %d %d %d\n", bills[0], bills[1], bills[2], bills[3]);
    int key = 2500;
    int *hit = bsearch(&key, bills, 4, sizeof bills[0], cmp_ints);
    printf("bsearch 2500 found? %d value %d\n", hit != NULL, hit ? *hit : -1);
    long v = 0;
    int rc = parse_long("3000", &v);
    printf("parse 3000 rc %d v %ld\n", rc, v);
    printf("parse banana rc %d\n", parse_long("banana", &v));
    printf("parse 12x rc %d\n", parse_long("12x", &v));
    printf("atoi banana %d atoi 0 %d\n", atoi("banana"), atoi("0"));
    printf("HOME set? %d\n", getenv("HOME") != NULL);
    srand(42);
    printf("rand seed42 first3: %d %d %d RAND_MAX %d\n",
           rand(), rand(), rand(), RAND_MAX);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra stdlib_check.c -o stdlib_check && ./stdlib_check
```

## Worked example 2: the trace
<!-- bite: 4d0e7cc1-9a6b-446a-8d6a-b60340b3c374 -->

```text
sorted: 1800 2500 3000 3000
bsearch 2500 found? 1 value 2500
parse 3000 rc 0 v 3000
parse banana rc -1
parse 12x rc -2
atoi banana 0 atoi 0
HOME set? 1
rand seed42 first3: 1483128881 708592740 71876166 RAND_MAX 2147483647
```

`qsort` whole: the comparator's sign ordered $\{3000, 1800, 2500, 3000\}$ to `1800 2500 3000 3000`, and `bsearch` found $2500$ in the sorted array — searching unsorted data through `bsearch` would be a logic bug no library can catch. `strtol`: clean parse $0$ with value $3000$; `"banana"` $-1$ (no digits, `end == s`); `"12x"` $-2$ (trailing garbage). `atoi` answered $0$ to both its inputs, indistinguishable — the contrast is one line. The seeded `rand` triple is this libc's sequence for seed $42$, recorded as such. One sequencing note the run itself taught while being written: `printf(..., parse_long("3000", &v), v)` printed `v` as $0$ in an early draft, because argument evaluation order is unspecified and `v` was read before the call wrote it. The programme above separates the call into its own statement — say so in review whenever a `printf` argument both changes and reads the same variable.

## Worked example 3: string and memory tools
<!-- bite: 4d8c8ead-abf8-4f20-b649-2ad2f8a1aa8c -->

Save as `string_tools_check.c`:

```c
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <string.h>

int main(void) {
    char line[] = "jollof,rice,beans";
    printf("tokens:");
    char *save = NULL;
    char *tok = strtok_r(line, ",", &save);
    while (tok) {
        printf(" [%s]", tok);
        tok = strtok_r(NULL, ",", &save);
    }
    printf("\n");

    char orig[] = "jollof";
    char copy[32];
    memcpy(copy, orig, strlen(orig) + 1);
    printf("memcpy copy: %s\n", copy);

    char ov[] = "abcdef";
    memmove(ov + 2, ov, 4);
    printf("memmove overlap: %s\n", ov);

    unsigned char mz[4];
    memset(mz, 0, sizeof mz);
    printf("memset zero bytes sum %d\n", mz[0] + mz[1] + mz[2] + mz[3]);

    printf("strchr l offset %td strstr lo %s strcmp eq %d\n",
           strchr("jollof", 'l') - "jollof",
           strstr("jollof", "lo"), strcmp("rice", "rice"));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra string_tools_check.c -o string_tools_check && ./string_tools_check
```

## Worked example 3: the trace
<!-- bite: 16e7eb8a-5dc5-438f-83f6-dae3c34a4b79 -->

```text
tokens: [jollof] [rice] [beans]
memcpy copy: jollof
memmove overlap: ababcd
memset zero bytes sum 0
strchr l offset 2 strstr lo lof strcmp eq 0
```

`strtok_r` cut the list into its three dishes with the state in `save`. `memcpy` copied the terminator by counting it (`strlen + 1`). `memmove` handled the overlapping shift `abcdef` → `ababcd` that `memcpy` forbids. `memset` zeroed and the byte sum confirms $0$. And the searches: first `l` at offset $2$, `"lo"` found at `lof`, equality $0$ — the sign-or-zero convention `strcmp` returns, where $0$ means equal and the magnitude is not a length.

## Worked example 4: maths, ctype, time and variadics
<!-- bite: f77cb881-9b1e-4956-aa7b-2611abf4a2d5 -->

Save as `math_check.c`, built with `-lm` for portability:

```c
#include <stdio.h>
#include <math.h>

int main(void) {
    double a = sqrt(2.0);
    double p = pow(2.0, 10.0);
    double fl = floor(2.7);
    double ce = ceil(2.2);
    double rd = round(2.5);
    double ab = fabs(-3.5);
    printf("sqrt 2 %.6f pow %.1f floor %.1f ceil %.1f round %.1f fabs %.1f\n",
           a, p, fl, ce, rd, ab);
    printf("isnan %d isinf %d fmin %.1f fmax %.1f\n",
           isnan(NAN) != 0, isinf(INFINITY) != 0,
           fmin(2.0, 3.0), fmax(2.0, 3.0));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra math_check.c -o math_check -lm && ./math_check
```

## Worked example 4: the rest of the tour, run
<!-- bite: 38e4b504-4b22-4f10-85f1-617764a237b2 -->

```text
sqrt 2 1.414214 pow 1024.0 floor 2.0 ceil 3.0 round 3.0 fabs 3.5
isnan 1 isinf 1 fmin 2.0 fmax 3.0
```

`isnan` and `isinf` return integers (here $1$ after the `!= 0` normalisation — the raw returns are implementation values, $2$ and $3$ in an unnormalised draft run, another reason to normalise before printing). The companion checks from the section text, each run in its own scratch programme: the `ctype` byte table ($65/97/53/200$ → alpha $1/1/0/0$), the variadic `sum` ($10$ and $0$), the assert pair ($134$ without `-DNDEBUG`, clean reach with it), and the time shape ($19$-character formatted buffer, year bytes recorded, monotonic read ok). Each is a five-to-ten-line programme in the pattern above; the tour's claim is the set of contracts, and every one of them was executed at least once on the recording machine.

## The C in this lesson
<!-- bite: ab8731ee-e2d9-41d8-9929-f4a0df820696 -->

1. **Formatting and files**: `snprintf` with its return checked, `fgets` with the newline stripped, `fopen`/`fclose` checked on both ends, `perror` only after a failure indication.
2. **Sorting and searching**: `qsort`/`bsearch` through a `(x > y) - (x < y)` comparator — whole here, sorted order $1800\ 2500\ 3000\ 3000$, search hits only on sorted data.
3. **Parsing**: `strtol` distinguishing clean, digit-less, trailing-garbage and out-of-range ($0, -1, -2, -3$ in the wrapper) where `atoi` says $0$ to everything.
4. **Text and bytes**: `strtok_r` with caller-held state (nested `strtok` corrupted to `b;c`, demonstrated), `memcpy`/`memmove`/`memset` with the overlap rule respected.
5. **Numbers and time**: `math.h` values as printed ($1.414214$, $1024.0$), `isnan` normalised before printing, `-lm` kept for portability though this glibc linked without it; `localtime_r` and `CLOCK_MONOTONIC` over their static-buffer and wall-clock cousins.
6. **Randomness honesty**: `srand(42)` reproduces this libc's $1483128881, 708592740, 71876166$ — a teaching sequence, never keys; CSPRNGs are platform/POSIX ground, feature-macro-gated here.

## Rules
<!-- bite: 074576de-ae82-48bd-a915-f057b18db1c2 -->

1. **`snprintf` over `sprintf`. Never `gets`.**
2. **Never pass user input as the format string.**
3. **`strtol` over `atoi`.**
4. **Check `errno` only after a failure indication, and reset it first.**
5. **`-lm` for math** in portable builds — this machine's glibc did not need it, older and other libcs do.
6. **`localtime_r`, `CLOCK_MONOTONIC`.**
7. **Cast to `unsigned char` for `<ctype.h>`.**
8. **`assert` for bugs, real checks for input.** Assertions vanish under `-DNDEBUG`; validation must not.

## Common pitfalls and traps
<!-- bite: 5ffc357a-0884-42dc-ac33-a1517b8104e2 -->

1. **Passing the input as the format.** `printf(user)` reads registers and, with `%n`, writes memory. The run printed register hex for `"%x %x"`; the shape varies, the vulnerability does not.
2. **Trusting `atoi` or unchecked `scanf`.** $0$ means "zero" and "banana" in the same voice; `scanf` returns matched items and must be read too.
## Common pitfalls and traps: continued
<!-- bite: bc409bff-58aa-43af-9a0e-e9f583efb094 -->

3. **Nested `strtok`.** One shared static state: the outer scan resumed inside the inner string and printed `b;c`. `strtok_r` with a `saveptr` per scan is the fix, macro line included.
4. **Reading `errno` after success, or forgetting to reset it.** A stale value from an earlier call reads as this call's failure. Reset to $0$, call, check the failure return, then read.
5. **Using `rand` for anything secret, or expecting its sequence to match another libc.** Seeded runs reproduce *this* implementation's numbers ($1483128881$ first from $42$ here). Keys need a CSPRNG.
6. **Putting validation inside `assert`.** It disappears in release builds — the pair of runs ($134$ vs clean reach) is the whole warning.

## Check your understanding
<!-- bite: 7b558975-bffe-4344-a870-da7b38a45383 -->

Try each one before you open the answer.

1. <!-- q: mcq id="735ec6c3" -->
   `printf(user_input);` where `user_input` is `"%x"` — what happens?

   - [ ] The string prints literally
   - [x] The input is parsed as a format: a register value prints as hex — undefined behaviour with a security history
   - [ ] gcc rejects it at compile time always

   <details><summary>Answer</summary>

   The format interpretation happens at run time, so run-time input controls conversions. The recorded run printed register hex for `"%x %x"` (values vary); the correct form is `printf("%s", user_input)`.

   </details>

2. <!-- q: exact id="b7d68b4d" answer="-2" -->
   `parse_long("12x", &v)` from worked example 2's wrapper returns which code for trailing garbage?

   <details><summary>Answer</summary>

   $-2$: `strtol` stopped at `x`, `*end != '\0'`, so the wrapper reports trailing garbage — distinct from $-1$ for no digits, which `atoi` cannot express at all.

   </details>

3. <!-- q: gap id="672fd7ca" answers="strtok_r" -->
   A nested tokenise corrupts with plain `strtok` because its state is one hidden static; the reentrant form that takes a `char **` state is ___.

   <details><summary>Answer</summary>

   `strtok_r`. The run printed the corruption directly: resuming the outer scan returned `b;c` from the inner string.

   </details>

4. <!-- q: open id="287b4e79" -->
   Why is `srand(42); rand()` a fine teaching choice and a catastrophic key generator, in two sentences?

   <details><summary>Answer</summary>

   Model answer: seeded determinism is exactly what a reproducible example wants — the same three numbers every run on this libc. For keys, that same reproducibility means anyone who guesses the seed (and $42$ is guessed first) regenerates the "secret" sequence; keys need a CSPRNG, not a seeded deterministic generator.

   </details>

5. <!-- q: mcq id="8c66a4c6" -->
   `strtol` returns $0$ and sets `errno` to `ERANGE` for an out-of-range input. What is the correct reading order?

   - [ ] Check `errno` first, before calling
   - [x] Reset `errno` to $0$, call, then check `ERANGE` after a plausible $0$
   - [ ] Treat every $0$ result as `ERANGE`

   <details><summary>Answer</summary>

   Reset, call, then inspect: a return of $0$ is ambiguous with a genuine `"0"` parse, and only `errno == ERANGE` afterwards separates them — the wrapper's third branch.

   </details>

6. <!-- q: exact id="a2afd7e7" answer="3" -->
   `strtok_r` over `"jollof,rice,beans"` — type how many tokens the loop in worked example 3 printed.

   <details><summary>Answer</summary>

   $3$: `jollof`, `rice`, `beans` — delimited at the two commas, terminator bytes overwritten where the cuts were made.

   </details>

## Check your understanding: worked problems
<!-- bite: 3d5b8328-4d4e-4289-a6f9-b819a4428592 -->

1. <!-- q: exact id="478c9ef5" answer="1800" -->
   `qsort` with the `(x > y) - (x < y)` comparator orders $\{3000, 1800, 2500\}$. Type the first element afterwards.

   <details><summary>Answer</summary>

   $1800$: the comparator's negative answer for the larger-first pair swaps them until the array reads $1800, 2500, 3000$ — the menu programme's printed order.

   </details>

2. <!-- q: exact id="fccba632" answer="11" -->
   `snprintf(tiny, 5, "%s", "hello world")` — type the return value (the length it wanted to write, excluding the terminator), as in worked example 2's detection pattern.

   <details><summary>Answer</summary>

   $11$: "hello world" is $11$ characters; since $11 \geq 5$, truncation is reported by the return value even though `tiny` holds a clean `hell`.

   </details>

3. <!-- q: exact id="833e3796" answer="1024" -->
   `pow(2.0, 10.0)` from worked example 4. Type the value, as an integer.

   <details><summary>Answer</summary>

   $1024$: $2^{10} = 1024$, printed there as $1024.0$ through `%.1f`.

   </details>

4. <!-- q: open id="dd43753a" -->
   `bsearch` is handed an unsorted array and misses a key that is present. Whose bug is it, and why can't the library detect it?

   <details><summary>Answer</summary>

   Model answer: the caller's. `bsearch` is entitled to assume sorted order — it only ever sees elements through the comparator, one probe at a time, and a present key off the probe path is indistinguishable from an absent one. Sorting first is part of the contract, not a courtesy.

   </details>

## Practice — independent task
<!-- bite: 1d1ced5c-3547-4b06-ba18-b0bcdf91796e -->

In `menu/` and a scratch folder:

1. Parse a quantity with the `strtol` wrapper (all four return codes exercised: clean, no digits, trailing garbage, and a value too large for `long`), and print which code each input took. Predict the codes first.
2. Tokenise `"jollof,rice,beans"` and, separately, `"a;b;c"` in one programme first with nested `strtok` (reproduce the corruption), then with two `strtok_r` save-pointers clean.
## Practice — independent task: continued
<!-- bite: dbafd717-8ffa-4d79-8cd3-116152766945 -->

3. Write the orders file with `fprintf`, close it checking the return, re-read with `fgets` stripping newlines, and total the cents you read back.
4. Build the assert pair from the section text (`x > 10` for `x = 5`) with and without `-DNDEBUG`, each under `timeout`, and record both exits.

**Done when** all four parse codes matched your predictions, the nested `strtok` corruption reproduced and the `strtok_r` version printed both scans clean, the file round-trip totalled $5500$ cents for the two written lines, and the assert pair exited $134$ then $0$.

## Your project so far
<!-- bite: cb2a53c7-74a4-4c12-876c-7038b4eeec89 -->

```text
menu/
├── main.c                  ← lesson 10: bills qsort-ed, receipt snprintf-ed, dishes strtok_r-ed
├── prices.h                ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
└── prices.c                ← lesson 05: definitions at exact widths; static helper total_of in int64_t
```

The standalone checks (`file_check.c`, `stdlib_check.c`, `string_tools_check.c`, `math_check.c`, `strtok_nested.c`, and the format-mismatch and assert-pair scratch programmes) are scratch experiments, not part of the kept programme. `orders.txt` from worked example 1 is a run artefact in the scratch folder.

## Tradeoffs, limits and extensions
<!-- bite: 4d348380-8ac6-4d6d-935c-a2027d45f6f3 -->

The library buys the everyday — formatting, files, sorting, parsing, tokenising, maths, time — at contracts that push every size and type decision back to the caller: buffers sized by hand, format types matched by hand, errors reported through a global. POSIX supplies the rest (descriptors, sockets, threads, processes) under feature macros that strict `-std=c17` hides until asked. Concurrency, signals and networking remain named gaps with no lesson; `strtok_r` and `localtime_r` here are their reentrant edges, not coverage. Randomness splits honestly: seeded `rand` for reproducible teaching runs, a CSPRNG for secrets, and no implementation promising another's sequence.

## Before moving on
<!-- bite: 50e9874d-4277-48b1-be2b-726c5e16ae9a -->

The programme can now print, parse, sort, tokenise and file its orders through the library, using exactly the functions the runs above exercised. The final piece of the model is the one underneath all of them: what the language itself promises when a programme steps outside its contracts — and why the compiler is licensed to make things far stranger than a crash.

**Next:** [[languages/04-c/11-undefined-behaviour|11 — Undefined Behaviour]]. The catalogue, the optimiser's licence, and the corrected signed/`sizeof` and sequence-point shapes, demonstrated on menu code.

## Related
<!-- bite: 5968d10a-90ad-4298-9cb7-9e59b9f2b0d1 -->
- [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]] — the string functions in detail
- [[languages/04-c/08-memory-management|Memory Management]] — `malloc` and friends
- [[os/fundamentals|OS Fundamentals]] — where POSIX takes over
- [[networking/09-sockets-and-the-network-api|Sockets]] — the networking C doesn't have
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: a130cdfa-3d3c-4a91-85a3-a8c8460da7c0 -->

- **Run-verified:** every complete programme here was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only (plus `-lm` in the printed maths command) — the menu programme (sorted `1800 2500 3000`, `snprintf` wanted $28$ of $64$, dishes tokenised), `file_check.c` (two lines written, checked-closed, read back; missing file `NULL` then `perror`'s `No such file or directory`), `stdlib_check.c` (sort `1800 2500 3000 3000`, `bsearch` hit $2500$, `strtol` codes $0/-1/-2$ with value $3000$, `atoi` $0$ twice, `srand(42)` triple $1483128881, 708592740, 71876166$ recorded as this libc's), `string_tools_check.c` (three tokens, `memmove` overlap `ababcd`, searches offset $2$ / `lof` / $0$), `strtok_nested.c` (outer scan corrupted to `b;c`), `math_check.c` (`sqrt` $1.414214$, `pow` $1024.0$, normalisations $1$/$1$), plus scratch runs of the ctype byte table, variadic sum, the assert pair ($134$ aborted vs $0$ under `-DNDEBUG`), the time shape ($19$ characters, year bytes printed), and `arc4random`/`arc4random_buf` under `-D_DEFAULT_SOURCE` with no value claimed. Intentional failures quoted from real diagnostics, trimmed and labelled: both `-Wformat` mismatches (the `%d`/`double` run printed garbage $773488456$ recorded, the `%s`/`42` run segfaulted at exit $139$ under `timeout`), and the format-string run printing register hex for `"%x %x"` (values vary per run, none claimed). **Corrections to the source material, verified by running it:** the maths programme linked *without* `-lm` on this glibc $2.43$ machine as well as with it, so `-lm` is taught as portable advice, not a recording-machine necessity; `strtok_r` and `arc4random` needed their feature macros under strict `-std=c17` to be declared; an early draft's `printf` reading `v` beside the call that writes it printed $0$ from unspecified argument order and was restructured. Sanitizer and Valgrind output is not quoted: sanitizer builds fail to link here and Valgrind is absent.
- **Level:** Intermediate. **Covers:** What C actually ships, which is far less than you're used to, and the parts of it that are traps. `[reference]` material, run-verified as above; no production C project stands behind these notes yet.
