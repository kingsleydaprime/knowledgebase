---
id: 7a7a3803-f19e-4e68-b53e-606eeda7346b
---

# Random Numbers 2: The Linear Congruential Method

**The linear congruential method (LCM) makes pseudo-random numbers by working out each whole number from the one before, then dividing by a fixed number to scale it into [0, 1].**

## Before you start
<!-- bite: 67a72d40-02b3-491d-aac7-a76061a3e6be -->

You should have read [[systems-simulation/18-random-numbers-1|18 — Random Numbers 1]].

After this lesson you will be able to:

1. write the linear congruential formula and name its four constants;
2. tell the mixed method from the multiplicative one;
3. generate a sequence of random numbers by hand.

## What the linear congruential method is
<!-- bite: 440387c4-0206-49ea-90ee-ea1b98cf4019 -->

[[systems-simulation/18-random-numbers-1|Lesson 18]] said what the numbers must be. But can one multiply really make them? The linear congruential method is the most widely used way to do it.

It needs only a multiply, an add and a "mod" (the remainder after division), so it is very fast. This lesson gives the formula and works it by hand twice. [[systems-simulation/20-random-numbers-3|Lesson 20]] then shows how to choose the constants so the sequence runs as long as possible before repeating.

## Think of it like this
<!-- bite: ef073710-3d95-45e2-bf3f-9c5c18d182bb -->

Think of a combination lock with a short dial. Turn it by a fixed rule from where it sits, note the number it lands on, then turn again by the same rule from there. Every landing looks arbitrary, yet the whole sequence comes from one starting position and one turning rule — and with a dial of only $100$ positions, the sequence must eventually come back to a position it has visited.

That lock is the linear congruential method: a turning rule of multiply, add, and take the remainder, watched on a dial of size $m$. **Where the analogy stops working.** A lock's landings are chosen freely by the hand turning it, while here each landing is forced by the previous one. That forced chain is both the method's speed and its weakness, which the next lesson measures as period.

## Terms used in the linear congruential method
<!-- bite: 098590b1-9e58-454a-be72-4ccc71632459 -->

1. **Seed $X_0$:** This is the starting whole number from which the sequence grows.
2. **Multiplier $a$:** This is the constant each value is multiplied by at every step.
3. **Increment $c$:** This is the constant added at every step, which may be zero.
4. **Modulus $m$:** This is the number the remainder is taken modulo, so every $X$ lies between $0$ and $m - 1$.
5. **Mixed method:** This is the generator with $c \ne 0$.
6. **Multiplicative method:** This is the generator with $c = 0$, a pure $aX_i \bmod m$.

## The formula
<!-- bite: 6404cc24-0c4e-4924-8fd6-0e777d8af710 -->

$$X_{i+1} = (aX_i + c) \bmod m, \quad i = 0, 1, 2, \ldots \qquad R_i = \frac{X_i}{m}$$

1. **X0** is the **seed**, the starting value.
2. **a** is the **constant multiplier**.
3. **c** is the **increment**.
4. **m** is the **modulus**.

"mod m" means the remainder after dividing by m: 158 mod 100 = 58. So every X is a whole number from 0 to m − 1, and every R is between 0 and 1.

The choice of a, c, m and X0 strongly affects the mean, the variance and how long before the sequence repeats.

## Seeing the formula: one step, end to end
<!-- bite: 946c3be5-8ecc-47d6-9320-12f0d2a1e198 -->

![One step of the linear congruential method: the seed X0 is multiplied by a, incremented by c, and reduced modulo m to give the next whole number, which divided by m scales into the interval 0 to 1; with seed 37, a 17, c 29 and m 100 the first value is 58 and the random number is 0.58.](images/ss-17-flow.svg)

## Mixed and multiplicative
<!-- bite: 421f9fcc-622e-475e-9587-74dc9a46d14e -->

1. If **c is not zero**, it is the **mixed** congruential method.
2. If **c = 0**, it is the **multiplicative** congruential method.

## Worked example 1: the class exercise
<!-- bite: 00ce7847-ae67-43ab-834e-6b0411d0f8a8 -->

Generate the first six numbers with X0 = 37, a = 17, c = 29, m = 100.

