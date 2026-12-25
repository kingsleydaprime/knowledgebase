---
id: d8636e46-7566-494f-b8d2-6d0c1a7bdd6e
---

# Structs, Unions and Layout

**A struct groups named values into one record laid out in memory — padding included — measurable with `sizeof` and `offsetof`.**

## Before you start
<!-- bite: 08a17e12-4b3f-4853-b43d-06eca96d46b1 -->

You need [[languages/04-c/08-memory-management|lesson 08]]'s `menu/`: orders in a heap buffer, grown safely and freed clean, with the count carried beside the pointer. You should be able to say what `sizeof(int)` and `sizeof(char *)` measured on your machine in [[languages/04-c/05-types-and-integers|lesson 05]], and to check every allocation before storing through it. This lesson gathers those loose values into one record.

After this lesson you will be able to:

1. Declare, initialise with designated initialisers, copy and pass structs, and say when a whole record should travel by `const` pointer instead.
2. Predict a struct's `sizeof` and every member offset from member alignments — then measure them with `offsetof` and match.
3. Reorder members largest-first to reclaim padding, and know what packing costs and when it is worth paying.
4. Build a variable-length record in one allocation with a flexible array member.
5. Tag a union so the valid member is recorded, build masks-and-shifts instead of portable bitfields, and say why enums are weak in C.

## What structs, unions and layout are
<!-- bite: f6115535-bf10-40e7-95d8-e8586d9176c5 -->

The menu programme carries each order as loose values at loose addresses: a price in one buffer slot, a count in a separate variable, a dish name in a string somewhere else. Nothing ties one order together, so nothing stops them drifting apart. A struct is the tie: one named type holding the fields of one record, laid out in order in one block. A union is the opposite tie — several types sharing one space, only one meaningful at a time. And layout is the arithmetic that decides where each field actually sits, padding bytes and all. That arithmetic is not folklore; on the recording machine it was measured with `offsetof` to the byte, and this lesson prints the measurements.

## Think of it like this
<!-- bite: a161a166-f2cd-4bdd-96cf-ad39611f32e3 -->

Think of a paper form with printed boxes: name in a wide box, a tick-box, an amount box. Boxes sit in a row, and a small box after a wide one wastes the rest of its row — the paper is still one sheet, but the empty gap is real. Reordering the form — wide boxes first, tick-boxes together at the end — wastes less paper.

**Where the analogy stops working.** Nobody needs a form's empty gap to be a multiple of anything, and nobody reads a filled form by arithmetic. A struct's padding exists so each member sits at an address its type demands, and the compiler computes every offset itself. The form you write is the declaration; the sheet you get is the layout.

## Where we stopped
<!-- bite: 30b84bc5-9a6f-4104-b5d1-f804ec903911 -->

`menu/` holds `prices.h`, `prices.c` and `main.c`: three orders in a heap buffer of `int32_t` prices, grown from capacity $2$ to $3$, totalled to $7300$ cents, freed and nulled. The orders have no names, no spice levels, no record to pass around. This lesson replaces the buffer with an `Order` struct — dish, cents, spice — prints its measured layout, and builds variable-length and tagged records on the same ground.

## Terms used in this lesson
<!-- bite: 9a7f4b30-2bbf-49ef-be2c-2ed0a1ad9048 -->

1. **Struct**: A composite type grouping named members into one record. `struct Order { int32_t cents; char spice; };` is one value with two fields, copied whole on assignment.
2. **Member / field**: One named component of a struct or union. `orders[i].cents` names the `cents` member of element $i$; through a pointer, `ptr->cents`.
3. **Alignment**: The address multiple a type requires: an `int` at a multiple of $4$ on the recording machine, a `double` at $8$, a `char` at $1$. `_Alignof(int)` measures it.
4. **Padding**: Bytes inside a struct belonging to no member, inserted so following members meet their alignment and the whole struct rounds up so arrays of it stay aligned.
## Terms used in this lesson: continued
<!-- bite: def264a8-852e-48c4-bbbf-d6ff8789f331 -->

5. **Offset**: A member's byte distance from its struct's start, measured by `offsetof(struct S, member)`. Offsets are layout facts of this build, not language promises.
6. **Union**: A type whose members share one address; its size is the largest member's. Reading a member other than the one last written is type punning — explicitly allowed through a union in C.
7. **Tagged union**: A union paired with an enum tag recording which member is valid. The hand-built sum type: nothing forces the check, so discipline supplies it.
8. **Flexible array member**: An array declared without a size as a struct's last member, `char data[]`, sized by the allocation that follows the header. Header and payload share one block.
9. **Bitfield**: A member declared with a bit width, `unsigned int priority : 3`, packing sub-word fields into storage units whose layout is implementation-defined.

## Structs
<!-- bite: 08adab8c-4de6-4d17-afd5-64ea33260b43 -->

```c
struct Point { int x, y; };

struct Point p = {1, 2};
struct Point p = {.x = 1, .y = 2};       // designated initialiser
struct Point p = {0};                     // zero every field

p.x = 5;
struct Point *ptr = &p;
ptr->x = 5;                               // (*ptr).x
```

