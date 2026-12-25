---
id: 914953fc-e88e-4c4d-99ef-ddabc06b5447
---

# Words That Point

**In C, a word cut out of some text can be just an arrow to where it starts and a number for how long it is.**

## Before you start
<!-- bite: 8222be35-1653-444d-a858-140aeee9ba73 -->

You need C as far as arrays and strings: [[languages/04-c/03-headers-and-the-translation-unit|Headers and the Translation Unit]], [[languages/04-c/06-pointers|Pointers]] and [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]]. You don't need the Go or Rust version of this project, and you don't need to know how languages are made.

After this lesson you will be able to:

- describe a piece of text with a pointer and a length;
- write a lexer that never asks for memory;
- explain why the 0 at the end of C text makes it safe to look ahead.

## What a lexer in C is
<!-- bite: 166802de-a4cf-4fac-a3d0-d522bb4105b9 -->

A programming language is a program that reads text and does what the text says. We're building one called **Suya**, in C. The first part takes a line like `let price = 1500;` and cuts it into words.

> **A lexer is a program that converts a sequence of characters into a sequence of tokens.**

A **character** is one letter, digit or sign. A **token** is one word of the program, and `;` counts as a word too. So the lexer turns letters into words, as you do when you read.

Why C? Because C helps with almost nothing. There is no text type, no list, and nobody cleans up after you. Everything Go and Rust do quietly, you'll do with your own hands, and by the end you'll have written the part that cleans up too.

## Think of it like this
<!-- bite: fbfce745-f0af-4e4c-a7cc-c4f8347277f3 -->

A teacher marks a newspaper with a highlighter. "This word, from here, five letters long." The teacher doesn't cut the paper or copy the word into a notebook. The word stays where it is, and the mark says where to look.

Our tokens are highlighter marks on the source code.

Where the picture stops working: if someone throws the newspaper away, you can see that it's gone. In C the marks still look fine, and they point at rubbish. So we must keep the source until the very end.

## The three jobs
<!-- bite: 20efce5c-267e-4efb-95bf-4d54ada967c1 -->

1. **Lexing**: cut the text into words.
2. **Parsing**: build a tree that shows which words belong together.
3. **Evaluating**: walk the tree and do what it says.

![Source code goes to the lexer, which makes tokens, then to the parser, which makes a tree, then to the evaluator, which gives the output](../../images/suya-pipeline.svg)

We start with the first.

## Step 1: start the project
<!-- bite: 46cabce0-b81c-440c-94a5-f2b96d5add43 -->

Make a folder called `suya`. Every file goes in it. Save this as `Makefile`, and use a real tab before each command:

```make
CFLAGS = -std=c17 -Wall -Wextra -Werror=switch -g -O2

suya: *.c *.h
	$(CC) $(CFLAGS) *.c -o suya -lm

test: suya
	sh test.sh ./suya

clean:
	rm -f suya

.PHONY: test clean
```

`make` now builds the program, and `make test` builds it and runs the tests. The flags ask GCC to warn us about nearly everything. `-Werror=switch` will become our best friend in the next lesson.

## Step 2: stop at a mistake
<!-- bite: 37742299-606f-4859-8814-024dc9ac5d11 -->

When a Suya program has a mistake, we say so and stop. Save this as `error.h`:

```c
#ifndef ERROR_H
#define ERROR_H

/// Reports a mistake in the user's program, and stops.
_Noreturn void fail(int line, const char *format, ...);

#endif
```

And this as `error.c`:

```c
#include "error.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>

_Noreturn void fail(int line, const char *format, ...) {
    fflush(stdout); // what the program printed so far comes first
    fprintf(stderr, "line %d: ", line);
    va_list values;
    va_start(values, format);
    vfprintf(stderr, format, values);
    va_end(values);
    fputc('\n', stderr);
    exit(1);
}
```

`_Noreturn` tells the compiler that this function never comes back, so it won't complain that the code after it has no answer to give. The `...` works like `printf`: a pattern, then the values to put in it.

Stopping the whole program sounds rough. But it's a small command that runs one file, and when it stops, the system takes back all its memory.

## Step 3: what a token is
<!-- bite: 8a5211eb-0e1f-4946-8abd-c2ffb0b70ef7 -->

Save this as `lexer.h`:

```c
#ifndef LEXER_H
#define LEXER_H

#include <stdbool.h>

/// A piece of the source: where it starts and how long it is. It owns nothing.
typedef struct {
    const char *start;
    int length;
} Slice;

typedef enum { TOKEN_NUMBER, TOKEN_TEXT, TOKEN_NAME, TOKEN_WORD, TOKEN_END } TokenKind;

/// One word of the program, and the line it is on.
typedef struct {
    TokenKind kind;
    Slice text;
    int line;
} Token;

/// Remembers how far we have read.
typedef struct {
    const char *rest;
    int line;
} Lexer;

Token next_token(Lexer *lexer);
bool slice_is(Slice slice, const char *text);
bool same_slice(Slice a, Slice b);

#endif
```

A `Slice` is the highlighter mark: where it starts, and how long it is.

![The source let price = 1500 in boxes. The token price has start at the letter p and length 5, and the token 1500 has start at the digit 1 and length 4](../../images/suya-c-slice.svg)

> **A string slice is a reference to part of a string, made of the address where it starts and its length.**

A **reference** just means "it points there, it isn't the thing itself". A slice has no 0 at its end, so `strcmp` and `%s` can't be used on it. We compare with a length, and print with `%.*s`, which takes the length first.

## Step 4: looking ahead safely
<!-- bite: a782e7a6-1eeb-4545-ab62-32f03f0c8c90 -->

To know if `1.5` is one number, we must look at the character **after** the dot. What if the file ends there? In many languages you'd check the length first.

C text ends with a character whose value is 0, written `'\0'`. It isn't a digit, a letter or a sign, so every test fails on it and we stop. As long as the character we're on isn't that 0, reading one more is safe.

That's the whole trick: `end[0] == '.' && is_digit(end[1])`. If `end[0]` is a dot, it isn't the end, so `end[1]` exists.

## Step 5: the lexer
<!-- bite: 73fcce33-f459-423e-ac12-fdbbaa9453d3 -->

Save this as `lexer.c`:

```c
#include "lexer.h"

#include <stddef.h>
#include <string.h>

#include "error.h"

static const char *KEYWORDS[] = {"let", "print",  "if",   "else",  "while", "fn",
                                 "and", "return", "true", "false", "nil",   "or"};

// Longer symbols come first, so "<=" is tried before "<".
static const char *SYMBOLS[] = {"==", "!=", "<=", ">=", "+", "-", "*", "/", "%", "(",
                                ")",  "<",  ">",  "=",  "!", "{", "}", ",", ";"};

#define COUNT(array) (sizeof(array) / sizeof((array)[0]))

static bool is_digit(char c) { return c >= '0' && c <= '9'; }

/// Letters, _ and every byte of a character that isn't plain English.
static bool is_letter(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_' ||
           (unsigned char)c >= 0x80;
}

bool same_slice(Slice a, Slice b) {
    return a.length == b.length && memcmp(a.start, b.start, a.length) == 0;
}

bool slice_is(Slice slice, const char *text) {
    return same_slice(slice, (Slice){text, (int)strlen(text)});
}

/// Moves past spaces, new lines and comments.
static void skip_spaces(Lexer *lexer) {
    for (;; lexer->rest++) {
        char c = *lexer->rest;
        if (c == '#') {
            lexer->rest += strcspn(lexer->rest, "\n");
            c = *lexer->rest;
        }
        if (c == '\n') {
            lexer->line++;
        } else if (c != ' ' && c != '\t' && c != '\r') {
            return;
        }
    }
}

/// Makes a token that ends at end, and moves past it.
static Token take(Lexer *lexer, TokenKind kind, const char *end) {
    Token token = {kind, {lexer->rest, (int)(end - lexer->rest)}, lexer->line};
    lexer->rest = end;
    return token;
}

static Token number(Lexer *lexer) {
    const char *end = lexer->rest;
    while (is_digit(*end)) end++;
    if (end[0] == '.' && is_digit(end[1])) {
        end++;
        while (is_digit(*end)) end++;
    }
    if (is_letter(*end)) fail(lexer->line, "a number can't run into a name");
    return take(lexer, TOKEN_NUMBER, end);
}

static Token name(Lexer *lexer) {
    const char *end = lexer->rest;
    while (is_letter(*end) || is_digit(*end)) end++;
    Token token = take(lexer, TOKEN_NAME, end);
    for (size_t i = 0; i < COUNT(KEYWORDS); i++) {
        if (slice_is(token.text, KEYWORDS[i])) token.kind = TOKEN_WORD;
    }
    return token;
}

static Token text(Lexer *lexer) {
    lexer->rest++; // the opening quote
    const char *end = lexer->rest + strcspn(lexer->rest, "\"\n");
    if (*end != '"') fail(lexer->line, "this text has no closing quote");
    Token token = take(lexer, TOKEN_TEXT, end);
    lexer->rest++; // the closing quote
    return token;
}

/// Cuts the next token from the source.
Token next_token(Lexer *lexer) {
    skip_spaces(lexer);
    char c = *lexer->rest;
    if (c == '\0') return take(lexer, TOKEN_END, lexer->rest);
    if (is_digit(c)) return number(lexer);
    if (is_letter(c)) return name(lexer);
    if (c == '"') return text(lexer);
    for (size_t i = 0; i < COUNT(SYMBOLS); i++) {
        size_t length = strlen(SYMBOLS[i]);
        if (strncmp(lexer->rest, SYMBOLS[i], length) == 0) {
            return take(lexer, TOKEN_WORD, lexer->rest + length);
        }
    }
    fail(lexer->line, "I don't know the character '%c'", c);
}
```

