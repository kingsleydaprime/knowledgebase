#include "run.h"

#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

/// Opens a file and plugs it in at the given number.
static void plug_file(const char *path, int flags, int number) {
    if (path == NULL) return;
    int file = open(path, flags, 0644);
    if (file == -1) {
        fprintf(stderr, "danfo: %s: %s\n", path, strerror(errno));
        _exit(1);
    }
    dup2(file, number);
    close(file);
}

/// Turns this process into another program. It never comes back.
static _Noreturn void become(const Command *command) {
    plug_file(command->input, O_RDONLY, STDIN_FILENO);
    plug_file(command->output, O_WRONLY | O_CREAT | (command->append ? O_APPEND : O_TRUNC), STDOUT_FILENO);
    plug_file(command->errors, O_WRONLY | O_CREAT | O_TRUNC, STDERR_FILENO);

    char **words = command->words;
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

int run(const Command *command) {
    pid_t child = fork();
    if (child == -1) {
        perror("danfo: fork");
        return 1;
    }
    if (child == 0) become(command);

    int raw = 0;
    waitpid(child, &raw, 0);
    return read_status(raw);
}
