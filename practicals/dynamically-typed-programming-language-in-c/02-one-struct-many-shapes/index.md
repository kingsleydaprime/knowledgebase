---
id: 8e330090-40de-4d2f-a44b-179113e3a2a7
---

# One Struct, Many Shapes

**C can keep several kinds of thing in the same piece of memory, as long as you write down which kind is in there now.**

## Before you start
<!-- bite: 16a1822b-6a2b-4304-946c-f04a62555cf8 -->

You need the lexer from [[practicals/dynamically-typed-programming-language-in-c/01-words-that-point/index|Words That Point]], and unions from [[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]].

After this lesson you will be able to:

- describe a program as a tree of tagged unions;
- write a parser that knows `*` goes before `+`;
- give back a whole tree's memory in one go.

## What a parser in C is
<!-- bite: 0720aeed-372a-4b12-89d6-6fa5977c6c0b -->

In `1 + 2 * 3`, the `*` must take the `2` before the `+` does. A row of tokens can't say that. A tree can, because whatever is lower gets done first.

![The tree for 1 plus 2 times 3: plus is at the top with 1 on its left and times on its right, and times has 2 and 3 below it](../../images/suya-tree-precedence.svg)

The part that builds this tree is the **parser**, and the tree is called an **abstract syntax tree**, or **AST**. We'll write it with brackets, the operator first: `(+ 1 (* 2 3))`.

But look at the pieces. One is a number. Another is a `+` with two sides. An `if` has three parts. How do you put them all in one tree, in a language where every struct has one fixed shape?

## Think of it like this
<!-- bite: 75ca907e-27a8-40c7-aa1d-9127d21a0ab0 -->

A shop uses one size of carton for everything. Today it holds shoes, tomorrow cups. From outside all cartons look the same, so someone writes on each: SHOES. You read the label first, then you know what you'll find.

The carton is the memory. The label is a field called `kind`.

Where the picture stops working: if the label is wrong, you'd notice when you open the box. C doesn't notice. It will happily read a number as if it were an address.

## Where we stopped
<!-- bite: 83e53b2c-46c5-42d3-8f5b-d0b6b64b0534 -->

`lexer.c` hands out one token each time you call `next_token`.

## The tagged union
<!-- bite: ad58d2b3-2735-4e70-9ece-1ad03cd92bcc -->

A **union** is a struct whose fields all sit in the same place. It's as big as its biggest field, and only one field is in use at a time. It doesn't remember which.

So we put a **tag** beside it.

> **A tagged union is a data structure that can hold a value of one of several types, together with a tag that says which type it currently holds.**

![Three nodes with the same size: each starts with kind, line and next, and the shared part holds 2.5 for a number, start and length for a name, and op, left and right for a binary](../../images/suya-c-union.svg)

Rust's `enum` is exactly this, with a compiler that checks the tag for you. Here the check is your job.

## Step 1: memory that never says no
<!-- bite: 41fded17-0d66-4220-a5ad-8349a56ff8dc -->

`malloc` gives back `NULL` when there's no memory left, and forgetting to check is a classic mistake. We check once, in one place. Save this as `memory.h`:

```c
#ifndef MEMORY_H
#define MEMORY_H

#include <stddef.h>

void *allocate(size_t size);

#endif
```

And this as `memory.c`:

```c
#include "memory.h"

#include <stdio.h>
#include <stdlib.h>

/// malloc that never gives back NULL. The memory starts as zeros.
void *allocate(size_t size) {
    void *memory = calloc(1, size);
    if (memory == NULL) {
        fprintf(stderr, "no memory left\n");
        exit(1);
    }
    return memory;
}
```

`calloc` is `malloc` that also fills the memory with zeros, so every pointer we haven't set yet is `NULL`. We'll lean on that in the parser.

## Step 2: the tree
<!-- bite: 3b70f471-10a9-46c1-bf1c-745308bf96a8 -->

Save this as `tree.h`:

