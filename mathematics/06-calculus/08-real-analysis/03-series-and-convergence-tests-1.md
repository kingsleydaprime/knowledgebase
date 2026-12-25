---
id: 01587c9e-846e-4ed5-a1e0-10843448feb2
---

# Series and Convergence Tests 1: Totals, the First Check and Comparison

**A series is what you get when you add up the terms of a sequence, and a convergence test tells you whether that endless adding comes to a real number.**

## Before you start
<!-- bite: 43305b69-4e65-4ed0-8412-ad313f1e7ba1 -->

- You can find the limit of a sequence: [[mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1|Sequences and Convergence 1]].
- For one of the tests, you can work out an area that goes on forever: [[mathematics/06-calculus/03-calculus-2/05-improper-integrals|Improper Integrals]].

**What you will be able to do after this lesson:**

1. Add up a geometric series and a telescoping series exactly.
2. Use the divergence test, and know when it says nothing.
3. Use the integral test and the p-series rule.
4. Compare a series with one that you know.

## What a series is
<!-- bite: af6736b0-7663-4ccf-8773-ba6729755098 -->

How do you add up a list that never ends? You can't press $+$ forever. So do it the honest way: add the first few terms, and watch where the total is going.

The short way to write a long sum is the big Greek S, called **sigma**:

$$\sum_{n=1}^{4} a_n = a_1 + a_2 + a_3 + a_4$$

Read it as "add up $a_n$, starting at $n = 1$ and stopping at $n = 4$". With $\infty$ on top, you never stop.

## When a series converges
<!-- bite: 8fd01110-562e-404b-a3e4-b672c1c1ab3d -->

The total after $n$ terms is the **partial sum**, $S_n = a_1 + a_2 + \cdots + a_n$. The partial sums $S_1, S_2, S_3, \ldots$ are a sequence, and you already know what to do with those.

> **An infinite series $\displaystyle\sum_{n=1}^\infty a_n$ converges to $S$ if its sequence of partial sums converges to $S$. If the partial sums have no limit, the series diverges.**

So there are two lists here. Don't mix them up: the **terms** $a_n$ are what you add, and the **partial sums** $S_n$ are the running totals.

## Think of it like this
<!-- bite: 5024455d-1e97-4369-8a61-4f11a432ea59 -->

Drop a ball from 2 m. Each time, it bounces back to half the height. It goes down 2, up 1, down 1, up $\frac12$, down $\frac12$, and so on. On paper it bounces **forever**. Does it travel forever too?

$$2 + 2\left(1 + \frac12 + \frac14 + \frac18 + \cdots\right) = 2 + 2 \times 2 = 6 \text{ m}$$

![A ball dropped from 2 m, with each bounce half as high as the last. Beside it, the total distance climbs towards 6 m.](../../images/ser-ball.svg)

Endless bounces, but only 6 m. The bounces shrink fast enough for the total to settle.

**Where the picture stops matching.** A real ball stops after some bounces, so its sum has an end. A series has no last term.

## The geometric series
<!-- bite: 989e158c-1c8b-41e3-a4e0-a9f34407c48a -->

In a geometric series, each term is the one before it times the same number $r$, the **common ratio**: $a + ar + ar^2 + \cdots$ Here is a neat way to find the total of the first $n$ terms. Write $S_n$, write $r$ times it underneath, and subtract:

$$\begin{aligned}
S_n &= a + ar + ar^2 + \cdots + ar^{n-1} \\
rS_n &= \phantom{a + {}} ar + ar^2 + \cdots + ar^{n-1} + ar^n
\end{aligned}$$

Everything in the middle cancels, so $S_n - rS_n = a - ar^n$. Now rearrange:

$$\begin{aligned}
S_n - rS_n &= a - ar^n &&\text{factorise both sides} \\
S_n(1 - r) &= a(1 - r^n) &&\text{divide both sides by } 1 - r \\
S_n &= \frac{a(1 - r^n)}{1 - r}
\end{aligned}$$

