---
id: c91879c1-2570-47b8-849e-b4096b861b2c
---

# Joining Programs with Pipes

**A pipe lets the output of one program flow straight into the next, while both of them are running.**

## Before you start
<!-- bite: 27bb8c3b-6ea1-45ad-b99b-3788aca335d8 -->

You need [[practicals/your-own-shell-in-c/04-swapping-the-plugs/index|Swapping the Plugs]]: file descriptors and `dup2`.

After this lesson you will be able to:

- join any number of programs with `|`;
- say why every end of a pipe must be closed;
- find out why a pipeline hangs.

## What a pipe is
<!-- bite: 6bd47c50-37d3-4d1d-b78f-0e9b94eda7de -->

`ls > list.txt`, then `wc -l < list.txt`, tells you how many files you have. It also leaves `list.txt` behind, and `wc` can't start until `ls` is done. Can't the two just talk to each other?

> **A pipe is a one-way channel, kept by the kernel, that carries bytes from one process to another.**

The **kernel** is the core of Linux, which every program asks for help. "One-way" means that you write into one end and read from the other, never the reverse. **Bytes** are just the letters, as numbers.

Programs joined like this are a **pipeline**: `ls | wc -l`.

## Think of it like this
<!-- bite: c8946f99-c8fe-498a-acbc-0be4c6756508 -->

After a party, three people wash plates. One scrubs, one rinses, one dries. The scrubber hands each plate over as soon as it's done. Nobody waits for the whole pile. If the dryer is slow, plates build up, and the scrubber has to pause.

A pipe works like the small table between two of them. It holds about 64 kilobytes, and a program that fills it must wait.

Where the picture stops working: the dryer can see when the scrubber goes home. A program can only tell from the pipe itself, and that will nearly catch us out.

## Two ends
<!-- bite: 4e06e7f5-c8e9-4bba-bc32-e5760e27e9e8 -->

`pipe(ends)` fills in two file descriptors: we **read** from `ends[0]`, and **write** into `ends[1]`. It's the same order as 0 for input and 1 for output.

![echo writes jollof into ends 1 of the pipe, and tr reads it from ends 0 and writes JOLLOF to the terminal](../../images/danfo-pipe.svg)

So we plug `ends[1]` into number 1 of the left program, and `ends[0]` into number 0 of the right one. You already know how: `dup2`, in the child.

## Step 1: a new sign
<!-- bite: b1f77d2e-8669-48cf-a679-b2aa3cae6778 -->

In `words.c`, `|` joins the list of signs, and it also ends a word:

```c
static const char *SIGNS[] = {">>", "2>", ">", "<", "|"};
```

```c
static bool ends_word(char c) { return is_space(c) || c == '<' || c == '>' || c == '|'; }
```

## Step 2: many commands
<!-- bite: 0db051f9-c988-4155-a967-b79b38833e36 -->

In `command.h`, replace the two functions with this:

```c
/// Commands joined by |. The output of each one goes into the next.
typedef struct {
    Command *commands;
    int count;
} Pipeline;

bool read_pipeline(const Words *words, Pipeline *pipeline);
void free_pipeline(Pipeline *pipeline);
```

A line with one command is a pipeline too. It's just a short one. That way there's only one case to write.

## Step 3: reading one command
<!-- bite: 8c7d96eb-76cf-46da-abae-8a77683aadf4 -->

In `command.c`, `read_command` now begins at a given word and stops at `|`. Replace it with this:

```c
/// Reads one command, from the word at *at up to a | or the end of the line.
static bool read_command(const Words *words, int *at, Command *command) {
    command->words = calloc(words->count + 1, sizeof(char *)); // calloc fills it with NULL
    if (command->words == NULL) return complain("no memory left");

    int count = 0;
    for (; *at < words->count; (*at)++) {
        Word word = words->items[*at];
        if (!word.is_sign) {
            command->words[count++] = word.text;
        } else if (strcmp(word.text, "|") == 0) {
            break;
        } else if (*at + 1 == words->count || words->items[*at + 1].is_sign) {
            return complain("a file name is missing after < or >");
        } else {
            plug(command, word.text, words->items[++*at].text);
        }
    }
    return count > 0 || complain("there is no command to run");
}
```

`at` is a pointer for the reason `rest` was one in lesson 1: the caller needs to know where we stopped.

## Step 3: reading all of them
<!-- bite: dc52c4b8-f998-4727-8b78-1fac05ba37e4 -->

Replace `free_command` with these two:

```c
/// Reads all the commands of a line.
bool read_pipeline(const Words *words, Pipeline *pipeline) {
    *pipeline = (Pipeline){0};
    // There can't be more commands than words.
    pipeline->commands = calloc(words->count, sizeof(Command));
    if (pipeline->commands == NULL) return complain("no memory left");

    for (int at = 0;; at++) { // at++ steps over the |
        Command *command = &pipeline->commands[pipeline->count++];
        if (!read_command(words, &at, command)) {
            free_pipeline(pipeline);
            return false;
        }
        if (at == words->count) return true;
    }
}
```

