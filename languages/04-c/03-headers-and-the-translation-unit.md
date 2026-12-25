---
id: b6917cf4-a805-4a03-a4fb-63883da33f79
---

# Headers and the Translation Unit

**A header lists what another file offers; a translation unit is the one piece the compiler sees at a time.**

## Before you start
<!-- bite: 3d95d409-a494-4554-b1f8-6d5fbaa379ec -->

You need `menu/main.c` from [[languages/04-c/01-installing-and-setting-up-c|01 — Installing and Setting Up C]] printing its greeting, and you should be able to stop a build at the assembling stage and read `nm` output ([[languages/04-c/02-the-compilation-model|02 — The Compilation Model]]). This lesson splits that one file into a header and two source files, and links them for real.

After this lesson you will be able to:

1. State what a translation unit contains, and why the compiler can know nothing about your other files.
2. Split declarations from definitions correctly: declarations in the header, definitions exactly once in a `.c` file.
3. Compile two `.c` files separately and link their object files into the running `menu` programme.
4. Say what belongs in a header, guard it against double inclusion, and keep it self-contained.

## What headers and translation units are
<!-- bite: 17712a13-5f44-42bf-98a2-ca91b1220ae6 -->

[[languages/04-c/02-the-compilation-model|Lesson 02]] ended with a compiler that sees one file and nothing else. So how does one file call a function defined in another? It cannot guess — it must be told, in advance, what exists elsewhere. A **header** is that telling: a short list of declarations another file can include. And the file it is told about, after every include has been pasted in, is one **translation unit**: the compiler's entire world for one run. Headers and translation units are not conventions bolted onto C. They are what separate compilation forces into existence, and this lesson builds the `menu/` programme as two translation units to prove it.

## Think of it like this
<!-- bite: 25f8d953-b2ba-4430-ba47-3e42ef19c4ef -->

Think of two cooks in separate kitchens who must serve one dish together. Neither can see the other's bench. So they agree a written order slip first: "the sauce kitchen offers sauce, made to this recipe, in these bowls." Each cook works alone from that slip, and at serving time someone checks the slip's promises against what actually arrives.

**Where the analogy stops working.** A cook can improvise when the slip and the bench disagree. The C compiler cannot: it trusts the header completely, and a header that lies about a function's type produces a corrupted call with no warning from the compiler — the check, when there is one, happens because the defining file includes its own header and the compiler compares the two. The order slip has to describe the bench exactly, or the dish fails.

## Where we stopped
<!-- bite: 2c803394-3077-404e-bd80-b6fa5d083e55 -->

`menu/main.c` holds [[languages/04-c/01-installing-and-setting-up-c|lesson 01]]'s greeting: two `printf` lines, one translation unit, built with one plain `gcc` command. This lesson rewrites that single file as three: `prices.h` declaring four price functions, `prices.c` defining them, and a new `main.c` that calls them through the header. The greeting lines stay; everything else moves.

## Terms used in this lesson
<!-- bite: 3e794129-ad0c-4397-93b9-a1cd90b60f71 -->

1. **Translation unit**: One `.c` file after preprocessing — meaning after every `#include` has been pasted in. The compiler compiles one translation unit at a time and sees nothing else.
2. **Declaration**: A statement that a name exists somewhere, with its type, allocating nothing. `int square(int x);` declares a function; `extern int counter;` declares a variable.
3. **Definition**: The statement that actually creates the thing. A function body, a variable with storage, a struct's layout. A definition may appear exactly once in the whole programme.
4. **Header**: A `.h` file holding declarations — the interface other translation units include. Headers are included by many files; they define nothing themselves (with stated exceptions below).
5. **Linkage**: Whether a name is visible across translation units. By default a function or variable has external linkage — the linker can resolve it from any file. `static` at file scope removes that visibility.
## Terms used in this lesson: continued
<!-- bite: 30b558ac-f498-4f15-99b7-2148714ca760 -->

6. **Prototype**: A function declaration showing its return type and parameter types, such as `int square(int x);`. The compiler checks calls against prototypes it has seen.
7. **Opaque type**: An incomplete type callers can point at but not define: `typedef struct Stack Stack;` in the header, the struct body only in its `.c` file. Callers hold a `Stack *` and cannot see inside.
8. **Include guard**: The `#ifndef` / `#define` / `#endif` wrapper (or `#pragma once`) that makes a second inclusion of the same header expand to nothing.

## The translation unit
<!-- bite: 87b70ed4-4bcc-4c63-b6cf-f6d28933cee1 -->

