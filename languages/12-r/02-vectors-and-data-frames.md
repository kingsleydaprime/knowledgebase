---
id: 604c814b-cf60-4e98-8f48-f9d0f0f116ab
---

# Vectors and Data Frames

**A vector is R's basic value, an ordered list of values of one type counted from 1, and a data frame is a table built from equal-length vectors, one per column.**

## Before you start
<!-- bite: a984fad4-8891-4055-9056-2587a6b33786 -->

You should have R and RStudio running and the `r-course` project from [[languages/12-r/01-installing-and-setting-up-r|01 — Installing and Setting Up R]], where `hello.R` ran and you saw that assignment prints nothing while a bare line prints.

After this lesson you will be able to:

1. Use the console: assign with `<-`, print with a bare name, and predict what a short typed line should show.
2. Build vectors of numbers, text and TRUE/FALSE values, index them from $1$, and apply the recycling rule when lengths differ.
3. Build a small data frame, take out one column, one row, and the rows passing a test, and save the lines as `first_script.R`.

## What vectors and data frames are
<!-- bite: 79d9373f-0ecb-4b4f-b848-a0a3f14d1056 -->

How does a statistician actually get a column of numbers, and start asking questions of it? In R the data usually arrives as **one column per variable** — names in one column, scores in another. And you ask your questions of the whole column at once: add $10$ to every score, keep only the passing rows, average the column. The **console** is where you ask, one line at a time. A **script** is where the same lines live, so the asking can be repeated, checked and changed.

## Think of it like this
<!-- bite: 58e1b26e-6ff2-406d-8ca1-0b55190baee0 -->

Think of a class register where each column is a separate list taped to the wall: names on one list, scores on another, pass marks on a third. "Add $5$ to every score" means walking down one whole list, not rewriting the register. "Who passed?" means checking down the pass list and pulling out the matching names.

**Where the analogy stops working.** A wall list keeps its own type — marks are numbers, names are words. R does the same, but with a twist: ask it to mix numbers and words into one vector and it quietly turns everything into words. That coercion gets its own warning below.

## Where we stopped
<!-- bite: f3fcbdb1-34af-44b7-aac5-c97af72f111c -->

[[languages/12-r/01-installing-and-setting-up-r|Lesson 01]] left the `r-course` project with `hello.R`. This lesson types `scores` and the data frame `class_frame` in the console, then keeps the same lines in a second script, `first_script.R`, in the same project. Later lessons pick those names up: sampling adds draws to `scores`, and modelling fits a line to a frame built the same way.

## Terms used in this lesson
<!-- bite: f885047d-6ac8-4dd3-bfbc-957d00b2e2c8 -->

1. **Console**: The part of R that reads one typed line, runs it, and shows the result before you type the next. The prompt `>` is it asking for a line.
2. **Vector**: An ordered list of values of one type: `c(12, 18, 15, 9)` is a numeric vector of length $4$. A single number is a vector of length $1$.
3. **Element**: One value inside a vector. Element $2$ of the vector above is $18$ — counting starts at $1$, so there is no element $0$. Counting the places this way is called **indexing**.

## Terms used in this lesson: data frames and types
<!-- bite: 5f34a9dd-d4eb-4b5c-9f1b-afe5016a6d47 -->

4. **Data frame**: A table built from equal-length vectors used as columns: a name column, a score column, a pass column, all of length $3$ for a class of three. One row is one case.
5. **Type**: What kind of values a vector holds: numeric (`12`, `2.5`), character (`"Ada"`), or logical (`TRUE`, `FALSE`). One vector holds one type; mixing types coerces the lot to character.
6. **Recycling**: When two vectors of different lengths meet in an operation, the shorter one repeats from its start until it covers the longer: `c(1, 2, 3, 4) + c(10, 20)` pairs $1$ with $10$, $2$ with $20$, $3$ with $10$ again, $4$ with $20$ again.

