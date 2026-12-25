---
id: a5794793-d327-42fb-8572-78a8c8668e3a
---

# Programming in MATLAB

**Programming in MATLAB works on matrices as the core object: indexing, matrix and element-wise operators, colon ranges, logical selection, loops and conditions.**

## Before you start
<!-- bite: 1be88a40-2ea6-43fe-bc82-cac5ff8f81aa -->

You should have saved files from [[languages/11-matlab/02-m-files|02 — M-Files]]: `build_table.m` building `A`, `double_row.m` doubling a row in its own Workspace, and the idea of a variable holding a whole table. Comfort with a plain table of numbers is enough for the rest.

After this lesson you will be able to:

1. Index a matrix with row and column numbers, and with `end`, predicting the element found.
2. Choose correctly between matrix operators (`*`, `^`, `'`) and element-wise ones (`.*`, `./`, `.^`, `.'`), and say when sizes must agree.
3. Generate a range with the colon — rising, falling, stepped, or empty — and select elements with a logical test.
4. Trace a short programme with `for`, `while` and `if` over a small table, line by line.

Nothing here was run on the authoring machine: the programme is written-not-run, and every matrix result is what it should give, modelled with explicit MATLAB rules in `scripts/diagrams/matlab_course.py`.

## What programming in MATLAB is
<!-- bite: 14acfb16-3497-40b6-b4aa-947c30687ad6 -->

Saved files keep the lines. But what do the lines mostly operate on? **One object, the matrix, handled whole.** A scalar like `5` is a $1$ by $1$ matrix. A row like `[1 2 3]` is $1$ by $3$. The table `A = [1 2 3; 4 5 6]` is $2$ by $3$, and adding, scaling or selecting acts on the whole table at once unless you ask for single elements. Programming here is steering those whole-table operations, plus the loops and conditions that decide which operation runs next.

## Think of it like this
<!-- bite: 90b8bea4-86ed-468c-836e-f4c42b1400a2 -->

Think of a class register as a grid on the wall. Asking "who is in row $2$, seat $3$?" is indexing. Stamping every name in the register at once is a whole-table operation. Crossing out every name that fails a test — keeping the rest, in place — is a logical selection.

**Where the analogy stops working.** A wall grid is read across, row by row. MATLAB also reads down the columns first when one number must name a single element, so "the $3$rd element" is not where your eye expects. That one surprise gets its own step below.

## Where we stopped
<!-- bite: 94cfdedc-2cfa-43e5-95c2-a384398c44b2 -->

In `mtable/`, `build_table.m` builds `A` and `double_row.m` doubles a row. This lesson adds one programme, `analyse_table.m`, that works on a readings row with a loop, a condition and a logical selection — still snippets by name in the scratch folder, no single growing application claimed.

## Terms used in this lesson
<!-- bite: b2f9e356-89d1-41e4-979c-1f4f3a6e3916 -->

1. **Matrix**: A table of numbers treated as one object, written with square brackets and semicolons between rows: `[1 2 3; 4 5 6]`. Every number in MATLAB lives in one, scalars included.
2. **Row and column**: A matrix's size is rows by columns. `A` above is $2$ by $3$ — $2$ rows down, $3$ columns across. Getting the order backwards is the most common sizing slip.
3. **Index**: The position used to reach one element. With two numbers, `A(r,c)` means row $r$, column $c$, counted from $1$ — there is no row or column $0$.
4. **end**: The keyword meaning "the last one along this dimension". `A(2,end)` is row $2$ of the last column; `A(end)` alone is the last element in column-major order.

## Terms used in this lesson: operators and steering
<!-- bite: c1909e7c-8a51-47f8-95e4-89a498f306cd -->

5. **Matrix operator**: An operator obeying matrix rules: `*` multiplies tables by the row-into-column rule, `'` transposes and conjugates. Sizes must fit the rule or the operation stops.
6. **Element-wise operator**: The dotted twin — `.*`, `./`, `.^` — which works pair by pair across matching positions. `.'` transposes without ever touching imaginary parts.
7. **Colon range**: `start:step:end` builds a row of numbers from `start` by `step` up to `end`: `1:2:9` is $[1\ 3\ 5\ 7\ 9]$. `1:2:0` builds nothing at all.
8. **Logical indexing**: Using a true/false test of the same size to select elements: `v(v > 0)` keeps only the positive entries of `v`, in their stored order.

