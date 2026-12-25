---
id: 51b0c01e-e6cf-4906-a04e-3969ccc8f54d
---

# Inequalities 1: One Unknown

**An inequality compares two things that may not be equal, and says which one is bigger.**

## Before you start
<!-- bite: e351710f-2254-4cc6-8dbe-00cf3988da22 -->

- You can solve a simple equation such as $3x + 4 = 19$: [[mathematics/01-core/02-algebra/02-linear-equations/01-linear-equations|Linear Equations]].

**What you will be able to do after this lesson:**

1. Solve an inequality and draw its answer on a number line.
2. Say when the sign must turn round, and why.
3. Solve two inequalities that must be true together.
4. Solve inequalities with a modulus, a square, or the unknown at the bottom of a fraction.

## What an inequality is
<!-- bite: 98dee605-eb1c-47a3-bff1-92986da69868 -->

How do you write "at least 18 years old" in maths? An equals sign can't do it, because 18 is allowed, and so are 19, 20 and 45.

So we use a sign that says "this side is bigger" or "this side is smaller". If $a$ is the person's age, we write $a \ge 18$, and we read it as "$a$ is greater than or equal to 18".

An equation such as $x + 5 = 12$ usually has one answer. An inequality such as $x + 5 < 12$ has many: 6 works, 2 works, 0 works, and so does −100. **Solving an inequality means finding every number that makes it true.**

> **An inequality is a mathematical statement that two expressions are related by one of the signs $<$, $>$, $\le$ or $\ge$.**

Relax, it's the same thing in a suit and tie. An **expression** is just numbers and letters put together, like $x + 5$. So: put one expression on the left, one on the right, and a comparing sign in the middle.

## Think of it like this
<!-- bite: 2d8da388-091d-4bbf-9d0a-6f0dcb30a9ba -->

A lift in an office block has a notice: "Maximum 8 persons". Nobody reads that and says "the answer is 8". Eight people can enter, and so can 5, or 1. If $p$ is the number of people, the notice says $p \le 8$.

One person gets out and one person gets in: nothing has changed about who is allowed. That is how solving works too. We do the same thing to both sides, and the statement stays true.

**Where the picture stops matching.** You can't have 2.5 people in a lift, or −3 people. In an ordinary inequality, $x$ can be any real number: fractions, decimals and negative numbers all count, unless the question says otherwise.

## The four signs
<!-- bite: 4b066794-4231-4f71-97dd-d1634583658f -->

1. **$<$** means "is less than". $3 < 7$ is true.
2. **$>$** means "is greater than". $7 > 3$ is true. The wide, open side always faces the bigger number.
3. **$\le$** means "is less than or equal to". $7 \le 7$ is true, because equal is allowed. "At most" and "not more than" both mean $\le$.
4. **$\ge$** means "is greater than or equal to". "At least" and "not less than" both mean $\ge$.

The first two are called **strict** inequalities, because they don't allow the two sides to be equal.

You can also read an inequality from the other end. $3 < x$ says "3 is less than $x$", and that is the same as $x > 3$.

## Drawing the answer on a number line
<!-- bite: 96b97de2-63c4-4ea2-bd34-0ac08fc161c3 -->

The answer to an inequality is a whole stretch of numbers, so we draw it.

![Four number lines. x > 2 has an open circle at 2 and an arrow to the right. x ≥ 2 has a filled circle at 2 and an arrow to the right. x < 2 has an open circle at 2 and an arrow to the left. −1 < x ≤ 3 has an open circle at −1, a filled circle at 3 and a line joining them.](../../../images/ineq-number-lines.svg)

- An **open circle** means the end number is **not** included. Use it for $<$ and $>$.
- A **filled circle** means the end number **is** included. Use it for $\le$ and $\ge$.
- The arrow says the answer goes on forever in that direction.

The last line shows $-1 < x \le 3$. Read it from the middle: "$x$ is greater than −1, and $x$ is at most 3".

There is a short way to write these stretches, called **interval notation**. A square bracket means the end is included, and a round bracket means it isn't. So $-1 < x \le 3$ is $(-1, 3]$, and $x > 2$ is $(2, \infty)$. The sign $\infty$ is infinity: it means "never stops", so it always gets a round bracket.

