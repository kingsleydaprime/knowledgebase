#include "jobs.h"

#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static Job *jobs = NULL;     // every line that hasn't finished
static bool control = false; // is a person typing?

static const int KEYBOARD_SIGNALS[] = {SIGINT, SIGQUIT, SIGTTIN, SIGTTOU};

static void set_signals(void (*action)(int)) {
    for (int i = 0; i < 4; i++) signal(KEYBOARD_SIGNALS[i], action);
}

void start_job_control(void) {
    control = true;
    set_signals(SIG_IGN);
    signal(SIGTSTP, SIG_IGN); // Ctrl-Z does nothing yet, not even in the programs
}

Job *new_job(const char *line, int programs) {
    Job *job = calloc(1, sizeof(Job));
    if (job != NULL) {
        job->text = strndup(line, strcspn(line, "\n"));
        job->children = calloc(programs, sizeof(pid_t));
    }
    if (job == NULL || job->text == NULL || job->children == NULL) {
        fprintf(stderr, "danfo: no memory left\n");
        exit(1);
    }
    Job **end = &jobs;
    while (*end != NULL) end = &(*end)->next;
    *end = job;
    return job;
}

static void remove_job(Job *job) {
    Job **place = &jobs;
    while (*place != job) place = &(*place)->next;
    *place = job->next;
    free(job->text);
    free(job->children);
    free(job);
}

/// Called in the child: moves it into the job's group.
void join_job(Job *job, bool foreground) {
    if (!control) return;
    control = false; // the child is not a shell
    setpgid(0, job->group);
    if (foreground) tcsetpgrp(STDIN_FILENO, getpgrp());
    set_signals(SIG_DFL);
}

/// Called in danfo: remembers the child, and moves it into the group too.
void add_child(Job *job, pid_t child) {
    if (job->group == 0) job->group = child; // the first child gives the group its number
    if (control) setpgid(child, job->group);
    job->children[job->count++] = child;
    job->left++;
}

/// Unpacks what waitpid gave us into one number.
static int read_status(int raw) {
    if (WIFSIGNALED(raw)) return 128 + WTERMSIG(raw);
    return WEXITSTATUS(raw);
}

/// Writes down some news about a child.
static void note(pid_t child, int raw) {
    for (Job *job = jobs; job != NULL; job = job->next) {
        for (int i = 0; i < job->count; i++) {
            if (job->children[i] != child) continue;
            job->children[i] = 0;
            job->left--;
            if (i == job->count - 1) job->status = read_status(raw);
            return;
        }
    }
}

/// Gives a job the next free number, if it has none.
static void give_number(Job *job) {
    if (job->number != 0) return;
    int highest = 0;
    for (Job *other = jobs; other != NULL; other = other->next) {
        if (other->number > highest) highest = other->number;
    }
    job->number = highest + 1;
}

static void show_job(const Job *job, const char *state) {
    printf("[%d] %-8s  %s\n", job->number, state, job->text);
}

/// Lends the terminal to a job, and waits until it finishes.
int run_in_foreground(Job *job) {
    if (control) tcsetpgrp(STDIN_FILENO, job->group);
    while (job->left > 0) {
        int raw = 0;
        pid_t child = waitpid(-1, &raw, 0);
        if (child == -1) break;
        note(child, raw);
    }
    if (control) tcsetpgrp(STDIN_FILENO, getpgrp()); // take it back
    int status = job->status;
    if (control && status == 128 + SIGINT) printf("\n"); // step past the ^C
    remove_job(job);
    return status;
}

void run_in_background(Job *job) {
    give_number(job);
    if (control) show_job(job, "running");
}

/// Collects news without waiting, and tells the user.
void collect_finished(void) {
    int raw = 0;
    pid_t child;
    while ((child = waitpid(-1, &raw, WNOHANG)) > 0) note(child, raw);

    Job *next;
    for (Job *job = jobs; job != NULL; job = next) {
        next = job->next; // remove_job frees job, so we look first
        if (job->left == 0) {
            if (control) show_job(job, "finished");
            remove_job(job);
        }
    }
}

int show_jobs(void) {
    for (Job *job = jobs; job != NULL; job = job->next) {
        if (job->number != 0) show_job(job, "running");
    }
    return 0;
}