There is no `malloc` in this file. Nothing is copied, so there's nothing to free.

**Predict:** the list of symbols has `<=` before `<`. What would `a<=b` become if they were swapped?

<details><summary>Check</summary>

Four words: `a`, `<`, `=`, `b`. The first symbol that fits wins, so the longer one must be tried first.

</details>

## Step 5: why char is a trap
<!-- bite: 3cc3b912-a52f-404a-ae60-3556fe2807ec -->

A `char` in C holds one **byte**, a number with 256 possible values. On most laptops it goes from −128 to 127, not from 0 to 255. The letter `ẹ` takes three bytes, and each one is above 127, so C sees them as negative.

That's why `is_letter` turns the byte into an `unsigned char` before comparing. Without it, `ẹja` would be "unknown character". It's also why we wrote our own `is_digit`: the ones in `<ctype.h>` break the rules of C if you hand them a negative number.

We accept every byte from 128 up as part of a name. So `ẹja` works, and so would an emoji.

## Step 6: see the tokens
<!-- bite: 5d88f400-3ad6-4992-9e12-9da8c0cfac55 -->

Save this as `main.c`:

```c
#include <stdio.h>
#include <stdlib.h>

#include "lexer.h"

/// Reads a whole file. The caller must free the text.
static char *read_file(const char *path) {
    FILE *file = fopen(path, "rb");
    if (file == NULL) {
        perror(path);
        exit(1);
    }
    char *text = NULL;
    size_t length = 0, got;
    do {
        text = realloc(text, length + 4096 + 1);
        if (text == NULL) {
            fprintf(stderr, "no memory left\n");
            exit(1);
        }
        got = fread(text + length, 1, 4096, file);
        length += got;
    } while (got > 0);
    fclose(file);
    text[length] = '\0'; // the lexer stops here
    return text;
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: suya program.suya\n");
        return 2;
    }
    char *source = read_file(argv[1]);
    static const char *KIND[] = {"number", "text", "name", "word", "end"};
    Lexer lexer = {source, 1};
    Token token;
    do {
        token = next_token(&lexer);
        printf("line %d  %-6s  %.*s\n", token.line, KIND[token.kind], token.text.length,
               token.text.start);
    } while (token.kind != TOKEN_END);
    free(source);
}
```

And a first Suya program, `price.suya`:

```text
# the price of two plates
let price = 1500;
print price * 2;
```

`read_file` makes the text longer 4,096 bytes at a time, so it works for any size, then puts the 0 at the end. Without that 0, the lexer would walk off into memory that isn't ours.

## Step 6: what it prints
<!-- bite: c1e99ca8-4f4c-49d8-bbe6-21071000cad6 -->

```bash
make
./suya price.suya
```

```text
line 2  word    let
line 2  name    price
line 2  word    =
line 2  number  1500
line 2  word    ;
line 3  word    print
line 3  name    price
line 3  word    *
line 3  number  2
line 3  word    ;
line 4  end
```

The comment on line 1 is gone, and line numbers still count it.

## Step 7: test it
<!-- bite: 11c54813-4976-4ec3-a3bc-bbc60e484576 -->

C has no test tool built in, so we use the shell. Each check writes a small program to a file, runs it, and compares. Save this as `test.sh`, then run `make test`:

```sh
#!/bin/sh
# Cuts small Suya programs into tokens and compares the words.
suya=$1
file=$(mktemp)
trap 'rm -f "$file"' EXIT
passed=0
failed=0

check() { # check PROGRAM WANTED
    printf '%s' "$1" > "$file"
    # Keep only the words, on one line, to make the tests easy to read.
    got=$("$suya" "$file" 2>&1 | sed 's/^line [0-9]*  [a-z]* *//' | tr '\n' ' ' | sed 's/ *$//')
    if [ "$got" = "$2" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s\n  got:    %s\n' "$1" "$2" "$got"
    fi
}

check 'let x = 5;' 'let x = 5 ;'
check 'letter' 'letter'
check 'a<=b' 'a <= b'
check '1.5 # a comment' '1.5'
check '"jollof rice"' 'jollof rice'
check 'ẹja' 'ẹja'
check 'let b = @;' "let b = line 1: I don't know the character '@'"
check 'print "rice;' 'print line 1: this text has no closing quote'
check '12abc' "line 1: a number can't run into a name"

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
```

```text
9 passed, 0 failed
```

**Lab:** these files are in [`labs/c/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-c/01-words-that-point/labs/c) beside this lesson.

## Your project so far
<!-- bite: d891058a-bf67-4027-a31f-fc0f365924cf -->

```text
suya/
├── Makefile      ← how to build and test
├── error.c       ← says what went wrong, and stops
├── error.h
├── lexer.c       ← cuts text into tokens
├── lexer.h       ← what a token is
├── main.c        ← prints the tokens of a file
├── price.suya    ← your first Suya program
└── test.sh       ← checks the lexer
```

## Common pitfalls and traps
<!-- bite: 40abb1f7-b1e5-4b8e-a48f-2597de79cc6a -->

1. **Freeing the source too early.** Every token points into it.
2. **Printing a slice with `%s`.** It has no 0 at its end, so you'd print the rest of the file.
3. **Letting `12abc` through.** The next lesson reads numbers with `strtod`, which also understands `1e5` and `0x10`. Our lexer would have cut `1` and `strtod` would have read `100000`. Refusing a number that runs into a letter closes that hole.
4. **Trying `<` before `<=`.** Longer symbols first.

## Check your understanding
<!-- bite: 75b88a5e-61b8-4a83-b184-05b06c947dfb -->

Try each one before you open the answer.

1. <!-- q: mcq id="d8ea95da" -->
   A token keeps a pointer into the source. What must be true for as long as we use the token?

   - [x] The source text must stay in memory, unchanged
   - [ ] The token must be freed after use
   - [ ] The word must have a 0 after it

   <details><summary>Answer</summary>

   The token owns nothing. It only points, so the text it points at must still be there.

   </details>

2. <!-- q: exact id="76898c94" answer="5" -->
   In `let price = 1500;`, how long is the slice for the name?

   <details><summary>Answer</summary>

   `price` has **5** letters. The space after it isn't part of it.

   </details>

3. <!-- q: open id="03a0f4e7" -->
   Why is it safe to read `end[1]` when `end[0]` is a dot?

   <details><summary>Answer</summary>

   Model answer: C text ends with a 0. If `end[0]` is a dot, it isn't the 0, so the text goes on for at least one more character. That character may be the 0 itself, which is fine to read.

   </details>

## Practice — independent task
<!-- bite: 84ce38f4-fdba-4746-81d4-3f911fa57c08 -->

Let `//` start a comment, as `#` does.

1. Add a test first: `6 / 2 // half` should give the words `6 / 2`.
2. Change `skip_spaces` until it passes.
3. Say why `/` still works on its own.

**Done when** the new test and the nine old ones pass.

## Before moving on
<!-- bite: 51f07f0a-243f-4dbe-84f9-3e17f06b792e -->

You're ready when you can say what a slice holds, and why this lexer has nothing to free.

**Next:** [[practicals/dynamically-typed-programming-language-in-c/02-one-struct-many-shapes/index|One Struct, Many Shapes]]. The words are in a row. A tree will show which ones belong together, and its pieces come in many shapes.

## Related
<!-- bite: c3224d07-176d-43e0-9a9a-7ae8d5e2fdc1 -->

- [[practicals/dynamically-typed-programming-language-in-go/01-cutting-code-into-words/index|Cutting Code into Words]]: the same lexer in Go.
- [[practicals/dynamically-typed-programming-language-in-rust/01-words-that-carry-their-values/index|Words That Carry Their Values]]: the same lexer in Rust, where the compiler checks that the source is still there.
- [[compilers/02-lexical-analysis|Lexical Analysis]]: the theory.

## About this lesson
<!-- bite: e8021b94-c620-4880-843f-4b4ee3e7b17c -->

**Level:** Intermediate. Part 1 of 6 on writing a language in C. **Checked:** all the code ran with GCC 16.2 on Linux, and the output is what it printed.
