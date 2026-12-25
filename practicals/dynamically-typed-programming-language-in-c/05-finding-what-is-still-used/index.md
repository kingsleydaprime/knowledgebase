---
id: ea221698-8433-4e8f-b730-d1953dd4b329
---

# Finding What Is Still Used

**A garbage collector starts from what the program is holding, follows every arrow, and frees whatever it never reached.**

## Before you start
<!-- bite: 962b45b4-2984-442b-9894-7edae6056acb -->

You need Suya with functions, from [[practicals/dynamically-typed-programming-language-in-c/04-when-can-you-free-it/index|When Can You Free It?]].

After this lesson you will be able to:

- explain what makes a piece of memory garbage;
- write a mark and sweep collector;
- say what a root is, and name the roots of Suya.

## What a garbage collector is
<!-- bite: a3b1cd02-d5fd-4f8e-9ab4-92f9ac55b690 -->

Nobody can say in advance when a scope will stop being needed. But at any moment we can ask a different question: can the program still get to it?

> **A garbage collector is a part of a language's runtime that automatically finds memory the program can no longer reach and frees it.**

The **runtime** is the code that helps a program while it runs. Go has a collector inside it, so the Go version of Suya never frees anything. C has none. So we'll write one, in about 150 lines.

## Think of it like this
<!-- bite: fceb711c-e071-4405-91e7-e96635f3423d -->

You want to clear out a big store room with labels tied between things by string. You start at the door, with the few things people are holding right now. You follow every string, and put a sticker on whatever you find. Then you walk along the shelves. No sticker? Out it goes. You peel the stickers off the rest, ready for next time.

Where the picture stops working: people keep working in a store room while you clean. Our program stops completely until the collector has finished.

## Where we stopped
<!-- bite: e96f285a-d659-4644-85f1-96b658051a19 -->

`busy.suya` used 94 MB to remember one short text, because we never free texts, functions or scopes.

## Garbage means unreachable
<!-- bite: 85a2fc10-5508-4891-b318-7ca097b9ef81 -->

Look at everything a program has made:

![Six objects. The outermost scope is a root and reaches a function, which reaches its home scope, which reaches a text. A scope and a function that point only to each other are not reached from any root](../../images/suya-c-reach.svg)

The four in green can be reached from a **root**. The two in red can't. They do point to each other, but no arrow comes in from outside.

> **A root is a reference that a garbage collector treats as in use without needing another object to point to it.**

This is where our collector beats Rust's `Rc`. `Rc` counts arrows, sees one on each, and keeps both for ever. We ask if you can **get there**.

## Step 1: everything starts the same way
<!-- bite: 2ab392ad-e5e2-4c41-a27a-dab17e6560fe -->

The collector must walk over texts, functions and scopes without caring which is which. So each one begins with the same small struct. In `value.h`, add this above `typedef struct Scope Scope;`:

```c
typedef enum { OBJECT_TEXT, OBJECT_FUNCTION, OBJECT_SCOPE } ObjectKind;

typedef struct Object Object;

/// The start of everything the collector looks after.
struct Object {
    ObjectKind kind;
    bool marked;  // did we reach it this time?
    Object *next; // the object made before it
    Object *todo; // the next one waiting to be looked into
};
```

Then put `Object object;` as the **first** field of `Text` and of `Function`, and in `scope.h`, of `Scope`.

First matters. C promises that a struct and its first field have the same address. So an `Object *` can be turned back into a `Text *`, once `kind` has told us that's what it is.

## Step 2: one door for all objects
<!-- bite: d0e75187-14b0-4507-8f0c-6575b0a4f96b -->

Every object must go on the collector's list, so all of them must be made in one place. Change three lines. In `empty_text`, in `value.c`:

```c
    Text *text = (Text *)new_object(OBJECT_TEXT, sizeof(Text) + length + 1);
```

In `new_function`:

```c
    Function *function = (Function *)new_object(OBJECT_FUNCTION, sizeof(Function));
```

And in `new_scope`, in `scope.c`:

```c
    Scope *scope = (Scope *)new_object(OBJECT_SCOPE, sizeof(Scope));
```

Replace `memory.h` with this:

```c
#ifndef MEMORY_H
#define MEMORY_H

#include "value.h"

void *allocate(size_t size);
Object *new_object(ObjectKind kind, size_t size);

void protect(Object *object);
void release(int count);

void free_objects(void);
void report(void);

#endif
```

## Step 3: mark and sweep
<!-- bite: 94087876-bb3c-482b-acce-eea62fb96af6 -->

> **Mark and sweep is a garbage collection method that first marks every object reachable from the roots, then sweeps through all objects and frees those that are not marked.**

