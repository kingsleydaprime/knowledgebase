#ifndef RUN_H
#define RUN_H

#include "command.h"

/// Runs a pipeline, waits for all of it, and gives the exit status of the last command.
int run(const Pipeline *pipeline);

#endif
