---
id: dde8cb96-0d4e-4800-8082-ed9c23b2c78c
---

# The Binomial Theorem 1: Whole-Number Powers

**You can open $(a + b)^{10}$ in one line, without multiplying ten brackets.**

## Before you start
<!-- bite: 1d95f288-8cd6-4c5a-b88a-4fe43de89987 -->

- You can open brackets such as $(x + 3)(x + 4)$: [[mathematics/01-core/00-foundations/03-algebraic-manipulation|Algebraic Manipulation]].
- You know that $x^2 \times x^3 = x^5$ and $(2x)^3 = 8x^3$: [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]].

**What you will be able to do after this lesson:**

1. Expand a bracket raised to a power with Pascal's triangle.
2. Find $\binom nr$ with factorials.
3. Find one term of an expansion without writing the others.
4. Work out a power such as $1.02^5$ without a calculator.

## What the binomial theorem is
<!-- bite: d17d15d8-bb57-4a5c-a2f4-42209b7bdca4 -->

You know that $(a + b)^2 = a^2 + 2ab + b^2$. What about $(a + b)^3$, or $(a + b)^{10}$? You could multiply bracket after bracket, but you would be there till evening.

A **binomial** is two terms joined by $+$ or $-$, such as $a + b$ or $2x - 3$. ("Bi" means two, as in bicycle.) To **expand** it is to open the brackets and write everything out as a sum. The binomial theorem tells you every term of that sum straight away.

Here is the first one worth knowing:

$$(a + b)^3 = a^3 + 3a^2b + 3ab^2 + b^3$$

Look at the powers. $a$ goes down: 3, 2, 1, 0. $b$ goes up: 0, 1, 2, 3. In every term the two powers add up to 3. So the powers are easy, and the only hard part is the numbers in front: 1, 3, 3, 1.

## Think of it like this
<!-- bite: 1957f648-53dd-4d8e-965c-65d0cfb7bc86 -->

Three friends stand in a line, and each must hold up one card, $a$ or $b$. That is what $(a + b)(a + b)(a + b)$ is. From each bracket you pick one letter, and you multiply the letters you picked.

![The eight ways to pick one letter from each of three brackets. aaa is 1 way. aab, aba and baa are 3 ways. abb, bab and bba are 3 ways. bbb is 1 way.](../../../images/binom-pick.svg)

Picking $a$, $a$, $b$ gives $a^2b$. So does $a$, $b$, $a$, and so does $b$, $a$, $a$. That is 3 ways, so the term is $3a^2b$. **The number in front counts the ways to pick.**

**Where the picture stops matching.** Friends hold up one line of cards at a time. The expansion adds up all the lines they could possibly make, all at once.

## Pascal's triangle
<!-- bite: 4ab78c84-cbc8-4505-a21f-a1a83261f854 -->

The numbers in front are called **coefficients**. For small powers, you can get them from a triangle.

