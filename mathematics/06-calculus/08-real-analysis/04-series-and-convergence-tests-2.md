---
id: 91b2dafc-19a4-442a-87fe-e1ffe5092fbb
---

---
---

# Series and Convergence Tests 2: Ratio, Root and Alternating Series

**To test a series with factorials or powers, compare each term with the one before it.**

## Before you start
<!-- bite: 2106238a-91d6-45e7-bb95-c4c4571f865e -->

- You can use the divergence test, the p-series rule and the comparison tests: [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]].
- You know that $n!$ means $1 \times 2 \times \cdots \times n$, so $(n + 1)! = (n + 1) \times n!$.

**What you will be able to do after this lesson:**

1. Use the ratio test and the root test.
2. Test a series whose signs change.
3. Tell absolute convergence from conditional convergence.
4. Choose the right test by looking at the terms.

## The ratio test and the root test
<!-- bite: 7b9a2afa-df73-4a5e-b29e-c5dda183de29 -->

What if there is a factorial or a power such as $3^n$ in the term? Then ask how each term compares with **the one before it**. If in the long run each is about half of the last, the series behaves like a geometric one with $r = \frac12$.

> **Ratio test: let $L = \displaystyle\lim_{n \to \infty}\left|\frac{a_{n+1}}{a_n}\right|$. If $L < 1$, the series converges. If $L > 1$ (or the ratio grows without end), it diverges. If $L = 1$, the test tells you nothing.**

## The root test
<!-- bite: 9ff87deb-f4d2-42ed-880a-3f444f786d1a -->

There is a sister test. Instead of dividing by the term before, take the $n$-th root:

> **Root test: let $L = \displaystyle\lim_{n \to \infty}\sqrt[n]{|a_n|}$. The three answers are the same.**

Use the **ratio** test when you see $n!$ or $r^n$. Use the **root** test when the whole term is something to the power $n$.

![Three bands for L. Below 1, converges. Above 1, diverges. Exactly at 1, no answer.](../../images/ser-ratio.svg)

Why nothing at $L = 1$? $\sum\dfrac1n$ and $\sum\dfrac{1}{n^2}$ both give $L = 1$. One diverges and the other converges.

## Worked example 1: the ratio test, both ways
<!-- bite: c24c92ef-8b1e-456c-86c1-e9797b59faaa -->

**Does each one converge? (i) $\displaystyle\sum_{n=1}^\infty \frac{n}{3^n}$ (ii) $\displaystyle\sum_{n=1}^\infty \frac{n!}{10^n}$**

**(i)**

$$\begin{aligned}
\frac{a_{n+1}}{a_n} &= \frac{n + 1}{3^{n+1}} \div \frac{n}{3^n} &&\text{turn the second one over and multiply} \\
&= \frac{n + 1}{3^{n+1}} \times \frac{3^n}{n} &&\text{cancel } 3^n \\
&= \frac{n + 1}{3n} &&\text{divide top and bottom by } n \\
&= \frac{1 + \frac1n}{3} &&\text{let } n \to \infty \\
&\to \frac13
\end{aligned}$$

$\dfrac13 < 1$, so it **converges**.

**(ii)** Remember that $(n + 1)! = (n + 1) \times n!$.

$$\begin{aligned}
\frac{a_{n+1}}{a_n} &= \frac{(n + 1)!}{10^{n+1}} \div \frac{n!}{10^n} &&\text{turn the second one over and multiply} \\
&= \frac{(n + 1)!}{10^{n+1}} \times \frac{10^n}{n!} &&\text{cancel } n! \text{ and } 10^n \\
&= \frac{n + 1}{10}
\end{aligned}$$

This grows without end, so it **diverges**. The terms start by shrinking (0.1, 0.02, 0.006, …), so the first few would have fooled you. After $n = 10$ they grow again.

![Left, the terms n/3ⁿ die quickly. Right, the terms n!/10ⁿ shrink until n = 9 and then shoot up.](../../images/ser-ex7.svg)

## Worked example 2: the root test
<!-- bite: c9d177d1-b205-475a-ae9d-e595cb498be2 -->

**Does $\displaystyle\sum_{n=1}^\infty \left(\frac{2n + 1}{3n + 4}\right)^n$ converge?**

