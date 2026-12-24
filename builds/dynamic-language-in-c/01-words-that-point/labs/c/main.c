#include <stdio.h>
#include <stdlib.h>

#include "lexer.h"

/// Reads a whole file. The caller must free the text.
static char *read_file(const char *path) {
    FILE *file = fopen(path, "rb");
    if (file == NULL) {
        perror(path);
        exit(1);
    }
    char *text = NULL;
    size_t length = 0, got;
    do {
        text = realloc(text, length + 4096 + 1);
        if (text == NULL) {
            fprintf(stderr, "no memory left\n");
            exit(1);
        }
        got = fread(text + length, 1, 4096, file);
        length += got;
    } while (got > 0);
    fclose(file);
    text[length] = '\0'; // the lexer stops here
    return text;
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: suya program.suya\n");
        return 2;
    }
    char *source = read_file(argv[1]);
    static const char *KIND[] = {"number", "text", "name", "word", "end"};
    Lexer lexer = {source, 1};
    Token token;
    do {
        token = next_token(&lexer);
        printf("line %d  %-6s  %.*s\n", token.line, KIND[token.kind], token.text.length,
               token.text.start);
    } while (token.kind != TOKEN_END);
    free(source);
}
