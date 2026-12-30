#ifndef WORDS_H
#define WORDS_H

#include <stdbool.h>

/// The words of one line. After the last word there is a NULL.
typedef struct {
    char **items;
    int count;
} Words;

bool split_words(const char *line, int status, Words *words);
void free_words(Words *words);

#endif
