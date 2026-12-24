---
id: 760c7005-21a3-418b-b7db-8cf0691d7278
---

# The Perceptron 2: How It Learns

**A perceptron learns by moving its weights a little each time it gets an example wrong.**

## Before you start
<!-- bite: e6c43972-1cdf-477b-860e-a4b6e6f120e5 -->

Read [[machine-learning/08-deep-learning/01-the-perceptron-1|The Perceptron 1]] first. You need the score, $w_0 + w_1x_1 + w_2x_2$, and the rule that a score above 0 means class 1.

After this lesson you will be able to:

1. correct a perceptron's weights after a mistake;
2. train a perceptron by hand until it makes no mistakes;
3. write the same thing as a short Python program.

## What perceptron learning is
<!-- bite: 04df993c-3535-4d08-b118-5139bc789726 -->

In the last lesson somebody gave us the weights. But who knows how much sweetness should count? Nobody does. So we let the perceptron find out.

We show it mangoes that somebody has already labelled "ripe" or "not ripe". It guesses. When it is right, it changes nothing. When it is wrong, it moves its weights so that it does better on that mango.

> **The perceptron learning algorithm goes through labelled examples one at a time and, after each mistake, changes the weights by the learning rate times the error times the input, until a whole round has no mistake.**

An **algorithm** is a list of clear steps. **Labelled** means that we already know the right class. The **error** and the **learning rate** come next.

## Think of it like this
<!-- bite: 6b7a4c63-3975-4875-9ddf-e96ace1d92f2 -->

You are learning to salt soup. Too little salt, and people complain, so next time you add more. Too much, and you add less. If nobody complains, you leave it alone. After enough pots, you know how much to add.

**Where the picture stops working.** Salt is one number. A perceptron moves all its weights at once, and it moves most the ones whose inputs were biggest.

## The learning loop
<!-- bite: bc7db2ce-a503-44d3-b2c2-264403b5ff41 -->

![The learning loop: take one example, work out the answer, compare it with the correct class, and if it is wrong move the weights; then take the next example](../images/pc-loop.svg)

Going once through all the examples is called a **round**, or an **epoch**. Stop when a whole round goes by with no mistake.

## The error
<!-- bite: f74dc5de-fc8e-4312-a01d-c31da7d79425 -->

The error says which way the perceptron was wrong:

$$\text{error} = \text{correct class} - \text{answer}$$

There are only three possible values:

| Correct class | Answer | Error | What it means |
| --- | --- | --- | --- |
| 1 | 0 | 1 | the score was too low: push it up |
| 0 | 1 | −1 | the score was too high: push it down |
| the same as the answer | | 0 | right: change nothing |

## The learning rule
<!-- bite: ed9a615d-b93b-4dbe-9c50-d7251f8e28e7 -->

Each weight moves by three things multiplied together:

$$\text{new } w = \text{old } w + \eta \times \text{error} \times x$$

Here $x$ is the input that belongs to that weight. The Greek letter $\eta$ (say "eta") is the **learning rate**: how big a step to take. It is a number you choose, such as 1 or 0.5.

The bias has no input of its own, so use 1 for its $x$:

$$\text{new } w_0 = \text{old } w_0 + \eta \times \text{error}$$

In words: if the score was too low, add some of the input to its weight. If it was too high, take some away.

## Worked example 1: the score was too low
<!-- bite: c0b47e8c-7cb1-4a75-b36a-3c56da43dc57 -->

The weights are $w_0 = -4$, $w_1 = 1$ and $w_2 = 1$, and $\eta = 1$. The object (2, 1) is in class 1. Correct the weights if you need to.

**Step 1: the answer.** We want $\text{score} = ?$

$$\begin{aligned}
\text{score} &= w_0 + w_1x_1 + w_2x_2 &&\text{put the values in} \\
\text{score} &= -4 + 1(2) + 1(1) &&\text{multiply, then add} \\
\text{score} &= -1
\end{aligned}$$

−1 is not above 0, so the answer is 0. The correct class is 1. That is a mistake.

**Step 2: the error.**