## Step 1: the matrix is the number — sizes first
<!-- bite: ba22ebd1-619f-4a11-bc77-1aa3390272bd -->

Before any operation, state the size. This fragment, written-not-run, should build the thread's table and a fresh row beside it:

```matlab
A = [1 2 3; 4 5 6];   % 2 by 3
v = [-4 10 0 25 10];  % 1 by 5 readings, one negative, one zero
```

`A` is $2$ by $3$; `v` is $1$ by $5$. Almost every rule below is a size rule in disguise — which sizes may multiply, which may pair up element-wise, which test may select. Saying sizes out loud first is the habit that prevents nearly all of them.

**Done when** you can state the size of `A` and of `v` without looking, and say how many numbers each holds ($6$ and $5$).

## Step 2: indexing with two numbers, one number, and end
<!-- bite: c74f1f12-3b13-4395-82ef-e218fc91fdc1 -->

Two numbers name one cell: `A(1,1)` is $1$, `A(2,3)` is $6$, `A(1,2)` is $2$. Counting starts at $1$, so `A(0,1)` is an error shape, not the cell before the first.

One number uses linear indexing, and MATLAB counts **down each column first**: column $1$ holds $1$ then $4$, column $2$ holds $2$ then $5$, column $3$ holds $3$ then $6$. So the linear list is $[1\ 4\ 2\ 5\ 3\ 6]$, `A(3)` is $2$ — the top of column $2$, not the third cell across the top row — and `A(end)` is $6$.

`end` adapts to each dimension it sits in: `A(2,end)` is $6$ (last column, row $2$), `A(end-1)` is $3$ (one before the last linear element). A useful consequence: `A(:,2)` with a colon selects the whole second column, $[1;\ 4]$.

**Done when** you can predict `A(3)`, `A(2,end)` and `A(end-1)` — $2$, $6$ and $3$ in the model — and explain the column-major walk behind the first.

## Seeing indexing on the table
<!-- bite: 7b961645-d36f-48d9-84b8-aba876b254bf -->

The $2$ by $3$ table with its two counting systems side by side (every index computed in the model script):

![Matrix indexing modelled on the table 1 2 3 and 4 5 6: two-part indices are 1-based so A of row 2 column 3 is the green 6, single linear indices run down the columns first giving the order 1 4 2 5 3 6 so A of 3 is the amber 2, A of end is 6 and A of end minus 1 is 3](images/mt-indexing.svg)

## Step 3: operators — matrix rules, or element by element
<!-- bite: a7126fee-c2d4-4fc5-8af2-1e52d39b0738 -->

Here is the honesty this lesson exists for: `*` and `.*` are different operations, and confusing them is the classic MATLAB slip.

- `A * C` obeys matrix multiplication: each output entry is a row of `A` dotted with a column of `C`. Inner sizes must agree — a $2$ by $3$ can multiply a $3$ by $2$, giving $2$ by $2$.
- `A .* 2` goes element-wise: every entry doubled, giving $[2\ 4\ 6;\ 8\ 10\ 12]$. The dot means "pair the positions up". Paired tables must be the same size — a $1$ by $2$ row against the $2$ by $3$ table is an error shape, modelled as a raised size mismatch, not applied number by number.
- `A .^ 2` squares entry by entry: $[1\ 4\ 9;\ 16\ 25\ 36]$. Plain `^` is matrix power, a different operation with stricter size rules.

Plain addition `+` has no dotted twin because it is already element-wise, with the same same-size rule.

**Done when** you can say, for `A .* 2` and `A * C`, which rule ran and what sizes it demanded.

## Step 3: operators: powers and the two transposes
<!-- bite: c9a9ce89-54d9-4604-bd81-efb1b3a2f315 -->

Transpose splits the same way, dot against no dot. `A.'` flips rows to columns giving the $3$ by $2$ table $[1\ 4;\ 2\ 5;\ 3\ 6]$, and nothing else. `A'` does the same flip **and conjugates** any complex entries: for $z = [1+2i\ \ 3-1i]$ (modelled), `z.'` is $[1+2i;\ 3-1i]$ while `z'` is $[1-2i;\ 3+1i]$. On plain real tables the two answers coincide, which is exactly why the distinction waits to bite someone with complex numbers.

**Done when** you can give both transposes of $z$ — $[1+2i;\ 3-1i]$ and $[1-2i;\ 3+1i]$ — and say which one conjugated.

