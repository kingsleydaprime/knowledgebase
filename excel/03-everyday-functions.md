---
id: c88960a7-969b-416e-8c11-58bc4df10bce
---

# Everyday Functions

**A function is a ready-made formula with a name: you give it some values in brackets, and it gives you back one answer.**

## Before you start
<!-- bite: cdd71dc1-bcfb-4c54-8ef9-496718deaa28 -->

- You can write a formula and copy it down a column: [[excel/02-cells-formulas-and-references|Cells, Formulas and References]].

**What you will be able to do after this lesson:**

1. Add up, average and count a whole column in one short formula.
2. Make Excel decide between two answers with `IF`.
3. Round a number properly.
4. Get the answers to counting and probability questions from Excel.

## What functions are
<!-- bite: e2c3eb05-f69c-48f2-8184-c86b10dc9e89 -->

To add five cells, you can write `=B2+B3+B4+B5+B6`. For a class of 300 students, nobody wants to type that. So Excel has the word `SUM`:

```text
=SUM(B2:B301)
```

That is one short line for 300 cells. The people who made Excel have already written the long work and given it a name. You only call the name.

> **A function is a predefined formula that performs a calculation on the values given to it, called its arguments.**

Don't let "arguments" worry you, nobody is quarrelling. "Predefined" means it was made before you came. The **arguments** are simply the things you put inside the brackets.

## Think of it like this
<!-- bite: 571bfc58-b3b3-4fb9-9205-54e8c4fcdde7 -->

A function is like a blender. You put in tomatoes and pepper, press the button, and out comes the blended pepper. You don't need to know how the motor works. You need to know what to put in, and what will come out.

**Where the picture stops matching.** The tomatoes are gone after blending. A function never changes the cells it reads. It only puts its answer in its own cell.

## How to write a function
<!-- bite: 69d8c272-a816-41b3-9378-f1cb088ee122 -->

Every function has the same shape:

```text
=NAME(first thing, second thing, ...)
```

- `=` comes first, as in every formula.
- The **name** says what it does.
- The **brackets** hold the arguments, with a comma between them. If your Excel complains about the comma, your computer uses `;` instead.

To give it many cells at once, use a **range**: the first cell, a colon, and the last cell. `B2:B9` means "everything from B2 down to B9". Read the colon as "to".

Type this sheet. It holds the scores of eight students, and we will use it for the rest of the lesson:

![A sheet with names in column A and scores in column B: Ada 62, Bola 45, Chidi 71, Dayo 38, Efe 55, Funmi 45, Gozie 84 and Hauwa 40, in rows 2 to 9.](images/xl-scores.svg)

## Worked example 1: SUM, and the averages
<!-- bite: 62179317-2a52-401f-a699-dae7e22e6305 -->

| You want | You type | Answer |
|---|---|---|
| The total | `=SUM(B2:B9)` | 440 |
| The mean (add up, then divide by how many) | `=AVERAGE(B2:B9)` | 55 |
| The median (the middle one, after arranging) | `=MEDIAN(B2:B9)` | 50 |
| The mode (the one that appears most) | `=MODE.SNGL(B2:B9)` | 45 |
| The smallest | `=MIN(B2:B9)` | 38 |
| The biggest | `=MAX(B2:B9)` | 84 |

**Check the mean by hand:**

$$\begin{aligned}
\text{mean} &= \frac{\text{total}}{\text{how many}} &&\text{put the values in} \\
\text{mean} &= \frac{440}{8} &&\text{divide} \\
\text{mean} &= \mathbf{55}
\end{aligned}$$

**Check the median:** in order, the scores are 38, 40, 45, **45, 55**, 62, 71, 84. There are two in the middle, so take the number halfway between them: $\frac{45 + 55}{2} = 50$ ✓

![The eight scores as dots on a line from 30 to 90, with the mode at 45, the median at 50 and the mean at 55 marked.](images/xl-averages.svg)

## Worked example 2: counting with COUNT and COUNTIF
<!-- bite: c2bff586-4edc-4a00-8cf7-c3ce4f1ca69e -->

- `=COUNT(B2:B9)` counts the cells that hold **numbers**. It gives **8**.
- `=COUNTA(A2:A9)` counts the cells that are **not empty**, so it can count names. It also gives **8**.
- `=COUNTIF(B2:B9,">=40")` counts only the cells that pass a test. It gives **7**, because Dayo's 38 fails.

