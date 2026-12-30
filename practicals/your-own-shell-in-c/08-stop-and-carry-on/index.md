---
id: d2af3d9a-0b56-4b5d-a0b9-a723df268387
---

# Stop and Carry On

**A stopped program isn't dead: it's frozen in memory, and one signal thaws it.**

## Before you start
<!-- bite: fa7aea64-f1d3-4b85-a42b-0648c5eba275 -->

You need [[practicals/your-own-shell-in-c/07-a-room-for-each-job/index|A Room for Each Job]]: process groups, and lending the terminal.

After this lesson you will be able to:

- stop a program with Ctrl-Z;
- carry on with it using `fg` or `bg`;
- explain why a background program can't steal your keyboard.

## What job control is
<!-- bite: 8acb120e-5309-4c74-8b23-7c626fc19d09 -->

You're editing a file in `nano`, and you need the prompt for a second. Do you have to close the file? No. Ctrl-Z freezes the editor, and `fg` brings it back just as it was.

> **Job control is a shell's ability to stop jobs, carry on with them, and move them between the foreground and the background.**

You have half of it already: groups, a list, and a terminal you can lend. What's missing is the freezing and the thawing.

## Think of it like this
<!-- bite: 6743b54f-f0ed-4e14-8e41-35c44db42f3a -->

You're watching a film, and somebody knocks. You press pause. The film doesn't start again from the beginning when you come back, and it didn't go on without you. It waits on the same picture.

Ctrl-Z is pause. `fg` is play.

Where the picture stops working: a paused program still uses memory. Pause twenty of them and your laptop will feel it.

## The life of a job
<!-- bite: c8263fc1-7dad-4852-8be5-165890edf1b7 -->

![A job moves between foreground, background and stopped. Ctrl-Z stops it, bg and fg carry it on, and it ends from the foreground or the background](../../images/danfo-states.svg)

Ctrl-Z sends **SIGTSTP**, "stop for now". The process isn't dead. It's frozen in memory. **SIGCONT** thaws it.

So a job in the list can now be in one more state. danfo must notice when it happens, and be able to undo it.

## Step 1: two more facts about a job
<!-- bite: ad5db157-cb76-4ee3-8560-4d31d6425222 -->

In `jobs.h`, add these to the struct, above `next`:

```c
    bool stopped;    // did Ctrl-Z stop it?
    bool told;       // have we told the user that it stopped?
```

And these two at the end:

```c
int bring_to_front(const char *which);
int carry_on_behind(const char *which);
```

## Step 2: let Ctrl-Z through
<!-- bite: 4abdd4af-ec5c-48da-8407-6cf2515a06c6 -->

In `jobs.c`, add `#include <termios.h>`. Below `control`, add this:

```c
static struct termios shell_settings; // how the terminal was when danfo started
```

Then SIGTSTP joins the other keyboard signals, so there are five:

```c
static const int KEYBOARD_SIGNALS[] = {SIGINT, SIGQUIT, SIGTSTP, SIGTTIN, SIGTTOU};

static void set_signals(void (*action)(int)) {
    for (int i = 0; i < 5; i++) signal(KEYBOARD_SIGNALS[i], action);
}
```

```c
void start_job_control(void) {
    control = true;
    set_signals(SIG_IGN);
    tcgetattr(STDIN_FILENO, &shell_settings);
}
```

danfo ignores it, and every program gets it back, like Ctrl-C.

`shell_settings` is a photo of the terminal. Programs such as `nano` change how the keyboard behaves. If you freeze one, it doesn't get the chance to tidy up, so we'll put things back from the photo.

## Step 3: a new kind of news
<!-- bite: b0f6ab3a-13a5-41dd-89a1-7e37a65f50ed -->

`waitpid` can now bring two kinds of news: "it ended" or "it stopped". Replace `note`:

```c
/// Writes down some news about a child.
static void note(pid_t child, int raw) {
    for (Job *job = jobs; job != NULL; job = job->next) {
        for (int i = 0; i < job->count; i++) {
            if (job->children[i] != child) continue;
            if (WIFSTOPPED(raw)) {
                if (!job->stopped) job->told = false; // each program of a pipeline reports, we tell once
                job->stopped = true;
                return;
            }
            job->children[i] = 0;
            job->left--;
            if (i == job->count - 1) job->status = read_status(raw);
            return;
        }
    }
}
```

In `sleep 60 | cat | cat`, Ctrl-Z freezes three programs, and each one is news. `told` makes sure that you hear about it once.

## Step 4: waiting, with a way out
<!-- bite: a99c890e-99ae-4d30-b469-c74972c9ed9b -->

Replace `run_in_foreground`:

```c
/// Lends the terminal to a job, and waits until it finishes or stops.
int run_in_foreground(Job *job) {
    if (control) tcsetpgrp(STDIN_FILENO, job->group);
    if (job->stopped) {
        job->stopped = false;
        kill(-job->group, SIGCONT);
    }
    while (job->left > 0 && !job->stopped) {
        int raw = 0;
        pid_t child = waitpid(-1, &raw, WUNTRACED);
        if (child == -1) break;
        note(child, raw);
    }
    if (control) { // take the terminal back, as it was
        tcsetpgrp(STDIN_FILENO, getpgrp());
        tcsetattr(STDIN_FILENO, TCSADRAIN, &shell_settings);
    }
    if (job->stopped) {
        give_number(job);
        printf("\n");
        show_job(job, "stopped");
        job->told = true;
        return 128 + SIGTSTP;
    }
    int status = job->status;
    if (control && status == 128 + SIGINT) printf("\n"); // step past the ^C
    remove_job(job);
    return status;
}
```

`WUNTRACED` is an old name for "tell me about stopped children too". Without it, danfo would never notice Ctrl-Z, and you'd both sit there frozen.

`kill` has a cruel name, but it only sends a signal. A minus in front of the number means "the whole group". So the lines at the top thaw a frozen job. A new job isn't frozen, and skips them.

## Step 5: the background
<!-- bite: 74fbd2c7-784d-4da9-8834-f7e1bf0effdd -->

Replace these two:

```c
void run_in_background(Job *job) {
    give_number(job);
    if (job->stopped) {
        job->stopped = false;
        kill(-job->group, SIGCONT);
    }
    if (control) show_job(job, "running");
}
```

```c
/// Collects news without waiting, and tells the user.
void collect_finished(void) {
    int raw = 0;
    pid_t child;
    while ((child = waitpid(-1, &raw, WNOHANG | WUNTRACED)) > 0) note(child, raw);

    Job *next;
    for (Job *job = jobs; job != NULL; job = next) {
        next = job->next; // remove_job frees job, so we look first
        if (job->left == 0) {
            if (control) show_job(job, "finished");
            remove_job(job);
        } else if (job->stopped && !job->told) {
            if (control) show_job(job, "stopped");
            job->told = true;
        }
    }
}
```

A background job can freeze too, when it reaches for the keyboard. This is where we hear about it.

## Step 6: jobs
<!-- bite: d6b5b371-9a32-4e3a-9468-2a50508cd7f7 -->

`jobs` must now say which ones are stopped. Replace `show_jobs`, and add `find_job` below it:

```c
int show_jobs(void) {
    for (Job *job = jobs; job != NULL; job = job->next) {
        if (job->number != 0) show_job(job, job->stopped ? "stopped" : "running");
    }
    return 0;
}
```

```c
/// Finds a job from text such as "%2" or "2". With no text, it is the one with the highest number.
static Job *find_job(const char *which) {
    if (!control) {
        fprintf(stderr, "danfo: jobs can only be moved from a terminal\n");
        return NULL;
    }
    int number = which == NULL ? 0 : atoi(which[0] == '%' ? which + 1 : which);
    Job *found = NULL;
    for (Job *job = jobs; job != NULL; job = job->next) {
        if (job->number == 0) continue;
        if (which != NULL && job->number != number) continue;
        if (found == NULL || job->number > found->number) found = job;
    }
    if (found == NULL) fprintf(stderr, "danfo: there is no such job\n");
    return found;
}
```

## Step 7: fg and bg
<!-- bite: e486c365-6c27-4fb9-9937-d3129bbc41e8 -->

The last two functions of the whole project:

```c
int bring_to_front(const char *which) {
    Job *job = find_job(which);
    if (job == NULL) return 1;
    printf("%s\n", job->text);
    fflush(stdout);
    return run_in_foreground(job);
}
```

```c
int carry_on_behind(const char *which) {
    Job *job = find_job(which);
    if (job == NULL) return 1;
    run_in_background(job);
    return 0;
}
```

`fg` is just `run_in_foreground` again. It doesn't matter whether the job is new or was frozen an hour ago.

In `builtins.c`, add these below `jobs`:

```c
    } else if (strcmp(words[0], "fg") == 0) {
        *status = bring_to_front(words[1]);
    } else if (strcmp(words[0], "bg") == 0) {
        *status = carry_on_behind(words[1]);
```

## Step 8: try it
<!-- bite: 78f9e0d7-2edc-4fe9-903c-cbc7a2aaf233 -->

```bash
make
./danfo
```

```text
danfo> sleep 60
^Z
[1] stopped   sleep 60
danfo [148]> bg
[1] running   sleep 60
danfo> sleep 50 &
[2] running   sleep 50 &
danfo> fg %1
sleep 60
^C
danfo [130]> jobs
[2] running   sleep 50 &
```

148 is 128 + 20, and 20 is SIGTSTP. Ctrl-C ended job 1 and left job 2 alone.

Now open `nano`, press Ctrl-Z, look around, and type `fg`.

## Step 8: reaching for the remote
<!-- bite: 1a25d377-fd51-464c-a7e7-619cbdf06b80 -->

**Predict:** `cat` with no file reads the keyboard. What happens with `cat &`?

<details><summary>Check</summary>

```text
danfo> cat &
[1] running   cat &
danfo> echo x
x
[1] stopped   cat &
danfo> fg
cat &
hello
hello
```

`cat` reached for the keyboard from the background, and Linux froze it with SIGTTIN. After `fg` it has the terminal, and it reads what you type. Ctrl-D ends it.