## When you never stop adding
<!-- bite: f597d60c-b4c3-4ee5-af58-6bf2876eeba1 -->

If $r$ is between $-1$ and 1, $r^n$ goes to 0. What is left is the total of the whole series:

> **$\displaystyle a + ar + ar^2 + \cdots = \frac{a}{1 - r}$ when $|r| < 1$. When $|r| \ge 1$ (and $a \ne 0$), the series diverges.**

![A square of area 1 filled by a half, a quarter, an eighth and so on: the geometric series with a = ½ and r = ½ adds up to 1.](../../images/ser-geometric.svg)

## Worked example 1: two geometric series
<!-- bite: c8140667-2b9c-44b2-a7e4-30bb3c254ebf -->

**(i) Add up $12 + 4 + \dfrac43 + \dfrac49 + \cdots$ (ii) Write 0.363636… as a fraction.**

**(i)** The first term is $a = 12$. The ratio is $r = \dfrac{4}{12} = \dfrac13$, which is between $-1$ and 1, so it converges.

$$\begin{aligned}
S &= \frac{a}{1 - r} &&\text{put the values in} \\
&= \frac{12}{1 - \frac13} &&\text{subtract} \\
&= \frac{12}{\frac23} &&\text{turn it over and multiply: } 12 \times \tfrac32 \\
&= \mathbf{18}
\end{aligned}$$

**(ii)** $0.363636\ldots = 0.36 + 0.0036 + 0.000036 + \cdots$, so $a = 0.36$ and $r = 0.01$.

$$\begin{aligned}
S &= \frac{a}{1 - r} &&\text{put the values in} \\
&= \frac{0.36}{1 - 0.01} &&\text{subtract} \\
&= \frac{0.36}{0.99} &&\text{multiply top and bottom by 100} \\
&= \frac{36}{99} &&\text{divide top and bottom by 9} \\
&= \mathbf{\frac{4}{11}}
\end{aligned}$$

![Bars for the running totals 12, 16, 17.33, 17.78 and on, climbing towards the dashed line at 18.](../../images/ser-ex1.svg)

## Worked example 2: a telescoping series
<!-- bite: 8b8a6620-1c84-45a9-8ef2-98c4fbc0394a -->

**Add up $\displaystyle\sum_{n=1}^\infty \frac{3}{n(n + 1)}$.**

Split each term into two with partial fractions: $\dfrac{3}{n(n + 1)} = \dfrac3n - \dfrac{3}{n + 1}$. (Check it: over one bottom, the top is $3(n + 1) - 3n = 3$ ✓.) Now write out the running total and watch:

$$\begin{aligned}
S_n &= \left(\frac31 - \frac32\right) + \left(\frac32 - \frac33\right) + \cdots + \left(\frac3n - \frac{3}{n + 1}\right) &&\text{everything in the middle cancels} \\
&= 3 - \frac{3}{n + 1} &&\text{let } n \to \infty\text{: } \tfrac{3}{n + 1} \text{ goes to 0} \\
&\to \mathbf{3}
\end{aligned}$$

It folds up like the old kind of telescope, and that is how it got its name.

![Each term drawn as a block from 3/(n + 1) up to 3/n. The blocks stack with no gaps and fill the whole height from 0 to 3.](../../images/ser-ex2.svg)

## The first check: do the terms die?
<!-- bite: 6eb795eb-2f8f-406d-81bb-75b4a896d093 -->

You can only find the exact total for a few kinds of series. For the rest, we ask an easier question: does it converge at all? Always start here.

> **Divergence test: if $a_n$ does not go to 0, then $\displaystyle\sum a_n$ diverges.**

It makes sense. If you keep adding something close to 2, the total can't settle.

## The harmonic series: a warning
<!-- bite: 12c36e01-5ac7-4238-a7ca-099eb5d8edea -->