## Structs: typedef and self-reference
<!-- bite: 38b93b52-c531-4464-aa27-601e099f6aa6 -->

`typedef` to drop the `struct` keyword:

```c
typedef struct Point { int x, y; } Point;   // named AND typedef'd — best form
Point p;
```

Naming the struct as well as the typedef lets it refer to itself:

```c
typedef struct Node {
    int value;
    struct Node *next;         // needs the struct tag — the typedef isn't defined yet
} Node;
```

## Structs: copied whole
<!-- bite: ab132fa8-f195-46e2-8573-2bc352bc7cfd -->

Structs **are** copied on assignment and when passed by value, unlike arrays:

```c
struct Point a = {1, 2};
struct Point b = a;            // full copy
void f(struct Point p);        // copies the whole struct
void f(const struct Point *p); // pass a pointer for anything non-trivial
```

For anything beyond a couple of words, pass `const T *`. The copy was run: a `bump` function taking `struct Point` by value printed `inside copy x=11` for $x = 1$ after adding $10$, while the caller's `a.x` stayed $1$ — the copy took the change, the original did not.

## Structs: copying and enums, run
<!-- bite: 215afc9c-ddf9-4f33-b3f7-59a60e3bf656 -->

Save as `structcopy_check.c`:

```c
#include <stdio.h>
struct Point { int x, y; };
static void bump(struct Point p) {
    p.x += 10;
    printf("inside copy x=%d\n", p.x);
}
int main(void) {
    struct Point a = {1, 2};
    struct Point b = a;
    bump(a);
    printf("outside a.x=%d b.x=%d b.y=%d\n", a.x, b.x, b.y);
    enum Color { RED, GREEN, BLUE };
    enum Color c = 47;
    printf("enum 47 as int %d RED %d\n", (int)c, RED);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra structcopy_check.c -o structcopy_check && ./structcopy_check
```

```text
inside copy x=11
outside a.x=1 b.x=1 b.y=2
enum 47 as int 47 RED 0
```

The enum line is the weak typing in one print: $47$ assigned to a `enum Color` without complaint, because C enums are integers with names attached — no exhaustiveness, no namespacing (the constants leak into the enclosing scope, hence `COLOR_RED` prefixes by convention), and the underlying type implementation-defined before C23. Their genuine advantage over `#define` is that the debugger knows the names and `-Wswitch` can warn on unhandled cases.

## Padding and alignment
<!-- bite: 3613725a-f1dc-44db-b953-91f2f06aa93a -->

The part that surprises people:

```c
struct Bad {
    char  a;      // 1 byte
    int   b;      // 4 bytes
    char  c;      // 1 byte
};
printf("%zu\n", sizeof(struct Bad));    // 12, not 6
```

Each member must sit at an offset that's a multiple of its **alignment** — an `int` at a multiple of $4$ on this machine. The compiler inserts padding to make that true, and pads the whole struct up to a multiple of its largest member's alignment, so arrays of it stay aligned. Measured, not asserted from memory: `Bad` is $12$ bytes with offsets $a = 0$, $b = 4$, $c = 8$ — three padding bytes after `a`, three tail bytes after `c`.

## Padding and alignment: reordering
<!-- bite: 6643cfd2-8a01-4fbf-8bc1-5424898cd2f8 -->

**Reorder largest-first and the padding mostly disappears:**

```c
struct Good {
    int   b;      // 4
    char  a;      // 1
    char  c;      // 1
                  // 2 bytes tail padding
};
printf("%zu\n", sizeof(struct Good));   // 8
```

$12 \to 8$ bytes, measured the same way: offsets $b = 0$, $a = 4$, $c = 5$, size $8$. On a million-element array that reordering is $4$ MB less storage — arithmetic on the measured sizes, not a benchmark claim. **Declaring members in descending size order is a free optimisation** worth doing by habit.

```c
#include <stddef.h>
offsetof(struct Bad, b);          // 4 — where a member actually sits
_Alignof(int);                    // 4 (C11)
```

## Padding and alignment: seeing the bytes
<!-- bite: 45418d74-7243-4eb3-939c-31bc83eb67aa -->

The two structs above, byte by byte from the measured offsets:

![Measured struct layout on the recording machine: Bad with char a at offset 0, padding to int b at offset 4, char c at offset 8 and size 12, Good reordered with b at 0, a at 4, c at 5 and size 8, the menu Order with dish at 0, cents at 8, spice at 12 and size 16, and a packed Bad at size 6 with offsets 0, 1 and 5](images/c-struct-padding.svg)

## Packing
<!-- bite: 4fb4af3d-f427-479d-9835-8a178bbcbfc2 -->

```c
#pragma pack(push, 1)
struct Packed { char a; int b; char c; };    // sizeof == 6, no padding
#pragma pack(pop)

struct __attribute__((packed)) Packed2 { ... };   // GCC/Clang
```