</details>

## Step 9: test it
<!-- bite: 8876dfac-e647-4933-a410-57949f646439 -->

Add this to `test.sh`, above the check for `&` alone:

```sh
check 'fg' 'danfo: jobs can only be moved from a terminal' 1
```

```text
45 passed, 0 failed
```

This lab's `keys.py` presses Ctrl-Z as well. Take the new one, and run it:

```bash
python3 keys.py ./danfo
```

```text
6 passed, 0 failed
```

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/your-own-shell-in-c/08-stop-and-carry-on/labs/c) beside this lesson.

## Your finished shell
<!-- bite: 2babf411-a185-4135-83df-f977bb71878d -->

```text
danfo/
├── Makefile      ← how to build and test
├── words.c, .h   ← cuts a line into words and signs, and swaps in $NAME
├── command.c, .h ← sorts the words into commands and files
├── builtins.c, .h← cd, export, exit, and the way to jobs, fg and bg
├── run.c, .h     ← plugs, pipes, fork and execvp
├── jobs.c, .h    ← groups, the terminal, and who is running
├── main.c        ← the loop
└── test.sh       ← 45 checks
```

What `bash` has and danfo doesn't: `&&` and `;`, `*.txt`, `if` and `for`, and the up arrow for old lines. None of them needs a new idea about processes. For the arrow, try `rlwrap ./danfo`, a small program that adds it from outside.

## Common pitfalls and traps
<!-- bite: ab581db8-421d-47de-8b6a-bda837047884 -->

1. **Leaving out `WUNTRACED`.** Ctrl-Z freezes the program, and danfo waits forever.
2. **Sending SIGCONT before lending the terminal.** The program wakes up, reaches for the keyboard, and freezes again.
3. **Sending SIGCONT to one process.** The rest of the pipeline stays frozen. Send it to the group.
4. **Forgetting frozen jobs.** They aren't doing anything, but they're still there. `jobs` tells you.

## Check your understanding
<!-- bite: afdfcedd-dbe6-4448-b651-bcdd2f5d008d -->

Try each one before you open the answer.

1. <!-- q: gap id="bab100b0" answers="Z;fg" -->
   You freeze an editor with Ctrl-`___`, and bring it back to the keyboard by typing `___`.

   <details><summary>Answer</summary>

   Ctrl-**Z** stops it, and **fg** puts it in the foreground and sends SIGCONT.

   </details>

2. <!-- q: exact id="f554eb59" answer="148" -->
   Ctrl-Z sends SIGTSTP, signal number 20 on Linux. What status does a shell show for the job it stopped?

   <details><summary>Answer</summary>

   128 + 20 = **148**.

   </details>

3. <!-- q: mcq id="ff391a16" -->
   A program in the background tries to read what you type. What happens to it?

   - [ ] It gets every second letter
   - [x] The kernel stops it with SIGTTIN
   - [ ] It ends with status 1

   <details><summary>Answer</summary>

   Only the foreground group may read the keyboard. SIGTTIN freezes the program until you bring it to the front.

   </details>

4. <!-- q: open id="9a697f64" -->
   What is the difference between a stopped job and a background job?

   <details><summary>Answer</summary>

   Model answer: both leave you free to type. A background job is still working. A stopped job is frozen and does nothing until it gets SIGCONT, which `fg` and `bg` send.

   </details>

## Practice — independent task
<!-- bite: 10eecb40-9f45-4f7a-869a-14165e5d3bbf -->

Add `;`, `&&` and `||`, so that one line can hold several pipelines.

1. `a ; b` runs both. `a && b` runs `b` only if `a` gave 0. `a || b` runs `b` only if it didn't.
2. Write four tests first. `false && echo no || echo yes` should print `yes`.
3. Your loop in `do_line` needs to read one pipeline, run it, look at the sign, and decide about the next.

**Done when** your tests and the 45 old ones pass. Then use danfo as your shell for an hour, and write down what you miss.

## Before moving on
<!-- bite: 98c891b1-2306-40bb-a8db-04fa270a0fd4 -->

You're ready when you can tell the story of `sleep 60`, Ctrl-Z, `bg` and `fg`, and say which calls danfo makes at each step.

**Next:** you've spent eight lessons asking the kernel for things: `fork`, `execvp`, `pipe`, `kill`. [[build-your-own-shit/05-your-own-os|Build Your Own Operating System]] is about the side that answers.

## Related
<!-- bite: cd053ca6-5b40-4c1e-8fb7-7c4949788d54 -->

- [[os/02-processes-and-threads|Processes and Threads]]: how the kernel keeps track of them all.
- [[os/12-signals-and-ipc|Signals and Inter-Process Communication]]: more on signals.
- [[build-your-own-shit/08-your-own-container|Container guide]]: `fork` and `execvp` again, with walls around the child.

## About this lesson
<!-- bite: 5cf71151-9e2a-4669-a24c-9b14b03b762b -->

**Level:** Advanced. Part 8 of 8 on writing a shell in C. **Checked:** all the code ran with GCC on Linux, and the output is what it printed.
