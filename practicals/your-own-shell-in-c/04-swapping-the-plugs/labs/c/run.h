#ifndef RUN_H
#define RUN_H

#include "command.h"

/// Runs one command, waits for it, and gives its exit status.
int run(const Command *command);

#endif