## The rules for solving
<!-- bite: 072f4b40-9143-494f-b3ae-614f0f45a263 -->

You solve an inequality almost exactly like an equation. You may:

1. **Add or subtract the same number on both sides.** The sign stays as it is.
2. **Multiply or divide both sides by the same positive number.** The sign stays as it is.
3. **Multiply or divide both sides by the same negative number, and turn the sign round.** So $<$ becomes $>$, and $\le$ becomes $\ge$.

Rule 3 is the only new one, and it is the one that costs people marks. Let's see why it is true.

## Why a negative number turns the sign round
<!-- bite: c845b265-8ab4-447f-8e08-9cb1a7671122 -->

Start with something nobody can argue with: $2 < 5$. Now multiply both sides by $-1$.

You get $-2$ and $-5$. Which one is bigger? Think of debt: owing ₦2 is better than owing ₦5. So $-2$ is the bigger one, and $-2 > -5$. The sign turned round.

![Two number lines. On the top one 2 is to the left of 5, so 2 < 5. On the bottom one, after multiplying by −1, the numbers have swapped order: −5 is to the left of −2, so −2 > −5.](../../../images/ineq-flip.svg)

On the number line, multiplying by $-1$ flips everything over to the other side of 0. The number that was on the right lands on the left. Since "bigger" means "further right", bigger and smaller swap places.

**Remember this one:** adding or subtracting a negative number does *not* turn the sign. Only multiplying or dividing by one does.

## Worked example 1: the plain case
<!-- bite: e9416e46-0075-41c0-b49d-a1872c16e430 -->

**Solve $3x + 4 \le 19$.**

What we know: $3x + 4 \le 19$. What we want: every $x$ that makes it true, so $x \le \;?$ or $x \ge \;?$

$$\begin{aligned}
3x + 4 &\le 19 &&\text{subtract 4 from both sides} \\
3x &\le 15 &&\text{divide both sides by 3} \\
x &\le \mathbf{5}
\end{aligned}$$

We divided by 3, which is positive, so the sign stayed.

**Check with two numbers.** Try one inside the answer, $x = 0$: $3(0) + 4 = 4$, and $4 \le 19$ is true. Try one outside, $x = 6$: $3(6) + 4 = 22$, and $22 \le 19$ is false. Good.

![Number line for x ≤ 5: a filled circle at 5 and an arrow to the left.](../../../images/ineq-ex1.svg)

## Worked example 2: dividing by a negative number
<!-- bite: 0f4cfbaf-c40c-4204-8e12-217f656f4707 -->

**Solve $7 - 2x > 15$.**

$$\begin{aligned}
7 - 2x &> 15 &&\text{subtract 7 from both sides} \\
-2x &> 8 &&\text{divide both sides by } {-2}\text{, and turn the sign round} \\
x &< \mathbf{-4}
\end{aligned}$$

**Check.** Inside the answer, $x = -5$: $7 - 2(-5) = 7 + 10 = 17$, and $17 > 15$ is true. Outside, $x = 0$: $7 - 0 = 7$, and $7 > 15$ is false.

![Number line for x < −4: an open circle at −4 and an arrow to the left.](../../../images/ineq-ex2.svg)

If you forget to turn the sign, you get $x > -4$, and $x = 0$ would be "allowed". The check catches it in five seconds, so always check.

## Worked example 3: brackets, and x on both sides
<!-- bite: 1c851317-fa4f-4333-bd24-63d82d631eab -->

**Solve $5(x - 1) \ge 2x + 7$.**

$$\begin{aligned}
5(x - 1) &\ge 2x + 7 &&\text{open the bracket} \\
5x - 5 &\ge 2x + 7 &&\text{subtract } 2x \text{ from both sides} \\
3x - 5 &\ge 7 &&\text{add 5 to both sides} \\
3x &\ge 12 &&\text{divide both sides by 3} \\
x &\ge \mathbf{4}
\end{aligned}$$

**Check.** Inside, $x = 5$: the left is $5(4) = 20$ and the right is $2(5) + 7 = 17$. $20 \ge 17$ is true. Outside, $x = 0$: the left is $5(-1) = -5$ and the right is $7$. $-5 \ge 7$ is false.