> A **translation unit** is one `.c` file *after preprocessing* — meaning after every `#include` has been pasted in.

That's the compiler's entire world. It compiles one translation unit at a time and **sees nothing else**. Not your other `.c` files, not the library you're linking against, nothing.

Everything about headers follows from that one fact.

## The translation unit: calling into the dark
<!-- bite: 7df1c5de-b65e-4d57-94d1-43d80994d311 -->

```c
// math_utils.c
int square(int x) { return x * x; }
```

```c
// main.c — no declaration of square anywhere in this file
int main(void) {
    int r = square(5);
    return 0;
}
```

When compiling `main.c`, the compiler has never heard of `square`. It doesn't know its return type, how many arguments it takes, or their types. Pre-C99 it would *guess* (assume `int`, assume you got the arguments right) and generate code accordingly. If you guessed wrong, you got a corrupted stack and no warning.

On the recording machine (gcc 16.2.1, `-std=c17`) there is no guessing left to do: worked example 1 quotes the real `error: implicit declaration of function`. Either way, the lesson is the same — **tell each translation unit what exists elsewhere. That's a header.**

## Declaration vs definition
<!-- bite: b72838f6-2e46-4205-8f82-442aac647df4 -->

The distinction the whole system rests on:

**A declaration** says *this exists somewhere, here's its type.* Allocates nothing.

```c
int square(int x);          // function declaration (a "prototype") — note the semicolon
extern int counter;         // variable declaration
struct Point;               // incomplete type declaration
```

**A definition** actually creates the thing.

```c
int square(int x) { return x * x; }   // function definition — has a body
int counter = 0;                       // variable definition — allocates storage
struct Point { int x, y; };            // struct definition — describes a layout
```

## Declaration vs definition: the counting rules
<!-- bite: 16a88ef1-5411-434b-980d-fc32bed072ad -->

The rules:

- **A declaration may appear many times**, in many translation units. It's just information.
- **A definition may appear exactly once** across the whole program. Two definitions of the same function is a linker error: `multiple definition of 'square'`.

So the split is:

| | contains | goes in |
|---|---|---|
| **Header (`.h`)** | declarations — the *interface* | included by many files |
| **Source (`.c`)** | definitions — the *implementation* | compiled once |

**That's the entire reason `.h`/`.c` exists.** It isn't convention or taste. It's a direct consequence of separate compilation: declarations must be visible everywhere, definitions must exist exactly once.

## Declaration vs definition: the failure at the link
<!-- bite: c2516e27-e487-4b73-9eef-dee92a8c82e4 -->

The multiple-definition half was run as an intentional failure: two files each defining `int square(int x) { return x * x; }`, linked together, produced `/usr/bin/ld.bfd: square_b.o: in function 'square': square_b.c:(.text+0x0): multiple definition of 'square'; square_a.o:square_a.c:(.text+0x0): first defined here`. The compiler was happy with both files. Only the linker, the one stage that sees both, can complain — which is why worked example 2 quotes it in full.

**Done when** you can point at any line in the next three steps and say "declaration" or "definition", and say which kind may repeat.

## Step 1: the header declares the prices
<!-- bite: 46131209-7c9f-47d8-9fc4-d43d17bac088 -->

Save as `menu/prices.h`. Declarations only, wrapped in an include guard (the guard itself is explained under Include guards below):

```c
#ifndef MENU_PRICES_H
#define MENU_PRICES_H

int jollof_price_cents(void);
int rice_price_cents(void);
int beans_price_cents(void);
int menu_total_cents(void);

#endif
```

Four prototypes, no bodies, no values. This header is the contract: any translation unit that includes it may call these four functions, and the compiler will check every call against these signatures.

**Done when** `prices.h` contains four semicolon-terminated declarations and nothing else with a body.

## Step 2: the source file defines them, once
<!-- bite: fc4fc95f-26c6-41d4-84f8-bcd96996960b -->

Save as `menu/prices.c`. Note the first line, and the `static` helper — both explained right after the listing:

```c
#include "prices.h"

static int total_of(int a, int b) {
    return a + b;
}

int jollof_price_cents(void) {
    return 3000;
}

int rice_price_cents(void) {
    return 2500;
}

int beans_price_cents(void) {
    return 1800;
}

int menu_total_cents(void) {
    return total_of(total_of(jollof_price_cents(), rice_price_cents()),
                    beans_price_cents());
}
```

**Done when** `prices.c` includes its own header first, defines each of the four declared functions exactly once, and the helper `total_of` is the only function here not declared in the header.

