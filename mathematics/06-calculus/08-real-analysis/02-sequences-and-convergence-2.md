---
id: 77ae7f33-6e8a-4d62-a774-a425f0e60afd
---

---
---

# Sequences and Convergence 2: Monotonic Sequences and the Cauchy Criterion

**You can prove that a sequence converges without knowing what it converges to.**

## Before you start
<!-- bite: 253396df-5b5b-4c38-8a1a-7eced95d88b2 -->

- You can find a limit, and you know what $\varepsilon$ and $N$ mean: [[mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1|Sequences and Convergence 1]].
- You can prove something for every whole number, step by step: [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]] (for one example).

**What you will be able to do after this lesson:**

1. Show that a sequence always rises, or always falls.
2. Use that to prove that it converges.
3. Find the limit of a sequence that is built from its own last term.
4. Use the Cauchy criterion to prove that a sequence converges or diverges.

## Sequences that go one way
<!-- bite: d542af27-ade0-4cbf-aa54-36e5a22bb7bd -->

In the last lesson you had to know $L$ before you could prove anything. What if you have no idea what $L$ is? Then look at which way the sequence is going.

> **A sequence is monotonic if it is increasing ($a_{n+1} \ge a_n$ for every $n$) or decreasing ($a_{n+1} \le a_n$ for every $n$).**

**Monotonic** just means "one direction only". It never turns back.

## A floor and a ceiling
<!-- bite: d155eea6-37ad-475a-b7a0-a6fabe1ec1fd -->

Going one way isn't enough by itself, because 1, 2, 3, 4, … goes up forever. We also need something to stop it.

> **A sequence is bounded if there are two numbers $m$ and $M$ with $m \le a_n \le M$ for every $n$.**

**Bounded** means that it has a floor $m$ and a ceiling $M$, and never breaks through either one.

## Two tests for the direction
<!-- bite: bb286afa-b3f1-4092-959c-c7cc8ccc2672 -->

There are two easy tests for the direction:

- **Subtract:** if $a_{n+1} - a_n$ is always positive, it is increasing. If always negative, it is decreasing.
- **Divide** (when all the terms are positive): if $\dfrac{a_{n+1}}{a_n}$ is more than 1, it is increasing. If less than 1, it is decreasing. This one is best for powers and factorials.

![Two sequences. The left one climbs towards a dashed ceiling and never crosses it. The right one falls towards a dashed floor.](../../images/seq-monotone.svg)

## Worked example 1: subtract to find the direction
<!-- bite: f0e38120-d942-4e7b-b95d-9232474a229b -->

**Show that $a_n = \dfrac{n}{n + 2}$ is increasing and bounded.**

The next term has $n + 1$ wherever this one has $n$: $a_{n+1} = \dfrac{n + 1}{n + 3}$.

$$\begin{aligned}
a_{n+1} - a_n &= \frac{n + 1}{n + 3} - \frac{n}{n + 2} &&\text{use one bottom} \\
&= \frac{(n + 1)(n + 2) - n(n + 3)}{(n + 3)(n + 2)} &&\text{open the brackets on the top} \\
&= \frac{n^2 + 3n + 2 - n^2 - 3n}{(n + 3)(n + 2)} &&\text{collect like terms} \\
&= \frac{2}{(n + 3)(n + 2)}
\end{aligned}$$

That is always positive, so the sequence is **increasing**.

**Bounded:** it starts at $a_1 = \frac13$ and only climbs, so $\frac13$ is a floor. The top is always less than the bottom, so 1 is a ceiling: $\frac13 \le a_n < 1$.

![Dots for n/(n + 2): 0.33, 0.5, 0.6, 0.67 and on, climbing below the ceiling at 1.](../../images/seq-ex7.svg)

## Worked example 2: divide to find the direction
<!-- bite: 06378fc0-7ee4-4733-949e-03d92d5697a1 -->

**Is $a_n = \dfrac{3^n}{n!}$ increasing or decreasing?**

$n!$ is read "$n$ factorial". It means multiply all the whole numbers from 1 to $n$: $4! = 1 \times 2 \times 3 \times 4 = 24$. So $(n + 1)! = (n + 1) \times n!$.

