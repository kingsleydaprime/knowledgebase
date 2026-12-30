#ifndef COMMAND_H
#define COMMAND_H

#include "words.h"

/// One program to run, and the files to plug into it. It borrows its text from Words.
typedef struct {
    char **words;       // the program and its arguments, with a NULL at the end
    const char *input;  // the file after <, or NULL
    const char *output; // the file after > or >>, or NULL
    const char *errors; // the file after 2>, or NULL
    bool append;        // was it >>?
} Command;

bool read_command(const Words *words, Command *command);
void free_command(Command *command);

#endif
