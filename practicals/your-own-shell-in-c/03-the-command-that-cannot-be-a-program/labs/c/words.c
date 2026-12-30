#include "words.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static bool is_space(char c) { return c == ' ' || c == '\t' || c == '\n'; }

/// The characters a variable's name can have.
static bool is_name(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '_';
}

static void no_memory(void) {
    fprintf(stderr, "danfo: no memory left\n");
    exit(1);
}

/// Writes the value of the variable that starts at this $. Gives the last character it used.
static const char *expand(const char *dollar, int status, FILE *out) {
    if (dollar[1] == '?') {
        fprintf(out, "%d", status);
        return dollar + 1;
    }
    size_t length = 0;
    while (is_name(dollar[1 + length])) length++;
    if (length == 0) { // a $ on its own is just a $
        fputc('$', out);
        return dollar;
    }
    char *name = strndup(dollar + 1, length);
    if (name == NULL) no_memory();
    const char *value = getenv(name);
    if (value != NULL) fputs(value, out);
    free(name);
    return dollar + length;
}

/// Copies one word without its quotes, and moves past it. NULL if a quote never closes.
static char *read_word(const char **rest, int status) {
    char *text = NULL;
    size_t length = 0;
    FILE *out = open_memstream(&text, &length);
    if (out == NULL) no_memory();

    char quote = '\0'; // the quote we are inside, or 0
    const char *c = *rest;
    for (; *c != '\0' && (quote != '\0' || !is_space(*c)); c++) {
        if (*c == quote) {
            quote = '\0';
        } else if (quote == '\0' && (*c == '\'' || *c == '"')) {
            quote = *c;
        } else if (*c == '$' && quote != '\'') {
            c = expand(c, status, out);
        } else {
            fputc(*c, out);
        }
    }
    fclose(out); // now text is ready, with a 0 at its end
    *rest = c;
    if (quote == '\0') return text;
    free(text);
    return NULL;
}

/// Puts a word at the end of the list, and keeps the NULL after it.
static void add_word(Words *words, char *text) {
    words->items = realloc(words->items, (words->count + 2) * sizeof(char *));
    if (words->items == NULL) no_memory();
    words->items[words->count++] = text;
    words->items[words->count] = NULL;
}

/// Cuts a line into words. Says what is wrong and gives false if it can't.
bool split_words(const char *line, int status, Words *words) {
    *words = (Words){NULL, 0};
    for (;;) {
        while (is_space(*line)) line++;
        if (*line == '\0') return true;
        char *text = read_word(&line, status);
        if (text == NULL) {
            fprintf(stderr, "danfo: a quote is never closed\n");
            free_words(words);
            return false;
        }
        add_word(words, text);
    }
}

void free_words(Words *words) {
    for (int i = 0; i < words->count; i++) free(words->items[i]);
    free(words->items);
    *words = (Words){NULL, 0};
}
