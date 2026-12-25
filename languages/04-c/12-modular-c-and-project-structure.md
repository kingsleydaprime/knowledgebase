---
id: 91ab761e-9929-49f7-85f6-fb46ac2359cc
---

# Modular C and Project Structure

**Modular C is splitting a programme into modules, each with a public header promising an interface and a private source file keeping the details.**

## Before you start
<!-- bite: 921bb757-916b-4d73-894d-662c877a22cc -->

You need [[languages/04-c/03-headers-and-the-translation-unit|lesson 03]]'s separate compilation — one `.c` file at a time, symbols defined exactly once — and [[languages/04-c/08-memory-management|lesson 08]]'s heap discipline: `malloc` checked, `realloc` through a temporary, `free` then set the pointer to `NULL`. You should be able to compile the flat `menu/` from [[languages/04-c/11-undefined-behaviour|lesson 11]] by hand and say what its checked total printed. This lesson moves that programme into folders and gives it a second module whose insides nobody else may touch.

After this lesson you will be able to:

1. Lay a C project out as `include/` for the public interface, `src/` for implementation, and `tests/` for plain test programmes — and say which side of that split every file belongs on.
2. Write one module as one `.h` plus one `.c`, with every helper not declared in the header made `static`, and prove the boundary with `nm`.
3. Hide a struct behind an opaque type: callers hold a pointer, cannot touch the fields, and survive a layout change without recompiling.
4. Pick one error-handling convention for a whole project, document it in the header, and clean up through a single `goto cleanup` label.
5. Inject a dependency through a struct of function pointers, override a configuration macro at compile time, and test a module with a plain `main` — knowing exactly when `assert` stops testing anything.

## What modular C and project structure are
<!-- bite: b4f379ac-2503-45b3-b5ce-625d3c08c4b3 -->

[[languages/04-c/11-undefined-behaviour|Lesson 11]]'s `menu/` keeps every promise it makes, in three files sitting flat in one folder: `prices.h`, `prices.c`, `main.c`. That works while the programme is three files. What happens when it is thirty? Every file includes every header, every name shares one global link-time namespace, and nobody can tell from looking at a folder which files are promises to the outside world and which are private workshop notes. Modular C is the set of conventions that answers those three questions before they hurt: this header is the promise, this source file keeps the insides, and anything not promised is `static` and invisible. The conventions are few, they are visible in every well-regarded C codebase — SQLite, Redis, curl, git — and this lesson builds them onto `menu/`, adding a stack module that stores the bills.

## Think of it like this
<!-- bite: fd40ca39-027d-4e68-a507-88a5fbe1ba32 -->

Think of a restaurant. Diners see a menu: dish names and prices, nothing about the kitchen. Recipes, stock levels and the pass are private to the kitchen, and the head chef can reorganise the kitchen completely without reprinting the menu. A diner who walks into the kitchen and moves the pans has broken the arrangement by choice, not by accident — the door between front and back is what keeps normal traffic out.

**Where the analogy stops working.** A real kitchen door can be locked. A C header cannot: nothing in the language stops a caller who has seen the source from defining the struct itself or touching its fields. Opacity in C is a convention held together by `static`, by where the definition lives, and by everybody keeping the house rules. The compiler enforces `static`; it does not enforce the rest.

## Where we stopped
<!-- bite: 35c6ae5b-2cac-4cd4-bf0b-d7550717fcdd -->

`menu/` holds `prices.h`, `prices.c` and `main.c`: bills sorted and receipted through the library in [[languages/04-c/10-the-standard-library|lesson 10]], totals pre-checked and sequenced in [[languages/04-c/11-undefined-behaviour|lesson 11]], $7300$ cents. The header sits beside the sources because it was written for two files, not for a project. This lesson first shows the general layout, then applies it file by file: headers move under `include/menu/`, sources under `src/`, a new `stack` module — opaque struct, private growth helper, `NULL`-safe destroy — joins the programme, and a plain test programme proves the module without any framework.

## Terms used in this lesson
<!-- bite: c008b91e-2d47-458b-9baa-38e99f0f4de8 -->

1. **Module**: One part of a programme that does one job behind one interface. In C a module is a pair of files: a header declaring the interface, and a source file defining it. `stack` is a module; `main` alone is not, because it defines no interface anybody else calls.
2. **Interface**: The declarations in a header that other files are allowed to rely on — function signatures, types, constants, and the documented error convention. Everything a caller may assume lives here, and only here.
3. **Opaque type**: Also called an incomplete type at the call site. A struct declared in a header by name only — `typedef struct Stack Stack;` — with its fields defined solely in the source file. Callers hold pointers to it and cannot see inside.
4. **Internal linkage**: The `static` keyword at file scope. A `static` function or variable is visible only inside its own translation unit, so the linker never sees its name and it can collide with nothing. [[languages/04-c/03-headers-and-the-translation-unit|Lesson 03]] introduced the keyword; here it is the privacy mechanism.
## Terms used in this lesson: continued
<!-- bite: 7eb3ea6c-4da7-4dbd-bb7f-05bac34e5d40 -->

