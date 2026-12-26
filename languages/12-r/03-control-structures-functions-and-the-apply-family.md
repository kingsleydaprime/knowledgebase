---
id: 759a6ffb-e10d-41d9-800a-b206494eb912
---

# Control Structures, Functions and the Apply Family

**Typing the same line again and again is not how R wants you to work: you let R choose, repeat, and do a named job for you.**

## Before you start
<!-- bite: 715ecee0-b52d-4dda-9f46-912dc8e7eb5f -->

You need the `r-course` project from [[languages/12-r/01-installing-and-setting-up-r|01 — Installing and Setting Up R]], with `first_script.R` from [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]] in it. That script holds `scores <- c(12, 18, 15, 9)` and the frame `class_frame` with Ada $12$, Bola $18$ and Chidi $15$. If those names mean nothing yet, read [[languages/12-r/02-vectors-and-data-frames|lesson 02]] first.

After this lesson you will be able to:

1. Use `if` and `else` to give one score its verdict.
2. Use `for` and `while` to repeat lines, and say when each one should stop.
3. Write your own function, call it, and say what it hands back.
4. Use `lapply`, `sapply` and `apply` to run one job over many pieces, and save it all in `control.R`.

Nothing here was run on the authoring machine: there is no R there (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R line below is a fragment — "should" means what it should do, with the numbers worked out in pure Python in `scripts/diagrams/r_course.py`. The full honesty note is at the end, under "About this lesson".

## What choosing, repeating and naming a job are
<!-- bite: ebdc5bd6-7d97-46fc-b06d-c0acabde72e6 -->

[[languages/12-r/02-vectors-and-data-frames|Lesson 02]] left you typing one line for every score. But what if the pass mark changes, or the list has two hundred scores? Typing the check two hundred times is slow, boring, and easy to get wrong in exactly one place. R has three habits that remove the typing: it can **choose** between two roads, it can **repeat** the same lines, and you can **name a job** once and call its name many times.

> **A control structure is a piece of code that decides which lines run, whether they run again, and in what order they run.**

Yh, I know, that sounds like big grammar. It is not that deep sha. Break it down: "which lines run" is the choosing — this line, or that line, never both. "Whether they run again" is the repeating — the same few lines, over and over, until something says stop. "In what order they run" is the naming — a job written once, called whenever you say its name. Everything in this lesson is one of those three moves.

## Think of it like this
<!-- bite: af452ffd-4873-4856-a224-5b42aab26785 -->

Think of a teacher with the class register. For each name she asks one yes/no question: "Did this pupil reach the pass mark?" Yes takes one road — she writes *Pass* and moves on. No takes the other road — she writes *Keep practising*. Going down the whole register, she asks the same question again and again; that is the repeating. And if checking one score is always the same little job, she can give the job a name — "check this score" — so she never has to explain it from the start each time.

**Where the analogy stops working.** A teacher can get tired, skip a name, or misread a $9$ as a $g$. R does not. It asks the same question the same way every single time, which is why the same job written once beats the same lines typed two hundred times.

## Where we stopped
<!-- bite: b7b59a6d-a220-4152-97f4-0fc593a96ee0 -->

[[languages/12-r/01-installing-and-setting-up-r|Lesson 01]] made the `r-course` project, and [[languages/12-r/02-vectors-and-data-frames|lesson 02]] filled `first_script.R` with the console lines that assign `scores` and build `class_frame`. This lesson keeps those same names and adds a third script, `control.R`, in the same project. The sampling lesson that follows draws its own columns; the choosing and repeating here are what you will use to work with whatever arrives.

## Terms used in this lesson
<!-- bite: cf2f7eba-ff15-4fff-9ed2-4d7ca5e69af7 -->

1. **Condition**: A question whose answer is `TRUE` or `FALSE` — yes or no, nothing in between. `score >= 15` is a condition: for a score of $18$ the answer is `TRUE`, and for $12$ it is `FALSE`.
2. **Branch**: One of the roads a condition opens. An `if` has two branches: the lines under it run when the answer is `TRUE`, and the lines under `else` run when the answer is `FALSE`.
3. **Loop**: This is also known as repetition. A loop is a small set of lines that run again and again, once per item or until a condition changes its answer.
4. **Function**: A named job. You write the lines once, give the job a name like `grade_score`, and afterwards you call the name instead of retyping the lines.

## Terms used in this lesson: handing values and tables
<!-- bite: e4260c35-108a-44b0-8a77-39c17896471c -->

5. **Argument**: A value you hand to a function when you call it. In `grade_score(18)`, the $18$ is the argument — the one score the job is being asked about this time.
6. **Return value**: This is also known as the result the function hands back. The word `return()` inside a function says "stop here, and hand this value back to whoever called me".
7. **Matrix**: A table made of numbers only, in rows and columns, with no words mixed in. In R a matrix is filled down the first column first, then the next: `matrix(c(12, 18, 15, 20), nrow = 2)` has rows $(12, 15)$ and $(18, 20)$.
8. **Apply family**: A small set of helper words — `lapply`, `sapply`, `apply` — that run one function over many pieces for you. `lapply` hands back a list, one piece per result. `sapply` tries to tidy that list into a plain vector. `apply` works on a matrix, one row or one column at a time.

## Step 1: if — choosing one of two roads
<!-- bite: 35dd0cce-cb2d-4e83-9eb6-55e1ee5c40ad -->

An `if` asks one condition and runs only the matching branch. The braces `{ }` group the lines that belong to each road:

```r
score <- 12
if (score >= 15) {
  print("Pass")
} else {
  print("Keep practising")
}
```

Written-not-run, this should print `Keep practising`, because $12$ is not up to $15$. Change `score` to $18$ and the same lines should print `Pass`. Notice what did not change: the lines kept their order, and only the road taken changed. That is the whole of choosing.

**Done when** you can predict both prints before running: $12$ should keep practising, $18$ should pass.

## Step 2: for — the same lines, once per item
<!-- bite: f10d1daf-92e7-4d64-9c1b-3be22c69c13a -->

A `for` loop takes a list and runs its lines once for each item, putting the item in a name each turn. Here the name is `score`, so on each turn `total <- total + score` adds the score of that turn:

```r
total <- 0
for (score in scores) {
  total <- total + score
}
```

The loop should end with `total` holding $54$: start at $0$, add $12$ to get $12$, add $18$ to get $30$, add $15$ to get $45$, add $9$ to get $54$. Four scores, four turns, the same adding line every turn.

**Done when** you can write the total after each turn — $12$, then $30$, then $45$, then $54$ — and say why it starts at $0$.

## Seeing a choice and a repeat on the page
<!-- bite: 29a8d451-ced6-4991-ad2b-f7e85200455e -->

The `if` fork and the `for` running total, drawn from the modelled numbers (not captured R output):

![Choosing and repeating modelled from computed values, not R output: an if test sends score 18 to Pass and score 12 to Keep practising because 15 is the pass mark; a for loop adds the scores 12, 18, 15 and 9 one at a time so the running total goes 0, 12, 30, 45, 54](images/r-control.svg)

## Step 3: while — repeat until the answer changes
<!-- bite: 34c0e3b4-9a6a-44cc-8abf-9643258d4e5e -->

`for` repeats once per item in a list you already have. `while` repeats while a condition stays `TRUE`, and stops the first turn the answer flips to `FALSE`:

```r
total <- 0
while (total < 50) {
  total <- total + 13
}
```

Each turn adds $13$: $13$, then $26$, then $39$, then $52$. At $52$ the condition `total < 50` is `FALSE`, so the loop stops — four turns in all. The danger is hiding in plain sight: the lines inside must be the ones that change the condition. If nothing inside ever moved `total`, the condition would stay `TRUE` for ever, and the loop would never stop. That endless kind of loop has a name you will meet often — an **infinite loop** — and the only way out is to stop it by hand.

**Done when** you can name the total that stops this loop ($52$) and point at the one line inside that makes it stop.

## Step 4: your own function — write the job once
<!-- bite: 228b49b1-395c-43ee-b5bb-593d47fed6b9 -->

Now give the choosing a name, so it can be called instead of retyped. The word `function` says "a job starts here"; the name in brackets is the argument the job expects; and `return()` hands the verdict back:

```r
grade_score <- function(score) {
  if (score >= 15) {
    return("Pass")
  } else {
    return("Keep practising")
  }
}
```

Calling the job should work exactly like Step 1, four times over: `grade_score(12)` should hand back `"Keep practising"`, and `grade_score(18)` should hand back `"Pass"`. A function that never says `return()` still hands something back — the last line it worked out — which is why saying `return()` out loud is clearer: the reader sees what the job promises to give.

**Done when** you can say, for `grade_score(15)` and `grade_score(9)`, which word each call should hand back.

## Step 5: the apply family — one job, many places
<!-- bite: ef58c077-55a0-47a7-858d-7edb843e379e -->

Hand the family a job and the pieces, and it calls the job once per piece:

```r
sapply(scores, grade_score)
```

Written-not-run, that should hand back `"Keep practising" "Pass" "Pass" "Keep practising"` — one verdict per score, in order. `lapply` calls the same way but keeps the answers in a **list**. You can even pass a job written on the spot, with no name — an **anonymous function**: `lapply(scores, function(score) score * 2)` should hand back a list holding $24, 36, 30, 18$, each score doubled. For a matrix, `apply` calls the job per row ($1$) or per column ($2$):

```r
marks <- matrix(c(12, 18, 15, 20), nrow = 2)
apply(marks, 1, sum)
```

Rows are $(12, 15)$ and $(18, 20)$ (filled down columns first), so the sums should be $27$ and $38$.

**Done when** you can predict the `sapply` vector, name what `lapply` hands back instead, and give both row sums.

## Worked example 1: if, both roads walked
<!-- bite: 353b9252-c855-4368-96bc-dc1667ad6c53 -->

The Step 1 fragment, walked one score at a time. The condition is `score >= 15` throughout:

1. Score $18$: is $18 \geq 15$? Yes — `TRUE`. The first branch runs: print `"Pass"`. The `else` lines do not run.
2. Score $12$: is $12 \geq 15$? No — `FALSE`. The `if` lines do not run. The `else` branch runs: print `"Keep practising"`.

**Answer:** $18$ passes, $12$ keeps practising — and in each walk exactly one branch ran, never both, never none.

## Worked example 2: for, the running total
<!-- bite: 95a6a5af-eebe-4391-8ef4-03821065fd4b -->

Step 2 again, but now also taking the average at the end. The total after each turn, one addition at a time:

1. Start: `total` is $0$.
2. Turn 1, score $12$: $0 + 12 = 12$.
3. Turn 2, score $18$: $12 + 18 = 30$.
4. Turn 3, score $15$: $30 + 15 = 45$.
5. Turn 4, score $9$: $45 + 9 = 54$.

The average is the total shared equally among the four scores, so we divide by the count:

$$\begin{aligned}
average &= total \div count &&\text{find the average} \\
average &= ? &&\text{put the values in} \\
average &= 54 \div 4 &&\text{divide} \\
average &= 13.5
\end{aligned}$$

**Answer:** the loop ends at $54$, and the average of the four scores is $13.5$.

## Worked example 3: a function called four times
<!-- bite: 3451a2df-2644-410a-88cb-26467fbdfc77 -->

`grade_score` from Step 4, called once per score in `scores`, the way `sapply` calls it:

1. `grade_score(12)`: $12 \geq 15$ is `FALSE`, so it returns `"Keep practising"`.
2. `grade_score(18)`: $18 \geq 15$ is `TRUE`, so it returns `"Pass"`.
3. `grade_score(15)`: $15 \geq 15$ is `TRUE` — the pass mark itself passes — so it returns `"Pass"`.
4. `grade_score(9)`: $9 \geq 15$ is `FALSE`, so it returns `"Keep practising"`.

**Answer:** `"Keep practising" "Pass" "Pass" "Keep practising"` — the four verdicts, in the order of the vector. Two of the four scores, $18$ and $15$, reach the pass mark.

## Worked example 4: the whole script, traced
<!-- bite: 79b01c40-2e9e-4c0f-a180-0bb14a4ac37f -->

`control.R` in full, labelled written-not-run:

```r
# R version: (paste the string from R.version.string here)
# control.R: choosing, repeating, and one named job over scores
scores <- c(12, 18, 15, 9)
total <- 0
for (score in scores) {
  total <- total + score
}
total                        # bare: should print 54
grade_score <- function(score) {
  if (score >= 15) {
    return("Pass")
  } else {
    return("Keep practising")
  }
}
sapply(scores, grade_score)  # should give: Keep practising Pass Pass Keep practising
```

Assignments stay silent, `total` should print $54$, and the last line should show Worked example 3's verdicts. If your run disagrees, the script is wrong, not your reading.

**Answer:** run it whole; the trace should match the worked examples.

## The R in this lesson
<!-- bite: 3af474b2-6427-45d9-a6a8-fc77d28c6e37 -->

1. **Choosing**: `if (condition) { ... } else { ... }` runs one branch only; braces group the lines that belong to a branch.
2. **Repeating over a list**: `for (item in vector) { ... }` runs its lines once per item, with the item in the loop name each turn.
3. **Repeating until**: `while (condition) { ... }` runs while the condition stays `TRUE`; a line inside must change the condition, or the loop never stops.
4. **Functions**: `name <- function(argument) { ...; return(value) }` names a job once; calling `name(x)` runs it with `x` as the argument and hands back the returned value. With no `return()`, the function hands back its last line's value.
5. **Apply family**: `sapply(vector, job)` calls the job per piece and tidies the answers into a vector; `lapply` keeps them as a list; `apply(matrix, 1, job)` calls the job per row ($2$ for columns). A job written on the spot, `function(x) ...`, is an anonymous function.

## Common pitfalls and traps
<!-- bite: 07c6e3d3-2fff-41d9-9175-39ef62e8b0a6 -->

1. **Forgetting the braces.** Without `{ }`, only the very next line belongs to the `if` or the loop. The lines after it run — or not — on their own, whatever you meant.
2. **Asking `if` about the whole vector.** A condition must give one yes/no answer for one score. Hand it a whole vector and R should refuse the question; loop, or use a function, instead.
3. **A `while` whose condition never changes.** If no line inside moves the thing the condition tests, the loop is infinite. Name the stopping line before you run the loop, every time.
4. **Expecting a silent function to hand back nothing.** With no `return()`, a function hands back whatever its last line worked out. That is sometimes handy and sometimes a surprise wearing a disguise — say `return()` and mean it.
5. **Pointing `apply` at a data frame.** `apply` works on a matrix — numbers only. `class_frame` holds names as words, so grade its scores with `sapply(class_frame$score, grade_score)` and leave `apply` for the numbers-only tables.

## Check your understanding
<!-- bite: 668c3324-22b0-4c0f-a374-bdd9dbd973f2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="36d6220d" -->
   `grade_score` passes a score from $15$ up. What should `grade_score(14)` hand back?

   - [ ] `"Pass"` — $14$ is close to $15$
   - [x] `"Keep practising"` — $14 \geq 15$ is `FALSE`
   - [ ] An error — $14$ is not in `scores`

   <details><summary>Answer</summary>

   `"Keep practising"`. The condition is `score >= 15`, and $14$ does not reach it — close counts for nothing here.

   </details>

2. <!-- q: exact id="d5282cda" answer="54" -->
   After the Step 2 loop over `scores <- c(12, 18, 15, 9)`, what should `total` hold?

   <details><summary>Answer</summary>

   $54$: $0 + 12 = 12$, then $+18 = 30$, then $+15 = 45$, then $+9 = 54$.

   </details>

3. <!-- q: gap id="2a67446c" answers="function" -->
   A named job you write once and call many times is a ___.

   <details><summary>Answer</summary>

   A function. You write its lines once under its name, then call the name with an argument each time.

   </details>

4. <!-- q: mcq id="c25ce889" -->
   A `while` loop's condition never changes value. What happens?

   - [ ] It stops after ten turns on its own
   - [x] It never stops — the condition stays `TRUE` for ever
   - [ ] It asks you each turn whether to continue

   <details><summary>Answer</summary>

   It never stops: an infinite loop. A line inside must change the thing the condition tests, or nothing will ever flip the answer to `FALSE`.

   </details>

5. <!-- q: open id="8ab53057" -->
   In plain words, what is the difference between what `lapply(scores, grade_score)` and `sapply(scores, grade_score)` hand back?

   <details><summary>Answer</summary>

   Model answer: both call `grade_score` once per score. `lapply` keeps the four answers as a list, one item per score. `sapply` tidies the same four answers into one plain vector when they are all the same kind of thing — here, one word each.

   </details>

6. <!-- q: exact id="bdfd9175" answer="2" -->
   How many of the scores $12, 18, 15, 9$ reach the pass mark of $15$?

   <details><summary>Answer</summary>

   $2$: Ada's $18$ and Chidi's $15$ pass; $12$ and $9$ keep practising.

   </details>

## Check your understanding: worked problems
<!-- bite: 01165a45-ba32-49ad-a4fc-f0cc68ed1c9d -->

1. <!-- q: exact id="db245179" answer="18" -->
   A `for` loop starts `total <- 0` and adds each of $5, 6, 7$ in turn. What should `total` hold at the end?

   <details><summary>Answer</summary>

   $18$: $0 + 5 = 5$, then $+6 = 11$, then $+7 = 18$.

   </details>

2. <!-- q: exact id="daa3bcfa" answer="36" -->
   `total <- 0`, then `while (total < 30) { total <- total + 9 }`. What is `total` when the loop stops?

   <details><summary>Answer</summary>

   $36$: the turns give $9$, $18$, $27$, then $36$ — and at $36$ the condition `total < 30` is `FALSE`, so it stops.

   </details>

3. <!-- q: exact id="1fe3bba8" answer="24" -->
   `lapply(scores, function(score) score * 2)` with `scores <- c(12, 18, 15, 9)`. What is the first item of the list it hands back?

   <details><summary>Answer</summary>

   $24$: the anonymous function doubles each score, and the first score is $12$, so the first item is $12 \times 2 = 24$. The full list is $24, 36, 30, 18$.

   </details>

4. <!-- q: exact id="da77b6a0" answer="38" -->
   `marks <- matrix(c(12, 18, 15, 20), nrow = 2)`, then `apply(marks, 1, sum)`. What is the second row sum it hands back?

   <details><summary>Answer</summary>

   $38$. The matrix fills down columns first, so its rows are $(12, 15)$ and $(18, 20)$; the second row sums to $18 + 20 = 38$ (and the first to $27$).

   </details>

## Practice — independent task
<!-- bite: 897a1d79-1acc-48b0-8fc2-a540ff3bb968 -->

1. In `r-course`, paste your `R.version.string` as the first comment of `control.R`, then type Worked example 4's script exactly as printed, predicting each printed line before you run it.
2. Then change one thing at a time and re-predict: set the pass mark from $15$ to $12$ inside `grade_score` (one more verdict flips), and change the `while` step from $13$ to $20$ (the stopping total changes). No machine? Do the same predictions on paper against the worked examples.

**Done when** your predictions match — the bare `total` prints $54$, the verdicts read *Keep practising, Pass, Pass, Keep practising* — and both changed versions land where you predicted, stopping totals included.

## Tradeoffs, limits and extensions
<!-- bite: 5622dcd1-1909-437d-89a7-e86c6ceffa26 -->

Loops and the apply family do the same work at different costs to the reader. A `for` loop shows every turn, which is why it teaches best and why a running total needs it: each score must wait for the one before. `sapply` hides the turns, which is shorter to write once the job has a name, and harder to debug when a verdict surprises you — open the function and walk it by hand, as in Worked example 3. And when the job is the same arithmetic on a whole vector, [[languages/12-r/02-vectors-and-data-frames|lesson 02]]'s `scores + 5` still beats both: no loop, no function, one line. Choosing (`if`) is the odd one out — nothing else in R does it, and a verdict per score will always need it somewhere.

## Before moving on
<!-- bite: a5842ba0-b307-4b3e-8e36-f722cfa9b30a -->

You can choose with `if`, repeat over a list with `for`, repeat until with `while`, name a job with `function`, and run that job over many pieces with `lapply`, `sapply` and `apply` — all saved in `control.R`.

**Next:** [[languages/12-r/04-sampling-from-distributions-1|lesson 04]] — because a hand-typed column of four scores is only useful once R can draw its own columns from a stated distribution: Bernoulli, geometric, Poisson, Gaussian and gamma draws.

## Related
<!-- bite: 14ae330c-a2ca-44f3-857e-8a7a190dee71 -->

- [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]] — drawing columns from distributions with the vectors built in [[languages/12-r/02-vectors-and-data-frames|lesson 02]]
- [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]] — the vectors and frame this lesson chooses and repeats over
- [[languages/index|Languages]] — the other language subjects, R among them

## About this lesson
<!-- bite: 52f4babf-00ce-478d-9a10-7303ce9fa1a8 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so `control.R` and every result above are what they should give, modelled in pure Python with R's rules explicit in `scripts/diagrams/r_course.py` — `grade_score` verdicts *Keep practising, Pass, Pass, Keep practising* on `scores`, the `for` total $0, 12, 30, 45, 54$ with average $13.5$, the `while` adding $13$ stopping at $52$ after four turns, `apply` row sums $27$ and $38$ — asserted there before drawing, not observed R behaviour. A LIVE-style queue entry for this subject puts the first real R run of `control.R` with [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/08-modelling-real-data-1|lesson 08]]'s scripts: install R, record `Rscript --version`, run everything.
- **Level:** Beginner. Part of [[languages/12-r/index|R]]: choosing, repeating, naming a job, and applying it to many pieces.
- **Sources:** planned on 2026-12-17 from the UNILAG Systems Engineering course contents (GET 305), to teach a topic nothing in the vault covered yet.
