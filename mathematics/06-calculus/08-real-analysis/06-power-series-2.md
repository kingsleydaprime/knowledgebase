---
id: 190b7b46-3907-4a71-b727-4cc800501c5b
---

---
---

# Power Series 2: Adding, Multiplying, Differentiating and Integrating

**Inside its interval, a power series behaves just like an ordinary polynomial.**

## Before you start
<!-- bite: d834d605-40f1-4457-85da-790a2d56eed8 -->

- You can find where a power series converges: [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]].
- You can differentiate and integrate $x^n$: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]] and [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]].

**What you will be able to do after this lesson:**

1. Add, multiply and divide power series.
2. Turn a fraction such as $\dfrac{1}{4 + x}$ into a power series.
3. Differentiate and integrate a power series to get new ones.
4. Use a few terms to estimate a logarithm or an integral.

## What you can do with power series
<!-- bite: acca4eb6-4180-416f-91b4-6bbc19b1786b -->

Here is the good news: everything you do to a polynomial, you can do here too. Suppose $f(x) = \sum a_nx^n$ and $g(x) = \sum b_nx^n$. Then, where both converge:

- **Add or subtract:** term by term. $f(x) \pm g(x) = \sum(a_n \pm b_n)x^n$.
- **Substitute:** put $2x$, or $-x^2$, in place of $x$.
- **Multiply:** open the brackets, and collect the same powers.
- **Divide:** find the coefficients one after another.
## Differentiating and integrating
<!-- bite: bad8490e-6e7d-4bee-a503-861cc0441db3 -->

You can also do calculus on a power series, one term at a time:

- **Differentiate:** term by term. $f'(x) = \sum na_nx^{n-1}$. The radius stays the same.
- **Integrate:** term by term. $\displaystyle\int f(x)\,dx = C + \sum\frac{a_n}{n + 1}x^{n+1}$. The radius stays the same.

## Many series from one
<!-- bite: a5dd5427-4f7d-4017-b1b9-6627fa933236 -->

So from the one series for $\dfrac{1}{1 - x}$ you can build many others.

![The series for 1/(1 − x) in the middle, with arrows to the new series that each operation gives.](../../images/pow-ops.svg)

**One warning:** the radius stays the same when you differentiate or integrate, but the ends can change. Check them again.

## Worked example 1: adding two series
<!-- bite: 3f40a835-d993-4310-bce9-586ad266aead -->

**Find a power series for $\dfrac{1}{1 - x} + \dfrac{1}{1 + x}$.**

For the second one, put $-x$ in place of $x$ in the series we know: $\dfrac{1}{1 + x} = 1 - x + x^2 - x^3 + \cdots$

$$\begin{aligned}
\frac{1}{1 - x} + \frac{1}{1 + x} &= (1 + x + x^2 + x^3 + \cdots) + (1 - x + x^2 - x^3 + \cdots) &&\text{collect the same powers} \\
&= \mathbf{2 + 2x^2 + 2x^4 + \cdots}
\end{aligned}$$

Both work for $|x| < 1$, so the answer does too. The odd powers cancelled.

![The coefficients of the two series as bars. The odd ones point opposite ways and cancel, and the even ones add up to 2.](../../images/pow-ex6.svg)

Check it: over one bottom, the left side is $\dfrac{2}{1 - x^2}$. At $x = 0.5$ that is $\dfrac{2}{0.75} = 2.667$, and the series gives $2 + 0.5 + 0.125 + 0.031 + \cdots$, which closes in on 2.667 ✓.

## Worked example 2: substituting
<!-- bite: b6cf16ea-09b3-4a92-86cf-6719cf839a0d -->

**Find a power series for $\dfrac{1}{4 + x}$, and say where it works.**

Make it look like $\dfrac{1}{1 - r}$. The bottom must start with 1, so take out the 4.