```c
void free_pipeline(Pipeline *pipeline) {
    for (int i = 0; i < pipeline->count; i++) free(pipeline->commands[i].words);
    free(pipeline->commands);
    *pipeline = (Pipeline){0};
}
```

`echo hi |` and `| wc` are mistakes, and both are caught by the same check: a command with no words.

## Step 4: running them all
<!-- bite: 4c8e56b4-8819-48d8-8b65-73240a5251d4 -->

In `run.h`, change the function:

```c
/// Runs a pipeline, waits for all of it, and gives the exit status of the last command.
int run(const Pipeline *pipeline);
```

In `run.c`, add these two above `run`:

```c
/// Plugs one end of a pipe in at the given number. -1 means there is no pipe.
static void plug_pipe(int end, int number) {
    if (end == -1) return;
    dup2(end, number);
    close(end);
}
```

```c
static void close_end(int end) {
    if (end != -1) close(end);
}
```

We use `-1` to say "no pipe here", because the first command has nothing before it, and the last has nothing after it.

## Step 4: one pipe at a time
<!-- bite: 808a5e9d-b51d-46ea-9256-fff4e146a13b -->

Now replace `run`:

```c
int run(const Pipeline *pipeline) {
    int input = -1; // the end of the last pipe that the next command reads from
    pid_t last = -1;
    int started = 0;
    for (int i = 0; i < pipeline->count; i++) {
        int ends[2] = {-1, -1}; // we read from ends[0], and write into ends[1]
        if (i + 1 < pipeline->count && pipe(ends) == -1) {
            perror("danfo: pipe");
            last = -1;
            break;
        }
        last = fork();
        if (last == 0) {
            close_end(ends[0]); // the next command reads from it, not this one
            plug_pipe(input, STDIN_FILENO);
            plug_pipe(ends[1], STDOUT_FILENO);
            become(&pipeline->commands[i]);
        }
        close_end(input);
        close_end(ends[1]);
        input = ends[0];
        if (last == -1) {
            perror("danfo: fork");
            break;
        }
        started++;
    }
    close_end(input);

    int status = 1; // what we answer if the last command never started
    for (; started > 0; started--) {
        int raw = 0;
        pid_t child = wait(&raw);
        if (child == last) status = read_status(raw);
    }
    return status;
}
```

danfo never holds more than one pipe between two rounds. `input` is the end that the next command will read from.

Notice that **all the programs start before we wait for any**. If we waited for the first one, it might fill the pipe and stop, with nobody there to empty it.

The status of a pipeline is the status of its **last** command. That's why `false | true` counts as a success.

## Step 5: who holds the end?
<!-- bite: d1e67b20-7e1a-4773-9632-2cbc305fffd9 -->

How does `tr` know that there's nothing more to come?

> **A reader sees the end of a pipe only when every copy of its writing end is closed.**

`fork` copies file descriptors. So after we start `echo`, there are two holders of the writing end: `echo`, and danfo.

![Two holders of the writing end: echo and danfo. tr sees the end of its input only when both have closed it](../../images/danfo-ends.svg)

`echo` ends, and its copy closes. If danfo keeps its own copy, the pipe is still open. `tr` waits for more, danfo waits for `tr`, and nothing ever happens again. There's no error message.

## Step 5: see it hang
<!-- bite: 55f54807-d77c-4d96-8fef-739a1770f97b -->

Try it. In `run`, put `//` in front of `close_end(ends[1]);`, then:

```bash
make
echo 'echo jollof | cat' | timeout 2 ./danfo
echo $?
```

```text
jollof
124
```

The word came through, and then `cat` sat there waiting. `timeout` killed danfo after 2 seconds, and 124 is how it tells you. Now take the `//` away again.

The other line, `close_end(ends[0])` in the child, matters too. `yes` prints `y` forever. In `yes | head -n 1`, Linux stops `yes` once nobody can read from the pipe. If `yes` held a reading end itself, there'd always be somebody, and it would never stop.

## Step 6: builtins in a pipeline
<!-- bite: e66756ad-b89d-4e1b-91c2-aad8d4b7d2bb -->

What should `cd / | cat` do? Each part of a pipeline is a child, so the builtin runs in the child too. In `run.c`, add `#include "builtins.h"`, and these lines in `become`, above `execvp`:

```c
    int status = 0;
    if (run_builtin(words, &status)) _exit(status);
```

In `main.c`, a builtin only runs inside danfo when it's alone. Change `do_line`:

```c
static int do_line(const char *line, int status) {
    Words words;
    if (!split_words(line, status, &words)) return 2;
    Pipeline pipeline;
    if (words.count == 0) {
        // an empty line changes nothing
    } else if (!read_pipeline(&words, &pipeline)) {
        status = 2;
    } else {
        bool alone = pipeline.count == 1;
        if (!alone || !run_builtin(pipeline.commands[0].words, &status)) status = run(&pipeline);
        free_pipeline(&pipeline);
    }
    free_words(&words);
    return status;
}
```

So `cd / | cat` doesn't move you, and `bash` agrees.

## Step 7: try it
<!-- bite: 91c94a3a-e805-4e90-aca5-1c56d89b65ac -->