| $i$ | Calculation | $X_i$ | $R_i = X_i/100$ |
| --- | --- | --- | --- |
| 1 | (17 × 37 + 29) mod 100 = 658 mod 100 | 58 | 0.58 |
| 2 | (17 × 58 + 29) mod 100 = 1,015 mod 100 | 15 | 0.15 |
| 3 | (17 × 15 + 29) mod 100 = 284 mod 100 | 84 | 0.84 |
| 4 | (17 × 84 + 29) mod 100 = 1,457 mod 100 | 57 | 0.57 |
| 5 | (17 × 57 + 29) mod 100 = 998 mod 100 | 98 | 0.98 |
| 6 | (17 × 98 + 29) mod 100 = 1,695 mod 100 | 95 | 0.95 |

Each X feeds the next. With m = 100, "mod 100" just means "keep the last two digits", which makes it easy by hand.

## Worked example 2: the textbook
<!-- bite: 07e2a33c-ba32-4564-968b-b5cd0640b858 -->

With X0 = 27, a = 17, c = 43, m = 100:

1. X1 = (17 × 27 + 43) mod 100 = 502 mod 100 = 2, so R1 = 0.02.
2. X2 = (17 × 2 + 43) mod 100 = 77, so R2 = 0.77.
3. X3 = (17 × 77 + 43) mod 100 = 1,352 mod 100 = 52, so R3 = 0.52.

## Seeing worked example 1
<!-- bite: 7fd52b13-ce1a-4bc8-aa85-4c11a79168a9 -->

![The class exercise sequence with seed 37, multiplier 17, increment 29 and modulus 100: the whole numbers 58, 15, 84, 57, 98 and 95 scale to random numbers 0.58, 0.15, 0.84, 0.57, 0.98 and 0.95, each value feeding the next step.](images/ss-17-class-sequence.svg)

## Seeing worked example 2
<!-- bite: 7c2ba1ca-d313-4c06-b514-8b485d922dde -->

![The textbook sequence with seed 27, multiplier 17, increment 43 and modulus 100: the whole numbers 2, 77 and 52 scale to random numbers 0.02, 0.77 and 0.52.](images/ss-17-textbook-sequence.svg)

## Check your understanding: the mixed generator
<!-- bite: e71b1542-5e38-4608-9957-548a47dc6e01 -->

Try each one before you open the answer.

1. <!-- q: exact id="8ecb751b" answer="6" -->
   A mixed generator has $a = 5$, $c = 3$, $m = 16$ and seed $X_0 = 7$. What is $X_1$?

   <details><summary>Answer</summary>

   Formula: $X_1 = (aX_0 + c) \bmod m = (35 + 3) \bmod 16 = 38 \bmod 16 = \mathbf{6}$.

   </details>

2. <!-- q: exact id="5ea106ed" answer="1" -->
   A mixed generator has $a = 5$, $c = 3$, $m = 16$, and $X_1 = 6$. What is $X_2$?

   <details><summary>Answer</summary>

   Formula: $X_2 = (5 \times 6 + 3) \bmod 16 = 33 \bmod 16 = \mathbf{1}$.

   </details>

3. <!-- q: exact id="91d2e603" answer="0.375" -->
   A generator with $m = 16$ produces $X_1 = 6$. What is the random number $R_1$?

   <details><summary>Answer</summary>

   Formula: $R_1 = X_1/m = 6/16 = \mathbf{0.375}$.

   </details>


## Worked example 3: multiplicative, with c = 0
<!-- bite: df983dde-0d9f-408b-9fd1-8192be0d5213 -->

**Formula.** $X_{i+1} = (aX_i + c) \bmod m$ with $c = 0$: just $X_{i+1} = aX_i \bmod m$, then $R_i = X_i/m$.

**Knowns:** $X_0 = 7$, $a = 5$, $c = 0$, $m = 16$. **Want:** $X_1$, $X_2$, $X_3$ and their $R$ values $=?$

## Worked example 3 continued: no increment to add
<!-- bite: 860567e5-47cf-412f-8076-70ed05152cac -->

**Put in the values:**

