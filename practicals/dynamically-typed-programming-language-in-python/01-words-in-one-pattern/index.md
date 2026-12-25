---
id: 2875964c-dd18-43e0-b4ae-36a57e9ddc03
---

# Words in One Pattern

**In Python, one pattern can describe every kind of word in a language.**

## Before you start
<!-- bite: 759b4e57-67df-4e41-9116-ce459bd5469c -->

You need Python as far as [[languages/06-python/05-classes-and-the-object-model|Classes and the Object Model]], a first look at [[languages/06-python/06-iterators-generators-and-comprehensions|Generators]], and [[languages/06-python/16-regular-expressions|Regular Expressions]]. You need Python 3.12 or newer, and nothing else to install. You don't need the other versions of this project.

After this lesson you will be able to:

- write a lexer as one regular expression;
- hand out tokens one at a time with a generator;
- avoid three surprises in how Python reads and prints.

## What a lexer in Python is
<!-- bite: d0faf53c-f8af-482f-b97b-906d21944c37 -->

A programming language is a program that reads text and does what the text says. We're building one called **Suya**, in Python. The first part takes a line like `let price = 1500;` and cuts it into words.

> **A lexer is a program that converts a sequence of characters into a sequence of tokens.**

A **character** is one letter, digit or sign. A **token** is one word of the program, and `;` counts as a word too.

Why Python? Because it does so much for you. No memory to look after, no types to line up, and less to type. The C version of this project is 1,243 lines, and the Go version is 757. This one is 661. So what's the catch? There is one, and it'll take us five lessons to meet all of it.

## Think of it like this
<!-- bite: 01b88ee4-45c2-4e80-994b-aaa18a61c14a -->

At a car park, each driver gets a ticket from the machine. The machine doesn't print a thousand tickets in the morning. It prints one when somebody presses the button, then it waits.

Our lexer will be that machine. The parser presses the button, and gets one token.

Where the picture stops working: a ticket machine starts again tomorrow. Ours reaches the end of the text, and it's finished for good.

## The three jobs
<!-- bite: d83f9bc0-0ae7-42cf-9d29-845437225fe2 -->

1. **Lexing**: cut the text into words.
2. **Parsing**: build a tree that shows which words belong together.
3. **Evaluating**: walk the tree and do what it says.

![Source code goes to the lexer, which makes tokens, then to the parser, which makes a tree, then to the evaluator, which gives the output](../../images/suya-pipeline.svg)

We start with the first.

## Step 1: a mistake is something you raise
<!-- bite: 1ddd4fa5-1940-47ce-80f1-84dfdd00d4ac -->

Make a folder called `suya`. Every file goes in it. When a Suya program has a mistake, we say so and stop. Save this as `mistake.py`:

```python
class Mistake(Exception):
    """A mistake in the user's program. Raise one, and suya.py prints it."""

    def __init__(self, line: int, message: str):
        super().__init__(f"line {line}: {message}")
```

`raise Mistake(2, "...")` leaves the function at once, and the one that called it, until somebody catches it.

Why our own class, and not Python's `ValueError`? Because later we want to catch the **user's** mistakes and print them nicely, and still see our own bugs in full.

## Step 2: one pattern for all words
<!-- bite: 9c5d47f3-bb41-41fa-8c4b-0b658625db37 -->

The other versions of this lexer walk along the text, one character at a time. Python has a tool made for this.

> **A regular expression is a pattern that describes a set of strings, and is used to find or check text.**

Each kind of word gets one line in the pattern, and a name. `(?P<number> ...)` means "if this part fits, call it `number`". The `|` between them means "or".

![The source let price = 1500; cut into pieces. let and price are names, the equals sign and the semicolon are symbols, and 1500 is a number](../../images/suya-python-groups.svg)

`let` comes out as a `name`, because it looks like one. We sort that out after the match, with a set of keywords.

