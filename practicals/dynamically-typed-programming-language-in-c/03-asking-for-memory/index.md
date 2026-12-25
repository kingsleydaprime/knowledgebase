---
id: bcdaf908-7843-4d22-9767-b18e0ba2f2b9
---

# Asking for Memory

**When a running program makes something whose size nobody knew before, C makes you ask for the exact number of bytes.**

## Before you start
<!-- bite: cdd86fa9-4efa-4a23-aa26-fd86f5080389 -->

You need the tree from [[practicals/dynamically-typed-programming-language-in-c/02-one-struct-many-shapes/index|One Struct, Many Shapes]], and `malloc` and `free` from [[languages/04-c/08-memory-management|Memory Management]].

After this lesson you will be able to:

- describe any Suya value in 16 bytes;
- join two texts into memory of exactly the right size;
- run programs with names, choices and loops.

## What an evaluator in C is
<!-- bite: 873d0892-dbd7-4d25-9cdf-5329e9186156 -->

The tree says what the program means. Now something must do it.

> **An evaluator is a program that walks a syntax tree and carries out what each node means.**

For `price * 2`, it finds the value of `price`, finds the value of `2`, and multiplies them. The left side may be a big tree of its own, so the function that works out a value calls itself.

The new question is where the answers live. The tree was all there before we started. But `"₦" + 1500` makes a text that was never in the file.

## Think of it like this
<!-- bite: 8cf3cadc-c108-4bb8-9c5b-a173e8ba3eef -->

You're in a hotel. A small thing, such as your phone, you carry in your hand. For a big suitcase you ask the desk for a room, and you carry the **key**.

A number is small enough to carry. A text can be any length, so it gets a room, and the value carries the address.

Where the picture stops working: a hotel notices when you don't check out. C never does. A room whose key is lost stays taken until the program ends.

## Where we stopped
<!-- bite: b9a96552-3683-4d78-a29c-a5eccbf86a88 -->

`parser.c` turns a file into a tree, and `./suya` prints it.

## A value in 16 bytes
<!-- bite: 7b0797cc-844b-4f38-9a31-124784b4a18c -->

A Suya name can hold a number now and a text later. So every value must have the same shape, and you already know the tool: a tagged union.

![A number value holds its number in place. A text value holds an address, and the letters ₦3000 live elsewhere with their length and a 0 at the end](../../images/suya-c-value.svg)

The tag takes 4 bytes, 4 are left empty so the rest lines up, and the union takes 8. Copying a value copies 16 bytes, however long the text is. This is what makes Suya **dynamic**: the kind belongs to the value, not to the name.

## Step 1: what a value is
<!-- bite: 810cdc4f-93ff-486e-afd6-da44c30f9b26 -->

Save this as `value.h`:

```c
#ifndef VALUE_H
#define VALUE_H

#include <stdbool.h>
#include <stddef.h>

/// Text made while the program runs.
typedef struct {
    int length;
    char chars[]; // the letters follow, in the same piece of memory
} Text;

typedef enum { VALUE_NIL, VALUE_BOOL, VALUE_NUMBER, VALUE_TEXT } ValueKind;

/// Any value a Suya program can hold. kind says which part of the union is in use.
typedef struct {
    ValueKind kind;
    union {
        bool truth;
        double number;
        Text *text;
    } as;
} Value;

Value new_text(const char *chars, int length);
Value join(Value left, Value right, int line);

bool truthy(Value value);
bool equal(Value a, Value b);
int write_value(char *out, size_t size, Value value);
char *value_chars(Value value);

#endif
```

`char chars[];` with no number is a **flexible array member**: "the letters start here, and I'll say how many when I ask for the memory". So the length and the letters sit in one piece, with one `malloc`.

## Step 2: measure, then write
<!-- bite: 66edaa5e-2816-4e49-ad76-0c9afb03564a -->

How many bytes does `"₦" + 1500` need? `snprintf` can tell us. It always returns the length the text **would** have, even when we give it no room at all:

1. Call it with `NULL` and size 0. It writes nothing and returns the length.
2. Ask for that many bytes, plus 1 for the 0 at the end.
3. Call it again, and it writes the text.

For `"₦"` it returns 3, because `₦` takes three bytes. For `1500` it returns 4. So we ask for `3 + 4 + 1 = 8` bytes for the letters.

## Step 2: making and showing values
<!-- bite: ef7fae87-988a-474c-b96b-a8fd396f9cb2 -->

Save this as `value.c`:

```c
#include "value.h"

#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "error.h"
#include "memory.h"

/// Makes room for text, with a 0 at the end that C expects.
static Text *empty_text(int length) {
    Text *text = allocate(sizeof(Text) + length + 1);
    text->length = length;
    return text;
}

Value new_text(const char *chars, int length) {
    Text *text = empty_text(length);
    memcpy(text->chars, chars, length);
    return (Value){VALUE_TEXT, {.text = text}};
}

/// Only false and nil count as false.
bool truthy(Value value) {
    return value.kind != VALUE_NIL && !(value.kind == VALUE_BOOL && !value.as.truth);
}

bool equal(Value a, Value b) {
    if (a.kind != b.kind) return false;
    switch (a.kind) {
    case VALUE_NIL:
        return true;
    case VALUE_BOOL:
        return a.as.truth == b.as.truth;
    case VALUE_NUMBER:
        return a.as.number == b.as.number;
    case VALUE_TEXT:
        return a.as.text->length == b.as.text->length &&
               memcmp(a.as.text->chars, b.as.text->chars, a.as.text->length) == 0;
    }
    return false;
}

/// The shortest way to write a number that reads back as the same number.
static int write_number(char *out, size_t size, double number) {
    char digits[32];
    int precision = 15;
    do {
        snprintf(digits, sizeof digits, "%.*g", precision, number);
    } while (strtod(digits, NULL) != number && ++precision <= 17);
    return snprintf(out, size, "%s", digits);
}

/// Writes a value into out, and returns the length it needs.
int write_value(char *out, size_t size, Value value) {
    switch (value.kind) {
    case VALUE_NIL:
        return snprintf(out, size, "nil");
    case VALUE_BOOL:
        return snprintf(out, size, "%s", value.as.truth ? "true" : "false");
    case VALUE_NUMBER:
        return write_number(out, size, value.as.number);
    case VALUE_TEXT:
        return snprintf(out, size, "%s", value.as.text->chars);
    }
    return 0;
}

/// The same, in new memory that the caller must free.
char *value_chars(Value value) {
    int length = write_value(NULL, 0, value);
    char *chars = allocate(length + 1);
    write_value(chars, length + 1, value);
    return chars;
}

/// Puts two values together as one text: "₦" + 1500
Value join(Value left, Value right, int line) {
    int first = write_value(NULL, 0, left);
    int second = write_value(NULL, 0, right);
    if (first > INT_MAX - 1 - second) fail(line, "this text is too long");
    Text *text = empty_text(first + second);
    write_value(text->chars, first + 1, left);
    write_value(text->chars + first, second + 1, right);
    return (Value){VALUE_TEXT, {.text = text}};
}
```

`write_number` tries 15 digits, then 16, then 17, and stops at the first that reads back as the same number. That gives `0.5` for a half, and an honest `0.30000000000000004` for `0.1 + 0.2`.

## Step 3: where names live
<!-- bite: d3a5dea8-f9fb-4d79-8621-8b27f2c13d16 -->

```text
let a = 1;
{
    let a = 2;
    print a;
}
print a;
```

This must print 2, then 1. So each `{ }` gets its own list of names, with an arrow to the scope outside. To find a name, look in your own list, then follow the arrow.

![The inner scope holds a = 2 and points to the outer scope, which holds a = 1 and price = 1500](../../images/suya-scopes.svg)

Save this as `scope.h`:

```c
#ifndef SCOPE_H
#define SCOPE_H

#include "lexer.h"
#include "value.h"

/// A name and its value. Each scope keeps a list of them.
typedef struct Entry {
    Slice name;
    Value value;
    struct Entry *next;
} Entry;

/// The names made in one place, and an arrow to the scope outside.
typedef struct Scope {
    Entry *names;
    struct Scope *parent;
} Scope;

Scope *new_scope(Scope *parent);
void define(Scope *scope, Slice name, Value value, int line);
Value *find(Scope *scope, Slice name, int line);

#endif
```

## Step 3: scopes
<!-- bite: c500a514-582c-445b-8c82-94e17985ab5d -->

Save this as `scope.c`:

```c
#include "scope.h"

#include "error.h"
#include "memory.h"

Scope *new_scope(Scope *parent) {
    Scope *scope = allocate(sizeof(Scope));
    scope->parent = parent;
    return scope;
}

static Entry *look_here(Scope *scope, Slice name) {
    Entry *entry = scope->names;
    while (entry != NULL && !same_slice(entry->name, name)) entry = entry->next;
    return entry;
}

/// Makes a new name in this scope.
void define(Scope *scope, Slice name, Value value, int line) {
    if (look_here(scope, name) != NULL) {
        fail(line, "%.*s already exists here", name.length, name.start);
    }
    Entry *entry = allocate(sizeof(Entry));
    *entry = (Entry){name, value, scope->names};
    scope->names = entry;
}

/// Finds where a name's value is kept, here or further out.
Value *find(Scope *scope, Slice name, int line) {
    for (; scope != NULL; scope = scope->parent) {
        Entry *entry = look_here(scope, name);
        if (entry != NULL) return &entry->value;
    }
    fail(line, "I don't know the name %.*s", name.length, name.start);
}
```

`find` returns the **address** of the value, not a copy. So one function does both jobs: read through it for `price`, write through it for `price = 500`.

A linked list means looking at names one by one. For a scope with ten names that's quick. A big language would use a hash table, as in [[languages/04-c/16-capstone-2-the-hash-table|Capstone 2]].

## Step 4: the rules of Suya
<!-- bite: 6a3d9aab-c259-4bac-8cf6-f9c64c7b321b -->

1. Only `false` and `nil` count as false, so `0` counts as true.
2. Text plus anything joins them: `"₦" + 1500` is `₦1500`.
3. Dividing by zero is a mistake.
4. So is a name that doesn't exist, or making the same name twice in one scope.

## Step 5: the evaluator
<!-- bite: 5e0dfebb-ec9d-4eb9-99b3-bf476eaeeee6 -->

Save this as `interp.h`:

```c
#ifndef INTERP_H
#define INTERP_H

#include "tree.h"

/// Does a whole program, from its first statement.
void run(const Node *program);

#endif
```

And this as `interp.c`:

```c
#include "interp.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>

#include "error.h"
#include "scope.h"

static void exec(const Node *node, Scope *scope);
static Value eval(const Node *node, Scope *scope);

static Value nil(void) { return (Value){.kind = VALUE_NIL}; }
static Value truth(bool b) { return (Value){VALUE_BOOL, {.truth = b}}; }
static Value number(double n) { return (Value){VALUE_NUMBER, {.number = n}}; }

/// Does statements in order.
static void exec_all(const Node *node, Scope *scope) {
    for (; node != NULL; node = node->next) exec(node, scope);
}

/// Does one statement.
static void exec(const Node *node, Scope *scope) {
    switch (node->kind) {
    case NODE_LET:
        define(scope, node->as.assign.name, eval(node->as.assign.value, scope), node->line);
        return;
    case NODE_PRINT: {
        char *chars = value_chars(eval(node->as.child, scope));
        puts(chars);
        free(chars);
        return;
    }
    case NODE_EXPR:
        eval(node->as.child, scope);
        return;
    case NODE_BLOCK:
        exec_all(node->as.child, new_scope(scope));
        return;
    case NODE_IF:
        if (truthy(eval(node->as.choice.cond, scope))) {
            exec(node->as.choice.then, scope);
        } else if (node->as.choice.otherwise != NULL) {
            exec(node->as.choice.otherwise, scope);
        }
        return;
    case NODE_WHILE:
        while (truthy(eval(node->as.loop.cond, scope))) {
            exec(node->as.loop.body, scope);
        }
        return;
    case NODE_NIL:
    case NODE_BOOL:
    case NODE_NUMBER:
    case NODE_TEXT:
    case NODE_NAME:
    case NODE_ASSIGN:
    case NODE_UNARY:
    case NODE_BINARY:
        break; // the parser puts these inside a NODE_EXPR
    }
}

/// Checks that a value is a number before we do maths with it.
static double need_number(Op op, Value value, int line) {
    if (value.kind == VALUE_NUMBER) return value.as.number;
    fail(line, "%s needs numbers, but got %s", OP_TEXT[op], value_chars(value));
}

/// Every operator except "and" and "or".
static Value calculate(Op op, Value left, Value right, int line) {
    if (op == OP_EQUAL) return truth(equal(left, right));
    if (op == OP_NOT_EQUAL) return truth(!equal(left, right));
    if (op == OP_ADD && (left.kind == VALUE_TEXT || right.kind == VALUE_TEXT)) {
        return join(left, right, line);
    }

    double l = need_number(op, left, line), r = need_number(op, right, line);
    if ((op == OP_DIVIDE || op == OP_REMAINDER) && r == 0) fail(line, "can't divide by zero");
    switch (op) {
    case OP_ADD: return number(l + r);
    case OP_SUBTRACT: return number(l - r);
    case OP_MULTIPLY: return number(l * r);
    case OP_DIVIDE: return number(l / r);
    case OP_REMAINDER: return number(fmod(l, r));
    case OP_LESS: return truth(l < r);
    case OP_LESS_EQUAL: return truth(l <= r);
    case OP_MORE: return truth(l > r);
    case OP_MORE_EQUAL: return truth(l >= r);
    case OP_OR:
    case OP_AND:
    case OP_EQUAL:
    case OP_NOT_EQUAL:
    case OP_NOT: break; // done before we get here
    }
    return nil();
}

static Value binary(const Node *node, Scope *scope) {
    Op op = node->as.binary.op;
    Value left = eval(node->as.binary.left, scope);
    // "and" and "or" may finish without looking at the right side.
    if (op == OP_AND && !truthy(left)) return left;
    if (op == OP_OR && truthy(left)) return left;
    Value right = eval(node->as.binary.right, scope);
    if (op == OP_AND || op == OP_OR) return right;
    return calculate(op, left, right, node->line);
}

/// Works out the value of one expression.
static Value eval(const Node *node, Scope *scope) {
    switch (node->kind) {
    case NODE_NIL:
        return nil();
    case NODE_BOOL:
        return truth(node->as.truth);
    case NODE_NUMBER:
        return number(node->as.number);
    case NODE_TEXT:
        return new_text(node->as.text.start, node->as.text.length);
    case NODE_NAME:
        return *find(scope, node->as.text, node->line);
    case NODE_ASSIGN: {
        Value value = eval(node->as.assign.value, scope);
        *find(scope, node->as.assign.name, node->line) = value;
        return value;
    }
    case NODE_UNARY: {
        Value right = eval(node->as.unary.right, scope);
        if (node->as.unary.op == OP_NOT) return truth(!truthy(right));
        return number(-need_number(OP_SUBTRACT, right, node->line));
    }
    case NODE_BINARY:
        return binary(node, scope);
    case NODE_LET:
    case NODE_PRINT:
    case NODE_EXPR:
    case NODE_BLOCK:
    case NODE_IF:
    case NODE_WHILE:
        break; // statements have no value
    }
    return nil();
}

void run(const Node *program) {
    exec_all(program, new_scope(NULL));
}
```

