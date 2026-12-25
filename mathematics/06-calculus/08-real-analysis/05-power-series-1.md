---
id: f73101a6-d892-4159-903a-46a6d9269079
---

# Power Series 1: Where They Work

**A power series is a polynomial that never ends: a number, plus a number times x, plus a number times x squared, and so on forever.**

## Before you start
<!-- bite: bf25740f-5331-4a02-873c-0c14d2166d3c -->

- You can use the ratio test and the alternating series test: [[mathematics/06-calculus/08-real-analysis/04-series-and-convergence-tests-2|Series and Convergence Tests 2]].
- You know which p-series converge: [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]].

**What you will be able to do after this lesson:**

1. Say what the centre, the coefficients and the radius of a power series are.
2. Find which values of $x$ make a power series converge.
3. Check the two end points, which the ratio test can't decide.

## What a power series is
<!-- bite: c1817bbc-d0f4-4210-9df5-bf541d57bdd4 -->

Your calculator can only add, subtract, multiply and divide. So how does it find $\ln 1.2$? It uses a polynomial that is long enough.

> **A power series about $a$ is a series of the form $\displaystyle\sum_{n=0}^\infty c_n(x - a)^n = c_0 + c_1(x - a) + c_2(x - a)^2 + \cdots$**

Don't let the letters scare you. Each one has a small job:

- $c_0, c_1, c_2, \ldots$ are plain numbers, the **coefficients**.
- $x$ is the variable. You choose its value.
- $a$ is the **centre**. Very often it is 0, and then the series is just $c_0 + c_1x + c_2x^2 + \cdots$

## The one to know by heart
<!-- bite: 0c21db7d-bfcf-426b-bb80-a0730db42ef0 -->

You have met this one already. It is the geometric series with first term 1 and ratio $x$:

$$\frac{1}{1 - x} = 1 + x + x^2 + x^3 + \cdots \qquad \text{for } |x| < 1$$

## Think of it like this
<!-- bite: f0bcf455-a779-48bb-bc66-f658f168e2b3 -->

You open a photo on a slow network. First you see only blurred colours. Then the shapes come in, then the faces, then the small details. Each new piece of data makes the picture sharper. A power series does the same to a function. The first term is a rough guess, and each extra term adds detail.

![The curve 1/(1 − x) with the curves for 2, 3 and 6 terms of the series. Between −1 and 1, more terms fit better. Outside, they fly away.](../../images/pow-think.svg)

**Where the picture stops matching.** A photo gets sharper everywhere. A power series gets better only for $x$ close enough to the centre. Beyond that, more terms make it **worse**.

## Where it works
<!-- bite: 7693fefc-055f-493f-af30-d8e858d8bc59 -->

How close is "close enough"? There is always one clean answer, and it is a distance.

> **For every power series about $a$ there is a number $R$, the radius of convergence, such that the series converges when $|x - a| < R$ and diverges when $|x - a| > R$.**

$|x - a|$ is the distance from $x$ to the centre. So the series works on a stretch of the number line with the centre in the middle:

- $R = 0$: it works only at the centre itself.
- $R$ is a number: it works from $a - R$ to $a + R$.
- $R = \infty$: it works everywhere.

![A number line with the centre a in the middle. Between a − R and a + R the series converges, outside it diverges, and the two ends are marked with question marks.](../../images/pow-radius.svg)

## The two ends
<!-- bite: 04df98cb-87dd-4ba6-b878-cc4686538ff7 -->

At the two ends, where the distance is exactly $R$, anything can happen. You must test each end by itself. The full stretch, with whichever ends work, is the **interval of convergence**.

To write it, a square bracket means "this end is included" and a round one means "this end is not". So $[-1, 1)$ is all the numbers from $-1$ to 1, with $-1$ but without 1.

## How to find the interval
<!-- bite: ef657421-c28c-4c0a-a8d9-55912e1797de -->

1. Take the ratio of one term to the one before, with bars: $\left|\dfrac{\text{term } n + 1}{\text{term } n}\right|$.
2. Let $n \to \infty$, and call the result $L$. It normally still has $x$ in it.
3. The series converges when $L < 1$. Solve that for $|x - a|$. The number on the other side is $R$.
4. Put each end point into the series, and test it with the tests for ordinary series.

![Four boxes in a row: ratio, limit, solve L < 1, test the two ends.](../../images/pow-steps.svg)

## Worked example 1: one end in, one end out
<!-- bite: 728b5451-d3e2-45ee-bef1-2df2ae679386 -->

