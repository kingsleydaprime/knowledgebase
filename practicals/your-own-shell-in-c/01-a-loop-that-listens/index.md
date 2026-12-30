---
id: e8b1e766-7414-49c6-a48d-b9e694b9a163
---

# A Loop That Listens

**A shell spends its whole life in one loop: wait for a line, do what it says, and wait again.**

## Before you start
<!-- bite: be8a3ef9-7282-4e26-a424-9785ae2e299f -->

You need C as far as memory: [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]] and [[languages/04-c/08-memory-management|Memory Management]]. You also need Linux, with GCC and Make. On Windows, use WSL, which is Linux running inside Windows.

After this lesson you will be able to:

- read lines until there are no more;
- cut a line into words, and respect quotes;
- say why the list of words ends with a `NULL`.

## What a shell is
<!-- bite: 65ac98f3-c761-41f2-98d7-56650202f338 -->

You open a terminal, type `ls`, and a list of files comes back. Which program read what you typed? Not the window. The window only shows letters. Behind it, another program is listening.

> **A shell is a program that reads commands and runs other programs for the user.**

A **command** is one line that says what to do. "Runs other programs" is the surprising part: the shell doesn't know how to list files. It only knows how to find `ls` and start it.

You use one every day. It's probably called `bash` or `zsh`. We're building our own in C, and it's called **danfo**.

## Think of it like this
<!-- bite: 6985ff1d-627b-4708-a4af-6cb61b06e58c -->

A danfo is the yellow minibus of Lagos. You shout where you're going, and it carries you there. Then it comes back to the bus stop and waits for the next person. It doesn't care why you're going, and it isn't the place you're going to.

Our danfo waits for a line, carries it to the right program, and comes back.

Where the picture stops working: a real danfo waits until it's full. Ours leaves with one passenger.

## The loop
<!-- bite: 9a536bb4-5b84-4315-b787-15ed5dab8bd0 -->

![A circle: show the prompt, read a line, cut it into words, run it, and back to the prompt](../../images/danfo-loop.svg)

> **A prompt is text that a program shows when it is ready for your input.**

It's the bit before the cursor, like `$`. Ours will be `danfo> `.

In this lesson we build everything in the circle except "run it". For now, danfo just shows us the words it heard.

## Step 1: start the project
<!-- bite: f14120e5-9d9d-45ff-a321-58a8133db4c9 -->

Make a folder called `danfo`. Every file goes in it. Save this as `Makefile`, with a real tab before each command:

```make
CFLAGS = -std=gnu17 -Wall -Wextra -g -O2

danfo: *.c *.h
	$(CC) $(CFLAGS) *.c -o danfo

test: danfo
	sh test.sh ./danfo

clean:
	rm -f danfo

.PHONY: test clean
```

`make` builds the program, and `make test` builds it and runs the tests. `-std=gnu17` means "C17, plus the extra things Linux offers". We need those extras, because starting programs isn't part of plain C.

## Step 2: what a line becomes
<!-- bite: e0712cca-739e-4f50-8f17-31e214fbda15 -->

`ls -l "my notes"` has three words. Save this as `words.h`:

```c
#ifndef WORDS_H
#define WORDS_H

#include <stdbool.h>

/// The words of one line. After the last word there is a NULL.
typedef struct {
    char **items;
    int count;
} Words;

bool split_words(const char *line, Words *words);
void free_words(Words *words);

#endif
```

![items points at four boxes. The first three hold ls, -l and my notes, and the last holds NULL. The count is 3](../../images/danfo-words.svg)

Why the `NULL` at the end, when we have a count? Because in the next lesson we hand this list to Linux, and Linux doesn't take a count. It walks along the list until it meets `NULL`. So we build the list the way it will be wanted.

## Step 3: reading one word
<!-- bite: 123f93e7-86c9-4526-a3c0-4369904354e9 -->

A word ends at a space, unless we're inside quotes. The quotes themselves are thrown away. So `"my notes"` is one word of 8 letters.

We don't know how long the word will be. Linux has a neat helper for that, `open_memstream`. It gives you a file that isn't on the disk: you write letters into it, and they land in memory that grows by itself.

Start `words.c` with this:

```c
#include "words.h"

#include <stdio.h>
#include <stdlib.h>

static bool is_space(char c) { return c == ' ' || c == '\t' || c == '\n'; }

static void no_memory(void) {
    fprintf(stderr, "danfo: no memory left\n");
    exit(1);
}
```

And below it:

```c
static void no_memory(void) {
    fprintf(stderr, "danfo: no memory left\n");
    exit(1);
}
```