![Number line for x ≥ 4: a filled circle at 4 and an arrow to the right.](../../../images/ineq-ex3.svg)

## Worked example 4: a double inequality
<!-- bite: 13d6a8e4-f9c1-43ba-8a45-5c856030bb91 -->

Sometimes the unknown is trapped between two numbers. Do the same thing to all **three** parts.

**Solve $-3 < 2x + 1 \le 9$.**

$$\begin{aligned}
-3 < 2x + 1 &\le 9 &&\text{subtract 1 from all three parts} \\
-4 < 2x &\le 8 &&\text{divide all three parts by 2} \\
\mathbf{-2} < x &\le \mathbf{4}
\end{aligned}$$

In interval notation, that is $(-2, 4]$.

![Number line for −2 < x ≤ 4: an open circle at −2, a filled circle at 4 and a line joining them.](../../../images/ineq-ex4.svg)

## Worked example 5: two inequalities at once
<!-- bite: 86e9154c-dd67-4ab1-afa9-e0b431a3c8e7 -->

What if you are given two separate inequalities and told that both must be true? That is a **system of inequalities**: a group of inequalities that must all hold at the same time. Solve each one alone, then keep only the numbers that are in **both** answers.

**Solve the system $2x + 3 > 7$ and $3x - 1 \le 14$.**

The first one:

$$\begin{aligned}
2x + 3 &> 7 &&\text{subtract 3 from both sides} \\
2x &> 4 &&\text{divide both sides by 2} \\
x &> 2
\end{aligned}$$

The second one:

$$\begin{aligned}
3x - 1 &\le 14 &&\text{add 1 to both sides} \\
3x &\le 15 &&\text{divide both sides by 3} \\
x &\le 5
\end{aligned}$$

Now draw them one above the other, and look for where they overlap.

![Three number lines, one under the other. The first shows x > 2. The second shows x ≤ 5. The third shows the part they share, 2 < x ≤ 5, with an open circle at 2 and a filled circle at 5.](../../../images/ineq-ex5.svg)

Both are true from 2 up to 5, so the answer is $\mathbf{2 < x \le 5}$.

If the two stretches don't overlap at all, such as $x < 1$ and $x > 6$, no number can satisfy both. We say the system has **no solution**.

## Worked example 6: the modulus
<!-- bite: f7842fc2-bdea-46af-8564-0b52c20e59ba -->

The **modulus** of a number, also known as its **absolute value**, is its distance from 0. We write it with two upright lines. $|5| = 5$, and $|-5| = 5$ too, because both are five steps from 0.

So $|x| < 7$ says "$x$ is less than 7 steps from 0". That puts $x$ between $-7$ and $7$. The rules are:

- $|A| < k$ means $-k < A < k$ (close to 0: **one** stretch).
- $|A| > k$ means $A < -k$ **or** $A > k$ (far from 0: **two** stretches).

Here $k$ is a positive number, and $A$ is whatever is inside the lines.

**Solve $|2x - 1| < 7$.**

$$\begin{aligned}
|2x - 1| &< 7 &&\text{write it as a double inequality} \\
-7 < 2x - 1 &< 7 &&\text{add 1 to all three parts} \\
-6 < 2x &< 8 &&\text{divide all three parts by 2} \\
\mathbf{-3} < x &< \mathbf{4}
\end{aligned}$$

**And $|2x - 1| > 7$?** That is everything on the far sides: $x < -3$ or $x > 4$.

![Two number lines. |2x − 1| < 7 is the single stretch between −3 and 4, with open circles. |2x − 1| > 7 is the two stretches outside: left of −3 and right of 4.](../../../images/ineq-ex6.svg)

## Inequalities with a square
<!-- bite: 89181056-970a-491c-8b79-ab8a2e0103b9 -->

A **quadratic** is an expression whose highest power of $x$ is $x^2$, such as $x^2 - x - 6$. To solve $x^2 - x - 6 < 0$, we ask: for which numbers is this expression negative?

First we **factorise** it. That means writing it as two brackets multiplied together. For $x^2 - x - 6$, look for two numbers that:

- multiply to give the last number, $-6$, and
- add up to give the number in front of $x$, which is $-1$.

Those are $-3$ and $2$. So $x^2 - x - 6 = (x - 3)(x + 2)$. You can open the brackets to check: $x^2 + 2x - 3x - 6 = x^2 - x - 6$.

Why do brackets help? Because the sign of a product is easy to know: two brackets with the **same** sign multiply to a positive, and two with **different** signs multiply to a negative.

## Worked example 7: a quadratic inequality
<!-- bite: da6f44ad-077a-4dbf-839e-711307bfcfa4 -->

**Solve $x^2 - x - 6 < 0$.**

**Step 1: factorise.** $(x - 3)(x + 2) < 0$.

**Step 2: find where each bracket is 0.** $x - 3 = 0$ at $x = 3$, and $x + 2 = 0$ at $x = -2$. These are called the **critical values**. They cut the number line into three parts, and the sign can only change at one of them.

**Step 3: test one number from each part.**

| Part | Test number | $x - 3$ | $x + 2$ | Product |
|---|---|---|---|---|
| $x < -2$ | $-3$ | $-6$ (negative) | $-1$ (negative) | $+6$, positive |
| $-2 < x < 3$ | $0$ | $-3$ (negative) | $2$ (positive) | $-6$, **negative** |
| $x > 3$ | $4$ | $1$ (positive) | $6$ (positive) | $+6$, positive |

**Step 4: pick the part you want.** We want the product to be less than 0, so the answer is $\mathbf{-2 < x < 3}$.

![The curve y = x² − x − 6. It crosses the x-axis at −2 and 3. Between them it is below the axis, shaded, which is where the expression is negative. Outside them it is above the axis.](../../../images/ineq-ex7.svg)

The picture says the same thing. The curve is below the axis, which means negative, only between $-2$ and $3$. If the question were $x^2 - x - 6 > 0$, you would take the two outside parts: $x < -2$ or $x > 3$.

## Worked example 8: x at the bottom of a fraction
<!-- bite: 417414e9-34fc-47df-99d7-e81279e54da5 -->

**Solve $\dfrac{x + 3}{x - 2} \ge 2$.**

Your hand will want to multiply both sides by $x - 2$. Hold it! We don't know whether $x - 2$ is positive or negative, so we don't know whether to turn the sign. The safe way is to bring everything to one side and use a sign table.

$$\begin{aligned}
\frac{x + 3}{x - 2} &\ge 2 &&\text{subtract 2 from both sides} \\
\frac{x + 3}{x - 2} - 2 &\ge 0 &&\text{write 2 over the same bottom} \\
\frac{x + 3}{x - 2} - \frac{2(x - 2)}{x - 2} &\ge 0 &&\text{put them over one bottom} \\
\frac{x + 3 - 2(x - 2)}{x - 2} &\ge 0 &&\text{open the bracket} \\
\frac{x + 3 - 2x + 4}{x - 2} &\ge 0 &&\text{collect the } x \text{ terms} \\
\frac{-x + 3 + 4}{x - 2} &\ge 0 &&\text{add the numbers} \\
\frac{7 - x}{x - 2} &\ge 0
\end{aligned}$$

The critical values are $x = 7$ (the top is 0) and $x = 2$ (the bottom is 0).

| Part | Test number | $7 - x$ | $x - 2$ | Fraction |
|---|---|---|---|---|
| $x < 2$ | $0$ | $7$ (positive) | $-2$ (negative) | negative |
| $2 < x < 7$ | $3$ | $4$ (positive) | $1$ (positive) | **positive** |
| $x > 7$ | $8$ | $-1$ (negative) | $6$ (positive) | negative |

We want 0 or more, so we take the middle part. Now check the two ends:

- $x = 7$ makes the fraction $0$, and $0 \ge 0$ is true, so 7 is **included**.
- $x = 2$ makes the bottom $0$. Dividing by 0 is not allowed, so 2 is **never** included.

The answer is $\mathbf{2 < x \le 7}$.

![Number line for 2 < x ≤ 7: an open circle at 2, a filled circle at 7 and a line joining them.](../../../images/ineq-ex8.svg)

