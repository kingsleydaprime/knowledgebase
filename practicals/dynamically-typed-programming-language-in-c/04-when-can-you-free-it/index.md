---
id: 420a3b45-5b94-4043-80e3-9492a0692d70
---

# When Can You Free It?

**Memory can be freed when nothing will use it again, and a function that remembers things makes that moment hard to see.**

## Before you start
<!-- bite: 81ef216f-407e-4d40-acd7-50810a9c2b8c -->

You need the running interpreter from [[practicals/dynamically-typed-programming-language-in-c/03-asking-for-memory/index|Asking for Memory]], and [[languages/04-c/11-undefined-behaviour|Undefined Behaviour]] for what happens when C is used wrongly.

After this lesson you will be able to:

- add functions and closures by following GCC's errors;
- explain why a scope can outlive the code that made it;
- recognise a use after free.

## What a Suya function is made of
<!-- bite: aa9bc60f-f8c1-412f-9e9f-794295f6d01c -->

A function is two things together: its code, and the scope it was made in.

> **A closure is a function together with the environment in which it was defined, so that it can use variables from that environment even after the surrounding code has finished.**

The **environment** is the scope: the list of names. So a closure is code with an arrow to the scope where it was born. In C that's a struct with two pointers.

"Even after the surrounding code has finished." Keep those words in mind. They're about to cause trouble.

## Think of it like this
<!-- bite: f7b088e4-d884-4d3f-bc7e-f4411b0ccf59 -->

You rent a room for a weekend party. On Sunday you hand back the key, and the owner gives the room to someone else. Fine.

But you had told a friend, "my speaker is in room 5, use it any time". On Tuesday your friend walks in. The room is still there, but it's somebody else's now.

Handing back the key is `free`. Your friend's note is a pointer.

Where the picture stops working: your friend would notice the strangers. A C program carries on as if nothing happened.

## Where we stopped
<!-- bite: 7835aca4-fcac-4456-a8b8-5144a6a02356 -->

Suya has names, choices and loops, and it never frees a text or a scope. This is the program we want next, `orders.suya`, where each table keeps its own count:

```text
# One counter for each table. Each one remembers its own number.
fn make_counter(table) {
    let orders = 0;
    fn add() {
        orders = orders + 1;
        return table + ": " + orders;
    }
    return add;
}

let table_one = make_counter("Table 1");
let table_two = make_counter("Table 2");
print table_one();
print table_one();
print table_two();

fn fib(n) {
    if n < 2 { return n; }
    return fib(n - 1) + fib(n - 2);
}
print fib(20);
```

![table_one and table_two are two functions with the same code, and each one points to its own scope: Table 1 has orders = 2 and Table 2 has orders = 1](../../images/suya-closures.svg)

## Step 1: new pieces of the tree
<!-- bite: 9a602020-8662-4267-b3f1-78e6989843e4 -->

In `tree.h`, add this to `NodeKind`, after `NODE_BINARY`:

```c
    NODE_CALL,
```

These two after `NODE_WHILE`:

```c
    NODE_FN,
    NODE_RETURN,
```

And these two lines inside the union:

```c
        struct { Node *callee, *args; } call;
```

```c
        struct { Slice name; Node *params, *body; } function; // FN
```

`callee` is the thing being called. `args` and `params` are lists, joined by `next`, like the statements in a block.

## Step 2: let the compiler lead
<!-- bite: da035f6b-768b-495d-8444-a6598a8841fc -->

Now run `make` and read. This is part of what GCC said:

```text
tree.c:52:5: error: enumeration value ‘NODE_CALL’ not handled in switch [-Werror=switch]
tree.c:52:5: error: enumeration value ‘NODE_FN’ not handled in switch [-Werror=switch]
tree.c:52:5: error: enumeration value ‘NODE_RETURN’ not handled in switch [-Werror=switch]
```

There are nine: three new kinds, forgotten in three places, `show`, `exec` and `eval`. That's our list of work, and it's why we never wrote a `default`.

Rust does this without being asked. C does it because we asked, with one flag.

