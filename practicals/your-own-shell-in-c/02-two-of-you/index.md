---
id: a392f473-1641-4e9f-b001-325e99f403ba
---

# Two of You

**On Linux, a program starts another program by copying itself, and letting the copy turn into the new one.**

## Before you start
<!-- bite: ffe85309-0994-4a73-9739-6f0242396531 -->

You need [[practicals/your-own-shell-in-c/01-a-loop-that-listens/index|A Loop That Listens]], because we carry on with the same files. [[os/02-processes-and-threads|Processes and Threads]] explains the same ideas from the kernel's side, if you want more.

After this lesson you will be able to:

- start any program with `fork` and `execvp`;
- wait for it and read its exit status;
- say why the code after `execvp` only runs when something went wrong.

## What starting a program is
<!-- bite: ed2e3489-99f5-4def-9432-0407f4ae6599 -->

danfo can hear `ls` and `-l`. But how does it make `ls` run? It can't call it like a function, because `ls` is another program, in another file.

> **A process is a program that is running.**

The program `ls` is a file on your disk, like a recipe in a book. A process is somebody cooking from it. Two people can cook from one recipe at the same time, and that's two processes. Each has its own memory and its own number, the **process ID (PID)**.

So we need a new process, running a different recipe. Linux does that in two moves.

## Think of it like this
<!-- bite: d3429df6-bd07-4254-95e2-b4355ffba1c7 -->

You run a small shop alone, and a customer wants something delivered. You can't leave the shop. So you make a perfect copy of yourself. The copy knows everything you know. Then the copy puts on a rider's uniform, forgets the shop completely, and becomes the delivery rider. You stay, and wait for the rider to report back.

Copying yourself is `fork`. Putting on the uniform is `execvp`. Waiting for the report is `waitpid`.

Where the picture stops working: the rider never becomes you again. When the delivery is done, the copy is gone.

## Where we stopped
<!-- bite: 9fae8e43-ab67-46ed-91f1-f39a2ba3342e -->

danfo cuts a line into words and prints them in brackets. `words.h`, `words.c` and the `Makefile` stay exactly as they are. Today we replace the printing.

## The three calls
<!-- bite: 316804a3-de20-4867-8e38-fce0774c612e -->

![danfo calls fork and becomes two. The child calls execvp and becomes echo, then finishes. The parent calls waitpid and gets the exit status](../../images/danfo-fork.svg)

1. **`fork`** makes a copy of the process that calls it. The old one is the **parent**, and the copy is the **child**.
2. **`execvp`** throws away the program inside a process, and loads another one in its place.
3. **`waitpid`** makes the parent sleep until a child has finished.

## fork gives two answers
<!-- bite: 650d2089-8e06-4f7a-9436-067e8804a707 -->

`fork` is the strangest function in this project. You call it once, and it returns twice: once in the parent, and once in the child.

Both are at the same line, with the same variables. How does each know who it is? By the answer:

- in the child, `fork` gives **0**;
- in the parent, it gives the child's PID, a number above 0;
- if no copy could be made, it gives **-1**, and there is only the parent.

So `if (child == 0)` means "am I the copy?"

## Step 1: becoming another program
<!-- bite: 885c1207-0719-44a9-8636-b08ecaeec9d9 -->

Save this as `run.h`:

```c
#ifndef RUN_H
#define RUN_H

/// Runs one program, waits for it, and gives its exit status.
int run(char **words);

#endif
```

Start `run.c` with this:

```c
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
```

When `execvp` works, it doesn't come back. The program that called it is gone, so there's nobody to come back to. That's why we need no `if`. If the next line runs at all, `execvp` failed.

The `v` in the name says that it takes a list that ends with `NULL`, which is what we built. The `p` says that it looks for the program in the folders named in `PATH`. That's how `ls` becomes `/usr/bin/ls`.

## Step 1: why _exit
<!-- bite: 49d31197-4bd2-45b4-8f06-610d4499211f -->

