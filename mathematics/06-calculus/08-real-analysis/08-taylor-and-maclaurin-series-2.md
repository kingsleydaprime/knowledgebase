---
id: ec90b26f-0a7a-4d53-af9c-6e0de962881b
---

# Taylor and Maclaurin Series 2: Any Point, and the Error

**A Taylor series copies a function at any point you choose, and Taylor's theorem tells you how far off the copy can be.**

## Before you start
<!-- bite: 11ceb756-d734-4dc2-a1c3-93e6e78d9710 -->

- You can build a Maclaurin series: [[mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1|Taylor and Maclaurin Series 1]].
- You know the mean value theorem: [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|The Mean Value Theorems]].

**What you will be able to do after this lesson:**

1. Write the Taylor series of a function about any point.
2. Choose a good point for an estimate.
3. Say how big the error can be when you stop early.

## What a Taylor series is
<!-- bite: bcb4d593-a09e-422d-9a0f-3c3c0e08d9e0 -->

A Maclaurin series is a photo taken at $x = 0$: sharp there, and blurred far away. So if you care about what happens near $x = 4$, stand at 4 and take the photo there.

> **The Taylor series of $f$ about $x = a$ is $f(a) + f'(a)(x - a) + \dfrac{f''(a)}{2!}(x - a)^2 + \dfrac{f'''(a)}{3!}(x - a)^3 + \cdots$**

Only two things have changed. The derivatives are taken at $a$, not at 0. And $x$ has become $x - a$, which is how far you have walked from $a$. Put $a = 0$ in, and you get the Maclaurin series back.

## Written with a step
<!-- bite: 81cb21db-5a40-41ee-93d6-9494e532205d -->

You can also write it with the step $h = x - a$, which is how far you move away from $a$:

$$f(a + h) = f(a) + hf'(a) + \frac{h^2}{2!}f''(a) + \cdots$$

![Two copies of ln x, one made at 1 and one made at 5. Each one is good near its own point and poor near the other.](../../images/tay-move.svg)

## How to find one
<!-- bite: 7a5d3560-65fc-4564-87d0-230c744c9650 -->

1. Write down $f$, $f'$, $f''$ and as many more as you need.
2. Put $x = a$ into each one.
3. Divide by $0!$, $1!$, $2!$, $3!$ and so on.
4. Multiply by the powers of $(x - a)$, and add.

**Leave $(x - a)$ in its bracket.** Don't open it. The bracket is what makes the terms small near $a$.

## Worked example 1: ln x, at last
<!-- bite: 2fc2a157-17f5-453b-a950-a7f2f08804c8 -->

**Find the Taylor series of $\ln x$ about $x = 1$, up to $(x - 1)^3$.**

| | derivative | at 1 |
| :--- | :--- | :--- |
| $f$ | $\ln x$ | 0 |
| $f'$ | $x^{-1}$ | 1 |
| $f''$ | $-x^{-2}$ | $-1$ |
| $f'''$ | $2x^{-3}$ | 2 |

$$\begin{aligned}
f(x) &= f(a) + f'(a)(x - a) + \frac{f''(a)}{2!}(x - a)^2 + \frac{f'''(a)}{3!}(x - a)^3 + \cdots &&\text{put } a = 1 \text{ in} \\
\ln x &= 0 + (x - 1) - \frac{1}{2}(x - 1)^2 + \frac26(x - 1)^3 - \cdots &&\text{simplify} \\
&= \mathbf{(x - 1) - \frac{(x - 1)^2}{2} + \frac{(x - 1)^3}{3} - \cdots}
\end{aligned}$$

![ln x, its tangent at 1, and the copy up to (x − 1)³.](../../images/tay-ex9.svg)

## Worked example 2: one over x
<!-- bite: 6fd5e9ae-9b52-4c7d-b85b-15a03a3cccf0 -->

**Find the Taylor series of $\dfrac1x$ about $x = 2$, up to $(x - 2)^3$.**