5. **Public symbol**: Any non-`static` name — a function, a type, a constant macro with a module prefix. Every public symbol shares one global namespace at link time, which is why the prefix rule in Naming exists.
6. **Error convention**: The one agreed answer to "how does a failure travel back?" — usually an `int` status with output through a pointer, a sentinel return, or an error enum. A project picks one and writes it in the header.
7. **Configuration macro**: A `#define` with a default in a header, guarded by `#ifndef`, so a build can override it with `-DNAME=value`. `MAX_CONNECTIONS` below is the type specimen.
8. **Plain test programme**: A test file with its own `main`, exercising one module and printing `ok` when nothing failed. No framework, no dependency — the cheapest test that exists, and the one this lesson runs.

## What you get, and what you don't
<!-- bite: 5b5b1729-f1a3-4a7a-875e-351d0d4ec656 -->

**You get:** translation units, `static` for internal linkage, headers for interfaces, and incomplete types for encapsulation.

**You don't get:** namespaces, modules, classes, generics, method syntax, package-level visibility, or any enforcement beyond `static`.

So a well-structured C project is a set of disciplines. The good news is that the disciplines are few, and they're visible in every well-regarded C codebase — SQLite, Redis, curl, git. The rest of this lesson is those disciplines, applied to `menu/` one by one until the folder has a shape a stranger could navigate.

## Layout
<!-- bite: de1e398e-9fe3-4ba7-a3a8-797b5fae62c8 -->

```text
myproject/
├── Makefile
├── include/
│   └── myproject/          ← namespaced directory, so users write
│       ├── stack.h            #include <myproject/stack.h>
│       └── parser.h
├── src/
│   ├── stack.c
│   ├── parser.c
│   ├── internal.h          ← headers NOT part of the public API
│   └── main.c
├── tests/
│   └── test_stack.c
└── third_party/
```

`include/` for the public interface, `src/` for implementation and private headers. If you're building a library, that split is what users see; for an application it still helps by making the internal boundaries visible. The nested `myproject/` directory inside `include/` matters more than it looks: with `-Iinclude` on the compile line, `#include "myproject/stack.h"` and `#include <myproject/stack.h>` both resolve, and the directory prefix is the poor man's namespace — two libraries can each ship a `stack.h` without either one shadowing the other.

## Layout: the menu shape
<!-- bite: 3250d097-3d6f-4d77-ac04-769ec8e4f3f7 -->

Applied to `menu/`, the same shape is smaller. The public headers are the two the programme already has promises in — `prices.h` from [[languages/04-c/05-types-and-integers|lesson 05]] and the new `stack.h` — plus a folder for vendored code that stays empty until a build lesson fills it:

```text
menu/
├── include/
│   └── menu/
│       ├── prices.h
│       └── stack.h
├── src/
│   ├── main.c
│   ├── prices.c
│   └── stack.c
├── tests/
│   └── test_stack.c
└── third_party/
```

**Done when** you can point at `include/menu/stack.h` and say, in one sentence, who is allowed to rely on it (any file that includes it) and who must never see how `Stack` is laid out (everybody outside `src/stack.c`).

## Seeing the menu layout
<!-- bite: 6d362306-4040-4037-842d-d2209b92a0a7 -->

The layout as a picture, with the link-time evidence the module pattern produces — defined symbols in `stack.o`, undefined in `main.o`, and the static helper nowhere at link time:

![The menu project layout: public headers prices h and stack h under include menu, matching prices c and stack c plus main c under src, one test file test stack c under tests, the five stack symbols defined in stack object and undefined in main object at link time with the static helper grow local to stack c only, and the pop order 1800 2500 3000 totalling 7300 cents](images/c-project-layout.svg)

## The module pattern
<!-- bite: 52be11d2-fd63-45ff-a4d9-ee07d51ee254 -->

One module = one `.h` (interface) + one `.c` (implementation). The single most important rule:

> **Everything in the `.c` that isn't declared in the `.h` should be `static`.**

The stack module is the pattern done whole. Its header declares an opaque type and five functions — create, destroy, push, pop, length — and documents the error convention in the signatures themselves: `0` on success, $-1$ on failure, output through a pointer. Include guards make the header safe to include twice; `#pragma once` seen in the wild does the same job on compilers that support it, and the guard form is used here because it needs nothing beyond the preprocessor.

```c
#ifndef MENU_STACK_H
#define MENU_STACK_H

#include <stddef.h>

typedef struct Stack Stack;                  /* opaque: callers can't see inside */

Stack *stack_create(size_t capacity);
void   stack_destroy(Stack *s);
int    stack_push(Stack *s, int value);      /* 0 on success, -1 on failure */
int    stack_pop(Stack *s, int *out);
size_t stack_len(const Stack *s);

#endif
```

## The module pattern: stack.c, the private half
<!-- bite: 18172a7e-717c-4ed0-a934-3f0752c55282 -->

The definition of `struct Stack` lives in exactly one file — this one. So does `grow`, the doubling helper, marked `static` because no header ever promised it to anybody. The source includes its own header first, which proves the header is self-contained: if `stack.h` forgot `<stddef.h>`, this translation unit would fail here, loudly, instead of failing in some stranger's file later.

