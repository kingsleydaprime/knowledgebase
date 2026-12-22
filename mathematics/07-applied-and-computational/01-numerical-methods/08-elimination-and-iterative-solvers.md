---
id: 43b5138b-d7c5-4c2b-a2cc-bf3a29d013fd
---

# Linear Systems by Hand: Elimination with Pivoting, Jacobi and Gauss–Seidel

**Solving a linear system by hand means either eliminating the unknowns column by column (Gaussian elimination) or guessing the answer and improving the guess sweep by sweep (Jacobi and Gauss–Seidel).**

## Before you start
<!-- bite: 36f80877-3e05-4548-97af-663d0cc13336 -->

You should have read [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|Linear Systems 1]] and [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|7]] and be comfortable with row operations on a matrix.

After this lesson you will be able to:

1. solve a 3 × 3 system by Gaussian elimination with partial pivoting on the augmented matrix, then back-substitute;
2. explain why pivoting is needed;
3. carry out Jacobi and Gauss–Seidel iterations and compare their speed;
4. test for diagonal dominance and reorder equations to get it.

## What elimination with pivoting is
<!-- bite: c7728541-d129-4cfa-8a4f-e8992b5fd3ec -->

[[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|Linear Systems]] explained why libraries factorise instead of inverting. How do you solve a 3 × 3 system yourself, without a matrix inverse? Clear the unknowns out one column at a time.

Write the system as the **augmented matrix** $[A \mid b]$. For each column $k$ in turn:

1. **Pivot:** look down column $k$ from row $k$, find the entry of largest size, and swap its row up to row $k$.
2. **Eliminate:** for each row $i$ below, subtract $m_{ik} = a_{ik}/a_{kk}$ times row $k$, which puts a zero under the pivot.

The result is upper triangular. **Back-substitute** from the last row up.

**Why pivot?** Dividing by a zero pivot is impossible, and dividing by a small one multiplies every rounding error by a large factor. Choosing the largest pivot keeps every multiplier $|m_{ik}| \le 1$, so errors are not amplified.

## Think of it like this
<!-- bite: c44a8937-e1ff-44f4-bc17-f507b64800b4 -->

Think of the simultaneous equations from secondary school. You used one equation to remove $x$ from the other two, then one of those to remove $y$, leaving $z$ alone; then you worked back up. Gaussian elimination is exactly that, written as a table of numbers, with one extra habit: always divide by the biggest number available.

Where it stops matching: school questions were built to come out in whole numbers, so dividing by a small number did no harm. With real data every division carries rounding error, and dividing by a small pivot magnifies it, which is why pivoting matters.

## Worked example 1: a 3 × 3 system with pivoting
<!-- bite: af0ddde6-1439-4795-8082-21e43a033280 -->

**Formula.** Pivot, eliminate, back-substitute, as above.

**What we know:** $x + 2y - z = 2$, $3x - y + 2z = 7$, $2x + 3y + z = 11$. **What we want:** $x$, $y$, $z$.

**Put in the values.**

1. Column 1: the largest entry is 3 (row 2), so swap rows 1 and 2. Multipliers $1/3$ and $2/3$ give rows $(0,\ 7/3,\ -5/3 \mid -1/3)$ and $(0,\ 11/3,\ -1/3 \mid 19/3)$.
2. Column 2: compare $7/3$ and $11/3$; the larger is $11/3$, so swap those rows. Multiplier $(7/3)/(11/3) = 7/11$ leaves $(0,\ 0,\ -16/11 \mid -48/11)$.
3. Back-substitute: $z = (-48/11)/(-16/11) = \mathbf{3}$; $(11/3)y - (1/3)(3) = 19/3$ gives $y = \mathbf{2}$; $3x - 2 + 2(3) = 7$ gives $x = \mathbf{1}$.

**Check** in an equation you did not use last: $1 + 4 - 3 = 2$. ✓

## Seeing worked example 1
<!-- bite: ff4f75d2-9807-4d56-afdf-ec0982f1d724 -->

![Three augmented matrices. Start: rows (1, 2, −1 | 2), (3, −1, 2 | 7), (2, 3, 1 | 11), with the pivot 3 marked. After the first pivot: (3, −1, 2 | 7), (0, 7/3, −5/3 | −1/3), (0, 11/3, −1/3 | 19/3), with 11/3 marked as the next pivot. After the second: rows 2 and 3 swapped and the last row (0, 0, −16/11 | −48/11). Back-substitution gives z = 3, y = 2, x = 1.](../../images/geg412-04a-elimination.svg)

## Iterative methods: Jacobi and Gauss–Seidel
<!-- bite: 8ff4cd00-1f0a-4c79-b407-5214f6bea15a -->

For large sparse systems, elimination fills in zeros and costs about $n^3/3$ operations. Iterative methods instead solve each equation for its own diagonal unknown and repeat:

- **Jacobi:** $x_i^{(k+1)} = \Big(b_i - \sum_{j \ne i} a_{ij}\,x_j^{(k)}\Big)\Big/ a_{ii}$. Every new value uses only the **old** values, so all $n$ updates could be done at once.
- **Gauss–Seidel:** the same formula, but use each new value **as soon as it is computed**. It needs less storage and usually converges about twice as fast.

**Stopping:** when the largest change $\max_i |x_i^{(k+1)} - x_i^{(k)}|$ (or relative change) is below a tolerance, with a cap on the number of iterations. Start from zeros unless you have a better guess.

## Diagonal dominance
<!-- bite: 42ae252a-04de-466f-ac90-95f2c436b9e6 -->

Both methods are **guaranteed** to converge if $A$ is **strictly diagonally dominant**: in every row, the diagonal entry is bigger in size than the sum of the sizes of the others,

$|a_{ii}| > \sum_{j \ne i} |a_{ij}|$ for every $i$.

It is sufficient, not necessary: some other systems converge too, but without it there is no promise. So before iterating, **check each row**, and if a row fails, try **reordering the equations** (swapping rows, never changing the numbers) so that each equation's biggest coefficient lands on the diagonal.

## Worked example 2: Jacobi
<!-- bite: fe175fd2-cda1-40e0-85c3-098ea54904fe -->

**Formula.** $x = (6 + y - 2z)/10$, $y = (22 + x + z)/11$, $z = (-10 - 2x + y)/10$, each using only last sweep's values.

**What we know:** $10x - y + 2z = 6$, $-x + 11y - z = 22$, $2x - y + 10z = -10$; diagonally dominant ($10 > 3$, $11 > 2$, $10 > 3$). The exact solution is $(1, 2, -1)$. **What we want:** three Jacobi sweeps from $(0, 0, 0)$.

**Put in the values:**

| sweep | $x$ | $y$ | $z$ | largest error |
|---|---|---|---|---|
| 1 | 0.6 | 2.0 | $-1.0$ | 0.4 |
| 2 | 1.0 | 1.963636 | $-0.92$ | 0.08 |
| 3 | 0.980364 | 2.007273 | $-1.003636$ | 0.020 |

Sweep 2, for example: $x = (6 + 2 - 2(-1))/10 = 1.0$ and $z = (-10 - 1.2 + 2)/10 = -0.92$, both from sweep 1's values.

## Worked example 3: Gauss–Seidel on the same system
<!-- bite: 24f4088f-426e-4249-9b8d-291a5c192045 -->

**Formula.** The same three formulas, but each uses the newest values available.

**What we know:** the system of worked example 2. **What we want:** three Gauss–Seidel sweeps from $(0, 0, 0)$.

**Put in the values.** Sweep 1: $x = 6/10 = 0.6$; then $y = (22 + 0.6 + 0)/11 = 2.054545$ (uses the new $x$); then $z = (-10 - 1.2 + 2.054545)/10 = -0.914545$ (uses the new $x$ and $y$).

| sweep | $x$ | $y$ | $z$ | largest error |
|---|---|---|---|---|
| 1 | 0.6 | 2.054545 | $-0.914545$ | 0.4 |
| 2 | 0.988364 | 2.006711 | $-0.997002$ | 0.012 |
| 3 | 1.000071 | 2.000279 | $-0.999986$ | 0.00028 |

After three sweeps Gauss–Seidel's error is about 70 times smaller than Jacobi's.

## Seeing worked examples 2 and 3
<!-- bite: 63b603f6-8cf7-4072-9df0-3ae86f2a535a -->

![Largest error against sweep number on a log scale. Jacobi falls 0.4, 0.08, 0.020, 0.0047; Gauss–Seidel falls 0.4, 0.012, 0.00028, 0.000025, about two decimal places a sweep.](../../images/geg412-04a-iterations.svg)

## Worked example 4: reordering for dominance
<!-- bite: b7447891-850e-4e9a-b513-14ef3716bd4f -->

**Formula.** Swap equations so each row's largest coefficient is on the diagonal; check $|a_{ii}| > \sum_{j \ne i}|a_{ij}|$; then iterate.

**What we know:** $x + 6y - 2z = 2$, $7x - y + 2z = 19$, $x - 2y + 5z = 15$. **What we want:** a convergent ordering and three Gauss–Seidel sweeps.

**Put in the values.** As given, row 1 has $|1| < 6 + 2$: not dominant. Put the $7x$ equation first: rows $(7, -1, 2)$, $(1, 6, -2)$, $(1, -2, 5)$ give $7 > 3$, $6 > 3$, $5 > 3$. Iterating $x = (19 + y - 2z)/7$, $y = (2 - x + 2z)/6$, $z = (15 - x + 2y)/5$:

$(2.714286,\ -0.119048,\ 2.409524) \to (2.008844,\ 0.801700,\ 2.918912) \to (1.994839,\ 0.973831,\ 2.990565)$,

heading for the exact $(2, 1, 3)$.

## Seeing worked example 4
<!-- bite: a1ef8269-5f8a-4d87-83bb-6169e2bc6e61 -->

