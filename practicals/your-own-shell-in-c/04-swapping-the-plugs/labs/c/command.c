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

/// Sorts the words into the program's own words and the files.
bool read_command(const Words *words, Command *command) {
    *command = (Command){0};
    command->words = calloc(words->count + 1, sizeof(char *)); // calloc fills it with NULL
    if (command->words == NULL) return complain("no memory left");

    int count = 0;
    for (int i = 0; i < words->count; i++) {
        Word word = words->items[i];
        if (!word.is_sign) {
            command->words[count++] = word.text;
        } else if (i + 1 == words->count || words->items[i + 1].is_sign) {
            free_command(command);
            return complain("a file name is missing after < or >");
        } else {
            plug(command, word.text, words->items[++i].text);
        }
    }
    if (count > 0) return true;
    free_command(command);
    return complain("there is no command to run");
}

void free_command(Command *command) {
    free(command->words);
    *command = (Command){0};
}
