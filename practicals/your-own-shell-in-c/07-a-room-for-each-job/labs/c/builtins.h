#ifndef BUILTINS_H
#define BUILTINS_H

#include <stdbool.h>

/// Runs a command that danfo does itself. Gives false if it isn't one.
bool run_builtin(char **words, int *status);

#endif