```c
#include "menu/stack.h"     /* own header first: proves it is self-contained */

#include <stdlib.h>

struct Stack {                    /* the definition lives here, and nowhere else */
    int *data;
    size_t len;
    size_t cap;
};

static int grow(Stack *s) {       /* static: invisible outside this file */
    size_t ncap = s->cap ? s->cap * 2 : 8;
    int *tmp = realloc(s->data, ncap * sizeof *tmp);
    if (!tmp) return -1;
    s->data = tmp;
    s->cap = ncap;
    return 0;
}

Stack *stack_create(size_t capacity) {
    Stack *s = calloc(1, sizeof *s);
    if (!s) return NULL;
    if (capacity) {
        s->data = malloc(capacity * sizeof *s->data);
        if (!s->data) {
            free(s);
            return NULL;
        }
        s->cap = capacity;
    }
    return s;
}

void stack_destroy(Stack *s) {
    if (!s) return;               /* accept NULL, like free() */
    free(s->data);
    free(s);
}

int stack_push(Stack *s, int value) {
    if (!s) return -1;
    if (s->len == s->cap && grow(s) != 0) return -1;
    s->data[s->len] = value;
    s->len++;
    return 0;
}

int stack_pop(Stack *s, int *out) {
    if (!s || !out || s->len == 0) return -1;
    s->len--;
    *out = s->data[s->len];
    return 0;
}

size_t stack_len(const Stack *s) {
    return s ? s->len : 0;
}
```

## The module pattern: what opacity buys
<!-- bite: f6d2db86-f175-4ee7-926c-6b7e81f2bcae -->

What that buys you:

- **Callers cannot touch `s->len`.** The invariant is yours to maintain.
- **You can change the layout** without recompiling callers.
- **`grow` doesn't exist** outside this file — no name collisions at link time, and the compiler can inline it freely.
- **`stack_destroy(NULL)` is safe**, matching `free`'s contract, so cleanup paths stay simple.

`FILE *` is exactly this pattern, which is a good argument that it's idiomatic rather than clever. The standard library's most-used type is an opaque handle for the same reason: the implementation may change its layout between releases and your programme never notices.