## Step 3: the lexer
<!-- bite: b3d3e154-7a47-4927-ac0e-00f59e26ee3d -->

Save this as `lexer.py`:

```python
import math
import re
from collections.abc import Iterator
from dataclasses import dataclass
from decimal import Decimal

from mistake import Mistake

KEYWORDS = {"let", "print", "if", "else", "while", "fn",
            "and", "or", "return", "true", "false", "nil"}

# One pattern for every kind of word. The first line that fits wins.
WORD = re.compile(r"""
    (?P<space>   [ \t\r\n]+ | \#[^\n]* )
  | (?P<clash>   [0-9]+ (?:\.[0-9]+)? [A-Za-z_\x80-\U0010FFFF] )
  | (?P<number>  [0-9]+ (?:\.[0-9]+)? )
  | (?P<name>    [A-Za-z_\x80-\U0010FFFF] [A-Za-z_\x80-\U0010FFFF0-9]* )
  | (?P<text>    "[^"\n]*" )
  | (?P<symbol>  [=!<>]= | [-+*/%()<>=!{},;] )
""", re.VERBOSE)


@dataclass(frozen=True, slots=True)
class Token:
    """One word of the program, and the line it is on."""

    kind: str  # "number", "text", "name", "word" or "end"
    value: float | str
    line: int

    def __str__(self) -> str:
        return write_number(self.value) if self.kind == "number" else self.value


def write_number(number: float) -> str:
    """The shortest way to write a number, without an e in it."""
    if number.is_integer() or not math.isfinite(number):
        return f"{number:.0f}"
    return f"{Decimal(repr(number)):f}"


def read_words(source: str) -> Iterator[Token]:
    """Gives the tokens one at a time, as they are asked for."""
    line = 1
    at = 0
    while at < len(source):
        found = WORD.match(source, at)
        if found is None and source[at] == '"':
            raise Mistake(line, "this text has no closing quote")
        if found is None:
            raise Mistake(line, f"I don't know the character '{source[at]}'")

        chars = found.group()
        at = found.end()
        match found.lastgroup:
            case "space":
                line += chars.count("\n")
            case "clash":
                raise Mistake(line, "a number can't run into a name")
            case "number":
                value = float(chars)
                if math.isinf(value):
                    raise Mistake(line, "this number doesn't fit")
                yield Token("number", value, line)
            case "name" if chars not in KEYWORDS:
                yield Token("name", chars, line)
            case "text":
                yield Token("text", chars[1:-1], line)
            case _:
                yield Token("word", chars, line)
    yield Token("end", "end of file", line)
```

`re.VERBOSE` lets us spread the pattern over many lines. In that mode, spaces outside `[ ]` don't count, and `#` starts a comment. That's why our own `#` is written `\#`.

## Step 3: how it picks a word
<!-- bite: 02556adb-145a-425d-82ce-10c19dcc994d -->

`WORD.match(source, at)` tries the pattern at one place only, and `found.lastgroup` says which name fitted. The order matters, because the first line that fits wins:

1. `clash` comes before `number`. So `12abc` is caught as a mistake, and not read as `12` and then `abc`.
2. In `symbol`, the pairs come first. So `<=` is one word, not `<` and `=`.

**Predict:** what is `lastgroup` for the text `1.5;`, and where does the next match start?

<details><summary>Check</summary>

It's `number`, and the match is `1.5`. The next one starts at the `;`. `clash` was tried first, but there's no letter after `1.5`, so it didn't fit.

</details>

## Step 3: the word yield
<!-- bite: d3640dda-05e6-45a3-87c4-06565c763d27 -->

`read_words` has no `return`. It has `yield`, which makes it a generator.

> **A generator is a function that produces a sequence of values one at a time, pausing after each one until the next is requested.**

That's the ticket machine. It gives one token, stops in the middle of its own loop, and keeps `line` and `at` where they were. In the other versions we needed a class to remember those two. Here the paused function remembers them.