Packing removes padding — necessary for a struct that must match a wire format or hardware register layout exactly. The pragma form was run as a complete programme, `packed_check.c`:

```c
#include <stdio.h>
#include <stddef.h>
#pragma pack(push, 1)
struct Packed { char a; int b; char c; };
#pragma pack(pop)
int main(void) {
    printf("Packed size %zu offsets a %zu b %zu c %zu align %zu\n",
           sizeof(struct Packed), offsetof(struct Packed, a),
           offsetof(struct Packed, b), offsetof(struct Packed, c),
           _Alignof(struct Packed));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra packed_check.c -o packed_check && ./packed_check
```

```text
Packed size 6 offsets a 0 b 1 c 5 align 1
```

`b` now sits at offset $1$, unaligned, and the struct's alignment is $1$.

## Packing: the cost
<!-- bite: 353a5468-8c31-4f06-aa75-7f7606892946 -->

**But:** unaligned access is slower on x86 and a **fault** on some ARM configurations, and taking a pointer to a packed member is undefined behaviour. Use packing only where the layout is dictated externally, and prefer explicit serialisation for wire formats:

```c
// safer than casting a buffer to a packed struct
uint32_t v;
memcpy(&v, buf + 4, sizeof v);
v = ntohl(v);
```

Casting a `char *` buffer to a `struct *` also risks a strict-aliasing violation — the undefined-behaviour lesson states the rule in full.

## Flexible array members
<!-- bite: e1233e8b-75e2-4995-88e4-52a2485bfb55 -->

```c
struct Buffer {
    size_t len;
    char   data[];        // C99 flexible array member — must be LAST
};

struct Buffer *b = malloc(sizeof *b + n);
b->len = n;
```

Header and payload in **one allocation** — one `malloc`, one `free`, and the data is contiguous with its header. This is the idiomatic way to do variable-length records in C, and you'll see it throughout the kernel and in network code. Two rules hide in that fragment: the flexible member must be last, and `sizeof *b` counts the header only ($8$ bytes here, measured in worked example 2), so the allocation adds the payload bytes — terminator included — by hand.

## Unions
<!-- bite: bfcff8a6-a03c-4349-872e-5bf8e168e84b -->

All members share the same memory; the size is the largest member.

```c
union Value {
    int    i;
    float  f;
    char   bytes[4];
};

union Value v;
v.i = 65;
printf("%f\n", v.f);       // reading a member you didn't write is... complicated
```

## Unions: reading the wrong member
<!-- bite: e878e893-4838-4095-b808-6d94ff6771e8 -->

Writing one member and reading another is **type punning**. In C it's explicitly allowed through a union (unlike C++, where it's UB); the value you get is the reinterpreted bit pattern. Measured: `v.i = 65` gave bytes $65, 0, 0, 0$ and `v.f` printed $0.000000$ — the bit pattern of a tiny denormal float, read as the run printed it, not a number to reason with.

The safest form is `memcpy`, which every compiler optimises to nothing:

```c
float f = 1.0f;
uint32_t bits;
memcpy(&bits, &f, sizeof bits);      // portable, no aliasing issue
```

That is not a hope: worked example 1 ran it and printed bits `3f800000` ($1065353216$) for $1.0f$, the same pattern the union read back byte by byte.

## Unions: tagged unions
<!-- bite: eaaddcc2-0827-40fb-9e99-5866de8fd994 -->

A union alone doesn't record which member is valid, so you pair it with a tag:

```c
typedef enum { VAL_INT, VAL_FLOAT, VAL_STR } ValueKind;

typedef struct {
    ValueKind kind;
    union {
        int    i;
        double d;
        char  *s;
    } as;
} Value;

void print(const Value *v) {
    switch (v->kind) {
        case VAL_INT:   printf("%d\n", v->as.i); break;
        case VAL_FLOAT: printf("%f\n", v->as.d); break;
        case VAL_STR:   printf("%s\n", v->as.s); break;
    }
}
```

## Unions: tagged unions, the sum type
<!-- bite: 0b025b1f-3d70-4277-81d6-f446b9b62dd9 -->

**This is a sum type, built by hand.** It's exactly what [[languages/03-rust/06-structs-enums-and-pattern-matching|a Rust enum]] is, with two differences: nothing forces you to check the tag before reading, and nothing checks your `switch` is exhaustive. Read the wrong member and you get garbage or a crash.

## Unions: tagged unions, the layout
<!-- bite: a03a681e-2764-491d-9880-c8a94b0e12d7 -->

It's the core data structure of every interpreter and JSON parser written in C, so it's worth building once — it's also the clearest possible demonstration of what a language feature buys you. (`-Wswitch` warns on unhandled enum cases if you `switch` on the enum type without a `default`. Turn it on; it recovers part of the safety.) Worked example 3 runs the tagged form whole, including its measured layout: the tag takes $4$ bytes, padding takes the `as` union to offset $8$, and the record is $16$ bytes.

## Bitfields
<!-- bite: 17ba3a4e-f5df-40f0-bd97-d69fb5017f7b -->