Look closely at `">=40"`. The test goes in **double quotes**. In Excel, `>=` means "greater than or equal to", because the keyboard has no ≥ key.

**Counting between two numbers.** How many students scored from 40 up to 59? Count everybody with 40 or more, then take away those with 60 or more:

```text
=COUNTIF(B2:B9,">=40")-COUNTIF(B2:B9,">=60")
```

That is $7 - 3 = \mathbf{4}$. This is how you build a frequency table from raw data.

![The scores sorted into three groups: below 40 has 1, 40 to 59 has 4, and 60 and above has 3.](images/xl-countif.svg)

## Worked example 3: IF, for making a choice
<!-- bite: 5ce858d3-324e-4c98-b488-4f139f1b820e -->

The pass mark is 40. We want Excel to write "Pass" or "Fail" beside each name.

```text
=IF(B2>=40,"Pass","Fail")
```

`IF` takes three things:

1. **The question:** `B2>=40`. The answer must be yes or no.
2. **What to show if yes:** `"Pass"`.
3. **What to show if no:** `"Fail"`.

Words always go in double quotes. Numbers don't. Type it in `C2` and copy it down to `C9`.

![The scores with a Result column. Everyone shows Pass except Dayo, whose 38 gives Fail. The formula in C5 is =IF(B5>=40,"Pass","Fail").](images/xl-if.svg)

**Try the edge.** Hauwa has exactly 40. The question "is 40 greater than or equal to 40?" is a yes, so she passes. If you had written `>` in place of `>=`, she would have failed. Always test the number that sits exactly on the line.

## Worked example 4: ROUND, and a trap
<!-- bite: fcc49d07-19d3-42d9-af8d-ea4523405553 -->

Three friends share ₦10,000. `=10000/3` gives 3333.333333… Nobody can pay that.

`ROUND` takes the number, then how many decimal places you want:

| You type | Answer | Meaning |
|---|---|---|
| `=ROUND(10000/3,2)` | 3333.33 | 2 decimal places, so to the nearest kobo |
| `=ROUND(10000/3,0)` | 3333 | no decimal places |
| `=ROUND(10000/3,-2)` | 3300 | to the nearest hundred |

**The trap.** The *Decrease Decimal* button only changes how a number **looks**. The full number is still there. Put 1.4 in two cells and use the button to show no decimal places. You will see 1 and 1. Now add them with `SUM`, shown the same way, and you will see **3**.

![Two cells hold 1.4 but show 1 and 1. Their SUM is 2.8, which shows as 3. With ROUND the cells really hold 1 and 1, and their sum is 2.](images/xl-round.svg)

Excel isn't wrong: $1.4 + 1.4 = 2.8$, and 2.8 shows as 3. If you need the sheet to add up exactly as it looks, use `ROUND` on the numbers.

## Worked example 5: how spread out are the scores?
<!-- bite: 907a8b71-fdc9-45d0-946a-e366fb7f07dc -->

The **variance** and the **standard deviation** say how far the values usually are from the mean.

| You want | You type | Answer |
|---|---|---|
| Variance of a **sample** | `=VAR.S(B2:B9)` | 265.71 |
| Variance of the **whole population** | `=VAR.P(B2:B9)` | 232.5 |
| Standard deviation of a sample | `=STDEV.S(B2:B9)` | 16.30 |

**Which one?** If the eight students are all you care about, they are the whole population: use `.P`. If they were picked from a bigger class and you want to say something about that class, they are a sample: use `.S`.

**Where 232.5 and 265.71 come from.** Take the mean, 55, from each score and square the result. The squares add up to 1,860. `VAR.P` divides by 8, and `VAR.S` divides by one less, which is 7:

$$\frac{1860}{8} = \mathbf{232.5} \qquad \frac{1860}{7} = \mathbf{265.71}$$

![Bars showing each score's distance from the mean of 55: 7, −10, 16, −17, 0, −10, 29 and −15. The squares add up to 1860.](images/xl-spread.svg)

## Worked example 6: counting choices
<!-- bite: 344f803f-2f2c-479e-9db1-034048bcf9fb -->

These three answer the "how many ways?" questions from [[mathematics/02-discrete-math/06-combinatorics-and-counting|counting]].

| Question | You type | Answer |
|---|---|---|
| In how many ways can 5 people stand in a line? | `=FACT(5)` | 120 |
| From 5 people, choose a president and a secretary | `=PERMUT(5,2)` | 20 |
| From 5 people, choose any 2 for a committee | `=COMBIN(5,2)` | 10 |

President and secretary are different jobs, so the order matters: that is a permutation. In a committee, Ada and Bola is the same as Bola and Ada, so it is a combination. That is why the last answer is half of the one above it.

![Choosing 2 from 5 people. PERMUT gives 20 ordered pairs, and COMBIN gives 10, because each pair is counted once instead of twice.](images/xl-count.svg)

## Worked example 7: probability without a table
<!-- bite: ed4f491d-cf3b-4561-98cc-3223044361e0 -->

You need [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]] for this part. If you haven't met it yet, skip this and come back.

