---
id: 555b9012-b25d-46da-93f5-44eecd0ed4ab
kind: interview-bank
---

# C Interview Questions: The Language and Pointers

C interviews test whether you know what the compiler and linker actually saw, because most C failures are stage failures wearing disguises. Each question links back to the converted lesson that teaches it, and the code printed here was compiled and run under gcc 16.2.1 with `-std=c17 -Wall -Wextra` on the recording machine; deliberate failures quote the real diagnostic trimmed, and crashes ran under `timeout` with the exit stated. No sanitizer or Valgrind output appears anywhere: on this machine sanitizer builds fail to link (missing runtime libraries) and Valgrind is absent, so nothing here invents a report from either.

## Compilation and linking

### Walk me through what happens to a C file before it runs
<!-- q: interview id="a59ee87e" level="intermediate" hot="2" -->

Walk me through what happens to `main.c` from the moment you compile it until it runs. Where can each stage stop, and how do you know which one did?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Four stages: preprocess (`gcc -E`, headers pasted in and macros replaced, producing the `.i` text), compile (`gcc -S` or translation to assembly), assemble (`gcc -c`, machine code in a `.o` with symbols still unresolved), and link (symbols resolved across objects into the executable).
- You can stop and inspect after each of the first three stages, which is exactly how you prove what a stage did instead of reciting it: the preprocessed file ends in your untouched `main`, and the assembly shows the calls.
- A compile error stops with diagnostics and no object file; a link error stops with undefined references and no binary; those are different failures with different fixes.
- The object file carries a symbol table marking each name defined (`T`) or undefined and awaiting the link (`U`), which is the evidence the linker works from.

```bash
gcc -std=c17 -E pipe_main.c -o pipe_main.i && tail -4 pipe_main.i
gcc -std=c17 -S pipe_main.c -o pipe_main.s && grep -m2 "call" pipe_main.s
gcc -std=c17 -c pipe_main.c -o pipe_main.o && gcc -std=c17 -c pipe_greet.c -o pipe_greet.o
nm pipe_main.o    # U greet, T main, U printf — trimmed
nm pipe_greet.o   # T greet
gcc pipe_main.o pipe_greet.o -o pipe_menu && ./pipe_menu   # greet=42
```

**Follow-up:** The compile succeeds but the link fails with an undefined reference. Which stage's information is missing, and what do you check first?

**Detail worth adding:** `nm` on the object that failed to satisfy the link. Here `pipe_main.o` lists `U greet` while `pipe_greet.o` lists `T greet`: the linker had a declaration by way of the header but no definition among the objects it was given. The fix is to put the defining object on the link line, not to edit the caller ([[languages/04-c/02-the-compilation-model|The Compilation Model]]).

**Revise:** [[languages/04-c/02-the-compilation-model|The Compilation Model]].

</details>

### A header change, a missing semicolon, and an undefined reference walk into a build
<!-- q: interview id="d726f257" level="beginner" hot="2" -->

This build prints two different errors on two different days. Day one: `error: expected ';' before '}' token` in a function body. Day two: `undefined reference to 'greet'` at link time, from code that compiled clean yesterday. Explain both, and why the fixes live in different places.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Day one is a compile-stage failure: the compiler parsed one translation unit, reached the closing brace where a semicolon belonged, and stopped with no object file produced.
- Read the first diagnostic, not the cascade: line and column name the missing semicolon, and everything after it is consequence, not additional bugs.
- Day two is a link-stage failure: every translation unit compiled because headers only declare the functions, and the linker cannot find a definition of `greet` among the objects supplied.
- The compile fix is one character in text; the link fix is one object on a command line. Editing the calling code fixes neither the parsing nor the symbol table.
- A header is declarations included by many files; a definition lives in exactly one `.c` file, and include guards stop the same header being pasted twice into one translation unit.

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

```bash
gcc pipe_main.o -o pipe_broken
```

```text
/usr/bin/ld.bfd: pipe_main.o: in function `main':
pipe_main.c:(.text+0x5): undefined reference to `greet'
collect2: error: ld returned 1 exit status
```

**Follow-up:** Why does including the header in both files not cause a multiple-definition error for an ordinary function declaration?