**But it only works one way.** If the terms **do** go to 0, you know nothing yet. The harmonic series $1 + \frac12 + \frac13 + \frac14 + \cdots$ has terms that die, and it still diverges. (The Cauchy criterion proved that in the last lesson.) It is very slow: you need 12,367 terms to pass 10.

![Running totals of the harmonic series and of the series 1/n². The first keeps climbing. The second flattens below 1.645.](../../images/ser-harmonic.svg)

## Worked example 3: three quick checks
<!-- bite: 1a6c397a-2914-44e9-bccb-cd7d79c35f17 -->

**What does the divergence test say about each one?**

**(i)** $\displaystyle\sum \frac{2n}{5n + 1}$. Divide top and bottom by $n$: $a_n = \dfrac{2}{5 + \frac1n}$, which goes to $\dfrac25$. That isn't 0, so it **diverges**.

**(ii)** $\displaystyle\sum (-1)^n$. The terms jump between $-1$ and 1, so they don't go to 0. It **diverges**.

**(iii)** $\displaystyle\sum \frac{1}{\sqrt n}$. The terms go to 0. So the test says **nothing**, and we need another test.

![Three pictures of terms: 2n/(5n + 1) levels off at 0.4, (−1)ⁿ keeps jumping, and 1/√n goes down to 0.](../../images/ser-ex3.svg)

## The integral test and the p-series
<!-- bite: 406fd7fa-404d-488d-9467-321d015969eb -->

Draw each term as a bar 1 unit wide. Then the series is the total area of the bars, and a smooth curve through the tops has almost the same area. So the bars and the curve stand or fall together.

> **Integral test: if $f$ is positive, continuous and decreasing for $x \ge 1$, and $a_n = f(n)$, then $\displaystyle\sum_{n=1}^\infty a_n$ and $\displaystyle\int_1^\infty f(x)\,dx$ either both converge or both diverge.**

![Bars of heights 1, 1/2, 1/3 and on, with the curve y = 1/x passing below their tops. The bars cover more area than the curve.](../../images/ser-integral.svg)

## The p-series
<!-- bite: 4fd3626b-8987-481d-826a-10734e557838 -->

You already know that $\displaystyle\int_1^\infty \frac{1}{x^p}\,dx$ converges only when $p > 1$. That gives a rule that you'll use all the time:

> **The p-series $\displaystyle\sum_{n=1}^\infty \frac{1}{n^p}$ converges if $p > 1$, and diverges if $p \le 1$.**

- $\displaystyle\sum\frac{1}{n^2}$: $p = 2$, converges.
- $\displaystyle\sum\frac1n$: $p = 1$, diverges.
- $\displaystyle\sum\frac{1}{\sqrt n}$: $p = \frac12$, diverges.

## Worked example 4: the integral test
<!-- bite: da77d51f-37ca-498c-9d7f-5b1bb1f1f59e -->

**Does $\displaystyle\sum_{n=1}^\infty \frac{2n}{(n^2 + 1)^2}$ converge?**

Let $f(x) = \dfrac{2x}{(x^2 + 1)^2}$. For $x \ge 1$ it is positive and continuous. It is decreasing too, because the bottom grows like $x^4$ and the top only like $x$. So the test applies.

Let $u = x^2 + 1$. Then $du = 2x\,dx$, and $\displaystyle\int \frac{1}{u^2}\,du = -\frac1u$.

$$\begin{aligned}
\int_1^\infty \frac{2x}{(x^2 + 1)^2}\,dx &= \lim_{b \to \infty}\left[-\frac{1}{x^2 + 1}\right]_1^b &&\text{put the limits in} \\
&= \lim_{b \to \infty}\left(-\frac{1}{b^2 + 1} + \frac12\right) &&\tfrac{1}{b^2 + 1} \text{ goes to 0} \\
&= \frac12
\end{aligned}$$

The integral converges, so the series **converges**.

![Bars of heights 0.5, 0.16, 0.06 and on, with the curve 2x/(x² + 1)² through them. The area under the curve from 1 is one half.](../../images/ser-ex4.svg)