```c
/// Copies one word without its quotes, and moves past it. NULL if a quote never closes.
static char *read_word(const char **rest) {
    char *text = NULL;
    size_t length = 0;
    FILE *out = open_memstream(&text, &length);
    if (out == NULL) no_memory();

    char quote = '\0'; // the quote we are inside, or 0
    const char *c = *rest;
    for (; *c != '\0' && (quote != '\0' || !is_space(*c)); c++) {
        if (*c == quote) {
            quote = '\0';
        } else if (quote == '\0' && (*c == '\'' || *c == '"')) {
            quote = *c;
        } else {
            fputc(*c, out);
        }
    }
    fclose(out); // now text is ready, with a 0 at its end
    *rest = c;
    if (quote == '\0') return text;
    free(text);
    return NULL;
}
```

`quote` remembers which quote we're inside. That's why `"it's hot"` works: inside `"`, a `'` is just a letter.

## Step 3: the pointer to a pointer
<!-- bite: 42f476c4-be40-4355-8421-205bb95ed4eb -->

`read_word` takes `const char **rest`. Why two stars?

The function has two things to give back: the word, and the place where it stopped reading. A C function returns only one thing. So the caller lends us its own pointer, and `*rest = c` moves it forward.

**Predict:** what words come out of `echo jollof" "rice`?

<details><summary>Check</summary>

Two: `echo` and `jollof rice`. The quote opens in the middle of a word, so the space inside it doesn't end the word. Real shells do the same.

</details>

## Step 4: reading all the words
<!-- bite: 319c09be-2d7f-4288-853a-9f0ee767be8f -->

Add this to the end of `words.c`:

```c
/// Puts a word at the end of the list, and keeps the NULL after it.
static void add_word(Words *words, char *text) {
    words->items = realloc(words->items, (words->count + 2) * sizeof(char *));
    if (words->items == NULL) no_memory();
    words->items[words->count++] = text;
    words->items[words->count] = NULL;
}
```

```c
/// Cuts a line into words. Says what is wrong and gives false if it can't.
bool split_words(const char *line, Words *words) {
    *words = (Words){NULL, 0};
    for (;;) {
        while (is_space(*line)) line++;
        if (*line == '\0') return true;
        char *text = read_word(&line);
        if (text == NULL) {
            fprintf(stderr, "danfo: a quote is never closed\n");
            free_words(words);
            return false;
        }
        add_word(words, text);
    }
}
```

```c
void free_words(Words *words) {
    for (int i = 0; i < words->count; i++) free(words->items[i]);
    free(words->items);
    *words = (Words){NULL, 0};
}
```

`add_word` asks for room for `count + 2` pointers: the old words, the new one, and the `NULL`.

A line with a quote that never closes is a mistake. We say so, free what we had, and go back to waiting. A shell must never stop because of one bad line.

## Step 5: the loop itself
<!-- bite: d4532c70-6e08-434e-8a19-1b3621ca6049 -->

Save this as `main.c`:

```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

#include "words.h"

int main(void) {
    bool interactive = isatty(STDIN_FILENO); // is a person typing?
    char *line = NULL;
    size_t room = 0;
    for (;;) {
        if (interactive) {
            printf("danfo> ");
            fflush(stdout);
        }
        if (getline(&line, &room, stdin) == -1) break; // Ctrl-D, or the end of a file
        Words words;
        if (!split_words(line, &words)) continue;
        for (int i = 0; i < words.count; i++) printf("[%s]", words.items[i]);
        if (words.count > 0) printf("\n");
        free_words(&words);
    }
    if (interactive) printf("\n");
    free(line);
}
```

`getline` reads one line, however long it is. It asks for memory itself and uses the same piece again next time, so we free it once, at the end.

`fflush` matters because the prompt has no new line after it. C keeps text back until a line is complete, so without `fflush` you might stare at an empty screen.

## Step 5: is anybody there?
<!-- bite: 86c0b434-a0f4-4a7a-b117-79dd81661dc0 -->

`isatty` asks: "is my input a terminal?" If a person is typing, danfo shows a prompt. If the lines come from a file, nobody is there to read a prompt, so it stays quiet.

> **End of file (EOF) is the state in which there is nothing more to read from an input.**

At a terminal, you make that happen yourself by pressing **Ctrl-D** on an empty line. `getline` gives `-1`, and we leave the loop. If you forget to check for it, your shell asks forever and nobody answers.

## Step 6: try it
<!-- bite: 2b0e3914-00f1-4011-ab54-791cb632f3f9 -->

