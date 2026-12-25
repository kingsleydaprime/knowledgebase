#include <stdio.h>
#include <stdlib.h>

#include "parser.h"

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
    for (Node *node = parse(source); node != NULL; node = node->next) {
        show(node);
        printf("\n");
    }
    free_tree();
    free(source);
}