## Step 3: showing the new pieces
<!-- bite: 5d8dcc09-6ba4-42b4-a6d3-e919297b1c39 -->

In `tree.c`, add this after the case for `NODE_BINARY`:

```c
    case NODE_CALL:
        printf("(call");
        show_list(node->as.call.callee);
        show_list(node->as.call.args);
        break;
```

And this after the one for `NODE_WHILE`:

```c
    case NODE_FN:
        printf("(fn ");
        show_slice(node->as.function.name);
        show_list(node->as.function.params);
        show_list(node->as.function.body);
        break;
    case NODE_RETURN:
        printf("(return");
        show_list(node->as.child);
        break;
```

## Step 4: reading functions
<!-- bite: 5e724a74-09b7-40f4-8369-a45a60f17453 -->

In `parser.c`, add this above `statement`:

```c
static Node *function(Parser *p, int line) {
    Node *node = new_node(NODE_FN, line);
    node->as.function.name = name(p);
    Node **end = &node->as.function.params;
    expect(p, "(");
    while (!sees(p, ")")) {
        if (node->as.function.params != NULL) expect(p, ",");
        *end = new_node(NODE_NAME, p->token.line);
        (*end)->as.text = name(p);
        end = &(*end)->next;
    }
    expect(p, ")");
    node->as.function.body = block(p);
    return node;
}
```

In `statement`, add this line after the one for `{`:

```c
    if (match(p, "fn")) return function(p, line);
```

And this before the last `else`:

```c
    } else if (match(p, "return")) {
        node = new_node(NODE_RETURN, line);
        node->as.child = sees(p, ";") ? new_node(NODE_NIL, line) : expression(p);
```

A bare `return;` gives `nil`.

## Step 4: reading calls
<!-- bite: 6a25fe67-dcb6-473a-9f9b-4354a3b89e9f -->

Still in `parser.c`, add this above `unary`:

```c
/// A value, then any calls after it: make("Table 1")()
static Node *call(Parser *p) {
    Node *left = primary(p);
    while (sees(p, "(")) {
        Node *node = new_node(NODE_CALL, next(p).line);
        node->as.call.callee = left;
        Node **end = &node->as.call.args;
        while (!sees(p, ")")) {
            if (node->as.call.args != NULL) expect(p, ",");
            *end = expression(p);
            end = &(*end)->next;
        }
        expect(p, ")");
        left = node;
    }
    return left;
}
```

Then, in the first line of `unary`, change `primary(p)` to `call(p)`.

The `while` is there because a call can give back a function, which you can call too: `make("Table 1")()`.

## Step 5: a function is a value
<!-- bite: 7837fed3-0963-4b10-b86d-158436389cb8 -->

In `value.h`, add `#include "tree.h"` below the other two, with an empty line between, and `typedef struct Scope Scope;` below that. Above `ValueKind`, add:

```c
/// A function's code, and the scope it was made in.
typedef struct {
    const Node *code;
    Scope *home;
} Function;
```

Then put `VALUE_FUNCTION` at the end of `ValueKind`, a new line in the union, and a new function in the list below:

```c
        Function *function;
```

```c
Value new_function(const Node *code, Scope *home);
```

`Scope` now has its name in `value.h`, so change `scope.h` to use it. The struct starts with `struct Scope {` and ends with `Scope *parent;` and `};`:

```c
/// The names made in one place, and an arrow to the scope outside.
struct Scope {
    Entry *names;
    Scope *parent;
};
```

## Step 5: making and showing one
<!-- bite: c93e68d0-9fc0-4fff-b8be-c8e960a8325c -->

In `value.c`, add this below `new_text`:

```c
Value new_function(const Node *code, Scope *home) {
    Function *function = allocate(sizeof(Function));
    function->code = code;
    function->home = home;
    return (Value){VALUE_FUNCTION, {.function = function}};
}
```

And one case each for `equal` and `write_value`, at the end of their switches:

```c
    case VALUE_FUNCTION:
        return a.as.function == b.as.function;
```

```c
    case VALUE_FUNCTION: {
        Slice name = value.as.function->code->as.function.name;
        return snprintf(out, size, "<fn %.*s>", name.length, name.start);
    }
```