The whole term is to the power $n$, so the $n$-th root undoes it at once:

$$\begin{aligned}
\sqrt[n]{a_n} &= \frac{2n + 1}{3n + 4} &&\text{divide top and bottom by } n \\
&= \frac{2 + \frac1n}{3 + \frac4n} &&\text{let } n \to \infty \\
&\to \frac23
\end{aligned}$$

$\dfrac23 < 1$, so it **converges**.

![Dots for the root (2n + 1)/(3n + 4), climbing towards the dashed line at 2/3, which is below the line at 1.](../../images/ser-ex8.svg)

## Series with minus signs
<!-- bite: 79dde498-4993-4f78-aa5e-205ee42a20e6 -->

The comparison tests need positive terms. What if the signs change? The most common kind goes plus, minus, plus, minus. It is an **alternating series**.

> **Alternating series test: if the numbers $b_n$ are positive, decreasing and go to 0, then $\displaystyle\sum_{n=1}^\infty (-1)^{n+1}b_n = b_1 - b_2 + b_3 - \cdots$ converges.**

The total goes up, then down by less, then up by less again. It closes in, like a swing that is coming to rest. There is a bonus: if you stop early, your mistake is less than **the next term**.

![Running totals of 1 − 1/2 + 1/3 − 1/4 + …, jumping above and below the dashed line at 0.693 by less each time.](../../images/ser-alternating.svg)

## Absolute and conditional convergence
<!-- bite: 0fbf10ea-88c0-4add-896a-acc98e88466c -->

Now make every term positive and try again. There are two kinds of convergence:

> **$\sum a_n$ converges absolutely if $\sum |a_n|$ converges. It converges conditionally if $\sum a_n$ converges but $\sum |a_n|$ diverges.**

Absolute is the stronger one: if $\sum |a_n|$ converges, then $\sum a_n$ always converges too. Conditional means that it only converges **because** the minus signs help.

![Two running totals. With all plus signs, 1 + 1/2 + 1/3 + … climbs forever. With changing signs, it settles near 0.693.](../../images/ser-signs.svg)

## Worked example 3: absolute, conditional or neither
<!-- bite: 32c89833-f6b7-436b-85dc-784f5ab297db -->

**(i) $\displaystyle\sum\frac{(-1)^{n+1}}{n}$ (ii) $\displaystyle\sum\frac{(-1)^{n+1}}{n^2}$ (iii) $\displaystyle\sum\frac{(-1)^{n+1}n}{n + 1}$**

**(i)** $b_n = \dfrac1n$ is positive, decreasing and goes to 0, so the series converges. Without the signs it is $\sum\dfrac1n$, which diverges. So it converges **conditionally**.

**(ii)** Without the signs it is $\sum\dfrac{1}{n^2}$, which converges. So it converges **absolutely**.

**(iii)** $\dfrac{n}{n + 1}$ goes to 1, not 0. The terms don't die, so it **diverges**. (Always do the first check first!)

![Running totals of the three series. The first closes in slowly, the second closes in fast, and the third keeps jumping by almost 1.](../../images/ser-ex9.svg)

## Worked example 4: how many terms do I need?
<!-- bite: e7a26f92-1174-4155-b935-dd9c06ace463 -->

**The series $1 - \dfrac14 + \dfrac19 - \dfrac{1}{16} + \cdots = \displaystyle\sum_{n=1}^\infty\frac{(-1)^{n+1}}{n^2}$ converges. How many terms give the total with a mistake of less than 0.01?**

If you stop after $n$ terms, the mistake is less than the next term, $b_{n+1}$. So make the next term 0.01 or less:

$$\begin{aligned}
b_{n+1} &\le 0.01 &&\text{put } b_{n+1} \text{ in} \\
\frac{1}{(n + 1)^2} &\le \frac{1}{100} &&\text{turn both sides over, so the sign turns too} \\
(n + 1)^2 &\ge 100 &&\text{take the square root of both sides} \\
n + 1 &\ge 10 &&\text{subtract 1 from both sides} \\
n &\ge 9
\end{aligned}$$

So $\mathbf{9}$ **terms** are enough. They add up to 0.8280, and the true total is 0.8225. The mistake is 0.0055 ✓.

