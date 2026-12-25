---
id: a0a83bcb-35b9-4069-b951-e62a32998e61
kind: interview-bank
---

# C Interview Questions: Memory Layout and Undefined Behaviour

The second round: what allocation promises, how a struct really lies in memory, and where the standard stops promising anything at all. Every programme below was compiled and run under gcc 16.2.1 with `-std=c17 -Wall -Wextra` on the recording machine; the one place behaviour is genuinely modelled rather than measured says so in the answer, carrying [[languages/04-c/11-undefined-behaviour|lesson 11]]'s labelling discipline. Deliberate crashes ran under `timeout` with exits stated, and no sanitizer output is quoted: sanitizer builds do not link on this machine.

## Allocation contracts

### What does `malloc` actually promise you?
<!-- q: interview id="681ae8b1" level="beginner" hot="2" -->

Walk me through the contract of `malloc`, `calloc` and `free` — including the failure cases an interviewer usually probes.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `malloc(n)` returns uninitialised storage of $n$ bytes, or `NULL` if it cannot; the bytes' old contents are whatever was there, so reading before writing is a bug with no warning.
- Every result is checked before use: `NULL` is the failure signal, and dereferencing it is the crash you earn by skipping the check.
- `calloc(count, each)` zero-initialises and — the part that matters — returns `NULL` if `count * each` would overflow, where hand-rolled `malloc(n * sizeof *p)` wraps first and allocates far too little.
- `free(NULL)` is a defined no-op, which makes free-then-null the safe discipline: the second free through a nulled pointer does nothing, and a stray read faults loudly instead of printing recycled bytes.
- Sizes in bytes, always: `malloc(n * sizeof *p)` asks for $n$ elements; `malloc(n)` with an element count in mind is the byte/element confusion that allocates a quarter of what you needed.

```c
int *big = calloc(SIZE_MAX / 2 + 1, sizeof *big);
printf("overflowing calloc returned NULL: %d\n", big == NULL);
int *p = malloc(4 * sizeof *p);
if (!p) { printf("malloc failed\n"); return 1; }
free(NULL);
printf("free(NULL) was a safe no-op\n");
for (int i = 0; i < 4; i++) p[i] = (i + 1) * 10;
printf("p[3]=%d\n", p[3]);
free(p);
p = NULL;
printf("after free p is NULL: %d\n", p == NULL);
```

```text
malloc_check.c:6: warning: allocation of insufficient size '0' for type 'int' [-Walloc-size]  (trimmed; gcc also objects to the oversized count)
overflowing calloc returned NULL: 1
free(NULL) was a safe no-op
p[3]=40
after free p is NULL: 1
```

**Follow-up:** `malloc` returned non-`NULL`. Is the storage guaranteed usable for the full $n$ bytes?