$$\begin{aligned}
\frac{1}{4 + x} &= \frac14 \times \frac{1}{1 + \frac x4} &&\text{write the plus as minus a minus} \\
&= \frac14 \times \frac{1}{1 - \left(-\frac x4\right)} &&\text{use the geometric series with } r = -\tfrac x4 \\
&= \frac14\left(1 - \frac x4 + \frac{x^2}{16} - \frac{x^3}{64} + \cdots\right) &&\text{open the bracket} \\
&= \mathbf{\frac14 - \frac{x}{16} + \frac{x^2}{64} - \frac{x^3}{256} + \cdots}
\end{aligned}$$

It works when $\left|-\dfrac x4\right| < 1$, which is $\mathbf{|x| < 4}$.

![The curve 1/(4 + x) and the curve for the first four terms. They lie on top of each other near 0 and separate as x gets near 4.](../../images/pow-ex7.svg)

## Worked example 3: multiplying
<!-- bite: 713eb5aa-8aea-4edd-be4e-083743b4eb81 -->

**Find the series for $\dfrac{1}{(1 - x)(1 - 2x)}$, up to $x^3$.**

$\dfrac{1}{1 - 2x} = 1 + 2x + 4x^2 + 8x^3 + \cdots$ for $|2x| < 1$. Multiply it by $1 + x + x^2 + x^3 + \cdots$. For each power, find every pair that makes it:

- **Constant:** $1 \times 1 = 1$.
- **$x$:** $1 \times 2 + 1 \times 1 = 3$.
- **$x^2$:** $1 \times 4 + 1 \times 2 + 1 \times 1 = 7$.
- **$x^3$:** $1 \times 8 + 1 \times 4 + 1 \times 2 + 1 \times 1 = 15$.

$$\frac{1}{(1 - x)(1 - 2x)} = \mathbf{1 + 3x + 7x^2 + 15x^3 + \cdots}$$

One works for $|x| < 1$ and the other for $|x| < \frac12$. Both must work, so take the smaller one: $\mathbf{|x| < \frac12}$.

![A multiplication grid with 1, x, x², x³ across the top and 1, 2x, 4x², 8x³ down the side. Boxes with the same power lie on the same slanting line.](../../images/pow-ex8.svg)

## Worked example 4: dividing
<!-- bite: 18e89ed1-d600-4064-85ba-d81a79117815 -->

**Find the series for $\dfrac{1}{1 - x - x^2}$, up to $x^5$.**

Call the answer $c_0 + c_1x + c_2x^2 + \cdots$. Dividing undoes multiplying, so

$$(1 - x - x^2)(c_0 + c_1x + c_2x^2 + c_3x^3 + \cdots) = 1$$

The right side has no $x$ at all. So on the left, the constant must be 1, and every other power must add up to 0:

- **Constant:** $c_0 = 1$.
- **$x$:** $c_1 - c_0 = 0$, so $c_1 = 1$.
- **$x^2$:** $c_2 - c_1 - c_0 = 0$, so $c_2 = 1 + 1 = 2$.
- **$x^3$:** $c_3 - c_2 - c_1 = 0$, so $c_3 = 2 + 1 = 3$.
- **$x^4$:** $c_4 = 3 + 2 = 5$, and **$x^5$:** $c_5 = 5 + 3 = 8$.

$$\frac{1}{1 - x - x^2} = \mathbf{1 + x + 2x^2 + 3x^3 + 5x^4 + 8x^5 + \cdots}$$

Look at the coefficients. Each one is the sum of the two before it. They are the famous **Fibonacci numbers**!

![Bars of heights 1, 1, 2, 3, 5 and 8, with arrows showing that each one is the sum of the two before it.](../../images/pow-ex9.svg)

## Worked example 5: differentiating
<!-- bite: 0da13f5c-d34a-4798-8f6a-afda37c9323f -->

**Find $\displaystyle\sum_{n=1}^\infty nx^n$, and use it to add up $\dfrac12 + \dfrac24 + \dfrac38 + \dfrac{4}{16} + \cdots$**

Start from the series we know, and differentiate both sides. On the left, $\dfrac{1}{1 - x} = (1 - x)^{-1}$, whose derivative is $(1 - x)^{-2}$.

