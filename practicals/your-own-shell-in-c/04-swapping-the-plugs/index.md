---
id: 09e0769f-8638-426d-a434-2ae14639e540
---

# Swapping the Plugs

**A program writes to number 1 without knowing where it leads, so the shell can point number 1 at a file and the program never notices.**

## Before you start
<!-- bite: 2d28b519-b060-4bce-aa3a-aba883f5dfe1 -->

You need [[practicals/your-own-shell-in-c/03-the-command-that-cannot-be-a-program/index|The Command That Can't Be a Program]], and structs from [[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]].

After this lesson you will be able to:

- say what the numbers 0, 1 and 2 mean to a program;
- send a program's output into a file with `open` and `dup2`;
- explain why `fork` and `execvp` are two calls and not one.

## What redirection is
<!-- bite: d78d1c2b-b65f-4300-b094-9e835062f466 -->

`ls > menu.txt` puts the list in a file. But `ls` has no code for that, and it never sees the `>`. So who did it?

> **Redirection is changing where a program's input comes from, or where its output goes, before the program starts.**

To redirect a letter is to send it to a new address. The person who wrote it doesn't have to know. Here the letter is the output, and the shell is the post office.

## Think of it like this
<!-- bite: ccc735b6-78d6-40ce-b40e-9ea6adcf6827 -->

Your television has a cable at the back, plugged into a decoder. Somebody pulls it out and plugs it into a DVD player. The television does nothing new. It shows whatever comes down its cable.

A program has cables too. The shell changes the plugs, and then switches the program on.

Where the picture stops working: a program can find out what it's plugged into. danfo does that itself, with `isatty`.

## Three numbers
<!-- bite: efa492a3-705b-42a8-859d-c26a9c3383fe -->

> **A file descriptor is a small number that a process uses to refer to something it has open.**

It's like the number on a cloakroom ticket: you don't hold the coat, you hold the number. Every program starts with three:

1. **0 is standard input**, where it reads from.
2. **1 is standard output**, where it prints.
3. **2 is standard error**, where it complains.

![Before: numbers 0, 1 and 2 all go to the terminal. After dup2: 0 and 2 go to the terminal, and 1 goes to menu.txt](../../images/danfo-plugs.svg)

`printf` just writes to number 1. Errors have their own number so that a mistake still reaches your screen when the output goes to a file.

## Where we stopped
<!-- bite: 2264a659-010c-4979-9958-2f24696e75a7 -->

The four signs to add:

- `< file` reads from the file;
- `> file` writes to it, and empties it first;
- `>> file` adds to its end;
- `2> file` sends the errors there.

So far, a line is a list of plain words. Now `>` in `echo a > b` is a sign for danfo, while `">"` in quotes is just a word. After the quotes are gone they look the same, so we must remember which one it was.

## Step 1: words and signs
<!-- bite: 21cfa776-0165-4c5e-8cef-ff55987c964f -->

In `words.h`, replace the struct with these two:

```c
/// One word, or a sign such as > that tells the shell to do something.
typedef struct {
    char *text;
    bool is_sign;
} Word;

/// The words of one line.
typedef struct {
    Word *items;
    int count;
} Words;
```

The `NULL` at the end has gone. We'll build a list with `NULL` later, once the signs are out of the way.

## Step 2: finding the signs
<!-- bite: afbdfc35-9ce1-4762-aeed-e89897ece083 -->

In `words.c`, add this above `is_space`:

```c
// Longer signs come first, so ">>" is tried before ">".
static const char *SIGNS[] = {">>", "2>", ">", "<"};

#define COUNT(array) (sizeof(array) / sizeof((array)[0]))
```

Add this below `is_space`:

```c
/// Does a word without quotes stop at this character?
static bool ends_word(char c) { return is_space(c) || c == '<' || c == '>'; }
```

And use it in the `for` of `read_word`, so that `echo jollof>menu.txt` works without spaces:

```c
    for (; *c != '\0' && (quote != '\0' || !ends_word(*c)); c++) {
```

Then replace `add_word` with these two:

```c
/// Copies the sign that starts here, and moves past it. NULL if there isn't one.
static char *read_sign(const char **rest) {
    for (size_t i = 0; i < COUNT(SIGNS); i++) {
        size_t length = strlen(SIGNS[i]);
        if (strncmp(*rest, SIGNS[i], length) == 0) {
            *rest += length;
            char *text = strdup(SIGNS[i]);
            if (text == NULL) no_memory();
            return text;
        }
    }
    return NULL;
}
```

```c
/// Puts a word at the end of the list.
static void add_word(Words *words, char *text, bool is_sign) {
    words->items = realloc(words->items, (words->count + 1) * sizeof(Word));
    if (words->items == NULL) no_memory();
    words->items[words->count++] = (Word){text, is_sign};
}
```

## Step 2: using them
<!-- bite: 27fb5ff4-0f07-4aa4-9a70-2a219280dfff -->

In `split_words`, look for a sign before looking for a word:

```c
bool split_words(const char *line, int status, Words *words) {
    *words = (Words){NULL, 0};
    for (;;) {
        while (is_space(*line)) line++;
        if (*line == '\0') return true;
        char *sign = read_sign(&line);
        if (sign != NULL) {
            add_word(words, sign, true);
            continue;
        }
        char *text = read_word(&line, status);
        if (text == NULL) {
            fprintf(stderr, "danfo: a quote is never closed\n");
            free_words(words);
            return false;
        }
        add_word(words, text, false);
    }
}
```

And in `free_words`, free the text inside each word:

```c
    for (int i = 0; i < words->count; i++) free(words->items[i].text);
```

Because we only look for a sign at the start of a word, `2>` counts in `ls 2> x`, but in `echo a2> x` the `a2` is a word and `>` is the sign. That's what `bash` does too.

## Step 3: a command
<!-- bite: f2a606c0-66db-482c-94d8-1fd9c19005a7 -->

Now the words must be sorted: some are for the program, and some are files. Save this as `command.h`:

```c
#ifndef COMMAND_H
#define COMMAND_H

#include "words.h"

/// One program to run, and the files to plug into it. It borrows its text from Words.
typedef struct {
    char **words;       // the program and its arguments, with a NULL at the end
    const char *input;  // the file after <, or NULL
    const char *output; // the file after > or >>, or NULL
    const char *errors; // the file after 2>, or NULL
    bool append;        // was it >>?
} Command;

bool read_command(const Words *words, Command *command);
void free_command(Command *command);

#endif
```

"Borrows" is the important word. A command points at texts that belong to `Words`, so it must not free them, and it must be gone before they are.

## Step 4: sorting the words
<!-- bite: 72efe4a9-8bad-437e-8229-b62ff0e4eef9 -->

Save this as `command.c`:

```c
#include "command.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static bool complain(const char *problem) {
    fprintf(stderr, "danfo: %s\n", problem);
    return false;
}

/// Remembers which file goes with a sign.
static void plug(Command *command, const char *sign, const char *file) {
    if (strcmp(sign, "<") == 0) {
        command->input = file;
    } else if (strcmp(sign, "2>") == 0) {
        command->errors = file;
    } else {
        command->output = file;
        command->append = strcmp(sign, ">>") == 0;
    }
}

/// Sorts the words into the program's own words and the files.
bool read_command(const Words *words, Command *command) {
    *command = (Command){0};
    command->words = calloc(words->count + 1, sizeof(char *)); // calloc fills it with NULL
    if (command->words == NULL) return complain("no memory left");

    int count = 0;
    for (int i = 0; i < words->count; i++) {
        Word word = words->items[i];
        if (!word.is_sign) {
            command->words[count++] = word.text;
        } else if (i + 1 == words->count || words->items[i + 1].is_sign) {
            free_command(command);
            return complain("a file name is missing after < or >");
        } else {
            plug(command, word.text, words->items[++i].text);
        }
    }
    if (count > 0) return true;
    free_command(command);
    return complain("there is no command to run");
}

void free_command(Command *command) {
    free(command->words);
    *command = (Command){0};
}
```

`calloc` fills the memory with zeros. So whichever word is the last one, the pointer after it is already `NULL`, and `execvp` will be happy.

`++i` steps over the file name, so it doesn't end up among the program's own words.

## Step 5: changing the plugs
<!-- bite: 8f38d1e5-2811-45fb-a6c7-ee8f8f1fc8be -->

In `run.h`, add `#include "command.h"` and change the function:

```c
/// Runs one command, waits for it, and gives its exit status.
int run(const Command *command);
```

In `run.c`, add `#include <fcntl.h>` below `errno.h`. Then add this above `become`:

```c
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
```

`dup2(file, number)` makes `number` lead to the same place as `file`. If `number` was open, it's closed first. After that we don't need the first number any more, so we close it.

`0644` is who may use a new file: you can read and write, and everyone else can only read.

## Step 5: before the change of uniform
<!-- bite: aebd8d2f-7f7d-4574-bcdd-a7e5643c68db -->

Replace the start of `become`, up to the call of `execvp`:

```c
static _Noreturn void become(const Command *command) {
    plug_file(command->input, O_RDONLY, STDIN_FILENO);
    plug_file(command->output, O_WRONLY | O_CREAT | (command->append ? O_APPEND : O_TRUNC), STDOUT_FILENO);
    plug_file(command->errors, O_WRONLY | O_CREAT | O_TRUNC, STDERR_FILENO);

    char **words = command->words;
    execvp(words[0], words);
```

`O_TRUNC` empties the file, `O_APPEND` writes at its end, and `O_CREAT` makes it if it isn't there.

At the bottom, two lines of `run` change:

```c
int run(const Command *command) {
```

```c
    if (child == 0) become(command);
```

Look at **where** this happens. We're in the child, so danfo's own plugs are safe. And the new program hasn't started, so it finds the plugs already changed. That gap between `fork` and `execvp` is why they are two calls.

## Step 6: one line at a time
<!-- bite: 9124c7ef-e27f-4488-8a4f-f4e690017935 -->

In `main.c`, add `#include "command.h"`, and put this above `main`:

```c
/// Runs one line and gives its exit status.
static int do_line(const char *line, int status) {
    Words words;
    if (!split_words(line, status, &words)) return 2;
    Command command;
    if (words.count == 0) {
        // an empty line changes nothing
    } else if (!read_command(&words, &command)) {
        status = 2;
    } else {
        if (!run_builtin(command.words, &status)) status = run(&command);
        free_command(&command);
    }
    free_words(&words);
    return status;
}
```

The loop in `main` gets shorter. After `getline`, there's only this:

```c
        status = do_line(line, status);
```

## Step 7: try it
<!-- bite: de295ec4-dcf2-459d-b75c-cc31ccfc2085 -->

```bash
make
./danfo
```

```text
danfo> echo jollof > menu.txt
danfo> echo suya >> menu.txt
danfo> cat < menu.txt
jollof
suya
danfo> wc -l < menu.txt
2
```

**Predict:** `wc -l menu.txt` prints `2 menu.txt`. Why does `wc -l < menu.txt` print only `2`?

<details><summary>Check</summary>

With `<`, `wc` never learns the name of the file. danfo opened it, and `wc` only sees something on number 0.

</details>

## Step 8: test it
<!-- bite: 782e7f10-1ffd-425d-9691-7120e6817d0f -->

In `test.sh`, add these lines below `danfo=$1`:

```sh
export F=$(mktemp) # an empty file, removed at the end
trap 'rm -f "$F"' EXIT
```

And these below the last `check`:

```sh
check 'echo jollof > $F
cat < $F' 'jollof' 0
check 'echo jollof>$F
echo suya >> $F
cat $F' 'jollof
suya' 0
check 'ls /nowhere 2> $F
wc -l < $F' '1' 0
check 'echo "2 > 1"' '2 > 1' 0
check 'cat < /nowhere' 'danfo: /nowhere: No such file or directory' 1
check 'echo hi >' 'danfo: a file name is missing after < or >' 2
check '> $F' 'danfo: there is no command to run' 2
```

```text
26 passed, 0 failed
```

`F` works inside danfo because it's an exported variable, and danfo got a copy of it.

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/your-own-shell-in-c/04-swapping-the-plugs/labs/c) beside this lesson.

## Common pitfalls and traps
<!-- bite: 6cd6ffa5-162e-4604-98ba-5a4d738ed129 -->

1. **`sort menu.txt > menu.txt` leaves you with an empty file.** The shell empties it before `sort` starts. Every shell does this, so use another file name.
2. **Changing the plugs in the parent.** Then danfo's own prompt goes into the file, and so does everything after it.
3. **Leaving `>` among the words.** `echo` would happily print it.
4. **Forgetting `O_CREAT`'s third argument.** `open` then uses whatever number happens to be there for the permissions.

## Check your understanding
<!-- bite: 2abc2991-2420-444f-8ce2-026bd700d468 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ea1a5c2c" -->
   You run `gcc bad.c > log.txt`, and the error messages still appear on the screen. Why?

   - [ ] `gcc` ignores redirection
   - [x] Errors go to number 2, and `>` only changes number 1
   - [ ] The file couldn't be opened

   <details><summary>Answer</summary>

   `>` moves standard output, number 1. Errors go to number 2, so you need `2> log.txt`.

   </details>

2. <!-- q: gap id="84ad4e0b" answers="fork;execvp|exec" -->
   A shell changes the plugs in the child, after `___` and before `___`.

   <details><summary>Answer</summary>

   After **fork**, so the shell's own plugs are safe, and before **execvp**, so the new program finds them changed.

   </details>

3. <!-- q: exact id="b9752559" answer="2" -->
   `notes.txt` has 5 lines. You run `echo a > notes.txt`, then `echo b >> notes.txt`. How many lines does it have now?

   <details><summary>Answer</summary>

   **2**. `>` empties the file first, then writes `a`. `>>` adds `b` at the end.

   </details>

## Practice — independent task
<!-- bite: 55918fe0-540e-4617-b63a-b55fc5f98e73 -->

Add `2>>`, which adds errors to the end of a file.

1. Write the test first. Run `ls /nowhere` twice with `2>>`, and count the lines.
2. Add the sign. Think about where it goes in the list.
3. `Command` needs to remember one more thing.

**Done when** the test gives 2 lines, and the 26 old ones pass.

## Before moving on
<!-- bite: 0bdf22c9-a3d6-4bde-b2a2-ed018195156b -->

You're ready when you can say what `dup2(file, 1)` does, and in which process danfo calls it.

**Next:** [[practicals/your-own-shell-in-c/05-joining-programs-with-pipes/index|Joining Programs with Pipes]]. If number 1 can lead to a file, can it lead straight into another program?

## Related
<!-- bite: a04fe317-2201-413d-955e-5298df3f5189 -->

- [[os/01-what-an-os-is|What an OS Is]]: who keeps the list behind these numbers.
- [[build-your-own-shit/07-your-own-shell|Shell guide]]: redirection in other languages.

## About this lesson
<!-- bite: 0c834484-5f8c-47c3-8409-226fdc2ab7a5 -->

**Level:** Intermediate. Part 4 of 8 on writing a shell in C. **Checked:** all the code ran with GCC on Linux, and the output is what it printed.