**Detail worth adding:** A declaration promises a function exists; only a definition creates a symbol the linker must place exactly once. Including declarations in many translation units is the normal, intended use of a header — the error comes from repeating a definition, which is why shared globals belong in a header as `extern` declarations with one definition in a single `.c` file ([[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]]).

**Revise:** [[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]].

</details>

### Is `int` always four bytes?
<!-- q: interview id="26cd3ed1" level="beginner" hot="1" -->

Our API sends `int` values and the other side reads four bytes each. Is `int` always four bytes in C? What do you send instead, and how do you check your own machine?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- No: the standard promises minimums, not sizes — `char` at least $1$ byte, `short` and `int` at least $2$, `long` at least $4$, `long long` at least $8$.
- On the recording machine (gcc 16.2.1, linux/amd64) the measured answers are `int` $4$, `long` $8$, `long long` $8$, `size_t` $8$, `bool` $1$ — measured values, not a language promise, and `long` is $32$-bit on Windows.
- Across a file, network or shared-library boundary, say the exact width with `<stdint.h>`: `int32_t`, `uint64_t` and friends are the contract, whatever the platform.
- Inside ordinary code a plain `int` counter is fine; the exact-width types earn their verbosity at boundaries, where a wrong size silently misreads every following field.
- `sizeof` is how you measure the machine in front of you, and its result is a `size_t`, formatted `%zu`.

```c
printf("char=%zu short=%zu int=%zu long=%zu long long=%zu\n",
       sizeof(char), sizeof(short), sizeof(int), sizeof(long), sizeof(long long));
printf("bool=%zu float=%zu double=%zu long double=%zu\n",
       sizeof(bool), sizeof(float), sizeof(double), sizeof(long double));
printf("size_t=%zu void*=%zu int32_t=%zu uint64_t=%zu\n",
       sizeof(size_t), sizeof(void *), sizeof(int32_t), sizeof(uint64_t));
```

```text
char=1 short=2 int=4 long=8 long long=8
bool=1 float=4 double=8 long double=16
size_t=8 void*=8 int32_t=4 uint64_t=8
```

**Follow-up:** Our struct is written to disk with `fwrite` and read back by another program. Does `sizeof` settle that?

**Detail worth adding:** No, because it contains padding between members whose placement is implementation-defined (measured in the layout round), so the file format must name each field's width and offset itself, usually by serialising field by field ([[languages/04-c/05-types-and-integers|Types and Integers]]).

**Revise:** [[languages/04-c/05-types-and-integers|Types and Integers]].

</details>

### What does integer promotion do to `200 + 100` in `uint8_t`?
<!-- q: interview id="90f3dae6" level="beginner" hot="1" -->

Both operands are `uint8_t` holding $200$ and $100$. What is the type and value of `a + b`, and what happens when you store it back in a `uint8_t`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Integer promotion lifts types below `int` rank to `int` (when `int` can hold every value) before the arithmetic, so `a + b` is computed in `int`.
- The promoted sum is $300$, not $44$ — the wrap belongs to the assignment back, not to the addition.
- Converting $300$ to `uint8_t` reduces it modulo $256$, giving $44$; unsigned conversion on assignment is defined behaviour, unlike signed overflow.
- The same promotion is why a `char` loop variable rarely behaves as its declared width suggests mid-expression.
- `-Wconversion` exists precisely to flag these silent narrowing moments; the cast in the fix makes the intended wrap explicit.

```c
#include <stdint.h>
#include <stdio.h>

int main(void) {
    uint8_t a = 200;
    uint8_t b = 100;
    int sum = a + b;
    uint8_t wrapped = (uint8_t)(a + b);
    printf("a+b promoted to int=%d\n", sum);
    printf("assigned back to uint8_t wraps to=%u\n", (unsigned)wrapped);
    return 0;
}
```

```text
a+b promoted to int=300
assigned back to uint8_t wraps to=44
```

**Follow-up:** A colleague writes `uint8_t total = price1 + price2 + price3;` for three menu items and tests with small prices. What breaks, and where?