## Step 3: main calls through the header
<!-- bite: 343357ad-21a1-4629-83f7-7174b2b6b8c1 -->

Replace `menu/main.c` with the calling version. It includes `prices.h` — quoted includes search your own folder first — and knows nothing about where the prices live:

```c
#include <stdio.h>
#include "prices.h"

int main(void) {
    printf("Mama Put menu\n");
    printf("jollof: %d cents\n", jollof_price_cents());
    printf("rice: %d cents\n", rice_price_cents());
    printf("beans: %d cents\n", beans_price_cents());
    printf("total: %d cents\n", menu_total_cents());
    return 0;
}
```

**Done when** `main.c` calls four functions it does not define, and contains no price value anywhere.

## The pattern
<!-- bite: b038ffd7-3842-4136-83c0-95b39615b63e -->

Compile each translation unit separately, then link. From inside `menu/`:

```bash
gcc -std=c17 -Wall -Wextra -c prices.c -o prices.o    # translation unit 1
gcc -std=c17 -Wall -Wextra -c main.c -o main.o        # translation unit 2
gcc prices.o main.o -o menu                           # the linker connects them
./menu
```

```text
Mama Put menu
jollof: 3000 cents
rice: 2500 cents
beans: 1800 cents
total: 7300 cents
```

The compiler compiled `main.c` trusting the declaration. The **linker** is what finally connects the call in `main.o` to the definition in `prices.o`. You can see the seam with `nm`: `prices.o` listed the four price functions as `T` (defined) and its private helper as lowercase `t` (defined, but local to that file — the `static` of Step 2, below); `main.o` listed all four as `U` (undefined here), plus its own `T main`.

## The pattern: include your own header
<!-- bite: b1f73996-8408-4ef3-bf54-374768a87795 -->

If the header lies — declares `int square(int)` while the `.c` defines `double square(double)` — the compiler catches nothing, and you get a corrupted call. **Always `#include` your own header in its `.c` file.** Then the compiler compares the declaration against the definition and tells you when they drift apart. This one line prevents a genuinely nasty class of bug.

The drift check was run as an intentional failure, with the header declaring `double square(double x);` and the source defining `int square(int x)`. Compiling the source alone gave gcc's own verdict:

```text
drift.c:2:5: error: conflicting types for ‘square’; have ‘int(int)’
drift.h:1:8: note: previous declaration of ‘square’ with type ‘double(double)’
```

That error only exists because the `.c` file included its header. Without the include, the compiler would have had nothing to conflict with — and the lie would have reached the linker, which cannot see types at all.

## Seeing separate compilation
<!-- bite: 8431980f-d54c-442f-b984-cf2c9ab6f0a3 -->

The two translation units from Step 2 and Step 3, their object files, and the link that joins them:

![Separate compilation of the menu programme: prices c and main c are two translation units that each include the prices header declarations, each compiles alone into its own object file with the price symbols defined in prices object and undefined in main object, and the linker joins the two objects into the runnable menu binary](images/c-translation-units.svg)

## Include guards
<!-- bite: afad1ec1-6f49-4fd2-994b-e1f09259035b -->

`#include` pastes text. Include the same header twice and you get its contents twice — and duplicate struct definitions are an error.

This happens constantly through indirect inclusion: `a.h` includes `common.h`, `b.h` includes `common.h`, and `main.c` includes both.

```c
#ifndef MENU_PRICES_H     // if this macro is not defined...
#define MENU_PRICES_H     // define it

/* header contents */

#endif                   // second time through, the body is skipped entirely
```

The macro name must be unique per header — the `MENU_PRICES_H` shape, project then module then `_H`, is the safe convention. Worked example 3 runs the unguarded failure and the guarded fix as complete programmes.

## Include guards: the pragma alternative
<!-- bite: 11e06424-1845-406d-8768-61929704dddf -->

```c
#pragma once             // non-standard, universally supported, does the same thing
```

`#pragma once` is one line, can't have a name collision, and is marginally faster. It isn't in the standard but every real compiler supports it. **Use `#pragma once` for new code**; understand `#ifndef` because you'll read it everywhere. The Step 1 header uses the guard form so the mechanism is visible once; either form would have produced the same run.

## What goes in a header
<!-- bite: e3ea33a3-48ba-490a-9c1f-0eb40f28c655 -->

**Yes:**

- Function declarations (prototypes)
- Type definitions — `struct`, `union`, `enum`, `typedef`
- `extern` declarations of global variables
- Macros meant for callers
- `static inline` functions
- Other `#include`s your header genuinely needs

