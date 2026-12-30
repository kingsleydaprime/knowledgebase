#include "run.h"

#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

#include "builtins.h"
#include "jobs.h"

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
    int status = 0;
    if (run_builtin(words, &status)) {
        fflush(stdout);
        _exit(status);
    }
    execvp(words[0], words);
    // We only get here if execvp failed.
    if (errno == ENOENT) {
        fprintf(stderr, "danfo: %s: command not found\n", words[0]);
        _exit(127);
    }
    fprintf(stderr, "danfo: %s: %s\n", words[0], strerror(errno));
    _exit(126);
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

int run(const Pipeline *pipeline, const char *line) {
    Job *job = new_job(line, pipeline->count);
    int input = -1; // the end of the last pipe that the next command reads from
    for (int i = 0; i < pipeline->count; i++) {
        int ends[2] = {-1, -1}; // we read from ends[0], and write into ends[1]
        if (i + 1 < pipeline->count && pipe(ends) == -1) {
            perror("danfo: pipe");
            break;
        }
        pid_t child = fork();
        if (child == 0) {
            join_job(job, !pipeline->background);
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
        add_child(job, child);
    }
    close_end(input);

    bool all_started = job->count == pipeline->count;
    int status = 0;
    if (job->count > 0 && pipeline->background) {
        run_in_background(job);
    } else {
        status = run_in_foreground(job);
    }
    return all_started ? status : 1;
}
