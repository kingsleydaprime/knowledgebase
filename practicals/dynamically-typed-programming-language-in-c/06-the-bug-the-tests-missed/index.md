---
id: a3a591bc-0f28-4b38-965b-ff121bbedb1e
---

# The Bug the Tests Missed

**A collector that forgets one root works almost every time, so you must make it fail on purpose.**

## Before you start
<!-- bite: 9d6f6e4b-0e53-47ec-b2dc-9eab255e40ef -->

You need the collector from [[practicals/dynamically-typed-programming-language-in-c/05-finding-what-is-still-used/index|Finding What Is Still Used]].

After this lesson you will be able to:

- find a missing root with a stress test;
- choose when a collector should run;
- compare what C, Go and Rust each asked of you.

## What a missing root is
<!-- bite: 7d1b223e-a997-4676-8beb-1b3c77ae88d0 -->

Our collector frees what it can't reach from a root. So what happens to something we're still using, but forgot to mention?

It gets freed under our hands. It's the use after free from [[practicals/dynamically-typed-programming-language-in-c/04-when-can-you-free-it/index|lesson 4]], back again, and this time we wrote the tool that does it. All 18 tests pass, because no test makes 10,000 objects at just the wrong moment.

## Think of it like this
<!-- bite: 4a9602a9-f12d-46be-aff2-9d1762e95eb7 -->

You put your plate of rice on the table and go to get water. A very keen cleaner comes in, sees a plate and nobody near it, and throws it away.

It only happens if the cleaner comes in those ten seconds. So most days you eat. To prove there's a problem, ask the cleaner to come in **every** time you stand up.

Where the picture stops working: you'd see the empty table. Our program picks up the plate's address and reads whatever is there now.

## Where we stopped
<!-- bite: e36c95da-c89b-493d-bc2f-bbdeb5c85700 -->

The collector runs every 10,000 objects. It frees `busy.suya`'s rubbish, and the circles too.

## Step 1: see it go wrong
<!-- bite: 6a7ee6a2-b143-4be6-8208-740adccbeb2e -->

Save this as `lost.suya`:

```text
fn count_plates() {
    let i = 0;
    while i < 10000 {
        let plate = "plate";
        i = i + 1;
    }
    return i;
}
print "plates: " + count_plates();
```

```bash
./suya lost.suya
```

It should print `plates: 10000`. Ours printed an empty line.

## Step 1: what happened
<!-- bite: b6389f33-cf95-4bca-950b-c8f8c87fa53a -->

Look at `binary` in `interp.c`. It works out the left side, then the right side, then joins them.

1. The left side made the text `plates: `. Its address is in the C variable `left`.
2. The right side called `count_plates`, which made thousands of objects.
3. At number 10,000 the collector ran. No scope holds the text, and nobody protected it. So it was freed.
4. `join` read the text through `left`. It was gone.

![While the right side runs, the variable left in C holds the text, but no root leads to it, so the collector frees it](../../images/suya-c-lost.svg)

Your computer may print something else, or crash. Reading freed memory is undefined behaviour.

## Step 2: make it fail every time
<!-- bite: 7556ebe2-5e5a-4abe-8d57-77b3ae935e03 -->

One program showed one bug. How many more are there? Instead of guessing, collect at **every** new object. Then a forgotten root is lost at once.

> **A stress test is a test that runs a program under much harsher conditions than normal, to bring out faults that rarely show.**

In `Makefile`, add this above `clean`:

```make
# Collects at every new object, so a missing root shows itself at once.
stress: *.c *.h
	$(CC) $(CFLAGS) -DSTRESS *.c -o suya-stress -lm
	sh test.sh ./suya-stress
```

Add `suya-stress` to the `rm` line, and `stress` to `.PHONY`. `-DSTRESS` defines the name `STRESS` for the preprocessor, as if we had written `#define STRESS` at the top of each file.

## Step 3: when should it run?
<!-- bite: 893cef4a-87de-4526-887c-261c37b50edd -->

While we're changing `memory.c`, let's fix another weakness. Collecting every 10,000 objects is fine when most of them are rubbish. But if a program keeps 900,000 objects, we mark all of them again and again.

The usual answer: run again when the memory has **doubled** since the last time. A program that keeps little collects small amounts often. One that keeps a lot collects rarely.

So we must count bytes. In `value.h`, add this to `Object`, below `marked`:

```c
    size_t size;  // how many bytes it takes
```

In `memory.h`, add these two:

```c
void grow(Object *object, size_t size);
```

```c
void protect_value(Value value);
```

And in `scope.c`, a new name makes its scope bigger, so this goes at the end of `define`:

```c
    grow(&scope->object, sizeof(Entry));
```

## Step 3: the finished collector
<!-- bite: b3fcd906-2330-48be-9077-cd7e11bd4983 -->

Replace `memory.c` with this:

```c
#include "memory.h"

#include <stdio.h>
#include <stdlib.h>

#include "scope.h"

#define SMALLEST_LIMIT (1024 * 1024)

#ifdef STRESS
static const bool stress = true; // collect every single time
#else
static const bool stress = false;
#endif

static Object *objects = NULL; // every object there is, newest first
static size_t bytes = 0;       // how much they take together
static size_t limit = SMALLEST_LIMIT; // collect when we pass this

static Object **held = NULL; // what the running code is still holding
static int held_count = 0;
static int held_room = 0;

static long made = 0, freed = 0, collections = 0;
static size_t most_bytes = 0;

/// malloc that never gives back NULL. The memory starts as zeros.
void *allocate(size_t size) {
    void *memory = calloc(1, size);
    if (memory == NULL) {
        fprintf(stderr, "no memory left\n");
        exit(1);
    }
    return memory;
}

// Roots.

/// Keeps an object, and all it can reach, until release.
void protect(Object *object) {
    if (held_count == held_room) {
        held_room = held_room == 0 ? 64 : held_room * 2;
        held = realloc(held, held_room * sizeof(Object *));
        if (held == NULL) {
            fprintf(stderr, "no memory left\n");
            exit(1);
        }
    }
    held[held_count++] = object;
}

/// The object behind a value, or NULL if it has none.
static Object *object_of(Value value) {
    if (value.kind == VALUE_TEXT) return &value.as.text->object;
    if (value.kind == VALUE_FUNCTION) return &value.as.function->object;
    return NULL;
}

void protect_value(Value value) { protect(object_of(value)); }

void release(int count) { held_count -= count; }

// Mark.

static Object *todo = NULL; // marked, but not looked into yet

static void mark(Object *object) {
    if (object == NULL || object->marked) return;
    object->marked = true;
    object->todo = todo;
    todo = object;
}

/// Marks everything this object points to.
static void look_into(Object *object) {
    switch (object->kind) {
    case OBJECT_TEXT:
        break;
    case OBJECT_FUNCTION:
        mark(&((Function *)object)->home->object);
        break;
    case OBJECT_SCOPE: {
        Scope *scope = (Scope *)object;
        if (scope->parent != NULL) mark(&scope->parent->object);
        for (Entry *entry = scope->names; entry != NULL; entry = entry->next) {
            mark(object_of(entry->value));
        }
        break;
    }
    }
}

// Sweep.

static void free_object(Object *object) {
    if (object->kind == OBJECT_SCOPE) {
        Entry *entry = ((Scope *)object)->names;
        while (entry != NULL) {
            Entry *next = entry->next;
            free(entry);
            entry = next;
        }
    }
    bytes -= object->size;
    freed++;
    free(object);
}

/// Frees every object without a mark, and wipes the marks off the rest.
static void sweep(void) {
    Object **link = &objects;
    while (*link != NULL) {
        Object *object = *link;
        if (object->marked) {
            object->marked = false;
            link = &object->next;
        } else {
            *link = object->next; // the list now goes round it
            free_object(object);
        }
    }
}

static void collect(void) {
    for (int i = 0; i < held_count; i++) mark(held[i]);
    while (todo != NULL) {
        Object *object = todo;
        todo = object->todo;
        look_into(object);
    }
    sweep();
    collections++;
}

/// Records that an object takes more bytes than before.
void grow(Object *object, size_t size) {
    object->size += size;
    bytes += size;
    if (bytes > most_bytes) most_bytes = bytes;
}

/// Makes an object, and collects first if there is too much already.
Object *new_object(ObjectKind kind, size_t size) {
    if (stress || bytes + size > limit) {
        collect();
        limit = (bytes + size) * 2;
        if (limit < SMALLEST_LIMIT) limit = SMALLEST_LIMIT;
    }
    Object *object = allocate(size);
    object->kind = kind;
    object->next = objects;
    objects = object;
    made++;
    grow(object, size);
    return object;
}

/// Frees everything at the end of the program.
void free_objects(void) {
    held_count = 0;
    sweep();
    free(held);
}

void report(void) {
    fprintf(stderr, "%ld objects made, %ld freed, %ld collections, at most %zu KB at once\n",
            made, freed, collections, most_bytes / 1024);
}
```