```c
#ifndef TREE_H
#define TREE_H

#include "lexer.h"

typedef enum {
    // Expressions: pieces that have a value.
    NODE_NIL,
    NODE_BOOL,
    NODE_NUMBER,
    NODE_TEXT,
    NODE_NAME,
    NODE_ASSIGN,
    NODE_UNARY,
    NODE_BINARY,
    // Statements: pieces that do something.
    NODE_LET,
    NODE_PRINT,
    NODE_EXPR,
    NODE_BLOCK,
    NODE_IF,
    NODE_WHILE,
} NodeKind;

typedef enum {
    OP_OR, OP_AND, OP_EQUAL, OP_NOT_EQUAL,
    OP_LESS, OP_LESS_EQUAL, OP_MORE, OP_MORE_EQUAL,
    OP_ADD, OP_SUBTRACT, OP_MULTIPLY, OP_DIVIDE, OP_REMAINDER,
    OP_NOT, // only ever on its own: !ready
} Op;

/// How each operator is written, in the same order as Op.
extern const char *OP_TEXT[];

typedef struct Node Node;

/// One piece of the tree. kind says which part of the union is in use.
struct Node {
    NodeKind kind;
    int line;
    Node *next; // the one after it, in the same list
    union {
        bool truth;    // BOOL
        double number; // NUMBER
        Slice text;    // TEXT, NAME
        Node *child;   // the one piece inside; for BLOCK, its first statement
        struct { Slice name; Node *value; } assign; // ASSIGN, LET
        struct { Op op; Node *right; } unary;
        struct { Op op; Node *left, *right; } binary;
        struct { Node *cond, *then, *otherwise; } choice; // IF; otherwise may be NULL
        struct { Node *cond, *body; } loop;               // WHILE
    } as;
};

Node *new_node(NodeKind kind, int line);
void free_tree(void);
void show(const Node *node);

#endif
```

A node can't hold another node directly: its size would never end, and GCC says `field 'left' has incomplete type`. It holds a pointer, which always has the same size.

## Step 2: lists without a list
<!-- bite: 7224c2fe-3129-4755-972c-e8ab56d5366e -->

A block has any number of statements, and C has no list. So each node has a `next`: the node that comes after it.

![A block points to its first statement, let, whose next is print, whose next is NULL](../../images/suya-c-list.svg)

> **A linked list is a sequence of nodes in which each node stores a pointer to the next one.**

It costs one pointer per node, and nothing has to grow or move.

## Step 3: who frees the tree?
<!-- bite: 5243eea0-d581-4cb9-8827-7721c4494561 -->

Every `malloc` needs a `free`. A program of a thousand lines has thousands of nodes. Must we visit each one?

Ask a better question: **when** does each node die? They're all needed until the program ends, and then none is. Things that die together can be freed together.

> **An arena is a region of memory from which many objects are allocated and which is freed all at once.**

So we take memory in big chunks of 256 nodes and hand them out one by one. To clean up, we free the chunks. An arena is also quick, because most new nodes are just "the next one in the chunk".

## Step 3: the arena, and showing a tree
<!-- bite: c43181fb-3b68-4ea9-ad31-1973062536b9 -->

Save this as `tree.c`:

```c
#include "tree.h"

#include <stdio.h>
#include <stdlib.h>

#include "memory.h"

const char *OP_TEXT[] = {"or", "and", "==", "!=", "<", "<=", ">",
                         ">=", "+",   "-",  "*",  "/", "%",  "!"};

/// Nodes are made 256 at a time, and all freed together.
typedef struct Chunk {
    struct Chunk *older;
    int used;
    Node nodes[256];
} Chunk;

static Chunk *chunks = NULL;

Node *new_node(NodeKind kind, int line) {
    if (chunks == NULL || chunks->used == 256) {
        Chunk *chunk = allocate(sizeof(Chunk));
        chunk->older = chunks;
        chunks = chunk;
    }
    Node *node = &chunks->nodes[chunks->used++];
    node->kind = kind;
    node->line = line;
    return node;
}

void free_tree(void) {
    while (chunks != NULL) {
        Chunk *older = chunks->older;
        free(chunks);
        chunks = older;
    }
}

static void show_slice(Slice slice) { printf("%.*s", slice.length, slice.start); }

/// Shows every node in a list, with a space before each.
static void show_list(const Node *node) {
    for (; node != NULL; node = node->next) {
        printf(" ");
        show(node);
    }
}

/// Writes a piece with brackets around it: (+ 1 (* 2 3))
void show(const Node *node) {
    switch (node->kind) {
    case NODE_NIL:
        printf("nil");
        return;
    case NODE_BOOL:
        printf("%s", node->as.truth ? "true" : "false");
        return;
    case NODE_NUMBER:
        printf("%g", node->as.number);
        return;
    case NODE_TEXT:
        printf("\"%.*s\"", node->as.text.length, node->as.text.start);
        return;
    case NODE_NAME:
        show_slice(node->as.text);
        return;
    case NODE_EXPR:
        show(node->as.child);
        return;
    case NODE_ASSIGN:
    case NODE_LET:
        printf(node->kind == NODE_LET ? "(let " : "(= ");
        show_slice(node->as.assign.name);
        show_list(node->as.assign.value);
        break;
    case NODE_UNARY:
        printf("(%s", OP_TEXT[node->as.unary.op]);
        show_list(node->as.unary.right);
        break;
    case NODE_BINARY:
        printf("(%s", OP_TEXT[node->as.binary.op]);
        show_list(node->as.binary.left);
        show_list(node->as.binary.right);
        break;
    case NODE_PRINT:
        printf("(print");
        show_list(node->as.child);
        break;
    case NODE_BLOCK:
        printf("(block");
        show_list(node->as.child);
        break;
    case NODE_IF:
        printf("(if");
        show_list(node->as.choice.cond);
        show_list(node->as.choice.then);
        show_list(node->as.choice.otherwise);
        break;
    case NODE_WHILE:
        printf("(while");
        show_list(node->as.loop.cond);
        show_list(node->as.loop.body);
        break;
    }
    printf(")");
}
```

Notice that `switch` has no `default`. It's on purpose: thanks to `-Werror=switch`, GCC refuses to build if we forget a kind. A `default` would switch that help off. We'll use it in [[practicals/dynamically-typed-programming-language-in-c/04-when-can-you-free-it/index|lesson 4]].

## Step 4: who holds tighter?
<!-- bite: c8494665-e2ac-43cf-855f-de427072920d -->

Each operator gets a strength: `+` is 5 and `*` is 6. The function `binary(min)` reads operators, but only those with strength `min` or more. For the right side it calls itself with the operator's strength **plus 1**.

That "plus 1" is what makes equal operators go from the left. Let's trace both cases.

## Worked example 1: 1 + 2 * 3
<!-- bite: a50f3335-b540-4f6d-8053-010ba868c6f2 -->

1. `binary(1)` reads `1`, then sees `+`, strength 5. 5 is at least 1, so take it.
2. For the right side, call `binary(6)`.
3. `binary(6)` reads `2`, then sees `*`, strength 6. 6 is at least 6, so take it.
4. Its right side is `binary(7)`, which gives `3`.
5. `binary(6)` gives back `(* 2 3)`.
6. The answer is **`(+ 1 (* 2 3))`**.

## Worked example 2: 10 - 3 - 2
<!-- bite: 0045fd94-ee7b-44d8-bf85-ae05d84ad1f8 -->

1. `binary(1)` reads `10`, then sees `-`, strength 5. Take it.
2. For the right side, call `binary(6)`.
3. `binary(6)` reads `3`, then sees `-`, strength 5. 5 is **not** at least 6, so it stops and gives back `3`.
4. `binary(1)` has `(- 10 3)`. It loops, takes the second `-`, and reads `2`.
5. The answer is **`(- (- 10 3) 2)`**, which is 5.

![The tree for 10 minus 3 minus 2: the lower minus has 10 and 3, and the top minus takes that answer and 2](../../images/suya-tree-left.svg)

## Step 5: the parser
<!-- bite: d09c4bf1-5462-4410-954d-1251c231f53a -->

Save this as `parser.h`:

```c
#ifndef PARSER_H
#define PARSER_H

#include "tree.h"

/// Turns source code into a tree, and returns its first statement.
Node *parse(const char *source);

#endif
```

