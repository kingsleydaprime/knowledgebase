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

static Node *statement(Parser *p) {
    int line = p->token.line;
    if (sees(p, "{")) return block(p);
    if (match(p, "fn")) return function(p, line);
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
    } else if (match(p, "return")) {
        node = new_node(NODE_RETURN, line);
        node->as.child = sees(p, ";") ? new_node(NODE_NIL, line) : expression(p);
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

static Node *unary(Parser *p) {
    if (!sees(p, "-") && !sees(p, "!")) return call(p);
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