![Pascal's triangle, from n = 0 to n = 6. Every row starts and ends with 1, and each other number is the sum of the two above it. The 3 and 3 in row 3 make the 6 in row 4.](../../../images/binom-pascal.svg)

1. Every row starts and ends with 1.
2. Every other number is the sum of the two numbers just above it. The two circled 3s make the circled 6.

Row $n$ gives the coefficients of $(a + b)^n$. Count the top 1 as row 0. So the row for $(a + b)^4$ is 1, 4, 6, 4, 1. It is named after Blaise Pascal, a French mathematician, but people in China, India and Persia had it long before him.

## Worked example 1: the plain case
<!-- bite: 7579cffd-01c7-40af-b7ef-cf02d7d47098 -->

**Expand $(x + 2)^4$.**

Row 4 is 1, 4, 6, 4, 1. The first part, $x$, goes down from 4. The second part, 2, goes up from 0.

$$\begin{aligned}
(a + b)^4 &= a^4 + 4a^3b + 6a^2b^2 + 4ab^3 + b^4 &&\text{put } a = x \text{ and } b = 2 \text{ in} \\
(x + 2)^4 &= x^4 + 4x^3(2) + 6x^2(2)^2 + 4x(2)^3 + (2)^4 &&\text{work out the powers of 2} \\
&= x^4 + 4x^3(2) + 6x^2(4) + 4x(8) + 16 &&\text{multiply} \\
&= \mathbf{x^4 + 8x^3 + 24x^2 + 32x + 16}
\end{aligned}$$

**Check** with $x = 1$: $(1 + 2)^4 = 81$, and $1 + 8 + 24 + 32 + 16 = 81$ ✓.

![Bars for the coefficients 1, 8, 24, 32 and 16.](../../../images/binom-ex1.svg)

Putting $x = 1$ in both sides is the fastest check there is.

## Worked example 2: a minus sign and a number on x
<!-- bite: d58c4689-d5d7-43ab-b228-0addf8c3445f -->

**Expand $(2x - 3)^4$.**

Here $a = 2x$ and $b = -3$. Keep both in brackets, because the power is on all of it.

$$\begin{aligned}
(a + b)^4 &= a^4 + 4a^3b + 6a^2b^2 + 4ab^3 + b^4 &&\text{put the values in} \\
(2x - 3)^4 &= (2x)^4 + 4(2x)^3(-3) + 6(2x)^2(-3)^2 + 4(2x)(-3)^3 + (-3)^4 &&\text{work out the powers} \\
&= 16x^4 + 4(8x^3)(-3) + 6(4x^2)(9) + 4(2x)(-27) + 81 &&\text{multiply} \\
&= \mathbf{16x^4 - 96x^3 + 216x^2 - 216x + 81}
\end{aligned}$$

**Check** with $x = 1$: $(2 - 3)^4 = 1$, and $16 - 96 + 216 - 216 + 81 = 1$ ✓.

![Bars for the coefficients 16, −96, 216, −216 and 81. They go up, down, up, down, up.](../../../images/binom-ex2.svg)

When $b$ is negative the signs take turns: $+, -, +, -, +$.

## Worked example 3: x at the bottom
<!-- bite: bfa67eb8-6b7e-4360-b0a6-6387b28d5ad4 -->

**Expand $\left(x + \dfrac1x\right)^5$.**

Row 5 is 1, 5, 10, 10, 5, 1. Here $a = x$ and $b = \dfrac1x$.

$$\begin{aligned}
(a + b)^5 &= a^5 + 5a^4b + 10a^3b^2 + 10a^2b^3 + 5ab^4 + b^5 &&\text{put the values in} \\
\left(x + \frac1x\right)^5 &= x^5 + \frac{5x^4}{x} + \frac{10x^3}{x^2} + \frac{10x^2}{x^3} + \frac{5x}{x^4} + \frac{1}{x^5} &&\text{cancel the } x\text{s} \\
&= \mathbf{x^5 + 5x^3 + 10x + \frac{10}{x} + \frac{5}{x^3} + \frac{1}{x^5}}
\end{aligned}$$

**Check** with $x = 1$: $2^5 = 32$, and $1 + 5 + 10 + 10 + 5 + 1 = 32$ ✓.

![Bars for the coefficients 1, 5, 10, 10, 5, 1 of x⁵, x³, x, 1/x, 1/x³ and 1/x⁵.](../../../images/binom-ex3.svg)

The power of $x$ drops by 2 each time, because one $x$ leaves the top and one more goes to the bottom.

## Coefficients without the triangle
<!-- bite: 541fe031-0325-4207-a3f4-819af42684c1 -->

For $(a + b)^{20}$ you don't want to draw 20 rows. Remember that the coefficient counts the ways to pick. If you pick $b$ from $r$ of the $n$ brackets, the number of ways is written $\binom nr$ and read "$n$ choose $r$".

First, a small tool. $n!$ is read "$n$ **factorial**". It means multiply all the whole numbers from 1 to $n$: $4! = 4 \times 3 \times 2 \times 1 = 24$. And $0! = 1$.

## Working out n choose r
<!-- bite: 22b86114-d13d-45a4-816b-fa46807112f1 -->

> **$\dbinom nr = \dfrac{n!}{r!\,(n - r)!}$ is the number of ways to choose $r$ things out of $n$.**

$$\begin{aligned}
\binom nr &= \frac{n!}{r!\,(n - r)!} &&\text{put } n = 4 \text{ and } r = 2 \text{ in} \\
\binom42 &= \frac{4!}{2! \times 2!} &&\text{work out the factorials} \\
&= \frac{24}{2 \times 2} &&\text{multiply, then divide} \\
&= 6
\end{aligned}$$

![The six ways to choose b from 2 brackets out of 4: bbaa, baba, baab, abba, abab and aabb.](../../../images/binom-choose.svg)

That is the 6 in the middle of row 4. On a calculator, use the **nCr** button. In books you will also see $^nC_r$, and it means the same thing.

## The theorem
<!-- bite: 31b81abd-2af1-4780-9000-1775059c000e -->

> **Binomial theorem: for any whole number $n \ge 0$, $(a + b)^n = a^n + \dbinom n1 a^{n-1}b + \dbinom n2 a^{n-2}b^2 + \cdots + b^n = \displaystyle\sum_{r=0}^{n}\binom nr a^{n-r}b^r$.**

Take a deep breath, it's only what you have been doing since Worked example 1. The sign $\sum$ (say "sigma") means "add up all of these". Under it, $r = 0$ says start with $r = 0$, and the $n$ on top says stop at $r = n$.

- $\binom nr$ is the number from the triangle.
- $a^{n-r}$ is the first part, with its power going down.
- $b^r$ is the second part, with its power going up.

There are $n + 1$ terms, because $r$ starts from 0 and not from 1.

## What each row adds up to
<!-- bite: 9ba8b31d-d4df-4429-8257-c1c7e71e5623 -->

![Pascal's triangle with the total of each row: 1, 2, 4, 8, 16 and 32.](../../../images/binom-rows.svg)

Put $a = 1$ and $b = 1$ in the theorem. The left side is $(1 + 1)^n = 2^n$, and the right side is just the coefficients added up. So you get a free fact: every row of the triangle adds up to $2^n$.

## The general term
<!-- bite: 2ce0cd3d-07b4-445c-8f1f-8c2a0f09ad60 -->

Most exam questions want just one term. So don't write them all. Take one piece out of the sum:

> **The general term of $(a + b)^n$ is $T_{r+1} = \dbinom nr a^{n-r}b^r$.**

It is called $T_{r+1}$ and not $T_r$ because $r$ starts at 0. So $r = 0$ gives the first term, $r = 1$ gives the second, and so on.

![One term of (2 + x)⁸ is 56 · 2³ · x⁵. 56 is how many ways, 8 choose 5. 2³ is the first part to the power 8 − 5. x⁵ is the second part to the power r = 5.](../../../images/binom-term.svg)

## Finding one term
<!-- bite: ed11353a-c26f-4351-ad82-e78fe0d7fdbc -->

To find one term, there are three steps:

1. Write the general term.
2. Find the $r$ that gives the power you want.
3. Put that $r$ in.

## Worked example 4: one coefficient
<!-- bite: 2cb7da15-d118-4738-ab5b-b46319142f85 -->

**Find the coefficient of $x^5$ in $(2 + x)^8$.**

What we know: $a = 2$, $b = x$, $n = 8$.

$$\begin{aligned}
T_{r+1} &= \binom nr a^{n-r}b^r &&\text{put the values in} \\
&= \binom8r 2^{8-r}x^r &&\text{we want } x^5 \text{, so put } r = 5 \\
&= \binom85 2^3x^5 &&\tbinom85 = 56 \text{ and } 2^3 = 8 \\
&= 56 \times 8 \times x^5 &&\text{multiply} \\
&= 448x^5
\end{aligned}$$

The coefficient is $\mathbf{448}$.

To find $\binom85$ by hand: $\dfrac{8!}{5!\,3!} = \dfrac{8 \times 7 \times 6}{3 \times 2 \times 1} = \dfrac{336}{6} = 56$. The $5!$ cancels most of the $8!$.

![Bars for all nine coefficients of (2 + x)⁸. The one for x⁵ is 448.](../../../images/binom-ex4.svg)

## Worked example 5: the term with no x
<!-- bite: 0be7faab-89c2-4121-8c3d-58d3bd5a6ddb -->

**Find the term independent of $x$ in $\left(x^2 + \dfrac2x\right)^6$.**

"Independent of $x$" means the term with no $x$ in it, just a number. Here $a = x^2$, $b = \dfrac2x$ and $n = 6$.

$$\begin{aligned}
T_{r+1} &= \binom nr a^{n-r}b^r &&\text{put the values in} \\
&= \binom6r (x^2)^{6-r}\left(\frac2x\right)^r &&\text{open the powers} \\
&= \binom6r x^{12-2r} \times \frac{2^r}{x^r} &&\text{put the } x\text{s together} \\
&= \binom6r 2^r x^{12-3r}
\end{aligned}$$

No $x$ means that the power of $x$ is 0:

$$\begin{aligned}
12 - 3r &= 0 &&\text{add } 3r \text{ to both sides} \\
12 &= 3r &&\text{divide both sides by 3} \\
4 &= r
\end{aligned}$$

$$\begin{aligned}
T_5 &= \binom64 2^4 &&\tbinom64 = 15 \text{ and } 2^4 = 16 \\
&= 15 \times 16 &&\text{multiply} \\
&= \mathbf{240}
\end{aligned}$$

![Bars for the seven coefficients of (x² + 2/x)⁶. The term with no x is 240.](../../../images/binom-ex5.svg)

If $r$ comes out as a fraction, there is no such term.

## Worked example 6: find the unknown number
<!-- bite: 555aa978-6184-48c4-920c-2a384d9bd9dd -->

**In $(1 + ax)^6$, the coefficient of $x^2$ is 60. Find $a$.**

The first part is 1, the second part is $ax$, and $n = 6$. For $x^2$ we need $r = 2$.

$$\begin{aligned}
T_3 &= \binom62 (1)^4(ax)^2 &&\tbinom62 = 15 \text{, and open the power} \\
&= 15a^2x^2
\end{aligned}$$

So the coefficient is $15a^2$, and we are told that it is 60:

$$\begin{aligned}
15a^2 &= 60 &&\text{divide both sides by 15} \\
a^2 &= 4 &&\text{take the square root of both sides} \\
a &= \mathbf{\pm2}
\end{aligned}$$

![Bars for the coefficients of (1 + 2x)⁶: 1, 12, 60, 160, 240, 192, 64. The one for x² is 60.](../../../images/binom-ex6.svg)

Both work, because squaring hides the sign.

## Worked example 7: the middle term
<!-- bite: 23f78db3-82bf-45f9-9316-e8ce547fa0cf -->

**Find the middle term of $(x - 2y)^6$.**

There are $6 + 1 = 7$ terms, so the middle one is the 4th. $T_{r+1} = T_4$ means $r = 3$. Here $a = x$ and $b = -2y$.

$$\begin{aligned}
T_{r+1} &= \binom nr a^{n-r}b^r &&\text{put the values in} \\
T_4 &= \binom63 x^3(-2y)^3 &&\tbinom63 = 20 \text{ and } (-2)^3 = -8 \\
&= 20 \times x^3 \times (-8y^3) &&\text{multiply} \\
&= \mathbf{-160x^3y^3}
\end{aligned}$$

![Bars for the coefficients of (x − 2y)⁶: 1, −12, 60, −160, 240, −192, 64. The middle one is −160.](../../../images/binom-ex7.svg)

If $n$ is even there is one middle term. If $n$ is odd, there is an even number of terms, so there are two in the middle.

## Worked example 8: a power without a calculator
<!-- bite: 6583fe3c-e6be-418a-868c-311485b8c894 -->

**₦1,000,000 grows by 2% a year for 5 years. Use the first four terms of an expansion to find what it becomes.**

Each year the money is multiplied by 1.02, so we need $1.02^5 = (1 + 0.02)^5$.

$$\begin{aligned}
(a + b)^5 &= a^5 + 5a^4b + 10a^3b^2 + 10a^2b^3 + \cdots &&\text{put } a = 1 \text{ and } b = 0.02 \text{ in} \\
(1 + 0.02)^5 &\approx 1 + 5(0.02) + 10(0.02)^2 + 10(0.02)^3 &&\text{work out the powers} \\
&= 1 + 5(0.02) + 10(0.0004) + 10(0.000008) &&\text{multiply} \\
&= 1 + 0.1 + 0.004 + 0.00008 &&\text{add} \\
&= \mathbf{1.10408}
\end{aligned}$$

So the money becomes about $1.10408 \times 1{,}000{,}000 = \mathbf{₦1{,}104{,}080}$. The exact answer is ₦1,104,081, so we are ₦1 away.

![The four pieces: 1, then 0.1, then 0.004, then 0.00008. Each is much smaller than the one before.](../../../images/binom-ex8.svg)

The pieces shrink very fast because 0.02 is small. That is why you can stop early.

## The binomial theorem on one page
<!-- bite: d853ae68-6040-4d45-b854-cf1b5d2281f0 -->

1. **Whole expansion, small $n$:** take the row from Pascal's triangle. First part's power goes down from $n$, second part's power goes up from 0.
2. **One term:** $T_{r+1} = \dbinom nr a^{n-r}b^r$. Find $r$ from the power you want, then put it in.
3. **By hand:** $\dbinom nr = \dfrac{n!}{r!\,(n - r)!}$. Shortcut: $\dbinom nr = \dbinom n{n-r}$, so $\dbinom85 = \dbinom83$.
4. **No $x$ in the term:** set the total power of $x$ equal to 0.
5. **Check:** put $x = 1$ in both sides.

**Traps:**

- The 4th term is $r = 3$, not $r = 4$.
- $(2x)^3$ is $8x^3$, not $2x^3$.
- With a minus sign, $b$ is negative: $b = -3$, so $b^2 = +9$ and $b^3 = -27$.
- "The term" includes the $x$. "The coefficient" is only the number, with its sign.

## Check your understanding
<!-- bite: 210b6300-1a0d-4c9c-a266-605729d5499f -->

1. <!-- q: exact id="33845f43" answer="8" -->
   How many terms are there in the expansion of $(x + y)^7$?

   <details><summary>Answer</summary>

   One more than the power: $7 + 1 = \mathbf{8}$, because $r$ runs from 0 to 7.

   </details>

2. <!-- q: mcq id="fd0412ec" -->
   One row of Pascal's triangle is 1, 6, 15, 20, 15, 6, 1. What are the next row's first four numbers?

   - [ ] 1, 7, 15, 35
   - [x] 1, 7, 21, 35
   - [ ] 1, 6, 21, 35
   - [ ] 1, 7, 22, 35

   <details><summary>Answer</summary>

   Start with 1, then add neighbours: $1 + 6 = 7$, $6 + 15 = 21$, $15 + 20 = 35$.

   </details>

3. <!-- q: open id="ab5f4935" -->
   In the expansion of $(a + b)^4$, why is the number in front of $a^3b$ equal to 4?

   <details><summary>Answer</summary>

   To get $a^3b$ you pick $b$ from one bracket and $a$ from the other three. There are 4 brackets that the $b$ could come from, so there are 4 ways.

   </details>

4. <!-- q: mcq id="4a57aaf8" -->
   Which value of $r$ gives the 6th term of $(a + b)^{12}$?

   - [ ] 4
   - [x] 5
   - [ ] 6
   - [ ] 7

   <details><summary>Answer</summary>

   The general term is $T_{r+1}$. So $r + 1 = 6$, which gives $r = 5$.

   </details>

## Check your understanding: worked problems
<!-- bite: 680a520d-a628-43d6-a25a-0a27f3436cb8 -->

1. <!-- q: open id="65808bbb" -->
   Expand $(1 + 3x)^4$.

   <details><summary>Answer</summary>

   Row 4 is 1, 4, 6, 4, 1, with $a = 1$ and $b = 3x$.

   $$\begin{aligned}
   (1 + 3x)^4 &= 1 + 4(3x) + 6(3x)^2 + 4(3x)^3 + (3x)^4 &&\text{work out the powers} \\
   &= 1 + 4(3x) + 6(9x^2) + 4(27x^3) + 81x^4 &&\text{multiply} \\
   &= \mathbf{1 + 12x + 54x^2 + 108x^3 + 81x^4}
   \end{aligned}$$

   Check with $x = 1$: $4^4 = 256$, and $1 + 12 + 54 + 108 + 81 = 256$ ✓.

   </details>

2. <!-- q: exact id="2580cbd1" answer="-280" -->
   Find the coefficient of $x^3$ in $(1 - 2x)^7$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T_{r+1} &= \binom nr a^{n-r}b^r &&\text{put the values in, with } r = 3 \\
   T_4 &= \binom73 (1)^4(-2x)^3 &&\tbinom73 = 35 \text{ and } (-2)^3 = -8 \\
   &= 35 \times (-8x^3) &&\text{multiply} \\
   &= -280x^3
   \end{aligned}$$

   The coefficient is $\mathbf{-280}$.

   </details>

3. <!-- q: exact id="99a4b601" answer="84" -->
   Find the term independent of $x$ in $\left(x + \dfrac{1}{x^2}\right)^9$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T_{r+1} &= \binom nr a^{n-r}b^r &&\text{put the values in} \\
   &= \binom9r x^{9-r} \times \frac{1}{x^{2r}} &&\text{put the } x\text{s together} \\
   &= \binom9r x^{9-3r}
   \end{aligned}$$

   No $x$ means $9 - 3r = 0$, so $r = 3$. The term is $\binom93 = \dfrac{9 \times 8 \times 7}{3 \times 2 \times 1} = \dfrac{504}{6} = \mathbf{84}$.

   </details>

4. <!-- q: exact id="c2eaaa86" answer="3" -->
   In $(1 + kx)^5$, $k$ is positive and the coefficient of $x^2$ is 90. Find $k$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \binom52 k^2 &= 90 &&\tbinom52 = 10 \\
   10k^2 &= 90 &&\text{divide both sides by 10} \\
   k^2 &= 9 &&\text{take the positive square root} \\
   k &= \mathbf{3}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="7d16f47f" answer="0.94148" accept="0.9415" -->
   Use the first four terms of $(1 - 0.01)^6$ to estimate $0.99^6$. Give all the decimal places you get.

   <details><summary>Answer</summary>

   Row 6 starts 1, 6, 15, 20. Here $a = 1$ and $b = -0.01$.

   $$\begin{aligned}
   0.99^6 &\approx 1 + 6(-0.01) + 15(-0.01)^2 + 20(-0.01)^3 &&\text{work out the powers} \\
   &= 1 + 6(-0.01) + 15(0.0001) + 20(-0.000001) &&\text{multiply} \\
   &= 1 - 0.06 + 0.0015 - 0.00002 &&\text{add} \\
   &= \mathbf{0.94148}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 405d9f84-61c2-4a0a-8a10-7d4757f65ccc -->

1. <!-- card: id="3126a665" --> State the general term of $(a + b)^n$.

   <details><summary>Answer</summary>

   $T_{r+1} = \dbinom nr a^{n-r}b^r$

   </details>

2. <!-- card: id="07926d3b" --> What is $\binom nr$ in factorials?

   <details><summary>Answer</summary>

   $\dfrac{n!}{r!\,(n - r)!}$

   </details>

3. <!-- card: id="a90bd031" --> How do you make the next row of Pascal's triangle?

   <details><summary>Answer</summary>

   Start and end with 1. Every other number is the sum of the two above it.

   </details>

4. <!-- card: id="3134c7e8" --> What does "the term independent of $x$" mean?

   <details><summary>Answer</summary>

   The term where the power of $x$ is 0, so it is just a number.

   </details>

5. <!-- card: id="e47a8528" --> What do the numbers in row $n$ of Pascal's triangle add up to?

   <details><summary>Answer</summary>

   $2^n$

   </details>

## Before moving on
<!-- bite: 9af4219f-f495-4670-be72-31ec45e48673 -->

You are done when you can, with the lesson closed:

- [ ] Write the first six rows of Pascal's triangle.
- [ ] Expand $(2x - 3)^4$ and check it with $x = 1$.
- [ ] Find the coefficient of $x^5$ in $(2 + x)^8$.
- [ ] Say why the coefficients count ways to pick.

So far the power was always a whole number, because you can't have half a bracket. But can you expand $\sqrt{1 + x}$, which is $(1 + x)^{1/2}$? You can, and something strange happens: the terms never stop. **Next:** [[mathematics/01-core/02-algebra/09-binomial-theorem/02-the-binomial-theorem-2|The Binomial Theorem 2: Any Power]].

## Related
<!-- bite: 9532f0f3-3e5b-4b4d-8c59-d6ed64ec3685 -->

- [[mathematics/02-discrete-math/06-combinatorics-and-counting|Combinatorics and Counting]]: more about choosing, and when order matters
- [[mathematics/01-core/01-numbers/06-complex-numbers/02-de-moivres-theorem-and-roots-of-unity|De Moivre's Theorem and Roots of Unity]]: where the expansion gives formulas for $\cos 3\theta$ and $\sin 3\theta$

## About this lesson
<!-- bite: 19e244b1-dd7f-48ee-82a2-d51eb62da22e -->

**Level:** Foundation. Part 1 of 2 on the binomial theorem. **Covers:** Pascal's triangle, factorials and $\binom nr$, the theorem for whole-number powers, the general term, and estimating a power. Every answer is checked, and every picture drawn, by `scripts/diagrams/algebra_100.py`.
