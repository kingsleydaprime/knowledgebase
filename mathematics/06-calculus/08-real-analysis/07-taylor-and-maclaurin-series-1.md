---
id: f2b1aa50-8122-41f6-b192-8ae4d7bd0add
---

# Taylor and Maclaurin Series 1: Copying a Function at 0

**If you know every derivative of a function at 0, you can usually write the function as a polynomial that never ends.**

## Before you start
<!-- bite: a9bb7395-5bec-4ffd-a3c9-d8aca2dfca60 -->

- You can differentiate more than once: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- You know what a power series is and where it works: [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]] and [[mathematics/06-calculus/08-real-analysis/06-power-series-2|Power Series 2]].

**What you will be able to do after this lesson:**

1. Build the Maclaurin series of a function from its derivatives at 0.
2. Know the series for $e^x$, $\sin x$, $\cos x$ and $\ln(1 + x)$.
3. Get new series from those four without differentiating again.
4. Use a series to find a limit and to estimate a value.

## What a Maclaurin series is
<!-- bite: f007065b-71cb-4b17-9033-026f333dd493 -->

How does a calculator know $\sin 20°$? It can only add, subtract, multiply and divide. So it needs a polynomial that behaves like $\sin x$.

Which polynomial? One that copies the function at $x = 0$: the same height, the same slope, the same bend, and so on, for as many derivatives as you like.

> **The Maclaurin series of $f$ is $f(0) + f'(0)x + \dfrac{f''(0)}{2!}x^2 + \dfrac{f'''(0)}{3!}x^3 + \cdots$**

It looks like a lot of dashes. But each term is only "one more derivative at 0, divided by a factorial, times one more power of $x$". Remember that $3! = 3 \times 2 \times 1$.

## Watch the copy get better
<!-- bite: f2dc692b-a9a4-4614-baa1-74d4fad24448 -->

Here is $e^x$ with three copies. Each copy matches one thing more than the last.

![Three copies of eˣ at 0. The first matches the height, the second also matches the slope, and the third also matches the bend.](../../images/tay-match.svg)

## Think of it like this
<!-- bite: 16216b86-a225-40b4-84db-f135f3fb1c7f -->

You are describing a road to someone on the phone, standing at one spot. "I'm 1 m above the sea." That's the height. "It climbs 1 m for every metre." That's the slope. "And it's getting steeper." That's the bend. The more you say about your own spot, the further along they can draw the road.

**Where the picture stops matching.** For some functions, the drawing is good only near you, however much you say. You will meet one in worked example 4.

## Where the factorials come from
<!-- bite: f9c9ba34-1473-4de0-aa81-8d4d632d9225 -->

Suppose that $f(x) = a_0 + a_1x + a_2x^2 + a_3x^3 + \cdots$. Put $x = 0$ in, and everything after $a_0$ dies, so $a_0 = f(0)$. Now differentiate, and put 0 in again:

- $f'(x) = a_1 + 2a_2x + 3a_3x^2 + \cdots$, so $f'(0) = a_1$.
- $f''(x) = 2a_2 + 3 \times 2a_3x + \cdots$, so $f''(0) = 2a_2$.
- $f'''(x) = 3 \times 2 \times 1\,a_3 + \cdots$, so $f'''(0) = 3!\,a_3$.

Each time you differentiate, the power comes down and multiplies. After $n$ times, it has made $n!$. So $a_n = \dfrac{f^{(n)}(0)}{n!}$, where $f^{(n)}$ means "$f$ differentiated $n$ times".

## Worked example 1: the easiest one
<!-- bite: 29356a1d-d833-4507-8fbd-3184c85a3577 -->

**Find the Maclaurin series of $e^x$.**

$e^x$ is its own derivative, so every derivative is $e^x$, and every one of them is $e^0 = 1$ at 0.

$$\begin{aligned}
f(x) &= f(0) + f'(0)x + \frac{f''(0)}{2!}x^2 + \frac{f'''(0)}{3!}x^3 + \cdots &&\text{put 1 in for every derivative} \\
e^x &= \mathbf{1 + x + \frac{x^2}{2!} + \frac{x^3}{3!} + \frac{x^4}{4!} + \cdots}
\end{aligned}$$