**Detail worth adding:** Nothing breaks until the running total crosses $255$: every intermediate addition is promoted, and only the final assignment truncates. Small-price tests pass while the stored total quietly wraps — the failure is deferred to real data, which is why totals belong in `int` or a wider exact type and narrow only at a stated boundary ([[languages/04-c/05-types-and-integers|Types and Integers]]).

**Revise:** [[languages/04-c/05-types-and-integers|Types and Integers]].

</details>

## Signedness, decay and const

### The `len < sizeof(buffer)` guard that everyone quotes backwards
<!-- q: interview id="dfd84845" level="intermediate" hot="2" -->

A reviewer flags `if (len < sizeof(buf))` with `len` an `int` and says a negative length sails through. Who is right, and what is the actual catastrophic shape?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `sizeof` returns `size_t`, an unsigned type, so in the raw comparison `-1` converts to the largest unsigned value, `SIZE_MAX`, which is not less than $16$: the guard as written blocks the copy, for the wrong reason.
- The usual telling — negative length passes the raw guard — is backwards, and a run proves it: `len blocked by sizeof check`.
- The catastrophic shape is the warning-silencing cast: `(int)sizeof(buf)` makes the comparison signed, `-1 < 16` is true, and `(size_t)len` then hands `memcpy` a length of $18446744073709551615$ bytes.
- The defence is to test `len < 0` first, in signed territory, before any unsigned bound enters the expression; also read the two `-Wsign-compare` warnings the compile prints, which name exactly these lines.
- `-1 < 1u` is likewise false (`NOT less` below) for the same conversion reason; mixed signed/unsigned comparisons convert the signed operand up.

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

```text
NOT less
len blocked by sizeof check
signed check passes; as size_t len is 18446744073709551615 bytes - copy NOT done
```

**Follow-up:** The guard blocked the copy. So is the raw `len < sizeof(buf)` shape safe to keep?

**Detail worth adding:** No — it is correct by accident: it refuses the negative length only because the conversion overshoots every bound. Anyone who later casts to silence `-Wsign-compare`, or switches the bound to a signed variable, flips it permissive. The signed-range test first (`len < 0`, then an unsigned comparison) is correct by construction ([[languages/04-c/05-types-and-integers|Types and Integers]]).

**Revise:** [[languages/04-c/05-types-and-integers|Types and Integers]].

</details>

### When does an array stop being an array?
<!-- q: interview id="dcb8b84d" level="intermediate" hot="2" -->

`sizeof a` is $20$ for `int a[5]`, yet inside a function that takes `int a[5]` the same expression is $8$. What changed, and what are the exceptions where the array does not decay?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- In most expressions an array name decays to a pointer to its first element, so `a`, `&a[0]` and `p = a` all hand you the same address with the same arithmetic.
- A function parameter declared `int arr[5]` is adjusted to `int *arr` at the declaration: the length in brackets is documentation, and `sizeof arr` in the callee is the pointer size, $8$ on this machine.
- Hence the calling discipline: a function receiving an array must also receive its length, because the decay threw it away.
- Exceptions where decay does not happen: `sizeof`, `&` (address of the whole array, a pointer to `int[5]`), and initialisation of a character array from a string literal.
- A pointer to an array, `int (*p)[5]`, keeps the whole-array size: `sizeof *p` is $20$, and `(*p)[i]` indexes the array it points at.

```c
static void show_param(int arr[5]) {
    printf("param sizeof=%zu\n", sizeof arr);
}

int main(void) {
    int a[5] = {10, 20, 30, 40, 50};
    int (*whole)[5] = &a;
    show_param(a);
    printf("array sizeof=%zu whole-array sizeof=%zu\n", sizeof a, sizeof *whole);
    printf("a[2]=%d *(a+2)=%d whole[2]=%d\n", a[2], *(a + 2), (*whole)[2]);
    return 0;
}
```

```text
decay_check.c:4:41: warning: 'sizeof' on array function parameter 'arr' will return size of 'int *' [-Wsizeof-array-argument]
param sizeof=8
array sizeof=20 whole-array sizeof=20
a[2]=30 *(a+2)=30 whole[2]=30
```

**Follow-up:** `char s[] = "hello"` has `sizeof s` $6$ but `strlen(s)` $5$. Which exception is at work, and what would a parameter change?

