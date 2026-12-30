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

/// Commands joined by |. The output of each one goes into the next.
typedef struct {
    Command *commands;
    int count;
    bool background; // does it end with &?
} Pipeline;

bool read_pipeline(const Words *words, Pipeline *pipeline);
void free_pipeline(Pipeline *pipeline);

#endif