`stress` is a `const bool`, so the same line of C serves both builds, and the compiler removes the part that isn't used.

## Step 4: run the stress test
<!-- bite: 99a6b500-5287-46f7-ad69-304287ea7c7e -->

```bash
make test
make stress
```

`make test` says `18 passed`, as before. And `make stress`:

```text
FAILED: print "₦" + 1500 * 2;
  wanted: ₦3000
  got:    
17 passed, 1 failed
```

The second test in our file, and the simplest one with text in it. That bug was there all along.

## Step 5: protect the values too
<!-- bite: 202577ee-e9db-463e-9164-600e24394bd9 -->

The rule is: **before you do anything that can make an object, protect whatever you're still holding.**

In `interp.c`, `binary` holds two values:

```c
static Value binary(const Node *node, Scope *scope) {
    Op op = node->as.binary.op;
    Value left = eval(node->as.binary.left, scope);
    // "and" and "or" may finish without looking at the right side.
    if (op == OP_AND && !truthy(left)) return left;
    if (op == OP_OR && truthy(left)) return left;
    protect_value(left); // the right side may make objects
    Value right = eval(node->as.binary.right, scope);
    protect_value(right); // and so may joining them
    Value value = right;
    if (op != OP_AND && op != OP_OR) value = calculate(op, left, right, node->line);
    release(2);
    return value;
}
```

## Step 5: the function being called
<!-- bite: 8e9b48b9-d374-4d2f-b0bc-8102863d88fb -->

`call` holds one as well. In `make()()`, the function that comes back from `make` isn't in any scope. So protect it before making the new scope:

```c
    protect_value(callee);
    Scope *inner = new_scope(callee.as.function->home);
    protect(&inner->object);
```

And at the end of `call`, `release(1)` becomes `release(2)`. Now run both again:

```text
18 passed, 0 failed
18 passed, 0 failed
```

`./suya lost.suya` prints `plates: 10000`.

**Lab:** the finished files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-c/06-the-bug-the-tests-missed/labs/c) beside this lesson.

## Step 6: did doubling help?
<!-- bite: f06c26c0-1ad3-47e6-bb9a-e1f43fbdbe02 -->

This program builds a chain of 300,000 functions, and keeps every one. Save it as `chain.suya`:

```text
fn link(old) { fn f() { return old; } return f; } let c = nil; let i = 0; while i < 300000 { c = link(c); i = i + 1; } print "ok";
```

We ran it with `--memory`, with both collectors:

| | Collections | Time |
|---|---|---|
| Every 10,000 objects | 90 | 2.04 s |
| When memory doubles | 8 | 0.25 s |

It's the same work, eight times faster, because we stopped checking the same live objects over and over. The price is memory: between two collections, we may hold about twice what we need.

## Step 7: is the C stack big enough?
<!-- bite: 94815741-8b2f-4d07-b18d-38dc52d691a3 -->

Suya allows 1,000 calls inside each other. Each one is several C calls, and the C stack has a fixed size, usually 8 MB on Linux. The Rust version, in a debug build, overflowed at 4 MB. So we measured ours, with smaller and smaller stacks:

```bash
sh -c 'ulimit -s 256; ./suya deep.suya'
```

Here `deep.suya` is `fn f() { return f(); } f();`. With 256 KB we got our message, `f called itself too many times`. With 192 KB it crashed. So 8 MB is far more than we need. Without `-O2`, it needed 384 KB.

## Go, Rust and C, side by side
<!-- bite: 4f1a34ea-72ef-42a2-b620-a321845a44a9 -->

| | Go | Rust | C |
|---|---|---|---|
| A piece of the tree | any type, with a type switch | an enum | a tagged union |
| Forgetting a case | found when it runs | the compiler refuses | GCC refuses, if you ask |
| Sharing a scope | a plain pointer | `Rc` and `RefCell` | a plain pointer |
| Circles in memory | collected | they leak | collected, by you |
| Using freed memory | can't happen | the compiler refuses | happens, and may stay silent |
| `fib(27)` on our laptop | 0.31 s | 0.20 s | 0.12 s |