## Step 6: leaving a function early
<!-- bite: fa46f9a1-e700-4599-a227-a664f6da7a58 -->

`return` may sit inside a loop inside an `if`. All of them must stop, and the value must travel out.

C has no exceptions, and a function returns only one thing. So `exec` now returns a `Flow`: `FLOW_NEXT` for "carry on", or `FLOW_RETURN` for "we are leaving". The value goes into `result`, a pointer the caller gave us. This is called an **out-parameter**, and you'll see it all over C.

## Step 6: the new evaluator
<!-- bite: 74dc1d69-4472-4779-a08d-5a8db43809f7 -->

Replace `interp.c` with this:

```c
#include "interp.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>

#include "error.h"
#include "scope.h"

#define MAX_DEPTH 1000

static int depth = 0; // how many Suya calls we are inside

/// What a statement tells the code around it to do next.
typedef enum { FLOW_NEXT, FLOW_RETURN } Flow;

static Flow exec(const Node *node, Scope *scope, Value *result);
static Value eval(const Node *node, Scope *scope);

static Value nil(void) { return (Value){.kind = VALUE_NIL}; }
static Value truth(bool b) { return (Value){VALUE_BOOL, {.truth = b}}; }
static Value number(double n) { return (Value){VALUE_NUMBER, {.number = n}}; }

/// Does statements in order, and stops early at a return.
static Flow exec_all(const Node *node, Scope *scope, Value *result) {
    for (; node != NULL; node = node->next) {
        if (exec(node, scope, result) == FLOW_RETURN) return FLOW_RETURN;
    }
    return FLOW_NEXT;
}

/// Does one statement. A return leaves its value in result.
static Flow exec(const Node *node, Scope *scope, Value *result) {
    switch (node->kind) {
    case NODE_LET:
        define(scope, node->as.assign.name, eval(node->as.assign.value, scope), node->line);
        return FLOW_NEXT;
    case NODE_PRINT: {
        char *chars = value_chars(eval(node->as.child, scope));
        puts(chars);
        free(chars);
        return FLOW_NEXT;
    }
    case NODE_EXPR:
        eval(node->as.child, scope);
        return FLOW_NEXT;
    case NODE_BLOCK: {
        Scope *inner = new_scope(scope);
        return exec_all(node->as.child, inner, result);
    }
    case NODE_IF:
        if (truthy(eval(node->as.choice.cond, scope))) {
            return exec(node->as.choice.then, scope, result);
        }
        if (node->as.choice.otherwise == NULL) return FLOW_NEXT;
        return exec(node->as.choice.otherwise, scope, result);
    case NODE_WHILE:
        while (truthy(eval(node->as.loop.cond, scope))) {
            if (exec(node->as.loop.body, scope, result) == FLOW_RETURN) return FLOW_RETURN;
        }
        return FLOW_NEXT;
    case NODE_FN:
        define(scope, node->as.function.name, new_function(node, scope), node->line);
        return FLOW_NEXT;
    case NODE_RETURN:
        *result = eval(node->as.child, scope);
        return FLOW_RETURN;
    case NODE_NIL:
    case NODE_BOOL:
    case NODE_NUMBER:
    case NODE_TEXT:
    case NODE_NAME:
    case NODE_ASSIGN:
    case NODE_UNARY:
    case NODE_BINARY:
    case NODE_CALL:
        break; // the parser puts these inside a NODE_EXPR
    }
    return FLOW_NEXT;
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

static int count(const Node *node) {
    int total = 0;
    for (; node != NULL; node = node->next) total++;
    return total;
}

static Value call(const Node *node, Scope *scope) {
    int line = node->line;
    Value callee = eval(node->as.call.callee, scope);
    if (callee.kind != VALUE_FUNCTION) fail(line, "only functions can be called");
    const Node *code = callee.as.function->code;
    Slice name = code->as.function.name;
    const Node *param = code->as.function.params;
    const Node *arg = node->as.call.args;
    if (count(arg) != count(param)) {
        fail(line, "%.*s needs %d values, but got %d", name.length, name.start,
             count(param), count(arg));
    }

    Scope *inner = new_scope(callee.as.function->home);
    for (; param != NULL; param = param->next, arg = arg->next) {
        define(inner, param->as.text, eval(arg, scope), code->line);
    }

    if (depth == MAX_DEPTH) {
        fail(line, "%.*s called itself too many times", name.length, name.start);
    }
    depth++;
    Value result = nil();
    exec_all(code->as.function.body->as.child, inner, &result);
    depth--;
    return result;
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
    case NODE_CALL:
        return call(node, scope);
    case NODE_LET:
    case NODE_PRINT:
    case NODE_EXPR:
    case NODE_BLOCK:
    case NODE_IF:
    case NODE_WHILE:
    case NODE_FN:
    case NODE_RETURN:
        break; // statements have no value
    }
    return nil();
}

void run(const Node *program) {
    Scope *outermost = new_scope(NULL);
    Value ignored = nil();
    exec_all(program, outermost, &ignored);
}
```