$$\begin{aligned}
\text{error} &= \text{correct class} - \text{answer} &&\text{put the values in} \\
\text{error} &= 1 - 0 &&\text{subtract} \\
\text{error} &= 1
\end{aligned}$$

**Step 3: the new weights.** Each line is $\text{new } w = \text{old } w + \eta \times \text{error} \times x$:

| Weight | Old | $\eta \times \text{error} \times x$ | New |
| --- | --- | --- | --- |
| $w_0$ | −4 | $1 \times 1 \times 1 = 1$ | **−3** |
| $w_1$ | 1 | $1 \times 1 \times 2 = 2$ | **3** |
| $w_2$ | 1 | $1 \times 1 \times 1 = 1$ | **2** |

**Check.** The new score is $-3 + 3(2) + 2(1) = 5$. That is above 0, so the answer is now 1, which is right.

## Seeing example 1
<!-- bite: 26d742ff-7032-4c3d-9d8d-0cdd55b85761 -->

The correction moves the line, and the object ends up on the right side of it.

![The line before and after the correction: the ripe mango at (2, 1) moves from score minus 1 to score 5](../images/pc-ex1-update.svg)

## Worked example 2: the score was too high
<!-- bite: 119cdaeb-6759-4605-acf1-6f80f657af74 -->

The weights are $w_0 = 1$, $w_1 = 2$ and $w_2 = -1$, and $\eta = 0.5$. The object (3, 2) is in class 0. Correct the weights if you need to.

**Step 1: the answer.** We want $\text{score} = ?$

$$\begin{aligned}
\text{score} &= w_0 + w_1x_1 + w_2x_2 &&\text{put the values in} \\
\text{score} &= 1 + 2(3) + (-1)(2) &&\text{multiply, then add} \\
\text{score} &= 5
\end{aligned}$$

5 is above 0, so the answer is 1. The correct class is 0. That is a mistake.

**Step 2: the error.**

$$\begin{aligned}
\text{error} &= \text{correct class} - \text{answer} &&\text{put the values in} \\
\text{error} &= 0 - 1 &&\text{subtract} \\
\text{error} &= -1
\end{aligned}$$

**Step 3: the new weights.** Each line is $\text{new } w = \text{old } w + \eta \times \text{error} \times x$:

| Weight | Old | $\eta \times \text{error} \times x$ | New |
| --- | --- | --- | --- |
| $w_0$ | 1 | $0.5 \times (-1) \times 1 = -0.5$ | **0.5** |
| $w_1$ | 2 | $0.5 \times (-1) \times 3 = -1.5$ | **0.5** |
| $w_2$ | −1 | $0.5 \times (-1) \times 2 = -1$ | **−2** |

**Check.** The new score is $0.5 + 0.5(3) - 2(2) = -2$. That is below 0, so the answer is now 0, which is right.

## Seeing example 2
<!-- bite: 6b3b2372-f5f4-4f6e-9fb0-c4cd6d68c396 -->

This time the line moves so that the object drops out of the shaded side.

![The line before and after the correction: the class 0 object at (3, 2) moves from score 5 to score minus 2](../images/pc-ex2-update.svg)

One correction isn't always enough. With a small $\eta$ or a very wrong score, the same object may need several.

## Worked example 3: a full training run
<!-- bite: 11694e61-270c-444c-8aaf-6952e91fc5ed -->

Now train a perceptron from nothing. Four mangoes were scored for sweetness and softness from 0 to 2. Class 1 is ripe.

| Mango | Sweetness, $x_1$ | Softness, $x_2$ | Class |
| --- | --- | --- | --- |
| A | 2 | 2 | 1 |
| B | 1 | 0 | 0 |
| C | 1 | 2 | 1 |
| D | 0 | 1 | 0 |

Start with all the weights at 0, and use $\eta = 1$. Take the mangoes in order, and always use the newest weights.

## Example 3, round 1
<!-- bite: 4f138084-ef07-4f98-ade9-e53c766c9277 -->

| Mango | Class | Score | Answer | Error | New $w_0$, $w_1$, $w_2$ |
| --- | --- | --- | --- | --- | --- |
| (2, 2) | 1 | 0 | 0 | 1 | **1, 2, 2** |
| (1, 0) | 0 | 3 | 1 | −1 | **0, 1, 2** |
| (1, 2) | 1 | 5 | 1 | 0 | 0, 1, 2 |
| (0, 1) | 0 | 2 | 1 | −1 | **−1, 1, 1** |

