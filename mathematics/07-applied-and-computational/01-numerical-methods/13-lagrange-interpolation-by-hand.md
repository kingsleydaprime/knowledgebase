---
id: 6685064f-ca0d-412a-ad55-f2acfd1bae47
---

# Lagrange Interpolation by Hand

**Lagrange interpolation builds the one polynomial that passes exactly through a set of data points, as a weighted sum of the data values.**

## Before you start
<!-- bite: efbf2c02-d13b-4e73-8607-f6c99f15cc70 -->

You should have read [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|Interpolation and Approximation 1]] and [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2|12]].

After this lesson you will be able to:

1. compute the Lagrange weights $L_k(x)$ for 2, 3 or 4 points and check that they add to 1;
2. evaluate the interpolating polynomial at a point;
3. bound the interpolation error with the $f^{(n+1)}$ term;
4. state the method's practical weaknesses, which the Newton forms fix.

## What Lagrange interpolation is
<!-- bite: e1c82924-144e-4d51-b277-fd20b00b18d6 -->

[[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|Interpolation and Approximation 1]] and [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2|12]] explained the ideas, Runge's phenomenon and splines. A table gives $\ln 2$ and $\ln 3$; what is $\ln 2.4$? Fit a curve through the points you have and read the value off it.

Given $n + 1$ points $(x_0, f_0), \dots, (x_n, f_n)$ with distinct $x_k$, there is exactly one polynomial $P_n$ of degree at most $n$ that passes through all of them: $P_n(x_k) = f_k$. That is the **exact-fit** criterion (a least-squares fit, by contrast, only passes near the points).

**Interpolation** estimates $f$ inside the range of the data; using the polynomial outside the range is **extrapolation** (forecasting), which is far less reliable.

## The Lagrange formula
<!-- bite: b14cdd59-3986-4649-9d46-7bb079f5963c -->

$P_n(x) = \sum_{k=0}^{n} L_k(x)\,f_k$, with weights $L_k(x) = \prod_{j \ne k} \dfrac{x - x_j}{x_k - x_j}$.

Each $L_k$ is a polynomial of degree $n$ that equals 1 at $x_k$ and 0 at every other node, which is why $P_n(x_k) = f_k$. At any $x$ the weights **add to 1**: a free check on your arithmetic.

For two points this is ordinary linear interpolation: $P_1(x) = \dfrac{x_1 - x}{x_1 - x_0}f_0 + \dfrac{x - x_0}{x_1 - x_0}f_1$.

## Think of it like this
<!-- bite: 7c5a783f-ee50-4a56-9311-a591797606b0 -->

Think of the data points as judges scoring a contestant at $x$. Each judge's score is a data value $f_k$, and each judge's vote carries a weight $L_k(x)$. The weights always total 1, like shares of 100%. When $x$ sits exactly on a node, that node's judge gets all the weight and the others get none, so the curve passes through every point.

Where it stops matching: a judge's share can never be negative, but a Lagrange weight can (−0.12 in worked example 1). That is the polynomial bending, and it is why far-off points can pull the answer the wrong way.

## Worked example 1: linear and quadratic
<!-- bite: d881bd5b-cc79-4a7a-a322-6be7ae80bd75 -->

**Formula.** $P_n(x) = \sum L_k(x) f_k$.

**What we know:** $\ln 2 = 0.6931$, $\ln 3 = 1.0986$, $\ln 4 = 1.3863$. **What we want:** $\ln 2.4$ by linear and by quadratic interpolation.

**Put in the values.**

- **Linear** (2, 3): $L_0 = (3 - 2.4)/(3 - 2) = 0.6$, $L_1 = 0.4$, so $P_1 = 0.6(0.6931) + 0.4(1.0986) = \mathbf{0.8553}$.
- **Quadratic** (2, 3, 4): $L_0 = \dfrac{(2.4 - 3)(2.4 - 4)}{(2 - 3)(2 - 4)} = 0.48$, $L_1 = \dfrac{(2.4 - 2)(2.4 - 4)}{(3 - 2)(3 - 4)} = 0.64$, $L_2 = \dfrac{(2.4 - 2)(2.4 - 3)}{(4 - 2)(4 - 3)} = -0.12$. Sum $= 1$ ✓. $P_2 = 0.48(0.6931) + 0.64(1.0986) - 0.12(1.3863) = \mathbf{0.8694}$.

The true value is 0.8755: errors 0.0202 and 0.0060.

## Worked example 2: a cubic
<!-- bite: 454dfa5d-edec-4de8-b52e-4d8c43330ad6 -->

**Formula.** As above, with four nodes.

**What we know:** add $\ln 5 = 1.6094$. **What we want:** $\ln 2.4$ from 2, 3, 4, 5.

**Put in the values:**

- $L_0 = \dfrac{(-0.6)(-1.6)(-2.6)}{(-1)(-2)(-3)} = 0.416$
- $L_1 = \dfrac{(0.4)(-1.6)(-2.6)}{(1)(-1)(-2)} = 0.832$
- $L_2 = \dfrac{(0.4)(-0.6)(-2.6)}{(2)(1)(-1)} = -0.312$
- $L_3 = \dfrac{(0.4)(-0.6)(-1.6)}{(3)(2)(1)} = 0.064$