`exit` tidies up first: it prints any text that C was still keeping back. But the child is a copy, so it has a copy of danfo's waiting text too. It could get printed twice.

`_exit` leaves at once and tidies nothing. The rule is simple: in a child that failed to become something else, use `_exit`.

## Step 2: what the program answers
<!-- bite: f46e1a96-ea9f-4c6d-be06-224a0174760f -->

> **An exit status is a small number that a program gives when it ends, where 0 means that it worked.**

Zero for success looks backwards, but there's one way to succeed and many ways to fail. So the other numbers are free to say what went wrong.

Add this to `run.c`:

```c
/// Unpacks what waitpid gave us into one number.
static int read_status(int raw) {
    if (WIFSIGNALED(raw)) return 128 + WTERMSIG(raw);
    return WEXITSTATUS(raw);
}
```

`waitpid` packs two stories into one number. Either the program ended by itself, with a status, or a **signal** killed it. `WIFSIGNALED` asks which one it was.

A killed program has no status of its own, so shells use 128 plus the signal's number. Signal 9 kills a program at once, so you see 137. If you've ever seen 139, that was 128 + 11, a program that touched memory it shouldn't.

## Step 3: fork, become, wait
<!-- bite: b523e220-3c65-4730-bc24-f258b63493a1 -->

Add this at the end of `run.c`:

```c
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
```

Read it twice: once as the parent, and once as the child. The child goes into `become` and never comes out. The parent skips that line and waits.

**Predict:** what happens if you delete the `waitpid` line?

<details><summary>Check</summary>

danfo doesn't wait, so the next prompt appears while the program is still printing, and the two get mixed up. The status is always 0 too, because nobody asked for the real one. In lesson 6 we'll do this on purpose.

</details>

## Step 4: the loop runs programs
<!-- bite: b9d6a6f1-b2aa-4589-9265-dd9bc6af4a97 -->

Replace `main.c` with this:

```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

#include "run.h"
#include "words.h"

/// Shows the prompt, with the last exit status if it wasn't 0.
static void show_prompt(int status) {
    if (status == 0) {
        printf("danfo> ");
    } else {
        printf("danfo [%d]> ", status);
    }
    fflush(stdout);
}

int main(void) {
    bool interactive = isatty(STDIN_FILENO); // is a person typing?
    char *line = NULL;
    size_t room = 0;
    int status = 0;
    for (;;) {
        if (interactive) show_prompt(status);
        if (getline(&line, &room, stdin) == -1) break; // Ctrl-D, or the end of a file
        Words words;
        if (!split_words(line, &words)) {
            status = 2;
            continue;
        }
        if (words.count > 0) status = run(words.items);
        free_words(&words);
    }
    if (interactive) printf("\n");
    free(line);
    return status;
}
```

The prompt now shows the last status when it isn't 0, so you see at once that something failed. And danfo itself ends with the status of its last command, as other shells do.

## Step 5: try it
<!-- bite: 6a7b7495-a4d9-4236-85bf-1fd02475cdb6 -->

```bash
make
./danfo
```

```text
danfo> echo jollof rice
jollof rice
danfo> nosuchcommand
danfo: nosuchcommand: command not found
danfo [127]> sh -c "exit 7"
danfo [7]> 
```

That's a working shell. Try `ls`, `date`, `nano`, or even `./danfo`, which starts a danfo inside your danfo. Ctrl-D takes you out one level at a time.

127 for "I can't find it" and 126 for "I found it but can't run it" are what every shell uses.

## Step 6: test it
<!-- bite: 8007d352-2cda-4c0d-8431-30666dce391d -->

The tests now look at the exit status too. Replace `test.sh` with this:

```sh
#!/bin/sh
# Gives lines to danfo, then compares what it printed and its exit status.
danfo=$1
passed=0
failed=0

check() { # check LINES WANTED STATUS
    got=$(printf '%s\n' "$1" | "$danfo" 2>&1)
    status=$?
    if [ "$got" = "$2" ] && [ "$status" -eq "$3" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s (%s)\n  got:    %s (%s)\n' "$1" "$2" "$3" "$got" "$status"
    fi
}

check 'echo jollof rice' 'jollof rice' 0
check 'echo "jollof   rice"' 'jollof   rice' 0
check 'true' '' 0
check 'false' '' 1
check 'sh -c "exit 7"' '' 7
check 'nosuchcommand' 'danfo: nosuchcommand: command not found' 127
check '/tmp' 'danfo: /tmp: Permission denied' 126
check "sh -c 'kill -9 \$\$'" '' 137
check 'false
echo still here' 'still here' 0

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
```

```text
9 passed, 0 failed
```

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/your-own-shell-in-c/02-two-of-you/labs/c) beside this lesson.

## Common pitfalls and traps
<!-- bite: 5ff018b9-0e43-4bd5-91ee-24c5588e384f -->

1. **Treating the number from `waitpid` as the status.** It's packed. `false` gives 256, not 1, until you unpack it.
2. **Forgetting `_exit` after `execvp`.** If `execvp` fails, the child carries on as a second danfo, reading the same keyboard. You then have to press Ctrl-D twice, and wonder why.
3. **Never waiting.** Finished children stay in the list of processes until their parent asks about them. Lesson 6 shows one.

## Check your understanding
<!-- bite: 22b142ec-5bcf-4f65-8ba9-64cfd53670ea -->

Try each one before you open the answer.

1. <!-- q: mcq id="94ff8913" -->
   A program calls `fork()`, and it works. In which process does the call give 0?

   - [ ] The parent
   - [x] The child
   - [ ] Both

   <details><summary>Answer</summary>

   The child gets 0. The parent gets the child's process ID, because it will need it to wait.

   </details>

2. <!-- q: exact id="dee39258" answer="143" -->
   Signal 15 kills a program. What exit status does a shell show for it?

   <details><summary>Answer</summary>

   128 + 15 = **143**.

   </details>

3. <!-- q: exact id="610728e5" answer="8" -->
   A program runs `fork(); fork(); fork();` and every call works. How many processes are there at the end, counting the first one?

   <details><summary>Answer</summary>

   **8**. Each call doubles the number: 2, then 4, then 8. The copies run the calls that are left too.

   </details>

4. <!-- q: open id="08b2948e" -->
   `execvp(...)` is followed by a line that prints "command not found", with no `if`. Why isn't it printed every time?

   <details><summary>Answer</summary>

   Model answer: when `execvp` works, the program in the process is replaced, so the next line doesn't exist any more. It only runs if `execvp` failed.

   </details>

## Practice — independent task
<!-- bite: f98c1483-d367-4125-8489-49c642b69def -->

`execvp` finds programs for you. Do its job yourself, with `execv`, which wants the full path.

1. Get the folders with `getenv("PATH")`. They're separated by `:`.
2. For each folder, make `folder/name` and call `execv`. If it comes back, try the next.
3. If the name already has a `/` in it, don't search.

**Done when** all nine tests still pass and `execvp` is gone from `run.c`.

## Before moving on
<!-- bite: d648d2b3-54a2-4645-a7cd-4bee84e0d18f -->

You're ready when you can draw `fork`, `execvp` and `waitpid` from memory, with two lines for the two processes.

**Next:** [[practicals/your-own-shell-in-c/03-the-command-that-cannot-be-a-program/index|The Command That Can't Be a Program]]. Type `cd /usr` in danfo, then `pwd`. You haven't moved. The reason is the copy.

## Related
<!-- bite: 6fc697f8-64e5-4755-9014-9e17d4a663d3 -->

- [[os/02-processes-and-threads|Processes and Threads]]: what the kernel does when you call `fork`.
- [[devops/01-linux/06-process-management|Process Management]]: looking at processes from the terminal.

## About this lesson
<!-- bite: 769dcc5b-9b89-480f-801f-170975482907 -->

**Level:** Intermediate. Part 2 of 8 on writing a shell in C. **Checked:** all the code ran with GCC on Linux, and the output is what it printed.
