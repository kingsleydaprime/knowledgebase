#include "run.h"

#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

#include "builtins.h"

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
    signal(SIGINT, SIG_DFL); // Ctrl-C works on programs again
    signal(SIGQUIT, SIG_DFL);

    plug_file(command->input, O_RDONLY, STDIN_FILENO);
    plug_file(command->output, O_WRONLY | O_CREAT | (command->append ? O_APPEND : O_TRUNC), STDOUT_FILENO);
    plug_file(command->errors, O_WRONLY | O_CREAT | O_TRUNC, STDERR_FILENO);

    char **words = command->words;
    int status = 0;
    if (run_builtin(words, &status)) _exit(status);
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

/// Plugs one end of a pipe in at the given number. -1 means there is no pipe.
static void plug_pipe(int end, int number) {
    if (end == -1) return;
    dup2(end, number);
    close(end);
}

static void close_end(int end) {
    if (end != -1) close(end);
}

int run(const Pipeline *pipeline) {
    pid_t *children = calloc(pipeline->count, sizeof(pid_t));
    if (children == NULL) {
        fprintf(stderr, "danfo: no memory left\n");
        return 1;
    }
    int input = -1; // the end of the last pipe that the next command reads from
    int started = 0;
    for (int i = 0; i < pipeline->count; i++) {
        int ends[2] = {-1, -1}; // we read from ends[0], and write into ends[1]
        if (i + 1 < pipeline->count && pipe(ends) == -1) {
            perror("danfo: pipe");
            break;
        }
        pid_t child = fork();
        if (child == 0) {
            close_end(ends[0]); // the next command reads from it, not this one
            plug_pipe(input, STDIN_FILENO);
            plug_pipe(ends[1], STDOUT_FILENO);
            become(&pipeline->commands[i]);
        }
        close_end(input);
        close_end(ends[1]);
        input = ends[0];
        if (child == -1) {
            perror("danfo: fork");
            break;
        }
        children[started++] = child;
    }
    close_end(input);

    int status = 0;
    if (!pipeline->background) {
        int raw = 0;
        for (int i = 0; i < started; i++) waitpid(children[i], &raw, 0);
        status = read_status(raw); // raw now belongs to the last command
    }
    if (started < pipeline->count) status = 1;
    free(children);
    return status;
}

void collect_finished(bool interactive) {
    int raw = 0;
    pid_t child;
    while ((child = waitpid(-1, &raw, WNOHANG)) > 0) {
        if (interactive) printf("[%d] finished\n", child);
    }
}