**Find the interval of convergence of $\displaystyle\sum_{n=1}^\infty \frac{x^n}{n}$.**

$$\begin{aligned}
\left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{x^{n+1}}{n + 1} \times \frac{n}{x^n}\right| &&\text{cancel } x^n \\
&= |x| \times \frac{n}{n + 1} &&\text{let } n \to \infty\text{: } \tfrac{n}{n + 1} \text{ goes to 1} \\
&\to |x|
\end{aligned}$$

It converges when $|x| < 1$, so $\mathbf{R = 1}$. Now the ends:

- $x = 1$: the series is $\sum\dfrac1n$, the harmonic series. It diverges.
- $x = -1$: the series is $\sum\dfrac{(-1)^n}{n}$. The signs change, and $\dfrac1n$ decreases to 0, so it converges.

The interval is $\mathbf{[-1, 1)}$.

![A number line with a thick bar from −1 to 1. The end at −1 is filled in and the end at 1 is open.](../../images/pow-ex1.svg)

## Worked example 2: works everywhere
<!-- bite: d04709de-816d-4abb-a58f-5371012d4e18 -->

**Find the interval of convergence of $\displaystyle\sum_{n=0}^\infty \frac{x^n}{n!}$.**

$$\begin{aligned}
\left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{x^{n+1}}{(n + 1)!} \times \frac{n!}{x^n}\right| &&\text{cancel } x^n \text{ and } n! \\
&= \frac{|x|}{n + 1} &&\text{let } n \to \infty\text{; } |x| \text{ is a fixed number} \\
&\to 0
\end{aligned}$$

0 is less than 1 **whatever $x$ is**. So $\mathbf{R = \infty}$, and it converges for every $x$. There are no ends to check.

![The running totals of the series at x = 3: 1, 4, 8.5, 13 and on, settling at 20.09.](../../images/pow-ex2.svg)

Even at $x = 3$, where the terms first grow, the factorial wins in the end. (The total there is $e^3 \approx 20.09$. This series is $e^x$ itself, as you will see in the next lesson.)

## Worked example 3: works at one point only
<!-- bite: 472196ef-ca0b-45a0-a71d-8b0ef65631d8 -->

**Find the interval of convergence of $\displaystyle\sum_{n=0}^\infty n!\,x^n$.**

$$\begin{aligned}
\left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{(n + 1)!\,x^{n+1}}{n!\,x^n}\right| &&\text{cancel } x^n \text{ and } n! \\
&= (n + 1)|x|
\end{aligned}$$

If $x$ is anything except 0, this grows without end, so the series diverges. At $x = 0$ every term after the first is 0, so the total is 1. It converges **only at $x = 0$**, and $\mathbf{R = 0}$.

![The terms n! x^n at x = 0.1: they shrink at first, then grow without end.](../../images/pow-ex3.svg)

Even for a tiny $x$ such as 0.1, the factorial wins, and this time it wins against us.

## Worked example 4: a centre that isn't 0
<!-- bite: 0164a3d0-d3ff-48b7-b879-768425b3ec26 -->

**Find the interval of convergence of $\displaystyle\sum_{n=1}^\infty \frac{(x - 2)^n}{n\,3^n}$.**

$$\begin{aligned}
\left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{(x - 2)^{n+1}}{(n + 1)3^{n+1}} \times \frac{n\,3^n}{(x - 2)^n}\right| &&\text{cancel } (x - 2)^n \text{ and } 3^n \\
&= \frac{|x - 2|}{3} \times \frac{n}{n + 1} &&\text{let } n \to \infty \\
&\to \frac{|x - 2|}{3}
\end{aligned}$$

$$\begin{aligned}
\frac{|x - 2|}{3} &< 1 &&\text{multiply both sides by 3} \\
|x - 2| &< 3
\end{aligned}$$

So $\mathbf{R = 3}$, the centre is 2, and the ends are $2 - 3 = -1$ and $2 + 3 = 5$.

- $x = 5$: $\dfrac{3^n}{n\,3^n} = \dfrac1n$, and $\sum\dfrac1n$ diverges.
- $x = -1$: $\dfrac{(-3)^n}{n\,3^n} = \dfrac{(-1)^n}{n}$, and that series converges.

The interval is $\mathbf{[-1, 5)}$.

![A number line with centre 2 and a thick bar from −1 to 5. The end at −1 is filled in and the end at 5 is open.](../../images/pow-ex4.svg)

## Worked example 5: only even powers
<!-- bite: a14de8fa-af45-4ee4-a41f-dcdd17600c8e -->

