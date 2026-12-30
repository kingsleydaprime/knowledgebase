---
id: 84ae993f-390f-46df-b2b5-f88626f7539a
---

# A Room for Each Job

**Ctrl-C goes to one group of processes at a time, so a shell that gives every job its own group can choose who hears it.**

## Before you start
<!-- bite: bf5f7560-31c7-41e8-a004-aa585f4cb6f1 -->

You need [[practicals/your-own-shell-in-c/06-ctrl-c-and-the-background/index|Ctrl-C and the Background]]: signals, `&` and `waitpid`.

After this lesson you will be able to:

- put each line you type in its own process group;
- hand the terminal to a group, and take it back;
- keep a list of the jobs that are running.

## What a job is
<!-- bite: a8f260b0-8606-4512-93b1-a0fe4279d713 -->

You start a long download with `&`, then run something else and stop it with Ctrl-C. The download dies too. It was minding its own business in the background, so why did it hear the clap?

Because everything danfo starts sits in one room. First we need a word for "everything that came from one line".

> **A job is a command line that a shell has started, with all the processes in it.**

`sleep 60` is a job with one process. `cat | sort | uniq` is a job with three. The **foreground** job is the one you're talking to now, and there's only one of those. All the others are in the **background**.

## Think of it like this
<!-- bite: b93c3beb-d507-4253-9be4-56b78ad12446 -->

A family has one remote control. Whoever holds it changes the channel. The others are still in the house, doing their own thing, but the buttons aren't theirs. A parent hands the remote over, and takes it back at the end.

The terminal is the remote control. danfo is the parent.

Where the picture stops working: if a child in the house reaches for the remote without having it, Linux freezes that child on the spot.

## Rooms of their own
<!-- bite: 30b59a0f-4d1e-486b-88fc-14a41856f919 -->

> **A process group is a set of processes that receive signals together.**

Ctrl-C goes to the foreground group, and to nobody else. So every job gets its own group:

![Three process groups: danfo alone, sleep 60 in the background, and cat with sort in the foreground. The keyboard is joined only to the foreground group](../../images/danfo-groups.svg)

1. **`setpgid(process, group)`** moves a process into a group. A group's number is the PID of its first process.
2. **`tcsetpgrp(0, group)`** makes that group the foreground one.

Every program in a pipeline shares one group, so Ctrl-C ends them all.

## Step 1: what danfo remembers
<!-- bite: e340f210-d486-440e-950c-fd46fb4f797d -->

So far danfo forgets a background program as soon as it starts it. Now it needs a list. Save this as `jobs.h`:

```c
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

#endif
```

`number` stays 0 while a job is in the foreground. It only needs a name once you can lose sight of it.

## Step 2: the signals of the keyboard
<!-- bite: d99d2945-a3a7-44ba-9671-d6b57cc2c432 -->

Start `jobs.c` with this:

```c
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
```

```c
void start_job_control(void) {
    control = true;
    set_signals(SIG_IGN);
    signal(SIGTSTP, SIG_IGN); // Ctrl-Z does nothing yet, not even in the programs
}
```

There are two new signals. **SIGTTIN** is sent to a background program that tries to read the keyboard, and **SIGTTOU** to one that tries to change the terminal. If it does nothing about them, it freezes. danfo ignores both, or it would freeze itself while taking the terminal back.

Ctrl-Z sends a signal too, SIGTSTP. It gets the next lesson to itself.

## Step 3: the list
<!-- bite: 9bd9d175-2bee-4038-90c0-458beec3370a -->

Add these to `jobs.c`:

```c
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
```

```c
static void remove_job(Job *job) {
    Job **place = &jobs;
    while (*place != job) place = &(*place)->next;
    *place = job->next;
    free(job->text);
    free(job->children);
    free(job);
}
```

It's a linked list. `Job **end` points at the arrow, not at the job. So the first job and the tenth are added by the same line, with no special case for an empty list.

## Step 4: into the group
<!-- bite: bc7502fb-3a78-4ded-a13e-0858946f4df7 -->

Add these:

```c
/// Called in the child: moves it into the job's group.
void join_job(Job *job, bool foreground) {
    if (!control) return;
    control = false; // the child is not a shell
    setpgid(0, job->group);
    if (foreground) tcsetpgrp(STDIN_FILENO, getpgrp());
    set_signals(SIG_DFL);
}
```