![eˣ with three copies. The copy with two terms is a line. With four terms it stays on the curve for much longer.](../../images/tay-ex1.svg)

## Worked example 2: a wave from powers
<!-- bite: 669dd840-657a-4e8e-8862-7793c78659d9 -->

**Find the Maclaurin series of $\sin x$ up to $x^5$.**

| | derivative | at 0 |
| :--- | :--- | :--- |
| $f$ | $\sin x$ | 0 |
| $f'$ | $\cos x$ | 1 |
| $f''$ | $-\sin x$ | 0 |
| $f'''$ | $-\cos x$ | $-1$ |
| $f^{(4)}$ | $\sin x$ | 0 |
| $f^{(5)}$ | $\cos x$ | 1 |

Put them in. The zeros remove every even power:

$$\sin x = \mathbf{x - \frac{x^3}{3!} + \frac{x^5}{5!} - \cdots}$$

Here $x$ must be in **radians**, because $\cos x$ is the derivative of $\sin x$ only in radians.

![The sine wave and three copies: x, then up to x³, then up to x⁵. Each one stays on the wave for longer.](../../images/tay-ex2.svg)

## Worked example 3: the other wave
<!-- bite: d66dc9f9-98b7-4056-93f4-8730b6edc72a -->

**Find the Maclaurin series of $\cos x$ up to $x^4$.**

We could make another table. But $\cos x$ is the derivative of $\sin x$, so differentiate the series term by term:

$$\begin{aligned}
\sin x &= x - \frac{x^3}{3!} + \frac{x^5}{5!} - \cdots &&\text{differentiate both sides} \\
\cos x &= 1 - \frac{3x^2}{3!} + \frac{5x^4}{5!} - \cdots &&\text{cancel: } \tfrac{3}{3!} = \tfrac{1}{2!} \text{ and } \tfrac{5}{5!} = \tfrac{1}{4!} \\
\cos x &= \mathbf{1 - \frac{x^2}{2!} + \frac{x^4}{4!} - \cdots}
\end{aligned}$$

Sine has the odd powers, and cosine has the even ones.

![The cosine wave and two copies: up to x² and up to x⁴.](../../images/tay-ex3.svg)

## Worked example 4: one that gives up
<!-- bite: 210aa308-af0d-4335-8eed-3ae215c9c74a -->

**Find the Maclaurin series of $\ln(1 + x)$ up to $x^4$.** (Why not $\ln x$? Because $\ln 0$ doesn't exist.)

| | derivative | at 0 |
| :--- | :--- | :--- |
| $f$ | $\ln(1 + x)$ | 0 |
| $f'$ | $(1 + x)^{-1}$ | 1 |
| $f''$ | $-(1 + x)^{-2}$ | $-1$ |
| $f'''$ | $2(1 + x)^{-3}$ | 2 |
| $f^{(4)}$ | $-6(1 + x)^{-4}$ | $-6$ |

$$\begin{aligned}
\ln(1 + x) &= 0 + x - \frac{1}{2!}x^2 + \frac{2}{3!}x^3 - \frac{6}{4!}x^4 + \cdots &&\text{simplify each fraction} \\
&= \mathbf{x - \frac{x^2}{2} + \frac{x^3}{3} - \frac{x^4}{4} + \cdots}
\end{aligned}$$

No factorials are left. That matters: the terms shrink slowly, and the series works only for $-1 < x \le 1$. After 1, the copy falls away from the curve.

![ln(1 + x) with its copies. After x = 1, the copy up to x⁴ turns down and leaves the curve.](../../images/tay-ex4.svg)

## The four to know by heart
<!-- bite: 585f6303-51cf-4151-82e6-9a5ca14adce1 -->

| Function | Series | Works for |
| :--- | :--- | :--- |
| $e^x$ | $1 + x + \dfrac{x^2}{2!} + \dfrac{x^3}{3!} + \cdots$ | every $x$ |
| $\sin x$ | $x - \dfrac{x^3}{3!} + \dfrac{x^5}{5!} - \cdots$ | every $x$ |
| $\cos x$ | $1 - \dfrac{x^2}{2!} + \dfrac{x^4}{4!} - \cdots$ | every $x$ |
| $\ln(1 + x)$ | $x - \dfrac{x^2}{2} + \dfrac{x^3}{3} - \cdots$ | $-1 < x \le 1$ |