**Mark** needs a to-do list. Put the roots on it. Take one off, look at what it points to, and add those that have no mark yet. Stop when the list is empty.

**Sweep** needs a list of everything ever made. That's what `next` in `Object` is for.

![Before the sweep the list has five objects and three have a mark. After it, the two without a mark are gone, and the list goes round them](../../images/suya-c-sweep.svg)

## Step 3: the collector
<!-- bite: 3d6a3cb0-4ee0-4318-8832-8dc496dcceb3 -->

Replace `memory.c` with this:

```c
#include "memory.h"

#include <stdio.h>
#include <stdlib.h>

#include "scope.h"

static Object *objects = NULL; // every object there is, newest first
static int since = 0;          // how many were made since we last collected

static Object **held = NULL; // what the running code is still holding
static int held_count = 0;
static int held_room = 0;

static long made = 0, freed = 0, collections = 0;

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

/// Makes an object. Every 10,000 objects, it collects first.
Object *new_object(ObjectKind kind, size_t size) {
    if (since == 10000) {
        collect();
        since = 0;
    }
    Object *object = allocate(size);
    object->kind = kind;
    object->next = objects;
    objects = object;
    made++;
    since++;
    return object;
}

/// Frees everything at the end of the program.
void free_objects(void) {
    held_count = 0;
    sweep();
    free(held);
}

void report(void) {
    fprintf(stderr, "%ld objects made, %ld freed, %ld collections\n", made, freed,
            collections);
}
```

## Step 3: two things to notice
<!-- bite: 06f10160-a735-4644-b2e8-76a0c6c5dec2 -->

**The to-do list isn't recursion.** It would be shorter to let `mark` call itself. But a Suya program can build a chain of 300,000 functions, each holding the one before. That many calls inside each other would overflow the C stack, inside the collector. So each object carries a `todo` pointer, and the list needs no memory of its own.

**The marked check also stops circles.** A scope and its function point at each other. The second time we arrive, the mark is there, and we turn back.

## Seeing the sweep's trick
<!-- bite: 17c35a56-b85c-4366-b27e-c56be17b9651 -->

`Object **link` is the pointer to a pointer from the parser again. It is the place where the address of the current object is written.

1. If the object has a mark, `link` moves on to that object's `next`.
2. If not, `*link = object->next;` makes the list skip it. Then it's safe to free.

The first object in the list needs no special case.

## Step 4: what are our roots?
<!-- bite: 1fe4cc8e-5290-4f18-a550-040dad5fd99a -->

When a Suya program is in the middle of a call, which scopes are in use? The outermost one, the call's own one, and the scope of everyone waiting for the call to end. Those live in C variables such as `inner`, and our collector can't see C variables.

So we tell it. `protect(object)` puts an object on a list of roots. `release(1)` takes the last one off.

In `interp.c`, add `#include "memory.h"` above `#include "scope.h"`. The block becomes:

```c
    case NODE_BLOCK: {
        Scope *inner = new_scope(scope);
        protect(&inner->object);
        Flow flow = exec_all(node->as.child, inner, result);
        release(1);
        return flow;
    }
```

## Step 4: calls, and the whole program
<!-- bite: 5af106ec-3d01-42cb-9b15-8eeb7fc765ff -->

In `call`, protect the new scope as soon as it's made:

```c
    Scope *inner = new_scope(callee.as.function->home);
    protect(&inner->object);
```

And let it go at the end:

```c
    depth--;
    release(1);
    return result;
```

`run` does the same for the outermost scope:

```c
void run(const Node *program) {
    Scope *outermost = new_scope(NULL);
    protect(&outermost->object);
    Value ignored = nil();
    exec_all(program, outermost, &ignored);
    release(1);
}
```

Each `protect` has one `release`, in the opposite order, like brackets.

## Step 5: clean up and report
<!-- bite: 658f756a-6ea5-4674-bf4f-e1357d9698bb -->

At the end we free what's left, so that every byte is accounted for. In `main.c`, add `#include <string.h>` and `#include "memory.h"`, and replace `main`:

```c
int main(int argc, char **argv) {
    bool memory = argc == 3 && strcmp(argv[1], "--memory") == 0;
    if (argc != 2 && !memory) {
        fprintf(stderr, "usage: suya [--memory] program.suya\n");
        return 2;
    }
    char *source = read_file(argv[argc - 1]);
    run(parse(source));
    free_objects();
    free_tree();
    free(source);
    if (memory) report();
}
```

## Step 5: does it work?
<!-- bite: 4457b9fc-4cd0-49ab-8569-dd3d25f0ed34 -->

```bash
make test
./suya --memory busy.suya
/usr/bin/time -f '%M KB' ./suya busy.suya
```