```bash
make
./danfo
```

```text
danfo> echo jollof | tr a-z A-Z
JOLLOF
danfo> printf "rice\nbeans\nrice\n" | sort | uniq -c
      1 beans
      2 rice
danfo> yes | head -n 1
y
```

Four small programs that know nothing about each other, and you joined them.

## Step 8: test it
<!-- bite: 539259d0-3e6e-40e3-876e-0c95622489bb -->

Add these to `test.sh`, below the last `check`:

```sh
check 'echo jollof | tr a-z A-Z' 'JOLLOF' 0
check 'printf "rice\nbeans\nrice\n" | sort | uniq | wc -l' '2' 0
check 'echo hi|cat|cat|cat|cat' 'hi' 0
check 'false | true' '' 0
check 'true | false' '' 1
check 'yes | head -n 1' 'y' 0
check 'echo "a | b"' 'a | b' 0
check 'cd /usr
cd / | cat
pwd' '/usr' 0
check 'echo hi |' 'danfo: there is no command to run' 2
```

```text
35 passed, 0 failed
```

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/your-own-shell-in-c/05-joining-programs-with-pipes/labs/c) beside this lesson.

## Step 9: look for a leak
<!-- bite: 7d933c1a-f3e2-4a5e-ab6d-347ae864ed52 -->

A shell runs for days. If it forgets to close one end per command, it will run out of numbers. So count them, inside danfo, before and after a few pipelines:

```text
danfo> sh -c 'ls /proc/$PPID/fd | wc -l'
3
```

`/proc/…/fd` is a folder where Linux shows a process's open file descriptors, and `$PPID` is the parent of `sh`, which is danfo. After fifty pipelines it should still say 3.

## Common pitfalls and traps
<!-- bite: 824a623e-40a5-4d3a-b9e8-cbb43233a5d6 -->

1. **A writing end left open.** The pipeline hangs with no message. When a pipeline hangs, look for this first.
2. **Waiting for each program before starting the next.** It works with little text, and freezes with a lot.
3. **Mixing up the ends.** Read from `[0]`, write into `[1]`.
4. **The order of pipes and files.** In `echo a > f | cat`, the file must win over the pipe. We plug the pipe first and the file after it, so it does.

## Check your understanding
<!-- bite: 354d22ce-297d-44c5-b020-9eed428405ca -->

Try each one before you open the answer.

1. <!-- q: exact id="99f902db" answer="4" -->
   How many pipes does a pipeline of 5 programs need?

   <details><summary>Answer</summary>

   **4**, one between each pair of neighbours.

   </details>

2. <!-- q: exact id="3f7ff057" answer="0" -->
   `false` ends with status 1 and `true` with 0. What is the status of `true | false | true`?

   <details><summary>Answer</summary>

   **0**. The status of a pipeline is that of its last command.

   </details>

3. <!-- q: mcq id="598c62d4" -->
   A home-made shell runs `date | cat`. The date appears, and then the shell hangs. What is the most likely mistake?

   - [ ] `cat` was not found
   - [x] The shell still holds the writing end of the pipe
   - [ ] The shell forgot to wait for `date`

   <details><summary>Answer</summary>

   `cat` printed the date, so the pipe works. It's still waiting for the end of its input, which only comes when every writing end is closed.

   </details>

4. <!-- q: open id="0e7681e8" -->
   Why must a shell start all the programs of a pipeline before it waits for the first?

   <details><summary>Answer</summary>

   Model answer: a pipe only holds a limited amount. If the first program writes more than that, it pauses until somebody reads. If the reader hasn't been started, the first program never finishes, and the shell waits forever.

   </details>

## Practice — independent task
<!-- bite: 1c370fed-e279-4d49-9552-3317eb82d0e4 -->

Add `|&`, which sends the errors into the pipe as well as the output.

1. Test first: `ls /nowhere |& wc -l` should print `1`.
2. The child must plug the same end into 1 and into 2, before closing it.
3. `|&` must be tried before `|`.

**Done when** the test passes, and so do the 35 old ones.

## Before moving on
<!-- bite: 5f4e3d49-783e-4837-8169-1902287d393d -->

You're ready when you can name everyone who holds an end of the pipe in `echo hi | cat`, and who closes each one.

**Next:** [[practicals/your-own-shell-in-c/06-ctrl-c-and-the-background/index|Ctrl-C and the Background]]. Start `sleep 60` in danfo and press Ctrl-C. The program ends, and so does your shell.

## Related
<!-- bite: dfb53856-4df3-4244-afed-4f75dceadd67 -->

- [[os/12-signals-and-ipc|Signals and Inter-Process Communication]]: pipes, and other ways for processes to talk.
- [[practicals/your-own-shell-in-c/04-swapping-the-plugs/index|Swapping the Plugs]]: `dup2` and the three numbers.

## About this lesson
<!-- bite: 422d8e3d-ce35-494c-96d4-ebaa20bd9d7f -->

**Level:** Intermediate. Part 5 of 8 on writing a shell in C. **Checked:** all the code ran with GCC on Linux, and the output is what it printed.
