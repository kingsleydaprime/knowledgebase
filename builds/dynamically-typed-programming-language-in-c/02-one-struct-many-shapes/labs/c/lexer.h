#ifndef LEXER_H
#define LEXER_H

#include <stdbool.h>

/// A piece of the source: where it starts and how long it is. It owns nothing.
typedef struct {
    const char *start;
    int length;
} Slice;

typedef enum { TOKEN_NUMBER, TOKEN_TEXT, TOKEN_NAME, TOKEN_WORD, TOKEN_END } TokenKind;

/// One word of the program, and the line it is on.
typedef struct {
    TokenKind kind;
    Slice text;
    int line;
} Token;

/// Remembers how far we have read.
typedef struct {
    const char *rest;
    int line;
} Lexer;

Token next_token(Lexer *lexer);
bool slice_is(Slice slice, const char *text);
bool same_slice(Slice a, Slice b);

#endif