$$\begin{aligned}
\frac{1}{1 - x} &= 1 + x + x^2 + x^3 + \cdots &&\text{differentiate both sides} \\
\frac{1}{(1 - x)^2} &= 1 + 2x + 3x^2 + \cdots &&\text{multiply both sides by } x \\
\mathbf{\frac{x}{(1 - x)^2}} &= x + 2x^2 + 3x^3 + \cdots
\end{aligned}$$

The right side is $\sum nx^n$, for $|x| < 1$. Now put $x = \dfrac12$:

$$\begin{aligned}
\sum_{n=1}^\infty \frac{n}{2^n} &= \frac{x}{(1 - x)^2} &&\text{put } x = \tfrac12 \text{ in} \\
&= \frac{\frac12}{\left(\frac12\right)^2} &&\text{square the bottom} \\
&= \frac12 \div \frac14 &&\text{divide} \\
&= \mathbf{2}
\end{aligned}$$

![Running totals 0.5, 1, 1.375, 1.625 and on, climbing to the dashed line at 2.](../../images/pow-ex10.svg)

## Worked example 6: integrating
<!-- bite: f6a9cf32-039e-4232-a891-a4d50418f9ca -->

**Find a power series for $\ln(1 + x)$, and use four terms to estimate $\ln 1.2$.**

We know that $\dfrac{1}{1 + t} = 1 - t + t^2 - t^3 + \cdots$ for $|t| < 1$. Integrate both sides from 0 to $x$:

$$\begin{aligned}
\int_0^x \frac{1}{1 + t}\,dt &= \int_0^x (1 - t + t^2 - t^3 + \cdots)\,dt &&\text{integrate each term} \\
\Big[\ln(1 + t)\Big]_0^x &= \left[t - \frac{t^2}{2} + \frac{t^3}{3} - \frac{t^4}{4} + \cdots\right]_0^x &&\text{put the limits in; } \ln 1 = 0 \\
\mathbf{\ln(1 + x)} &= \mathbf{x - \frac{x^2}{2} + \frac{x^3}{3} - \frac{x^4}{4} + \cdots}
\end{aligned}$$

Now $\ln 1.2 = \ln(1 + 0.2)$, so $x = 0.2$:

$$\begin{aligned}
\ln(1 + x) &\approx x - \frac{x^2}{2} + \frac{x^3}{3} - \frac{x^4}{4} &&\text{put } x = 0.2 \text{ in} \\
&= 0.2 - \frac{0.04}{2} + \frac{0.008}{3} - \frac{0.0016}{4} &&\text{divide} \\
&= 0.2 - 0.02 + 0.002667 - 0.0004 &&\text{add} \\
&= \mathbf{0.18227}
\end{aligned}$$

The true value is 0.18232. The signs change, so the mistake is less than the next term, $\dfrac{0.2^5}{5} = 0.000064$ ✓.

![The curve ln(1 + x) with the curves for 1, 2 and 4 terms. Near 0 they all lie together, and more terms stay close for longer.](../../images/pow-ex11.svg)

## Worked example 7: an integral that is hard any other way
<!-- bite: acbfd3e5-9061-46fb-b2e0-0395aa58784f -->

**Estimate $\displaystyle\int_0^{0.5} \frac{1}{1 + x^4}\,dx$ with three terms.**

Put $-x^4$ in place of $x$ in the series for $\dfrac{1}{1 - x}$:

$$\begin{aligned}
\int_0^{0.5} \frac{1}{1 + x^4}\,dx &= \int_0^{0.5}(1 - x^4 + x^8 - \cdots)\,dx &&\text{integrate each term} \\
&= \left[x - \frac{x^5}{5} + \frac{x^9}{9} - \cdots\right]_0^{0.5} &&\text{put the limits in} \\
&\approx 0.5 - \frac{0.03125}{5} + \frac{0.001953}{9} &&\text{divide} \\
&= 0.5 - 0.00625 + 0.000217 &&\text{add} \\
&= \mathbf{0.49397}
\end{aligned}$$

The next term is $\dfrac{0.5^{13}}{13} = 0.0000094$, so the mistake is smaller than that.

![The curve 1/(1 + x⁴) from 0 to 0.5, almost flat at 1, with the area under it shaded.](../../images/pow-ex12.svg)