**Detail worth adding:** Yes — a non-null result is a block of at least the requested size, suitably aligned for any object type, until you free it. The failures live at the edges: requesting zero bytes (implementation-defined result, still freeable), believing uninitialised bytes are zero (they are not; that is `calloc`'s job), and writing one past the end, which corrupts allocator metadata the next allocation trips over ([[languages/04-c/08-memory-management|Memory Management]]).

**Revise:** [[languages/04-c/08-memory-management|Memory Management]].

</details>

### Grow a buffer with `realloc` without leaking or lying
<!-- q: interview id="d2e00cd6" level="intermediate" hot="2" -->

Show me the checked grow pattern. What is true of the old pointer after success, and after failure?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Grow through a temporary: `tmp = realloc(p, n)`; only on success assign `p = tmp`. On failure `realloc` returns `NULL` and frees nothing, so the original block is still yours and still valid.
- Assigning straight back — `p = realloc(p, n)` — leaks the still-valid original when it fails: the only pointer to it was overwritten with `NULL`.
- Success may move the block: every other pointer into the old block dangles afterwards, even though the bytes survive at the new address.
- Block count is unchanged by a successful grow (one block, bigger); a counting harness shows $1$ block at the new size, and $0$/ $0$ after the final free.
- The run below grows $6$ bytes to $64$, then attempts a grow to a near-`SIZE_MAX` size: it returns $-1$ through the wrapper and the original contents print intact.

```c
static int grow_or_keep(char **p, size_t new_size) {
    char *tmp = realloc(*p, new_size);
    if (!tmp) {
        return -1;
    }
    *p = tmp;
    return 0;
}

char *buf = malloc(6);
memcpy(buf, "beans", 6);
grow_or_keep(&buf, 64);
printf("grown ok: %s\n", buf);
int rc = grow_or_keep(&buf, SIZE_MAX - 8);
printf("grow to huge returned %d\n", rc);
printf("original still valid: %s\n", buf);
free(buf);
```

```text
grown ok: beans
grow to huge returned -1
original still valid: beans
```

**Follow-up:** `realloc` succeeded and moved the block. A cache elsewhere holds the old address. What breaks, and how does the type system not save you?

**Detail worth adding:** The cached pointer dangles: reading through it is use-after-free undefined behaviour even though the contents exist at the new address. Nothing in C tracks aliases, which is why growable-buffer APIs take a pointer to the pointer (`char **`) so the owner updates the one canonical copy ([[languages/04-c/08-memory-management|Memory Management]]).

**Revise:** [[languages/04-c/08-memory-management|Memory Management]].

</details>

## Layout you can measure

### Predict this struct's size before you run it
<!-- q: interview id="8f632021" level="intermediate" hot="2" -->

`struct { char a; int b; char c; }` — how big, and where does each member live? Now the same members reordered, and a menu order record. How do you verify on your machine instead of trusting your arithmetic?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Each member sits at the next offset that is a multiple of its alignment, and the struct's size rounds up to a multiple of its strictest member alignment — padding is inserted to make both true.
- Measured on the recording machine: the declaration above is $12$ bytes with offsets $0/4/8$ (three padding bytes after `a`, three tail bytes after `c`).
- Reordered largest-first (`int` then the two `char`s) it is $8$ bytes at offsets $0/4/5$ — same payload, $4$ bytes of tail padding instead of $7$ total.
- The menu `Order` record (`char dish[8]`, `int cents`, `char spice`) measures $16$ bytes at offsets $0/8/12$.
- Verify, don't trust: `sizeof` and `offsetof` print the build's own answers, because exact layout is implementation-defined and another compiler may choose differently where the standard allows.

```c
struct Bad  { char a; int b; char c; };
struct Good { int b; char a; char c; };
struct Order { char dish[8]; int cents; char spice; };

printf("Bad=%zu Good=%zu Order=%zu\n",
       sizeof(struct Bad), sizeof(struct Good), sizeof(struct Order));
printf("Bad offsets a=%zu b=%zu c=%zu\n",
       offsetof(struct Bad, a), offsetof(struct Bad, b), offsetof(struct Bad, c));
printf("Order offsets dish=%zu cents=%zu spice=%zu\n",
       offsetof(struct Order, dish), offsetof(struct Order, cents), offsetof(struct Order, spice));
```

```text
Bad=12 Good=8 Order=16
Bad offsets a=0 b=4 c=8
Order offsets dish=0 cents=8 spice=12
```

**Follow-up:** We `fwrite` the struct to disk and read it back in another programme. Safe?

**Detail worth adding:** Only if both programmes are the same build on the same platform — padding bytes have indeterminate values, member order and tail padding are implementation choices, and endianness is not in `sizeof` at all. A file format serialises field by field at stated widths and offsets; a raw struct dump is a snapshot of one build, not a format ([[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]]).

**Revise:** [[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]].

</details>

### `sizeof` says $6$, `strlen` says $2$. Who is lying?
<!-- q: interview id="c2b09998" level="beginner" hot="1" -->

An array holds `{'a','b','\0','c','d','\0'}`. `sizeof` reports $6$, `strlen` reports $2$. And for `"hello"` initialised into an array the pair is $6$ and $5$. Explain both, and when each tool is the wrong one.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `sizeof` measures storage: the whole array object as declared, terminator bytes and anything after the first terminator included.
- `strlen` measures a convention: it walks bytes until the first `'\0'` and counts what precedes it, so embedded terminators end its world at $2$ above.
- For a string literal initialising a char array, storage holds the characters plus the terminator the literal carries — hence $6$ against $5$.
- The traps are using `strlen`'d length to allocate for data that may embed terminators (one byte short even for honest strings: the terminator needs its byte), and using `sizeof` on a decayed parameter, where it reports the pointer's $8$ instead of the array.
- A length that travels beside the pointer (count plus data) makes the question moot, which is why sized buffers beat bare strings at boundaries.

```c
char word[] = "hello";
char with_nul[] = {'a', 'b', '\0', 'c', 'd', '\0'};
printf("word sizeof=%zu strlen=%zu\n", sizeof word, strlen(word));
printf("with_nul sizeof=%zu strlen=%zu\n", sizeof with_nul, strlen(with_nul));
```

```text
word sizeof=6 strlen=5
with_nul sizeof=6 strlen=2
```

**Follow-up:** `malloc(strlen(s))` then `strcpy`. Walk the failure.

**Detail worth adding:** The copy writes the terminator one byte past the allocation — a heap overflow by a single byte, the classic off-by-one that corrupts the next block's metadata and surfaces far away. `malloc(strlen(s) + 1)` is the allocation the convention actually requires ([[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]]).

**Revise:** [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]].

