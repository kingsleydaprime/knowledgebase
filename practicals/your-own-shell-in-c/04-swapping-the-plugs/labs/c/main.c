#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

#include "builtins.h"
#include "command.h"
#include "run.h"
#include "words.h"

/// Shows the prompt, with the last exit status if it wasn't 0.
static void show_prompt(int status) {
    if (status == 0) {
        printf("danfo> ");
    } else {
        printf("danfo [%d]> ", status);
    }
    fflush(stdout);
}

/// Runs one line and gives its exit status.
static int do_line(const char *line, int status) {
    Words words;
    if (!split_words(line, status, &words)) return 2;
    Command command;
    if (words.count == 0) {
        // an empty line changes nothing
    } else if (!read_command(&words, &command)) {
        status = 2;
    } else {
        if (!run_builtin(command.words, &status)) status = run(&command);
        free_command(&command);
    }
    free_words(&words);
    return status;
}

int main(void) {
    bool interactive = isatty(STDIN_FILENO); // is a person typing?
    char *line = NULL;
    size_t room = 0;
    int status = 0;
    for (;;) {
        if (interactive) show_prompt(status);
        if (getline(&line, &room, stdin) == -1) break; // Ctrl-D, or the end of a file
        status = do_line(line, status);
    }
    if (interactive) printf("\n");
    free(line);
    return status;
}
