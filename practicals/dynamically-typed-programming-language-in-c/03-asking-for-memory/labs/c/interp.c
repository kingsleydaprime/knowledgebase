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
