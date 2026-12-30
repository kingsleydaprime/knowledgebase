---
id: c46bd489-9b66-4883-aa11-7db981557e90
---

# The Command That Can't Be a Program

**`cd` has to live inside the shell, because no process can move another one to a new folder.**

## Before you start
<!-- bite: 5382f1b5-3412-406e-9dd8-93334d704685 -->

You need [[practicals/your-own-shell-in-c/02-two-of-you/index|Two of You]]: `fork`, `execvp` and `waitpid`.

After this lesson you will be able to:

- explain why `cd`, `export` and `exit` are built into every shell;
- change a process's folder and its environment;
- replace `$NAME` and `$?` with their values.

## What a builtin is
<!-- bite: 24b3a032-7959-4634-8da8-f1e99320e240 -->

danfo can run any program on your computer. So why does `cd /usr` do nothing?

> **A builtin is a command that the shell carries out itself, without starting another program.**

"Built in" is meant literally: the code is inside danfo. There are only a few of them, and they all have the same excuse. They change something about the shell itself, and only the shell can do that.

## Think of it like this
<!-- bite: 1fc0be7c-6eda-401d-9a8b-a9054d672011 -->

You want to be in the kitchen. So you send your younger brother to the kitchen. He goes, he arrives, and he comes back to tell you that it went well. Where are you? Still on the chair.

Some things you must do with your own legs.

Where the picture stops working: your brother could carry you. A child process has no way to move its parent.

## See it fail
<!-- bite: 18201ff5-449d-4568-bfb5-e1ac608f5413 -->

Go to `/tmp` in your normal shell, start the danfo from the last lesson, and type:

```text
danfo> cd /usr
danfo> pwd
/tmp
```

On Fedora there really is a small program at `/usr/bin/cd`, so there's not even an error. On many other systems you get "command not found". Either way, you haven't moved.

![Left: a child changes its own folder to usr and ends, and danfo is still in tmp. Right: danfo changes its own folder, and is in usr](../../images/danfo-folder.svg)

> **The working directory of a process is the folder that its relative paths start from.**

A **directory** is a folder. A **relative path** is one that doesn't start with `/`, such as `notes.txt`. Each process has its own working directory, and `fork` gives the child a copy. The child changed the copy, and then it died.

## Step 1: a file for builtins
<!-- bite: 4628e30a-fd5e-4cdc-822a-f703392d09f6 -->

Save this as `builtins.h`:

```c
#ifndef BUILTINS_H
#define BUILTINS_H

#include <stdbool.h>

/// Runs a command that danfo does itself. Gives false if it isn't one.
bool run_builtin(char **words, int *status);

#endif
```

The answer is "did I handle it?". The exit status goes through the pointer. So the loop can say: if it isn't a builtin, run it as a program.

## Step 2: cd
<!-- bite: 351d124f-3f5d-45f6-a246-ecde756db29f -->

Start `builtins.c` with this:

```c
#include "builtins.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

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
```

`chdir` asks the kernel to move **this** process. On its own, `cd` takes you home, and the shell knows where home is from a variable called `HOME`. That brings us to variables.

## Step 3: export
<!-- bite: d8187c85-319a-498c-abd1-1c615b6fc5c8 -->

> **Environment variables are named texts that a process has, and that its children get a copy of.**

They're like instructions you give a messenger before sending them out: `HOME` is where you live, `PATH` is where programs are kept. Every program you start gets its own copy.

A child can't change the parent's copy. It's the same story as `cd`, so `export` must be a builtin too. Add this to `builtins.c`:

```c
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
```

We cut the word in two by writing a 0 over the `=`. The word belongs to us and we free it soon, so scribbling on it is fine. `setenv` makes its own copy.

## Step 4: choosing
<!-- bite: 40e11b13-78ca-4e99-ab90-ba605c0bd061 -->

Add this at the end of `builtins.c`:

```c
bool run_builtin(char **words, int *status) {
    if (strcmp(words[0], "cd") == 0) {
        *status = change_folder(words);
    } else if (strcmp(words[0], "export") == 0) {
        *status = export(words);
    } else if (strcmp(words[0], "exit") == 0) {
        _exit(words[1] != NULL ? atoi(words[1]) : *status);
    } else {
        return false;
    }
    return true;
}
```

`exit` with no number uses the status of the last command. That's why `status` must already hold it when we call this. We use `_exit` here as well, so that the same line will be safe when a child runs it, in lesson 5.

**Predict:** what would happen if `exit` were a normal program?

<details><summary>Check</summary>

danfo would copy itself, the copy would become `exit`, and it would end. danfo would say "all done" and show the next prompt. You could never leave that way.

</details>

## Step 5: dollar signs
<!-- bite: e7f8a18a-4cfe-4ba0-86c8-3f32a241e898 -->

`echo $HOME` prints your home folder. Does `echo` know about variables? No. The shell swaps the text before `echo` ever starts.

> **Expansion is the step in which a shell replaces parts of a command with their values.**

In `words.c`, add `#include <string.h>` below the other two. Then add this above `no_memory`:

```c
/// The characters a variable's name can have.
static bool is_name(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '_';
}
```

And this below `no_memory`:

```c
/// Writes the value of the variable that starts at this $. Gives the last character it used.
static const char *expand(const char *dollar, int status, FILE *out) {
    if (dollar[1] == '?') {
        fprintf(out, "%d", status);
        return dollar + 1;
    }
    size_t length = 0;
    while (is_name(dollar[1 + length])) length++;
    if (length == 0) { // a $ on its own is just a $
        fputc('$', out);
        return dollar;
    }
    char *name = strndup(dollar + 1, length);
    if (name == NULL) no_memory();
    const char *value = getenv(name);
    if (value != NULL) fputs(value, out);
    free(name);
    return dollar + length;
}
```

`$?` is special. It isn't in the environment. It's the exit status of the last command, so danfo has to pass it in.

A name that isn't set gives nothing at all, and no error. Real shells do that too.

## Step 5: only where it's allowed
<!-- bite: a74b3d99-fbfe-47e1-afd8-a5895dea6536 -->

`'$HOME'` in single quotes must stay as it is, while `"$HOME"` in double quotes is replaced. That's the whole difference between the two quotes.

In `read_word`, change the first line, and add the case for `$` above the last `else`:

```c
static char *read_word(const char **rest, int status) {
```

```c
        } else if (*c == '$' && quote != '\'') {
            c = expand(c, status, out);
```

`expand` gives back the last character it used, and the `c++` of the loop steps past it.

`split_words` must pass the status along. Change its first line, and its call:

```c
bool split_words(const char *line, int status, Words *words) {
```

```c
        char *text = read_word(&line, status);
```

Change it in `words.h` too:

```c
bool split_words(const char *line, int status, Words *words);
```

## Step 6: ask the builtins first
<!-- bite: c84ebbb9-b62b-40e7-90e4-2e153bf5702a -->

In `main.c`, add `#include "builtins.h"` above `run.h`, and change these two lines:

```c
        if (!split_words(line, status, &words)) {
```

```c
        if (words.count > 0 && !run_builtin(words.items, &status)) status = run(words.items);
```

`&&` stops as soon as it knows the answer. So this reads: if there are words, and it isn't a builtin, then run it.

## Step 7: try it
<!-- bite: a88e8573-0ca0-4455-a58d-bcc067ebb56c -->

```bash
make
./danfo
```

```text
danfo> cd /usr
danfo> pwd
/usr
danfo> false
danfo [1]> echo $?
1
danfo> echo '$HOME'
$HOME
```

## Step 8: test it
<!-- bite: 9f6593f8-1c09-4e59-82a0-f751d6c94722 -->

Add these to `test.sh`, below the last `check`:

```sh
check 'cd /usr
pwd' '/usr' 0
check 'cd /nowhere' 'danfo: cd: /nowhere: No such file or directory' 1
check "export FOOD=amala
sh -c 'echo \$FOOD'" 'amala' 0
check 'export FOOD=amala
echo "I want $FOOD"' 'I want amala' 0
check "echo '\$HOME'" '$HOME' 0
check 'sh -c "exit 7"
echo $?' '7' 0
check 'echo $' '$' 0
check 'echo a$NOTHING_HERE.' 'a.' 0
check 'exit 3
echo never' '' 3
check 'false
exit' '' 1
```

```text
19 passed, 0 failed
```

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/your-own-shell-in-c/03-the-command-that-cannot-be-a-program/labs/c) beside this lesson.

## Common pitfalls and traps
<!-- bite: b53e9fe8-c019-47cf-a600-ce5afe4bde0b -->

1. **Checking for builtins after `fork`.** Then `cd` moves the child again, and we're back where we started.
2. **Expanding inside single quotes.** People use them exactly to stop that.
3. **Expecting a value with spaces to become several words.** In `bash`, `$NAME` without quotes is cut at its spaces. In danfo it always stays one word. That's one trap fewer, but it is different.

## Check your understanding
<!-- bite: cf254251-011c-4e99-8f54-59d9f70595c8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="96252fd9" -->
   Which of these must be a builtin?

   - [ ] `ls`, which lists files
   - [x] `umask`, which changes a setting of the shell's own process
   - [ ] `date`, which prints the time

   <details><summary>Answer</summary>

   `umask`. It changes the shell's own process, and a child could only change its own copy. The other two just print something, so any process can do it.

   </details>

2. <!-- q: exact id="91aff284" answer="$FOOD" -->
   `FOOD` is set to `amala`. What does `echo '$FOOD'` print?

   <details><summary>Answer</summary>

   **$FOOD**. Single quotes stop the expansion. With double quotes it would print `amala`.

   </details>

3. <!-- q: open id="7e0f3926" -->
   A friend writes a program that calls `chdir("/home")`, runs it, and says it's broken because the terminal is still in the old folder. What do you tell them?

   <details><summary>Answer</summary>

   Model answer: the program worked. It changed its own working directory, and then it ended. The shell is another process with its own working directory, and nothing changed that one.

   </details>

## Practice — independent task
<!-- bite: afc22e92-d671-4c26-9f11-2e68940de174 -->

Make `cd -` go back to the folder you were in before.

1. Before `chdir`, get the current folder with `getcwd(NULL, 0)`, and free it later.
2. After a `cd` that worked, save it in the variable `OLDPWD`.
3. When the word after `cd` is `-`, go to `OLDPWD` and print it.

**Done when** `cd /usr`, `cd /tmp`, `cd -` leaves you in `/usr`, and a `cd` that fails doesn't change `OLDPWD`.

## Before moving on
<!-- bite: dba00646-7b8a-4218-83f4-a753f4be99c4 -->

You're ready when you can explain, with the word "copy", why `cd` and `export` are builtins.

**Next:** [[practicals/your-own-shell-in-c/04-swapping-the-plugs/index|Swapping the Plugs]]. Everything a program prints lands on your screen. What if you want it in a file, and the program doesn't know how?

## Related
<!-- bite: 2fa79ae2-ed5b-4132-ab4c-564a2d5623ba -->

- [[devops/01-linux/12-bash-scripting|Bash Scripting]]: variables and quotes from the user's side.
- [[practicals/your-own-shell-in-c/02-two-of-you/index|Two of You]]: where the copy comes from.

## About this lesson
<!-- bite: fdbfda94-8bff-4634-adca-77d678708b58 -->

**Level:** Intermediate. Part 3 of 8 on writing a shell in C. **Checked:** all the code ran with GCC on Linux, and the output is what it printed.