| | derivative | at 2 | divided by the factorial |
| :--- | :--- | :--- | :--- |
| $f$ | $x^{-1}$ | $\frac12$ | $\frac12$ |
| $f'$ | $-x^{-2}$ | $-\frac14$ | $-\frac14$ |
| $f''$ | $2x^{-3}$ | $\frac14$ | $\frac18$ |
| $f'''$ | $-6x^{-4}$ | $-\frac38$ | $-\frac{1}{16}$ |

$$\frac1x = \mathbf{\frac12 - \frac14(x - 2) + \frac18(x - 2)^2 - \frac{1}{16}(x - 2)^3 + \cdots}$$

Each coefficient is the last one times $-\frac12$. A pattern like that is a good sign that you made no mistake.

![1/x, its tangent at 2, and the copy up to (x − 2)³.](../../images/tay-ex10.svg)

## Worked example 3: a square root by hand
<!-- bite: a57a5e57-cd9a-408a-86d3-e3cd8600d94a -->

**Use a Taylor series about $x = 4$, up to $(x - 4)^2$, to estimate $\sqrt{4.2}$.**

Why 4? Because it is close to 4.2, and we know its square root exactly.

| | derivative | at 4 |
| :--- | :--- | :--- |
| $f$ | $x^{1/2}$ | 2 |
| $f'$ | $\frac12x^{-1/2}$ | $\frac14$ |
| $f''$ | $-\frac14x^{-3/2}$ | $-\frac{1}{32}$ |

$$\begin{aligned}
\sqrt x &\approx 2 + \frac14(x - 4) - \frac{1}{64}(x - 4)^2 &&\text{put } x = 4.2 \text{ in} \\
\sqrt{4.2} &\approx 2 + \frac{0.2}{4} - \frac{0.04}{64} &&\text{divide} \\
&= 2 + 0.05 - 0.000625 &&\text{add} \\
&= \mathbf{2.049375}
\end{aligned}$$

The calculator gives 2.049390. The first 4 decimal places agree.

![√x, its tangent at 4, and the copy with three terms.](../../images/tay-ex11.svg)

## Worked example 4: sin 32° from sin 30°
<!-- bite: a27e8c36-f515-4f10-976f-cd7b02e59ec0 -->

**Use a Taylor series about 30°, up to the squared term, to estimate $\sin 32°$.**

Work in radians: $a = \dfrac\pi6$ and the step is $h = 2° = \dfrac{\pi}{90} = 0.0349$. At $a$, $\sin a = \dfrac12$ and $\cos a = \dfrac{\sqrt3}{2} = 0.8660$.

$$\begin{aligned}
f(a + h) &\approx f(a) + hf'(a) + \frac{h^2}{2!}f''(a) &&\text{put } f = \sin \text{ in} \\
\sin(a + h) &\approx \sin a + h\cos a - \frac{h^2}{2}\sin a &&\text{put the values in} \\
\sin 32° &\approx 0.5 + 0.0349(0.8660) - \frac{0.0349^2}{2}(0.5) &&\text{multiply} \\
&= 0.5 + 0.0302 - 0.0003 &&\text{add} \\
&= \mathbf{0.5299}
\end{aligned}$$

The calculator gives 0.5299 too.

![sin x near 30°, with its tangent and the copy with three terms.](../../images/tay-ex12.svg)

## How far off can you be?
<!-- bite: 1ede7ff5-51d0-4b6e-8e01-08e87f9a4340 -->

If you stop after a few terms, something is left over. It is called the **remainder**, and there is a formula for it.

> **Taylor's theorem: if you stop at the term in $(x - a)^n$, the remainder is $R_n = \dfrac{f^{(n+1)}(c)}{(n + 1)!}(x - a)^{n+1}$ for some $c$ between $a$ and $x$.**

It is just the next term of the series, with one change: the derivative is taken at a mystery point $c$, not at $a$.

You never find $c$. You ask: what is the biggest that $f^{(n+1)}$ can be between $a$ and $x$? Put that number in, and the real error can't be bigger. That number is called a **bound**.

With $n = 0$ the theorem says $f(x) = f(a) + f'(c)(x - a)$. Do you recognise it? That is the mean value theorem.

## Worked example 5: a bound for the error
<!-- bite: fe8d8a26-66bc-4f52-aa4f-e51e2a6ff8ac -->

**The series of $e^x$ up to $x^3$ is used to estimate $\sqrt e = e^{0.5}$. Find the estimate, and a bound for the error.**

$$\begin{aligned}
e^x &\approx 1 + x + \frac{x^2}{2} + \frac{x^3}{6} &&\text{put } x = 0.5 \text{ in} \\
e^{0.5} &\approx 1 + 0.5 + 0.125 + 0.0208 &&\text{add} \\
&= \mathbf{1.6458}
\end{aligned}$$

Now the error, with $n = 3$ and $a = 0$. The fourth derivative is $e^c$, with $c$ between 0 and 0.5. Since $e < 4$, $e^{0.5} < \sqrt4 = 2$.

$$\begin{aligned}
|R_3| &= \frac{e^c}{4!}(0.5)^4 &&\text{put 2 in for } e^c \text{, which is bigger} \\
&< \frac{2}{24} \times 0.0625 &&\text{multiply} \\
&= \mathbf{0.0052}
\end{aligned}$$

The true value is 1.6487, so the real error is 0.0029. It is inside the bound ✓.

![eˣ and its copy with four terms. At 0.5 you can't see the gap. At 2.4 it is wide.](../../images/tay-error.svg)

## Worked example 6: how many terms?
<!-- bite: eec04de5-9586-4ffa-893d-3eba7dd084ef -->

**How many terms of the series do you need to find $e$ with an error below 0.0005?**

Put $x = 1$ in the series of $e^x$. If you stop at $\dfrac{1}{n!}$, the remainder is $\dfrac{e^c}{(n + 1)!}$ with $c$ between 0 and 1. So $e^c$ is below 3.

$$\begin{aligned}
|R_n| &< \frac{3}{(n + 1)!} &&\text{try } n + 1 = 7 \\
\frac{3}{7!} &= 0.00060 &&\text{too big, so try } n + 1 = 8 \\
\frac{3}{8!} &= 0.00007
\end{aligned}$$

That is small enough. So $n = 7$, and the terms go from $\frac{1}{0!}$ to $\frac{1}{7!}$: that is $\mathbf{8}$ terms. They add up to 2.7183, which is right to 4 decimal places.

![Bars for 3 divided by 1!, 2! and so on. Only the bar for 8! is below the line at 0.0005.](../../images/tay-bound.svg)

## Worked example 7: when is sin x = x good enough?
<!-- bite: 016d5b79-fe55-4e20-869c-f229deafb61f -->

**Engineers write $\sin x \approx x$ for small angles. Find a bound for the error when $x$ is up to 0.3 radians (about 17°).**

The series of $\sin x$ has no $x^2$ term, so $x$ is already the copy up to $x^2$, and $n = 2$. The third derivative is $-\cos c$, and a cosine is never bigger than 1 in size.

$$\begin{aligned}
|R_2| &= \frac{|\cos c|}{3!}x^3 &&\text{put 1 in for } |\cos c| \text{, and } x = 0.3 \\
&\le \frac{0.027}{6} &&\text{divide} \\
&= \mathbf{0.0045}
\end{aligned}$$

The true gap is $0.3 - 0.2955 = 0.0045$, so the bound is almost exact. That is why the shortcut is safe for a pendulum with a small swing.

![The line x and the curve sin x. At 0.3 the gap is below 0.0045.](../../images/tay-ex15.svg)

## Taylor on one page
<!-- bite: c5936b8e-67e3-4a11-9e28-fb2fbf92aa43 -->

1. **Series about $a$:** $f(a) + f'(a)(x - a) + \dfrac{f''(a)}{2!}(x - a)^2 + \cdots$
2. **Choose $a$** close to the $x$ you want, where you know $f(a)$ exactly.
3. **The remainder** is the next term, with the derivative taken at $c$.
4. **To bound it,** put in the biggest size that derivative can have.

**Common traps:**

- Leaving the derivatives as functions of $x$. Put $a$ in first.
- Forgetting the factorials.
- Using degrees. With sine and cosine, the step must be in radians.

## Check your understanding
<!-- bite: 4e164d5d-5e94-4463-9293-44c18b98e85a -->

1. <!-- q: mcq id="3bc325a1" -->
   You want to estimate $\sqrt{26}$ with a Taylor series. Which $a$ is best?

   - [ ] $a = 0$
   - [ ] $a = 16$
   - [x] $a = 25$
   - [ ] $a = 26$

   <details><summary>Answer</summary>

   25 is close to 26, and its root is exactly 5. You can't use 26, because its root is what you are looking for. And at 0, the slope of $\sqrt x$ doesn't exist.

   </details>

2. <!-- q: mcq id="bd69a32a" -->
   What is a Maclaurin series?

   - [x] A Taylor series with $a = 0$
   - [ ] A Taylor series with only one term
   - [ ] A Taylor series with no error
   - [ ] A Taylor series for $\ln x$

   <details><summary>Answer</summary>

   Put $a = 0$ into the Taylor series, and $(x - a)$ becomes $x$.

   </details>

3. <!-- q: open id="5c3c249c" -->
   In the remainder $\dfrac{f^{(n+1)}(c)}{(n + 1)!}(x - a)^{n+1}$, we don't know $c$. So how can the formula be useful?

   <details><summary>Answer</summary>

   We know that $c$ is between $a$ and $x$. So we put in the biggest size that $f^{(n+1)}$ can have there. The real error can't be bigger than the result.

   </details>

4. <!-- q: gap id="850e777f" answers="x - 3|(x - 3)|x-3|(x-3)" -->
   A Taylor series about $x = 3$ is written in powers of ___.

   <details><summary>Answer</summary>

   $x - 3$, the distance that you have walked from 3.

   </details>

## Check your understanding: worked problems
<!-- bite: 27fe0848-fa3e-4698-94b0-448865da1e8a -->

1. <!-- q: mcq id="372b8616" -->
   What is the Taylor series of $\dfrac1x$ about $x = 1$, up to the squared term?

   - [ ] $1 + (x - 1) + (x - 1)^2$
   - [x] $1 - (x - 1) + (x - 1)^2$
   - [ ] $1 - (x - 1) + 2(x - 1)^2$
   - [ ] $1 - x + x^2$

   <details><summary>Answer</summary>

   $f(1) = 1$, $f'(1) = -1$ and $f''(1) = 2$.

   $$\begin{aligned}
   f(x) &\approx f(a) + f'(a)(x - a) + \frac{f''(a)}{2!}(x - a)^2 &&\text{put the values in} \\
   \frac1x &\approx 1 - (x - 1) + \frac22(x - 1)^2 &&\text{simplify} \\
   &= \mathbf{1 - (x - 1) + (x - 1)^2}
   \end{aligned}$$

   </details>

2. <!-- q: open id="209da0be" -->
   Find the Taylor series of $\sqrt x$ about $x = 9$, up to $(x - 9)^2$.

   <details><summary>Answer</summary>

   $f(9) = 3$. $f'(x) = \frac12x^{-1/2}$, so $f'(9) = \frac16$. $f''(x) = -\frac14x^{-3/2}$, so $f''(9) = -\frac{1}{108}$.

   $$\begin{aligned}
   f(x) &\approx f(a) + f'(a)(x - a) + \frac{f''(a)}{2!}(x - a)^2 &&\text{put the values in} \\
   \sqrt x &\approx \mathbf{3 + \frac16(x - 9) - \frac{1}{216}(x - 9)^2}
   \end{aligned}$$

   </details>

3. <!-- q: open id="c1c6425a" -->
   Write $x^3 + 2x + 1$ in powers of $(x - 1)$.

   <details><summary>Answer</summary>

   $f(1) = 4$. $f'(x) = 3x^2 + 2$, so $f'(1) = 5$. $f''(x) = 6x$, so $f''(1) = 6$. $f'''(x) = 6$. Every later derivative is 0, so the series stops by itself.

   $$\begin{aligned}
   f(x) &= 4 + 5(x - 1) + \frac{6}{2!}(x - 1)^2 + \frac{6}{3!}(x - 1)^3 &&\text{simplify} \\
   &= \mathbf{4 + 5(x - 1) + 3(x - 1)^2 + (x - 1)^3}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="f516d4cd" answer="0.0208333" sigfigs="2" accept="1/48" -->
   $\sin 0.5$ is replaced by 0.5. Use the remainder $\dfrac{x^3}{3!}$ to find a bound for the error.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   |R_2| &\le \frac{x^3}{3!} &&\text{put } x = 0.5 \text{ in} \\
   &= \frac{0.125}{6} &&\text{divide} \\
   &= \mathbf{0.0208}
   \end{aligned}$$

   </details>

