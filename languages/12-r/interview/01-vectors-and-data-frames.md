---
id: 9078bdad-77f2-4166-b224-6541b39e6eca
kind: interview-bank
---
# R Interview Questions: Vectors and Data Frames

R interviews test whether you can predict what a whole-vector line should do before any machine runs it. There is no R on the authoring machine, so every R spelling below is a fragment, written-not-run: it should return the modelled values stated here. Each question links back to the lesson in [[languages/12-r/index|R]] that teaches it.

## Recycling

### Recycling that repeats silently
<!-- q: interview id="a7116166" level="beginner" hot="2" -->

What should `c(7, 8, 9, 10, 11, 12) + c(100, 200, 300)` give, and will there be a warning?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Operations pair positions one by one: $7 + 100$, $8 + 200$, $9 + 300$, then the short vector repeats.
- The result should be $107, 208, 309, 110, 211, 312$.
- No warning should appear, because the longer length $6$ is an exact multiple of the shorter length $3$.
- A modelled trace in the diagram script asserts exactly this silent case, so the values are computed, not quoted from an R run.

```r
c(7, 8, 9, 10, 11, 12) + c(100, 200, 300)
# fragment: should give 107 208 309 110 211 312, silently
```

**Follow-up:** What changes if the long vector has five entries instead of six?

**Detail worth adding:** Five is not a multiple of three, so the pairing still completes but a warning should accompany it — the short vector stopped in the middle of a repeat. That warning shape is modelled as a flag here, never as recorded warning text.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

### Recycling that owes a warning
<!-- q: interview id="0f12493f" level="beginner" hot="2" -->

What should `c(7, 8, 9, 10) + c(100, 200, 300)` give, and what else should come with it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Pair in order: $7 + 100 = 107$, $8 + 200 = 208$, $9 + 300 = 309$.
- At position $4$ the short vector repeats: $10 + 100 = 110$.
- The values should be $107, 208, 309, 110$.
- A warning should come with them, because $4$ is not an exact multiple of $3$ and the repeat was cut short.
- The arithmetic completes anyway — the warning is the only sign a length may be wrong.

```r
c(7, 8, 9, 10) + c(100, 200, 300)
# fragment: should give 107 208 309 110, with a warning
```

**Follow-up:** Why not just silence that warning and keep the numbers?

**Detail worth adding:** Silencing hides the one signal that a length was probably not the one meant. In the lessons the warning is treated as the lesson, not as noise: check the two lengths before trusting the pairing.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

### A length-one vector recycles everywhere
<!-- q: interview id="f139488b" level="beginner" hot="1" -->

What should `c(40, 30, 20, 10) + 5` give, and why is there no warning?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A single number is a vector of length $1$.
- It repeats at every position: $40 + 5$, $30 + 5$, $20 + 5$, $10 + 5$.
- The result should be $45, 35, 25, 15$.
- No warning should appear, because $4$ is an exact multiple of $1$ — this is the everyday `scores + 100` shape from [[languages/12-r/02-vectors-and-data-frames|lesson 02]].

```r
c(40, 30, 20, 10) + 5
# fragment: should give 45 35 25 15
```

**Follow-up:** Is `+ 5` a different kind of operation from adding two longer vectors?

**Detail worth adding:** No. It is the same recycling rule with the shortest possible short vector, stated and asserted in the model exactly like the longer cases.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

## Indexing

### Counting from one, not zero
<!-- q: interview id="ed2f3682" level="beginner" hot="2" -->

With `v <- c(40, 30, 20, 10)`, what should `v[1]` and `v[2]` give, and what is `v[0]`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Indices count from $1$: `v[1]` should be $40$, the first element.
- `v[2]` should be $30$, not $20$ — the trap is carrying in zero-based habits from other languages.
- `v[0]` names nothing, because there is no element $0$.
- The fourth element is `v[4]`, here $10$; counting from $1$ is what makes that line up.

```r
v <- c(40, 30, 20, 10)
v[1]   # fragment: should give 40
v[2]   # fragment: should give 30
```

**Follow-up:** A colleague ports code and writes `v[0]` for the first element. What breaks first?

**Detail worth adding:** The indexing itself: position $0$ selects nothing, so every later position is shifted in their reading. Saying the counting rule out loud — first element is position $1$ — is the fix the lessons drill.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

### Leaving one element out
<!-- q: interview id="1b32a6c5" level="beginner" hot="1" -->

What should `c(40, 30, 20, 10)[-1]` give?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A minus subscript excludes instead of selecting.
- `[-1]` should drop the first element, $40$.
- The modelled result is $30, 20, 10$, in their stored order.
- This is exclusion by position, different from keeping rows by a TRUE and FALSE test.

```r
c(40, 30, 20, 10)[-1]
# fragment: should give 30 20 10
```

**Follow-up:** How is that different from subsetting with a logical test?

**Detail worth adding:** A negative subscript says "everything except this position" by place. A logical test says "keep where this condition holds", which depends on the values, not their places — both shapes appear in [[languages/12-r/02-vectors-and-data-frames|lesson 02]], and confusing them changes which elements survive.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

### Ranges and steps, forward and down
<!-- q: interview id="e2ffefa4" level="beginner" hot="1" -->

How many entries should `seq(3, 15, by = 4)` have, and what about the range `15:3`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `seq(3, 15, by = 4)` should step $3, 7, 11, 15$: four entries, stopping at the last value not past $15$.
- `15:3` should count down by $1$ from $15$ to $3$.
- That downward run has $13$ entries, first $15$ and last $3$.
- Both shapes are asserted in the model, including the downward length.

```r
seq(3, 15, by = 4)   # fragment: should give 3 7 11 15
15:3                 # fragment: should give 15 down to 3, 13 entries
```

