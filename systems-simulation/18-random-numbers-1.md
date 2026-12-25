---
id: f46baa65-947b-4fa1-9e4c-74546ea4019d
---

# Random Numbers 1: What Makes a Number Random

**A random number in simulation is a value between 0 and 1, uniform and independent of the others, from which every random event in the model is built.**

## Before you start
<!-- bite: 66e468ea-5339-4c2a-8254-283863ff8f5c -->

You should have read [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]].

After this lesson you will be able to:

1. state the two properties a random number sequence must have;
2. give the mean and variance of a uniform random number on [0, 1];
3. explain what pseudo-random means, how it can go wrong, and what a good generator needs.

## What a random number is
<!-- bite: 8ecd8381-96e0-4cb1-959f-dde70d9be313 -->

[[systems-simulation/16-littles-law-and-the-mm1-queue|Lesson 16]] and [[systems-simulation/17-the-mmc-queue|lesson 17]] used exponential gaps and service times. But where does each random gap come from, and what makes a number random enough to trust? Every random event, such as the gap between arrivals, a service time or a breakdown, starts as a random number. That number is then turned into whatever distribution you need ([[systems-simulation/23-generating-random-variates|lesson 23]]).

So the whole simulation rests on these numbers. If they are biased or patterned, every queue and every Monte Carlo result inherits the problem. This lesson says what "random" means precisely. [[systems-simulation/19-random-numbers-2|Lesson 19]] and [[systems-simulation/20-random-numbers-3|lesson 20]] then make the numbers, and [[systems-simulation/21-testing-random-numbers-1|lesson 21]] and [[systems-simulation/22-testing-random-numbers-2|lesson 22]] test them.

## Think of it like this
<!-- bite: b9dfe1ce-935d-4aaa-8fcb-c1fc7c373a0a -->

Think of a fair die rolled over and over. Each roll lands on any face with the same chance, and what the die just showed tells you nothing about the next roll. If the die were loaded toward sixes, or if it somehow cycled 1, 2, 3, 4, 5, 6 in order, your long-run averages would quietly stop meaning what you think they mean.

Random numbers in a simulation must behave like that fair, forgetful die, just with a continuum of faces between $0$ and $1$. **Where the analogy stops working.** A real die is physical and genuinely unpredictable, while a computer formula is neither: it repeats exactly from the same seed. Pseudo-random means it mimics the die well enough to trust, and [[systems-simulation/19-random-numbers-2|lesson 19]] builds the mimic.

## Terms used in random numbers
<!-- bite: 164bc5d0-040a-4680-890e-cc0821a50a68 -->

1. **Random number $R$:** This is a value between $0$ and $1$ that a simulation turns into whatever it needs, such as an arrival gap.
2. **Uniformity:** This is the property that each number is equally likely to fall anywhere in $[0, 1]$.
3. **Independence:** This is the property that knowing one number tells you nothing about the next.
4. **Generator:** This is the formula or program that produces the sequence $R_1, R_2, R_3, \ldots$.

## Terms used in random numbers: pseudo-random
<!-- bite: fdc727e6-650a-4e03-a9fb-67f44177f9ff -->

5. **Pseudo-random:** This is "false random": numbers from a known formula that behave as if they were uniform and independent.
6. **Seed:** This is the starting value of a pseudo-random generator, which makes the whole sequence reproducible.

## The two properties
<!-- bite: 0b6f052e-f527-4553-8019-41a8fc0514a5 -->

A sequence R1, R2, R3, ... must have:

1. **Uniformity:** each number is equally likely to fall anywhere in [0, 1].
2. **Independence:** knowing one number tells you nothing about the next.

A practical way to see uniformity: divide [0, 1] into n equal classes. With N numbers, each class should hold about N/n of them. Independence means the chance of landing in a class doesn't depend on where the previous numbers fell.

## Worked example 1: the mean and variance of one uniform number
<!-- bite: c4428d43-9807-49e3-b582-0f1658289ff3 -->

**Formula.** For a continuous uniform $R$ on $[0, 1]$: $E(R) = 1/2$ and $V(R) = E(R^2) - E(R)^2$, with $E(R^2) = \int_0^1 x^2\,dx = 1/3$.