![Two coefficient tables. As given, the diagonal entries 1 and −1 are smaller than the rest of their rows (1 against 8, −1 against 9). After swapping the first two equations the diagonal is 7, 6, 5, each bigger than the rest of its row (3 in each case), and Gauss–Seidel converges to (2, 1, 3).](../../images/geg412-04a-dominance.svg)

## Your turn: one Jacobi sweep
<!-- bite: 1dda0a0a-bad7-4b8b-bd52-59c251991215 -->

Do one more Jacobi sweep on worked example 2's system, starting from sweep 3's values $(0.980364,\ 2.007273,\ -1.003636)$.

<details><summary>Check</summary>

$x = (6 + 2.007273 + 2.007273)/10 = 1.001455$; $y = (22 + 0.980364 - 1.003636)/11 = 1.997884$; $z = (-10 - 1.960727 + 2.007273)/10 = -0.995345$. Largest error now 0.0047.

</details>

## Common pitfalls
<!-- bite: c6a54d81-9fc0-4ee8-aa23-6c750611d962 -->

1. **Pivoting on the first non-zero entry** instead of the largest one. "Partial pivoting" means the largest size in the column, below the diagonal.
2. **Forgetting to swap the right-hand side** with its row in the augmented matrix.
3. **Mixing Jacobi and Gauss–Seidel** in one sweep: in Jacobi every value comes from the previous sweep.
4. **Iterating a system that is not diagonally dominant** without reordering it first.
5. **Changing coefficients to get dominance.** You may swap equations; you may not alter them (other than adding valid combinations).

## Check your understanding
<!-- bite: 818cd601-06a2-48ba-8a8c-234012f202b5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8dd85f39-8959-49e8-bdea-7e25b79dec39" -->
   In partial pivoting, which entry becomes the pivot for column $k$?

   - [ ] The first non-zero entry in the column
   - [x] The entry of largest size on or below the diagonal in that column
   - [ ] The largest entry anywhere in the matrix
   - [ ] The diagonal entry, always

   <details><summary>Answer</summary>

   Partial pivoting searches column $k$ from row $k$ down and swaps the largest-size entry up. Searching the whole remaining matrix is complete pivoting.

   </details>

2. <!-- q: mcq id="07d745c9-fc6d-4de8-908f-d59cc68eea46" -->
   Is the matrix with rows $(4, 1, 2)$, $(1, 5, 3)$, $(2, 1, 6)$ strictly diagonally dominant?

   - [x] Yes
   - [ ] No, row 1 fails
   - [ ] No, row 2 fails
   - [ ] It cannot be decided without iterating

   <details><summary>Answer</summary>

   Check each row: $4 > 1 + 2$, $5 > 1 + 3$, $6 > 2 + 1$. Every row passes, so it is strictly diagonally dominant.

   </details>

3. <!-- q: exact id="7a93c744-7110-409c-bb73-e7228ddfaed7" answer="2.054545" sigfigs="7" -->
   In worked example 3, what is $y$ after the first Gauss–Seidel sweep?

   <details><summary>Answer</summary>

   $y = (22 + 0.6 + 0)/11 = 2.054545$, using the new $x = 0.6$.

   </details>

4. <!-- q: mcq id="8a1a33f9-6218-4a4c-be72-dd5518c4cf68" -->
   Why does Gauss–Seidel usually converge faster than Jacobi?

   - [x] It uses each updated value straight away within the same sweep
   - [ ] It pivots on the largest entry
   - [ ] It starts from a better guess
   - [ ] It solves the system exactly after $n$ sweeps

   <details><summary>Answer</summary>

   Newer values are closer to the solution, so using them immediately speeds convergence.

   </details>

5. <!-- q: open id="173d13f0-9e98-4b26-aa1f-8f5bdc0b348e" -->
   Give two reasons for pivoting in Gaussian elimination.

   <details><summary>Answer</summary>

   It avoids dividing by a zero pivot, and by keeping all multipliers at most 1 in size it stops rounding errors being magnified by small pivots.

   </details>

## Before moving on
<!-- bite: 04b00ff3-0d78-4105-8709-5f0ff2e895fd -->

You can solve a 3 × 3 system by elimination with pivoting, and iterate a dominant system with Jacobi or Gauss–Seidel. **Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-1|09 — Eigenvalues 1: the Power Method and the QR Algorithm]].

## Related
<!-- bite: de313d92-6de8-4826-b459-f8871c3a6329 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|Linear Systems 1]]: LU, pivoting and Cholesky
- [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|Linear Systems 2]]: conditioning, sparse and iterative solvers
- [[mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank|GEG 412 question bank]]: the truss Gauss–Seidel question and the pivoting question
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 717d5e76-c9c6-47c7-9dbe-5f4307ecd0fa -->

**Level:** Intermediate. **Covers:** the augmented-matrix method with partial pivoting and back-substitution, the Jacobi and Gauss–Seidel iterations, diagonal dominance, and reordering. **Sources:** the GEG 412 (formerly GEG 402) past papers, which examine these every year, and standard numerical-analysis texts.