## Step 1: the console — assignment is silent, a bare name speaks
<!-- bite: 89dadaa0-b586-4ead-ac07-05334cc61810 -->

Three console rules cover most of what the next lessons lean on, all fragments here (written-not-run, so "should" throughout):

- `scores <- c(12, 18, 15, 9)` assigns. Assignment shows nothing — no echo, no `[1]` — the value just lands under the name.
- Typing the name alone, `scores`, should print the vector back, usually with a leading `[1]` marking the first element's position.
- A line that is only a value, such as `12 + 18`, should print its value the same way. A `#` starts a comment — words for you, not for R — to the end of the line.

**Done when** you can say, for `scores <- c(12)` and for `scores`, which lines should print something and which should stay silent.

## Step 2: vectors — one type, counted from 1
<!-- bite: aeb57096-5e31-45d5-88dd-3ffb49965387 -->

`c(...)` joins values into one vector. The contents decide the type: numbers make a numeric vector, quoted words a character vector, and `TRUE`/`FALSE` a logical one. An `L` after a number, as in `1L`, marks an **integer** — a whole number stored exactly. You only need to recognise it for now.

Indexing counts from $1$: `scores[3]` is the third element. The colon `:` builds a range — `1:5` is $1, 2, 3, 4, 5$ — and `seq(1, 9, by = 2)` steps by $2$: $1, 3, 5, 7, 9$. A subscript can also pick several places at once, or leave places out with a minus: `scores[-1]` should be everything but the first element.

**Done when** you can predict `scores[3]` ($15$ in the model), the length of `seq(1, 9, by = 2)` ($5$), and say why `scores[0]` names nothing.

## Seeing vectors and a data frame on the page
<!-- bite: 95a9de19-6c98-40aa-9e63-2d0c614b2ca7 -->

The vector, the recycling pairing and the data frame with concrete values (every number modelled in the script, drawn here — not captured R output):

![Vectors and a data frame modelled from computed values, not R output: the vector 12 18 15 9 indexed from 1 so index 3 is 15, the pairing 1 plus 10, 2 plus 20, 3 plus 10, 4 plus 20 giving 11 22 13 24, and a three-row frame with name score passed columns where row 2 column 2 is 18](images/r-vectors.svg)

## Step 3: recycling — the short vector repeats, and warns when it must
<!-- bite: befec287-aae1-4c2a-b14a-30512f7ccf61 -->

Operations act element by element, pairing positions. When lengths differ, the shorter vector repeats from its start until it covers the longer — that repeating is recycling:

| Call | Should give | Note |
|---|---|---|
| `c(1, 2, 3, 4) + c(10, 20)` | $11, 22, 13, 24$ | $4$ is an exact multiple of $2$: silent |
| `c(1, 2, 3) + c(10, 20)` | $11, 22, 13$ | $3$ is not a multiple of $2$: should warn |
| `scores + 100` | each score $+100$ | $100$ is length $1$: recycled everywhere |

The middle row is the case that bites: the arithmetic still completes, but a warning should appear, because the pairing cut the short vector mid-repeat. Treat that warning as the lesson, not as noise — it caught a length you did not mean.

**Done when** you can write the pairings for `c(1, 2, 3, 4) + c(10, 20)` and say which of the table's rows should come with a warning.

## Step 4: data frames — columns by name, rows by position
<!-- bite: 72e07def-8d91-49a9-9117-d766ca8bc5da -->

A data frame is built from named, equal-length vectors. This fragment, written-not-run, should build the frame in the picture:

```r
class_frame <- data.frame(
  name = c("Ada", "Bola", "Chidi"),
  score = c(12, 18, 15),
  passed = c(TRUE, FALSE, TRUE)
)
```

Three ways of taking parts out, each modelled in Worked example 3:

- `class_frame$score` — the whole column by name.
- `class_frame[2, ]` — row $2$ (Bola's row), the blank filing in "all columns".
- `class_frame[class_frame$score >= 15, ]` — the rows whose score passes the test, in their stored order.

**Done when** you can predict `class_frame[2, 2]` ($18$, the green cell in the picture) and say how many rows the `>= 15` subset should keep ($2$).

## Worked example 1: recycling, paired step by step
<!-- bite: d4a0463b-ea83-4291-a6b8-03397db992b0 -->

`c(1, 2, 3, 4) + c(10, 20)`, modelled one pairing at a time:

1. Position $1$: $1 + 10 = 11$.
2. Position $2$: $2 + 20 = 22$.
3. Position $3$: the short vector has run out, so it repeats — $3 + 10 = 13$.
4. Position $4$: $4 + 20 = 24$.

**Answer:** $11, 22, 13, 24$ — and no warning, because $4$ is an exact multiple of $2$.

## Worked example 2: a non-multiple length, and the warning it owes you
<!-- bite: c17fffb1-d0d7-4979-8d05-b208c25a4797 -->

`c(1, 2, 3) + c(10, 20)`, same pairing habit:

1. Position $1$: $1 + 10 = 11$.
2. Position $2$: $2 + 20 = 22$.
3. Position $3$: repeat again — $3 + 10 = 13$. The short vector stopped mid-repeat: $3$ is not a multiple of $2$.

**Answer:** the values are $11, 22, 13$ and a warning should accompany them. The modelled trace flags the warning shape; the warning's exact wording is a fragment, never recorded output.

## Worked example 3: taking a frame apart three ways
<!-- bite: b7cd563c-30bd-45f7-8b9f-122f242c3450 -->

On `class_frame` (Ada $12$ TRUE; Bola $18$ FALSE; Chidi $15$ TRUE), modelled:

1. `class_frame$score` should give the column $12, 18, 15$.
2. `class_frame[2, ]` should give Bola's row: name `"Bola"`, score $18$, passed `FALSE` — so `class_frame[2, 2]` is $18$.
3. `class_frame[class_frame$score >= 15, ]`: Ada's $12$ fails, Bola's $18$ and Chidi's $15$ pass — **$2$ rows**, in stored order.

**Answer:** column by name, row by position, subset by test — three routes, each answering a different question.

## Worked example 4: the first script, traced
<!-- bite: 256e79d5-31ff-49d0-a642-d5f91df0a911 -->

`first_script.R` in full, labelled written-not-run. On your machine it should reproduce the modelled trace in Worked examples 1–3:

```r
# R version: (paste the string from R.version.string here)
# class_frame: three students, built by hand for learning
scores <- c(12, 18, 15, 9)
scores + c(10, 20)          # bare: should print 22 38 25 29
scores[3]                   # bare: should print 15
class_frame <- data.frame(
  name = c("Ada", "Bola", "Chidi"),
  score = c(12, 18, 15),
  passed = c(TRUE, FALSE, TRUE)
)
class_frame$score >= 15    # bare: should print FALSE TRUE TRUE
```

The third line's pairings: $12 + 10 = 22$, $18 + 20 = 38$, $15 + 10 = 25$, $9 + 20 = 29$ — recycling again, silently, since $4$ is a multiple of $2$. The last line is a same-size test producing a logical vector, the shape later lessons subset with.

**Answer:** assignment lines stay silent, the three bare lines print $22\ 38\ 25\ 29$, then $15$, then `FALSE TRUE TRUE` — the console trace, kept.

## The R in this lesson
<!-- bite: 3bf5cec3-53d4-4414-b742-317e43e50927 -->

1. **Console**: `>` prompt; `<-` assigns silently; a bare name or expression prints (often with a `[1]` prefix); `#` comments to end of line.
2. **Vectors**: `c(...)` joins one type; `1L` marks an integer; indices count from $1$; `:` and `seq(start, stop, by = ...)` build ranges; `v[-1]` excludes.
3. **Recycling**: the shorter vector repeats to the longer length; exact multiples are silent, other lengths should warn.
4. **Data frames**: `data.frame(name = ..., score = ...)` from equal-length columns; `df$col` takes a column, `df[2, ]` a row, `df[df$score >= 15, ]` the rows passing a test.
5. **Scripts**: lines saved in an `.R` file, run whole; version and data notes as opening `#` comments.

## Common pitfalls and traps
<!-- bite: 8fdb2df9-3b3f-4009-89c8-e145d29c9123 -->

1. **Counting from zero.** `scores[0]` names nothing; $1$ is the first element. Ported instincts from $0$-based languages misfire here on purpose.
2. **Ignoring the recycling warning.** The values in Worked example 2 are still computed — the warning is the only sign the pairing cut a repeat short. Silencing it hides a length you likely got wrong.
3. **Mixing types in one vector.** `c(1, "two")` should come back as character values — the number quietly becomes text, and later arithmetic on it fails. One vector, one type.
4. **Losing the console work.** Typed lines vanish with the session. Anything you would want to defend, save as a script with its version noted.
5. **Expecting assignment to print.** `scores <- c(12)` shows nothing by design. A bare `scores` is the print.

## Check your understanding
<!-- bite: f4ac8880-f863-46ae-bfca-38e5fe6cf77e -->

Try each one before you open the answer.

1. <!-- q: mcq id="40e90b05" -->
   What should `c(1, 2, 3, 4) + c(10, 20)` give, and is there a warning?

   - [x] $11, 22, 13, 24$, no warning — $4$ is an exact multiple of $2$
   - [ ] $11, 22, 13, 24$, with a warning
   - [ ] An error — different lengths cannot be added

   <details><summary>Answer</summary>

   $11, 22, 13, 24$ silently. The short vector repeats $1, 2 \to$ positions $3, 4$ get $10, 20$ again, and an exact multiple raises no warning.

   </details>

2. <!-- q: exact id="69f1fe9b" answer="15" -->
   `scores <- c(12, 18, 15, 9)`. What should `scores[3]` give?

   <details><summary>Answer</summary>

   $15$ — indices count from $1$, so position $3$ is the third value.

   </details>

3. <!-- q: gap id="e2763026" answers="one|1" -->
   In R, the first element of a vector is at position ___.

   <details><summary>Answer</summary>

   One. There is no position $0$; `scores[0]` names nothing.

   </details>

4. <!-- q: mcq id="22cd9dfb" -->
   A frame has columns `name` and `score`, with Bola in row $2$ and score $18$. What should `df[2, 2]` give?

   - [x] $18$ — row $2$, column $2$
   - [ ] `"Bola"` — the second entry typed into the frame
   - [ ] An error — a frame needs a column name there

   <details><summary>Answer</summary>

   $18$. Two numbers after the brackets mean row then column, counted from $1$ in both.

   </details>

5. <!-- q: open id="0d5e402c" -->
   Why does `scores <- c(12, 18)` print nothing in the console, while typing `scores` on its own prints the vector?

   <details><summary>Answer</summary>

   Model answer: assignment is invisible by design — the value is stored under its name and the console stays quiet. A bare name is an expression whose value is returned and printed, so typing it asks "show me".

   </details>

6. <!-- q: exact id="eae7a815" answer="5" -->
   How many entries should `seq(1, 9, by = 2)` have?

   <details><summary>Answer</summary>

   $5$ entries: $1, 3, 5, 7, 9$ — start $1$, step $2$, last not past $9$.

   </details>

## Check your understanding: worked problems
<!-- bite: 08118cdc-9bd8-4030-bfd9-d532d1a74056 -->

1. <!-- q: exact id="7a85b4bb" answer="6, 8, 8" accept="6 8 8" -->
   What should `c(5, 6, 7) + c(1, 2)` give, comma-separated? (The short vector repeats; also note whether a warning should appear.)

   <details><summary>Answer</summary>

   $6, 8, 8$ — pairings $5 + 1$, $6 + 2$, $7 + 1$ (repeat). Length $3$ is not a multiple of $2$, so a warning should come with it.

   </details>

2. <!-- q: exact id="7fc7762e" answer="FALSE" -->
   `y <- c(TRUE, FALSE, TRUE)`. What should `y[2]` give?

   <details><summary>Answer</summary>

   `FALSE` — the second element, counted from $1$.

   </details>

3. <!-- q: exact id="93ec0bbd" answer="9" -->
   How many entries should the range `10:2` have, counting down by $1$?

   <details><summary>Answer</summary>

   $9$ entries: $10, 9, 8, 7, 6, 5, 4, 3, 2$.

   </details>

4. <!-- q: exact id="aba07901" answer="3" -->
   `names <- c("Ada", "Bola", "Chidi")`. What should `length(names)` give?

   <details><summary>Answer</summary>

   $3$ — one element per name; `length` counts elements whatever their type.

   </details>

## Practice — independent task
<!-- bite: 82caf9a9-9cf2-4b5e-bfa4-b1111b46f24f -->

1. In `r-course`, paste your `R.version.string` as the first comment of `first_script.R`. Type Worked example 4's script exactly as printed, predicting each printed line before you run it.
2. Then change one thing at a time and re-predict: set `scores <- c(12, 18, 15)` (the recycling line now owes a warning, and its values change), and subset the frame to rows with `score >= 18` (one row survives). No machine? Do the same predictions on paper against the model values.

**Done when** your predictions match — $22\ 38\ 25\ 29$, $15$, `FALSE TRUE TRUE` — and the changed script's new values (warnings included) land where you predicted.

## Tradeoffs, limits and extensions
<!-- bite: ec5657ea-7399-4eb3-9e77-d6352554e877 -->

The console is the fast way to ask one question — and the worst place to keep an answer. Typed lines die with the session. Saving them in a script is not bureaucracy; it is what lets anyone (including future you) repeat the asking and get the same answers.

Recycling buys short notation, like `scores + 100`, at the price of one habit: listen for the warning. Exact multiples stay silent, so that warning is the only guard on the lengths you actually meant.

RStudio earns its place once scripts get long, because the editor and the console share a screen. It never replaces R itself — every line in this lesson also runs in a bare R console.

## Before moving on
<!-- bite: 28c76d69-1c62-4e19-b40d-d2437190d04e -->

The console assigns silently and prints bare names, vectors count from $1$ and recycle the short ones, frames hold one column per variable, and the whole asking sits saved in `first_script.R`.

**Next:** [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]] — because a column of scores you typed by hand is only useful once R can draw its own columns from a stated distribution: Bernoulli, geometric, Poisson, Gaussian and gamma draws.

## Related
<!-- bite: c06336b5-f2b3-46b4-bb7a-615dd354439b -->

- [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]] — drawing columns from distributions with the vectors built here
- [[programming-fundamentals/05-variables-and-types|variables and types]] — names and values, language-agnostic
- [[languages/index|Languages]] — the other language subjects, R among them

## About this lesson
<!-- bite: ce37afdd-87b7-4afd-9a80-5bed86998b89 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so `first_script.R` and every console result above are what they should print, modelled in pure Python with R's rules explicit in `scripts/diagrams/r_course.py` — `scores[3]` $15$, recycling $11, 22, 13, 24$ silent and $11, 22, 13$ flagged as the warning shape, `class_frame[2, 2]` $18$, the `>= 15` subset $2$ rows — asserted there before drawing, not observed R behaviour. Warning and version wordings are fragments, not recorded messages. A LIVE-style queue entry for this subject puts the first real R run of this script first among [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/08-modelling-real-data-1|lesson 08]]'s risks: install R, record `Rscript --version`, run everything.
- **Level:** Beginner. Part of [[languages/12-r/index|R]]: the console, vectors, recycling, data frames and a script that keeps them.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