**Knowns:** $R$ uniform on $[0, 1]$. **Want:** $E(R) = ?$ and $V(R) = ?$

## Worked example 1 continued: a half, and a twelfth
<!-- bite: f257a0dc-e8d6-4630-b9c5-24735b2de810 -->

For a continuous uniform variable R on [0, 1]:

$$E(R) = \frac{1}{2}, \qquad V(R) = \frac{1}{3} - \left(\frac{1}{2}\right)^2 = \frac{1}{12}$$

The mean is the middle of the interval. The variance comes from $E(R^2) - E(R)^2$: $E(R^2) = \int_0^1 x^2\,dx = 1/3$, and $(1/2)^2 = 1/4$, so the variance is 1/3 − 1/4 = 1/12 ≈ 0.0833.

These two numbers are a quick check on a generator. If a thousand of its outputs average 0.62, something is wrong.

## Seeing worked example 1
<!-- bite: 0fda8750-168e-43d3-bf42-dc1ea48e81d3 -->

![The interval 0 to 1 split into ten equal classes: a uniform random number is equally likely to fall in any class, its mean is the midpoint 0.5, and its variance is 1/12 about 0.0833.](images/ss-16-uniform-line.svg)

## Pseudo-random numbers
<!-- bite: eda3de57-6864-47b8-8f54-ab118eba93d4 -->

A computer can't produce truly random numbers. It uses a known formula, so the numbers are called **pseudo-random**, "pseudo" meaning false. The goal is numbers that *behave as if* they were uniform and independent.

Ways pseudo-random numbers can depart from the ideal:

1. not uniformly distributed, or discrete (only a few possible values) instead of continuous;
2. a mean or variance too high or too low;
3. dependence: correlation between numbers, runs above or below the mean, or runs of high and low values.

## What a good generator needs
<!-- bite: fc03ce57-35d3-4780-9fa4-b10b64453c1c -->

1. **Fast:** a simulation may need millions of numbers.
2. **Portable:** the same results on different computers.
3. **A long cycle:** a long sequence before the numbers repeat.
4. **Replicable:** the same starting value (the **seed**) gives the same numbers. This helps debugging, and lets you compare two designs fairly with identical randomness.
5. **Close to ideal:** the numbers closely match uniformity and independence.

Replicable can sound like a weakness. It is a strength: being able to rerun exactly the same "random" day is what lets you tell a real improvement from luck.

## Worked example 2: counting numbers into classes
<!-- bite: 7b078d36-971e-4e47-b720-39f283188175 -->

**Formula.** Expected count per class is $N/n$: $N$ numbers over $n$ equal classes.

**Knowns:** $N = 200$ numbers in $n = 5$ classes on $[0, 1]$; observed counts $38$, $42$, $39$, $41$, $40$. **Want:** the expected count $=?$, and whether the observed counts look uniform.

## Worked example 2 continued: the counts hug forty
<!-- bite: f9bd9eb8-7768-43b2-a223-3f40e9ba2cda -->

**Put in the values:** expected $= 200/5 = \mathbf{40}$ per class. The observed counts — $38$, $42$, $39$, $41$, $40$ — sit within $2$ of $40$ every time, adding to $200$. Nothing here shouts non-uniformity, though a formal test ([[systems-simulation/21-testing-random-numbers-1|lesson 21]]–[[systems-simulation/22-testing-random-numbers-2|lesson 22]]) is what turns "looks fine" into evidence.

## Seeing worked example 2
<!-- bite: c8cd47c5-00ce-4d69-8bf7-aebe081d1fef -->

![Observed counts in five equal classes from 200 uniform numbers, 38, 42, 39, 41 and 40, against the expected count of 40 per class drawn dashed; the counts hug the expected line.](images/ss-16-class-counts.svg)

## Worked example 3: a five-number mean check
<!-- bite: 8239dac7-d2d7-4603-b0ec-52dcadc4d2cc -->

**Formula.** Sample mean $\bar{R}$ is the numbers added up divided by how many there are; the sample variance (dividing by the count) is compared with the ideal $1/12$.

**Knowns:** five outputs $0.1$, $0.9$, $0.4$, $0.6$, $0.5$. **Want:** the sample mean and variance $=?$