$$\begin{aligned}
\frac{a_{n+1}}{a_n} &= \frac{3^{n+1}}{(n + 1)!} \div \frac{3^n}{n!} &&\text{turn the second one over and multiply} \\
&= \frac{3^{n+1}}{(n + 1)!} \times \frac{n!}{3^n} &&\text{cancel } 3^n \\
&= \frac{3 \times n!}{(n + 1)!} &&\text{cancel } n! \\
&= \frac{3}{n + 1}
\end{aligned}$$

- At $n = 1$ it is $\frac32$, so the sequence goes up.
- At $n = 2$ it is 1, so $a_3 = a_2$.
- From $n = 3$ on, it is less than 1, so the sequence goes down.

So it is **decreasing from the second term onwards**. That's enough, because a limit only cares about what happens in the long run. All the terms are positive, so 0 is a floor.

![Dots for 3ⁿ/n!: 3, 4.5, 4.5, 3.38, 2.03, 1.01 and on, falling towards 0.](../../images/seq-ex8.svg)

## Going one way with a wall in front
<!-- bite: cd143ebb-881b-4c04-b0c3-2cb14070c45b -->

You are climbing a staircase in the dark, and there is a ceiling somewhere above you. You never step down, and you can't pass the ceiling. So your steps must get smaller and smaller, and you settle at some height.

> **Monotone convergence theorem: every bounded monotonic sequence converges.**

- Increasing, with a ceiling: it converges.
- Decreasing, with a floor: it converges.

So $\dfrac{n}{n + 2}$ and $\dfrac{3^n}{n!}$ both converge, and we know it before finding any limit.

![An increasing sequence under a ceiling. Its steps get smaller, and it settles at a limit L, which may be lower than the ceiling.](../../images/seq-mct.svg)

## Which ceiling is the limit?
<!-- bite: 2362f75e-ee67-4448-8bbe-941b674351da -->

**Watch out:** the ceiling doesn't have to be the limit. 100 is also a ceiling for $\dfrac{n}{n + 2}$, but the limit is 1. The limit is the **lowest** ceiling, which is called the **least upper bound** or **supremum**.

## Worked example 3: a rule that feeds itself
<!-- bite: 88f6bf57-be7e-4b0e-b522-a955272d47df -->

**Let $a_1 = 1$ and $a_{n+1} = \sqrt{6 + a_n}$. Show that it converges, and find the limit.**

The first terms are 1, 2.646, 2.940, 2.990, 2.998. It looks like it's climbing to 3. Now prove it.

**It has a ceiling of 3.** $a_1 = 1$ is below 3. And if any term is below 3, the next one is too, because $\sqrt{6 + a_n} < \sqrt{6 + 3} = 3$. So no term ever reaches 3. (This is a proof by induction.)

**It is increasing.** All the terms are positive, so we can compare squares:

$$\begin{aligned}
a_{n+1}^2 - a_n^2 &= 6 + a_n - a_n^2 &&\text{factorise} \\
&= (3 - a_n)(2 + a_n)
\end{aligned}$$

Both brackets are positive, because $0 < a_n < 3$. So $a_{n+1} > a_n$.

Increasing with a ceiling, so it **converges**. Call the limit $L$. In the long run $a_n$ and $a_{n+1}$ are both $L$:

$$\begin{aligned}
L &= \sqrt{6 + L} &&\text{square both sides} \\
L^2 &= 6 + L &&\text{bring everything to one side} \\
L^2 - L - 6 &= 0 &&\text{factorise} \\
(L - 3)(L + 2) &= 0
\end{aligned}$$

So $L = 3$ or $L = -2$. The terms are positive, so $\mathbf{L = 3}$.

![Dots for the sequence 1, 2.646, 2.940, 2.990, climbing to the dashed line at 3.](../../images/seq-ex9.svg)

## The Cauchy criterion
<!-- bite: 3b2b3a44-bff7-40a2-8143-0ccb24f6daaf -->

There is one more way, and it needs no limit and no direction. Suppose two friends are lost in a market and are both walking to the same meeting point. You don't know where the point is. But if you see that they get closer and closer **to each other**, and stay close, you know that they are going to the same place.