5. <!-- q: open id="2c4cc9e0" -->
   Find the Taylor series of $e^x$ about $x = 1$, up to $(x - 1)^2$.

   <details><summary>Answer</summary>

   Every derivative of $e^x$ is $e^x$, and at 1 each one is $e$.

   $$\begin{aligned}
   f(x) &\approx f(a) + f'(a)(x - a) + \frac{f''(a)}{2!}(x - a)^2 &&\text{put the values in} \\
   e^x &\approx \mathbf{e + e(x - 1) + \frac e2(x - 1)^2}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: cb4438c0-3bc8-4b27-b77e-fc74273db0ab -->

1. <!-- card: id="412d231f" --> What is the Taylor series of $f$ about $a$?

   <details><summary>Answer</summary>

   $f(a) + f'(a)(x - a) + \dfrac{f''(a)}{2!}(x - a)^2 + \cdots$

   </details>

2. <!-- card: id="f14d47ca" --> How do you choose $a$ for an estimate?

   <details><summary>Answer</summary>

   Close to the $x$ you want, at a place where you know $f(a)$ exactly.

   </details>

3. <!-- card: id="b3de788d" --> What is the remainder after the term in $(x - a)^n$?

   <details><summary>Answer</summary>

   $R_n = \dfrac{f^{(n+1)}(c)}{(n + 1)!}(x - a)^{n+1}$, for some $c$ between $a$ and $x$.

   </details>