## Worked example 3 continued: mean spot on, variance a little low
<!-- bite: e390f2b9-a20b-40ba-a6f0-c49d7a0f77d9 -->

**Put in the values:** mean $= (0.1 + 0.9 + 0.4 + 0.6 + 0.5)/5 = 2.5/5 = \mathbf{0.5}$, exactly the ideal mean. Squared deviations from $0.5$ sum to $0.16 + 0.16 + 0.01 + 0.01 + 0 = 0.34$, so the sample variance is $0.34/5 = \mathbf{0.068}$, against the ideal $1/12 \approx 0.0833$ — low, but five numbers is a tiny sample.

## Seeing worked example 3
<!-- bite: 822484b4-f82f-41b6-a58c-ed1756ce53ec -->

![Five sample numbers 0.1, 0.9, 0.4, 0.6 and 0.5 plotted on the interval 0 to 1: their mean is exactly 0.5 and their population variance is 0.068, against the ideal variance of 0.0833.](images/ss-16-sample-mean.svg)

## Worked example 4: the alternating generator, caught three ways
<!-- bite: 9073a832-d59f-4101-b76b-d820a030fcd8 -->

**Setup.** A broken generator outputs $0.0$, $0.5$, $0.0$, $0.5$, \ldots forever. Test it against this lesson's three checks.

1. **Uniformity:** only two values ever occur, so it is discrete, not spread over $[0, 1]$. Fail.
2. **Independence:** after a $0.0$ comes a $0.5$ with certainty. Each number tells you the next. Fail.
3. **Mean:** the average is $(0.0 + 0.5)/2 = \mathbf{0.25}$, against the ideal $0.5$. Caught even before the other two.

## Seeing worked example 4
<!-- bite: 52f2ae91-2a20-4cc4-be62-96a41d4068a6 -->

![A bad generator alternating 0.0 and 0.5: it fails uniformity because only two values ever occur, fails independence because the values alternate predictably, and its mean of 0.25 is caught against the ideal mean of 0.5.](images/ss-16-bad-generator.svg)

## Common pitfalls
<!-- bite: f72ef815-9e54-486c-b9f1-12c913ed2197 -->

1. **Thinking uniform means evenly spaced.** 0.1, 0.2, 0.3, ... is uniform but not independent at all.
2. **Treating pseudo-random as a flaw.** Replicability is why it is used.
3. **Getting the variance wrong.** It is 1/12, not 1/4 or 1/2.
4. **Checking only the mean.** Worked example 4 also fails uniformity and independence; one check passing proves nothing about the others.
5. **Over-reading a tiny sample.** Five numbers averaging near $0.5$ (worked example 3) is encouraging, not evidence; the formal tests need far more numbers.
6. **Calling evenly spaced numbers random.** $0.1, 0.2, 0.3, \ldots$ spreads perfectly and predicts perfectly: uniformity without independence.

Next lesson builds the most widely used generator, the linear congruential method, and runs it by hand.

## Limits: two properties, and neither is visible at a glance
<!-- bite: 9ea4d419-839f-4178-9aa5-a66295d65ec8 -->

- **Uniformity and independence are separate failures.** A generator can pass one and fail the other, so both checks are always needed.
- **Small samples lie politely.** A handful of numbers can average $0.5$ and still come from a patterned generator; [[systems-simulation/21-testing-random-numbers-1|lesson 21]]–[[systems-simulation/22-testing-random-numbers-2|lesson 22]] test with proper sample sizes.
- **Pseudo-random is deterministic.** The same seed always replays the same stream, which is a feature for fair comparisons and a trap if a seed is reused unknowingly.

## Check your understanding
<!-- bite: 38b653a9-1aae-4792-a3ae-3e7c571dda7b -->

Try each one before you open the answer.

1. <!-- q: gap id="db219c20" answers="uniformity|uniform;independence|independent" -->
   A random number sequence must have two properties: ___ (equally likely anywhere in [0, 1]) and ___ (one number tells you nothing about the next).

   <details><summary>Answer</summary>

   Uniformity and independence.

   </details>

