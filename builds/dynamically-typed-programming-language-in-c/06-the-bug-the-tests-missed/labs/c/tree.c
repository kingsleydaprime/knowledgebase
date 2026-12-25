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
    case NODE_CALL:
        printf("(call");
        show_list(node->as.call.callee);
        show_list(node->as.call.args);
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
    }
    printf(")");
}
