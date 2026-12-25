---
id: 1fd80134-912f-4edf-8a93-8d65ee15788e
---

# Improper Integrals

**An improper integral adds up an area that never ends, either because it is endlessly long or because it is endlessly tall.**

## Before you start
<!-- bite: 50569b19-661e-4ab4-9f55-a376e0c12887 -->

- You can work out an integral with limits, and integrate by parts: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration and Integration by Parts]].
- You can integrate by substitution: [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables and Special Methods]].

**What you will be able to do after this lesson:**

1. Say why an integral is improper.
2. Work one out by stopping early and then letting the stopping point move.
3. Say whether the answer is a real number (converges) or not (diverges).
4. Catch the trap where the break is hidden in the middle.

## What an improper integral is
<!-- bite: ca1572f1-b758-48df-b64a-6da8222410bd -->

Can a shape that goes on forever have an area of just 1? It sounds like a trick. If it never ends, surely the area is infinite? Not always, and this lesson shows you when.

> **An improper integral is a definite integral in which a limit of integration is infinite, or in which the function becomes infinite somewhere between the limits.**

Take off its agbada and it's simple. The **limits of integration** are the two numbers on the integral sign, where the area starts and stops. So there are two ways to be improper:

- **Endlessly long:** it stops at $\infty$, so it never stops. An example is $\displaystyle\int_1^\infty \frac{1}{x^2}\,dx$.
- **Endlessly tall:** the curve shoots up without end, as $\dfrac{1}{\sqrt{x}}$ does near $x = 0$.

## Think of it like this
<!-- bite: 59fb0fb2-9de0-4c28-b09c-6d6fe84ac436 -->

You have one loaf of bread. Today you eat half. Tomorrow you eat half of what is left. The next day, half of what is left again. You never finish, so you can go on eating **forever**. But how much bread will you eat in total? Never more than one loaf.

$$\frac12 + \frac14 + \frac18 + \frac1{16} + \cdots = 1$$

## Seeing the loaf shared out
<!-- bite: 7ae4d7c5-303c-4fb0-85b1-0d6baf76678c -->

![One loaf cut into a half, a quarter, an eighth and smaller and smaller pieces, which together never make more than the whole loaf.](../../images/improp-bread.svg)

Pieces that shrink fast enough add up to something finite, even if there is no last piece.

**Where the picture stops matching.** Shrinking isn't enough by itself. The pieces must shrink **fast enough**, and we will meet a curve that doesn't.

## How to handle infinity
<!-- bite: 8bfd5fcf-42e7-43b5-8faa-826cc880ba74 -->

$\infty$ isn't a number, so you can't put it into a formula. Do this instead: stop at an ordinary number $b$, work out the area, and then let $b$ get bigger and bigger.

> **$\displaystyle\int_a^\infty f(x)\,dx = \lim_{b \to \infty}\int_a^b f(x)\,dx$**

In words: "the area up to $b$, as $b$ runs away to infinity".

- If the area settles on a number, the integral **converges** to that number.
- If it doesn't settle, the integral **diverges**, and it has no value.

These three facts do most of the work when $b$ is huge: $\dfrac1b$ goes to 0, $e^{-b}$ goes to 0, and $\ln b$ keeps growing forever.

## Worked example 1: one that converges
<!-- bite: b637257c-f73f-4017-9624-95d7008013fe -->

**Find $\displaystyle\int_1^\infty \frac{1}{x^2}\,dx$.**

$$\begin{aligned}
\int_1^\infty \frac{1}{x^2}\,dx &= \lim_{b \to \infty}\int_1^b x^{-2}\,dx &&\text{integrate} \\
&= \lim_{b \to \infty}\left[-\frac1x\right]_1^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\left(-\frac1b + 1\right) &&\tfrac1b \text{ goes to 0} \\
&= \mathbf{1}
\end{aligned}$$

It **converges** to 1. Watch it happen: stopping at $b = 10$ gives 0.9, at $b = 100$ gives 0.99, and at $b = 1000$ gives 0.999.

![The curve y = 1/x² from x = 1, with the area under it shaded on and on to the right. The total area is 1.](../../images/improp-ex1.svg)

## Worked example 2: one that diverges
<!-- bite: ace22c31-cd74-4001-a1d0-c1cfda84e17c -->