There's a second gain. A mistake on line 90 is only found when somebody asks for that word. So the words before it are used first, as the user expects.

## Step 4: a trap with digits
<!-- bite: 9148304b-4e93-4eb8-8af1-6cfca777c95e -->

Most people write `\d` for a digit. We wrote `[0-9]`. Is that only a matter of taste? Try this:

```python
import re
print(re.match(r"\d+", "٣٤").group(), float("٣٤"))
```

```text
٣٤ 34.0
```

Those are Arabic digits. `\d` accepts the digits of every script, and `float` reads them happily. That's kind of Python, but then Suya's rules would be whatever Python's rules are. We want to decide them ourselves.

## Step 4: a trap with numbers
<!-- bite: 2d0ea9bb-9979-4b11-8853-005457c006f2 -->

Python has its own way to write a number too:

| We want | `print` gives |
|---|---|
| `3000` | `3000.0` |
| `100000` | `100000.0` |
| `10000000000000000` | `1e+16` |
| `0.0000001` | `1e-07` |

Nobody wants to see that on a bill. So `write_number` works in two ways. A whole number is written with `:.0f`, which means "no digits after the point". Anything else goes through `Decimal`, which can write all its digits without an `e`.

## Step 5: see the tokens
<!-- bite: e5ced8f7-cf93-4995-ba52-b39e86acfd16 -->

Save this as `suya.py`:

```python
#!/usr/bin/env python3
import sys
from pathlib import Path

from lexer import read_words
from mistake import Mistake


def fail(message: object) -> int:
    """Prints what went wrong, after everything the program printed before it."""
    sys.stdout.flush()
    print(message, file=sys.stderr)
    return 1


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: suya.py program.suya", file=sys.stderr)
        return 2
    try:
        source = Path(sys.argv[1]).read_bytes().decode()
        for token in read_words(source):
            print(f"line {token.line}  {token.kind:<6}  {token}")
    except (Mistake, OSError, UnicodeDecodeError) as problem:
        return fail(problem)
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

And a first Suya program, `price.suya`:

```text
# the price of two plates
let price = 1500;
print price * 2;
```

```bash
chmod +x suya.py
./suya.py price.suya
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
line 4  end     end of file
```

`chmod +x` lets you run the file by its name. On Windows, use `python suya.py price.suya`.

The comment on line 1 is gone, and line numbers still count it.

## Step 6: test it
<!-- bite: 29c4783d-5a85-4d15-bef4-0dcee3f6bc3b -->

Each check writes a small program to a file, runs it, and compares. This is the same file as in the C++ version, with not one letter changed. Save it as `test.sh`:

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
    got=$("$suya" "$file" 2>&1 | sed 's/^line [0-9]*  [a-z]* *//' | tr '\n' ' ' | sed 's/ end of file $//; s/ *$//')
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

```bash
sh test.sh ./suya.py
```

```text
9 passed, 0 failed
```

**Lab:** these files are in [`labs/python/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-python/01-words-in-one-pattern/labs/python) beside this lesson.

## Step 7: the order of two streams
<!-- bite: fbc4969e-279e-4870-aa7e-c53ae83fba42 -->

There's one line in `suya.py` that looks useless: `sys.stdout.flush()`. We removed it in a copy, and ran the tests:

```text
FAILED: let b = @;
  wanted: let b = line 1: I don't know the character '@'
  got:    line 1: I don't know the character '@' let b =
FAILED: print "rice;
  wanted: print line 1: this text has no closing quote
  got:    line 1: this text has no closing quote print
7 passed, 2 failed
```

The mistake came out **before** the words. When the output goes to a file, Python keeps it in a waiting area, called a **buffer**, and writes it in one go. Mistakes go to another stream, `stderr`, which doesn't wait as long. `flush` means "write what you're holding, now".

In a terminal you'd never notice. That's what makes it nasty.

## Your project so far
<!-- bite: 093f2c4e-d105-450b-8934-7e4dd21c2616 -->

