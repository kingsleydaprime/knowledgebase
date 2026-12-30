#ifndef WORDS_H
#define WORDS_H

#include <stdbool.h>

/// One word, or a sign such as > that tells the shell to do something.
typedef struct {
    char *text;
    bool is_sign;
} Word;

/// The words of one line.
typedef struct {
    Word *items;
    int count;
} Words;

bool split_words(const char *line, int status, Words *words);
void free_words(Words *words);

#endif