The cost: callers must heap-allocate (they can't put a `Stack` on the stack, since the size is unknown), and every access goes through a function call. Where that matters — a small vector type in a hot loop — expose the struct and document the invariants instead. It's a trade, not a law.

## Worked example 1: the link sees the boundary
<!-- bite: ce7b2601-7836-476e-bc67-648b1fea32a9 -->

Save nothing new — compile the two translation units and ask the linker what it can see. `nm` lists the symbols in an object file: `T` for a global defined here, `t` for a local (static) one, `U` for undefined here and promised elsewhere.

```bash
gcc -std=c17 -Wall -Wextra -Iinclude -c src/stack.c -o stack.o
gcc -std=c17 -Wall -Wextra -Iinclude -c src/main.c -o main.o
nm stack.o
nm main.o            # the stack lines, trimmed
```

```text
                 U calloc
                 U free
t grow
                 U malloc
                 U realloc
T stack_create
T stack_destroy
T stack_len
T stack_pop
T stack_push

U stack_create
U stack_destroy
U stack_len
U stack_pop
U stack_push
```

## Worked example 1: the trace
<!-- bite: 448cfd5b-bc26-4bc6-a0b2-062e85104fb6 -->

Read it one class at a time. In `stack.o`: five `T` symbols defined, one local `t` for `grow` — the linker records it in the object but exports nothing, so no other file can collide with the name or call it. In `main.o`: the same five names as `U`, a shopping list the linker must satisfy from other objects, and `grow` is absent from the list entirely. That absence is the privacy mechanism made visible: `static` does not hide code from the compiler, it hides names from the link. The addresses `nm` prints beside each symbol are trimmed here; the letters are the claim, and they are reproduced on any machine that compiles the same two files.

**Done when** you can predict the `nm` letters before running it: five `T` and one `t` in `stack.o`, five `U` and no `grow` in `main.o`.

## Naming
<!-- bite: 3311e6a1-920a-48f1-9b8e-d83863894549 -->

Without namespaces, **prefix everything public** with the module name:

```c
stack_create   stack_push   stack_destroy      /* module_verb */
STACK_MAX_SIZE                                  /* MODULE_CONSTANT */
typedef struct Stack Stack;                     /* ModuleType or module_t */
```

This is why C library APIs read like `pthread_mutex_lock`, `sqlite3_open`, `curl_easy_setopt`. It's verbose and it's the only collision avoidance available — every non-`static` symbol shares one global namespace at link time. Two libraries that both exported a bare `open_list` would fail to link together with a duplicate-symbol error, and the prefix is the whole defence. `menu/`'s own names follow it: the prices are `jollof_price_cents`, never bare `price`, and the stack functions carry `stack_` because `create` and `destroy` alone would collide with the first library that got there first.

## Error handling conventions
<!-- bite: 8e44039a-d456-4c09-8a33-c707fa88e08d -->

C has no exceptions and no `Result`. Pick **one** convention and hold it across the project:

**Return an int status, output via pointer** — the most common, and what POSIX does:

```c
int stack_pop(Stack *s, int *out);          /* 0 = success, negative = error */
```

**Return the value, sentinel on error:**

```c
FILE *fopen(...);                            /* NULL on failure */
ssize_t read(...);                           /* -1 on failure, errno set */
```

**Return an error enum:**

```c
typedef enum { ERR_OK = 0, ERR_NOMEM, ERR_INVALID, ERR_IO } Error;
Error stack_push(Stack *s, int v);
```

The enum version is the most readable at call sites and the easiest to extend. Whichever you choose, **document it in the header** and don't mix conventions within a project. `menu/` follows the first form throughout — `stack_push` and `stack_pop` return $0$ or $-1$, `stack_create` returns `NULL` because it returns a pointer, exactly the two shapes the sentinel row shows. The second and third forms above are fragments of other projects' conventions, shown so the choice is visible; a programme that mixed all three would force every caller to remember three contracts.

## Error handling conventions: goto cleanup, run
<!-- bite: b494c111-e0e1-42e6-a0be-1dde6383e164 -->

And the cleanup discipline from [[languages/04-c/08-memory-management|Memory Management]]: acquire in order, jump to one label, release in reverse. Save as `cleanup_check.c` — a complete programme, so both the success path and the failure path run:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define SIZE 64

static int do_work(FILE *f, char *buf) {
    if (!fgets(buf, SIZE, f)) return -1;
    buf[strcspn(buf, "\n")] = '\0';
    return 0;
}

static int process(const char *path) {
    int rc = -1;
    FILE *f = NULL;
    char *buf = NULL;

    if (!(f = fopen(path, "r"))) goto cleanup;
    if (!(buf = malloc(SIZE))) goto cleanup;
    if (do_work(f, buf) != 0) goto cleanup;
    printf("read: %s\n", buf);
    rc = 0;
cleanup:
    free(buf);
    if (f) fclose(f);
    return rc;
}

int main(void) {
    FILE *f = fopen("orders.txt", "w");
    if (!f) return 1;
    fputs("jollof 3000\n", f);
    fclose(f);
    printf("missing rc=%d\n", process("no-such-file-xyz.txt"));
    printf("present rc=%d\n", process("orders.txt"));
    return 0;
}
```

## Error handling conventions: the trace
<!-- bite: b33c09a8-4a8b-44e1-a0e4-e21521154fea -->

```bash
gcc -std=c17 -Wall -Wextra cleanup_check.c -o cleanup_check && ./cleanup_check
```

```text
missing rc=-1
read: jollof 3000
present rc=0
```

One path per line. The missing file jumps to `cleanup` with `f` still `NULL` (the `fclose` guard earns its place) and `buf` never allocated (`free(NULL)` is safe) — the label tolerates every prefix of the acquisition sequence, which is the entire point. **Done when** you can name, for each of the three `goto`s, which resources the label will and will not release.

## Interfaces via function pointers
<!-- bite: f00fc8ed-bdba-45bd-aae8-8cde1305394e -->

C's polymorphism, from [[languages/04-c/06-pointers|Pointers]] — a struct of function pointers is a vtable:

```c
typedef struct Logger {
    void *ctx;
    void (*write)(void *ctx, const char *msg);
    void (*close)(void *ctx);
} Logger;

void log_info(const Logger *l, const char *msg) {
    l->write(l->ctx, msg);
}
```

The `void *ctx` carries the implementation's own state. This is how you'd inject a dependency in C, and it's the same shape as a [[languages/03-rust/09-traits|`dyn Trait`]] or a Go interface — you're just writing the vtable by hand.

## Interfaces via function pointers: the logger, run
<!-- bite: 456a0a9e-8737-4513-8d5e-b02e33f49a77 -->

Worked example: the logger above, completed. Save as `logger_check.c`. The concrete logger appends each message to a fixed buffer carried in `ctx`; the caller of `log_info` cannot tell whether the bytes land in memory, a file, or nowhere, and that indifference is dependency injection.

```c
#include <stddef.h>
#include <stdio.h>
#include <string.h>

typedef struct Logger {
    void *ctx;
    void (*write)(void *ctx, const char *msg);
    void (*close)(void *ctx);
} Logger;

static void buffer_write(void *ctx, const char *msg) {
    char *buf = (char *)ctx;
    size_t len = strlen(buf);
    size_t room = 63 - len;
    size_t n = strlen(msg);
    if (n > room) n = room;
    memcpy(buf + len, msg, n);
    buf[len + n] = '\0';
}

static void buffer_close(void *ctx) {
    (void)ctx;
}

static void log_info(const Logger *l, const char *msg) {
    l->write(l->ctx, msg);
}

int main(void) {
    char buf[64] = "";
    Logger logger = {buf, buffer_write, buffer_close};
    log_info(&logger, "beans");
    log_info(&logger, " ready");
    logger.close(logger.ctx);
    printf("buffer: %s\n", buf);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra logger_check.c -o logger_check && ./logger_check
```

```text
buffer: beans ready
```

## Configuration and compile-time options
<!-- bite: 950078d2-40b5-475d-9269-0c14476c7e85 -->

```c
/* config.h */
#ifndef MAX_CONNECTIONS
#define MAX_CONNECTIONS 1024
#endif
```

The `#ifndef` guard lets the build override it: `gcc -DMAX_CONNECTIONS=4096`. Platform variation belongs in a thin platform layer, not scattered through the code:

```c
/* platform.h — one interface (fragment) */
int platform_mkdir(const char *path);

/* platform_posix.c / platform_win32.c — the #ifdefs live here, or the build picks a file */
```

The platform fragment is labelled fragment: only the POSIX side exists on the recording machine, so no Windows file is compiled or claimed here. The configuration half, though, runs whole.

## Configuration and compile-time options: the override, run
<!-- bite: ec848ec7-9eba-41ba-83a4-d6538cbccc6f -->

Save as `config_check.c`:

```c
#include <stdio.h>

#ifndef MAX_CONNECTIONS
#define MAX_CONNECTIONS 1024
#endif

int main(void) {
    printf("max connections %d\n", MAX_CONNECTIONS);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra config_check.c -o config_default && ./config_default
gcc -std=c17 -Wall -Wextra -DMAX_CONNECTIONS=4096 config_check.c -o config_big && ./config_big
```

```text
max connections 1024
max connections 4096
```

The guard is the whole mechanism: the command-line definition lands before the header is read, so the default never fires. **Done when** you can say which value a build with `-DMAX_CONNECTIONS=4096` prints and why the `#ifndef` — not the `#define` — is the part that makes it true.

## Testing
<!-- bite: 2c903b3f-f66b-4ea5-8390-74ab6dfb1656 -->

There's no built-in test framework. Options, in increasing weight:

**A plain `main` per test file** — no dependency at all. This is `tests/test_stack.c`, complete, exercising the stack module built above:

```c
#include "menu/stack.h"

#include <assert.h>
#include <stdio.h>

static void test_push_pop(void) {
    Stack *s = stack_create(4);
    assert(s);
    assert(stack_push(s, 42) == 0);
    assert(stack_push(s, 7) == 0);
    assert(stack_len(s) == 2);
    int v = 0;
    assert(stack_pop(s, &v) == 0 && v == 7);
    assert(stack_pop(s, &v) == 0 && v == 42);
    assert(stack_pop(s, &v) == -1);
    stack_destroy(s);
    stack_destroy(NULL);
}

int main(void) {
    test_push_pop();
    puts("ok");
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -Iinclude tests/test_stack.c stack.o -o test_stack && ./test_stack
```

```text
ok
```

## Testing: when assert disappears
<!-- bite: c3169c52-f6d7-4d6c-bad1-63c5b8424979 -->

Note `assert` disappears under `-DNDEBUG` — build tests without it, or use your own always-on check macro. The disappearance is not theoretical; it was run on this exact file. Compiled with `-DNDEBUG`, every `assert` in `test_push_pop` vanishes, the compiler warns (trimmed):

```text
warning: unused variable ‘v’ [-Wunused-variable]
ok
```

The test still prints `ok` and tests nothing: `$v$` is now written by `stack_pop` and read by no surviving check, so the emptiness it exercised is gone. A test binary built for release silently becomes a programme that creates a stack and destroys it. The rule follows: test builds never define `NDEBUG`, and anything correctness-critical that must survive every build writes its own always-on check instead of leaning on `assert`.

## Testing: frameworks and sanitizers, labelled
<!-- bite: 950adca9-bc26-4d3b-a60f-e99442f2ad32 -->

**A small framework** — Unity, greatest, µnit, criterion. Header-only ones cost nothing to adopt. None is run here: adopting one is a dependency decision, and the plain `main` above already covers what this module needs.

**Always run the test suite under sanitizers**, since that's where the real bugs are:

```make
test: CFLAGS += -fsanitize=address,undefined -g
test: $(TESTS)
	./run_tests
```

That Makefile pair is a **labelled fragment**: sanitizer builds do not link on the recording machine (the debugging lesson quotes the real linker failure), so no sanitizer test run is claimed anywhere in this subject yet. The plain test above is the run that exists.

## Practical rules
<!-- bite: 26fe4bae-7777-466e-99bc-d76dec6797b9 -->

1. **One module = one `.h` + one `.c`.**
2. **`static` everything not in the header.**
3. **Opaque structs for anything with invariants.**
4. **Prefix all public symbols** with the module name.
5. **Include your own header first** in the `.c`.
6. **One error convention per project**, documented.
7. **Pair every `create` with a `destroy`**, and make `destroy(NULL)` safe.
8. **Forward-declare instead of including** where a pointer will do.
9. **Tests under ASan/UBSan**, in CI — on a machine whose sanitizer libraries link; here the plain tests run and the sanitizer target stays a labelled fragment until one does.

Forward-declaring (rule 8) is the `typedef struct Stack Stack;` line itself: `main.c` needs only a pointer-sized promise, so the header stays light and the layout stays private.

## Step 1: move menu into include and src
<!-- bite: 7e01ecb0-bd77-431c-84f1-f1557a300c71 -->

Create `include/menu/`, `src/`, `tests/` and `third_party/` inside `menu/`. Move `prices.h` to `include/menu/prices.h` and `prices.c`, `main.c` to `src/`. Where either source included `"prices.h"`, it now includes `"menu/prices.h"`, and every compile gains `-Iinclude`. The old flat files leave the kept tree once the moved programme prints the lesson-10 total again:

```bash
gcc -std=c17 -Wall -Wextra -Iinclude -c src/prices.c -o prices.o
gcc -std=c17 -Wall -Wextra -Iinclude -c src/main.c -o main.o
gcc main.o prices.o -o menu && ./menu
```

**Done when** the folder holds no flat copies, the total is still $7300$ cents, and you can say which word — `menu/` in the include path — carries the namespace.

## Step 2: add the stack module
<!-- bite: a3e226ba-02e1-4f94-9fb4-176afda8854f -->

Write `include/menu/stack.h` and `src/stack.c` exactly as printed above, then `tests/test_stack.c`. Compile the module alone, run the test, and check the boundary with `nm` from worked example 1.

**Done when** the test prints `ok`, `nm stack.o` shows five `T` symbols and `t grow`, and `stack_pop` on an empty stack returns $-1$ without touching the output value.

## Step 3: main uses the stack
<!-- bite: 4a2c43a0-953e-4a7e-8b2e-582a45b50ec0 -->

Replace `src/main.c` with the programme below: the three bills go onto a stack, come back off in reverse, and the stacked total must agree with the library total — two independent paths to $7300$.

## The menu programme now stacks its bills
<!-- bite: 7a5ec333-13cd-404d-929b-4566809fe2ee -->

```c
#include "menu/prices.h"
#include "menu/stack.h"

#include <inttypes.h>
#include <stdio.h>

int main(void) {
    int32_t bills[3] = {jollof_price_cents(), rice_price_cents(), beans_price_cents()};

    Stack *s = stack_create(0);
    if (!s) return 1;
    for (size_t i = 0; i < 3; i++) {
        if (stack_push(s, (int)bills[i]) != 0) {
            stack_destroy(s);
            return 1;
        }
    }
    printf("pushed 3 bills, len=%zu\n", stack_len(s));

    int64_t total = 0;
    int v = 0;
    while (stack_pop(s, &v) == 0) {
        printf("popped %d\n", v);
        total += v;
    }
    printf("stack total %" PRId64 " cents\n", total);
    printf("library total %" PRId64 " cents\n", menu_total_cents());
    stack_destroy(s);
    stack_destroy(NULL);
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -Iinclude -c src/prices.c -o prices.o
gcc -std=c17 -Wall -Wextra -Iinclude -c src/stack.c -o stack.o
gcc -std=c17 -Wall -Wextra -Iinclude -c src/main.c -o main.o
gcc main.o prices.o stack.o -o menu && ./menu
```

```text
pushed 3 bills, len=3
popped 1800
popped 2500
popped 3000
stack total 7300 cents
library total 7300 cents
```

**Done when** all six lines match and you can say why `1800` pops first: the stack returns the most recently pushed bill, so the pop order is the push order reversed.

## The C in this lesson
<!-- bite: a0b7b2ba-d0e9-423f-8914-26c1112d4855 -->

1. **Modules are conventions, not language features**: one `.h` promises, one `.c` keeps, `static` hides everything unpromised — `nm` showed five `T` symbols, one local `t grow`, and no `grow` in `main.o` at all.
2. **Opacity**: `struct Stack` is defined only in `stack.c`; callers hold a pointer, cannot touch `len`, and survive layout changes. The trade is heap allocation and a function call per access — `FILE *` pays it too.
3. **Naming**: one global link-time namespace, so public symbols carry the module prefix — `stack_push`, `jollof_price_cents`, `pthread_mutex_lock`.
4. **Errors**: pick one convention, document it, hold it — `menu/` uses $0$/$-1$ status with output through a pointer, and one `goto cleanup` label releases whatever a prefix of the acquisitions owns.
5. **Testing**: a plain `main` prints `ok` with no dependency; under `-DNDEBUG` its `assert`s vanish (run, with the unused-variable warning) and it tests nothing, so test builds never define `NDEBUG`.

## Common pitfalls and traps
<!-- bite: d65a031c-b9c1-42ac-a981-b8aeea78f054 -->

1. **Defining the struct in the header.** The moment `struct Stack { ... }` moves into `stack.h`, every caller can touch `len`, stack-allocate the type, and break when the layout changes. Opacity is lost in one paste.
2. **Forgetting `static` on a helper.** `grow` without `static` becomes a global `T` symbol: two modules with a `grow` each fail to link together, and any file may call your private helper by accident.
3. **Not including your own header first.** A header that forgets `<stddef.h>` compiles fine in the files that happen to include it first and breaks in the next one. Self-contained means the `.c` proves it.
4. **Shipping tests built with `-DNDEBUG`.** Run on this machine: the test printed `ok` while checking nothing. Release flags in a test build are a silent deletion of the test.
5. **A `destroy` that rejects `NULL`.** Cleanup labels run on partial prefixes, so `destroy(NULL)` must be a no-op — matching `free` — or every early-exit path needs its own guard.
6. **Mixing error conventions.** A caller who must remember whether this function returns $-1$, `NULL`, or an enum is a caller who will eventually check the wrong one.

## Check your understanding
<!-- bite: 1b11429a-f4e4-4aa4-8197-c475d068b41c -->

Try each one before you open the answer.

1. <!-- q: mcq id="01c69dd6" -->
   Running `nm main.o` for the menu programme, which lines must appear for the stack functions?

   - [ ] `T stack_create`, `T stack_push` — defined in main.o
   - [x] `U stack_create`, `U stack_push` — undefined here, defined in stack.o
   - [ ] `t stack_create` — local to main.o

   <details><summary>Answer</summary>

   Undefined in `main.o`, defined `T` in `stack.o`. The linker satisfies `main.o`'s shopping list from `stack.o`; `grow` never appears in `main.o` because `static` kept its name local to `stack.c`.

   </details>

2. <!-- q: exact id="0c2041d5" answer="7300" -->
   Bills $3000$, $2500$ and $1800$ cents are pushed in that order onto an empty stack, then popped until empty and summed. Type the total in cents.

   <details><summary>Answer</summary>

   $7300$: the pops run $1800$, $2500$, $3000$, and $1800 + 2500 + 3000 = 7300$ — the same total the library path computes, which is why the programme prints both.

   </details>

3. <!-- q: gap id="16a35923" answers="first" -->
   In `stack.c`, the line `#include "menu/stack.h"` comes ___ among the includes, so a header that forgot `<stddef.h>` fails in its own module first.

   <details><summary>Answer</summary>

   First. Own header first proves the header is self-contained before any system header can paper over its omissions.

   </details>

4. <!-- q: open id="1b4b94f7" -->
   A caller writes `s->len = 0;` on a `Stack *` from `stack_create`. Why does that line fail to compile — and what would have to change for it to compile?

   <details><summary>Answer</summary>

   Model answer: `stack.h` declares only `typedef struct Stack Stack;` with no fields, so the type is incomplete at the call site and `s->len` names a member that does not exist there. The line compiles only if the struct definition moves into the header — which is exactly the move that destroys opacity, letting every caller break the length invariant.

   </details>

5. <!-- q: mcq id="1d3a5d65" -->
   `stack_pop` needs to hand back a value and also report failure. Which convention does the header document?

   - [x] `int` status ($0$ success, $-1$ failure), output through the `int *out` pointer
   - [ ] It returns the value, or $0$ on failure
   - [ ] It returns an `Error` enum

   <details><summary>Answer</summary>

   The first. One convention per project: `menu/` uses $0$/$-1$ status with output through a pointer everywhere, and `stack_pop` additionally refuses empty stacks, null stack, and null output with the same $-1$.

   </details>

6. <!-- q: exact id="1e7cdc06" answer="t" -->
   In the trimmed `nm stack.o` output of worked example 1, type the single letter marking the static helper `grow`.

   <details><summary>Answer</summary>

   `t` — lowercase for a local symbol. The five exported functions are uppercase `T`, and that one letter is the whole `static` mechanism at link time.

   </details>

## Check your understanding: worked problems
<!-- bite: 78613f1b-a4c7-40f5-92e5-02dc2b947826 -->

1. <!-- q: exact id="2a8f76c7" answer="8" -->
   `stack_create(0)` allocates no array. The first `stack_push` calls the growth helper, which doubles capacity or starts at $8$ when it is $0$. Type the capacity after one push.

   <details><summary>Answer</summary>

   $8$: $s->cap$ is $0$, so the helper takes the `: 8` branch, reallocates to $8$ elements, and the push then stores into slot $0$.

   </details>

2. <!-- q: exact id="29e85c85" answer="16" -->
   The same stack now holds $8$ bills with capacity $8$. A ninth push grows it again, doubling. Type the new capacity.

   <details><summary>Answer</summary>

   $16$: one element past capacity triggers `ncap = s->cap * 2`, giving $8 \times 2 = 16$, and `realloc` through the temporary keeps the old block if the grow fails.

   </details>

3. <!-- q: gap id="32f34646" answers="4096" -->
   A build compiles `config_check.c` with `-DMAX_CONNECTIONS=4096`. The printed line ends with the number ___, because the command-line define lands before the header's `#ifndef` guard is read.

   <details><summary>Answer</summary>

   $4096$ cents-free units: the guard sees the macro already defined and the default `1024` never fires — the recorded run printed $1024$ without the flag and $4096$ with it.

   </details>

4. <!-- q: open id="35d562f1" -->
   A new module `queue` needs `queue_create`, `queue_push` and a private helper `wake`. List the naming and `static` decisions, and where the struct definition goes.

   <details><summary>Answer</summary>

   Model answer: `queue_create` and `queue_push` are public, so they carry the `queue_` prefix and are declared in `queue.h`; `wake` is declared in no header and defined `static` in `queue.c`, so it stays a local `t` symbol. The struct definition lives only in `queue.c` behind `typedef struct Queue Queue;` in the header — callers hold pointers and cannot touch the fields.

   </details>

## Practice — independent task
<!-- bite: 5e0605af-a684-46c0-b35f-ef402f437a48 -->

In your own copy of `menu/` and a scratch folder:

1. Move one flat two-file toy programme of yours into `include/<name>/` and `src/`, updating includes, and compile it with `-Iinclude` until it runs.
2. Extend `test_stack.c`: pop from an empty stack and assert $-1$ with the output variable unchanged, then push $9$ values and assert the capacity-doubling path leaves `stack_len` at $9$.
3. Rebuild `test_stack.c` with `-DNDEBUG`, record the warning and the still-`ok` output, and write the one-sentence rule your project will keep about test flags.
4. Compile `config_check.c` with your own override value and record both printed lines.

**Done when** the moved programme runs from the new layout, the extended test prints `ok` without `-DNDEBUG` and warns under it, and both configuration lines match your predictions made before running.

## Your project so far
<!-- bite: 99a4a01a-ad52-4706-9a71-f36ad2cb6954 -->

```text
menu/
├── include/
│   └── menu/
│       ├── prices.h          ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
│       └── stack.h           ← lesson 12: opaque Stack with the five stack functions
├── src/
│   ├── main.c                ← lesson 12: bills pushed, popped 1800 2500 3000, both totals 7300
│   ├── prices.c              ← lesson 05: definitions at exact widths; static helper total_of in int64_t
│   └── stack.c               ← lesson 12: struct Stack defined here only; static grow doubles from 8
├── tests/
│   └── test_stack.c          ← lesson 12: plain main, assert-driven, prints ok
└── third_party/              ← empty: vendored code lands here when a build needs it
```

The standalone checks (`logger_check.c`, `config_check.c`, `cleanup_check.c`) are scratch experiments proving one convention each, and are not part of the kept programme. How the kept files get compiled without hand-typed commands is the next lesson's ground.

## Tradeoffs, limits and extensions
<!-- bite: 8c445634-b617-49ee-b0ca-e1c5c262b371 -->

Opacity buys a changeable layout and a private invariant, and charges heap allocation plus a call per access — worth it for `Stack` and `FILE`, wrong for a tiny hot-loop vector, which should expose its struct and document the invariants instead. Every boundary here is convention: `static` is enforced, prefixes and privacy are not, and a determined caller can always read the source and define the struct themselves. The platform layer and the sanitizer test target are labelled fragments — the Windows side is never compiled here, and sanitizer builds do not link on the recording machine — so privacy across platforms and sanitizer-clean tests remain promises this subject has not yet kept. Concurrency (threads), signals, embedded targets, and newer language revisions remain named gaps, exactly as the subject has always named them.

## Before moving on
<!-- bite: 6fe864f9-8fe3-4da0-9234-efa4a0f27aa9 -->

`menu/` now has a shape a stranger can navigate: promises under `include/menu/`, insides under `src/`, tests under `tests/`, and a module whose private helper the linker has never heard of. Hand-compiling four translation units is already tedious, and telling Make which of them a header change rebuilds is the problem waiting next.

**Next:** [[languages/04-c/13-build-systems|13 — Build Systems]]. Make learns the header dependencies, CMake generates the same build out of source, and the layout gains a real build.

## Related
<!-- bite: 84f64070-7dab-40d2-a010-18bf042816c5 -->

- [[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]] — the mechanism behind all of this
- [[languages/04-c/13-build-systems|Build Systems]] — compiling the layout above
- [[languages/04-c/08-memory-management|Memory Management]] — ownership discipline
- [[backend/04-structuring-a-backend/index|Structuring a Backend]] — the same ideas, with language support
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 74079812-13e9-478a-900e-6eb732f46bc4 -->

- **Run-verified:** every complete programme here was compiled with `-std=c17 -Wall -Wextra` and run on the recording machine with `gcc (GCC) 16.2.1 20261029 (Red Hat 16.2.1-3)`, standard library only — the stacked `menu/` (pushed $3$, popped $1800$ $2500$ $3000$, both totals $7300$), `test_stack.c` (prints `ok`; under `-DNDEBUG` prints `ok` with the `-Wunused-variable` warning quoted trimmed), `logger_check.c` (`buffer: beans ready`), `config_check.c` ($1024$ default, $4096$ under `-DMAX_CONNECTIONS=4096`), and `cleanup_check.c` (missing $rc=-1$, present $rc=0$). Worked example 1's `nm` letters were read from the objects the printed commands produce, addresses trimmed.
- **Corrections to the source material, verified by running it:** the source's `stack.c` fragment was completed with the `stack_push`/`stack_pop`/`stack_len` definitions it omitted, and the headers here use include guards to match the files that actually compiled (the source showed `#pragma once`, named in the text as the wild alternative). The sanitizer Makefile pair in Testing is a labelled fragment, not a run: sanitizer builds fail to link on the recording machine. The `platform_win32.c` half of the platform fragment was never compiled here and is labelled as such.
- **Level:** Intermediate. **Covers:** C gives you almost no structuring tools, so the structure is convention. Here's the convention that works. `[reference]` material, run-verified as above; no production C project stands behind these notes yet.