**Careful:** the integral is $\frac12$, but the total of the series is not. The first term alone is already $\frac12$. The test only answers yes or no.

## Comparing with a series you know
<!-- bite: 6f2a48cd-22b9-4e58-aad4-e76c155737d7 -->

The p-series and the geometric series are your measuring sticks. Take a series with **positive** terms and compare it with one of them.

> **Comparison test: suppose $0 \le a_n \le b_n$ for every $n$. If $\sum b_n$ converges, then $\sum a_n$ converges. If $\sum a_n$ diverges, then $\sum b_n$ diverges.**

In words: smaller than something finite is finite, and bigger than something endless is endless.

The other two cases tell you nothing. Being **bigger** than a series that converges proves nothing, and neither does being **smaller** than one that diverges.

## Comparing with a limit instead
<!-- bite: 12e6a19c-8e3e-40d1-9fce-384b379106e9 -->

Sometimes the inequality goes the wrong way, or is a nuisance to prove. Then use the limit:

> **Limit comparison test: let $a_n$ and $b_n$ be positive. If $\displaystyle\lim_{n \to \infty}\frac{a_n}{b_n} = c$, where $c$ is a number bigger than 0, then both series converge or both diverge.**

To choose $b_n$, keep only the strongest power on the top and on the bottom.

![Bars for 1/(n² + 5n) sitting completely inside taller bars for 1/n².](../../images/ser-compare.svg)

## Worked example 5: comparing directly
<!-- bite: 1b5cdb35-daef-44d8-9d1e-476ec2bb41de -->

**Does each one converge? (i) $\displaystyle\sum_{n=1}^\infty \frac{1}{n^2 + 5n}$ (ii) $\displaystyle\sum_{n=3}^\infty \frac{\ln n}{n}$**

**(i)** The strongest power in the bottom is $n^2$, so compare with $\dfrac{1}{n^2}$. Adding $5n$ makes the bottom bigger, and a bigger bottom makes a smaller fraction:

$$0 < \frac{1}{n^2 + 5n} < \frac{1}{n^2}$$

$\sum\dfrac{1}{n^2}$ converges ($p = 2$). Our series is smaller, so it **converges**.

**(ii)** For $n \ge 3$, $\ln n$ is more than 1 (because $e \approx 2.718$ is less than 3). So

$$\frac{\ln n}{n} > \frac1n > 0$$

$\sum\dfrac1n$ diverges ($p = 1$). Our series is bigger, so it **diverges**.

![Two pictures of running totals. Left, the total for 1/(n² + 5n) stays below the total for 1/n². Right, the total for ln n/n stays above the total for 1/n.](../../images/ser-ex5.svg)

## Worked example 6: comparing with a limit
<!-- bite: eed0aa02-512c-49b3-8a2e-9e7c0852013d -->

**Does $\displaystyle\sum_{n=1}^\infty \frac{3n + 2}{n^3 + 4n}$ converge?**

Keep the strongest powers: $\dfrac{3n}{n^3} = \dfrac{3}{n^2}$. So choose $b_n = \dfrac{1}{n^2}$.

$$\begin{aligned}
\frac{a_n}{b_n} &= \frac{3n + 2}{n^3 + 4n} \div \frac{1}{n^2} &&\text{turn the second one over and multiply} \\
&= \frac{n^2(3n + 2)}{n^3 + 4n} &&\text{open the bracket} \\
&= \frac{3n^3 + 2n^2}{n^3 + 4n} &&\text{divide top and bottom by } n^3 \\
&= \frac{3 + \frac2n}{1 + \frac{4}{n^2}} &&\text{let } n \to \infty \\
&\to 3
\end{aligned}$$

3 is a number bigger than 0, so both series do the same thing. $\sum\dfrac{1}{n^2}$ converges, so ours **converges** too.