**Find the interval of convergence of $\displaystyle\sum_{n=0}^\infty \frac{(-1)^n x^{2n}}{9^n}$.**

The next power after $x^{2n}$ is $x^{2(n+1)} = x^{2n+2}$, so the ratio gives $x^2$, not $x$.

$$\begin{aligned}
\left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{x^{2n+2}}{9^{n+1}} \times \frac{9^n}{x^{2n}}\right| &&\text{cancel } x^{2n} \text{ and } 9^n \\
&= \frac{x^2}{9}
\end{aligned}$$

$$\begin{aligned}
\frac{x^2}{9} &< 1 &&\text{multiply both sides by 9} \\
x^2 &< 9 &&\text{take the square root} \\
|x| &< 3
\end{aligned}$$

So $\mathbf{R = 3}$, not 9. At $x = 3$ and at $x = -3$, $x^{2n} = 9^n$, so the terms are $(-1)^n$. They don't go to 0, so both ends diverge. The interval is $\mathbf{(-3, 3)}$.

![A number line with a thick bar from −3 to 3. Both ends are open.](../../images/pow-ex5.svg)

## Common pitfalls and traps
<!-- bite: 58a1ff19-37e4-4490-8202-d15412aa977f -->

1. **Forgetting to test the ends.** The ratio test always gives exactly 1 there, so it can't decide.
2. **Losing the bars.** Write $|x| < 1$, not $x < 1$. Otherwise you let in $x = -50$.
3. **Taking $x^2 < 9$ to mean $R = 9$.** It means $|x| < 3$.
4. **Getting the ends from $-R$ to $R$ when the centre isn't 0.** They are $a - R$ and $a + R$.
5. **Using a series outside its interval.** At $x = 2$, $1 + x + x^2 + \cdots$ grows forever, but $\dfrac{1}{1 - 2} = -1$.

## Check your understanding
<!-- bite: ffca3910-07fa-448f-81df-fdc6108871f0 -->

1. <!-- q: mcq id="ac0db51f" -->
   A power series about 4 has radius of convergence 3. At which of these values does it certainly converge? Choose all that apply.

   - [ ] $x = 0$
   - [x] $x = 2$
   - [ ] $x = 7$
   - [x] $x = 6.5$

   <details><summary>Answer</summary>

   It certainly converges when the distance to 4 is less than 3. For 2 the distance is 2, and for 6.5 it is 2.5. For 0 it is 4, which is too far. For 7 it is exactly 3, an end point, so we can't tell without testing.

   </details>

2. <!-- q: gap id="222c26b2" answers="ratio;end|ends|endpoints|end points" -->
   To find the radius of convergence, use the ___ test. It can't decide what happens at the two ___, so test them one by one.

   <details><summary>Answer</summary>

   At each end the ratio test gives exactly 1, which is no answer.

   </details>

3. <!-- q: mcq id="11d06c66" -->
   Which one is written as $(-2, 6]$?

   - [ ] All $x$ from $-2$ to 6, with both ends
   - [x] All $x$ from $-2$ to 6, with 6 but without $-2$
   - [ ] All $x$ from $-2$ to 6, with $-2$ but without 6
   - [ ] Only the points $-2$ and 6

   <details><summary>Answer</summary>

   A square bracket includes its end, and a round one leaves it out.

   </details>

4. <!-- q: open id="4be03938" -->
   A friend puts $x = 3$ into $\dfrac{1}{1 - x} = 1 + x + x^2 + \cdots$ and gets $-\dfrac12 = 1 + 3 + 9 + 27 + \cdots$ What went wrong?

   <details><summary>Answer</summary>

   The series equals $\dfrac{1}{1 - x}$ only when $|x| < 1$. At $x = 3$ the series diverges, so it has no total, and the two sides aren't equal.

   </details>

## Check your understanding: worked problems
<!-- bite: b251f488-e7b0-4566-8d9c-54cbadf954ef -->

1. <!-- q: exact id="da66525b" answer="5" -->
   Find the radius of convergence of $\displaystyle\sum_{n=1}^\infty \frac{x^n}{n^2\,5^n}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{x^{n+1}}{(n + 1)^2\,5^{n+1}} \times \frac{n^2\,5^n}{x^n}\right| &&\text{cancel } x^n \text{ and } 5^n \\
   &= \frac{|x|}{5} \times \frac{n^2}{(n + 1)^2} &&\text{let } n \to \infty \\
   &\to \frac{|x|}{5}
   \end{aligned}$$

   $\dfrac{|x|}{5} < 1$ when $|x| < 5$, so $\mathbf{R = 5}$.

   </details>

