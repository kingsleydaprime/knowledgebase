---
id: e9142b20-a2bd-478a-af22-cbdc72501688
---

# Ctrl-C and the Background

**Ctrl-C isn't a letter that programs read. It makes the terminal send a signal, and a process can choose to ignore it.**

## Before you start
<!-- bite: e3dfbb95-7ab3-424c-9eba-c1e53437fca8 -->

You need [[practicals/your-own-shell-in-c/05-joining-programs-with-pipes/index|Joining Programs with Pipes]].

After this lesson you will be able to:

- keep a shell alive when Ctrl-C ends the program it started;
- run a program in the background with `&`;
- explain what a zombie process is, and get rid of it.

## What a signal is
<!-- bite: c698604c-3aaf-45cc-8e67-538c6125a317 -->

Start danfo, run `sleep 60`, and press Ctrl-C. `sleep` ends, and you're out of danfo as well. A shell that dies whenever you stop a program isn't much of a shell. So what did Ctrl-C do?

> **A signal is a short message that the kernel delivers to a process to tell it that something happened.**

It's more like a tap on the shoulder than a letter. There's nothing inside it, only which kind of tap it was. Each kind has a name and a number. Ctrl-C sends **SIGINT**, number 2, "please interrupt what you're doing". If a program hasn't said what to do about it, it ends.

## Think of it like this
<!-- bite: 2d78876a-b7eb-4b47-960b-6680e6a23e01 -->

A teacher claps to end the noise. The clap isn't aimed at one pupil. Everybody in the room hears it. Whoever has been told "the clap isn't for you" just carries on.

The terminal claps, and danfo is in the room.

Where the picture stops working: there's one signal nobody can ignore. It's number 9, SIGKILL.

## Two choices
<!-- bite: 1bada919-551f-4c0a-99f3-fbd181f98a75 -->

![Ctrl-C goes to the terminal, which sends SIGINT to danfo, which ignores it, and to sleep 60, which ends](../../images/danfo-ctrl-c.svg)

`signal(SIGINT, …)` tells the kernel what to do when that signal comes. We need two of the answers:

1. **`SIG_IGN`**: ignore it.
2. **`SIG_DFL`**: do the default thing. For SIGINT, that means end.

## Step 1: danfo ignores it
<!-- bite: 60b640ca-8e35-49f9-ac06-5f14d96b8ed2 -->

In `main.c`, add `#include <signal.h>`, and this below `interactive`:

```c
    if (interactive) {
        signal(SIGINT, SIG_IGN);  // Ctrl-C is for the programs, not for danfo
        signal(SIGQUIT, SIG_IGN); // and so is Ctrl-\, which is stronger
    }
```

Only when a person is typing. If danfo is running a file of commands, Ctrl-C should end the whole thing.

## Step 2: the child must not
<!-- bite: f0d68fe0-ee55-4178-a612-67367f681668 -->

Build it and try `sleep 60` again. Now Ctrl-C does nothing at all. You have to wait a whole minute.

> **A signal that is ignored stays ignored after `fork` and after `execvp`.**

The child is a copy, and copied danfo's deaf ears too. So the child must put things back before it becomes another program. In `run.c`, add `#include <signal.h>`, and put this at the top of `become`:

```c
    signal(SIGINT, SIG_DFL); // Ctrl-C works on programs again
    signal(SIGQUIT, SIG_DFL);
```

This is the same gap between `fork` and `execvp` that we used for the plugs.

```text
danfo> sleep 60
^C
danfo [130]> 
```

130 is 128 + 2. A signal ended the program, and its number was 2.

## Step 3: not waiting
<!-- bite: 389ef3f3-15cf-4359-8e5f-a0b90c870b7a -->

Some work takes long, and you'd like your prompt back.

> **A background process is one that the shell doesn't wait for.**

You ask for it with `&` at the end of the line: `sleep 60 &`. The program runs as usual. The only thing that changes is danfo, which doesn't call `waitpid`.

`&` is a new sign. In `words.c`:

```c
static const char *SIGNS[] = {">>", "2>", ">", "<", "|", "&"};
```