**Follow-up:** Why does a step of $4$ from $3$ land exactly on $15$ here?

**Detail worth adding:** Because $15 - 3 = 12$ is divisible by $4$. When the end is not landed on, the sequence stops at the last value not past the stop — worth predicting before running anything.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

## Data frames

### A data frame column, row and cell
<!-- q: interview id="122369bd" level="beginner" hot="2" -->

A frame has columns host, hits and ok, with rows ada $40$ TRUE, bola $30$ FALSE, chidi $20$ TRUE and dara $10$ FALSE. What should the hits column, row $2$, and the cell in row $2$ column $2$ give?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The frame is built from four equal-length columns, one row per case.
- Taking the column by name should give the whole hits vector $40, 30, 20, 10$.
- Row $2$ in brackets, with the blank meaning all columns, should give bola's row.
- Row $2$, column $2$ should give $30$, counted from $1$ in both directions.

```r
frame$hits        # fragment: should give 40 30 20 10
frame[2, ]        # fragment: should give bola's row
frame[2, 2]       # fragment: should give 30
```

**Follow-up:** Why build the frame from equal-length vectors at all?

**Detail worth adding:** Length is the contract that makes rows line up: every column must cover the same cases. [[languages/12-r/02-vectors-and-data-frames|Lesson 02]] states that rule as how frames are built, and the subsetting shapes above all lean on it.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

### Subsetting rows by a test keeps order
<!-- q: interview id="fc66b2f3" level="intermediate" hot="2" -->

Using that same frame, what should the rows with hits at least $30$ be, and what should the rows where ok is TRUE be?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Test each row in place: $40$ passes, $30$ passes, $20$ fails, $10$ fails.
- The hits subset should keep $2$ rows: ada and bola, in their stored order.
- The ok subset should keep ada and chidi, also in stored order.
- Subsetting by a test keeps matching rows in place; it never sorts them.

```r
frame[frame$hits >= 30, ]   # fragment: should give ada and bola rows
frame[frame$ok, ]           # fragment: should give ada and chidi rows
```

**Follow-up:** If you subset twice, first by hits then by ok, which rows survive?

**Detail worth adding:** Only ada: she passes both tests. Chaining row tests is just applying the same keep-where-true rule to the survivors, and the stored order is preserved at each step.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

### Vectorised test and arithmetic, traced position by position
<!-- q: interview id="84ce918a" level="beginner" hot="1" -->

What should `c(40, 30, 20, 10) >= 25` give, and how do you trace it without a machine?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The test runs element by element against the single recycled value $25$.
- Position by position: $40$ passes, $30$ passes, $20$ fails, $10$ fails.
- The result should be TRUE, TRUE, FALSE, FALSE.
- Tracing position by position is exactly how the model computes it, so the answer is asserted, not remembered.

```r
c(40, 30, 20, 10) >= 25
# fragment: should give TRUE TRUE FALSE FALSE
```

**Follow-up:** Why is this the same shape as `scores + 100` from [[languages/12-r/02-vectors-and-data-frames|lesson 02]]?

**Detail worth adding:** Both are whole-vector operations with a recycled length-one partner. The test returns logicals instead of numbers, and those logicals are what row subsetting consumes.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

### Mixing types coerces the whole vector
<!-- q: interview id="f651f557" level="beginner" hot="1" -->

What should `c(1, "two")` give, and why does later arithmetic on it go wrong?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- One vector holds one type, decided by its contents.
- Mixing a number and text should come back as character values: the number quietly becomes text.
- The modelled coercion is $1$ becoming the text "1" beside "two".
- Arithmetic on text then fails, which is how the mistake announces itself — late, unless you predict the type first.

```r
c(1, "two")
# fragment: should give character values "1" and "two"
```

**Follow-up:** How do you stop this trap before it starts?

**Detail worth adding:** Keep one vector to one type, as [[languages/12-r/02-vectors-and-data-frames|lesson 02]] states. The coercion is silent, so the discipline is in how you build the vector, not in any error you can rely on afterwards.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

### Categories without inventing factors
<!-- q: interview id="421da1cd" level="intermediate" hot="1" -->

In this subject's [[languages/12-r/01-installing-and-setting-up-r|lesson 01]] to [[languages/12-r/08-modelling-real-data-1|lesson 06]], how are categories such as host names held, and what should you not claim about them?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Categories in these lessons are character columns in a data frame, built from quoted text vectors.
- No factor type is taught anywhere in [[languages/12-r/01-installing-and-setting-up-r|lesson 01]] to [[languages/12-r/08-modelling-real-data-1|lesson 06]], so no claim about levels, ordering or conversion belongs in an answer drawn from this subject.
- The honest answer names the gap: character columns are the thread's depth, and anything beyond that is waiting for a first real R run to check.
- Inventing factor behaviour you cannot trace to a lesson is exactly the finished-looking-versus-finished error the standard bans.

```r
host <- c("ada", "bola", "chidi")
# fragment: a character vector, the level this subject teaches
```

**Follow-up:** An interviewer presses on factor levels. What is the professional answer?

**Detail worth adding:** Say plainly that the subject's four lessons hold categories as character columns and do not teach factors, then answer at that depth: equal-length character columns, subset by test, in stored order. Naming the boundary of what you have actually practised beats bluffing a type you never ran.

**Revise:** [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]].

</details>

## Related
<!-- bite: 534e1c00-9fe8-4c5e-8641-1e6e09ed2bf9 -->
- [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]] — the vectors these operations fill
- [[languages/12-r/index|R]] — all four lessons and the capstone

*Source: [reference] — modelled-not-run, Dec 2026; every value asserted in `scripts/diagrams/r_course.py`.*