## Step 4: the colon builds ranges — including empty ones
<!-- bite: 8a15d108-5107-43ac-8925-8eeed8ef0e6f -->

`start:step:end` includes `start`, steps by `step`, and stops at the last value not past `end`. Modelled shapes, the rules every later use leans on:

| Range | Should give | Length |
|---|---|---|
| `1:5` | $[1\ 2\ 3\ 4\ 5]$ (step $1$ assumed) | $5$ |
| `1:2:9` | $[1\ 3\ 5\ 7\ 9]$ | $5$ |
| `5:-1:1` | $[5\ 4\ 3\ 2\ 1]$ (step may fall) | $5$ |
| `0:0.5:2` | $[0\ 0.5\ 1\ 1.5\ 2]$ | $5$ |
| `1:2:0` | empty, `[]` | $0$ |

The last row is the case learners slip on: a step moving away from `end` builds **nothing**, silently — no error, an empty row where values were expected. Omitting the step means $1$, which is why `1:5` works.

**Done when** you can write the range for "every second number from $2$ to $10$" and say what `9:-2:1` should give.

## Step 5: logical indexing selects by test, in place
<!-- bite: 6759d5db-8a0e-404e-a2cb-c48d8fdd0803 -->

A comparison like `v > 0` produces a same-size true/false mask. Using that mask to select keeps the entries where the test passes — in their stored order, nothing re-sorted:

```matlab
v = [-4 10 0 25 10];
pos = v(v > 0)     % should give [10 25 10]
big = v(v >= 10)   % should give [10 25 10]
```

$-4$ fails both tests, $0$ passes neither (`0 > 0` is false), and the three survivors keep their places' order: $10$, $25$, $10$. Two uses worth naming: selecting values for a summary, and counting them — `sum(v > 0)` should give $3$, one per true entry. The mask and the data must share a size, same rule as element-wise operators.

**Done when** you can predict `v(v > 0)` and `v(v >= 10)` — both $[10\ 25\ 10]$ here, for different reasons at the $0$ — and say how many entries the first keeps.

## Step 6: control flow steers the whole-table work
<!-- bite: d4dea6e4-90a4-4183-a802-33bcd085f046 -->

Two loop shapes, each traced in Worked example 4:

- **`for`** repeats a block once per element of a row: `for t = v` visits $-4$, then $10$, then $0$, then $25$, then $10$, letting a running total accumulate one entry at a time.
- **`while`** repeats while its test stays true: halving $32$ while it is above $1$ runs exactly $5$ times ($32, 16, 8, 4, 2$, landing on $1$). A test that never turns false loops forever, so the halving — a step that walks toward the exit — is the shape to copy.

**Done when** you can trace the `for` sum over `v` to $41$ and count the `while` halvings ($5$).

## Step 6: control flow: conditions pick one branch
<!-- bite: 5bdf339f-7dc6-4f77-8dbb-6da8bc9f89e5 -->

**`if` / `elseif` / `else`** picks one branch: a score of $73$ under the rule "pass at $50$ or above" takes the pass branch; $40$ takes the other. Exactly one branch runs.

MATLAB prefers whole-table operations where they fit — `sum(v)` replaces the `for` loop in one call — and reserves loops for work that genuinely accumulates step by step. Knowing both, and reaching for the whole-table form first, is the professional habit this lesson builds toward.

**Done when** you can say which branch a score of $73$ takes, and name the one-call whole-table spelling that replaces the `for` sum.

## Worked example 1: indexing and end on the thread table
<!-- bite: e469108a-4429-436b-a366-3bc88dfb049b -->

$A = [1\ 2\ 3;\ 4\ 5\ 6]$, predicted before any run, modelled in the script:

1. `A(1,1)` — row $1$, column $1$: **$1$**.
2. `A(2,3)` — row $2$, column $3$: **$6$**.
3. Linear walk down the columns: $1, 4, 2, 5, 3, 6$ — so `A(3)` is **$2$**, `A(end)` is **$6$**, `A(end-1)` is **$3**$.
4. `A(2,end)` — row $2$, last column: **$6$**, agreeing with `A(end)` by a different route.

**Answer:** two-number, one-number and `end` routes all land where column-major counting says they must.

## Worked example 2: three operators, three different answers
<!-- bite: 65305394-9300-4017-a59c-0b2854125c96 -->