```c
/// Called in danfo: remembers the child, and moves it into the group too.
void add_child(Job *job, pid_t child) {
    if (job->group == 0) job->group = child; // the first child gives the group its number
    if (control) setpgid(child, job->group);
    job->children[job->count++] = child;
    job->left++;
}
```

Both danfo and the child call `setpgid`. That looks like a mistake, but after `fork` nobody knows which of the two runs first. If only the child did it, danfo might hand over the terminal before the group exists. If only danfo did it, the program might start in the wrong group. So both do it, and the second time changes nothing.

> **A race condition is a bug that appears only when things happen in an unlucky order.**

## Step 5: news about a child
<!-- bite: 2d706ba1-dfc2-4fca-9d06-d2c3948d6feb -->

When `waitpid` says that a child has ended, we must find out whose child it was. Move `read_status` here from `run.c`, and add `note`:

```c
/// Unpacks what waitpid gave us into one number.
static int read_status(int raw) {
    if (WIFSIGNALED(raw)) return 128 + WTERMSIG(raw);
    return WEXITSTATUS(raw);
}
```

```c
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
```

One function handles all the news, whoever it's about. So danfo can wait for the foreground job, and still notice a background job that ends meanwhile. That's why `waitpid(-1, …)` isn't a trap any more.

## Step 6: names
<!-- bite: 731bd9c8-6259-440a-9a7a-bb9041b1821f -->

Add these:

```c
/// Gives a job the next free number, if it has none.
static void give_number(Job *job) {
    if (job->number != 0) return;
    int highest = 0;
    for (Job *other = jobs; other != NULL; other = other->next) {
        if (other->number > highest) highest = other->number;
    }
    job->number = highest + 1;
}
```

```c
static void show_job(const Job *job, const char *state) {
    printf("[%d] %-8s  %s\n", job->number, state, job->text);
}
```

## Step 7: the foreground
<!-- bite: 5d49d3f9-60f3-4790-920b-0dc3e83c9005 -->

This is the heart of it. Lend the terminal, wait, take it back:

```c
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
```

**Predict:** what would happen without the second `tcsetpgrp`?

<details><summary>Check</summary>

The terminal would still belong to a group that has ended. danfo would be a background process trying to read the keyboard. It ignores SIGTTIN, so the read fails, `getline` gives `-1`, and danfo thinks you pressed Ctrl-D and leaves.

</details>

## Step 8: the background
<!-- bite: 811c72f1-ed63-4f5e-9390-76efb3d4df24 -->

```c
void run_in_background(Job *job) {
    give_number(job);
    if (control) show_job(job, "running");
}
```

```c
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
```

`remove_job` frees the job, and then `job->next` is gone too. So we read `next` before anything else.

And the last function of `jobs.c`:

```c
int show_jobs(void) {
    for (Job *job = jobs; job != NULL; job = job->next) {
        if (job->number != 0) show_job(job, "running");
    }
    return 0;
}
```

It's a builtin, because the list is in danfo's own memory. In `builtins.c`, add `#include "jobs.h"`, and this above `exit`:

```c
    } else if (strcmp(words[0], "jobs") == 0) {
        *status = show_jobs();
```

## Step 9: run gets shorter
<!-- bite: 95384006-1161-4d1a-aa62-5049a1fbdee9 -->

All the waiting has moved out of `run.c`. In `run.h`, remove `collect_finished` and change the other line:

```c
int run(const Pipeline *pipeline, const char *line);
```

This is the whole of `run.c` now:

```c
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
```

`fflush` is new in `become`. `jobs` prints something, and `_exit` would throw it away.

## Step 10: the last lines
<!-- bite: ca8ce222-8cf1-434d-9451-2952d9f38db8 -->

In `main.c`, add `#include "jobs.h"` and remove `<signal.h>`. The two calls to `signal` become this:

```c
    if (interactive) start_job_control();
```

At the top of the loop, call `collect_finished()` with nothing in the brackets. And `run` wants the line you typed, to show it in the list:

```c
        if (!alone || !run_builtin(pipeline.commands[0].words, &status)) status = run(&pipeline, line);
```

## Step 11: try it
<!-- bite: 2e6a0991-5b05-47e8-a9e2-a7cb2ebe6195 -->