```c
struct Flags {
    unsigned int is_active : 1;
    unsigned int priority  : 3;      // 0-7
    unsigned int type      : 4;
};
```

Sub-byte fields, for protocol headers and hardware registers. Convenient and **badly under-specified**: bit order within a unit, whether fields straddle boundaries, and the exact layout are all implementation-defined. You cannot portably map a bitfield struct onto a wire format. Worked example 1 ran this exact struct: active $1$, priority $5$, type $9$, in a $4$-byte record on this machine — a measurement of this build, not a portable layout.

## Bitfields: masks and shifts
<!-- bite: cb1c3557-3084-4ccc-8318-573540931abb -->

For anything portable, use explicit masks and shifts:

```c
#define FLAG_ACTIVE   (1u << 0)
#define PRIORITY_MASK (0x7u << 1)

flags |=  FLAG_ACTIVE;                                  // set
flags &= ~FLAG_ACTIVE;                                  // clear
if (flags & FLAG_ACTIVE) { }                            // test
uint32_t prio = (flags & PRIORITY_MASK) >> 1;           // extract
```

More verbose, completely defined.

## Enums
<!-- bite: 0274df9f-b852-4b50-9ebb-96a20bb0ac6d -->

```c
enum Color { RED, GREEN, BLUE };            // 0, 1, 2
enum Status { OK = 0, ERR = -1, BUSY = 10 };
```

C enums are **weakly typed** — they're integers, and any integer assigns to them without complaint: `enum Color c = 47;` compiled and printed $47$ in the copy programme above. No exhaustiveness, no namespacing (the constants leak into the enclosing scope, hence `COLOR_RED` prefixes by convention), and the underlying type is implementation-defined before C23.

Their genuine advantage over `#define` is that the debugger knows the names and `-Wswitch` can warn on unhandled cases — the same `-Wswitch` that watches the tagged union's tag.

## Step 1: one Order record per dish
<!-- bite: 39bdac96-6c20-4b64-895b-d16811c1779a -->

In `menu/main.c` the `int32_t` buffer becomes three `Order` records, initialised with designated initialisers so field order in the source stops mattering:

```c
struct Order {
    char dish[8];
    int32_t cents;
    char spice;
};

struct Order orders[3] = {
    {.dish = "jollof", .cents = 3000, .spice = 'h'},
    {.dish = "rice", .cents = 2500, .spice = 'm'},
    {.dish = "beans", .cents = 1800, .spice = 'l'},
};
```

**Done when** you can predict the total by hand — $3000 + 2500 + 1800 = 7300$ — and say which byte of each record `spice` sits in before Step 2 measures it.

## Step 2: print by member, measure the layout
<!-- bite: 7160d2ca-6bca-4db7-ab04-3f090dc27222 -->

```c
    printf("%s: %" PRId32 " cents spice %c\n",
           orders[i].dish, orders[i].cents, orders[i].spice);
```

and beside it, the measuring line whose output the complete programme prints:

```c
    printf("sizeof Order %zu align %zu offsets dish %zu cents %zu spice %zu\n",
           sizeof(struct Order), _Alignof(struct Order),
           offsetof(struct Order, dish), offsetof(struct Order, cents),
           offsetof(struct Order, spice));
```

**Done when** your predicted offsets match the measured $0$, $8$, $12$ and size $16$: `dish` fills bytes $0$–$7$, `cents` lands at $8$ (a multiple of its $4$-byte alignment, no gap needed), `spice` sits at $12$, and $3$ tail bytes round $13$ up to $16$.

## The menu programme now holds Order records
<!-- bite: d9f16d34-60fc-46a8-9f0f-b0751c6b38e5 -->

```c
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <stddef.h>
#include "prices.h"

struct Order {
    char dish[8];
    int32_t cents;
    char spice;
};

int main(void) {
    struct Order orders[3] = {
        {.dish = "jollof", .cents = 3000, .spice = 'h'},
        {.dish = "rice", .cents = 2500, .spice = 'm'},
        {.dish = "beans", .cents = 1800, .spice = 'l'},
    };
    int64_t total = 0;
    for (size_t i = 0; i < 3; i++) {
        printf("%s: %" PRId32 " cents spice %c\n",
               orders[i].dish, orders[i].cents, orders[i].spice);
        total += orders[i].cents;
    }
    printf("struct total: %" PRId64 " cents\n", total);
    printf("sizeof Order %zu align %zu offsets dish %zu cents %zu spice %zu\n",
           sizeof(struct Order), _Alignof(struct Order),
           offsetof(struct Order, dish), offsetof(struct Order, cents),
           offsetof(struct Order, spice));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra main.c prices.o -o menu && ./menu
```

```text
jollof: 3000 cents spice h
rice: 2500 cents spice m
beans: 1800 cents spice l
struct total: 7300 cents
sizeof Order 16 align 4 offsets dish 0 cents 8 spice 12
```

