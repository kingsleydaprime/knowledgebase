#ifndef JOBS_H
#define JOBS_H

#include <stdbool.h>
#include <sys/types.h>

/// One line that is running: a program, or several joined by |.
typedef struct Job {
    int number;      // 1, 2, 3... or 0 while it is in the foreground
    char *text;      // the line you typed
    pid_t group;     // the process group all its programs are in
    pid_t *children; // each program, or 0 once it has finished
    int count;       // how many programs were started
    int left;        // how many are still alive
    int status;      // the exit status of the last program
    bool stopped;    // did Ctrl-Z stop it?
    bool told;       // have we told the user that it stopped?
    struct Job *next;
} Job;

void start_job_control(void);

Job *new_job(const char *line, int programs);
void join_job(Job *job, bool foreground);
void add_child(Job *job, pid_t child);

int run_in_foreground(Job *job);
void run_in_background(Job *job);
void collect_finished(void);

int show_jobs(void);
int bring_to_front(const char *which);
int carry_on_behind(const char *which);

#endif