```bash
make
./danfo
```

```text
danfo> sleep 60 &
[1] running   sleep 60 &
danfo> sleep 61
^C
danfo [130]> jobs
[1] running   sleep 60 &
```

Ctrl-C ended one, and the other never heard it.

## Step 12: test it
<!-- bite: 4d393125-e8b6-44de-94be-992d4824b1d6 -->

Add these to `test.sh`, above the check for `&` alone:

```sh
check 'sleep 0.3 &
jobs' '[1] running   sleep 0.3 &' 0
check 'sleep 0.3 &
jobs | cat' '[1] running   sleep 0.3 &' 0
check 'sleep 0.1 &
sleep 0.3
jobs' '' 0
```

```text
44 passed, 0 failed
```

The lab also has `keys.py`, a Python script that opens a pretend terminal and presses Ctrl-C for you. Copy it into your folder and run it:

```bash
python3 keys.py ./danfo
```

```text
4 passed, 0 failed
```

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/your-own-shell-in-c/07-a-room-for-each-job/labs/c) beside this lesson.

## Common pitfalls and traps
<!-- bite: bf3a9c7d-2559-448a-9d5a-9e48fd8a2306 -->

1. **Calling `setpgid` on one side only.** It works on your laptop, and fails one time in a thousand.
2. **Forgetting to take the terminal back.** danfo leaves after the first command, and you'd never guess why.
3. **Handing over the terminal when danfo runs a file.** Nobody is typing, so there's nothing to hand over. That's what `control` is for.
4. **Reading `job->next` after freeing the job.** It often works, which makes it worse.

## Check your understanding
<!-- bite: fba6ea79-81c6-45f5-a23c-286900278082 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ca7f47e0" -->
   `sleep 100 &` is running, and you press Ctrl-C while `sort` waits for your typing. With job control, who gets SIGINT?

   - [ ] Both programs and the shell
   - [x] Only `sort`
   - [ ] Only the shell

   <details><summary>Answer</summary>

   The terminal sends it to the foreground group, and only `sort` is in that group.

   </details>

2. <!-- q: exact id="2d483226" answer="1" -->
   You type `cat big.txt | sort | uniq | head`. How many new process groups does a shell with job control make?

   <details><summary>Answer</summary>

   **1**. All four programs belong to one job, so they share one group.

   </details>

3. <!-- q: open id="22f0b5c5" -->
   Why do the shell and the child both call `setpgid` for the same child?

   <details><summary>Answer</summary>

   Model answer: after `fork`, either may run first. The shell needs the group to exist before it hands over the terminal, and the child needs to be in it before it becomes the new program. If both do it, the order doesn't matter.

   </details>

## Practice — independent task
<!-- bite: 9b2e8cdf-5b80-4523-b0c3-3a3e431c60a5 -->

Write a builtin called `end`, which stops a background job: `end 1` or `end %1`.

1. Find the job with that number in the list. Say so if there isn't one.
2. `kill(-group, SIGTERM)` sends a signal to a whole group. The minus sign means "all of them". SIGTERM asks a program to end.
3. Try it on `sleep 60 | cat &`. Both programs should go.

**Done when** the job is reported as finished at the next prompt, and `ps` shows neither `sleep` nor `cat`.

## Before moving on
<!-- bite: 8556fe9d-0f19-4985-95db-7c73dc5dc5c4 -->

You're ready when you can say which group holds the terminal before, during and after `sleep 5`.

**Next:** [[practicals/your-own-shell-in-c/08-stop-and-carry-on/index|Stop and Carry On]]. Type `cat &` and it freezes the moment it reaches for the keyboard. danfo has no way to thaw it, and doesn't even know.

## Related
<!-- bite: 66bdc7ce-fc88-4b35-bdb8-3f47847ecef3 -->

- [[os/12-signals-and-ipc|Signals and Inter-Process Communication]]: more on signals.
- [[practicals/your-own-shell-in-c/06-ctrl-c-and-the-background/index|Ctrl-C and the Background]]: the problem this lesson solves.

## About this lesson
<!-- bite: 1c923a42-a680-4bce-8fa5-c09725a93ec3 -->

**Level:** Advanced. Part 7 of 8 on writing a shell in C. **Checked:** all the code ran with GCC on Linux, and the output is what it printed.