Three records, $48$ bytes the array, $16$ each. The prices from `prices.c` are not used in this version — the records carry their own cents, initialised where they are declared — which is exactly the trade a struct makes: one place holds the whole truth about an order.

## Worked example 1: layout, measured whole
<!-- bite: 3a44c12a-a06c-44b1-aecf-379907be16b4 -->

Save as `layout_check.c`:

```c
#include <stdio.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

struct Bad { char a; int b; char c; };
struct Good { int b; char a; char c; };
struct Order { char dish[8]; int32_t cents; char spice; };
union Value { int i; float f; char bytes[4]; };
struct Flags {
    unsigned int is_active : 1;
    unsigned int priority : 3;
    unsigned int type : 4;
};

int main(void) {
    printf("Bad size %zu align %zu offsets a %zu b %zu c %zu\n",
           sizeof(struct Bad), _Alignof(struct Bad),
           offsetof(struct Bad, a), offsetof(struct Bad, b), offsetof(struct Bad, c));
    printf("Good size %zu align %zu offsets b %zu a %zu c %zu\n",
           sizeof(struct Good), _Alignof(struct Good),
           offsetof(struct Good, b), offsetof(struct Good, a), offsetof(struct Good, c));
    printf("Order size %zu align %zu offsets dish %zu cents %zu spice %zu\n",
           sizeof(struct Order), _Alignof(struct Order),
           offsetof(struct Order, dish), offsetof(struct Order, cents),
           offsetof(struct Order, spice));
    printf("Value size %zu align %zu\n", sizeof(union Value), _Alignof(union Value));
    union Value v;
    v.i = 65;
    printf("union i=65 bytes %d %d %d %d f=%f\n",
           (unsigned char)v.bytes[0], (unsigned char)v.bytes[1],
           (unsigned char)v.bytes[2], (unsigned char)v.bytes[3], (double)v.f);
    float f = 1.0f;
    uint32_t bits;
    memcpy(&bits, &f, sizeof bits);
    printf("memcpy float 1.0 bits %08x %u\n", bits, bits);
    struct Flags fl = {1, 5, 9};
    printf("flags active %u prio %u type %u size %zu\n",
           fl.is_active, fl.priority, fl.type, sizeof fl);
    printf("align int %zu char %zu double %zu ptr %zu\n",
           _Alignof(int), _Alignof(char), _Alignof(double), _Alignof(void *));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra layout_check.c -o layout_check && ./layout_check
```

## Worked example 1: the trace
<!-- bite: 48f769d1-3898-4bf4-86c4-65e009d1e27c -->

```text
Bad size 12 align 4 offsets a 0 b 4 c 8
Good size 8 align 4 offsets b 0 a 4 c 5
Order size 16 align 4 offsets dish 0 cents 8 spice 12
Value size 4 align 4
union i=65 bytes 65 0 0 0 f=0.000000
memcpy float 1.0 bits 3f800000 1065353216
flags active 1 prio 5 type 9 size 4
align int 4 char 1 double 8 ptr 8
```

Every number the sections predicted, from one run: `Bad` wastes $6$ of its $12$ bytes; `Good` wastes $2$ of $8$; the menu `Order` is $16$ with tail padding, because $8 + 4 + 1 = 13$ rounds up to the alignment multiple $16$ so the next record in an array starts aligned. The union is its largest member, $4$. `v.i = 65` read back as bytes is $65, 0, 0, 0$ and as a `float` is $0.000000$ at `%f` precision. The `memcpy` bits for $1.0f$ are `3f800000`. The flags hold $1$, $5$, $9$ in $4$ bytes here. And the alignments that drove every offset: `int` $4$, `char` $1$, `double` $8$, any pointer $8$. These are this machine's answers — the standard promises minimums and alignment rules, not these numbers, which is why the lesson measures instead of quoting a table as law.

## Worked example 2: header plus payload in one allocation
<!-- bite: 3983403b-7f73-4440-8230-fbabc5170a85 -->

Save as `flex_check.c`:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stddef.h>

struct Buffer { size_t len; char data[]; };
struct Order { int32_t cents; char dish[]; };