4. <!-- card: id="3f822354" --> What does Taylor's theorem say when $n = 0$?

   <details><summary>Answer</summary>

   $f(x) = f(a) + f'(c)(x - a)$, which is the mean value theorem.

   </details>

## Before moving on
<!-- bite: 2939dfff-14d6-4bd9-8620-d30a61b2627a -->

You are done when you can, with the lesson closed:

- [ ] Find the series of $\ln x$ about 1.
- [ ] Estimate $\sqrt{4.2}$ without a calculator.
- [ ] Write the remainder, and use it to bound the error in $\sin 0.3 \approx 0.3$.

Every function so far had one input, so one slope at each point was enough. But the price of a trip depends on the distance and on the fuel price, both at once. What is its slope then? **Next:** [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]].

## Related
<!-- bite: 3f038973-6d59-4058-9571-3911e702fc79 -->

- [[mathematics/06-calculus/02-calculus-1/09-mean-value-theorems/01-mean-value-theorems|The Mean Value Theorems]]: Taylor's theorem with $n = 0$
- [[mathematics/06-calculus/09-complex-analysis/09-taylor-and-laurent-series|Taylor and Laurent Series]]: the same idea for complex numbers

## About this lesson
<!-- bite: 8cace7f7-0aba-4575-8458-12e3a0a5d3fa -->

**Level:** Intermediate. Part 2 of 2 on Taylor and Maclaurin series. **Covers:** the Taylor series about any point, choosing the point for an estimate, Taylor's theorem with the remainder in Lagrange's form, bounding the error, and how many terms you need. Every answer is checked, and every picture drawn, by `scripts/diagrams/calculus_117.py`.