One table, three questions, all modelled (written-not-run):

1. Matrix product with $C = [1\ 0;\ 0\ 1;\ 1\ 1]$ ($3$ by $2$): inner sizes $3$ and $3$ agree, output $2$ by $2$. Row $1$: $1\cdot1 + 2\cdot0 + 3\cdot1 = 4$ and $1\cdot0 + 2\cdot1 + 3\cdot1 = 5$. Row $2$: $4\cdot1 + 5\cdot0 + 6\cdot1 = 10$ and $0 + 5 + 6 = 11$. **`A*C` should give $[4\ 5;\ 10\ 11]$.**
2. Element-wise square: `A .^ 2` should give $[1\ 4\ 9;\ 16\ 25\ 36]$ — each entry squared in place.
3. Transpose family on the complex row $z = [1+2i\ \ 3-1i]$: `z.'` should give $[1+2i;\ 3-1i]$, `z'` should give $[1-2i;\ 3+1i]$ — same flip, conjugation only in the second.

**Answer:** `*` multiplies tables by rule, `.*` and `.^` pair positions, `'` conjugates where `.'` never does.

## Worked example 3: a range for every direction, then a selection
<!-- bite: 8447b026-adae-42b6-85e9-b204db0bdfd3 -->

Fresh numbers against the Step 4 and Step 5 rules, modelled:

1. `1:2:9` steps $1, 3, 5, 7, 9$ — **$5$ entries**. `5:-1:1` falls $5, 4, 3, 2, 1$ — **$5$ entries**. `1:2:0` steps away from its end — **empty, $0$ entries**.
2. On $v = [-4\ 10\ 0\ 25\ 10]$: `v(v > 0)` keeps $10, 25, 10$ (**$3$ entries, in stored order**); `v(v >= 10)` keeps the same three, since no entry sits between the tests except the rejected $0$.

**Answer:** direction lives in the step's sign, emptiness is silent, and a logical selection preserves order.

## Worked example 4: the analyse_table programme, traced
<!-- bite: b58bc5a4-371c-41e4-a14c-f9f089bc30d4 -->

The thread programme in full, labelled written-not-run. On your machine it should reproduce the modelled trace beneath it:

```matlab
% analyse_table.m: sum the readings, count the positives, band the score
v = [-4 10 0 25 10];
total = 0;
for t = v
    total = total + t;
end
posCount = sum(v > 0);
score = 73;
if score >= 50
    band = "pass";
else
    band = "resit";
end
n = 32;
steps = 0;
while n > 1
    n = n/2;
    steps = steps + 1;
end
```

## Worked example 4: the analyse_table trace
<!-- bite: 1fcd2b10-8a0a-483d-9a9c-00959c141d8a -->

Modelled trace, one change at a time: the `for` loop visits $-4$ (total $-4$), $10$ ($6$), $0$ ($6$), $25$ ($31$), $10$ (**$41$**). `posCount` counts three truths: **$3$**. The `if` test $73 \geq 50$ is true, so `band` is `"pass"` and the `else` never runs. The `while` loop halves $32 \to 16 \to 8 \to 4 \to 2 \to 1$: **$5$ steps**, ending at $n = 1$, test false, loop exits.

**Answer:** total $41$, positives $3$, band `"pass"`, halvings $5$ — the steering shapes each did exactly one job.

## The MATLAB in this lesson
<!-- bite: 22d5392d-524a-422a-a025-be09940c23db -->

1. **Indexing**: `A(r,c)` two-number (1-based), `A(k)` linear column-major, `end` and `end-1` dimension-relative, `:` for a whole row or column.
2. **Operators**: `*` matrix product (inner sizes agree), `.*` `./` `.^` element-wise (sizes agree or scalar), `'` conjugate transpose versus `.'` plain transpose, `+` element-wise with the same size rule.
3. **Colon**: `start:step:end` inclusive of `start`, empty when the step moves away, step $1$ when omitted.
4. **Logical indexing**: `v(v > 0)` selects by same-size test in stored order; `sum(v > 0)` counts the passes.
5. **Control flow**: `for` per element, `while` until false, `if`/`elseif`/`else` one branch — traced over the readings row.

## Common pitfalls and traps
<!-- bite: 6c684532-110d-4843-b593-468d0622ba8e -->

