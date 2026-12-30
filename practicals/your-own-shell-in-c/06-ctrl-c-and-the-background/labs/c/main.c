#include <signal.h>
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
    Pipeline pipeline;
    if (words.count == 0) {
        // an empty line changes nothing
    } else if (!read_pipeline(&words, &pipeline)) {
        status = 2;
    } else {
        bool alone = pipeline.count == 1 && !pipeline.background;
        if (!alone || !run_builtin(pipeline.commands[0].words, &status)) status = run(&pipeline);
        free_pipeline(&pipeline);
    }
    free_words(&words);
    return status;
}

int main(void) {
    bool interactive = isatty(STDIN_FILENO); // is a person typing?
    if (interactive) {
        signal(SIGINT, SIG_IGN);  // Ctrl-C is for the programs, not for danfo
        signal(SIGQUIT, SIG_IGN); // and so is Ctrl-\, which is stronger
    }
    char *line = NULL;
    size_t room = 0;
    int status = 0;
    for (;;) {
        collect_finished(interactive);
        if (interactive) show_prompt(status);
        if (getline(&line, &room, stdin) == -1) break; // Ctrl-D, or the end of a file
        status = do_line(line, status);
    }
    if (interactive) printf("\n");
    free(line);
    return status;
}