## What goes in a header: the no list
<!-- bite: b9e6f9c3-e104-46c7-bd15-76eb5c575514 -->

**No:**

- **Function definitions with a body** (except `static inline`) — included twice, defined twice, linker error
- **Variable definitions** — same problem. Declare `extern` in the header, define once in a `.c`
- `using`-style shortcuts, or anything that pollutes every file that includes you
- `#include`s only your `.c` needs — that's a dependency you've forced on everyone

Every "no" on this list is the counting rule from Declaration vs definition wearing a disguise: anything defined in a header gets defined once per including file, and the linker counts all of them.

## What goes in a header: globals across files
<!-- bite: fa8d9cdc-f7a2-4f4e-85df-209c9514fe77 -->

```c
// config.h
extern int g_verbose;        // DECLARATION — "this exists somewhere"

// config.c
int g_verbose = 0;           // DEFINITION — exactly once, in one .c file
```

Forget the `extern` and every `.c` including the header defines its own — `multiple definition` at link time, exactly as the square failure showed. This is a fragment: `config` is not part of the `menu/` programme, and the listing is the rule, not a runnable example.

## `static` — the other meaning
<!-- bite: a38dc51b-c42c-496b-8d90-9c4d3d4e8cbb -->

`static` at file scope means **internal linkage**: visible only within this translation unit.

```c
// parser.c
static int depth = 0;                 // not visible to other files
static void advance(void) { ... }     // a private helper

void parse(const char *s) { ... }     // public — declared in parser.h
```

This is C's only encapsulation mechanism, and it's the equivalent of Rust's private-by-default or Go's lowercase identifiers — except C is public-by-default, so you have to opt *in* to privacy.

**Mark every function and global not in your header as `static`.** It prevents name collisions at link time, tells readers it's internal, and lets the compiler optimise more aggressively because it knows all the callers.

(Confusingly, `static` inside a *function* means something else entirely — a variable that persists across calls. Same keyword, unrelated meaning.)

## `static`: the helper already in prices.c
<!-- bite: 5a47e596-c43c-44a2-bb87-9a673a5e58bc -->

Step 2's `total_of` is this rule at work. It is not declared in `prices.h`, so no other translation unit may use it, and the linker agrees: `nm prices.o` listed it as lowercase `t` — defined, but with only local visibility, unlike the four public functions listed as uppercase `T`. A second file could define its own `static int total_of(...)` helper and the linker would never complain, because the two names never enter the global symbol table. That is the collision prevention, made visible by `nm`.

## Opaque types — real encapsulation
<!-- bite: ffa9243b-27f0-40b0-a386-923cbcd4f446 -->

The strongest information-hiding C offers:

```c
// stack.h
typedef struct Stack Stack;        // INCOMPLETE type — callers can't see inside

Stack *stack_create(size_t cap);
void   stack_destroy(Stack *s);
int    stack_push(Stack *s, int v);
```

This is a fragment, not a runnable example: the bodies live in [[languages/04-c/08-memory-management|lesson 08]]'s memory-management territory, and the point here is the header's shape, not the implementation.

## Opaque types: the definition lives in the .c
<!-- bite: f87b1d39-e2c6-48d7-abd3-1e0902b0f400 -->

```c
// stack.c
#include "stack.h"
#include <stdlib.h>

struct Stack {                      // the definition lives HERE only
    int   *data;
    size_t len, cap;
};

Stack *stack_create(size_t cap) { ... }
```

Callers can hold a `Stack *` but cannot touch `s->len` or allocate a `Stack` on the stack — the type is incomplete to them, so its size is unknown. You can change the struct's layout without recompiling a single caller.

This is the C equivalent of a private field, and it's how good C libraries are built (`FILE *` is exactly this pattern). Use it.

## Header hygiene
<!-- bite: 3cca9fa0-3533-4335-b8fc-b614f2a56cff -->

**Self-contained.** A header must compile on its own — include what it needs. If `widget.h` uses `size_t`, it includes `<stddef.h>` itself rather than hoping the caller did. Worked example 4 shows the failure and the fix with real diagnostics.

```bash
echo '#include "widget.h"' > /tmp/t.c && gcc -fsyntax-only -I. /tmp/t.c
```

**Forward-declare to break cycles.** If a header only needs a *pointer* to a type, declare the type instead of including its header:

```c
struct Widget;                       // enough for Widget * — no #include needed
void render(struct Widget *w);
```

This cuts compile times and breaks circular includes, which are otherwise a real problem.

## Header hygiene: include order
<!-- bite: 01ef359d-9420-49e6-881c-d0510a0eb35a -->