Sum $= 1$ ✓. $P_3(2.4) = 0.416(0.6931) + 0.832(1.0986) - 0.312(1.3863) + 0.064(1.6094) = \mathbf{0.8728}$, error 0.0026. Each added point helps, here because the far points carry small weights.

## Seeing worked examples 1 and 2
<!-- bite: a55ed291-35c3-436b-bec8-d6aae15e7054 -->

![The curve ln x with the linear interpolant through 2 and 3, the quadratic through 2, 3, 4, and the cubic through 2, 3, 4, 5. At x = 2.4 they give 0.8553, 0.8694 and 0.8728 against the true 0.8755.](../../images/geg412-08a-ln.svg)

## Worked example 3: unequally spaced data
<!-- bite: 1520f3ef-2683-4dfa-a746-3be146b4cc14 -->

**Formula.** As above; Lagrange does not need equal spacing.

**What we know:** a car's distance from a start line is 0, 45, 85 and 160 m at $t = 0, 3, 5, 8$ s. **What we want:** its distance at $t = 6$ s.

**Put in the values:**

$L_0 = \dfrac{(6 - 3)(6 - 5)(6 - 8)}{(0 - 3)(0 - 5)(0 - 8)} = \dfrac{-6}{-120} = 0.05$, $L_1 = \dfrac{(6)(1)(-2)}{(3)(-2)(-5)} = -0.4$, $L_2 = \dfrac{(6)(3)(-2)}{(5)(2)(-3)} = 1.2$, $L_3 = \dfrac{(6)(3)(1)}{(8)(5)(3)} = 0.15$.

Sum $= 1$ ✓. $s(6) = 0.05(0) - 0.4(45) + 1.2(85) + 0.15(160) = -18 + 102 + 24 = \mathbf{108}$ m.

## Seeing worked example 3
<!-- bite: 92703f9d-00d1-40ad-8777-585a2cd358c6 -->

![The car data, 0, 45, 85 and 160 m at t = 0, 3, 5 and 8 s, with the Lagrange cubic through all four points; at t = 6 s it gives 108 m.](../../images/geg412-08a-car.svg)

![The Lagrange weights as bars. For ln at 2.4 from 2, 3, 4, 5 they are 0.416, 0.832, −0.312, 0.064. For the car at t = 6 from 0, 3, 5, 8 they are 0.05, −0.4, 1.2, 0.15. Each set adds to 1; the nodes nearest the point carry the biggest weights.](../../images/geg412-08a-weights.svg)

## The error term
<!-- bite: 1142f4f9-b40f-4435-8ca0-1c037f57e0ca -->

If $f$ has $n + 1$ derivatives, then for some $\xi$ between the smallest and largest of $x, x_0, \dots, x_n$,

$f(x) - P_n(x) = \dfrac{f^{(n+1)}(\xi)}{(n + 1)!}\,(x - x_0)(x - x_1)\cdots(x - x_n)$.

You never know $\xi$, so **bound** it: replace $|f^{(n+1)}(\xi)|$ by its largest value on the interval. The product $\prod (x - x_k)$ is small near the middle of the nodes and grows fast towards and beyond the ends, which is why interpolating near the centre of the data is safer.

## Worked example 4: bounding the error
<!-- bite: 8085f643-e1ee-4a52-80c8-f1e70ee1bfd8 -->

**Formula.** $|f(x) - P_n(x)| \le \dfrac{\max|f^{(n+1)}|}{(n + 1)!}\,\big|\prod (x - x_k)\big|$.

**What we know:** $f = \ln x$, so $f'' = -1/x^2$ and $f''' = 2/x^3$. **What we want:** error bounds for the linear and quadratic estimates of $\ln 2.4$.

**Put in the values.**

- Linear on $[2, 3]$: $\max|f''| = 1/4$ (at $x = 2$). Bound $= \tfrac{1/4}{2}\,|(0.4)(-0.6)| = \mathbf{0.030}$. Actual error 0.0202 ✓.
- Quadratic on $[2, 4]$: $\max|f'''| = 2/8 = 1/4$. Bound $= \tfrac{1/4}{6}\,|(0.4)(-0.6)(-1.6)| = \mathbf{0.016}$. Actual 0.0060 ✓.

## Seeing worked example 4
<!-- bite: 11c2bcdd-1022-4312-9d44-be74560cd72c -->

![The error of linear interpolation of ln x between 2 and 3. The bound, one eighth of |(x − 2)(x − 3)|, is a dashed arch peaking at 0.031 in the middle and 0.030 at x = 2.4; the actual error is a lower solid arch, 0.0202 at x = 2.4.](../../images/geg412-08a-error.svg)

## The weaknesses of Lagrange's form
<!-- bite: 2324ef0e-f1f2-4b6b-8baf-bdf8c4a462b0 -->