## Common pitfalls and traps
<!-- bite: 25d7468d-d23a-412f-95b2-b39ae3d034a6 -->

1. **Forgetting to turn the sign** after dividing by a negative number.
2. **Turning the sign when you subtract.** Subtracting never turns it.
3. **Multiplying by a bracket that has $x$ in it.** You don't know its sign. Use a sign table.
4. **Writing $x^2 < 9$ as $x < 3$.** Try $x = -10$: its square is 100, which is not less than 9. The answer is $-3 < x < 3$.
5. **Joining two separate stretches.** "$x < -3$ or $x > 4$" can't be written as $4 < x < -3$, because no number is above 4 and below −3 at once.
6. **Filling in the circle where the bottom of a fraction is 0.** That number is never allowed.

## Check your understanding
<!-- bite: f3b64121-6da3-4d4f-8600-cef8ddee8379 -->

1. <!-- q: mcq id="5620beee" -->
   Which inequality says "you need at least 40 marks to pass", if $m$ is your mark?

   - [ ] $m > 40$
   - [x] $m \ge 40$
   - [ ] $m \le 40$
   - [ ] $m < 40$

   <details><summary>Answer</summary>

   "At least 40" allows 40 itself and anything above it, so the sign is $\ge$.

   </details>

2. <!-- q: mcq id="b4ec7d40" -->
   In which of these steps must the sign turn round? Choose all that apply.

   - [ ] Subtracting 6 from both sides
   - [x] Dividing both sides by $-3$
   - [ ] Adding $-5$ to both sides
   - [x] Multiplying both sides by $-1$

   <details><summary>Answer</summary>

   Only multiplying or dividing by a negative number turns the sign. Adding or subtracting anything, even a negative number, leaves it alone.

   </details>

3. <!-- q: gap id="2b76a3a6" answers="open;filled|closed|solid" -->
   On a number line, $x > 6$ has an ___ circle at 6, and $x \le 6$ has a ___ circle at 6.

   <details><summary>Answer</summary>

   Open for $>$, because 6 is not included. Filled for $\le$, because 6 is included.

   </details>

4. <!-- q: open id="35be6bd0" -->
   Use the numbers 3 and 8 to explain to a friend why multiplying both sides by $-1$ turns an inequality round.

   <details><summary>Answer</summary>

   $3 < 8$ is true. Multiplying by $-1$ gives $-3$ and $-8$. Owing ₦3 is better than owing ₦8, so $-3 > -8$. On the number line, multiplying by $-1$ flips both numbers over 0, so the one that was further right is now further left.

   </details>

## Check your understanding: worked problems
<!-- bite: 5ab63aa1-b318-4586-9de1-0905744816ac -->

1. <!-- q: exact id="4c9daac4" answer="-3" -->
   Solve $4 - 5x \ge 19$. The answer has the form $x \le k$. What is $k$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   4 - 5x &\ge 19 &&\text{subtract 4 from both sides} \\
   -5x &\ge 15 &&\text{divide by } {-5}\text{, and turn the sign} \\
   x &\le \mathbf{-3}
   \end{aligned}$$

   </details>

2. <!-- q: mcq id="76a0d953" -->
   Solve the system $3x + 2 > 8$ and $2x - 5 \le 7$.

   - [ ] $x > 2$
   - [ ] $x \le 6$
   - [x] $2 < x \le 6$
   - [ ] No solution

   <details><summary>Answer</summary>

   The first: $3x > 6$, so $x > 2$. The second: $2x \le 12$, so $x \le 6$. Both are true for $2 < x \le 6$.

   </details>

3. <!-- q: gap id="16f14a51" answers="-1;4" -->
   $|2x - 3| < 5$ means ___ $< x <$ ___.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   |2x - 3| &< 5 &&\text{write it as a double inequality} \\
   -5 < 2x - 3 &< 5 &&\text{add 3 to all three parts} \\
   -2 < 2x &< 8 &&\text{divide all three parts by 2} \\
   \mathbf{-1} < x &< \mathbf{4}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="1494e19a" -->
   Solve $x^2 - 7x + 10 > 0$.

   - [ ] $2 < x < 5$
   - [x] $x < 2$ or $x > 5$
   - [ ] $x > 5$ only
   - [ ] $x < -5$ or $x > -2$

   <details><summary>Answer</summary>

   $-2$ and $-5$ multiply to 10 and add to $-7$, so it is $(x - 2)(x - 5) > 0$. The critical values are 2 and 5. Test $x = 0$: $(-2)(-5) = 10$, positive. Test $x = 3$: $(1)(-2) = -2$, negative. Test $x = 6$: $(4)(1) = 4$, positive. So take the two outside parts.

   </details>