**Find $\displaystyle\int_1^\infty \frac{1}{x}\,dx$.**

$$\begin{aligned}
\int_1^\infty \frac1x\,dx &= \lim_{b \to \infty}\int_1^b \frac1x\,dx &&\text{integrate} \\
&= \lim_{b \to \infty}\Big[\ln x\Big]_1^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}(\ln b - 0) &&\ln b \text{ never stops growing}
\end{aligned}$$

There is no number to settle on, so it **diverges**. Stopping at 10 gives 2.30, at 100 gives 4.61 and at 1000 gives 6.91. It is slow, but it never stops.

![The area under 1/x and the area under 1/x² as the stopping point b grows from 1 to 100. The one for 1/x² flattens at 1. The one for 1/x keeps climbing.](../../images/improp-ex2.svg)

Both curves go down to 0. But $\dfrac1x$ goes down too slowly.

## The power rule for these areas
<!-- bite: 5d304aea-a383-47e8-86f0-9cb45deb63b8 -->

Here is a shortcut that saves you the working every time. For a power $p$:

$$\int_1^\infty \frac{1}{x^p}\,dx \quad\begin{cases}\text{converges to } \dfrac{1}{p - 1} & \text{if } p > 1 \\[4pt] \text{diverges} & \text{if } p \le 1\end{cases}$$

In words: the power at the bottom must be **more than 1**. So $\dfrac{1}{x^2}$, $\dfrac{1}{x^3}$ and even $\dfrac{1}{x^{1.1}}$ are fine. $\dfrac1x$ and $\dfrac{1}{\sqrt{x}}$ are not.

Check it with Worked example 1: $p = 2$ gives $\dfrac{1}{2 - 1} = 1$ ✓.

## Worked example 3: an exponential
<!-- bite: fa35611a-f29d-46a8-a1e1-066bff655114 -->

**Find $\displaystyle\int_0^\infty e^{-2x}\,dx$.**

$$\begin{aligned}
\int_0^\infty e^{-2x}\,dx &= \lim_{b \to \infty}\int_0^b e^{-2x}\,dx &&\text{integrate} \\
&= \lim_{b \to \infty}\left[-\frac12e^{-2x}\right]_0^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\left(-\frac12e^{-2b} + \frac12\right) &&e^{-2b} \text{ goes to 0} \\
&= \mathbf{\frac12}
\end{aligned}$$

![The curve y = e^(−2x) falling quickly from 1 towards 0, with the area under it, one half, shaded.](../../images/improp-ex3.svg)

An exponential with a minus sign dies very fast, so these always converge.

## Worked example 4: by parts, with infinity
<!-- bite: ec13679b-9640-44b4-ba16-f5ed3103c840 -->

**Find $\displaystyle\int_0^\infty xe^{-x}\,dx$.**

Choose $u = x$ and $dv = e^{-x}\,dx$, so $du = dx$ and $v = -e^{-x}$.

$$\begin{aligned}
\int_0^b xe^{-x}\,dx &= \Big[-xe^{-x}\Big]_0^b + \int_0^b e^{-x}\,dx &&\text{integrate} \\
&= \Big[-xe^{-x} - e^{-x}\Big]_0^b &&\text{put the limits in} \\
&= -be^{-b} - e^{-b} + 1 &&\text{let } b \text{ go to infinity} \\
&\to \mathbf{1}
\end{aligned}$$

Why does $be^{-b}$ go to 0, when $b$ is growing? Because $e^{-b}$ shrinks much faster than $b$ grows. At $b = 20$, it is $20 \times 0.000000002$, which is almost nothing.

![The curve y = xe^(−x), rising to a peak at 1 and then dying away, with the area under it, 1, shaded.](../../images/improp-ex4.svg)

## Worked example 5: endless on both sides
<!-- bite: 1e493608-b9fe-4394-97c8-cca757b781f1 -->

**Find $\displaystyle\int_{-\infty}^\infty \frac{1}{1 + x^2}\,dx$.**

Split it at any easy point, such as 0, and do each side **alone**. We know that the integral of $\dfrac{1}{1 + x^2}$ is $\tan^{-1}x$, "the angle whose tangent is $x$".