> **A sequence is a Cauchy sequence if, for every $\varepsilon > 0$, there is a whole number $N$ such that $|a_m - a_n| < \varepsilon$ for all $m, n > N$.**

## What the definition is saying
<!-- bite: 2c6e77a5-1178-4ca2-b394-0fd343589e33 -->

Compare it with the definition of a limit. $L$ has gone. In its place is a second term, $a_m$. In words: after place $N$, **any two** terms are closer together than $\varepsilon$. (Cauchy was a French mathematician. Say "koh-shee".)

> **Cauchy criterion: a sequence of real numbers converges if and only if it is a Cauchy sequence.**

"If and only if" means that it works both ways. A Cauchy sequence converges, and a sequence that isn't Cauchy diverges.

## Worked example 4: show that it is Cauchy
<!-- bite: 287a7f36-d274-49e0-bb7a-13046643c38b -->

**Show that $a_n = \dfrac{n + 4}{n}$ is a Cauchy sequence.**

Write it as $a_n = 1 + \dfrac4n$. Take two places, with $m > n$.

$$\begin{aligned}
|a_m - a_n| &= \left|1 + \frac4m - 1 - \frac4n\right| &&\text{subtract the 1s} \\
&= \left|\frac4m - \frac4n\right| &&\tfrac4n \text{ is the bigger one, so turn it round} \\
&= \frac4n - \frac4m &&\text{leaving out } \tfrac4m \text{ makes it bigger} \\
&< \frac4n
\end{aligned}$$

So we need $\dfrac4n < \varepsilon$, which means $n > \dfrac4\varepsilon$. For any $\varepsilon > 0$, choose a whole number $N \ge \dfrac4\varepsilon$. Then $|a_m - a_n| < \varepsilon$ for all $m > n > N$, so it is a **Cauchy sequence**, and it converges.

For $\varepsilon = 0.01$, $N = \dfrac{4}{0.01} = \mathbf{400}$.

![Dots for 1 + 4/n. Two dots far along the list are marked, and the gap between them is less than 4/n.](../../images/seq-ex10.svg)

## Worked example 5: jumping forever
<!-- bite: 16237823-7033-408a-89f6-ab097214088d -->

**Show that $a_n = (-1)^n$ diverges, using the Cauchy criterion.**

Take any place $n$ and the very next one. One of them is 1 and the other is $-1$:

$$\begin{aligned}
|a_{n+1} - a_n| &= |1 - (-1)| &&\text{subtract} \\
&= \mathbf{2}
\end{aligned}$$

That is true however far you go. So for $\varepsilon = 1$ there is no $N$ after which all the terms are within 1 of each other. It is **not Cauchy**, so it **diverges**.

![Left, a Cauchy sequence: after place N, all the dots fit in a thin band. Right, (−1)ⁿ, whose neighbouring dots are always 2 apart.](../../images/seq-cauchy.svg)

## Worked example 6: show that it isn't Cauchy
<!-- bite: 9d408020-beed-423c-90a1-373530fbc427 -->

**Let $S_n = 1 + \dfrac12 + \dfrac13 + \cdots + \dfrac1n$. Show that it diverges.**

The gap between neighbours is only $\dfrac{1}{n + 1}$, and that goes to 0. It looks as if it must settle. But Cauchy says **any two** terms, not just neighbours. So compare place $n$ with place $2n$:

$$\begin{aligned}
S_{2n} - S_n &= \frac{1}{n + 1} + \frac{1}{n + 2} + \cdots + \frac{1}{2n} &&\text{the last one is the smallest; use it for all } n \text{ of them} \\
&\ge n \times \frac{1}{2n} &&\text{cancel } n \\
&= \mathbf{\frac12}
\end{aligned}$$

However far you go, there are two terms at least $\frac12$ apart. For $\varepsilon = \frac12$ no $N$ works. So it is **not Cauchy**, and it **diverges**.

![Dots for the sums S₁, S₂, S₄, S₈ and S₁₆. Every time the place doubles, the sum climbs by at least one half.](../../images/seq-ex11.svg)