1. $X_1 = (5 \times 7) \bmod 16 = 35 \bmod 16 = \mathbf{3}$, so $R_1 = 3/16 = \mathbf{0.1875}$.
2. $X_2 = (5 \times 3) \bmod 16 = 15$, so $R_2 = 15/16 = \mathbf{0.9375}$.
3. $X_3 = (5 \times 15) \bmod 16 = 75 \bmod 16 = \mathbf{11}$, so $R_3 = 11/16 = \mathbf{0.6875}$.

Dropping the $+c$ changed nothing else about the working — the multiplicative case is the mixed formula with one term switched off.

## Seeing worked example 3
<!-- bite: 20c57b43-74f3-4f8e-85e1-2f3fd340fa35 -->

![A multiplicative sequence with seed 7, multiplier 5, increment 0 and modulus 16: the whole numbers 3, 15 and 11 scale to random numbers 0.1875, 0.9375 and 0.6875, with no increment added at any step.](images/ss-17-multiplicative.svg)

## Check your understanding: the multiplicative generator
<!-- bite: 78596a68-ba50-424f-9d44-709b65d5f787 -->

Try each one before you open the answer.

1. <!-- q: exact id="3494ad67" answer="39" -->
   A multiplicative generator has $a = 13$, $m = 64$ and seed $X_0 = 3$. What is $X_1$?

   <details><summary>Answer</summary>

   Formula: $c = 0$, so $X_1 = 13 \times 3 \bmod 64 = \mathbf{39}$.

   </details>

2. <!-- q: exact id="1de1325f" answer="59" -->
   A multiplicative generator has $a = 13$, $m = 64$, and $X_1 = 39$. What is $X_2$?

   <details><summary>Answer</summary>

   Formula: $X_2 = 13 \times 39 \bmod 64 = 507 \bmod 64 = 507 - 448 = \mathbf{59}$.

   </details>

3. <!-- q: exact id="ad6db56e" answer="0.922" sigfigs="3" -->
   A generator with $m = 64$ produces $X_2 = 59$. What is $R_2$?

   <details><summary>Answer</summary>

   Formula: $R_2 = 59/64 \approx \mathbf{0.922}$.

   </details>


## Common pitfalls
<!-- bite: 6369eabd-19f3-4c4f-86c6-e1809f80652d -->

1. **Forgetting to feed X forward.** X2 uses X1, not the seed.
2. **Dividing X by the wrong number.** R = X/m, using the modulus.
3. **Forgetting c in the multiplicative case.** With c = 0, it is just $aX_i \bmod m$.
4. **Arithmetic slips.** Write the full product before taking the remainder.
5. **Scaling by the wrong dial.** $R = X/m$ uses the modulus as the divisor; dividing by $a$ or by $100$ generally gives numbers outside $[0, 1]$ or the wrong ones.
6. **Expecting continuous values from a small m.** With $m = 16$ only sixteen different $R$ values exist (worked example 3); small moduli give coarse, repeating streams.

A sequence like this must eventually repeat, because there are only m possible values. Next lesson shows how long it can run first, and how to choose constants that make it run as long as possible.

## Limits: fast, simple, and only as good as its constants
<!-- bite: 55a71c80-ba82-4df8-ad3b-369a6b9a9173 -->

- **The period cannot beat the dial.** With modulus $m$ there are only $m$ possible values, so the sequence repeats within $m$ steps whatever the constants; [[systems-simulation/20-random-numbers-3|lesson 20]] makes this precise.
- **Bad constants pattern visibly.** A careless multiplier can leave the numbers near a line or cycling early, which is what [[systems-simulation/21-testing-random-numbers-1|lesson 21]]–[[systems-simulation/22-testing-random-numbers-2|lesson 22]] test for.
- **Hand moduli are teaching dials.** Real generators use moduli around $2^{31}$ or larger precisely so the coarse steps of worked example 3 disappear.

## Check your understanding
<!-- bite: 7e50a6ad-3ec4-41e3-9f4a-cff984a4b0b8 -->

Try each one before you open the answer.

1. <!-- q: exact id="66482d29" answer="6" -->
   Use the linear congruential method with X0 = 7, a = 5, c = 3 and m = 16. What is X1?

   <details><summary>Answer</summary>

   6: (5 × 7 + 3) mod 16 = 38 mod 16 = 6, since 38 = 2 × 16 + 6.

   </details>