Statements **do** something, so `exec` returns nothing. Expressions **have** a value, so `eval` returns one.

## Step 6: put it together
<!-- bite: 87fd68b0-ffbc-48c4-825d-464c49611164 -->

In `main.c`, add `#include "interp.h"` above `#include "parser.h"`, and replace `main`:

```c
int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: suya program.suya\n");
        return 2;
    }
    char *source = read_file(argv[1]);
    run(parse(source));
    free_tree();
    free(source);
}
```

```bash
make
./suya price.suya
```

```text
3000
```

## Step 7: a real program
<!-- bite: 7d7f9be4-99b9-45a1-bde1-395764387d44 -->

Count to 15, with one word for multiples of 3, another for multiples of 5, and both for multiples of 15. Save it as `fizzbuzz.suya`:

```text
# FizzBuzz, with suya and pepper
let i = 1;
while i <= 15 {
    if i % 15 == 0 { print "suya pepper"; }
    else if i % 3 == 0 { print "suya"; }
    else if i % 5 == 0 { print "pepper"; }
    else { print i; }
    i = i + 1;
}
```

```bash
./suya fizzbuzz.suya
```

```text
1
2
suya
4
pepper
suya
7
8
suya
pepper
11
suya
13
14
suya pepper
```

A language that you made from `malloc` and pointers is counting for you. Enjoy it small.

## Step 8: test it
<!-- bite: 0af3d307-baae-4447-bb5b-f962962aee8a -->

In `test.sh`, replace the checks with these:

```sh
check 'print 1 + 2 * 3;' '7'
check 'print "₦" + 1500 * 2;' '₦3000'
check 'let a = 1; { let a = 2; print a; } print a;' '2
1'
check 'let a = 1; { a = 2; } print a;' '2'
check 'print false and 1 / 0;' 'false'
check 'let a = 1;
print b;' "line 2: I don't know the name b"
check 'let a = 1; let a = 2;' 'line 1: a already exists here'
check 'print 1 / 0;' "line 1: can't divide by zero"
check 'print "rice" * 2;' 'line 1: * needs numbers, but got rice'
check 'let price = 5
print price;' 'line 2: expected ; but found print'
check 'let b = @;' "line 1: I don't know the character '@'"
```