1. **A new point means starting again.** Every weight changes when a node is added.
2. **A new $x$ means starting again.** The weights depend on $x$, so each new interpolation point needs a fresh set.
3. **No built-in error estimate.** You must bound $f^{(n+1)}$ separately, which needs a formula for $f$.
4. **Awkward to program** compared with nested forms.

Newton's divided-difference form, the subject of the next lesson, fixes the first and third: adding a node adds one term, and the next term estimates the error.

## Your turn: square roots
<!-- bite: 8392ef8d-769e-4ce4-b9fe-019d07434760 -->

Use the three points $(1, 1)$, $(4, 2)$ and $(9, 3)$ from $\sqrt{x}$ to estimate $\sqrt 5$. Check that your weights add to 1.

<details><summary>Check</summary>

$L_0 = \dfrac{(5 - 4)(5 - 9)}{(1 - 4)(1 - 9)} = -\tfrac{4}{24} = -0.1667$, $L_1 = \dfrac{(5 - 1)(5 - 9)}{(4 - 1)(4 - 9)} = \tfrac{16}{15} = 1.0667$, $L_2 = \dfrac{(4)(1)}{(8)(5)} = 0.1$. Sum $= 1$ ✓. $P_2(5) = -0.1667 + 2.1333 + 0.3 = \mathbf{2.2667}$; the true $\sqrt 5 = 2.2361$.

</details>

## Common pitfalls
<!-- bite: 4fdcddce-b184-47ba-ba97-a64629dc9fa2 -->

1. **Including the $j = k$ factor** in $L_k$, which divides by zero.
2. **Sign slips** in the denominators: $(x_k - x_j)$, node minus node.
3. **Skipping the sum-to-1 check.** It catches most arithmetic errors.
4. **Extrapolating** far outside the nodes and trusting the result.
5. **Using many equally spaced points** on a wiggly function: Runge's phenomenon (see [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|12]]).

## Check your understanding
<!-- bite: febd5d19-e781-45c4-b054-0d6ff387aec1 -->

Try each one before you open the answer.

1. <!-- q: exact id="ab907f54-b68b-4f27-b9b3-33532971fbf3" answer="0.8553" sigfigs="4" -->
   Linear interpolation between $\ln 2 = 0.6931$ and $\ln 3 = 1.0986$ gives what at 2.4?

   <details><summary>Answer</summary>

   $0.6(0.6931) + 0.4(1.0986) = 0.8553$.

   </details>

2. <!-- q: mcq id="e7de683d-e9ad-47ed-a6f3-f173e958d7e9" -->
   At any $x$, what do the Lagrange weights $L_0(x), \dots, L_n(x)$ add up to?

   - [ ] 0
   - [x] 1
   - [ ] $n$
   - [ ] It depends on $x$

   <details><summary>Answer</summary>

   Interpolating the constant function 1 gives exactly 1, so $\sum L_k(x) = 1$ for every $x$.

   </details>

3. <!-- q: exact id="1741f679-ed03-4dca-9d13-c51655401d24" answer="108" sigfigs="3" -->
   In worked example 3, what distance does the cubic give at $t = 6$ s?

   <details><summary>Answer</summary>

   $-0.4(45) + 1.2(85) + 0.15(160) = 108$ m.

   </details>

4. <!-- q: mcq id="21ea9c06-9df5-4283-8c04-8765a34d31fa" -->
   Which is **not** a weakness of the Lagrange form?

   - [ ] Adding a node changes every weight
   - [ ] A new interpolation point needs new weights
   - [x] It needs equally spaced nodes
   - [ ] It gives no built-in estimate of the error

   <details><summary>Answer</summary>

   Lagrange works with any distinct nodes, equally spaced or not.

   </details>

5. <!-- q: open id="bbd582f3-4f7a-4c7f-8052-ccd04209bb0e" -->
   Why is the interpolation error usually smallest near the middle of the nodes?

   <details><summary>Answer</summary>

   The error contains the product $(x - x_0)\cdots(x - x_n)$, which stays small when $x$ is among the nodes and grows quickly towards the ends and beyond them.

   </details>

## Before moving on
<!-- bite: cc891925-65da-446d-981e-66283b34cd4d -->

You can build Lagrange weights, evaluate the polynomial, and bound its error. **Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|14 — Newton's Divided-Difference Interpolation]].

## Related
<!-- bite: ed8c61a4-7532-4765-ad9a-80578f838a43 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|Interpolation and Approximation 1]]: Runge and Chebyshev nodes
- [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2|Interpolation and Approximation 2]]: splines and least squares
- [[mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank|GEG 412 question bank]]: Lagrange questions from the past papers
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 5ff24fea-da20-4a00-a94f-ce207b8eb544 -->

**Level:** Intermediate. **Covers:** the exact-fit criterion, Lagrange weights for 2 to 4 points, the error term and its bound, and the form's weaknesses. **Sources:** the GEG 412 (formerly GEG 402) lecture notes on interpolation and the course's past papers.
