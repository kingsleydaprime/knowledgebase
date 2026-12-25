---
id: e2cb67d5-dcce-44f0-b0c2-d009a1a1a51c
---

# Sequences and Convergence 1: Finding and Proving a Limit

**A sequence is a list of numbers in a fixed order that goes on forever, and it converges if its numbers settle on one value.**

## Before you start
<!-- bite: cbd15420-9b8b-43db-8924-a2465aad96d5 -->

- You know what "gets closer and closer to a value" means: [[mathematics/06-calculus/02-calculus-1/02-limit-of-function/01-definition|The Limit of a Function]].
- You can solve an inequality such as $\dfrac3n < 0.1$: [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities in One Unknown]].

**What you will be able to do after this lesson:**

1. Write the terms of a sequence from its rule.
2. Find the limit of a sequence, or show that it has none.
3. Prove a limit with the exact definition.

## What a sequence is
<!-- bite: d93fe447-cfca-4bc8-a04a-c28116d9037e -->

Look at 2, 5, 8, 11, … What comes next? You said 14, because you saw the rule: add 3 each time. Each number in the list is a **term**. We write the first term as $a_1$, the second as $a_2$, and the one at place $n$ as $a_n$.

> **A sequence is a function whose inputs are the whole numbers 1, 2, 3, …, and whose output at $n$ is the term $a_n$.**

Relax, it only means this: give me a place number, and I give you back exactly one term. There are two common ways to give the rule:

- **A formula:** $a_n = 3n - 1$. Put $n = 4$ and you get $a_4 = 11$.
- **A step from the term before:** $a_1 = 2$ and $a_{n+1} = a_n + 3$. This is a **recursive** rule.

## Two famous kinds
<!-- bite: ee707e81-f7d0-4e90-be0e-2f583350ab06 -->

Two kinds are so common that they have names:

- **Arithmetic:** you *add* the same number $d$ each time. $a_n = a + (n - 1)d$, where $a$ is the first term.
- **Geometric:** you *multiply* by the same number $r$ each time. $a_n = ar^{n-1}$. For 3, 6, 12, 24, …, $a = 3$ and $r = 2$.

## Think of it like this
<!-- bite: bd090d69-fb24-4061-961b-037a35fe8c40 -->

Push a child on a swing, and then leave it alone. It goes far to one side, then not so far to the other, then a little less, and so on. After some time it is almost still, right in the middle. Write down how far it goes each time: that list is a sequence, and the middle is its **limit**.

![Dots showing how far a swing goes on each side. They jump above and below 0, but each one is closer to 0 than the last.](../../images/seq-swing.svg)

**Where the picture stops matching.** A real swing stops completely. A sequence never has to reach its limit. It only has to get as close as you like, and stay there.

## Finding the limit
<!-- bite: ff98511f-1d86-4517-a9f8-be5d625b3175 -->

If the terms settle on a number $L$ as $n$ grows, we say that the sequence **converges** to $L$, and we write:

> **$\displaystyle\lim_{n \to \infty} a_n = L$**

In words: "as $n$ runs away to infinity, $a_n$ closes in on $L$". If there is no such number, the sequence **diverges**.

## Facts that find most limits
<!-- bite: 6d23c088-b1ad-4cda-8484-258aa94759da -->

These facts do most of the work:

- $\dfrac1n$ goes to 0. So do $\dfrac{1}{n^2}$, $\dfrac{1}{\sqrt n}$ and any fixed number over a growing one.
- $r^n$ goes to 0 when $r$ is between $-1$ and 1. For example, $0.5^n$ is 0.5, 0.25, 0.125, …
- $r^n$ grows forever when $r > 1$.
- Limits can be added, subtracted, multiplied and divided, as long as you never divide by 0.

**For a fraction, use this trick:** divide the top and the bottom by the highest power of $n$ in the bottom. Everything left over the powers of $n$ dies.

## Worked example 1: a fraction
<!-- bite: 7206f9bb-6444-40f3-8cdb-50debad8160e -->

**Find $\displaystyle\lim_{n \to \infty}\frac{6n + 5}{2n + 1}$.**

The highest power of $n$ in the bottom is $n$ itself.

$$\begin{aligned}
a_n &= \frac{6n + 5}{2n + 1} &&\text{divide top and bottom by } n \\
&= \frac{6 + \frac5n}{2 + \frac1n} &&\text{let } n \to \infty\text{: } \tfrac5n \text{ and } \tfrac1n \text{ go to 0} \\
&\to \frac{6 + 0}{2 + 0} &&\text{divide} \\
&= \mathbf{3}
\end{aligned}$$