And this as `parser.c`:

```c
#include "parser.h"

#include <stdlib.h>

#include "error.h"

/// Walks along the tokens. token is the one we are looking at.
typedef struct {
    Lexer lexer;
    Token token;
} Parser;

static Node *statement(Parser *p);
static Node *expression(Parser *p);

// Small helpers do all the walking.

static Token next(Parser *p) {
    Token token = p->token;
    p->token = next_token(&p->lexer);
    return token;
}

static bool sees(Parser *p, const char *word) {
    return p->token.kind == TOKEN_WORD && slice_is(p->token.text, word);
}

static bool match(Parser *p, const char *word) {
    bool found = sees(p, word);
    if (found) next(p);
    return found;
}

_Noreturn static void wanted(Parser *p, const char *what) {
    Slice found = p->token.text;
    if (p->token.kind == TOKEN_END) found = (Slice){"end of file", 11};
    fail(p->token.line, "expected %s but found %.*s", what, found.length, found.start);
}

static void expect(Parser *p, const char *word) {
    if (!match(p, word)) wanted(p, word);
}

static Slice name(Parser *p) {
    if (p->token.kind != TOKEN_NAME) wanted(p, "a name");
    return next(p).text;
}

// Statements.

static Node *block(Parser *p) {
    Node *block = new_node(NODE_BLOCK, p->token.line);
    Node **end = &block->as.child; // where the next statement will hang
    expect(p, "{");
    while (!sees(p, "}") && p->token.kind != TOKEN_END) {
        *end = statement(p);
        end = &(*end)->next;
    }
    expect(p, "}");
    return block;
}

static Node *statement(Parser *p) {
    int line = p->token.line;
    if (sees(p, "{")) return block(p);
    if (match(p, "if")) {
        Node *node = new_node(NODE_IF, line);
        node->as.choice.cond = expression(p);
        node->as.choice.then = block(p);
        if (match(p, "else")) {
            node->as.choice.otherwise = sees(p, "if") ? statement(p) : block(p);
        }
        return node;
    }
    if (match(p, "while")) {
        Node *node = new_node(NODE_WHILE, line);
        node->as.loop.cond = expression(p);
        node->as.loop.body = block(p);
        return node;
    }

    // The rest end with a semicolon.
    Node *node;
    if (match(p, "let")) {
        node = new_node(NODE_LET, line);
        node->as.assign.name = name(p);
        expect(p, "=");
        node->as.assign.value = expression(p);
    } else if (match(p, "print")) {
        node = new_node(NODE_PRINT, line);
        node->as.child = expression(p);
    } else {
        node = new_node(NODE_EXPR, line);
        node->as.child = expression(p);
    }
    expect(p, ";");
    return node;
}

// Expressions.

/// How tightly each operator holds the values beside it, in the same order as Op.
static const int STRENGTH[] = {1, 2, 3, 3, 4, 4, 4, 4, 5, 5, 6, 6, 6};

static Node *primary(Parser *p) {
    int line = p->token.line;
    Node *node;
    if (match(p, "(")) {
        node = expression(p);
        expect(p, ")");
        return node;
    }
    if (match(p, "nil")) return new_node(NODE_NIL, line);
    if (sees(p, "true") || sees(p, "false")) {
        node = new_node(NODE_BOOL, line);
        node->as.truth = sees(p, "true");
    } else if (p->token.kind == TOKEN_NUMBER) {
        node = new_node(NODE_NUMBER, line);
        node->as.number = strtod(p->token.text.start, NULL);
    } else if (p->token.kind == TOKEN_TEXT || p->token.kind == TOKEN_NAME) {
        node = new_node(p->token.kind == TOKEN_TEXT ? NODE_TEXT : NODE_NAME, line);
        node->as.text = p->token.text;
    } else if (p->token.kind == TOKEN_END) {
        fail(line, "the program stopped where I expected a value");
    } else {
        wanted(p, "a value");
    }
    next(p);
    return node;
}

static Node *unary(Parser *p) {
    if (!sees(p, "-") && !sees(p, "!")) return primary(p);
    Node *node = new_node(NODE_UNARY, p->token.line);
    node->as.unary.op = sees(p, "-") ? OP_SUBTRACT : OP_NOT;
    next(p);
    node->as.unary.right = unary(p);
    return node;
}

/// Reads operators that are at least as strong as min.
static Node *binary(Parser *p, int min) {
    Node *left = unary(p);
    for (;;) {
        int op = OP_OR;
        while (op < OP_NOT && !sees(p, OP_TEXT[op])) op++;
        if (op == OP_NOT || STRENGTH[op] < min) return left;
        Node *node = new_node(NODE_BINARY, next(p).line);
        node->as.binary.op = op;
        node->as.binary.left = left;
        node->as.binary.right = binary(p, STRENGTH[op] + 1);
        left = node;
    }
}

static Node *expression(Parser *p) {
    Node *left = binary(p, 1);
    if (!sees(p, "=")) return left;
    int line = next(p).line;
    if (left->kind != NODE_NAME) fail(line, "only a name can go on the left of =");
    Node *node = new_node(NODE_ASSIGN, line);
    node->as.assign.name = left->as.text;
    node->as.assign.value = expression(p);
    return node;
}

Node *parse(const char *source) {
    Parser p = {.lexer = {source, 1}};
    next(&p); // look at the first token
    Node *first = NULL;
    Node **end = &first;
    while (p.token.kind != TOKEN_END) {
        *end = statement(&p);
        end = &(*end)->next;
    }
    return first;
}
```