int main(void) {
    printf("sizeof Buffer %zu align %zu offsetof data %zu\n",
           sizeof(struct Buffer), _Alignof(struct Buffer),
           offsetof(struct Buffer, data));
    const char *name = "jollof";
    struct Buffer *b = malloc(sizeof *b + strlen(name) + 1);
    if (!b) return 1;
    b->len = strlen(name);
    strcpy(b->data, name);
    printf("len %zu data %s diff bytes %td\n",
           b->len, b->data, (char *)b->data - (char *)b);
    free(b);

    struct Order *o = malloc(sizeof *o + 7);
    if (!o) return 1;
    o->cents = 3000;
    strcpy(o->dish, "jollof");
    printf("order cents %d dish %s sizeof Order %zu\n",
           o->cents, o->dish, sizeof *o);
    free(o);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra flex_check.c -o flex_check && ./flex_check
```

## Worked example 2: the trace
<!-- bite: 5a67b583-941b-4670-89bd-bcd3d799696a -->

```text
sizeof Buffer 8 align 8 offsetof data 8
len 6 data jollof diff bytes 8
order cents 3000 dish jollof sizeof Order 4
```

`sizeof(struct Buffer)` is $8$ — the header alone, since the flexible member contributes nothing to `sizeof` — and `data` sits at offset $8$, confirmed by the byte difference the run computed. The allocation is $8 + 6 + 1 = 15$ bytes for a record whose data may not be moved without moving the header: one `malloc`, one `free`, no interior pointer to lose. The flexible `Order` shows the other end: header $4$ bytes (`cents` alone), payload `"jollof"` plus terminator in the $+7$.

## Worked example 3: the tagged union, run
<!-- bite: 1a2d75b2-75c7-445a-9997-e2c69ac6c74d -->

Save as `tagged_check.c`:

```c
#include <stdio.h>
#include <stddef.h>

typedef enum { VAL_INT, VAL_FLOAT, VAL_STR } ValueKind;
typedef struct {
    ValueKind kind;
    union { int i; double d; const char *s; } as;
} Value;

static void printv(const Value *v) {
    switch (v->kind) {
        case VAL_INT: printf("int %d\n", v->as.i); break;
        case VAL_FLOAT: printf("float %.2f\n", v->as.d); break;
        case VAL_STR: printf("str %s\n", v->as.s); break;
    }
}

int main(void) {
    Value a = {VAL_INT, {.i = 3000}};
    Value b = {VAL_FLOAT, {.d = 2.5}};
    Value c = {VAL_STR, {.s = "jollof"}};
    printv(&a);
    printv(&b);
    printv(&c);
    printf("sizeof Value %zu offsetof as %zu\n", sizeof a, offsetof(Value, as));
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra tagged_check.c -o tagged_check && ./tagged_check
```

## Worked example 3: the trace
<!-- bite: d0a18407-8f18-41b0-aabf-b9eea2d09f89 -->

```text
int 3000
float 2.50
str jollof
sizeof Value 16 offsetof as 8
```

Each record prints through the member its tag names — the discipline working. The layout line is the lesson in miniature: the tag enum occupies $4$ bytes, then $4$ bytes of padding lift the union — whose largest member is an $8$-byte `double`/pointer — to offset $8$, and the record totals $16$. Nothing in the type forces `printv` to switch on the tag; `-Wswitch` is the only compiler help, and forgetting the tag is still a legal, wrong programme. That gap, between a sum type checked by the compiler and one checked by convention, is the whole comparison with a language that has the feature built in.

## The C in this lesson
<!-- bite: d932601d-6cff-4527-a1a8-ced561912886 -->

1. **Records whole**: structs copy on assignment and by value; pass `const T *` beyond a couple of words.
2. **Measured layout**: alignment places each member (`Bad` b at $4$, `Order` cents at $8$, tagged `as` at $8$), tail padding rounds the record up ($12$, $16$, $16$), and largest-first ordering reclaims most of the waste ($12 \to 8$).
3. **Packing on demand**: `#pragma pack` gave $6$ bytes at offsets $0, 1, 5$ — exact, external, and unaligned/fault-prone by design; `memcpy` serialisation avoids the cost where the format allows it.
4. **One-allocation records**: flexible array members put header and payload in a single block (`Buffer` header $8$, payload at offset $8$, one `free`).
5. **Hand-built variants**: the tagged union (`Value`, $16$ bytes, tag checked by convention and `-Wswitch`) against a compiler-checked enum; masks and shifts where bitfields' layout cannot be trusted portably.

## Practical rules
<!-- bite: a421cd2b-67c5-4a65-86a6-84481ed831bd -->

1. **Order members largest-first** to minimise padding.
2. **Designated initialisers** (`.x = 1`) — order-independent and readable.
3. **`= {0}`** to zero a struct.
4. **Pass `const T *`** for anything larger than a couple of words.
5. **Don't pack** unless an external format demands it; use `memcpy` for serialisation.
6. **Flexible array members** for header-plus-payload.
7. **Tag your unions**, and turn on `-Wswitch`.
8. **Masks and shifts over bitfields** for anything portable.

## Common pitfalls and traps
<!-- bite: db09eeea-27ef-4482-9cbb-d59c16b15ccd -->

1. **Expecting `sizeof` to equal the sum of members.** `Bad`'s members sum to $6$; the record is $12$, measured. Padding is not waste the compiler apologises for — it is the alignment contract, and arrays of the struct depend on the tail padding being there.
2. **Casting a byte buffer to a packed struct pointer.** The members are unaligned, taking their addresses becomes undefined behaviour, and strict aliasing is violated on top. `memcpy` field by field instead.
## Common pitfalls and traps: continued
<!-- bite: 2828e1e4-11a8-4ff2-9410-3e0b75f3b95b -->

3. **Forgetting the payload bytes on a flexible allocation.** `malloc(sizeof *b)` for a `Buffer` buys the header and $0$ payload; `sizeof` contributes nothing for the flexible member. The $+n$ is the allocation.
4. **Reading the wrong union member.** The union cannot stop you; only the tag, checked every time, stands between the record and garbage — the $0.000000$ float read back from `i = 65` is the polite version.
5. **Mapping a wire format onto bitfields.** Bit order and straddling are implementation-defined; the $4$-byte `Flags` here is this build's answer. Masks and shifts mean the same bytes everywhere.
6. **Treating an enum as a sealed type.** $47$ assigned silently. Prefix the constants, switch without a `default`, and let `-Wswitch` earn its keep.

## Check your understanding
<!-- bite: a28635bd-a873-4b12-b9a4-30317e292a20 -->

Try each one before you open the answer.

1. <!-- q: exact id="d45fe3dd" answer="12" -->
   `struct Bad { char a; int b; char c; }` on the recording machine (`int` aligned $4$). Type `sizeof(struct Bad)`.

   <details><summary>Answer</summary>

   $12$: `a` at $0$, padding to $4$, `b` at $4$, `c` at $8$, then tail padding to $12$ — the measured run's first line.

   </details>

2. <!-- q: mcq id="6b00ea16" -->
   Reordering `Bad` to `Good { int b; char a; char c; }` changes `sizeof` from $12$ to $8$. Why?

   - [ ] `int` shrinks when declared first
   - [x] The `int` needs no leading padding, and only $2$ tail bytes remain
   - [ ] `char` members stop counting toward the size

   <details><summary>Answer</summary>

   Alignment. With `b` first it sits at $0$ with no gap; `a` and `c` fill $4$ and $5$, and $2$ tail bytes round $6$ up to the multiple of $4$, which is $8$.

   </details>

3. <!-- q: exact id="a729fc1c" answer="8" -->
   `struct Buffer { size_t len; char data[]; }` on the recording machine. Type `offsetof(struct Buffer, data)`.

   <details><summary>Answer</summary>

   $8$: the $8$-byte header, confirmed both by `offsetof` and by the run's byte-difference print.

   </details>

4. <!-- q: open id="5f27948b" -->
   Why does a tagged union still fail where a built-in sum type would not, even when every reader checks the tag today?

   <details><summary>Answer</summary>

   Model answer: the check is a convention in your code, not a property of the type, so a new reader, a forgotten case or a wrong-member access compiles cleanly and reads garbage. The compiler does not know which member the tag validly names — `-Wswitch` covering the switch is a warning, not an enforcement.

   </details>

5. <!-- q: mcq id="68dce741" -->
   A network buffer must be read as a $4$-byte field at offset $4$. Which form is portable?

   - [ ] Cast the buffer to the packed struct and read the member
   - [x] `memcpy` the $4$ bytes into a `uint32_t`, then convert endianness
   - [ ] Declare the struct with bitfields matching the wire

   <details><summary>Answer</summary>

   `memcpy` out, then convert. The cast hits unaligned and aliasing rules, and bitfield order is implementation-defined; the copy always lands in a properly aligned object, and compilers fold it to a load.

   </details>

6. <!-- q: gap id="6374c674" answers="flexible array member" -->
   A struct whose last member is `char data[]` with no size, sized by its allocation, is using a ___.

   <details><summary>Answer</summary>

   A flexible array member. `sizeof` counts only the header before it — $8$ bytes for `Buffer` — and the allocation adds the payload, terminator included.

   </details>

## Check your understanding: worked problems
<!-- bite: 9a088fcb-e04e-41b5-988c-709f87dce16d -->

1. <!-- q: exact id="8c55183b" answer="16" -->
   `struct Order { char dish[8]; int32_t cents; char spice; }` on the recording machine. Type `sizeof(struct Order)`.

   <details><summary>Answer</summary>

   $16$: $8$ name bytes, `cents` at offset $8$ ($4$ bytes), `spice` at $12$, then $3$ tail bytes rounding $13$ up to $16$ — the menu programme's measured line.

   </details>

2. <!-- q: exact id="7daa87e7" answer="8" -->
   The tagged `Value` record holds a $4$-byte tag enum, then the union. Type `offsetof(Value, as)` on the recording machine.

   <details><summary>Answer</summary>

   $8$: $4$ bytes of tag, $4$ bytes of padding lifting the union — largest member $8$ bytes, alignment $8$ — to offset $8$.

   </details>

3. <!-- q: exact id="f59d8e7c" answer="1065353216" -->
   `memcpy(&bits, &f, sizeof bits)` with `f = 1.0f` and `bits` a `uint32_t`. Type the decimal value of `bits` from worked example 1's run.

   <details><summary>Answer</summary>

   $1065353216$, hex `3f800000` — the IEEE 754 bit pattern of $1.0f$, moved by `memcpy` with no aliasing question attached.

   </details>

4. <!-- q: open id="acc93ca2" -->
   A struct is $12$ bytes on this machine and a colleague's array of a million of them exceeds a cache budget. What is the first, free change to try, and what does it save by the measured numbers?

   <details><summary>Answer</summary>

   Model answer: reorder members largest-first. The `Bad` to `Good` reordering took $12 \to 8$ bytes here — $4$ bytes saved per record, $4$ MB across a million records by arithmetic on the measured sizes — with no field changing type or meaning.

   </details>

## Practice — independent task
<!-- bite: fe23d7c4-751b-426e-9e76-323e65f2bd84 -->

In `menu/` and a scratch folder:

1. Reorder `struct Order` largest-first, print the new measured layout, and predict the size and offsets before running. Say whether the total changed.
2. Add a flexible `dish[]` payload to a heap-allocated `Order` variant in a scratch programme (header `cents` + `spice`, payload the dish name), allocating header plus payload in one `malloc`.
## Practice — independent task: continued
<!-- bite: 50a3577c-ac79-4dac-a98c-7452aaf9d791 -->

3. Extend `tagged_check.c` with a fourth tag for a cents value in `int64_t`, keeping the `switch` without a `default` so `-Wswitch` guards you, and confirm a missing case would warn.
4. Rewrite the packed read from the Packing section as `memcpy` serialisation for the $6$-byte record, and print both layouts' sizes.

**Done when** the reordered `Order` printed your predicted offsets, the flexible record round-tripped its dish name through one allocation and one free, the new tag case compiles warning-free with the switch still un-defaulted, and the serialised form printed the same bytes the packed struct laid out.

## Your project so far
<!-- bite: d088a778-b9c5-446d-bf3f-7455a4fea3be -->

```text
menu/
├── main.c                  ← lesson 09: Order records (dish, cents, spice), designated initialisers, layout printed
├── prices.h                ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
└── prices.c                ← lesson 05: definitions at exact widths; static helper total_of in int64_t
```

The standalone checks (`layout_check.c`, `flex_check.c`, `tagged_check.c`, `packed_check.c`, `structcopy_check.c`) are scratch experiments, not part of the kept programme. This version of `main.c` carries its cents in the records themselves; `prices.c` is compiled in and linked, ready for the next version that reads them again.

## Tradeoffs, limits and extensions
<!-- bite: 3d7674c8-2eb7-4df2-aac9-9216985efbeb -->

Structs buy one record to pass, store and return whole; the price is layout arithmetic nobody wrote down in the declaration, which is why this lesson measures instead of assuming, and why the numbers are always "on this machine". Packed layouts answer an external format and import unalignment faults and aliasing questions with them. The tagged union is a sum type with the checking left to the reader. Embedded targets — registers, freestanding layouts, `volatile` — are a named gap this subject does not cover; the layout discipline transfers, the numbers do not.

## Before moving on
<!-- bite: 789d0d57-ed78-4011-8853-608fe849211d -->

Orders are now records with measured layouts, built flexibly and tagged safely. What remains is everything the programme must do *with* them: print, parse, sort, read files, handle errors — and C ships all of that in one small standard library, traps included. That tour, in menu terms, is next.

**Next:** [[languages/04-c/10-the-standard-library|10 — The Standard Library]]. `stdio`, `stdlib`, `string.h`, `math.h`, `time.h` and `errno.h` as a working tour, every function run whole.

## Related
<!-- bite: b2ec45d8-d178-4be3-8b70-c735b5a536dd -->
- [[languages/04-c/08-memory-management|Memory Management]] — allocating these
- [[languages/04-c/12-modular-c-and-project-structure|Modular C]] — opaque structs as an interface
- [[languages/03-rust/06-structs-enums-and-pattern-matching|Rust: Enums]] — tagged unions with the checking built in
- [[hardware/03-embedded-systems|Embedded Systems]] — where layout control genuinely matters
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 9c3530f9-74ff-49d0-8dcb-34b605f6fecc -->

- **Run-verified:** every complete programme here was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only — the menu programme (three `Order` records totalling $7300$ cents, measured layout size $16$, alignment $4$, offsets dish $0$ / cents $8$ / spice $12$), `layout_check.c` (`Bad` $12$ at $0/4/8$, `Good` $8$ at $0/4/5$, union `Value` $4$, `i = 65` reading back bytes $65,0,0,0$ and float $0.000000$, `memcpy` bits `3f800000` $= 1065353216$, bitfield flags $1/5/9$ in $4$ bytes, alignments int $4$ / char $1$ / double $8$ / pointer $8$), `flex_check.c` (`Buffer` header $8$, payload offset $8$, one-allocation records printed and freed), `tagged_check.c` (int $3000$, float $2.50$, str `jollof`, `Value` $16$ with `as` at $8$), `packed_check.c` (size $6$, offsets $0/1/5$, alignment $1$ under `#pragma pack`), and `structcopy_check.c` (by-value copy reaching $11$ while the caller's $x$ stayed $1$, enum $47$ accepted). All layout numbers are this machine's measured answers; the standard promises the alignment rules, not the numbers.
- **Level:** Intermediate. **Covers:** Aggregating data, and the padding rules that decide how much memory it actually takes. `[reference]` material, run-verified as above; no production C project stands behind these notes yet.