2. <!-- q: exact id="d2a928f4" answer="0.0833333" sigfigs="2" accept="1/12" -->
   What is the variance of a uniform random number on [0, 1]?

   <details><summary>Answer</summary>

   1/12 ≈ 0.083: E(R²) − E(R)² = 1/3 − 1/4.

   </details>

3. <!-- q: exact id="aca55f0f" answer="50" -->
   You generate 500 random numbers and split [0, 1] into 10 equal classes. If the numbers are uniform, about how many should fall in each class?

   <details><summary>Answer</summary>

   50: N/n = 500/10.

   </details>

4. <!-- q: mcq id="cb7992ae" -->
   A generator produces 0.11, 0.12, 0.13, 0.14, ... and so on up to 0.99. Over the whole run, the numbers spread evenly across [0, 1]. Which property fails?

   - [ ] Uniformity
   - [x] Independence
   - [ ] Both
   - [ ] Neither

   <details><summary>Answer</summary>

   Independence. The spread is even, but each number tells you exactly what the next one will be.

   </details>

5. <!-- q: open id="dc676dc3" -->
   Why is it useful that a pseudo-random generator gives the same numbers from the same seed?

   <details><summary>Answer</summary>

   You can rerun a run exactly, which helps find bugs. And you can feed two designs, such as two and three tellers, the identical stream of arrivals and service times, so any difference in their results comes from the design, not from luck.

   </details>

## Check your understanding: worked problems
<!-- bite: 218de5ed-9551-40c4-a529-465e9ea316c2 -->

Formula first, then the values, on each calculable one.

1. <!-- q: exact id="80434fbe" answer="0.5" accept="1/2" -->
   What is $E(R)$, the mean of a uniform random number $R$ on $[0, 1]$?

   <details><summary>Answer</summary>

   Formula: the mean is the midpoint of $[0, 1]$, so $E(R) = \mathbf{0.5}$.

   </details>

2. <!-- q: exact id="7a285cdb" answer="100" -->
   You generate $800$ random numbers and split $[0, 1]$ into $8$ equal classes. If the numbers are uniform, about how many should fall in each class?

   <details><summary>Answer</summary>

   Formula: expected count $= N/n = 800/8 = \mathbf{100}$ per class.

   </details>

3. <!-- q: exact id="a19d2e4f" answer="0.5" accept="1/2" -->
   Four outputs from a generator are $0.2$, $0.4$, $0.6$ and $0.8$. What is their sample mean?

   <details><summary>Answer</summary>

   Formula: mean $= (0.2 + 0.4 + 0.6 + 0.8)/4 = 2.0/4 = \mathbf{0.5}$.

   </details>

4. <!-- q: mcq id="2519022c" -->
   Two competing designs for a bank are both run from seed 42, so they see identical arrival streams. Why is that a strength rather than a flaw?

   - [ ] The results become deterministic and need no averaging
   - [x] Any difference in waiting then comes from the design, not from luckier randomness
   - [ ] The numbers become truly random instead of pseudo-random
   - [ ] The generator stops needing a long period

   <details><summary>Answer</summary>

   The identical streams make the comparison fair: the same customers, the same service times, only the design changed. Reproducibility is the point of pseudo-random numbers, not a weakness.

   </details>

## Before moving on
<!-- bite: 5196d8c8-46f9-4390-b014-7be6738589ab -->

You can state what random numbers need, their mean and variance, and what makes a good generator. **Next:** [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2]]: the linear congruential method.

## Related
<!-- bite: a88d4fb6-79d1-4d7c-af60-44518b2f5748 -->

- Previous: [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]] — several servers sharing one line.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 451a9bb9-5ae1-40a1-8d14-95a9aa492658 -->

**Level:** Beginner. **Covers:** uniformity and independence, the mean and variance of a uniform number, pseudo-random numbers and how they fail, and what a good generator needs.

**Where it sits:** lesson 18 of 49, the start of part 4 (random numbers and Monte Carlo).

**Source:** the author's own SSG 517 study notes, section 4.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; four worked examples (the uniform mean and variance, class counts against expectation, a five-number sample-mean check, and an alternating bad generator caught three ways) each pictured from `scripts/diagrams/systems_simulation.py`, the first Seeing bite also fixing this lesson's previously lonely mean-and-variance equation; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