## Step 5: the pointer to a pointer
<!-- bite: 9790561c-6357-4243-a25e-a94b964974c3 -->

This line in `block` deserves a slow look: `Node **end = &block->as.child;`

`end` isn't a node. It is the **place where the next node's address must be written**. At first that place is the block's `child`. After one statement, it's that statement's `next`.

1. `*end = statement(p);` writes the new node into that place.
2. `end = &(*end)->next;` moves to the new node's own `next`.

Without it, the first statement would need its own `if`. With it, first and tenth are the same. We'll meet this trick again when we free memory.

## Step 6: see the tree
<!-- bite: 80eb49ec-5284-4299-bff2-82a9843303a5 -->

In `main.c`, change `#include "lexer.h"` to `#include "parser.h"`, and replace `main` with this:

```c
int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: suya program.suya\n");
        return 2;
    }
    char *source = read_file(argv[1]);
    for (Node *node = parse(source); node != NULL; node = node->next) {
        show(node);
        printf("\n");
    }
    free_tree();
    free(source);
}
```

`free_tree` comes before `free(source)`, because the names in the tree still point into the source.

```bash
make
./suya price.suya
```

```text
(let price 1500)
(print (* price 2))
```

## Step 7: test it
<!-- bite: 6626e821-2caf-4e0f-8bd7-36be47242da5 -->

In `test.sh`, make the `got=` line simple again, and replace the nine checks:

```sh
#!/bin/sh
# Runs small Suya programs and compares what they print.
suya=$1
file=$(mktemp)
trap 'rm -f "$file"' EXIT
passed=0
failed=0

check() { # check PROGRAM WANTED
    printf '%s' "$1" > "$file"
    got=$("$suya" "$file" 2>&1)
    if [ "$got" = "$2" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s\n  got:    %s\n' "$1" "$2" "$got"
    fi
}

check '1 + 2 * 3;' '(+ 1 (* 2 3))'
check '10 - 3 - 2;' '(- (- 10 3) 2)'
check 'n < 2 or ok;' '(or (< n 2) ok)'
check '(1 + 2) * 3;' '(* (+ 1 2) 3)'
check 'a = b = -c;' '(= a (= b (- c)))'
check 'let x = "rice"; print x;' '(let x "rice")
(print x)'
check 'if a { b; } else if c { d; }' '(if a (block b) (if c (block d)))'

check 'let price = 5
print price;' 'line 2: expected ; but found print'
check 'let = 5;' 'line 1: expected a name but found ='
check 'print 1 +' 'line 1: the program stopped where I expected a value'
check '1 = 2;' 'line 1: only a name can go on the left of ='

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
```

