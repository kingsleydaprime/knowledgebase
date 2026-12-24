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
    NODE_CALL,
    // Statements: pieces that do something.
    NODE_LET,
    NODE_PRINT,
    NODE_EXPR,
    NODE_BLOCK,
    NODE_IF,
    NODE_WHILE,
    NODE_FN,
    NODE_RETURN,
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
        struct { Node *callee, *args; } call;
        struct { Node *cond, *then, *otherwise; } choice; // IF; otherwise may be NULL
        struct { Node *cond, *body; } loop;               // WHILE
        struct { Slice name; Node *params, *body; } function; // FN
    } as;
};

Node *new_node(NodeKind kind, int line);
void free_tree(void);
void show(const Node *node);

#endif