```text
18 passed, 0 failed
plate 999999
3000002 objects made, 3000002 freed, 300 collections
plate 999999
2660 KB
```

Three million objects made, and three million freed. The memory went from 94 MB to under 3 MB:

![Memory used by busy.suya: 95,780 KB without a collector and 2,660 KB with one](../../images/suya-c-memory.svg)

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-c/05-finding-what-is-still-used/labs/c) beside this lesson.

## Step 6: the circle that Rust kept
<!-- bite: a6f45e22-9b36-497e-9354-49463fcf6522 -->

`fn f() {}` in a block makes a circle: the scope holds `f`, and `f` points home to the scope. Save this as `cycle.suya`:

```text
let i = 0; while i < 100000 { let a = 1; fn f() {} i = i + 1; }
```

```bash
./suya --memory cycle.suya
```

```text
200001 objects made, 200001 freed, 20 collections
```

All of them freed. The Rust version keeps every one of these circles until the program ends.

## Your project so far
<!-- bite: 13d16fea-20bc-4ed6-8ce8-0e4d325dd3f9 -->

```text
suya/
├── Makefile
├── busy.suya, cycle.suya, fizzbuzz.suya, orders.suya, price.suya
├── error.c, error.h
├── interp.c, interp.h  ← now protects the scopes it uses
├── lexer.c, lexer.h
├── main.c              ← now has --memory
├── memory.c, memory.h  ← the garbage collector
├── parser.c, parser.h
├── scope.c, scope.h
├── test.sh
├── tree.c, tree.h
└── value.c, value.h    ← every object starts with an Object
```

## Common pitfalls and traps
<!-- bite: c27428d4-e7b8-4239-b20c-e62746871c32 -->

1. **Not putting `Object` first.** The cast would point into the middle of the struct.
2. **Forgetting to wipe the marks.** Next time, everything would look reachable, and nothing would be freed.
3. **Reading `object->next` after freeing the object.** `sweep` saves it in `*link` first.

## Check your understanding
<!-- bite: 942c259b-d65e-4894-975a-1a0197244323 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fa3e3e77" -->
   A function and a scope point to each other, and nothing else points to them. What does mark and sweep do?

   - [ ] It keeps them, because each has an arrow coming in
   - [x] It frees both, because no root reaches them
   - [ ] It goes round for ever

   <details><summary>Answer</summary>

   Marking starts at the roots and never gets to them. They have no mark, so the sweep frees them.

   </details>

2. <!-- q: exact id="21b0bccb" answer="3" -->
   The root points to A. A points to B and C. D points to A. E points to D. Nothing points to E. How many of the five are left after a collection?

   <details><summary>Answer</summary>

   **3**: A, B and C. D points **to** something in use, but nothing in use points to D, and the same goes for E.

   </details>

3. <!-- q: gap id="f9ffd3b1" answers="mark;sweep" -->
   First we ___ everything we can reach. Then we ___ through all the objects and free the rest.

   <details><summary>Answer</summary>

   Mark, then sweep.

   </details>

4. <!-- q: open id="4980a3a4" -->
   Why must the running code call `protect` for a scope?

   <details><summary>Answer</summary>

   Model answer: the scope is held in a C variable, which the collector can't see. If nothing else points to the scope, the collector would think it is garbage and free it while we're using it.

   </details>

## Practice — independent task
<!-- bite: 8c9e1de9-7b40-4efd-8bf7-984cc171d458 -->

Make the collector talk.

1. Add a `--trace` option that prints one line for each object freed: `text`, `function` or `scope`.
2. For a text, print its letters too.
3. Write a ten-line Suya program, and predict how many lines you'll see before the last clean-up. Then run it. Why is it zero for a short program?

**Done when** you can explain every line it prints for `cycle.suya` with the loop cut to 3.

## Before moving on
<!-- bite: d706577a-36ac-4bb4-b1be-89427da02039 -->

You're ready when you can draw a few objects and arrows, pick the roots, and say what gets freed.

**Next:** [[practicals/dynamically-typed-programming-language-in-c/06-the-bug-the-tests-missed/index|The Bug the Tests Missed]]. All 18 tests pass, and there's a serious mistake in our collector. Can you find it before I show you? Look at `binary`.

## Related
<!-- bite: 550d1203-7003-43c2-b1f5-ba17b734fb22 -->

- [[compilers/11-garbage-collection|Garbage Collection]]: the other ways to do it.
- [[practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/index|A Full Stack and a Leak]]: the circle that reference counting can't free.

## About this lesson
<!-- bite: 2e4c11ff-a97a-455b-8fc6-68b5774f4fba -->

**Level:** Advanced. Part 5 of 6 on writing a language in C. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed. Memory was measured on one laptop, so yours will differ a little.