1. **Counting from zero.** `A(0,1)` names nothing; row and column $1$ are the first. Ported instincts from $0$-based languages misfire here on purpose.
2. **Reading a linear index across the top row.** `A(3)` is the top of column $2$, because the walk goes down columns first — the picture in Step 2 is the antidote.
3. **Using `*` where `.*` was meant (and the reverse).** `A * 2` happens to scale a table either way, which hides the distinction until non-scalar tables arrive and sizes refuse.
4. **Reaching for `'` on complex data without meaning conjugation.** `z'` flips imaginary signs; `z.'` does not. On real tables they agree, so the bug sleeps until complex data wakes it.
5. **Expecting a backwards range to error.** `1:2:0` is empty, silently. Later code over that empty row then computes over nothing, with no complaint at the source.
6. **A `while` test that never turns false.** Halving walks toward its exit; adding $1$ never would. Every `while` needs a visible step toward false.

## Check your understanding
<!-- bite: 8535894f-c99e-45ea-bfb4-dfe98d1e6b6c -->

Try each one before you open the answer.

1. <!-- q: mcq id="9a6e769a" -->
   `A = [1 2 3; 4 5 6]`. What should `A(3)` give, and why?

   - [ ] $3$ — the third entry across the top row
   - [x] $2$ — linear indexing walks down columns first, so entry $3$ tops column $2$
   - [ ] An error — one index cannot name a two-dimensional table

   <details><summary>Answer</summary>

   $2$. The column-major list is $[1\ 4\ 2\ 5\ 3\ 6]$; position $3$ is row $1$, column $2$.

   </details>

2. <!-- q: exact id="c6fa8bd0" answer="6" -->
   With the same `A`, what should `A(2,end)` give?

   <details><summary>Answer</summary>

   $6$ — row $2$ of the last (third) column, agreeing with `A(end)` by the linear route.

   </details>

3. <!-- q: gap id="40454796" answers="element-wise|pair by pair" -->
   `.*` and `.^` work a pair of tables ___: entry against entry in matching positions, where `*` obeys the row-into-column matrix rule instead.

   <details><summary>Answer</summary>

   Element-wise. `A .^ 2` squares $[1\ 4\ 9;\ 16\ 25\ 36]$, while `A * C` multiplies by the matrix rule and demands agreeing inner sizes.

   </details>

4. <!-- q: mcq id="2d78ab47" -->
   `z = [1+2i 3-1i]`. What should `z.'` give, against `z'`?

   - [x] `z.'` gives $[1+2i;\ 3-1i]$; `z'` additionally conjugates to $[1-2i;\ 3+1i]$
   - [ ] Both give the conjugated column, because transpose means `'` here
   - [ ] Both give the plain column, because dots never conjugate anywhere

   <details><summary>Answer</summary>

   The dotted transpose never conjugates; the apostrophe transpose flips and conjugates. On real tables the two coincide.

   </details>

5. <!-- q: open id="6c769966" -->
   Why does `1:2:0` produce an empty row rather than an error, and what habit protects code that consumes ranges?

   <details><summary>Answer</summary>

   Model answer: the step $+2$ moves away from the end $0$, so no value lies on or before it — the range is legitimately empty by the colon rule. Check lengths (or the first entry) before trusting a generated range downstream.

   </details>

6. <!-- q: exact id="8d6535b9" answer="3" -->
   `v = [-4 10 0 25 10]`. How many entries should `v(v > 0)` keep?

   <details><summary>Answer</summary>

   $3$ — $10$, $25$ and $10$. The $-4$ fails and the $0$ fails the strict test, order preserved.

   </details>

## Check your understanding: worked problems
<!-- bite: 5778a377-e7c6-4822-8b3d-a5e59fa80e67 -->

1. <!-- q: exact id="88451042" answer="1" -->
   `B = [2 0 1; 1 3 2]`. What should `B(2,1)` give — row $2$, column $1$?

   <details><summary>Answer</summary>

   $1$ — the first entry of the second row, in a table whose linear walk is $[2\ 1\ 0\ 3\ 1\ 2]$.

   </details>

2. <!-- q: exact id="cf456323" answer="2" -->
   With the same `B = [2 0 1; 1 3 2]`, what should `B(end)` give under column-major linear indexing?

   <details><summary>Answer</summary>

   $2$ — the last entry down the last column, row $2$ column $3$, closing the walk $[2\ 1\ 0\ 3\ 1\ 2]$.

   </details>