**Include order**, by convention: your own header first (so it's proven self-contained), then other project headers, then system headers.

```c
#include "parser.h"      // this file's own header

#include "lexer.h"       // project
#include "util.h"

#include <stdio.h>       // system
#include <stdlib.h>
```

## Why later languages abandoned this
<!-- bite: 6f9109a2-c30b-443f-a73d-865d3859c346 -->

Every modern language replaced headers with **modules**, because the textual-inclusion model has real costs:

- **Compile time.** A header included by 200 files is parsed 200 times. `#include <stdio.h>` alone expands to hundreds of lines on the recording machine (564 lines of `main.i` for an eight-line source, [[languages/04-c/02-the-compilation-model|lesson 02]]) — tens of thousands once everything it pulls in is counted in bigger programmes.
- **The declaration must be maintained twice** — in the header and the `.c` — and nothing forces them to agree unless you include your own header.
- **Order-dependence.** `#include` is text substitution, so macros defined earlier affect files included later.
- **No real encapsulation** without the opaque-pointer trick.

## Why later languages abandoned this: what replaced it
<!-- bite: 87aecf36-8a57-440c-a137-35e216bf8083 -->

[[languages/03-rust/16-modules-cargo-and-testing|Rust's modules]], [[languages/02-go/12-modules-and-project-layout|Go's packages]] and Java's imports all solve this by making the compiler read the *definition* rather than pasting text. C++20 finally added modules; adoption is slow, and headers remain everywhere.

Understanding headers isn't legacy trivia — it's what makes C, C++, and every FFI boundary comprehensible.

## Worked example 1: the implicit declaration, seen failing
<!-- bite: 8a85ff9b-17aa-40ec-a33a-c7e13c34f1ca -->

Save as `nodecl.c` in `menu/`. This is the Step 3 `main` with the `prices.h` include removed — an **intentional failure**, real gcc 16 output trimmed. Older C would guess; gcc 16 with `-std=c17` refuses:

```c
#include <stdio.h>
int main(void) {
    printf("%d\n", jollof_price_cents());
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -c nodecl.c -o nodecl.o
```

```text
nodecl.c:3:20: error: implicit declaration of function ‘jollof_price_cents’ [-Wimplicit-function-declaration]
```

## Worked example 1: the fix is the header
<!-- bite: 751c50fa-0d72-45d1-bbec-503ebaf9f1ae -->

One operation changes: add the declaration back as an include. `prices.h` already contains `int jollof_price_cents(void);`, so `#include "prices.h"` at the top of `nodecl.c` gives the compiler the prototype it demanded, and the same source compiles clean under `-std=c17 -Wall -Wextra` — that is Step 3's `main.c`, run above. The error named its own fix location: not the call, not the definition in `prices.c`, but the missing declaration in this translation unit.

**Done when** you can delete the include from your `main.c`, reproduce the error, and say which line fixes it before you put the line back.

## Worked example 2: two definitions, one linker error
<!-- bite: 77fe5c7a-46a0-4cdb-a47f-d512d307aa0a -->

Save as three fragments in a scratch folder — `square_a.c` and `square_b.c` each holding the single line `int square(int x) { return x * x; }`, plus a `square_main.c` that declares `int square(int x);` and prints `square(5)`. An **intentional failure** at the link step:

```bash
gcc -std=c17 -Wall -Wextra -c square_a.c square_b.c square_main.c
gcc square_a.o square_b.o square_main.o -o square_app
```

```text
/usr/bin/ld.bfd: square_b.o: in function `square':
square_b.c:(.text+0x0): multiple definition of `square'; square_a.o:square_a.c:(.text+0x0): first defined here
collect2: error: ld returned 1 exit status
```

## Worked example 2: the trace
<!-- bite: 26f30293-68b1-4af6-bfac-0aa991c7c588 -->

One change at a time: each `.c` compiled alone without a complaint, because a definition is perfectly legal inside its own translation unit. The collision exists only when both object files meet at the link, and the linker — the one stage that sees both — reports both locations and refuses. Delete either definition (keep one in a single `.c`, declare it in a header for the callers) and the same three commands link and print $25$. The declaration in `square_main.c` was never the problem; declarations may repeat freely. Definitions may not.

## Worked example 3: the unguarded header, included twice
<!-- bite: 1d2a28eb-5d71-4363-b330-b4659557e21f -->

`point_bad.h` holds one line, `struct Point { int x; int y; };`, and `point_bad.c` includes it twice (directly, as indirect inclusion would). **Intentional failure**, real output trimmed:

```c
#include <stdio.h>
#include "point_bad.h"
#include "point_bad.h"
int main(void) { struct Point p = {1, 2}; printf("%d %d\n", p.x, p.y); return 0; }
```

```bash
gcc -std=c17 -Wall -Wextra point_bad.c -o point_bad
```

```text
In file included from point_bad.c:3:
point_bad.h:1:8: error: redefinition of ‘struct Point’
In file included from point_bad.c:2:
point_bad.h:1:8: note: originally defined here
```

## Worked example 3: guarded, it runs
<!-- bite: 4289657e-5dd6-446e-a62d-8383baf8e8f1 -->

Wrap the header: `point_good.h` is `#ifndef MENU_POINT_H` / `#define MENU_POINT_H` / the same struct line / `#endif`, and `point_good.c` is the same programme including it twice. The second inclusion expands to nothing, the struct is defined once, and the run printed `1 2`. One operation changed between the two versions — the guard lines — and that is the whole difference between the error above and a clean compile.

## Worked example 4: a header that is not self-contained
<!-- bite: d525299f-5edb-497c-9141-d2be7d9781bb -->

`widget_bad.h` declares `void widget_show(size_t n);` but never includes the header that defines `size_t`. A test file including only it fails — **intentional failure**, real output trimmed to the error and gcc's own hint:

```bash
printf '%s\n' '#include "widget_bad.h"' > widget_test_bad.c
gcc -std=c17 -Wall -Wextra -fsyntax-only widget_test_bad.c
```

```text
widget_bad.h:1:18: error: unknown type name ‘size_t’
widget_bad.h:1:1: note: ‘size_t’ is defined in header ‘<stddef.h>’; this is probably fixable by adding ‘#include <stddef.h>’
```

## Worked example 4: self-contained, it runs
<!-- bite: ac314936-0256-4c1e-9197-4dd251ff9003 -->

The fixed programme, three files. `widget.h` includes what it uses; `widget.c` defines the function; `widget_main.c` includes only the header and calls it:

```c
// widget.h
#ifndef MENU_WIDGET_H
#define MENU_WIDGET_H
#include <stddef.h>
void widget_show(size_t n);
#endif
```

```c
// widget.c
#include "widget.h"
#include <stdio.h>
void widget_show(size_t n) { printf("widgets: %zu\n", n); }
```

```c
// widget_main.c
#include "widget.h"
int main(void) { widget_show(3); return 0; }
```

```bash
printf '%s\n' '#include "widget.h"' > widget_test.c
gcc -std=c17 -Wall -Wextra -I. -fsyntax-only widget_test.c
gcc -std=c17 -Wall -Wextra widget.c widget_main.c -o widget_app && ./widget_app
```

The syntax-only check passed silently (exit $0$) and the run printed `widgets: 3`.

## The C in this lesson
<!-- bite: 09866400-1629-43e2-83bb-993d63af65a2 -->

1. **Declarations repeat, definitions do not**: prototypes and `extern` declarations may appear in every translation unit; a function body or variable storage exists exactly once, and the linker enforces the count.
2. **Include your own header in your `.c` file**: the one habit that makes the compiler compare declaration against definition and catch drift itself.
3. **Guards, or `#pragma once`**: a header included twice must expand once — the guard form is what you will read everywhere, the pragma is what you may write.
4. **Self-contained headers**: a header includes everything its own declarations need, proven by compiling a file that includes only it.
5. **`static` for privacy**: file-scope `static` keeps a helper out of the global symbol table — C's only encapsulation, opted into by hand.

## Common pitfalls and traps
<!-- bite: 75664ed9-0ed1-41a9-8971-4db4c99dd41c -->

1. **Calling a function without its prototype.** Pre-C99 compilers guessed; gcc 16 with `-std=c17` errors with `implicit declaration`. The fix is the header include, never a guess at the call site.
2. **Defining a function or variable in a header.** Every including file gets its own copy, and the linker reports `multiple definition`. Declare in the header, define once in a `.c`.
3. **Forgetting `extern` on a shared variable.** `int g_verbose = 0;` in a header is a definition per file; `extern int g_verbose;` is the declaration that lets one `.c` file own the storage.
4. **Not including your own header in your `.c`.** Then nothing compares the header's promise to the file's definition, and a lying header corrupts calls silently.
5. **Unguarded headers.** Indirect double inclusion redefines structs and typedefs; guard every header, or use `#pragma once`.
## Common pitfalls and traps: continued
<!-- bite: e9fa00b2-9628-4bbc-8113-a4e172527b0e -->

6. **A header that needs types it does not include.** `size_t` without `<stddef.h>` fails the moment a file includes your header first. Self-contained means self-contained.
7. **Forcing your `.c`'s includes on every caller.** An `#include` your header does not itself need is a dependency you have billed to everyone.
8. **Leaving helpers non-`static`.** A public-by-default helper pollutes the linker namespace and can collide with another file's helper of the same name. Mark it `static` unless the header promises it.

## Check your understanding
<!-- bite: 492af576-4305-4aba-9653-b8ee2427395f -->

Try each one before you open the answer.

1. <!-- q: mcq id="038f1f99" -->
   What is a translation unit?

   - [x] One `.c` file after preprocessing — its includes pasted in — which is all the compiler sees in one run
   - [ ] The whole project folder, compiled at once
   - [ ] The linker output after all files are joined

   <details><summary>Answer</summary>

   One `.c` file after preprocessing. The compiler compiles translation units one at a time and sees nothing else — every header rule in this lesson follows from that.

   </details>

2. <!-- q: exact id="a2b93bcb" answer="once" -->
   How many times may a function definition appear across a whole programme? Type the word.

   <details><summary>Answer</summary>

   Once. Declarations may appear many times; definitions exactly once, or the linker reports a multiple definition.

   </details>

3. <!-- q: gap id="bd923b80" answers="extern" -->
   The header line `___ int g_verbose;` declares a shared variable without defining it; one `.c` file then holds `int g_verbose = 0;`.

   <details><summary>Answer</summary>

   `extern`. Without it, the header line defines the variable in every file that includes it.

   </details>

4. <!-- q: mcq id="43c2d604" -->
   `nm prices.o` listed `total_of` as lowercase `t` while the price functions were uppercase `T`. Why?

   - [ ] `t` means the function is a deliberate crash demo
   - [x] `total_of` has internal linkage — it is `static`, so the symbol is local to that one file
   - [ ] `t` means the function was declared in a header

   <details><summary>Answer</summary>

   Internal linkage. Uppercase `T` is a global defined symbol the linker can resolve from other files; lowercase `t` is defined here but invisible elsewhere, which is exactly what `static` at file scope asks for.

   </details>

5. <!-- q: open id="abb62b7d" -->
   Why must a `.c` file `#include` its own header?

   <details><summary>Answer</summary>

   Model answer: it makes the compiler compare the header's declarations against the file's definitions in the same translation unit. If the header drifts from the definitions, compilation fails with conflicting types — instead of a lying prototype corrupting calls at run time.

   </details>

6. <!-- q: exact id="1c3bc341" answer="stddef.h" -->
   A header declares a function taking `size_t` and fails to compile on its own. Type the header it should include itself.

   <details><summary>Answer</summary>

   `stddef.h`. A header must be self-contained: include what its own declarations use, rather than hoping the caller included it first.

   </details>

## Check your understanding: worked problems
<!-- bite: 46599107-5060-4f02-bc1f-0d86b9eb1205 -->

1. <!-- q: exact id="19ae608a" answer="7300" -->
   The menu prices are jollof $3000$, rice $2500$ and beans $1800$ cents, summed by `menu_total_cents`. Type the total in cents.

   <details><summary>Answer</summary>

   $7300$. One addition at a time: $3000 + 2500 = 5500$, then $5500 + 1800 = 7300$. That is the number the linked programme printed.

   </details>

2. <!-- q: exact id="33933e6a" answer="2" -->
   `main.c` includes `common.h`, and `prices.h` also includes `common.h`. How many times does `common.h`'s struct definition enter the translation unit, if `common.h` has an include guard? Type the number.

   <details><summary>Answer</summary>

   $1$. The guard defines its macro on the first inclusion; the second inclusion — direct or indirect — expands to nothing.

   </details>

3. <!-- q: exact id="5d2199b5" answer="prices.c" -->
   `main.o` needs `jollof_price_cents` and the symbol is marked `U` there. Type the `.c` file that must define it exactly once for the link to succeed.

   <details><summary>Answer</summary>

   `prices.c`. It includes `prices.h`, matching the declaration in `main.o` against its own definition, and its object file carries the symbol as `T`.

   </details>

4. <!-- q: open id="e18149f1" -->
   A header declares `double square(double x);` but the `.c` file defines `int square(int x)`, and the `.c` file does include its header. What happens at compile time, and which stage reports it?

   <details><summary>Answer</summary>

   Model answer: compilation of that `.c` file fails with `error: conflicting types for 'square'` — the compile stage, because including its own header put both statements in one translation unit where the compiler can compare them. The linker never sees the mismatch; it only matches names.

   </details>

## Practice — independent task
<!-- bite: 9c59e02c-e49c-46a0-aa96-80a4db03106c -->

In `menu/`:

1. Add a fourth dish: declare `int suya_price_cents(void);` in `prices.h`, define it in `prices.c` returning $3500$, call it from `main.c`, and recompute the total through a second `total_of` call. Predict the total line before running.
2. Delete the `#include "prices.h"` line from `main.c`, rebuild, and confirm the error names the first call. Put the line back.
3. Run `nm` on both object files and write, beside each of the now five public functions, whether it is `T` or `U` in each file.
4. Make a copy of `prices.h` as `prices_bad.h` with the guard lines removed, include it twice in a scratch file, and reproduce the redefinition error — then delete the scratch files.

**Done when** the four-dish programme links from two object files and prints your predicted total, the missing-include error was reproduced and named before fixing, the `nm` table matches both files, and the scratch failure files are gone.

## Your project so far
<!-- bite: 57b7d070-ae92-4faf-8e3c-a9bd1c168f71 -->

```text
menu/
├── main.c                  ← lesson 03: calls the four price functions through prices.h
├── prices.h                ← lesson 03: guarded declarations of the four price functions — the interface
└── prices.c                ← lesson 03: definitions, exactly once each; static helper total_of stays private
```

The `.o` files and the `menu` binary are build output from The pattern commands, regenerated on each build.

## Tradeoffs, limits and extensions
<!-- bite: bcb1ad40-d76b-47a6-9453-ba1976e9b3fe -->

Headers buy separate compilation — fast rebuilds, and a compiler that can check every call — at the price of textual inclusion: the same declarations parsed into every translation unit, maintained twice, with no enforcement unless each `.c` includes its own header. The opaque-type pattern shows how far the discipline can be pushed, and also its limit: privacy here is a convention the compiler enforces only until someone includes the `.c` file's contents by hand. Build systems that automate the compile-each-file, link-last dance belong to [[languages/04-c/13-build-systems|lesson 13]]; until then the two `gcc -c` commands and one link command are the whole machinery, written out so the seams stay visible.

## Before moving on
<!-- bite: 462fceb5-62cb-4dc2-91b1-4fe0111e7fdd -->

The programme now lives in two translation units joined by a header, and you have seen each failure the split can produce: the missing declaration, the double definition, the lying header caught by its own file, the unguarded double inclusion. But every `#include` so far has been explained as "pasting" — and pasting is done by a separate program that knows no C at all. What that program does with macros, and where its traps are, is the next lesson.

**Next:** [[languages/04-c/04-the-preprocessor|04 — The Preprocessor]]. Text substitution that knows no C: macros, their four traps, conditional compilation, and stringification and pasting, with `gcc -E` evidence.

## Related
<!-- bite: 0448869d-1a3a-42b3-beea-a13ceb67b33c -->

- [[languages/04-c/02-the-compilation-model|The Compilation Model]] — where translation units come from
- [[languages/04-c/04-the-preprocessor|The Preprocessor]] — the text substitution doing all this
- [[languages/04-c/12-modular-c-and-project-structure|Modular C]] — using these tools to structure a real project
- [[languages/03-rust/16-modules-cargo-and-testing|Rust: Modules]] — what replaced headers
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: b6af97a2-a1a6-4e1d-a5fd-b0ae34ba94c5 -->

- **Run-verified:** the complete programme was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only — `prices.c` and `main.c` compiled separately (`nm prices.o`: the four price functions `T`, `total_of` lowercase `t`; `nm main.o`: the four `U` plus `T main`), linked, and printed the four prices with `total: 7300 cents`. Intentional failures quoted from real diagnostics, trimmed and labelled: implicit declaration after removing the header include (an error under gcc 16 `-std=c17`, correcting the older "warning" framing), multiple definition of `square` at link time, conflicting types when a header drifts from its definition, redefinition of `struct Point` from an unguarded double inclusion (the guarded version printing `1 2`), and unknown type name `size_t` in a non-self-contained header (the fixed three-file version passing `-fsyntax-only` and printing `widgets: 3`). The `parser.c`, global-`config` and `stack` listings are labelled fragments, not run programmes. No build system is used; plain `gcc -c` and link commands throughout, build systems being [[languages/04-c/13-build-systems|lesson 13]].
- **Level:** Beginner → Intermediate. **Covers:** Why `.h`/`.c` exists at all, what a header is *for*, and the rules that make multi-file C work.