## Common pitfalls and traps
<!-- bite: 7674909a-a56a-4f15-9414-5bb0e5464907 -->

1. **Keeping the wrong radius after multiplying.** Both series must work, so use the smaller radius.
2. **Using a series outside its interval.** At $x = 2$, $1 + x + x^2 + \cdots$ grows forever, but $\dfrac{1}{1 - 2} = -1$.
3. **Not making the bottom start with 1.** Before you use $\dfrac{1}{1 - r}$ on $\dfrac{1}{4 + x}$, take the 4 out.
4. **Losing a sign when you substitute.** $(-x)^2 = x^2$, but $(-x)^3 = -x^3$.
5. **Forgetting the first term when you differentiate.** The derivative of the constant 1 is 0, so the new series starts from the next one.

## Check your understanding
<!-- bite: 204600af-6a62-4358-922a-a2af72bda388 -->

1. <!-- q: mcq id="f90fc3e0" -->
   You differentiate a power series whose radius is 5. What is the radius of the new series?

   - [ ] 4
   - [x] 5
   - [ ] 25
   - [ ] It can't be known

   <details><summary>Answer</summary>

   Differentiating and integrating never change the radius. Only the end points can change.

   </details>

2. <!-- q: mcq id="3c292031" -->
   One power series has radius 2 and another has radius 5. Their product certainly works for which $x$?

   - [x] $|x| < 2$
   - [ ] $|x| < 5$
   - [ ] $|x| < 7$
   - [ ] $|x| < 10$

   <details><summary>Answer</summary>

   Both series must converge, so take the smaller radius.

   </details>

3. <!-- q: gap id="3f84b630" answers="differentiate|differentiating;integrate|integrating" -->
   To get the series for $\dfrac{1}{(1 - x)^2}$ from the one for $\dfrac{1}{1 - x}$, you ___. To get the one for $\ln(1 + x)$ from the one for $\dfrac{1}{1 + x}$, you ___.

   <details><summary>Answer</summary>

   The derivative of $(1 - x)^{-1}$ is $(1 - x)^{-2}$, and the integral of $\dfrac{1}{1 + x}$ is $\ln(1 + x)$.

   </details>

4. <!-- q: open id="99996c33" -->
   Why is it useful to know that the signs in a series alternate, when you use a few terms as an estimate?

   <details><summary>Answer</summary>

   If the terms alternate in sign and shrink to 0, the mistake is less than the first term you left out. So you know how good your answer is without knowing the true value.

   </details>

## Check your understanding: worked problems
<!-- bite: 31fbd2dd-4138-46f4-a558-f444c2974748 -->

1. <!-- q: exact id="3554b982" answer="27" -->
   In the power series for $\dfrac{1}{1 - 3x}$, what is the coefficient of $x^3$?

   <details><summary>Answer</summary>

   Put $3x$ in place of $x$: $1 + 3x + (3x)^2 + (3x)^3 + \cdots = 1 + 3x + 9x^2 + 27x^3 + \cdots$, so it is $\mathbf{27}$.

   </details>

2. <!-- q: exact id="00136e46" answer="0.75" accept="3/4" -->
   Use $\displaystyle\sum_{n=1}^\infty nx^n = \frac{x}{(1 - x)^2}$ to add up $\dfrac13 + \dfrac29 + \dfrac{3}{27} + \dfrac{4}{81} + \cdots$

   <details><summary>Answer</summary>

   This is $\sum nx^n$ with $x = \dfrac13$.

   $$\begin{aligned}
   \sum_{n=1}^\infty nx^n &= \frac{x}{(1 - x)^2} &&\text{put } x = \tfrac13 \text{ in} \\
   &= \frac{\frac13}{\left(\frac23\right)^2} &&\text{square the bottom} \\
   &= \frac13 \div \frac49 &&\text{turn it over and multiply} \\
   &= \frac13 \times \frac94 &&\text{multiply} \\
   &= \mathbf{\frac34}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="b6943c3d" answer="0.095333" sigfigs="4" -->
   Use the first three terms of $\ln(1 + x) = x - \dfrac{x^2}{2} + \dfrac{x^3}{3} - \cdots$ to estimate $\ln 1.1$. Give at least 4 significant figures.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \ln(1 + x) &\approx x - \frac{x^2}{2} + \frac{x^3}{3} &&\text{put } x = 0.1 \text{ in} \\
   &= 0.1 - \frac{0.01}{2} + \frac{0.001}{3} &&\text{divide} \\
   &= 0.1 - 0.005 + 0.000333 &&\text{add} \\
   &= \mathbf{0.09533}
   \end{aligned}$$

   The true value is 0.09531.

   </details>