Read the second row slowly. The weights are now 1, 2, 2, so the score is $1 + 2(1) + 2(0) = 3$. That gives 1, but the class is 0, so the error is −1. Take the input away from each weight: $1 - 1 = 0$, $2 - 1 = 1$ and $2 - 0 = 2$.

There were three mistakes, so we need another round.

## Example 3, round 2
<!-- bite: dd5b4410-39c5-4644-a301-d8ed37be0d4e -->

| Mango | Class | Score | Answer | Error | New $w_0$, $w_1$, $w_2$ |
| --- | --- | --- | --- | --- | --- |
| (2, 2) | 1 | 3 | 1 | 0 | −1, 1, 1 |
| (1, 0) | 0 | 0 | 0 | 0 | −1, 1, 1 |
| (1, 2) | 1 | 2 | 1 | 0 | −1, 1, 1 |
| (0, 1) | 0 | 0 | 0 | 0 | −1, 1, 1 |

A whole round with no mistake, so stop. The perceptron has learned **$w_0 = -1$, $w_1 = 1$, $w_2 = 1$**. A mango is ripe when sweetness plus softness is more than 1.

## Seeing example 3
<!-- bite: 848a9cbc-068e-42d6-beeb-52c992c5354a -->

![The line after each of the three corrections. Only after the third are both ripe mangoes on the shaded side and both unripe ones off it](../images/pc-run.svg)

Look at the last picture. The line passes right through mangoes B and D. The perceptron stops as soon as it makes no mistake, so it takes the first line that works, not the best one. Finding the line with the widest gap on both sides is the job of [[machine-learning/06-classical-ml/25-kernel-machines-1|support vector machines]].

## The same thing in Python
<!-- bite: 1d127585-4109-4c9c-8b47-0a4de1020f46 -->

This program learns OR: the class is 1 when at least one input is 1. Save it as `perceptron.py` and run `python3 perceptron.py`.

```python
DATA = [((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 1)]
RATE = 1
w0, w1, w2 = 0, 0, 0

for round_number in range(1, 21):
    mistakes = 0
    for (x1, x2), correct in DATA:
        score = w0 + w1 * x1 + w2 * x2
        answer = 1 if score > 0 else 0
        error = correct - answer
        if error != 0:
            mistakes += 1
            w0 += RATE * error
            w1 += RATE * error * x1
            w2 += RATE * error * x2
    print(f"round {round_number}: {mistakes} mistakes, weights {w0} {w1} {w2}")
    if mistakes == 0:
        break
```

It prints:

```text
round 1: 1 mistakes, weights 1 0 1
round 2: 2 mistakes, weights 1 1 1
round 3: 1 mistakes, weights 0 1 1
round 4: 0 mistakes, weights 0 1 1
```

The `range(1, 21)` stops it after 20 rounds, even if it is still making mistakes. The next lesson shows why you need that.

## Common pitfalls and traps
<!-- bite: 862efe44-41da-4559-83ae-bc228b304c4e -->

- **Changing the weights when the answer was right.** The error is 0, so nothing moves.
- **Using old weights.** After a correction, the next example uses the new weights straight away.
- **Stopping too early.** You need a whole round with no mistake, not only one right answer.
- **Forgetting the bias.** It moves too, by $\eta \times \text{error}$.

## Check your understanding
<!-- bite: fe156822-2007-470a-b68f-aa4dd57b8426 -->

Try each one before you open the answer.

1. <!-- q: mcq id="592f66f9" -->
   When does a perceptron change its weights?

   - [ ] After every example
   - [x] Only after a mistake
   - [ ] Only at the end of a round
   - [ ] Only when the score is 0

   <details><summary>Answer</summary>

   Only after a mistake. When the answer is right, the error is 0, so every change is 0.

   </details>

2. <!-- q: exact id="2c8216d3" answer="-1" -->
   The correct class is 0 and the perceptron answers 1. What is the error?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{error} &= \text{correct class} - \text{answer} &&\text{put the values in} \\
   \text{error} &= 0 - 1 &&\text{subtract} \\
   \text{error} &= -1
   \end{aligned}$$

   The score was too high, so the weights must bring it down.

   </details>