$$\begin{aligned}
\int_0^\infty \frac{1}{1 + x^2}\,dx &= \lim_{b \to \infty}\Big[\tan^{-1}x\Big]_0^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\tan^{-1}b - 0 &&\text{a huge tangent means an angle near } \tfrac{\pi}{2} \\
&= \frac{\pi}{2}
\end{aligned}$$

The curve is the same on both sides, so the left side is $\dfrac{\pi}{2}$ as well. The total is $\dfrac{\pi}{2} + \dfrac{\pi}{2} = \boldsymbol{\pi}$.

![The curve y = 1/(1 + x²), shaped like a hill, going on forever on both sides. Each half has area π/2.](../../images/improp-ex5.svg)

Both sides must converge. If either one diverges, the whole integral diverges.

## When the curve is endlessly tall
<!-- bite: d90bc28f-f5fc-41c7-a6a0-0187dec5cdfe -->

Now the limits are ordinary numbers, but the function blows up at one of them. In $\displaystyle\int_0^1 \frac{1}{\sqrt{x}}\,dx$, the bottom is 0 at $x = 0$.

The cure is the same: don't step on the bad point. Start a tiny bit away from it, at $t$, and then let $t$ slide towards it.

$$\int_0^1 f(x)\,dx = \lim_{t \to 0^+}\int_t^1 f(x)\,dx$$

The little $+$ says that $t$ comes down to 0 from the **right**, through 0.1, 0.01, 0.001 and so on.

## Worked example 6: endlessly tall, but finite
<!-- bite: 5a0b31da-d448-436b-8a98-a3de0f51d721 -->

**Find $\displaystyle\int_0^1 \frac{1}{\sqrt{x}}\,dx$.**

$$\begin{aligned}
\int_0^1 \frac{1}{\sqrt{x}}\,dx &= \lim_{t \to 0^+}\int_t^1 x^{-1/2}\,dx &&\text{integrate} \\
&= \lim_{t \to 0^+}\Big[2\sqrt{x}\Big]_t^1 &&\text{put the limits in} \\
&= \lim_{t \to 0^+}(2 - 2\sqrt{t}) &&\sqrt{t} \text{ goes to 0} \\
&= \mathbf{2}
\end{aligned}$$

![The curve y = 1/√x from 0 to 1. It shoots up beside the y-axis, but the shaded area is only 2.](../../images/improp-ex6.svg)

Try the same with $\displaystyle\int_0^1 \frac1x\,dx$. You get $\ln 1 - \ln t = -\ln t$, and that grows forever as $t$ goes to 0. So it **diverges**.

## Worked example 7: the break hidden in the middle
<!-- bite: d412e766-2e90-4321-aea9-d0f7798cd6a9 -->

**Find $\displaystyle\int_{-1}^1 \frac{1}{x^2}\,dx$.**

If you aren't careful, you write $\left[-\dfrac1x\right]_{-1}^1 = -1 - 1 = -2$. Stop and look at that. $\dfrac{1}{x^2}$ is never negative. How can its area be $-2$?

The bottom is 0 at $x = 0$, right between the limits. So **split it there**:

$$\begin{aligned}
\int_0^1 \frac{1}{x^2}\,dx &= \lim_{t \to 0^+}\left[-\frac1x\right]_t^1 &&\text{put the limits in} \\
&= \lim_{t \to 0^+}\left(-1 + \frac1t\right) &&\tfrac1t \text{ grows forever}
\end{aligned}$$

One side diverges, so the whole integral **diverges**. It has no value, and certainly not $-2$.

![The curve y = 1/x² from −1 to 1, shooting up on both sides of x = 0, where there is a break.](../../images/improp-ex7.svg)

So before you integrate, always ask: is any bottom 0 between the limits?

## Comparing with something easier
<!-- bite: 918d72c7-e724-4069-b7ad-c7cccd4e830b -->

Sometimes you can't do the integral at all, but you only need to know **whether** it converges. Then compare it with one that you know.

- If your curve is positive and stays **below** one that converges, yours converges too.
- If your curve stays **above** a positive one that diverges, yours diverges too.

It's like money: if your brother spends less than you, and you spent only ₦5,000, then he spent less than ₦5,000. You don't need his receipts.