```bash
make
./danfo
```

```text
danfo> ls -l "my notes"
[ls][-l][my notes]
danfo> echo "rice
danfo: a quote is never closed
danfo> 
```

Press Ctrl-D to leave.

## Step 7: test it
<!-- bite: 325bb5eb-d156-49c1-aaff-c7fe0fb4270d -->

Save this as `test.sh`, then run `make test`:

```sh
#!/bin/sh
# Gives lines to danfo and compares what comes back.
danfo=$1
passed=0
failed=0

check() { # check LINES WANTED
    got=$(printf '%s\n' "$1" | "$danfo" 2>&1)
    if [ "$got" = "$2" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s\n  got:    %s\n' "$1" "$2" "$got"
    fi
}

check 'ls -l /tmp' '[ls][-l][/tmp]'
check '   ls    -l   ' '[ls][-l]'
check 'echo "jollof rice"' '[echo][jollof rice]'
check "echo 'jollof rice'" '[echo][jollof rice]'
check 'echo jollof" "rice' '[echo][jollof rice]'
check 'echo "it'"'"'s hot"' "[echo][it's hot]"
check 'echo ""' '[echo][]'
check '' ''
check 'echo "rice' 'danfo: a quote is never closed'

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
```

```text
9 passed, 0 failed
```

The line with `'"'"'` looks frightening. It's how you put a `'` inside a text that is itself in `'` quotes: close, add a `'` in double quotes, open again.

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/your-own-shell-in-c/01-a-loop-that-listens/labs/c) beside this lesson.

## Common pitfalls and traps
<!-- bite: dc6f67e6-c033-40b2-9f2b-346498636ec8 -->

1. **Not checking for the end of input.** Ctrl-D then makes the loop spin forever.
2. **Forgetting the `NULL`.** Everything works today, and crashes in the next lesson.
3. **Using the text before `fclose`.** `open_memstream` only promises that the text is ready after `fclose` or `fflush`.
4. **Stopping at the first mistake.** `exit` on a bad line would close the user's terminal.

## Check your understanding
<!-- bite: ffdaf84d-e09f-41c2-bd2a-7ece602f8bcc -->

Try each one before you open the answer.

1. <!-- q: exact id="a05e6af1" answer="3" -->
   How many words does a shell see in `cp "old menu.txt" new.txt`?

   <details><summary>Answer</summary>

   **3**: `cp`, `old menu.txt` and `new.txt`. The space inside the quotes doesn't end the word.

   </details>

2. <!-- q: mcq id="8a8ed02c" -->
   A list of words has a count of 4. How many pointers must it have room for, if it ends with `NULL`?

   - [ ] 3
   - [ ] 4
   - [x] 5

   <details><summary>Answer</summary>

   Four words and one `NULL`.

   </details>

3. <!-- q: open id="e3b7197b" -->
   A shell reads its commands from a file. Why shouldn't it print a prompt?

   <details><summary>Answer</summary>

   Model answer: a prompt tells a person that the shell is ready. With a file, nobody is waiting, and the prompts would get mixed into the output of the programs.

   </details>

## Practice — independent task
<!-- bite: b0f4aa8c-8060-4549-a38a-817c5a163bbd -->

In a real shell, a backslash makes the next character ordinary: `my\ notes` is one word.

1. Add a test: `ls my\ notes` should give `[ls][my notes]`.
2. Change `read_word` until it passes. Leave a backslash inside `'` quotes alone.
3. What should happen if the backslash is the very last character? Choose, and test it.

**Done when** your new tests and the nine old ones pass.

## Before moving on
<!-- bite: a863082e-7bff-4fd4-8cd6-2a9fc4774d29 -->

You're ready when you can explain why the space in `"my notes"` survives, and what Ctrl-D does.

**Next:** [[practicals/your-own-shell-in-c/02-two-of-you/index|Two of You]]. danfo hears every word and does nothing about it. To start another program, it must first make a copy of itself.

## Related
<!-- bite: e551ea88-668c-43dd-ba1d-adfe1a7afa88 -->

- [[build-your-own-shit/07-your-own-shell|Shell guide]]: everything a shell must do, in any language.
- [[compilers/02-lexical-analysis|Lexical Analysis]]: the theory of cutting text into words.

## About this lesson
<!-- bite: 0d7917c1-36c9-4993-a6ec-9c2f109d7dc0 -->

**Level:** Intermediate. Part 1 of 8 on writing a shell in C. **Checked:** all the code ran with GCC on Linux, and the output is what it printed.
