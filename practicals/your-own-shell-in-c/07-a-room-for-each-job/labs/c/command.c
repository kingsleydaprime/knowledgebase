#include "command.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static bool complain(const char *problem) {
    fprintf(stderr, "danfo: %s\n", problem);
    return false;
}

/// Remembers which file goes with a sign.
static void plug(Command *command, const char *sign, const char *file) {
    if (strcmp(sign, "<") == 0) {
        command->input = file;
    } else if (strcmp(sign, "2>") == 0) {
        command->errors = file;
    } else {
        command->output = file;
        command->append = strcmp(sign, ">>") == 0;
    }
}

/// Reads one command, from the word at *at up to a |, a & or the end of the line.
static bool read_command(const Words *words, int *at, Command *command) {
    command->words = calloc(words->count + 1, sizeof(char *)); // calloc fills it with NULL
    if (command->words == NULL) return complain("no memory left");

    int count = 0;
    for (; *at < words->count; (*at)++) {
        Word word = words->items[*at];
        if (!word.is_sign) {
            command->words[count++] = word.text;
        } else if (strcmp(word.text, "|") == 0 || strcmp(word.text, "&") == 0) {
            break;
        } else if (*at + 1 == words->count || words->items[*at + 1].is_sign) {
            return complain("a file name is missing after < or >");
        } else {
            plug(command, word.text, words->items[++*at].text);
        }
    }
    return count > 0 || complain("there is no command to run");
}

/// Reads all the commands of a line.
bool read_pipeline(const Words *words, Pipeline *pipeline) {
    *pipeline = (Pipeline){0};
    // There can't be more commands than words.
    pipeline->commands = calloc(words->count, sizeof(Command));
    if (pipeline->commands == NULL) return complain("no memory left");

    for (int at = 0;; at++) { // at++ steps over the |
        Command *command = &pipeline->commands[pipeline->count++];
        if (!read_command(words, &at, command)) {
            free_pipeline(pipeline);
            return false;
        }
        if (at == words->count) return true;
        if (strcmp(words->items[at].text, "&") == 0) {
            pipeline->background = true;
            if (at + 1 == words->count) return true;
            free_pipeline(pipeline);
            return complain("& must be the last thing on the line");
        }
    }
}

void free_pipeline(Pipeline *pipeline) {
    for (int i = 0; i < pipeline->count; i++) free(pipeline->commands[i].words);
    free(pipeline->commands);
    *pipeline = (Pipeline){0};
}