```text
11 passed, 0 failed
```

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-c/03-asking-for-memory/labs/c) beside this lesson.

## What we didn't free
<!-- bite: d841defa-5296-4979-808f-1c95a620d2ac -->

Look for `free` in `value.c` and `scope.c`. There isn't one for a text, and none for a scope. FizzBuzz made a new scope each time round the loop and forgot it.

> **A memory leak is memory that a program has allocated, no longer needs, and has not freed.**

For now we know about it and leave it. The next lesson shows why the easy fix is wrong.

## Your project so far
<!-- bite: 12b172f3-b4e4-40f4-af94-ed854faa30c2 -->

```text
suya/
├── Makefile
├── error.c, error.h
├── fizzbuzz.suya       ← choices and loops
├── interp.c, interp.h  ← walks the tree and does what it says
├── lexer.c, lexer.h
├── main.c              ← now runs a .suya file
├── memory.c, memory.h
├── parser.c, parser.h
├── price.suya
├── scope.c, scope.h    ← where names and values live
├── test.sh
├── tree.c, tree.h
└── value.c, value.h    ← what a Suya value can be
```

## Common pitfalls and traps
<!-- bite: b9d0ae5c-8841-4c8c-8d01-9ca5b76907a3 -->

1. **Forgetting the plus 1.** The 0 at the end needs a byte too.
2. **Using `%` on a `double`.** C only allows `%` for whole numbers, so we call `fmod`.
3. **Printing numbers with `%f`.** You'd get `3000.000000`.

## Check your understanding
<!-- bite: f3814bf4-79a4-4264-b46f-1151c1b2f8a6 -->

Try each one before you open the answer.

1. <!-- q: exact id="8a2c33aa" answer="8" -->
   `₦` takes 3 bytes. How many bytes must we ask for to hold the letters of `"₦" + 2500`, with the 0 at the end?

   <details><summary>Answer</summary>

   $$3 + 4 + 1 = \mathbf{8}$$

   Three for `₦`, four digits, and one for the 0.

   </details>

2. <!-- q: mcq id="415ef005" -->
   Why does a text value hold an address and not the letters?

   - [x] A text can have any length, but every value must have the same size
   - [ ] C can't put letters in a struct
   - [ ] Addresses are easier to print

   <details><summary>Answer</summary>

   Every `Value` takes 16 bytes. A long text doesn't fit there, so the value keeps its address.

   </details>

3. <!-- q: exact id="c7d35f13" answer="1" -->
   What does this print? `let n = 1; { let n = 3; } print n;`

   <details><summary>Answer</summary>

   **1**. The inner `let` makes a new name in its own scope, and the outer `n` never changes.

   </details>

4. <!-- q: open id="aefdfa3a" -->
   What does `snprintf(NULL, 0, …)` give you, and why is that useful?

   <details><summary>Answer</summary>

   Model answer: it writes nothing and returns the length the text would have. So we can measure first, ask for exactly enough memory, then write.

   </details>

## Practice — independent task
<!-- bite: a508ab39-d806-4f41-ba53-f6d3b48633d0 -->

Let a text be repeated: `"ha" * 3` should give `hahaha`.

1. Write the test first, and one for `"ha" * 0`.
2. Work out how many bytes you need before you ask for them.
3. Decide what `"ha" * -1` should do, and test that too.

Work in a copy of the folder, because `"rice" * 2` is a mistake in the lessons after this.

**Done when** your tests pass and the size you ask for is exact.

## Before moving on
<!-- bite: 6db76a3d-ae1c-4d06-9645-beeb783dbde0 -->

You're ready when you can explain the difference between a number value and a text value, and name two things we never freed.

**Next:** [[practicals/dynamically-typed-programming-language-in-c/04-when-can-you-free-it/index|When Can You Free It?]]. Functions that remember things are coming, and they make the question of `free` much harder.

## Related
<!-- bite: 5935217d-fed4-4459-b9a2-2d5ce1607265 -->

- [[practicals/dynamically-typed-programming-language-in-rust/03-sharing-a-scope/index|Sharing a Scope]]: the same step in Rust, where `Rc` counts who is still using a scope.
- [[practicals/dynamically-typed-programming-language-in-go/03-running-programs/index|Running Programs]]: the same step in Go, where nobody has to ask.

## About this lesson
<!-- bite: 96527374-a774-4b17-8606-2f43f4b12629 -->

**Level:** Intermediate. Part 3 of 6 on writing a language in C. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed.
