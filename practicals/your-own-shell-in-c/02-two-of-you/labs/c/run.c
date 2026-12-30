#include "run.h"

#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

/// Turns this process into another program. It never comes back.
static _Noreturn void become(char **words) {
    execvp(words[0], words);
    // We only get here if execvp failed.
    if (errno == ENOENT) {
        fprintf(stderr, "danfo: %s: command not found\n", words[0]);
        _exit(127);
    }
    fprintf(stderr, "danfo: %s: %s\n", words[0], strerror(errno));
    _exit(126);
}

/// Unpacks what waitpid gave us into one number.
static int read_status(int raw) {
    if (WIFSIGNALED(raw)) return 128 + WTERMSIG(raw);
    return WEXITSTATUS(raw);
}

int run(char **words) {
    pid_t child = fork();
    if (child == -1) {
        perror("danfo: fork");
        return 1;
    }
    if (child == 0) become(words);

    int raw = 0;
    waitpid(child, &raw, 0);
    return read_status(raw);
}