## Common pitfalls and traps
<!-- bite: cbd629c2-d6b5-4a4c-aad9-04ff51b55fe9 -->

1. **Thinking that bounded means convergent.** $(-1)^n$ stays between $-1$ and 1 and never settles. You need bounded **and** monotonic.
2. **Solving $L = \sqrt{6 + L}$ before proving that a limit exists.** Try it on $a_1 = 1$, $a_{n+1} = 2a_n$. You get $L = 2L$, so $L = 0$, but the terms are 1, 2, 4, 8, …
3. **Checking only neighbours for Cauchy.** Worked example 6 shows why that isn't enough.
4. **Testing the direction with two or three terms.** Three terms going up prove nothing. Subtract or divide with $n$.
5. **Taking any ceiling to be the limit.** 100 is a ceiling for $\dfrac{n}{n + 2}$, but the limit is 1.

## Check your understanding
<!-- bite: e10675b9-63b5-4202-b18d-adb25bc08314 -->

1. <!-- q: gap id="1960ba06" answers="increasing;bounded" -->
   A sequence with $a_{n+1} \ge a_n$ for every $n$ is ___. If it also never passes some ceiling, it is ___ above, and so it must converge.

   <details><summary>Answer</summary>

   This is the monotone convergence theorem: one direction and a wall in front means that it settles.

   </details>

2. <!-- q: mcq id="e874c0cb" -->
   What does the Cauchy criterion let you do that the definition of a limit doesn't?

   - [ ] Find the limit
   - [x] Prove that a sequence converges without knowing its limit
   - [ ] Prove that a sequence is increasing
   - [ ] Check only two terms

   <details><summary>Answer</summary>

   The definition of a limit has $L$ in it. The Cauchy criterion only compares terms with each other.

   </details>

3. <!-- q: open id="e3f7f3cb" -->
   A student says: "$\sin n$ is always between $-1$ and 1, so the sequence $\sin 1, \sin 2, \sin 3, \ldots$ converges." What is wrong with the reasoning?

   <details><summary>Answer</summary>

   Being bounded isn't enough. The theorem needs the sequence to be monotonic as well, and $\sin n$ keeps going up and down. (In fact it never settles.)

   </details>

4. <!-- q: mcq id="e209167f" -->
   A sequence is decreasing, and every term is positive. What must be true?

   - [ ] It converges to 0
   - [x] It converges to some number that is 0 or more
   - [ ] It may diverge
   - [ ] It reaches 0 in the end

   <details><summary>Answer</summary>

   It goes one way and 0 is a floor, so it converges. But the limit can be above 0: $3 + \dfrac1n$ is positive and decreasing, and goes to 3.

   </details>

## Check your understanding: worked problems
<!-- bite: 3a77a654-4447-4a30-a944-7a81ba2fff5a -->

1. <!-- q: open id="e0acc03e" -->
   Show that $a_n = \dfrac{2n + 1}{n + 1}$ is increasing and bounded, and find its limit.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   a_{n+1} - a_n &= \frac{2n + 3}{n + 2} - \frac{2n + 1}{n + 1} &&\text{use one bottom} \\
   &= \frac{(2n + 3)(n + 1) - (2n + 1)(n + 2)}{(n + 2)(n + 1)} &&\text{open the brackets} \\
   &= \frac{2n^2 + 5n + 3 - 2n^2 - 5n - 2}{(n + 2)(n + 1)} &&\text{collect like terms} \\
   &= \frac{1}{(n + 2)(n + 1)}
   \end{aligned}$$

   This is positive, so it is **increasing**. $a_n = 2 - \dfrac{1}{n + 1}$, so every term is below 2, and none is below $a_1 = \frac32$. It is **bounded**. As $\dfrac{1}{n + 1}$ goes to 0, the limit is **2**.

   </details>