**Detail worth adding:** Initialising a char array from a literal copies the literal including its terminator into real storage, an exception to decay. Inside a function taking `char s[]`, only the pointer survives, `sizeof` becomes $8$, and length must come from `strlen` or a passed count — the single most common source of "my size check stopped working after I factored the function out" bugs ([[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]]).

**Revise:** [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]].

</details>

### Read these three `const` placements for me
<!-- q: interview id="664424d7" level="intermediate" hot="2" -->

Three declarations: `const char *p`, `char *const p`, `const char *const p`. For each: can I reassign the pointer, and can I write through it? And what does the compiler say when I try the second on the first?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Read from the name outward: `const char *p` — the pointed-to `char` is const, so the pointer may be reassigned but never written through.
- `char *const p` — the pointer itself is const: it must be initialised once and never reassigned, but the characters it points at are ordinary mutable `char`.
- `const char *const p` — both locks are on: no reassignment, no writing through; the usual shape for a fixed read-only view.
- Writing through a `const char *` is a compile error, not a warning: `assignment of read-only location` (quoted below), exit $1$, no binary.
- Discarding the qualifier the other way — initialising `char *` from a string literal, which is `const char[]` — warns with `-Wdiscarded-qualifiers` and leaves you holding a pointer whose type lies about writability.

```c
char buf[] = "beans";
const char *view = buf;
char *const fixed = buf;
const char *const locked = buf;
fixed[0] = 'B';                 /* legal: *fixed is not const */
printf("%s %s %s\n", view, fixed, locked);
```

```text
Beans Beans Beans
```

```c
const char *view = "beans";
view[0] = 'B';
```

```text
const_write.c:5:13: error: assignment of read-only location '*view'
    5 |     view[0] = 'B';
      |             ^
```

**Follow-up:** A function takes `const char *`. A caller passes its mutable buffer. Who is protected from what?

**Detail worth adding:** The callee is protected from accidental writes through its parameter, and the caller accepts no constraint: passing `char *` where `const char *` is expected is always allowed, the qualifier being added, never removed. `const` in a parameter position is a promise the function makes about itself, which is why library signatures are full of it ([[languages/04-c/06-pointers|Pointers]]).

**Revise:** [[languages/04-c/06-pointers|Pointers]].

</details>

## Pointer arithmetic and lifetimes

### Pointer arithmetic: elements or bytes?
<!-- q: interview id="c6d217c7" level="beginner" hot="2" -->

`p` points at the first of five `int`s. What does `p + 1` point at, what is `(p + 4) - p`, and how far may I walk before I am in trouble?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Pointer arithmetic is in units of the pointed-to type: `p + 1` advances one whole `int` element, $4$ bytes on the recording machine, never one byte.
- `p[i]` is defined as `*(p + i)`, and pointer subtraction between elements of one array yields a `ptrdiff_t` count of elements — $(p + 4) - p$ is $4$, while the byte distance is $16$.
- The one-past-the-end pointer `p + 5` may be formed and compared (it is the canonical loop sentinel) but never dereferenced.
- Forming anything further out, or subtracting pointers from different arrays, is undefined behaviour even if you never dereference.
- The safe walk is bounded by a count carried beside the pointer, because decayed pointers arrive without their length.

```c
int bills[5] = {10, 20, 30, 40, 50};
int *p = bills;
printf("p+1 value=%d byte offset=%zu\n", *(p + 1), (size_t)((p + 1) - p) * sizeof *p);
printf("p[2]=%d *(p+2)=%d\n", p[2], *(p + 2));
printf("last-first elements=%td bytes=%zu\n",
       (p + 4) - p, (size_t)(((p + 4) - p) * (ptrdiff_t)sizeof *p));
printf("one past end formed: %d\n", (p + 5) > (p + 4));
```

```text
p+1 value=20 byte offset=4
p[2]=30 *(p+2)=30
last-first elements=4 bytes=16
one past end formed: 1
```

**Follow-up:** Why does `(p + 4) - p` come back as $4$ and not $16$ — and which answer does a `memcpy` length need?