![Dots for (6n + 5)/(2n + 1), starting at 3.67 and coming down towards the dashed line at 3.](../../images/seq-ex1.svg)

Check with real terms: $a_1 = 3.67$, $a_{10} = 3.10$ and $a_{100} = 3.01$ ✓.

## Worked example 2: a power that dies
<!-- bite: afac21a7-3d84-4033-b6e4-c95b30766fcd -->

**A cup of tea at 100 °C stands in a room at 30 °C. After $n$ minutes its temperature is $T_n = 30 + 70(0.8)^n$. What does it settle on?**

$$\begin{aligned}
T_n &= 30 + 70(0.8)^n &&\text{let } n \to \infty\text{: } 0.8^n \text{ goes to 0} \\
&\to 30 + 70 \times 0 &&\text{multiply} \\
&= 30 + 0 &&\text{add} \\
&= \mathbf{30}
\end{aligned}$$

![Dots for the temperature of the tea, starting at 86 °C and falling towards the dashed line at 30 °C.](../../images/seq-ex2.svg)

The tea cools to 30 °C, the temperature of the room. After 1 minute it is at 86 °C, after 10 minutes at 37.5 °C, and after 30 minutes at 30.1 °C.

## Worked example 3: infinity minus infinity
<!-- bite: cfaff995-94cd-4c91-9711-a5f71b43da4a -->

**Find $\displaystyle\lim_{n \to \infty}\left(\sqrt{n^2 + 6n} - n\right)$.**

Both parts grow forever. Is the answer 0, then? No. $\infty - \infty$ tells you nothing until you rewrite it. The trick is to multiply by $\sqrt{n^2 + 6n} + n$ on the top and the bottom, because $(x - y)(x + y) = x^2 - y^2$ removes the root.

$$\begin{aligned}
a_n &= \sqrt{n^2 + 6n} - n &&\text{multiply top and bottom by } \sqrt{n^2 + 6n} + n \\
&= \frac{(n^2 + 6n) - n^2}{\sqrt{n^2 + 6n} + n} &&\text{subtract on the top} \\
&= \frac{6n}{\sqrt{n^2 + 6n} + n} &&\text{divide top and bottom by } n \\
&= \frac{6}{\sqrt{1 + \frac6n} + 1} &&\text{let } n \to \infty\text{: } \tfrac6n \text{ goes to 0} \\
&\to \frac{6}{\sqrt1 + 1} &&\text{add, then divide} \\
&= \mathbf{3}
\end{aligned}$$

When the bottom was divided by $n$, the $n$ went inside the root as $n^2$: $\dfrac{\sqrt{n^2 + 6n}}{n} = \sqrt{\dfrac{n^2 + 6n}{n^2}} = \sqrt{1 + \dfrac6n}$.

![Dots for √(n² + 6n) − n, starting at 1.65 and climbing towards the dashed line at 3.](../../images/seq-ex3.svg)

## Worked example 4: some that settle and some that don't
<!-- bite: 9656b3a1-1dd1-4b23-846c-df2d0f5af4f8 -->

**Does each one converge? (i) $a_n = n^2$ (ii) $a_n = (-1)^n$ (iii) $a_n = \dfrac{(-1)^n}{n}$**

**(i)** 1, 4, 9, 16, … grows past every number. It **diverges**.

**(ii)** $-1, 1, -1, 1, \ldots$ never grows, but it never settles either. It keeps jumping between two values. It **diverges**.

**(iii)** $-1, \frac12, -\frac13, \frac14, \ldots$ also jumps, but the jumps shrink. Every term lies between $-\dfrac1n$ and $\dfrac1n$, and both of those go to 0. The term is squeezed between them, so it goes to 0 too. It **converges** to 0.

![Three pictures. n² shoots up. (−1)ⁿ jumps between −1 and 1 forever. (−1)ⁿ/n jumps too, but closes in on 0.](../../images/seq-ex4.svg)

The trick in (iii) is called the **squeeze theorem**: if $b_n \le a_n \le c_n$, and both outside ones go to $L$, then $a_n$ goes to $L$.

## The exact meaning of a limit
<!-- bite: 9409a952-6e23-4a06-ba80-4c98a1f94ae3 -->