3. <!-- q: exact id="d4d336e5" answer="5" -->
   How many entries should the range `2:2:10` contain?

   <details><summary>Answer</summary>

   $5$ entries: $[2\ 4\ 6\ 8\ 10]$ — start $2$, step $2$, last not past $10$.

   </details>

4. <!-- q: exact id="356e83db" answer="8, 8" accept="8 8" -->
   `w = [3 -1 8 8 0]`. What should `w(w >= 8)` give, comma-separated, in stored order?

   <details><summary>Answer</summary>

   $8, 8$ — both eights pass the at-least-$8$ test and keep their order; $3$, $-1$ and $0$ are selected out.

   </details>

## Practice — independent task
<!-- bite: fb664a9d-2092-4c72-ad5d-3993965bb370 -->

1. Write `analyse_table.m` exactly as in Worked example 4, with your predicted trace (total, count, band, steps) written as comments before you run it where a machine is available.
2. Then change one thing at a time and re-predict: set the score to $40$ (band flips), start the halving at $64$ (steps become $6$), and add a negative reading to `v` (total and selection both move). Run each change where you can; on paper only where you cannot.

**Done when** your original predictions match the modelled values — total $41$, $3$ positives, `"pass"`, $5$ halvings — and the three single changes each land where you predicted, including the flipped band at $40$.

## Tradeoffs, limits and extensions
<!-- bite: 35e313f2-76b8-4a48-b106-0e0d79e721b9 -->

Whole-table operations are the fast path and the readable one — `sum(v)`, `v(v > 0)`, `A .* 2` each say in one line what a loop spells out in five — so loops earn their place only for genuinely sequential work like the running total and the halving walk. The dotted/undotted operator split costs a moment of care on every use and repays it the first time complex data or a size mismatch would otherwise slip through silently. Column-major linear indexing is the one convention here that surprises on sight and then never again: it is the storage order, so `A(:)` and the walk agree by construction.

## Before moving on
<!-- bite: a987838c-0e7f-4601-a1a9-49924f7e645b -->

The matrix is the object, indices count from $1$ down the columns first, dotted operators pair entries while undotted ones obey matrix rules, the colon builds ranges right down to empty ones, logical tests select in place, and `for`, `while` and `if` each ran their one job in the trace. The readings are analysed — and still only numbers in the Command Window.

**Next:** [[languages/11-matlab/04-visualisation|04 — Visualisation]] — because the computed ranges and tables now need pictures: figure windows, line plots, and surfaces.

## Related
<!-- bite: b3a0a9b2-314e-4952-910c-1e0a1f21e44a -->

- [[languages/11-matlab/02-m-files|02 — M-Files]] — the saved files this programme lives in
- [[languages/11-matlab/index|MATLAB]] — the subject page, with the route through all seven lessons
- [[programming-fundamentals/05-variables-and-types|variables and types]] — names and values, language-agnostic

## About this lesson
<!-- bite: b7a7a215-f575-464e-b459-4e223cc8bfd5 -->

- **Not run yet:** no MATLAB and no Octave exist on the authoring machine (one bounded recheck: `which matlab octave` found nothing; `/usr/local/MATLAB` and `/opt/matlab*` do not exist; nothing was installed or downloaded), and numpy is absent (`python3 -c "import numpy"` fails), so `analyse_table.m` and every matrix result above are what they should give, modelled in pure Python with MATLAB semantics explicit in `scripts/diagrams/matlab_course.py` — `A(1,1)` $1$, `A(2,3)` and `A(end)` $6$, `A(3)` $2$ column-major, `A.'` $3$ by $2$, `z'` conjugated to $[1-2i;\ 3+1i]$ against `z.'` plain, `A*C` $[4\ 5;\ 10\ 11]$, colon lengths $5, 5, 5, 5, 0$, selection $[10\ 25\ 10]$, loop total $41$, $5$ halvings — asserted there before drawing, not observed MATLAB behaviour. Operator error wordings are modelled size mismatches, not recorded messages. A LIVE-style queue entry for this subject puts the first real MATLAB or Octave run of this programme first among [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]–[[languages/11-matlab/04-visualisation|lesson 04]]'s risks.
- **Level:** Beginner. Part of [[languages/11-matlab/index|MATLAB]]: matrices, indexing, operators, ranges, logical selection and control flow.
- **Sources:** planned from the SSG 340 (Technical Computing Laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