`call` makes the new scope with the function's **home** as its parent, not the place where it was called. That's the whole secret of closures.

## Step 7: run it and test it
<!-- bite: 3bd19761-ec31-4e65-9445-31638f8dfcf0 -->

```bash
make
./suya orders.suya
```

```text
Table 1: 1
Table 1: 2
Table 2: 1
6765
```

Each table has its own count. In `test.sh`, add these after the check for `false and 1 / 0`:

```sh
check 'fn f() {} print f(); print f;' 'nil
<fn f>'
check 'fn f() { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();' '3'
check 'fn fib(n) { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);' '6765'
check 'fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
let a = make(); let b = make(); a(); a(); print a(); print b();' '3
1'
check 'let x = "outside"; fn show() { print x; }
fn go() { let x = "inside"; show(); } go();' 'outside'
```

And these at the end of the checks:

```sh
check 'fn f(a) {}
f();' 'line 2: f needs 1 values, but got 0'
check 'fn f() { return f(); } f();' 'line 1: f called itself too many times'
```

```text
18 passed, 0 failed
```

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-c/04-when-can-you-free-it/labs/c) beside this lesson.

## Step 8: the easy fix
<!-- bite: 7d3be309-2e2b-4ad7-9579-3ba527d1abe3 -->

Now the leak. A scope belongs to a block or a call. So when that ends, free its names, then the scope. It sounds right. We tried it in a copy, adding `free_scope(inner);` at the end of the block's case and at the end of `call`.

FizzBuzz still worked. Then we ran this:

```text
fn make() {
    let n = 0;
    fn up() { n = n + 1; return n; }
    return up;
}
let a = make();
print a();
```

It should print 1. Ours printed nothing and never stopped.

## Step 8: why it never stopped
<!-- bite: 9a0685ad-2497-4b53-ae51-c051a7371553 -->

1. `make` ended, so its scope was freed.
2. But `a` is the function `up`, and its `home` still points to that scope.
3. Calling `a` asked for a new scope. `calloc` gave us the piece of memory we had just freed.
4. So the new scope's parent was **itself**. Looking for `n` went round and round.

![After make ends, its scope is freed, but the function up still points to it. The next scope is given the same memory, so its parent is itself](../../images/suya-c-dangling.svg)

> **A use after free is an error in which a program uses memory through a pointer after that memory has been freed.**

It is undefined behaviour, so your computer may do something else: crash, print rubbish, or even print 1. That last one is the worst.

## So when?
<!-- bite: bf3a59cc-0a33-4b80-96ef-ec262047a17e -->

The scope of `make` must live as long as `up` lives. `up` lives as long as someone can call it. And that depends on what the Suya program does while it runs. No line in our C code is the right place for that `free`.

So we take the easy fix out again, and leak. How bad is it? Save this as `busy.suya`:

```text
# Makes a new text a million times, and keeps only the last one.
let i = 0;
let plate = "";
while i < 1000000 {
    plate = "plate " + i;
    i = i + 1;
}
print plate;
```

```bash
/usr/bin/time -f '%M KB' ./suya busy.suya
```