The times come from one run each, and the three programs aren't built the same way inside. Don't read them as "C is the best language".

What you really paid for in C was care. In Go and Rust, the bug on this page can't be written by accident.

## Your project so far
<!-- bite: 0a6109cc-b4c8-40a5-b88a-568b80a53f2c -->

```text
suya/
├── Makefile            ← now has make stress
├── busy.suya, chain.suya, cycle.suya, fizzbuzz.suya
├── lost.suya, orders.suya, price.suya
├── error.c, error.h
├── interp.c, interp.h  ← protects scopes and values
├── lexer.c, lexer.h
├── main.c
├── memory.c, memory.h  ← the finished garbage collector
├── parser.c, parser.h
├── scope.c, scope.h
├── test.sh
├── tree.c, tree.h
└── value.c, value.h
```

## Common pitfalls and traps
<!-- bite: 219237c3-d04b-446f-b2e2-76641f8a352f -->

1. **Trusting a green test run.** It says nothing about a collector that never ran during the tests.
2. **A `release` that doesn't match.** One too few and objects are kept too long. One too many and something in use is freed.
3. **Changing `eval` later and forgetting the rule.** Run `make stress` after every change.

## Check your understanding
<!-- bite: b34447ac-deb7-4fd3-ba9d-8ecf873d4334 -->

Try each one before you open the answer.

1. <!-- q: mcq id="eb548735" -->
   Why does `make stress` find missing roots that `make test` doesn't?

   - [ ] It runs more test programs
   - [x] It collects at every new object, so a forgotten value is freed at once
   - [ ] It uses more memory

   <details><summary>Answer</summary>

   The programs are the same 18. Only the collector's timing changes.

   </details>

2. <!-- q: exact id="bc548675" answer="12" tolerance="0" -->
   After a collection, 6 MB is still in use. We collect again when memory has doubled. At how many MB is that?

   <details><summary>Answer</summary>

   $$6 \times 2 = \mathbf{12} \text{ MB}$$

   </details>

3. <!-- q: open id="61a55351" -->
   In `binary`, why must the left value be protected before the right side is worked out?

   <details><summary>Answer</summary>

   Model answer: working out the right side can make objects, and that can start the collector. The left value is only in a C variable, so without `protect_value` it may be freed before we use it.

   </details>

4. <!-- q: open id="b66dd00e" -->
   A friend says, "C is faster, so we should write our language in C." What would you ask them?

   <details><summary>Answer</summary>

   Model answer: is speed the problem you have? In C you must look after memory yourself, and one forgotten root gives wrong answers without an error. That cost is worth paying only if you need what C gives.

   </details>

## Practice — independent task
<!-- bite: 563ac3b5-aa2b-464f-8824-461659184d26 -->

There's one more way to crash Suya. Make a file with 200,000 opening brackets, `1`, and 200,000 closing ones:

```bash
python3 -c "print('print ' + '(' * 200000 + '1' + ')' * 200000 + ';')" > brackets.suya
```

1. Run it, and explain what ran out. Which file is the problem in this time?
2. Add a limit to the parser, with the message `line 1: this is nested too deeply`.
3. Choose the number by measuring, not by guessing.

**Done when** the file gives your message, 100 brackets still work, and both `make test` and `make stress` pass.

## Before moving on
<!-- bite: 89cd8a1f-3265-4c00-bfab-4d0e9e173f0a -->

You're ready when you can say the rule about `protect` from memory, and explain why the tests didn't catch the bug.

**Next:** [[build-your-own-shit/18-your-own-compiler|Your Own Compiler]]. Suya still walks its tree each time. A compiler turns the tree into real machine code, once.

## Related
<!-- bite: 1bbbce54-66fb-4ce1-8014-3b6f3bdbffd0 -->

- [[compilers/11-garbage-collection|Garbage Collection]]: collectors that don't stop the program.
- [[software-engineering/05-why-companies-change-languages|Why Companies Change Languages]]: the same trade in real companies.
- [[practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/index|A Full Stack and a Leak]]: Go and Rust, side by side.

## About this lesson
<!-- bite: 0474e270-6ab1-460e-b23f-c046a641b72e -->

**Level:** Advanced. Part 6 of 6 on writing a language in C. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed. The finished version was also clean under AddressSanitizer and Valgrind. Times, memory and stack sizes were measured on one laptop on 2026-12-24, so yours will differ.