2. <!-- q: exact id="a6a376a6" answer="0.375" accept="3/8|6/16" -->
   With X0 = 7, a = 5, c = 3 and m = 16, X1 = 6. What is the random number R1?

   <details><summary>Answer</summary>

   0.375: R1 = X1/m = 6/16.

   </details>

3. <!-- q: exact id="b59a9364" answer="1" -->
   Continue the generator with a = 5, c = 3 and m = 16, starting from X1 = 6. What is X2?

   <details><summary>Answer</summary>

   1: (5 × 6 + 3) mod 16 = 33 mod 16 = 1.

   </details>

4. <!-- q: exact id="09b5f3b4" answer="0.88" -->
   Use X0 = 12, a = 13, c = 32 and m = 100. What is R1?

   <details><summary>Answer</summary>

   0.88: 13 × 12 + 32 = 188, and 188 mod 100 = 88, so X1 = 88 and R1 = 88/100.

   </details>

5. <!-- q: mcq id="156c9e51" -->
   A generator uses $X_{i+1} = 21X_i \bmod 256$. Which kind is it?

   - [ ] Mixed congruential
   - [x] Multiplicative congruential
   - [ ] Not a congruential generator
   - [ ] Combined generator

   <details><summary>Answer</summary>

   Multiplicative: the increment c is 0.

   </details>

## Check your understanding: worked problems
<!-- bite: ce44cb6e-ef5d-4a0c-8fc1-65dcd6726b72 -->

Write the full product, then take the remainder, on each calculable one.

1. <!-- q: exact id="4a945e65" answer="3" -->
   Use the linear congruential method with $X_0 = 11$, $a = 9$, $c = 4$ and $m = 100$. What is $X_1$?

   <details><summary>Answer</summary>

   Formula: $X_1 = (9 \times 11 + 4) \bmod 100 = 103 \bmod 100 = \mathbf{3}$.

   </details>

2. <!-- q: exact id="7d920150" answer="0.5" accept="1/2" -->
   A generator with modulus $m = 90$ produces $X = 45$. What is the random number $R$?

   <details><summary>Answer</summary>

   Formula: $R = X/m = 45/90 = \mathbf{0.5}$.

   </details>

3. <!-- q: exact id="34edd448" answer="31" -->
   Continue the generator from the first question above ($a = 9$, $c = 4$, $m = 100$, now with $X_1 = 3$). What is $X_2$?

   <details><summary>Answer</summary>

   Formula: $X_2 = (9 \times 3 + 4) \bmod 100 = 31 \bmod 100 = \mathbf{31}$. The previous output feeds the next step, not the seed.

   </details>

4. <!-- q: mcq id="380c1a85" -->
   A generator is described in words as "multiply by $21$ and take the remainder modulo $256$, adding nothing". Which kind is it?

   - [ ] Mixed congruential
   - [x] Multiplicative congruential
   - [ ] Not a congruential generator
   - [ ] A scaling of a uniform table

   <details><summary>Answer</summary>

   Multiplicative: "adding nothing" means the increment $c$ is $0$, leaving $X_{i+1} = 21X_i \bmod 256$.

   </details>

## Before moving on
<!-- bite: eba5bec1-de0e-41ab-a5ec-973f6b15009a -->

You can run the linear congruential method by hand and name its constants. **Next:** [[systems-simulation/20-random-numbers-3|20 — Random Numbers 3]]: period, combined generators and streams.

## Related
<!-- bite: 5c09be04-9941-4223-a79c-176035e6ae3b -->

- Previous: [[systems-simulation/18-random-numbers-1|18 — Random Numbers 1]] — the two properties every random sequence needs.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 94b1529f-29de-420f-8127-444bfff04c85 -->

**Level:** Beginner. **Covers:** the linear congruential formula, its four constants, mixed and multiplicative versions, and two worked sequences.

**Where it sits:** in part 4 (random numbers and Monte Carlo).

**Source:** the author's own SSG 517 study notes, section 4. The quiz generators are added for this lesson and checked in `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list; the class and textbook sequences rebuilt as worked examples 1 and 2 with a fresh multiplicative example as worked example 3, each pictured step-by-step from `scripts/diagrams/systems_simulation.py`, plus a Seeing bite on the formula itself fixing this lesson's previously lonely display equation; pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