| Question | You type | Answer |
|---|---|---|
| 10 fair coins: exactly 3 heads? | `=BINOM.DIST(3,10,0.5,FALSE)` | 0.1172 |
| 10 fair coins: 3 heads **or fewer**? | `=BINOM.DIST(3,10,0.5,TRUE)` | 0.1719 |
| 3 calls an hour on average: exactly 2? | `=POISSON.DIST(2,3,FALSE)` | 0.2240 |
| Heights with mean 170 and standard deviation 10: below 185? | `=NORM.DIST(185,170,10,TRUE)` | 0.9332 |

**The last word is the part people miss.**

- `FALSE` means **exactly** this value.
- `TRUE` means this value **or less**, all added together. This is the **cumulative** probability, and "cumulative" just means "added up so far".

For `NORM.DIST`, use `TRUE` when you want a probability. `FALSE` gives you the height of the curve, which is not a probability.

**And "more than"?** The total is always 1, so take it away from 1. The chance of a height above 185 is `=1-NORM.DIST(185,170,10,TRUE)`, which is **0.0668**.

![The binomial bars for 10 coins, from 0 to 10 heads. FALSE picks the one bar at 3, which is 0.1172. TRUE adds the bars from 0 to 3, which is 0.1719.](images/xl-binom.svg)

## Common pitfalls and traps
<!-- bite: 94fcbbae-f67d-44f7-9f50-2812d5384693 -->

1. **Including the total in its own sum.** `=SUM(B2:B10)` typed in `B10` goes round in a circle. Excel warns you about a "circular reference". Stop the range at `B9`.
2. **Forgetting the double quotes** around words and tests: `"Pass"`, `">=40"`.
3. **Thinking an empty cell is a 0 in `AVERAGE`.** `AVERAGE` skips empty cells. If a student was absent and should get 0, type the 0.
4. **Using `.P` when you have a sample.** It makes the spread look a little smaller than it should.
5. **Mixing up `TRUE` and `FALSE`** in the probability functions.
6. **Hiding decimals with the button** and expecting the total to match what you see.

## Check your understanding
<!-- bite: 3081e1b0-a56f-486f-a018-e7325a1e00b7 -->

1. <!-- q: mcq id="20fcbcb9" -->
   What does `C3:C12` mean?

   - [ ] C3 divided by C12
   - [ ] Only the cells C3 and C12
   - [x] Every cell from C3 to C12
   - [ ] The product of C3 and C12

   <details><summary>Answer</summary>

   The colon means "to". It is a range of 10 cells.

   </details>

2. <!-- q: gap id="21406ad2" answers="FALSE;TRUE" -->
   In `BINOM.DIST`, the last word is ___ for "exactly this many" and ___ for "this many or fewer".

   <details><summary>Answer</summary>

   `FALSE` for exactly, and `TRUE` for the cumulative probability, "this many or fewer".

   </details>

3. <!-- q: mcq id="d9fe2b13" -->
   You measured 20 bottles picked from the thousands a factory makes. You want the spread of all the bottles. Which function?

   - [ ] `VAR.P`
   - [x] `VAR.S`
   - [ ] `COUNTIF`
   - [ ] `MODE.SNGL`

   <details><summary>Answer</summary>

   The 20 bottles are a sample from a bigger group, so use `.S`.

   </details>

4. <!-- q: open id="34eee4ad" -->
   Two cells show 2 and 2, but their `SUM` shows 5. Nothing is broken. Explain how this can happen.

   <details><summary>Answer</summary>

   The cells hold decimals that are hidden. For example, both may hold 2.4, which shows as 2. Their sum is 4.8, which shows as 5. Use `ROUND` on the numbers if the sheet must add up the way it looks.

   </details>

## Check your understanding: worked problems
<!-- bite: 572e9131-673f-47d1-b4c2-1380f5c67505 -->