</details>

### A struct whose last member has no size yet
<!-- q: interview id="ac6bf794" level="intermediate" hot="1" -->

What is a flexible array member? When does it earn its place, and what are its hard limits?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A flexible array member (`char data[]`) must be the last member; `sizeof` of the struct counts the header only — $8$ bytes measured below, with `data` at offset $8$.
- The idiom: one allocation sized `sizeof *b + n` holds header and payload contiguously — one `malloc`, one `free`, no pointer chasing between header and bytes.
- It suits exactly one trailing variable-length payload per record: a received packet, a name, a log line's text.
- Hard limits: it cannot be an array element or a member of another struct (the payload would collide), its size is not included in `sizeof`, and copying the struct by value does not copy the payload.
- The payload byte count is the caller's arithmetic: allocation size minus header, terminator included, which is why the run adds `strlen(name) + 1`, not `strlen(name)`.

```c
struct Buffer {
    size_t len;
    char data[];
};

struct Buffer *b = malloc(sizeof *b + strlen(name) + 1);
b->len = strlen(name);
memcpy(b->data, name, b->len + 1);
printf("sizeof Buffer=%zu offsetof data=%zu len=%zu data=%s\n",
       sizeof *b, offsetof(struct Buffer, data), b->len, b->data);
free(b);
```

```text
sizeof Buffer=8 offsetof data=8 len=5 data=beans
```

**Follow-up:** Why not just store a `char *data` and allocate twice — simpler, surely?

**Detail worth adding:** Two allocations, two failure checks, two frees, and the payload lands wherever the allocator puts it, a cache miss away from its header. The flexible member trades that flexibility (resizable, replaceable payload) for one contiguous block; when records never change size after creation, the trade is the point ([[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]]).

**Revise:** [[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]].

</details>

### Where do these five variables live, and how long?
<!-- q: interview id="9eb9fe60" level="beginner" hot="1" -->

A global, a `static` local, a plain local, a block local and a heap block walk into a programme. State each one's lifetime, and run the pieces you can run safely.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Static storage duration (globals and `static` locals): exists for the whole run, zero-initialised before `main`, one instance shared by every caller — the run shows the global starting at $0$ and the static local persisting $1$ then $2$ across calls.
- Automatic storage duration (plain locals, parameters): born on entry to the block, dead on exit; its address escaping past that exit is the dangling shape the compiler warns about below.
- Allocated storage duration (heap): born at `malloc`/`calloc`, dead only at `free`, independent of any block — which is why heap lifetime bugs are ownership bugs, not scope bugs.
- Scope is visibility, lifetime is duration, and the two part company exactly at `static` (block scope, static duration) and at the heap (no scope at all, manual duration).
- Returning `&local` compiles with `-Wreturn-local-addr` (quoted trimmed) and the pointer dangles the moment the function returns; dereferencing it is undefined behaviour regardless of what the bytes still hold.

```c
printf("global starts zero-initialised: %d\n", global_counter);
printf("static local call 1: %d\n", next_id());
printf("static local call 2: %d\n", next_id());
{
    int block_local = 7;
    printf("block local inside its scope: %d\n", block_local);
}
```

```text
global starts zero-initialised: 0
static local call 1: 1
static local call 2: 2
block local inside its scope: 7
return_local.c:5:12: warning: function returns address of local variable [-Wreturn-local-addr]
```

**Follow-up:** The returned pointer "works" in the demo — value $42$ prints. Ship it?

**Detail worth adding:** No: the stack slot may still hold $42$ at the instant of the demo, but the next call overwrites it, and the standard licenses the compiler to assume the read never happens. This is use-after-return, in the same family as use-after-free: legal-looking bytes, undefined read ([[languages/04-c/08-memory-management|Memory Management]]).

**Revise:** [[languages/04-c/08-memory-management|Memory Management]].

</details>

### Unions, tags, and reading a float's bits
<!-- q: interview id="b1042a0b" level="intermediate" hot="1" -->