4. <!-- q: mcq id="9f9716d0" -->
   What is the power series for $\dfrac{x}{1 + x^2}$?

   - [x] $x - x^3 + x^5 - \cdots$
   - [ ] $x + x^3 + x^5 + \cdots$
   - [ ] $1 - x^2 + x^4 - \cdots$
   - [ ] $x - x^2 + x^3 - \cdots$

   <details><summary>Answer</summary>

   Put $-x^2$ in place of $x$ in the series for $\dfrac{1}{1 - x}$: $1 - x^2 + x^4 - \cdots$ Then multiply every term by $x$.

   </details>

5. <!-- q: exact id="95ab21d3" answer="14" -->
   In the series for $\dfrac{1}{1 - x} \times (1 + 4x + 9x^2 + 16x^3 + \cdots)$, what is the coefficient of $x^2$?

   <details><summary>Answer</summary>

   Every coefficient of the first series is 1. The pairs that make $x^2$ are $1 \times 9 + 1 \times 4 + 1 \times 1 = \mathbf{14}$.

   </details>

## Flashcards
<!-- bite: 92a729d8-1290-4d29-9f31-a9fb5f623dc2 -->

1. <!-- card: id="e78f5cf2" --> Write the power series for $\ln(1 + x)$.

   <details><summary>Answer</summary>

   $x - \dfrac{x^2}{2} + \dfrac{x^3}{3} - \dfrac{x^4}{4} + \cdots$

   </details>

2. <!-- card: id="94ec5322" --> What happens to the radius when you differentiate or integrate a power series?

   <details><summary>Answer</summary>

   It stays the same. Only the end points can change.

   </details>

3. <!-- card: id="db7b198d" --> What is the radius of the product of two power series?

   <details><summary>Answer</summary>

   At least the smaller of the two radii, because both series must work.

   </details>

4. <!-- card: id="84bd0147" --> How do you turn $\dfrac{1}{4 + x}$ into a power series?

   <details><summary>Answer</summary>

   Take out the 4: $\dfrac14 \times \dfrac{1}{1 - (-x/4)}$. Then use the geometric series with $r = -\dfrac x4$.

   </details>

## Before moving on
<!-- bite: a3e3e822-09a7-4dc5-a764-c3a70f661f68 -->

You are done when you can, with the lesson closed:

- [ ] Turn $\frac{1}{4 + x}$ into a power series, and say where it works.
- [ ] Find the first four terms of $\frac{1}{1 - x - x^2}$.
- [ ] Get the series for $\ln(1 + x)$ from the one for $\frac{1}{1 + x}$.

Every series here came from $\dfrac{1}{1 - x}$. But what about $\sin x$ or $e^x$? You can't get those by substituting. There is a recipe that works for almost any smooth function, and all it needs is its derivatives at one point. **Next:** [[mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1|Taylor and Maclaurin Series 1]].

## Related
<!-- bite: 350b0618-a2a7-4d1d-a4ea-8bbba0b4c299 -->

- [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]]: the first part
- [[mathematics/06-calculus/08-real-analysis/07-taylor-and-maclaurin-series-1|Taylor and Maclaurin Series 1]]: power series for many more functions

## About this lesson
<!-- bite: 0d4630a3-c41a-4b35-81e6-cb44726ee53b -->

**Level:** Foundation. **Covers:** adding, substituting, multiplying, dividing, differentiating and integrating power series, and using them to estimate. Part 2 of 2 on power series. Every number is checked, and every picture drawn, by `scripts/diagrams/series_100.py`.
