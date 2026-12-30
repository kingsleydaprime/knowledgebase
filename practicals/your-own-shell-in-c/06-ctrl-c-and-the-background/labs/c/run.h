#ifndef RUN_H
#define RUN_H

#include "command.h"

/// Runs a pipeline. Waits for it and gives the exit status of its last command, unless
/// it is in the background.
int run(const Pipeline *pipeline);

/// Collects the background programs that have finished.
void collect_finished(bool interactive);

#endif