5. <!-- q: open id="1bf454db" -->
   Solve $\dfrac{x + 7}{x - 1} \ge 3$, showing your sign table.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{x + 7}{x - 1} &\ge 3 &&\text{subtract 3 from both sides} \\
   \frac{x + 7}{x - 1} - 3 &\ge 0 &&\text{put them over one bottom} \\
   \frac{x + 7 - 3(x - 1)}{x - 1} &\ge 0 &&\text{open the bracket} \\
   \frac{x + 7 - 3x + 3}{x - 1} &\ge 0 &&\text{collect like terms} \\
   \frac{10 - 2x}{x - 1} &\ge 0
   \end{aligned}$$

   The critical values are 5 (the top is 0) and 1 (the bottom is 0).

   | Part | Test | $10 - 2x$ | $x - 1$ | Fraction |
   |---|---|---|---|---|
   | $x < 1$ | 0 | positive | negative | negative |
   | $1 < x < 5$ | 2 | positive | positive | **positive** |
   | $x > 5$ | 6 | negative | positive | negative |

   5 is included, and 1 never is. So $\mathbf{1 < x \le 5}$.

   </details>

## Flashcards
<!-- bite: 59003f87-7618-488f-ac5a-85278ff275a8 -->

1. <!-- card: id="56a03e50" --> When do you turn an inequality sign round?

   <details><summary>Answer</summary>

   When you multiply or divide both sides by a negative number.

   </details>

2. <!-- card: id="c76c4ba2" --> What is the modulus of a number?

   <details><summary>Answer</summary>

   Its distance from 0, also known as its absolute value. $|-5| = 5$.

   </details>

3. <!-- card: id="f94235f1" --> What does $|A| < k$ mean, without the upright lines?

   <details><summary>Answer</summary>

   $-k < A < k$, where $k$ is positive.

   </details>

4. <!-- card: id="84731f9e" --> What is a critical value of an inequality?

   <details><summary>Answer</summary>

   A number where a bracket becomes 0. The sign of the expression can only change there.

   </details>

5. <!-- card: id="f294e447" --> Why must you not multiply both sides by $x - 2$?

   <details><summary>Answer</summary>

   You don't know if it is positive or negative, so you don't know whether to turn the sign.

   </details>

## Before moving on
<!-- bite: effd364b-2394-4eaa-ae7b-6848acb265ce -->

You are done when you can, with the lesson closed:

- [ ] Solve $7 - 2x > 15$ and draw the answer.
- [ ] Solve a system in one unknown by finding the overlap.
- [ ] Solve $x^2 - x - 6 < 0$ with a sign table.

Here the answer was a stretch of a line, because there was only one unknown. But a trader deciding how many trays of two different snacks to make has two unknowns, and a line is not enough to draw that. **Next:** [[mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities|Inequalities 2: Systems with Two Unknowns]], where the answer becomes an area on a graph.

## Related
<!-- bite: 4247d6a9-2af5-4f10-9b0b-749f666f6f8e -->

- [[mathematics/01-core/02-algebra/02-linear-equations/01-linear-equations|Linear Equations]]
- [[mathematics/01-core/02-algebra/06-inequalities/02-systems-of-inequalities|Inequalities 2: Systems with Two Unknowns]]

## About this lesson
<!-- bite: 68a09a3e-6be6-471c-b1e3-8fc3e4673258 -->

**Level:** Foundation. Part 1 of 2 on inequalities. **Covers:** the four signs, number lines and interval notation, linear and double inequalities, systems in one unknown, modulus, quadratic and fraction inequalities. Every answer is checked, and every picture drawn, by `scripts/diagrams/inequalities.py`.