![Dots for the ratio of the two terms, 1, 2, 2.54 and on, settling on the dashed line at 3.](../../images/ser-ex6.svg)

## Common pitfalls and traps
<!-- bite: 5e8c707f-cc74-467f-a854-d52cf46c4ac7 -->

1. **"The terms go to 0, so it converges."** The harmonic series says no.
2. **Mixing up $a_n$ and $S_n$.** The terms of $12 + 4 + \frac43 + \cdots$ go to 0. The partial sums go to 18.
3. **Using $\dfrac{a}{1 - r}$ when $|r| \ge 1$.** For $1 + 2 + 4 + \cdots$ it gives $-1$, which is nonsense.
4. **Taking $a$ to be the wrong number.** $a$ is the first term you really add. In $\displaystyle\sum_{n=1}^\infty \left(\frac12\right)^n$ it is $\frac12$, not 1.
5. **Comparing the wrong way round.** Smaller than a divergent series proves nothing.

## Check your understanding
<!-- bite: 6867b50a-ac41-4075-8271-203569d4c16e -->

1. <!-- q: mcq id="3a443dad" -->
   The terms of a series go to 0. What can you say?

   - [ ] It converges
   - [ ] It diverges
   - [x] Nothing yet
   - [ ] Its total is 0

   <details><summary>Answer</summary>

   $\sum\frac{1}{n^2}$ and $\sum\frac1n$ both have terms that go to 0. The first converges and the second diverges.

   </details>

2. <!-- q: mcq id="29568852" -->
   Which of these converge? Choose all that apply.

   - [x] $\displaystyle\sum\frac{1}{n^{1.5}}$
   - [ ] $\displaystyle\sum\frac{1}{n^{0.9}}$
   - [x] $\displaystyle\sum\left(-\frac34\right)^n$
   - [ ] $\displaystyle\sum\left(\frac54\right)^n$

   <details><summary>Answer</summary>

   A p-series needs $p > 1$. A geometric series needs $|r| < 1$, and $\left|-\frac34\right| = \frac34$.

   </details>

3. <!-- q: open id="7fd7245f" -->
   A student writes: "$\dfrac{1}{n + 1} < \dfrac1n$, and $\sum\dfrac1n$ diverges, so $\sum\dfrac{1}{n + 1}$ diverges." The conclusion is right. What is wrong with the reason, and how would you fix it?

   <details><summary>Answer</summary>

   Being smaller than a series that diverges proves nothing. Fix it with the limit comparison test: $\dfrac{1}{n + 1} \div \dfrac1n = \dfrac{n}{n + 1}$, which goes to 1. That is a number bigger than 0, so both do the same thing, and both diverge.

   </details>

4. <!-- q: gap id="3d919a0e" answers="terms;partial sums|running totals|sums" -->
   A series has two lists. The numbers you add are the ___. The totals so far are the ___.

   <details><summary>Answer</summary>

   The series converges when the **partial sums** settle on a number.

   </details>

## Check your understanding: worked problems
<!-- bite: ebdf11ab-1307-4d2f-b6a3-c677fde4f37f -->