```text
suya/
├── lexer.py       ← cuts text into tokens
├── mistake.py     ← what we raise
├── price.suya
├── suya.py        ← the program you run
└── test.sh
```

## Common pitfalls and traps
<!-- bite: f949a7b6-a9cf-4455-b42f-694bd00dd5b1 -->

1. **Using `\d` or `\w` for your own language.** They follow Unicode, which has many more digits and letters than you think.
2. **Forgetting that a space means nothing in `re.VERBOSE`.** Put it inside `[ ]`.
3. **Putting a short word before a long one.** With `<` before `<=`, the long one never gets a chance.
4. **Using a generator twice.** After the last token it's finished. Call `read_words` again to start over.

## Check your understanding
<!-- bite: 1ba002bc-304e-4cac-a4e7-6d73842466a0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="aa90eb0d" -->
   In our pattern, somebody moves the `clash` line below the `number` line. What happens with `12abc`?

   - [ ] Nothing changes
   - [x] It becomes the number 12 and the name `abc`
   - [ ] Python says that the pattern is wrong

   <details><summary>Answer</summary>

   The first line that fits wins. `number` fits `12`, so `clash` is never tried.

   </details>

2. <!-- q: exact id="8cd9b54f" answer="3" -->
   A generator is written as `def f(): yield 1; print("hi"); yield 2; yield 3`. You call `next` on it three times. What does the third `next` give back?

   <details><summary>Answer</summary>

   **3**. Each `next` carries on from the last `yield`. The `hi` is printed during the second one.

   </details>

3. <!-- q: gap id="379441d9" answers="yield" -->
   A function becomes a generator when it has the word ___ in it.

   <details><summary>Answer</summary>

   `yield`. Calling the function then runs none of its code. The code starts at the first `next`.

   </details>

4. <!-- q: open id="2a7779e8" -->
   Your program prints its results, and then an error. On your screen the order is right. In the log file, the error comes first. What happened?

   <details><summary>Answer</summary>

   Model answer: when the output goes to a file, Python holds it in a buffer, and the error stream is written sooner. Flush the output before you print the error.

   </details>

## Practice — independent task
<!-- bite: fbd9b242-d400-40d3-951d-130c50e4fda6 -->

Let a text contain a quote, written `\"`, and a backslash, written `\\`.

1. Add a test first. The Suya text `"say \"hi\""` should give the word `say "hi"`.
2. Change the `text` line of the pattern. Between the quotes there may now be two things: an ordinary character, or a backslash with any character after it.
3. The token must hold the text **without** the backslashes. `re.sub` can remove them.

**Done when** the new test and the nine old ones pass, and `"a` still says that the closing quote is missing.

## Before moving on
<!-- bite: 532939e2-2a08-4fa0-a620-7c8d9623ae5f -->

You're ready when you can point to the line in the pattern that catches each word of `if n <= 1.5`.

**Next:** [[practicals/dynamically-typed-programming-language-in-python/02-a-tree-of-dataclasses/index|A Tree of Dataclasses]]. We press the button on the ticket machine, and build a tree from what comes out.

## Related
<!-- bite: 14285a63-b396-43ed-a3d4-41a7c79bed34 -->

- [[practicals/dynamically-typed-programming-language-in-cpp/01-a-view-of-the-text/index|A View of the Text]]: the same lexer in C++, one character at a time.
- [[practicals/dynamically-typed-programming-language-in-go/01-cutting-code-into-words/index|Cutting Code into Words]]: the same in Go, with more on what a language is.
- [[compilers/index|Compilers]]: the theory behind these three jobs.

## About this lesson
<!-- bite: ede7a94b-af79-4220-9cf5-4185fff538cb -->

**Level:** Intermediate. Part 1 of 5 on writing a language in Python. **Checked:** all the code ran with Python 3.12 and 3.14 on Linux, and the output is what it printed, including the version without `flush`. The practice task was solved and run.