**Detail worth adding:** Subtraction is defined in elements so that the two operations are inverses: add $n$ elements, subtract, get $n$ back. A byte count for `memcpy` therefore multiplies the element difference by `sizeof *p`, exactly as the second format above computes $16$ ([[languages/04-c/06-pointers|Pointers]]).

**Revise:** [[languages/04-c/06-pointers|Pointers]].

</details>

### Dangling, use-after-free and double-free: name the shapes
<!-- q: interview id="e09f7f91" level="intermediate" hot="2" -->

Give me the failure shapes around `free`, and how you would prove each one on a machine without a working sanitizer. What does "it printed garbage and exited $0$" prove?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Use-after-free: reading or writing a block after `free` — the bytes still sit there until the allocator reuses them, so the run may print plausible garbage and exit $0$; that proves nothing except that this run got lucky.
- Double-free: freeing the same block twice corrupts the allocator's own bookkeeping; the recorded run aborted with `free(): double free detected in tcache 2`, exit $134$ ($128 + 6$, signal $6$) under `timeout`.
- Dangling pointer: any copy of the address kept after the free — including after a successful `realloc` moves the block — dangles the same way.
- `gcc -fanalyzer` catches the double-free statically on this machine, quoting the path: allocated, first free recorded, second free blamed (trimmed below). Warnings, not errors: the compiler still exits $0$.
- The discipline that prevents the class: `free` through one owner, then set the pointer to `NULL` (`free(NULL)` is a defined no-op), and never hand out pointers into a block another function may grow.

```c
int *p = malloc(sizeof *p);
if (!p) return 1;
free(p);
free(p);
return 0;
```

```text
dfree_check.c:7:5: warning: pointer 'p' used after 'free' [-Wuse-after-free=]
dfree_check.c:7:5: warning: double-'free' of 'p' [CWE-415] [-Wanalyzer-double-free]
note: <event diagram trimmed: allocated line 4, first free line 6, second free line 7>
free(): double free detected in tcache 2        (the run, under timeout)
exit:134
```

**Follow-up:** We freed it and the test passed three runs in a row. Are we safe?

**Detail worth adding:** No. A use-after-free that prints the old bytes and exits $0$ was recorded on this build in the memory lesson and is the expected shape until the block is recycled — the undefined behaviour is committed at the read, not at the crash. `free` then `p = NULL` turns the second free into a safe no-op and the read into a null dereference that faults loudly (signal $11$, exit $139$) instead of silently ([[languages/04-c/08-memory-management|Memory Management]]).

**Revise:** [[languages/04-c/08-memory-management|Memory Management]].

</details>

### When does a struct beat parallel arrays of pointers?
<!-- q: interview id="f6172159" level="intermediate" hot="1" -->

I need dish, price-in-cents and spice level for each order. Parallel arrays, an array of pointers, or an array of structs — how do you choose, and what does each cost?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An array of one record type keeps each order's facts in one allocation, fetched, sorted and freed together: one `malloc` for the block in the run below, `sizeof` $16$ per record on this machine.
- Parallel arrays (three separate arrays indexed in step) keep like fields together, which helps a scan over one field alone, but every operation must move the same index in three places and index drift between them is one missed edit away.
- An array of pointers scatters records across separate allocations: more allocator calls, more failure points to check and free, and the records themselves land wherever the allocator puts them.
- Sorting prefers the struct array: swapping two records moves the whole fact-set at once, where parallel arrays need three coordinated swaps and pointer arrays need only pointer swaps but leave the records scattered.
- Padding is the struct tax: the measured $16$ bytes above against $8 + 4 + 1 = 13$ of payload is the alignment cost, repayable by field order when it matters.

```c
struct Order {
    char dish[8];
    int cents;
    char spice;
};

struct Order *orders = malloc(2 * sizeof *orders);
if (!orders) return 1;
strcpy(orders[0].dish, "jollof");
orders[0].cents = 3000;
orders[0].spice = 'h';
printf("%s %d %c\n", orders[0].dish, orders[0].cents, orders[0].spice);
printf("sizeof Order=%zu one allocation for 2 records\n", sizeof *orders);
free(orders);
```

```text
jollof 3000 h
beans 1800 m
sizeof Order=16 one allocation for 2 records
```

**Follow-up:** We need every price, in order, forty times a second, and nothing else. Does the struct still win?