The last column comes from the ratio test, as in [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]]. With these four you can build most of the series that you will ever be asked for.

## Worked example 5: put something in for x
<!-- bite: e856b1fb-7bbb-4b70-8a83-89afcd4ebcee -->

**Find the series of $e^{-2x}$ up to $x^3$.**

$$\begin{aligned}
e^u &= 1 + u + \frac{u^2}{2!} + \frac{u^3}{3!} + \cdots &&\text{put } u = -2x \text{ in} \\
e^{-2x} &= 1 + (-2x) + \frac{(-2x)^2}{2} + \frac{(-2x)^3}{6} + \cdots &&\text{open the brackets} \\
&= 1 - 2x + \frac{4x^2}{2} - \frac{8x^3}{6} + \cdots &&\text{simplify each fraction} \\
&= \mathbf{1 - 2x + 2x^2 - \frac43x^3 + \cdots}
\end{aligned}$$

Keep $-2x$ in brackets, so that the minus sign gets the power too.

![e to the −2x and its copy up to x³. Near 0 they are the same curve.](../../images/tay-ex5.svg)

## Worked example 6: multiply two series
<!-- bite: 05528006-d1e5-41d1-bcfb-8ec6db4a4bd9 -->

**Find the series of $e^x\sin x$ up to $x^3$.**

Write enough terms of each, and multiply. Leave out anything above $x^3$.

$$\begin{aligned}
e^x\sin x &= \left(1 + x + \frac{x^2}{2} + \cdots\right)\left(x - \frac{x^3}{6} + \cdots\right) &&\text{open the brackets, up to } x^3 \\
&= x - \frac{x^3}{6} + x^2 + \frac{x^3}{2} + \cdots &&\text{put the } x^3 \text{ terms together} \\
&= \mathbf{x + x^2 + \frac{x^3}{3} + \cdots}
\end{aligned}$$

![eˣ sin x and its copy up to x³. They stay together from about −1 to 1.](../../images/tay-ex6.svg)

## Worked example 7: a limit without L'Hôpital
<!-- bite: 4bf65b2e-c6e5-45fc-a427-48fa893f1359 -->

**Find $\displaystyle\lim_{x \to 0}\frac{x - \sin x}{x^3}$.**

$$\begin{aligned}
\frac{x - \sin x}{x^3} &= \frac{x - \left(x - \frac{x^3}{6} + \frac{x^5}{120} - \cdots\right)}{x^3} &&\text{open the bracket: the } x \text{ cancels} \\
&= \frac{\frac{x^3}{6} - \frac{x^5}{120} + \cdots}{x^3} &&\text{divide every term by } x^3 \\
&= \frac16 - \frac{x^2}{120} + \cdots &&\text{let } x \to 0 \\
&\to \mathbf{\frac16}
\end{aligned}$$

L'Hôpital's rule gives the same answer, but you would have to use it three times.

![The line x and the curve sin x drift apart. The gap between them is close to x³/6.](../../images/tay-ex7.svg)

## Worked example 8: be the calculator
<!-- bite: cfcf44d2-9db8-4124-a3f5-1c80c24facef -->

**Use the series up to $x^4$ to estimate $\cos 0.2$ to 5 decimal places.**

$$\begin{aligned}
\cos x &\approx 1 - \frac{x^2}{2} + \frac{x^4}{24} &&\text{put } x = 0.2 \text{ in} \\
\cos 0.2 &\approx 1 - \frac{0.04}{2} + \frac{0.0016}{24} &&\text{divide} \\
&= 1 - 0.02 + 0.0000667 &&\text{add} \\
&= \mathbf{0.98007}
\end{aligned}$$

A calculator in radian mode gives the same 5 decimal places.