"Gets close" is not good enough for a proof. How close? Think of it as an argument with a stubborn friend. The friend names a tiny distance. You must name a place in the list after which **every** term is closer to $L$ than that.

> **The sequence $a_n$ converges to $L$ if, for every number $\varepsilon > 0$, there is a whole number $N$ such that $|a_n - L| < \varepsilon$ for every $n > N$.**

## Unpacking the definition
<!-- bite: 2b015c42-9eac-4025-91f4-8e73a5f33aa4 -->

Okay, breathe. Take it one piece at a time:

- $\varepsilon$ is the Greek letter *epsilon*. It is the tiny distance that your friend names.
- $|a_n - L|$ is the distance from the term to the limit. The two bars mean "ignore any minus sign".
- $N$ is your reply: the place after which all the terms are close enough.

![Dots closing in on a limit L, with a band from L − ε to L + ε. After place N, every dot is inside the band.](../../images/seq-epsilon.svg)

A smaller $\varepsilon$ needs a bigger $N$. That's fine. You only need to have an answer every time.

## Worked example 5: how far along?
<!-- bite: b3a75148-a8b2-4784-a63d-782b245e57d9 -->

**Let $a_n = \dfrac{2n + 3}{n}$, whose limit is 2. After which place are all the terms within 0.1 of 2? Within 0.01? Prove the limit.**

First work out the distance:

$$\begin{aligned}
|a_n - L| &= \left|\frac{2n + 3}{n} - 2\right| &&\text{split the fraction: } \tfrac{2n}{n} + \tfrac3n \\
&= \left|2 + \frac3n - 2\right| &&\text{subtract} \\
&= \frac3n
\end{aligned}$$

Now ask when it is smaller than $\varepsilon$:

$$\begin{aligned}
\frac3n &< \varepsilon &&\text{multiply both sides by } n \\
3 &< \varepsilon n &&\text{divide both sides by } \varepsilon \\
\frac{3}{\varepsilon} &< n
\end{aligned}$$

- For $\varepsilon = 0.1$: $n > \dfrac{3}{0.1} = 30$, so $\mathbf{N = 30}$.
- For $\varepsilon = 0.01$: $n > \dfrac{3}{0.01} = 300$, so $\mathbf{N = 300}$.

**The proof.** For any $\varepsilon > 0$, choose a whole number $N \ge \dfrac3\varepsilon$. If $n > N$, then $|a_n - 2| = \dfrac3n < \dfrac3N \le \varepsilon$. So the limit is 2.

![Dots for (2n + 3)/n with a band 0.1 above and below 2. Every dot after n = 30 is inside the band.](../../images/seq-ex5.svg)

## Worked example 6: a proof with a longer bottom
<!-- bite: 77fad648-f102-43a2-8562-72cf8ad8cb9c -->

**Prove that $\displaystyle\lim_{n \to \infty}\frac{3n + 1}{n + 2} = 3$, and find an $N$ for $\varepsilon = 0.05$.**

$$\begin{aligned}
|a_n - L| &= \left|\frac{3n + 1}{n + 2} - 3\right| &&\text{put 3 over the same bottom} \\
&= \left|\frac{3n + 1 - 3(n + 2)}{n + 2}\right| &&\text{open the bracket} \\
&= \left|\frac{3n + 1 - 3n - 6}{n + 2}\right| &&\text{collect like terms} \\
&= \left|\frac{-5}{n + 2}\right| &&\text{the bars remove the minus sign} \\
&= \frac{5}{n + 2}
\end{aligned}$$

$$\begin{aligned}
\frac{5}{n + 2} &< \varepsilon &&\text{multiply both sides by } n + 2 \\
5 &< \varepsilon(n + 2) &&\text{divide both sides by } \varepsilon \\
\frac5\varepsilon &< n + 2 &&\text{subtract 2 from both sides} \\
\frac5\varepsilon - 2 &< n
\end{aligned}$$

So for any $\varepsilon > 0$, any whole number $N \ge \dfrac5\varepsilon - 2$ (and at least 1) works, and the limit is 3. For $\varepsilon = 0.05$: $\dfrac{5}{0.05} - 2 = 100 - 2$, so $\mathbf{N = 98}$.

![Dots for (3n + 1)/(n + 2) climbing towards 3, with a band 0.05 below it. The dots enter the band after n = 98.](../../images/seq-ex6.svg)