**Detail worth adding:** That is the one case parallel arrays earn their keep: scanning a single contiguous `cents` array touches no dish bytes and no padding gaps. The honest answer names the access pattern first — whole-record operations favour the struct, single-field scans may favour column storage — and measures before optimising either ([[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]]).

**Revise:** [[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]].

</details>

### A string literal and a char array walk in with the same text
<!-- q: interview id="d9af0f6e" level="beginner" hot="1" -->

`char *a = "beans";` and `char b[] = "beans";` print identically and `strlen` agrees. What is different, and what happens when I write through each?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The array form copies the literal, terminator included, into real writable storage owned by the variable; the pointer form points at the literal itself, which lives in read-only storage.
- Writing the array copy succeeds: `b[0] = 'B'` above turns `Beans` in the run.
- Writing through the literal is undefined behaviour, and on the recording build it faults: the run below printed the mutable line (flushed), then dumped core, exit $139$ (signal $11$) under `timeout`.
- The type system knows: a literal is `const char[]`, so the pointer form that accepts it without complaint is `const char *`; assigning it to plain `char *` draws `-Wdiscarded-qualifiers`.
- Parameters should take `const char *` unless writing through them is the job, so the const in the signature states the contract.

```c
char copy[] = "beans";
copy[0] = 'B';
printf("array copy is mutable: %s\n", copy);
fflush(stdout);
char *lit = "beans";
lit[0] = 'B';
printf("unreachable if the write faults: %s\n", lit);
```

```text
array copy is mutable: Beans
(timeout: the monitored command dumped core, exit:139)
```

**Follow-up:** `strcpy` into the literal pointer "worked" in a colleague's demo on their machine. What did they actually demonstrate?

**Detail worth adding:** Only that their build placed the literal in writable memory or never touched the page it faulted on — the write is undefined behaviour in every case, and the same code segfaults on this build. A demo that runs is not evidence the operation is legal; the const type is the evidence ([[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]]).

**Revise:** [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]].

</details>

### `static` — three keywords wearing one coat
<!-- q: interview id="1bf56a71" level="intermediate" hot="1" -->

The word `static` appears before a local variable, before a function, and inside a struct discussion. Are these the same feature? Run the local one for me.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A local `static` keeps its storage for the programme's whole run: initialised once before `main`, it survives between calls, which the run below shows — $1$, then $2$, then $3$ across separate `printf` statements.
- A file-scope `static` (variable or function) has internal linkage: visible only inside its translation unit, `t` not `T` in the symbol table — [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s `grow` helper is exactly this.
- Neither changes a variable's type or a function's signature; both restrict visibility or lifetime, in different directions.
- The unspecified-evaluation trap sits next door: printing `next_id(), next_id(), next_id()` in one call may come out $3, 2, 1$, because argument evaluation order is unspecified — separate statements are the fix.
- `static` on a member of a struct does not exist; the word there belongs to storage-class discussion about the struct's own file placement.

```c
static int next_id(void) {
    static int counter;
    counter += 1;
    return counter;
}

int main(void) {
    printf("%d\n", next_id());
    printf("%d\n", next_id());
    printf("%d\n", next_id());
    return 0;
}
```

```text
1
2
3
```

**Follow-up:** Why is the file-scope `static` function preferable to a plain function for a helper like `grow`?

**Detail worth adding:** It cannot collide with another translation unit's `grow` at link time and cannot be called from outside its file, so the header stays an honest list of the module's promises. The symbol table proves it: [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s `nm` showed `grow` as local `t` in its own object and absent from every other object's undefined list ([[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]]).

**Revise:** [[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]].

</details>

## Related
- [[languages/04-c/index|C course map]]
- [[languages/04-c/interview/02-memory-layout-and-ub|Memory Layout and Undefined Behaviour]] — the next round
- [[languages/04-c/interview/03-stdlib-build-and-debugging|Stdlib, Build and Debugging]] — the tooling round

*Source: [reference] — code run under gcc 16.2.1 `-std=c17 -Wall -Wextra` on the recording machine; sanitizer and Valgrind output is quoted nowhere because neither runs here (see the debugging lesson for the linker evidence).*