2. <!-- q: mcq id="10403616" -->
   What is the interval of convergence of $\displaystyle\sum_{n=1}^\infty \frac{(x + 1)^n}{n\,2^n}$?

   - [ ] $(-2, 2)$
   - [x] $[-3, 1)$
   - [ ] $(-3, 1]$
   - [ ] $[-1, 3)$

   <details><summary>Answer</summary>

   The ratio goes to $\dfrac{|x + 1|}{2}$, so $|x + 1| < 2$. The centre is $-1$ and $R = 2$, so the ends are $-3$ and 1. At $x = 1$ it is $\sum\dfrac1n$, which diverges. At $x = -3$ it is $\sum\dfrac{(-1)^n}{n}$, which converges.

   </details>

3. <!-- q: exact id="61e73717" answer="4" -->
   Find the radius of convergence of $\displaystyle\sum_{n=0}^\infty\frac{x^{2n}}{16^n}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \left|\frac{a_{n+1}}{a_n}\right| &= \left|\frac{x^{2n+2}}{16^{n+1}} \times \frac{16^n}{x^{2n}}\right| &&\text{cancel } x^{2n} \text{ and } 16^n \\
   &= \frac{x^2}{16}
   \end{aligned}$$

   $\dfrac{x^2}{16} < 1$ when $x^2 < 16$, which is $|x| < 4$. So $\mathbf{R = 4}$.

   </details>

4. <!-- q: mcq id="8cb10db8" -->
   What is the radius of convergence of $\displaystyle\sum_{n=0}^\infty\frac{(2x)^n}{n!}$?

   - [ ] 0
   - [ ] $\dfrac12$
   - [ ] 2
   - [x] $\infty$

   <details><summary>Answer</summary>

   The ratio is $\dfrac{2|x|}{n + 1}$, which goes to 0 whatever $x$ is. So it converges everywhere.

   </details>

## Flashcards
<!-- bite: 323475e0-5f63-4423-93c2-2ba63ce48967 -->

1. <!-- card: id="583a2451" --> What is a power series about $a$?

   <details><summary>Answer</summary>

   $\displaystyle\sum_{n=0}^\infty c_n(x - a)^n$: a polynomial in $x - a$ that never ends.

   </details>

2. <!-- card: id="4dfa1cf8" --> What is the radius of convergence?

   <details><summary>Answer</summary>

   The number $R$ such that the series converges when $|x - a| < R$ and diverges when $|x - a| > R$.

   </details>

3. <!-- card: id="44273b53" --> Write the power series for $\dfrac{1}{1 - x}$, and say where it works.

   <details><summary>Answer</summary>

   $1 + x + x^2 + x^3 + \cdots$, for $|x| < 1$.

   </details>

4. <!-- card: id="38be6fe4" --> What do you do at the two ends of the interval?

   <details><summary>Answer</summary>

   Put each one into the series and test it by itself. The ratio test gives 1 there, so it can't decide.

   </details>

## Before moving on
<!-- bite: 7eaa7853-862f-4ecf-b67d-bf3c4bb21ac6 -->

You are done when you can, with the lesson closed:

- [ ] Find the interval of convergence of $\sum\frac{(x - 2)^n}{n\,3^n}$, with both ends tested.
- [ ] Give one series with $R = 0$ and one with $R = \infty$.
- [ ] Say why $1 + x + x^2 + \cdots$ is useless at $x = 2$.

Now you know where a power series is safe to use. Inside that stretch, you can treat it like an ordinary polynomial: add it, multiply it, even differentiate it. That is how a calculator gets $\ln 1.2$. **Next:** [[mathematics/06-calculus/08-real-analysis/06-power-series-2|Power Series 2]].

## Related
<!-- bite: a5dcacdf-3538-4c44-92b0-9ffddd28a7ef -->

- [[mathematics/06-calculus/08-real-analysis/06-power-series-2|Power Series 2]]: the second part
- [[mathematics/06-calculus/09-complex-analysis/09-taylor-and-laurent-series|Taylor and Laurent Series]]: the same idea with complex numbers, where the radius is a real circle

## About this lesson
<!-- bite: 5321a646-49cd-4309-95b0-efca4c7e860e -->

**Level:** Foundation. **Covers:** centre and coefficients, the radius of convergence, and the interval of convergence with its end points. Part 1 of 2 on power series. Every number is checked, and every picture drawn, by `scripts/diagrams/series_100.py`.
