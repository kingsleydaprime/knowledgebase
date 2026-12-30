#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

#include "words.h"

int main(void) {
    bool interactive = isatty(STDIN_FILENO); // is a person typing?
    char *line = NULL;
    size_t room = 0;
    for (;;) {
        if (interactive) {
            printf("danfo> ");
            fflush(stdout);
        }
        if (getline(&line, &room, stdin) == -1) break; // Ctrl-D, or the end of a file
        Words words;
        if (!split_words(line, &words)) continue;
        for (int i = 0; i < words.count; i++) printf("[%s]", words.items[i]);
        if (words.count > 0) printf("\n");
        free_words(&words);
    }
    if (interactive) printf("\n");
    free(line);
}