![Running totals of the series for 1 to 9 terms, closing in on 0.8225, with a band 0.01 wide on each side.](../../images/ser-ex10.svg)

## Choosing a test
<!-- bite: 05f0a8c0-cf10-40de-b223-d242033499d9 -->

Ask these questions in order, and stop at the first yes:

1. Do the terms fail to go to 0? **Divergence test:** it diverges.
2. Is it geometric, or $\dfrac{1}{n^p}$? Use the rule for it.
3. Is there an $n!$ or an $r^n$? **Ratio test.**
4. Is the whole term to the power $n$? **Root test.**
5. Do the signs go $+, -, +, -$? **Alternating series test**, then check for absolute convergence.
6. Is it a fraction made of powers of $n$? **Comparison** or **limit comparison** with $\dfrac{1}{n^p}$.
7. Can you integrate it? **Integral test.**

## Seeing the choice
<!-- bite: 0ca584ff-8854-43fd-adad-68077002a952 -->

Follow the arrows down until you get a yes.

![A flowchart of the seven questions, each with a yes arrow to its test.](../../images/ser-choose.svg)

## Common pitfalls and traps
<!-- bite: 03d51e0c-1ee1-4716-8c71-935ff85872aa -->

1. **Deciding when the ratio test gives 1.** It has said nothing. Try another test.
2. **Cancelling factorials wrongly.** $\dfrac{(n + 1)!}{n!} = n + 1$, not $\dfrac{n + 1}{n}$.
3. **Forgetting the bars.** The ratio test uses $\left|\dfrac{a_{n+1}}{a_n}\right|$, so minus signs disappear.
4. **Using the alternating test when the terms don't die.** Check that $b_n$ goes to 0 first.
5. **Stopping at "it converges".** If the question asks "absolutely or conditionally?", test again without the signs.

## Check your understanding
<!-- bite: 5a1a4aa4-4bd4-439a-b9ba-96cd2b5e5c99 -->

1. <!-- q: mcq id="586e600d" -->
   Which test is the best first choice for $\displaystyle\sum\frac{5^n}{n!}$?

   - [ ] Integral test
   - [x] Ratio test
   - [ ] Divergence test
   - [ ] Alternating series test

   <details><summary>Answer</summary>

   There is a factorial and a power, and both cancel nicely in a ratio. The ratio is $\dfrac{5}{n + 1}$, which goes to 0, so the series converges.

   </details>

2. <!-- q: gap id="c3c3b4d4" answers="conditionally;absolutely" -->
   If $\sum a_n$ converges but $\sum |a_n|$ diverges, the series converges ___. If $\sum |a_n|$ converges, the series converges ___.

   <details><summary>Answer</summary>

   Conditional convergence depends on the minus signs. Absolute convergence doesn't need them.

   </details>

3. <!-- q: mcq id="bd8c03ae" -->
   The ratio test gives $L = 1$. What does that tell you?

   - [ ] The series converges
   - [ ] The series diverges
   - [x] Nothing, so try another test
   - [ ] The total is 1

   <details><summary>Answer</summary>

   $\sum\frac1n$ and $\sum\frac{1}{n^2}$ both give 1, and only the second converges.

   </details>

4. <!-- q: open id="e0c4e8fa" -->
   Someone says: "$\sum\dfrac{(-1)^n n}{2n + 1}$ converges, because the signs alternate." What did they forget?

   <details><summary>Answer</summary>

   The alternating series test also needs $b_n$ to go to 0. Here $\dfrac{n}{2n + 1}$ goes to $\dfrac12$, so the terms don't die, and the series **diverges** by the divergence test.

   </details>

## Check your understanding: worked problems
<!-- bite: a07fcfa6-1dac-4e2c-9a29-34a45c3a90c7 -->

1. <!-- q: exact id="91b924be" answer="0.4" accept="2/5" -->
   In the ratio test for $\displaystyle\sum_{n=1}^\infty \frac{2^n n^2}{5^n}$, what is $L$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{a_{n+1}}{a_n} &= \frac{2^{n+1}(n + 1)^2}{5^{n+1}} \times \frac{5^n}{2^n n^2} &&\text{cancel } 2^n \text{ and } 5^n \\
   &= \frac25 \times \frac{(n + 1)^2}{n^2} &&\text{the last part goes to 1} \\
   &\to \mathbf{\frac25}
   \end{aligned}$$

   $\frac25 < 1$, so the series converges.

   </details>