![cos x and 1 − x²/2. At x = 0.2 you can't see a gap between them.](../../images/tay-ex8.svg)

## Check your understanding
<!-- bite: 7eed5494-ada5-4a14-aca4-57f854409134 -->

1. <!-- q: mcq id="374281e0" -->
   What is the coefficient of $x^4$ in the Maclaurin series of $f$?

   - [ ] $f^{(4)}(0)$
   - [ ] $\dfrac{f^{(4)}(0)}{4}$
   - [x] $\dfrac{f^{(4)}(0)}{4!}$
   - [ ] $4!\,f^{(4)}(0)$

   <details><summary>Answer</summary>

   Differentiating $x^4$ four times gives $4 \times 3 \times 2 \times 1 = 4!$, so you divide by $4!$ to undo it.

   </details>

2. <!-- q: mcq id="2faaed2c" -->
   Which series starts $1 - \dfrac{x^2}{2!} + \dfrac{x^4}{4!}$?

   - [ ] $\sin x$
   - [x] $\cos x$
   - [ ] $e^{-x}$
   - [ ] $\ln(1 + x)$

   <details><summary>Answer</summary>

   $\cos 0 = 1$, and cosine has only even powers.

   </details>

3. <!-- q: open id="a3542961" -->
   Why is there no Maclaurin series for $\ln x$?

   <details><summary>Answer</summary>

   A Maclaurin series is built from the value and the derivatives at $x = 0$, and $\ln 0$ doesn't exist. We use $\ln(1 + x)$ instead.

   </details>

4. <!-- q: gap id="661be0ec" answers="radians|radian" -->
   In $\sin x = x - \dfrac{x^3}{3!} + \cdots$, the angle $x$ must be in ___.

   <details><summary>Answer</summary>

   Radians. In degrees, the derivative of sine is not simply cosine.

   </details>

## Check your understanding: worked problems
<!-- bite: 728ca5de-f537-4780-b935-24ddab0aa2ef -->

1. <!-- q: exact id="985203ed" answer="-4.5" accept="-9/2" -->
   Find the coefficient of $x^3$ in the Maclaurin series of $\sin 3x$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \sin u &= u - \frac{u^3}{6} + \cdots &&\text{put } u = 3x \text{ in} \\
   \sin 3x &= 3x - \frac{27x^3}{6} + \cdots &&\text{simplify the fraction} \\
   &= 3x - \frac92x^3 + \cdots
   \end{aligned}$$

   The coefficient is $\mathbf{-\frac92}$.

   </details>

2. <!-- q: mcq id="ff64f6a6" -->
   What is the series of $e^x\cos x$ up to $x^3$?

   - [ ] $1 + x + x^2 + \dfrac{x^3}{3}$
   - [x] $1 + x - \dfrac{x^3}{3}$
   - [ ] $1 + x - \dfrac{x^2}{2}$
   - [ ] $1 - x + \dfrac{x^3}{3}$

   <details><summary>Answer</summary>

   $$\begin{aligned}
   e^x\cos x &= \left(1 + x + \frac{x^2}{2} + \frac{x^3}{6}\right)\left(1 - \frac{x^2}{2}\right) &&\text{open the brackets, up to } x^3 \\
   &= 1 + x + \frac{x^2}{2} + \frac{x^3}{6} - \frac{x^2}{2} - \frac{x^3}{2} &&\text{collect like terms} \\
   &= \mathbf{1 + x - \frac{x^3}{3}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="7c2159a9" answer="1.1051667" sigfigs="5" -->
   Use the series of $e^x$ up to $x^3$ to estimate $e^{0.1}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   e^x &\approx 1 + x + \frac{x^2}{2} + \frac{x^3}{6} &&\text{put } x = 0.1 \text{ in} \\
   e^{0.1} &\approx 1 + 0.1 + \frac{0.01}{2} + \frac{0.001}{6} &&\text{divide, then add} \\
   &= \mathbf{1.105167}
   \end{aligned}$$

   The calculator gives 1.105171.

   </details>

4. <!-- q: exact id="158fe8c0" answer="0.0416667" sigfigs="3" accept="1/24" -->
   Use series to find $\displaystyle\lim_{x \to 0}\frac{\cos x - 1 + \frac{x^2}{2}}{x^4}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \cos x - 1 + \frac{x^2}{2} &= \left(1 - \frac{x^2}{2} + \frac{x^4}{24} - \cdots\right) - 1 + \frac{x^2}{2} &&\text{cancel} \\
   &= \frac{x^4}{24} - \cdots
   \end{aligned}$$

   Divide by $x^4$ and let $x \to 0$. The limit is $\mathbf{\frac{1}{24}}$.

   </details>

5. <!-- q: open id="da4553db" -->
   A function has $f(0) = 1$, $f'(0) = 0$, $f''(0) = 1$, $f'''(0) = 0$ and $f^{(4)}(0) = 5$. Write its Maclaurin series up to $x^4$. (It is $\dfrac{1}{\cos x}$.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   f(x) &= f(0) + f'(0)x + \frac{f''(0)}{2!}x^2 + \frac{f'''(0)}{3!}x^3 + \frac{f^{(4)}(0)}{4!}x^4 + \cdots &&\text{put the values in} \\
   &= 1 + 0 + \frac{1}{2}x^2 + 0 + \frac{5}{24}x^4 + \cdots &&\text{drop the zeros} \\
   &= \mathbf{1 + \frac{x^2}{2} + \frac{5x^4}{24} + \cdots}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 6044df71-1984-4fc6-8e3f-1957ff09e05f -->

1. <!-- card: id="9fe98cc1" --> What is the Maclaurin series of $f$?

   <details><summary>Answer</summary>

   $f(0) + f'(0)x + \dfrac{f''(0)}{2!}x^2 + \dfrac{f'''(0)}{3!}x^3 + \cdots$

   </details>

2. <!-- card: id="b69f57d3" --> What is the series of $e^x$?

   <details><summary>Answer</summary>

   $1 + x + \dfrac{x^2}{2!} + \dfrac{x^3}{3!} + \cdots$, for every $x$.

   </details>

3. <!-- card: id="14dcb35a" --> What are the series of $\sin x$ and $\cos x$?

   <details><summary>Answer</summary>

   $\sin x = x - \dfrac{x^3}{3!} + \dfrac{x^5}{5!} - \cdots$ and $\cos x = 1 - \dfrac{x^2}{2!} + \dfrac{x^4}{4!} - \cdots$, with $x$ in radians.

   </details>

4. <!-- card: id="0481a5d2" --> What is the series of $\ln(1 + x)$, and where does it work?

   <details><summary>Answer</summary>

   $x - \dfrac{x^2}{2} + \dfrac{x^3}{3} - \cdots$, for $-1 < x \le 1$.

   </details>

5. <!-- card: id="f9e86386" --> Why does each term have a factorial on the bottom?

   <details><summary>Answer</summary>

   Differentiating $x^n$ exactly $n$ times leaves $n!$, so you divide by $n!$ to undo it.

   </details>

## Before moving on
<!-- bite: fda07386-32cf-4425-8470-832c6b19f09a -->

You are done when you can, with the lesson closed:

- [ ] Build the series of $\sin x$ from a table of derivatives.
- [ ] Write the four series, and say where each one works.
- [ ] Find the series of $e^{-2x}$ up to $x^3$ in one minute.

Every copy here was made at 0, so it is best near 0. What if you need $\ln x$ near 1, or $\sqrt x$ near 4? And how wrong is a copy when you stop after a few terms? **Next:** [[mathematics/06-calculus/08-real-analysis/08-taylor-and-maclaurin-series-2|Taylor and Maclaurin Series 2]].

## Related
<!-- bite: 77841bb1-e9dc-477b-8b26-19c924ddab09 -->

- [[mathematics/06-calculus/08-real-analysis/06-power-series-2|Power Series 2]]: more ways to build new series from old ones
- [[mathematics/06-calculus/02-calculus-1/11-lhopitals-rule/01-lhopitals-rule|L'Hôpital's Rule]]: the other way to settle $\frac00$
- [[mathematics/01-core/02-algebra/09-binomial-theorem/02-the-binomial-theorem-2|The Binomial Theorem 2]]: the Maclaurin series of $(1 + x)^n$

## About this lesson
<!-- bite: 8348116d-f029-44ba-abb8-2e7c0394de24 -->

**Level:** Intermediate. Part 1 of 2 on Taylor and Maclaurin series. **Covers:** the Maclaurin series and where its coefficients come from, the standard series, new series by substitution, differentiation and multiplication, and using series for limits and estimates. Every answer is checked, and every picture drawn, by `scripts/diagrams/calculus_117.py`.