```text
plate 999999
95780 KB
```

94 MB, to remember one short text. A program that ran all day would eat the whole computer.

## Your project so far
<!-- bite: c8db4461-6dc4-421d-b51b-e8b20029618d -->

```text
suya/
├── Makefile
├── busy.suya           ← makes a lot of rubbish
├── error.c, error.h
├── fizzbuzz.suya
├── interp.c, interp.h  ← now calls functions
├── lexer.c, lexer.h
├── main.c
├── memory.c, memory.h
├── orders.suya         ← functions that remember
├── parser.c, parser.h  ← now reads fn, return and calls
├── price.suya
├── scope.c, scope.h
├── test.sh
├── tree.c, tree.h
└── value.c, value.h    ← a function is a value too
```

## Common pitfalls and traps
<!-- bite: 0cc4913e-2411-4aa3-ac82-80e3f11eb83e -->

1. **Using the caller's scope as the parent.** Then `show` would print `inside`, and functions would change meaning depending on who calls them.
2. **Thinking a use after free always crashes.** Ours hung. Another may give the right answer for a year.
3. **Copying the names into the function.** Two functions made in the same scope must see each other's changes, so they need the same scope.

## Check your understanding
<!-- bite: e5bc4867-ecc3-45dd-bac6-494c2583a071 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a949a355" -->
   When a function is called, what is the parent of its new scope?

   - [ ] The scope where it was called
   - [x] The scope where it was made
   - [ ] Always the outermost scope

   <details><summary>Answer</summary>

   Its home: the scope where it was made. That's how `add` still finds `orders`.

   </details>

2. <!-- q: exact id="82b3904c" answer="2" -->
   What does this print?

   ```text
   fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
   let a = make();
   let b = make();
   a();
   b();
   print a();
   ```

   <details><summary>Answer</summary>

   **2**. `a` and `b` have different scopes, so calling `b` doesn't change the count in `a`.

   </details>

3. <!-- q: open id="c7653c78" -->
   Why can't we free a scope when its block ends?

   <details><summary>Answer</summary>

   Model answer: a function made inside the block keeps a pointer to the scope, and that function may be called later. If the scope is gone, the call uses memory that was freed.

   </details>

4. <!-- q: open id="236feb55" -->
   Our program with the use after free never stopped. A friend runs it and gets the right answer. Is the program fine on their computer?

   <details><summary>Answer</summary>

   Model answer: no. It is undefined behaviour, so anything may happen, including the right answer. A change of compiler or flags can break it.

   </details>

## Practice — independent task
<!-- bite: 694f185e-0c43-48fb-9c0a-4d1fad3f57b3 -->

Break it yourself, in a copy of the folder.

1. Write `free_scope` in `scope.c`: free each `Entry`, then the scope. Save `next` before you free an entry.
2. Call it only when a **block** ends, not a call.
3. Find the shortest Suya program that this breaks. You need a function that leaves its block.

**Done when** you have such a program, and can draw which pointer goes to freed memory.

## Before moving on
<!-- bite: 91c60a19-2c35-4620-9f21-ffa94c8074c1 -->

You're ready when you can say why no fixed line in the C code can free a scope.

**Next:** [[practicals/dynamically-typed-programming-language-in-c/05-finding-what-is-still-used/index|Finding What Is Still Used]]. If we can't know the moment, we can look from time to time and see what nobody can reach.

## Related
<!-- bite: 50944a95-08b3-4861-beba-6bbbd73c85b4 -->

- [[practicals/dynamically-typed-programming-language-in-rust/04-following-the-compiler/index|Following the Compiler]]: the same functions in Rust.
- [[practicals/dynamically-typed-programming-language-in-go/04-functions-that-remember/index|Functions That Remember]]: the same functions in Go.
- [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]]: AddressSanitizer, a tool that names the line of a use after free.

## About this lesson
<!-- bite: 7f4ccbe8-26be-4af3-8e6a-e9bbb28f2ade -->

**Level:** Advanced. Part 4 of 6 on writing a language in C. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed. The scope that became its own parent was confirmed in a debugger.