What is a union for, how do you keep it honest with a tag, and how do you look at a `float`'s representation without type-punning through a cast?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A union's members share one storage: the union is as large as its largest member (here the tagged record measures $16$ bytes, `as` at offset $8$), and a write through one member is a write to the same bytes the others read.
- The hand-built tagged union: a `kind` tag beside the union says which member is live; reading the other member is reading bytes that mean something else, and only the tag keeps the programme honest.
- Bit access the portable way is `memcpy` into an integer object of the same size: the run reads $1.5$f$ as hex `3fc00000` with no aliasing question attached.
- The cast pun — `*(uint32_t *)&f` — reads a `float` object through an incompatible type; on this build it printed the same bits at both `-O0` and `-O2`, which is a recorded observation, not a promise (the aliasing question takes this up next).
- Unions also earn their keep at ABI boundaries and in variant records where exactly one interpretation is live at a time.

```c
struct Tagged {
    int kind;
    union {
        int32_t cents;
        double price;
    } as;
};

printf("sizeof Tagged=%zu offsetof as=%zu\n",
       sizeof(struct Tagged), offsetof(struct Tagged, as));
struct Tagged v;
v.kind = 2;
v.as.cents = 7300;
if (v.kind == 2) {
    printf("cents branch: %d\n", (int)v.as.cents);
}
float f = 1.5f;
uint32_t bits = 0;
memcpy(&bits, &f, sizeof bits);
printf("float 1.5 bits via memcpy=%08x\n", bits);
```

```text
sizeof Tagged=16 offsetof as=8
cents branch: 7300
float 1.5 bits via memcpy=3fc00000
```

**Follow-up:** Write `v.as.price` and then read `v.as.cents`. The bits are some integer — is that legal?

**Detail worth adding:** Reading a union member other than the one last written is implementation-defined territory (the representation bytes are read as the other type), not undefined behaviour — which is precisely what separate `memcpy` punning avoids by never asking the question. Name which of the two you are doing; they have different guarantees ([[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]]).

**Revise:** [[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]].

</details>

## Undefined behaviour, honestly labelled

### Strict aliasing: what was modelled, what was measured
<!-- q: interview id="8b454250" level="advanced" hot="1" -->

A colleague pun-reads a `float` through a `uint32_t` cast and calls it fine because "it works at -O2". Grade that claim using only evidence, and give the portable shape.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The rule: an object may be accessed only through its own type (or a short list of exceptions: `char`, compatible types, aggregates containing them); reading a `float` through `uint32_t *` steps outside it, and the compiler may assume it never happens.
- The evidence on this build is genuinely boring: the cast printed the same bits as the `memcpy` version at both optimisation levels in the run below — no divergence observed, on this code, at these levels.
- Boring evidence is not a licence: [[languages/04-c/11-undefined-behaviour|lesson 11]] labels this shape modelled, because the divergence strict aliasing permits needs a larger programme (a store the optimiser reorders or deletes) to appear, and a five-line pun does not exercise it.
- gcc itself only warns at `-O2` here (`-Wstrict-aliasing`, quoted trimmed) — the warning is the standard's position arriving early, not a measurement.
- The portable shape is `memcpy` between the objects: bytes are bytes, no type is violated, and the optimiser sees straight through it.

```c
float f = 1.5f;
uint32_t via_memcpy = 0;
memcpy(&via_memcpy, &f, sizeof via_memcpy);
uint32_t via_cast = *(uint32_t *)&f;
printf("memcpy bits=%08x cast bits=%08x equal=%d\n",
       via_memcpy, via_cast, via_memcpy == via_cast);
```

```text
memcpy bits=3fc00000 cast bits=3fc00000 equal=1     (at -O0 and at -O2, this build)
alias_check.c:9: warning: dereferencing type-punned pointer will break strict-aliasing rules [-Wstrict-aliasing]  (trimmed, -O2 only)
```

**Follow-up:** So when the cast version and the `memcpy` version disagree at `-O2` in a bigger programme, which one is "the bug"?

**Detail worth adding:** The cast. The compiler is entitled to assume the `float` is never read as a `uint32_t`, so it may keep the float's value in a register while answering the integer read from stale storage — the classic divergence. The `memcpy` version defines the bytes; there is nothing left to assume away ([[languages/04-c/11-undefined-behaviour|Undefined Behaviour]]).

**Revise:** [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]].

</details>

### Sequence points, sequenced-before, and `i++` twice in one breath
<!-- q: interview id="628dded6" level="advanced" hot="1" -->