2. <!-- q: exact id="5a09493d" answer="4" -->
   A sequence has $a_1 = 1$ and $a_{n+1} = \sqrt{12 + a_n}$. It is increasing and never passes 4, so it converges. Find its limit.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   L &= \sqrt{12 + L} &&\text{square both sides} \\
   L^2 &= 12 + L &&\text{bring everything to one side} \\
   L^2 - L - 12 &= 0 &&\text{factorise} \\
   (L - 4)(L + 3) &= 0
   \end{aligned}$$

   The terms are positive, so $\mathbf{L = 4}$, not $-3$.

   </details>

3. <!-- q: mcq id="44fcebcd" -->
   For $a_n = \dfrac{5^n}{n!}$, the ratio $\dfrac{a_{n+1}}{a_n}$ is $\dfrac{5}{n + 1}$. From which term on does the sequence only go down?

   - [ ] From $a_1$
   - [ ] From $a_3$
   - [x] From $a_5$
   - [ ] Never

   <details><summary>Answer</summary>

   The ratio is less than 1 when $n + 1 > 5$, so when $n \ge 5$. At $n = 4$ it is exactly 1, so $a_5 = a_4$. From $a_5$ on, each term is smaller than the last.

   </details>

4. <!-- q: exact id="9300e775" answer="600" -->
   For $a_n = 2 + \dfrac6n$ we have $|a_m - a_n| < \dfrac6n$ whenever $m > n$. Using this, which $N$ makes any two terms after place $N$ closer than 0.01?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac6n &< \varepsilon &&\text{put } \varepsilon = 0.01 \text{ in} \\
   \frac6n &< 0.01 &&\text{multiply both sides by } n \\
   6 &< 0.01n &&\text{divide both sides by } 0.01 \\
   600 &< n
   \end{aligned}$$

   So $\mathbf{N = 600}$.

   </details>

## Flashcards
<!-- bite: d51d71ef-112d-4cad-830a-5997e98fbcbd -->

1. <!-- card: id="f41488b4" --> State the monotone convergence theorem.

   <details><summary>Answer</summary>

   Every bounded monotonic sequence converges.

   </details>

2. <!-- card: id="73462cf4" --> What is a Cauchy sequence?

   <details><summary>Answer</summary>

   One where, for every $\varepsilon > 0$, there is an $N$ with $|a_m - a_n| < \varepsilon$ for all $m, n > N$.

   </details>

3. <!-- card: id="43cbf172" --> What are the two ways to test the direction of a sequence?

   <details><summary>Answer</summary>

   Look at the sign of $a_{n+1} - a_n$, or, for positive terms, compare $\dfrac{a_{n+1}}{a_n}$ with 1.

   </details>

4. <!-- card: id="656bfbee" --> What does "bounded" mean?

   <details><summary>Answer</summary>

   There is a floor $m$ and a ceiling $M$ with $m \le a_n \le M$ for every $n$.

   </details>

## Before moving on
<!-- bite: d96fb203-0451-49e7-8c03-973b757b360b -->

You are done when you can, with the lesson closed:

- [ ] Show that $\frac{n}{n + 2}$ is increasing.
- [ ] Show that $a_1 = 1$, $a_{n+1} = \sqrt{6 + a_n}$ converges to 3.
- [ ] Say in your own words what a Cauchy sequence is.
- [ ] Explain why small gaps between neighbours aren't enough.

In Worked example 6 the terms of the sequence were **sums**: 1, then $1 + \frac12$, then $1 + \frac12 + \frac13$. Adding up a list that never ends has its own name and its own set of tests. **Next:** [[mathematics/06-calculus/08-real-analysis/03-series-and-convergence-tests-1|Series and Convergence Tests 1]].

## Related
<!-- bite: f78ad80a-70dd-4fda-aaa7-826ebd6a6566 -->

- [[mathematics/06-calculus/08-real-analysis/01-sequences-and-convergence-1|Sequences and Convergence 1]]: the first part
- [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]]: the proof used in Worked example 3

## About this lesson
<!-- bite: bd06d4f0-f741-4a5b-901e-c81de29cd67d -->

**Level:** Foundation. **Covers:** monotonic and bounded sequences, the monotone convergence theorem, recursive sequences and the Cauchy criterion. Part 2 of 2 on sequences. Every number is checked, and every picture drawn, by `scripts/diagrams/series_100.py`.