## Worked example 7: a square at the bottom
<!-- bite: fb11a71e-c4e2-4742-ba56-3224fe70f3ad -->

**Prove that $a_n = \dfrac{5}{n^2}$ goes to 0, and find an $N$ for $\varepsilon = 0.0005$.**

The limit is $L = 0$, so the distance is the term itself:

$$\begin{aligned}
|a_n - L| &= \left|\frac{5}{n^2} - 0\right| &&\text{subtract} \\
&= \frac{5}{n^2}
\end{aligned}$$

$$\begin{aligned}
\frac{5}{n^2} &< \varepsilon &&\text{multiply both sides by } n^2 \\
5 &< \varepsilon n^2 &&\text{divide both sides by } \varepsilon \\
\frac5\varepsilon &< n^2 &&\text{take the square root of both sides} \\
\sqrt{\frac5\varepsilon} &< n
\end{aligned}$$

So for any $\varepsilon > 0$, any whole number $N \ge \sqrt{\dfrac5\varepsilon}$ works, and the limit is 0. For $\varepsilon = 0.0005$: $\sqrt{\dfrac{5}{0.0005}} = \sqrt{10\,000}$, so $\mathbf{N = 100}$.

![Dots for 5/n² falling to 0, with a band 0.0005 above 0. The dots enter the band after n = 100.](../../images/seq-ex12.svg)

## Common pitfalls and traps
<!-- bite: 7b53121b-fd3b-4419-83a2-9d852a082fc3 -->

1. **Saying $\infty - \infty = 0$ or $\dfrac\infty\infty = 1$.** Rewrite first, as in Worked examples 1 and 3.
2. **Dividing by the wrong power.** Use the highest power of $n$ in the **bottom**, and divide every term by it.
3. **Thinking that the limit must be reached.** $\dfrac1n$ goes to 0 and is never 0.
4. **Choosing $N$ before $\varepsilon$.** Your friend speaks first. $N$ is your answer, so it depends on $\varepsilon$.
5. **Putting $n < \frac{3}{\varepsilon}$.** Small distances are far along the list, so $n$ must be **bigger** than something.

## Check your understanding
<!-- bite: 3ed936e2-21b9-440f-95b3-e7df468bacfa -->

1. <!-- q: mcq id="f94ed60e" -->
   Which of these sequences converge? Choose all that apply.

   - [x] $a_n = 5 + 0.9^n$
   - [ ] $a_n = 1.1^n$
   - [x] $a_n = \dfrac{(-1)^n}{n^2}$
   - [ ] $a_n = 3 + (-1)^n$

   <details><summary>Answer</summary>

   $0.9^n$ goes to 0, so the first goes to 5. The third jumps, but its jumps shrink to 0. $1.1^n$ grows forever, and the last one jumps between 2 and 4.

   </details>

2. <!-- q: gap id="04d89b8a" answers="diverges;converges" -->
   If the terms have no single number to settle on, the sequence ___. If they do, it ___.

   <details><summary>Answer</summary>

   Growing forever and jumping forever are both ways to diverge.

   </details>

3. <!-- q: mcq id="17f013d7" -->
   In the exact definition, what does $\varepsilon$ stand for?

   - [ ] The limit
   - [ ] The place after which all terms are close enough
   - [x] How close to the limit the terms must be
   - [ ] The first term

   <details><summary>Answer</summary>

   It is the tiny distance that the other person names. The place is $N$, and the limit is $L$.

   </details>

4. <!-- q: open id="5628b910" -->
   A sequence has the rule $a_1 = 5$, $a_{n+1} = 2a_n - 3$. Write its first four terms, and say whether it seems to converge.

   <details><summary>Answer</summary>

   $a_1 = 5$, $a_2 = 2 \times 5 - 3 = 7$, $a_3 = 2 \times 7 - 3 = 11$ and $a_4 = 2 \times 11 - 3 = 19$. The jumps are 2, 4 and 8, and they double every time, so it grows forever. It **diverges**.

   </details>

## Check your understanding: worked problems
<!-- bite: 74d1bc70-577c-4a2d-ace7-27d08df77c74 -->