```c
static bool ends_word(char c) { return is_space(c) || (c != '\0' && strchr("<>|&", c) != NULL); }
```

`strchr` looks for a character in a text. It would also find the 0 at the end, so we rule that out first.

## Step 3: reading the sign
<!-- bite: 4bef6e83-c9bc-4849-b416-b2b441df5f1d -->

In `command.h`, a pipeline remembers whether it had a `&`:

```c
    int count;
    bool background; // does it end with &?
} Pipeline;
```

In `command.c`, a command also stops at `&`. In `read_command`:

```c
        } else if (strcmp(word.text, "|") == 0 || strcmp(word.text, "&") == 0) {
            break;
```

And in `read_pipeline`, change the end of the loop:

```c
        if (at == words->count) return true;
        if (strcmp(words->items[at].text, "&") == 0) {
            pipeline->background = true;
            if (at + 1 == words->count) return true;
            free_pipeline(pipeline);
            return complain("& must be the last thing on the line");
        }
```

## Step 4: a trap in run
<!-- bite: a92cc99f-b65f-4021-9854-8055a024442c -->

Until now, `run` ended with `wait(&raw)`, which takes **any** child that finishes. With a program in the background, that could be the wrong one. danfo would count it, and stop waiting too early.

So we remember the children, and wait for each by its own number. In `run.c`, add `#include <stdlib.h>` and replace `run`:

```c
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
```

In `main.c`, a builtin with `&` goes to a child as well, like one in a pipeline:

```c
        bool alone = pipeline.count == 1 && !pipeline.background;
```

## Step 5: the dead who stay
<!-- bite: 876d68d5-b11a-4706-bec3-6aa5acbdb9ba -->

Try `sleep 0.1 &`, and then look at the processes:

```text
danfo> sleep 0.1 &
danfo> ps -o pid,stat,comm
    PID STAT COMMAND
 105950 Ss+  danfo
 105959 Z+   sleep <defunct>
 105960 R+   ps
```

`sleep` has finished, but it's still in the list, marked `Z`.

> **A zombie is a process that has ended, but whose parent hasn't yet asked for its exit status.**

It uses no memory and does no work. It's one line in the kernel's list, kept because the parent might still ask "how did it go?". But the list has a limit, and a shell that runs for weeks could fill it.

## Step 6: asking without waiting
<!-- bite: 0d093be8-0fc6-4b10-83bb-99231de92339 -->

`waitpid` can also just have a look. With `WNOHANG`, it gives 0 at once if nobody has finished. In `run.h`, add:

```c
/// Collects the background programs that have finished.
void collect_finished(bool interactive);
```

And at the end of `run.c`:

```c
void collect_finished(bool interactive) {
    int raw = 0;
    pid_t child;
    while ((child = waitpid(-1, &raw, WNOHANG)) > 0) {
        if (interactive) printf("[%d] finished\n", child);
    }
}
```

`-1` means "any child". Here that's just what we want, because nobody in the foreground is running at this moment.

In `main.c`, call it at the top of the loop, before the prompt:

```c
        collect_finished(interactive);
```

## Step 7: try it
<!-- bite: dad6a5f7-988d-4ec5-8568-908e5a05a6c3 -->

```bash
make
./danfo
```

```text
danfo> sleep 0.5 &
danfo> echo hi
hi
[102887] finished
danfo> 
```

Your number will be different. The message comes just before a prompt, because that's when we look. If nothing seems to happen, press Enter.

**Predict:** run `sleep 5 &`, then `sleep 60`, and press Ctrl-C. Which of them ends?

<details><summary>Check</summary>

Both. The clap is heard by everyone in the room, and the one in the background is still in the room. That isn't what we want. Fixing it is the next lesson.

</details>

## Step 8: test it
<!-- bite: 9ce3d2e9-c8af-41a3-b241-a1ea992b5bc8 -->

Add these to `test.sh`, above the check for `echo hi |`:

```sh
check 'sh -c "sleep 0.2; echo later" &
echo first
sleep 0.5' 'first
later' 0
check 'sleep 0.1 &
sleep 0.3
echo $?' '0' 0
check 'false &
echo $?' '0' 0
check 'echo "salt & pepper"' 'salt & pepper' 0
check 'sleep 1 & echo hi' 'danfo: & must be the last thing on the line' 2
check '&' 'danfo: there is no command to run' 2
```

```text
41 passed, 0 failed
```

Ctrl-C needs a real keyboard, so test that one by hand.

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/your-own-shell-in-c/06-ctrl-c-and-the-background/labs/c) beside this lesson.

## Common pitfalls and traps
<!-- bite: 43291f4a-4287-41bd-9985-a5bea3664350 -->

1. **Forgetting `SIG_DFL` in the child.** Then nothing you start can be stopped with Ctrl-C.
2. **Using `wait` when there are background programs.** It may give you the wrong child.
3. **Never collecting.** The zombies pile up, and nobody notices for weeks.
4. **Thinking that `kill -9` removes a zombie.** It's already dead. Only its parent can clear it, by asking, or by ending itself.

## Check your understanding
<!-- bite: 2455b3a9-f2b6-4c1e-9689-91d48232fb10 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7db66952" -->
   A shell ignores SIGINT, and the programs it starts can't be stopped with Ctrl-C either. What's missing?

   - [ ] `WNOHANG` in `waitpid`
   - [x] Setting SIGINT back to the default in the child, before `execvp`
   - [ ] An `&` after the command

   <details><summary>Answer</summary>

   An ignored signal stays ignored through `fork` and `execvp`, so the child must undo it.

   </details>

2. <!-- q: exact id="bf14b1b7" answer="131" -->
   Ctrl-\ sends SIGQUIT, signal number 3. What exit status does a shell show for a program that it ended?

   <details><summary>Answer</summary>

   128 + 3 = **131**.

   </details>

3. <!-- q: gap id="44e2bd09" answers="zombie;waitpid|wait" -->
   A process that has ended but is still in the list is called a `___`. It goes away when its parent calls `___`.

   <details><summary>Answer</summary>

   A **zombie**. Its parent collects the exit status with **waitpid**, and then the kernel can forget it.

   </details>

4. <!-- q: open id="09cbd617" -->
   Why does a shell check for finished background programs just before showing the prompt, and not in the middle of a command?

   <details><summary>Answer</summary>

   Model answer: at that moment no foreground program is running, so asking about "any child" can't take the wrong one, and the message doesn't land in the middle of another program's output.

   </details>

## Practice — independent task
<!-- bite: 26d17f71-0a55-4da7-91b3-389fb4f4a3bb -->

At an empty prompt, Ctrl-C prints `^C` and nothing else. Real shells show a fresh prompt.

1. Write a function `void on_ctrl_c(int number)` that does almost nothing, and give it to `sigaction` for SIGINT, without `SA_RESTART`.
2. `getline` now stops with `-1`, and `errno` is `EINTR`. That isn't the end of the input. Call `clearerr(stdin)`, print a new line, and go round again.
3. A function you wrote can't survive `execvp`, so what does the child need now?

**Done when** Ctrl-C at the prompt gives a new prompt, and Ctrl-D still leaves.

## Before moving on
<!-- bite: 1d4e0509-41a2-40d6-8277-ce9ffcc4e0cf -->

You're ready when you can explain what `SIG_IGN` does in danfo, and why the child undoes it.

**Next:** [[practicals/your-own-shell-in-c/07-a-room-for-each-job/index|A Room for Each Job]]. Everyone hears the clap, even the programs in the background. They need rooms of their own.

## Related
<!-- bite: 1a4fe735-0391-437c-85c0-374c9101bb55 -->

- [[os/12-signals-and-ipc|Signals and Inter-Process Communication]]: all the signals, and what a handler may do.
- [[devops/01-linux/06-process-management|Process Management]]: `ps`, `kill` and `&` in daily use.

## About this lesson
<!-- bite: c0f675a4-55d7-43d7-b872-2c9aaa81c816 -->

**Level:** Advanced. Part 6 of 8 on writing a shell in C. **Checked:** all the code ran with GCC on Linux, and the output is what it printed.
