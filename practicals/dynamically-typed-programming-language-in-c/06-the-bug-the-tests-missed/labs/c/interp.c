#include "interp.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>

#include "error.h"
#include "memory.h"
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
        protect(&inner->object);
        Flow flow = exec_all(node->as.child, inner, result);
        release(1);
        return flow;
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
    protect_value(left); // the right side may make objects
    Value right = eval(node->as.binary.right, scope);
    protect_value(right); // and so may joining them
    Value value = right;
    if (op != OP_AND && op != OP_OR) value = calculate(op, left, right, node->line);
    release(2);
    return value;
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

    protect_value(callee);
    Scope *inner = new_scope(callee.as.function->home);
    protect(&inner->object);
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
    release(2);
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
    protect(&outermost->object);
    Value ignored = nil();
    exec_all(program, outermost, &ignored);
    release(1);
}