**Worked example 8: does $\displaystyle\int_1^\infty e^{-x^2}\,dx$ converge?** No formula exists for it. But for $x \ge 1$, $x^2 \ge x$, so $e^{-x^2} \le e^{-x}$. And

$$\int_1^\infty e^{-x}\,dx = \lim_{b \to \infty}(-e^{-b} + e^{-1}) = \frac1e \approx 0.368$$

So **yes, it converges**, to something less than 0.368.

## Seeing one curve under another
<!-- bite: 46109e40-ac02-4a60-966c-a721c409cc0f -->

![From x = 1 onwards, the curve e^(−x²) lies below the curve e^(−x). The area under the upper one is 0.368, so the area under the lower one is smaller.](../../images/improp-ex8.svg)

The orange area sits completely inside the blue one. The blue one is 0.368, so the orange one can't be more. (A computer gives 0.139.)

## Common pitfalls and traps
<!-- bite: 4393ab78-1ef4-4341-9870-b8d54ac9ac06 -->

1. **Treating $\infty$ as a number.** Never write $\dfrac{1}{\infty}$ in your working. Use $b$, and take the limit.
2. **Thinking "it goes to 0, so it converges".** $\dfrac1x$ goes to 0 and still diverges.
3. **Missing a break in the middle.** Check every bottom before you integrate.
4. **Letting two infinities cancel.** If one side diverges, stop there. It is all over.
5. **Mixing up the two power rules.** From 1 to $\infty$, $\dfrac{1}{x^p}$ needs $p > 1$. From 0 to 1, it is the other way round: it needs $p < 1$.

## Check your understanding
<!-- bite: 7d3c7190-2cc3-4afe-b41c-4b19cdba9a08 -->

1. <!-- q: mcq id="68d5c547" -->
   Which of these integrals are improper? Choose all that apply.

   - [x] $\displaystyle\int_2^\infty \frac{1}{x^3}\,dx$
   - [ ] $\displaystyle\int_1^5 \frac1x\,dx$
   - [x] $\displaystyle\int_0^3 \frac{1}{x - 2}\,dx$
   - [ ] $\displaystyle\int_0^4 x^2\,dx$

   <details><summary>Answer</summary>

   The first goes to infinity. In the third, the bottom is 0 at $x = 2$, which is between 0 and 3. In the second, the bottom is 0 only at $x = 0$, and that is outside the limits.

   </details>

2. <!-- q: mcq id="e1d04752" -->
   Which one converges?

   - [ ] $\displaystyle\int_1^\infty \frac{1}{\sqrt{x}}\,dx$
   - [ ] $\displaystyle\int_1^\infty \frac1x\,dx$
   - [x] $\displaystyle\int_1^\infty \frac{1}{x^{3/2}}\,dx$
   - [ ] $\displaystyle\int_1^\infty 5\,dx$

   <details><summary>Answer</summary>

   The power must be more than 1. $\frac32$ is; $\frac12$ and $1$ are not. The last one is a flat line at 5, whose area grows forever.

   </details>

3. <!-- q: open id="c81f7bce" -->
   A student works out $\displaystyle\int_0^4 \frac{1}{(x - 1)^2}\,dx$ and gets $-\dfrac43$. How can you tell at once that something is wrong, and what did they miss?

   <details><summary>Answer</summary>

   A square is never negative, so the area can't be negative. They missed that the bottom is 0 at $x = 1$, which is between 0 and 4. The integral must be split at 1, and each side diverges.

   </details>

4. <!-- q: gap id="088bea1d" answers="converges;diverges" -->
   If the area up to $b$ settles on a number as $b$ grows, the integral ___. If it doesn't settle, the integral ___.

   <details><summary>Answer</summary>

   Converges means it comes to a number. Diverges means it doesn't.

   </details>

## Check your understanding: worked problems
<!-- bite: dcd400d0-21b6-4d5d-b005-fcde12a20348 -->