`printf("%d %d %d", i++, i++, i)` with `i = 1` prints something on your machine. What does the standard say — anything? And what is the sequenced version's answer guaranteed to be?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Nothing is guaranteed for the one-liner: two unsequenced modifications of `i` in one full expression is undefined behaviour, and gcc says so at compile time (`-Wsequence-point`, quoted below).
- The recorded run on this build printed `2 1 3` with `i` ending at $3$ — the same triple [[languages/04-c/11-undefined-behaviour|lesson 11]] recorded — but a recorded answer to undefined behaviour is a photograph, not a contract; another compiler, or the same one at another optimisation level, may print anything, including nothing recognisable.
- Modern wording replaces "sequence point" with the sequenced-before relation: evaluations are unsequenced, indeterminately sequenced, or sequenced-before (statement boundaries sequence everything before them).
- Argument evaluation order is likewise unspecified even where the operations themselves are legal, which is why `f(next_id(), next_id())` may print in either order and the fix is separate statements.
- The sequenced version below is fully determined: separate statements run in order, `first` is $1$, `second` is $2$, `j` ends at $3$.

```c
int i = 1;
printf("%d %d %d\n", i++, i++, i);
printf("i after=%d (recorded on this build, not promised)\n", i);
int j = 1;
int first = j++;
int second = j++;
printf("sequenced: %d %d j=%d\n", first, second, j);
```

```text
seq_check.c:5:32: warning: operation on 'i' may be undefined [-Wsequence-point]  (trimmed)
2 1 3
i after=3 (recorded on this build, not promised)
sequenced: 1 2 j=3
```

**Follow-up:** "But it printed deterministically every run." What is wrong with that defence?

**Detail worth adding:** Determinism of one build's code generation is not a semantic guarantee; the optimiser is explicitly licensed to treat the undefined case as unreachable, so the next compiler version may reorder, cache, or delete around it. The defence also fails socially: the next reader cannot tell the intentional from the accidental. Separate statements cost nothing ([[languages/04-c/11-undefined-behaviour|Undefined Behaviour]]).

**Revise:** [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]].

</details>

### Signed overflow, and checking before instead of after
<!-- q: interview id="0660a775" level="advanced" hot="2" -->

`INT_MAX + 1` — what happens in C? And why is `if (x + 1 < x)` not a check, however often it appears in folklore?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Signed overflow is undefined behaviour: the standard imposes no requirements, and the compiler may assume it never happens — which includes assuming the overflowing addition in your overflow *check* never happens either.
- Unsigned overflow, by contrast, wraps modulo $2^n$ by definition; the two rules are different and conflating them is the original sin of the folklore check.
- The check must come before the operation: `a > INT_MAX - b` tests with arithmetic that cannot itself overflow, and the run below refuses the addition on exactly that test.
- `__builtin_add_overflow(a, b, &sum)` performs the check as one operation and reports whether it fired; it is a compiler builtin, not standard C, and the lesson names it as such.
- [[languages/04-c/11-undefined-behaviour|Lesson 11]] recorded the after-the-fact check answering wrongly ($0$) where the pre-check answered rightly ($1$) for (`INT_MAX`, $1$) at both optimisation levels on this build; the shape is therefore left as a labelled fragment here and below, never executed as evidence.

```c
int a = INT_MAX;
int b = 1;
if (a > INT_MAX - b) {
    printf("pre-check: adding %d would overflow INT_MAX\n", b);
} else {
    printf("safe to add: %d\n", a + b);
}
int sum = 0;
if (__builtin_add_overflow(a, b, &sum)) {
    printf("builtin check: overflow, addition refused\n");
}
```

```text
pre-check: adding 1 would overflow INT_MAX
builtin check: overflow, addition refused
```

**Follow-up:** The folklore check `x + 1 < x` worked in your old build. What entitles the new compiler to break it?

**Detail worth adding:** The assumption licence: having assumed no signed overflow occurs anywhere in the programme, the compiler may reason that `x + 1 < x` is always false (for `x` an `int`) and delete the check outright — [[languages/04-c/11-undefined-behaviour|lesson 11]]'s recorded $0$ against the pre-check's $1$ is that reasoning made visible. A check written before the operation cannot be assumed away, because nothing undefined has happened yet ([[languages/04-c/11-undefined-behaviour|Undefined Behaviour]]).

**Revise:** [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]].

</details>

## Related
- [[languages/04-c/index|C course map]]
- [[languages/04-c/interview/01-the-language-and-pointers|The Language and Pointers]] — the previous round
- [[languages/04-c/interview/03-stdlib-build-and-debugging|Stdlib, Build and Debugging]] — the next round

*Source: [reference] — code run under gcc 16.2.1 `-std=c17 -Wall -Wextra` on the recording machine (the aliasing programme at both `-O0` and `-O2`); the strict-aliasing divergence is labelled modelled, not measured, and no sanitizer output is quoted because sanitizer builds do not link here.*