3. <!-- q: open id="dbd66724" -->
   How does a perceptron know when to stop learning?

   <details><summary>Answer</summary>

   It stops when it goes through all the examples once and makes no mistake. All of them are then on the correct side of the line, so no weight would change again.

   </details>

## Check your understanding: worked problems
<!-- bite: c293b06f-c6c9-4391-84f9-ec5d38cba167 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="4c3288b4" answer="-4" -->
   The weights are $w_0 = 0$, $w_1 = 1$ and $w_2 = -2$. What is the score of the object (2, 3)?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{score} &= w_0 + w_1x_1 + w_2x_2 &&\text{put the values in} \\
   \text{score} &= 0 + 1(2) + (-2)(3) &&\text{multiply, then add} \\
   \text{score} &= -4
   \end{aligned}$$

   </details>

2. <!-- q: gap id="a525ae80" answers="1;3;1" -->
   The weights are $w_0 = 0$, $w_1 = 1$ and $w_2 = -2$, and $\eta = 1$. The object (2, 3) is in class 1, but its score is −4, so the answer is 0. After the correction, $w_0$ is ___, $w_1$ is ___ and $w_2$ is ___.

   <details><summary>Answer</summary>

   The error is $1 - 0 = 1$. Use $\text{new } w = \text{old } w + \eta \times \text{error} \times x$:

   - $w_0 = 0 + 1 \times 1 \times 1 = 1$
   - $w_1 = 1 + 1 \times 1 \times 2 = 3$
   - $w_2 = -2 + 1 \times 1 \times 3 = 1$

   </details>

3. <!-- q: gap id="443025a2" answers="1.5;0.5;0" -->
   The weights are $w_0 = 2$, $w_1 = 1$ and $w_2 = 1$, and $\eta = 0.5$. The object (1, 2) is in class 0, but its score is 5, so the answer is 1. After the correction, $w_0$ is ___, $w_1$ is ___ and $w_2$ is ___.

   <details><summary>Answer</summary>

   The error is $0 - 1 = -1$. Use $\text{new } w = \text{old } w + \eta \times \text{error} \times x$:

   - $w_0 = 2 + 0.5 \times (-1) \times 1 = 1.5$
   - $w_1 = 1 + 0.5 \times (-1) \times 1 = 0.5$
   - $w_2 = 1 + 0.5 \times (-1) \times 2 = 0$

   </details>

## Practice — independent task
<!-- bite: 30639ef0-9abb-4ea3-83b5-f691883fe70e -->

Make the program learn AND, where the class is 1 only when both inputs are 1.

1. Change only the classes in `DATA`: (0, 0), (0, 1) and (1, 0) are class 0, and (1, 1) is class 1.
2. Run it and count the rounds.
3. Use the last weights to work out the slope and intercept of its line, and draw it with the four points.

**Done when** the last line it prints is `round 6: 0 mistakes, weights -2 2 1`, and your line, with slope −2 and intercept 2, has only (1, 1) on its class 1 side.

## Before moving on
<!-- bite: 94bc79e5-bd1a-4c10-bfc5-ec2af3bcc417 -->

You're done when you can correct a set of weights by hand and train a perceptron on four points until a round has no mistake.

**Next:** [[machine-learning/08-deep-learning/03-the-perceptron-3|The Perceptron 3]]. OR and AND worked. Next, a four-point problem that the perceptron can never learn, however long you wait.

## Related
<!-- bite: a3c3fa0d-ec65-48bf-a5f9-8da5f2abccbb -->

- [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimization]]: gradient descent also takes small steps set by a learning rate.

## About this lesson
<!-- bite: 94da68f6-b178-4f30-83dc-304fb4089827 -->

**Level:** introductory. Lesson 2 of section 08 (deep learning), part 2 of 3 on the perceptron. It covers the error, the learning rule and a full training run, with three worked examples and a program. Every number, and the program's printed output, is checked by `scripts/diagrams/ml_perceptron.py`, which also draws the pictures.