```text
11 passed, 0 failed
```

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-c/02-one-struct-many-shapes/labs/c) beside this lesson.

## Your project so far
<!-- bite: ca0704ae-01bc-40f6-bb66-90f7b76f08a5 -->

```text
suya/
├── Makefile
├── error.c, error.h
├── lexer.c, lexer.h
├── main.c              ← now prints the tree
├── memory.c, memory.h  ← asks for memory, and never gives back NULL
├── parser.c, parser.h  ← builds the tree
├── price.suya
├── test.sh
└── tree.c, tree.h      ← the pieces of the tree, and the arena
```

## Common pitfalls and traps
<!-- bite: a8ad7f77-402a-4329-bf46-82e86d713e31 -->

1. **Reading the wrong part of a union.** If `kind` says `NODE_NAME`, reading `as.number` gives nonsense and no error.
2. **Adding a `default` to be tidy.** It hides the list of places you forgot.
3. **Letting `OP_TEXT`, `STRENGTH` and `Op` drift apart.** They must stay in the same order, because the operator's number picks the row.

## Check your understanding
<!-- bite: de4a0cf5-8212-411c-a753-2a1b4d645eed -->

Try each one before you open the answer.

1. <!-- q: mcq id="918d8697" -->
   A union has a `double` (8 bytes) and a struct of two pointers (16 bytes). How much memory does the union take on a normal laptop?

   - [ ] 8 bytes
   - [x] 16 bytes
   - [ ] 24 bytes

   <details><summary>Answer</summary>

   All the fields share one place, so it's as big as the biggest one: 16 bytes.

   </details>

2. <!-- q: gap id="3e09c7ac" answers="tag|kind|label;arena" -->
   A union doesn't know what it holds, so we store a ___ beside it. Memory that is handed out in pieces and freed all at once is called an ___.

   <details><summary>Answer</summary>

   A tag (ours is called `kind`), and an arena.

   </details>

3. <!-- q: exact id="75af19ae" answer="(- (* 8 2) 5)" -->
   Write the tree for `8 * 2 - 5` with brackets, the operator first.

   <details><summary>Answer</summary>

   **`(- (* 8 2) 5)`**. `*` is stronger, so it takes the 8 and the 2 first.

   </details>

4. <!-- q: open id="5ee0bd9b" -->
   Why can all the nodes be freed at once, without visiting each one?

   <details><summary>Answer</summary>

   Model answer: they all live until the program ends and none is needed after that. Since they die together, we take them from big chunks and free the chunks.

   </details>

## Practice — independent task
<!-- bite: d9c28565-4744-42ca-86d7-51f733d61e2a -->

Add a power operator, `^`, that is stronger than `*`. It should go from the **right**: `2 ^ 3 ^ 2` means `2 ^ (3 ^ 2)`.

1. Write the test first: `2 ^ 3 ^ 2;` should give `(^ 2 (^ 3 2))`.
2. Add it to the symbols, `Op`, `OP_TEXT` and `STRENGTH`.
3. Look at the "plus 1" in `binary`. What should happen to it for `^`?

Work in a copy of the folder, so the next lesson still matches yours.

**Done when** your test and the eleven old ones pass.

## Before moving on
<!-- bite: 48edef56-2a32-476c-b7a0-936e33c412d4 -->

You're ready when you can explain what `kind` is for, and why there's no `default` in `show`.

**Next:** [[practicals/dynamically-typed-programming-language-in-c/03-asking-for-memory/index|Asking for Memory]]. The tree is ready to run. Running it makes new values, and nobody knows in advance how many.

## Related
<!-- bite: 407c774d-0a11-458d-b29c-d6a01d64ca89 -->

- [[practicals/dynamically-typed-programming-language-in-rust/02-a-tree-in-boxes/index|A Tree in Boxes]]: the same tree as a Rust enum.
- [[build-your-own-shit/04-your-own-language|Programming Language guide]]: what any language must cover.

## About this lesson
<!-- bite: 994bf866-0090-4877-b8da-6dd59805dc60 -->

**Level:** Intermediate. Part 2 of 6 on writing a language in C. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed.
