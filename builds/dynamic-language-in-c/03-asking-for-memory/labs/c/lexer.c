#include "lexer.h"

#include <stddef.h>
#include <string.h>

#include "error.h"

static const char *KEYWORDS[] = {"let", "print",  "if",   "else",  "while", "fn",
                                 "and", "return", "true", "false", "nil",   "or"};

// Longer symbols come first, so "<=" is tried before "<".
static const char *SYMBOLS[] = {"==", "!=", "<=", ">=", "+", "-", "*", "/", "%", "(",
                                ")",  "<",  ">",  "=",  "!", "{", "}", ",", ";"};

#define COUNT(array) (sizeof(array) / sizeof((array)[0]))

static bool is_digit(char c) { return c >= '0' && c <= '9'; }

/// Letters, _ and every byte of a character that isn't plain English.
static bool is_letter(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_' ||
           (unsigned char)c >= 0x80;
}

bool same_slice(Slice a, Slice b) {
    return a.length == b.length && memcmp(a.start, b.start, a.length) == 0;
}

bool slice_is(Slice slice, const char *text) {
    return same_slice(slice, (Slice){text, (int)strlen(text)});
}

/// Moves past spaces, new lines and comments.
static void skip_spaces(Lexer *lexer) {
    for (;; lexer->rest++) {
        char c = *lexer->rest;
        if (c == '#') {
            lexer->rest += strcspn(lexer->rest, "\n");
            c = *lexer->rest;
        }
        if (c == '\n') {
            lexer->line++;
        } else if (c != ' ' && c != '\t' && c != '\r') {
            return;
        }
    }
}

/// Makes a token that ends at end, and moves past it.
static Token take(Lexer *lexer, TokenKind kind, const char *end) {
    Token token = {kind, {lexer->rest, (int)(end - lexer->rest)}, lexer->line};
    lexer->rest = end;
    return token;
}

static Token number(Lexer *lexer) {
    const char *end = lexer->rest;
    while (is_digit(*end)) end++;
    if (end[0] == '.' && is_digit(end[1])) {
        end++;
        while (is_digit(*end)) end++;
    }
    if (is_letter(*end)) fail(lexer->line, "a number can't run into a name");
    return take(lexer, TOKEN_NUMBER, end);
}

static Token name(Lexer *lexer) {
    const char *end = lexer->rest;
    while (is_letter(*end) || is_digit(*end)) end++;
    Token token = take(lexer, TOKEN_NAME, end);
    for (size_t i = 0; i < COUNT(KEYWORDS); i++) {
        if (slice_is(token.text, KEYWORDS[i])) token.kind = TOKEN_WORD;
    }
    return token;
}

static Token text(Lexer *lexer) {
    lexer->rest++; // the opening quote
    const char *end = lexer->rest + strcspn(lexer->rest, "\"\n");
    if (*end != '"') fail(lexer->line, "this text has no closing quote");
    Token token = take(lexer, TOKEN_TEXT, end);
    lexer->rest++; // the closing quote
    return token;
}

/// Cuts the next token from the source.
Token next_token(Lexer *lexer) {
    skip_spaces(lexer);
    char c = *lexer->rest;
    if (c == '\0') return take(lexer, TOKEN_END, lexer->rest);
    if (is_digit(c)) return number(lexer);
    if (is_letter(c)) return name(lexer);
    if (c == '"') return text(lexer);
    for (size_t i = 0; i < COUNT(SYMBOLS); i++) {
        size_t length = strlen(SYMBOLS[i]);
        if (strncmp(lexer->rest, SYMBOLS[i], length) == 0) {
            return take(lexer, TOKEN_WORD, lexer->rest + length);
        }
    }
    fail(lexer->line, "I don't know the character '%c'", c);
}