1. <!-- q: exact id="4859e9d2" answer="2" -->
   Find $\displaystyle\lim_{n \to \infty}\frac{8n^2 - n}{4n^2 + 7}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   a_n &= \frac{8n^2 - n}{4n^2 + 7} &&\text{divide top and bottom by } n^2 \\
   &= \frac{8 - \frac1n}{4 + \frac{7}{n^2}} &&\text{let } n \to \infty \\
   &\to \frac84 &&\text{divide} \\
   &= \mathbf{2}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="c1ce9f62" answer="5" -->
   Find $\displaystyle\lim_{n \to \infty}\left(\sqrt{n^2 + 10n} - n\right)$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   a_n &= \sqrt{n^2 + 10n} - n &&\text{multiply top and bottom by } \sqrt{n^2 + 10n} + n \\
   &= \frac{10n}{\sqrt{n^2 + 10n} + n} &&\text{divide top and bottom by } n \\
   &= \frac{10}{\sqrt{1 + \frac{10}{n}} + 1} &&\text{let } n \to \infty \\
   &\to \frac{10}{2} &&\text{divide} \\
   &= \mathbf{5}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="95653983" answer="200" -->
   For $a_n = \dfrac{4n - 2}{n}$, the limit is 4. What is the smallest whole number $N$ such that $|a_n - 4| < 0.01$ for every $n > N$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   |a_n - 4| &= \left|4 - \frac2n - 4\right| &&\text{subtract} \\
   &= \frac2n
   \end{aligned}$$

   We need $\dfrac2n < 0.01$, so $n > \dfrac{2}{0.01} = 200$. At $n = 200$ the distance is exactly 0.01, which is not less than 0.01, so $\mathbf{N = 200}$.

   </details>

4. <!-- q: exact id="028e9a67" answer="12" -->
   A pot of soup has temperature $T_n = 12 + 60(0.7)^n$ degrees, $n$ minutes after it goes into a cold room. What temperature does it settle on?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T_n &= 12 + 60(0.7)^n &&\text{let } n \to \infty\text{: } 0.7^n \text{ goes to 0} \\
   &\to 12 + 60 \times 0 &&\text{multiply, then add} \\
   &= \mathbf{12}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 81294af3-0fb5-4e65-befb-8a3b4acfea7f -->

1. <!-- card: id="7d971443" --> What is a sequence?

   <details><summary>Answer</summary>

   A list of numbers in a fixed order: a function whose inputs are 1, 2, 3, …

   </details>

2. <!-- card: id="cc84fcf9" --> What does it mean, exactly, for $a_n$ to converge to $L$?

   <details><summary>Answer</summary>

   For every $\varepsilon > 0$ there is a whole number $N$ such that $|a_n - L| < \varepsilon$ for every $n > N$.

   </details>

3. <!-- card: id="411bec2f" --> When does $r^n$ go to 0?

   <details><summary>Answer</summary>

   When $r$ is between $-1$ and 1.

   </details>

4. <!-- card: id="f351b04c" --> How do you find the limit of a fraction made of powers of $n$?

   <details><summary>Answer</summary>

   Divide the top and the bottom by the highest power of $n$ in the bottom, and let the small parts go to 0.

   </details>

## Before moving on
<!-- bite: de2e33ea-26b0-4cdd-a75c-f72ae5f9813a -->

You are done when you can, with the lesson closed:

- [ ] Find $\lim \frac{6n + 5}{2n + 1}$ and $\lim(\sqrt{n^2 + 6n} - n)$.
- [ ] Say in your own words what $\varepsilon$ and $N$ are.
- [ ] Prove that $\lim \frac{2n + 3}{n} = 2$.

Every proof here had $L$ in it, so you needed to know the limit before you started. What if you don't? What if all you have is a rule like $a_{n+1} = \sqrt{6 + a_n}$? There are two clever ways round that. **Next:** [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]].

## Related
<!-- bite: c3a3d58c-7ae9-4f2d-b953-206195ac51ef -->

- [[mathematics/06-calculus/08-real-analysis/02-sequences-and-convergence-2|Sequences and Convergence 2]]: the second part
- [[mathematics/06-calculus/02-calculus-1/05-precise-definition/01-epsilon-delta|The Precise Definition]]: the same argument with a stubborn friend, for functions

## About this lesson
<!-- bite: a2bfcaa1-bb0f-4fa8-aa3c-a92b5c5f6d8b -->

**Level:** Foundation. **Covers:** formulas and recursive rules, limits of sequences, and the exact definition with $\varepsilon$ and $N$. Part 1 of 2 on sequences. Every number is checked, and every picture drawn, by `scripts/diagrams/series_100.py`.