1. <!-- q: exact id="76dae32d" answer="7" -->
   `A1` to `A5` hold 4, 9, 7, 12 and 3. What does `=MEDIAN(A1:A5)` show?

   <details><summary>Answer</summary>

   In order: 3, 4, **7**, 9, 12. The middle one is 7.

   </details>

2. <!-- q: exact id="7d3527ae" answer="3" -->
   `A1` to `A6` hold 15, 50, 32, 50, 8 and 71. What does `=COUNTIF(A1:A6,">=50")` show?

   <details><summary>Answer</summary>

   50, 50 and 71 pass the test. The two 50s count, because the test is `>=`. The answer is **3**.

   </details>

3. <!-- q: exact id="b8b9b116" answer="Low" -->
   `D4` holds 18. What does `=IF(D4>18,"High","Low")` show?

   <details><summary>Answer</summary>

   Is 18 greater than 18? No. So `IF` gives the last one: **Low**.

   </details>

4. <!-- q: exact id="90416342" answer="35" -->
   What does `=COMBIN(7,3)` show?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \binom{n}{k} &= \frac{n!}{k!(n - k)!} &&\text{put } n = 7 \text{ and } k = 3 \\
   &= \frac{7!}{3!\,4!} &&\text{cancel } 4! \\
   &= \frac{7 \times 6 \times 5}{3 \times 2 \times 1} &&\text{multiply} \\
   &= \frac{210}{6} &&\text{divide} \\
   &= \mathbf{35}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 2d7a62e1-4a96-433c-aa46-c030654008a8 -->

1. <!-- card: id="b7213f4c" --> What is an argument of a function?

   <details><summary>Answer</summary>

   Something you put inside its brackets.

   </details>

2. <!-- card: id="59bd01c5" --> What three things does `IF` need?

   <details><summary>Answer</summary>

   A yes-or-no question, what to show if yes, and what to show if no.

   </details>

3. <!-- card: id="94fc13ce" --> What is the difference between `COUNT` and `COUNTA`?

   <details><summary>Answer</summary>

   `COUNT` counts only numbers. `COUNTA` counts every cell that isn't empty.

   </details>

4. <!-- card: id="89fc73a4" --> When do you use `VAR.S` and when `VAR.P`?

   <details><summary>Answer</summary>

   `VAR.S` for a sample. `VAR.P` when you have the whole population.

   </details>

5. <!-- card: id="fcfa260b" --> How do you get "more than x" from `NORM.DIST`?

   <details><summary>Answer</summary>

   `=1-NORM.DIST(x, mean, standard deviation, TRUE)`

   </details>

## Practice — independent task
<!-- bite: 717f08d7-6817-46c8-9b5f-06a9d03465cb -->

Throw a die 30 times, or write down 30 numbers from 1 to 6. Type them in one column. Beside them, make a table of the faces 1 to 6. Use `COUNTIF` to count each face, `SUM` to check that the counts make 30, and `AVERAGE` for the mean. Add a column that writes "Above" or "Below", depending on whether each count is at least 5.

**Done when:** you change one throw and the count, the mean and the word all update.

## Before moving on
<!-- bite: 42c52327-56a8-441e-b377-e89ef5584f1d -->

You are done when you can, with the lesson closed:

- [ ] Find the total, the mean and the count of a column.
- [ ] Write an `IF` that prints one of two words.
- [ ] Say what `TRUE` and `FALSE` do in `BINOM.DIST`.

**Next:** eight rows are easy to look through, but eight thousand are not. [[excel/04-tables-sorting-and-filtering|Tables, Sorting and Filtering]] shows how to find the rows you need.

## Related
<!-- bite: 732ffac4-4ad1-4db2-b6d9-4d621a1f7f35 -->

- [[excel/02-cells-formulas-and-references|Cells, Formulas and References]]
- [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]]
- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]]

## About this lesson
<!-- bite: 02533650-8ab8-4a4e-a944-b03c9169af7d -->

**Level:** Foundation. **Covers:** ranges and arguments, SUM, AVERAGE, MEDIAN, MODE.SNGL, MIN, MAX, COUNT, COUNTA, COUNTIF, IF, ROUND, the variance and standard deviation functions, FACT, PERMUT, COMBIN, and the binomial, Poisson and normal functions. Every answer was worked out in LibreOffice Calc, and every picture is drawn, by `scripts/diagrams/excel_basics.py`.