1. <!-- q: exact id="4ecf653f" answer="3" -->
   Work out $\displaystyle\int_1^\infty \frac{6}{x^3}\,dx$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \int_1^\infty 6x^{-3}\,dx &= \lim_{b \to \infty}\left[-\frac{3}{x^2}\right]_1^b &&\text{put the limits in} \\
   &= \lim_{b \to \infty}\left(-\frac{3}{b^2} + 3\right) &&\tfrac{3}{b^2} \text{ goes to 0} \\
   &= \mathbf{3}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="076e189e" answer="6" -->
   Work out $\displaystyle\int_0^9 \frac{1}{\sqrt{x}}\,dx$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \int_0^9 x^{-1/2}\,dx &= \lim_{t \to 0^+}\Big[2\sqrt{x}\Big]_t^9 &&\text{put the limits in} \\
   &= \lim_{t \to 0^+}(6 - 2\sqrt{t}) &&\sqrt{t} \text{ goes to 0} \\
   &= \mathbf{6}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="f5194ca2" -->
   What is $\displaystyle\int_0^\infty e^{-5x}\,dx$?

   - [x] $\dfrac15$
   - [ ] $5$
   - [ ] $1$
   - [ ] It diverges

   <details><summary>Answer</summary>

   $\left[-\dfrac15e^{-5x}\right]_0^b = -\dfrac15e^{-5b} + \dfrac15$, and $e^{-5b}$ goes to 0.

   </details>

4. <!-- q: open id="ebe9dd2b" -->
   Show that $\displaystyle\int_2^\infty \frac{1}{x\ln x}\,dx$ diverges. (Hint: let $u = \ln x$.)

   <details><summary>Answer</summary>

   If $u = \ln x$, then $du = \dfrac1x\,dx$, and the integral becomes $\displaystyle\int \frac1u\,du = \ln u$.

   $$\int_2^b \frac{1}{x\ln x}\,dx = \Big[\ln(\ln x)\Big]_2^b = \ln(\ln b) - \ln(\ln 2)$$

   As $b$ grows, $\ln b$ grows forever, so $\ln(\ln b)$ grows forever too, though very slowly. There is no number to settle on, so it **diverges**.

   </details>

## Flashcards
<!-- bite: 2bd92697-8c58-4d76-8f55-f907efff6782 -->

1. <!-- card: id="ad240372" --> What are the two ways for an integral to be improper?

   <details><summary>Answer</summary>

   A limit is infinite, or the function becomes infinite somewhere between the limits.

   </details>

2. <!-- card: id="4dd31537" --> How do you work out $\displaystyle\int_a^\infty f(x)\,dx$?

   <details><summary>Answer</summary>

   Integrate from $a$ to $b$, then let $b$ go to infinity.

   </details>

3. <!-- card: id="c88cbfba" --> For which powers $p$ does $\displaystyle\int_1^\infty \frac{1}{x^p}\,dx$ converge?

   <details><summary>Answer</summary>

   $p > 1$. The answer is then $\dfrac{1}{p - 1}$.

   </details>

4. <!-- card: id="a2b11801" --> The function has a break in the middle of the limits. What do you do?

   <details><summary>Answer</summary>

   Split the integral at the break, and do each side alone. Both must converge.

   </details>

## Before moving on
<!-- bite: 8db8b570-909c-48e6-bff9-e479afcb9ab0 -->

You are done when you can, with the lesson closed:

- [ ] Show that $\int_1^\infty \frac{1}{x^2}\,dx$ is 1 and that $\int_1^\infty \frac1x\,dx$ diverges.
- [ ] Work out $\int_0^1 \frac{1}{\sqrt{x}}\,dx$.
- [ ] Explain why $\int_{-1}^1 \frac{1}{x^2}\,dx$ isn't $-2$.

$\int_0^\infty xe^{-x}\,dx$ took one round of integration by parts. What about $\int_0^\infty x^5e^{-x}\,dx$? That would take five rounds, all the same. **Next:** [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]], which do the round once and then reuse it.

## Related
<!-- bite: 02479a6a-279d-4f7d-955f-5973968ad86d -->

- [[mathematics/06-calculus/03-calculus-2/04-change-of-variables-and-special-methods|Change of Variables and Special Methods]]
- [[mathematics/06-calculus/03-calculus-2/06-reduction-formulae|Reduction Formulae]]

## About this lesson
<!-- bite: 2b1b71d1-1d22-4aeb-9863-e2cc24c15832 -->

**Level:** Foundation. **Covers:** infinite limits, functions that become infinite, the power rule, hidden breaks and the comparison test. Every number is checked, and every picture drawn, by `scripts/diagrams/integrals_100.py`.