1. <!-- q: exact id="4dba5a17" answer="25" -->
   Add up $20 + 4 + \dfrac45 + \dfrac{4}{25} + \cdots$

   <details><summary>Answer</summary>

   $a = 20$ and $r = \dfrac{4}{20} = \dfrac15$.

   $$\begin{aligned}
   S &= \frac{a}{1 - r} &&\text{put the values in} \\
   &= \frac{20}{1 - \frac15} &&\text{subtract} \\
   &= \frac{20}{\frac45} &&\text{turn it over and multiply} \\
   &= \mathbf{25}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="e1c08a31" answer="5/11" accept="15/33|45/99" -->
   Write 0.454545… as a fraction.

   <details><summary>Answer</summary>

   $a = 0.45$ and $r = 0.01$.

   $$\begin{aligned}
   S &= \frac{a}{1 - r} &&\text{put the values in} \\
   &= \frac{0.45}{0.99} &&\text{multiply top and bottom by 100} \\
   &= \frac{45}{99} &&\text{divide top and bottom by 9} \\
   &= \mathbf{\frac{5}{11}}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="6d587387" -->
   Does $\displaystyle\sum_{n=1}^\infty \frac{4n^2 + 1}{n^3 + 6}$ converge?

   - [ ] Yes, because the terms go to 0
   - [ ] Yes, by comparison with $\dfrac{1}{n^2}$
   - [x] No, by limit comparison with $\dfrac1n$
   - [ ] No, because the terms don't go to 0

   <details><summary>Answer</summary>

   The strongest powers give $\dfrac{4n^2}{n^3} = \dfrac4n$. The ratio of our term to $\dfrac1n$ is $\dfrac{4n^3 + n}{n^3 + 6}$, which goes to 4. $\sum\dfrac1n$ diverges, so ours does too.

   </details>

4. <!-- q: mcq id="b00c6fd3" -->
   What is $\displaystyle\sum_{n=1}^\infty\left(\frac{1}{n + 1} - \frac{1}{n + 2}\right)$?

   - [x] $\dfrac12$
   - [ ] $1$
   - [ ] $0$
   - [ ] It diverges

   <details><summary>Answer</summary>

   It telescopes: $S_n = \left(\dfrac12 - \dfrac13\right) + \left(\dfrac13 - \dfrac14\right) + \cdots = \dfrac12 - \dfrac{1}{n + 2}$, and the last part goes to 0.

   </details>

## Flashcards
<!-- bite: ec192b79-8045-479e-b48e-d9c713d0e79f -->

1. <!-- card: id="a15bc433" --> When does a geometric series converge, and to what?

   <details><summary>Answer</summary>

   When $|r| < 1$, to $\dfrac{a}{1 - r}$.

   </details>

2. <!-- card: id="cb06be97" --> When does the p-series $\sum\frac{1}{n^p}$ converge?

   <details><summary>Answer</summary>

   When $p > 1$.

   </details>

3. <!-- card: id="86ace176" --> State the divergence test.

   <details><summary>Answer</summary>

   If $a_n$ does not go to 0, then $\sum a_n$ diverges. If it does go to 0, the test says nothing.

   </details>

4. <!-- card: id="492339fa" --> Which two comparisons tell you something?

   <details><summary>Answer</summary>

   Smaller than a series that converges: it converges. Bigger than one that diverges: it diverges. (All the terms positive.)

   </details>

## Before moving on
<!-- bite: 60421c9b-fad5-4b4c-b095-dfd93c572525 -->

You are done when you can, with the lesson closed:

- [ ] Add up $12 + 4 + \frac43 + \cdots$, and say why the formula works.
- [ ] Say why the harmonic series is a warning.
- [ ] Test $\sum\frac{3n + 2}{n^3 + 4n}$ and $\sum\frac{\ln n}{n}$.

Comparing works well for fractions made of powers. But what would you compare $\sum\dfrac{n}{3^n}$ with? And what if some terms are negative? You need three more tests. **Next:** [[mathematics/06-calculus/08-real-analysis/04-series-and-convergence-tests-2|Series and Convergence Tests 2]].

## Related
<!-- bite: 45b814bf-116a-419e-a1f7-03881995e9c8 -->

- [[mathematics/06-calculus/08-real-analysis/04-series-and-convergence-tests-2|Series and Convergence Tests 2]]: the second part
- [[mathematics/06-calculus/03-calculus-2/02-partial-fractions|Partial Fractions]]: the split used in the telescoping series

## About this lesson
<!-- bite: 0796d2e9-83dd-463e-9f63-74ba85cf1f3e -->

**Level:** Foundation. **Covers:** partial sums, geometric and telescoping series, and the divergence, integral, comparison and limit comparison tests. Part 1 of 2 on series. Every number is checked, and every picture drawn, by `scripts/diagrams/series_100.py`.
