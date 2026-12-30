#include "builtins.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include "jobs.h"

static int change_folder(char **words) {
    const char *folder = words[1] != NULL ? words[1] : getenv("HOME");
    if (folder == NULL) {
        fprintf(stderr, "danfo: cd: HOME is not set\n");
        return 1;
    }
    if (chdir(folder) == -1) {
        fprintf(stderr, "danfo: cd: ");
        perror(folder);
        return 1;
    }
    return 0;
}

/// export NAME=value
static int export(char **words) {
    char *equals = words[1] != NULL ? strchr(words[1], '=') : NULL;
    if (equals == NULL || equals == words[1]) {
        fprintf(stderr, "danfo: write it like this: export NAME=value\n");
        return 1;
    }
    *equals = '\0'; // cut "NAME=value" into "NAME" and "value"
    if (setenv(words[1], equals + 1, 1) == -1) {
        perror("danfo: export");
        return 1;
    }
    return 0;
}

bool run_builtin(char **words, int *status) {
    if (strcmp(words[0], "cd") == 0) {
        *status = change_folder(words);
    } else if (strcmp(words[0], "export") == 0) {
        *status = export(words);
    } else if (strcmp(words[0], "jobs") == 0) {
        *status = show_jobs();
    } else if (strcmp(words[0], "fg") == 0) {
        *status = bring_to_front(words[1]);
    } else if (strcmp(words[0], "bg") == 0) {
        *status = carry_on_behind(words[1]);
    } else if (strcmp(words[0], "exit") == 0) {
        _exit(words[1] != NULL ? atoi(words[1]) : *status);
    } else {
        return false;
    }
    return true;
}