2. <!-- q: open id="afc387be" -->
   Does $\displaystyle\sum_{n=1}^\infty \frac{(-1)^{n+1}}{\sqrt n}$ converge absolutely, conditionally or not at all?

   <details><summary>Answer</summary>

   $\dfrac{1}{\sqrt n}$ is positive, decreasing and goes to 0, so by the alternating series test it converges. Without the signs it is $\sum\dfrac{1}{n^{1/2}}$, a p-series with $p = \frac12 \le 1$, which diverges. So it converges **conditionally**.

   </details>

3. <!-- q: exact id="81bce444" answer="0.25" accept="1/4" -->
   In the root test for $\displaystyle\sum_{n=1}^\infty\left(\frac{n + 3}{4n + 1}\right)^n$, what is $L$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \sqrt[n]{a_n} &= \frac{n + 3}{4n + 1} &&\text{divide top and bottom by } n \\
   &= \frac{1 + \frac3n}{4 + \frac1n} &&\text{let } n \to \infty \\
   &\to \mathbf{\frac14}
   \end{aligned}$$

   $\frac14 < 1$, so the series converges.

   </details>

4. <!-- q: exact id="c92702f5" answer="19" -->
   You add up the first $n$ terms of $1 - \dfrac12 + \dfrac13 - \dfrac14 + \cdots$ What is the smallest $n$ for which the next term is $\dfrac{1}{20}$ or less, so that the mistake is less than 0.05?

   <details><summary>Answer</summary>

   The next term is $\dfrac{1}{n + 1}$.

   $$\begin{aligned}
   \frac{1}{n + 1} &\le \frac{1}{20} &&\text{turn both sides over, so the sign turns too} \\
   n + 1 &\ge 20 &&\text{subtract 1 from both sides} \\
   n &\ge \mathbf{19}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: a75338a6-6c8f-48ae-9491-7342603801dc -->

1. <!-- card: id="3c1e4528" --> State the ratio test.

   <details><summary>Answer</summary>

   Let $L$ be the limit of $\left|\dfrac{a_{n+1}}{a_n}\right|$. $L < 1$: converges. $L > 1$: diverges. $L = 1$: no answer.

   </details>

2. <!-- card: id="1c043f66" --> What three things must $b_n$ do in the alternating series test?

   <details><summary>Answer</summary>

   Be positive, be decreasing, and go to 0.

   </details>

3. <!-- card: id="cd1f4297" --> What is the difference between absolute and conditional convergence?

   <details><summary>Answer</summary>

   Absolute: it still converges when every term is made positive. Conditional: it converges only with the minus signs.

   </details>

4. <!-- card: id="9b172c36" --> When do you use the root test?

   <details><summary>Answer</summary>

   When the whole term is something to the power $n$.

   </details>

## Before moving on
<!-- bite: 17497d78-30f1-49bf-8db9-b285501e7e85 -->

You are done when you can, with the lesson closed:

- [ ] Test $\sum\frac{n}{3^n}$ and $\sum\frac{n!}{10^n}$.
- [ ] Say why $\sum\frac{(-1)^{n+1}}{n}$ converges only conditionally.
- [ ] Choose a test for a series that you haven't seen before.

So far every term was a plain number. Now look at $1 + x + x^2 + x^3 + \cdots$. It is geometric with $r = x$, so it converges for some values of $x$ and not for others, and when it does, it equals $\dfrac{1}{1 - x}$. A function has turned into a sum! **Next:** [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]].

## Related
<!-- bite: e55902d3-23a9-4dd9-a559-396a1b867dcc -->

- [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]]: the first part
- [[mathematics/06-calculus/08-real-analysis/05-power-series-1|Power Series 1]]: where the ratio test does most of its work

## About this lesson
<!-- bite: dfe94cbe-2725-400d-9237-312dd7bf5f59 -->

**Level:** Foundation. **Covers:** the ratio, root and alternating series tests, absolute and conditional convergence, and choosing a test. Part 2 of 2 on series. Every number is checked, and every picture drawn, by `scripts/diagrams/series_100.py`.
