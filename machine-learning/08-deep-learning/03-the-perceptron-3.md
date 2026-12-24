---
id: cef297a4-a517-4c02-81b9-16320ae2852e
---

# The Perceptron 3: What It Can and Can't Learn

**A perceptron can learn two classes only when one straight line can separate them.**

## Before you start
<!-- bite: 6bb9f33b-448a-42df-a02f-54130485bd8b -->

Read [[machine-learning/08-deep-learning/02-the-perceptron-2|The Perceptron 2]] first. You need the score, the line it draws, and the learning loop.

After this lesson you will be able to:

1. say whether two classes are linearly separable;
2. describe the three things a problem needs before a perceptron can solve it;
3. prove that no perceptron can learn XOR;
4. give three ways to handle data that no straight line can split.

## What linear separability is
<!-- bite: f6d45f29-0515-405c-8710-698c9b8f65d5 -->

Put blue and orange beads on a table, and lay a ruler between them. If you can place the ruler so that all the blue beads are on one side and all the orange ones are on the other, the beads are linearly separable.

> **Two classes are linearly separable if one straight line can put all of one class on one side and all of the other class on the other side.**

**Linear** means "with a straight line", and **separable** means "can be separated". With three features, the line becomes a flat sheet, called a **plane**. With more than three, it is called a **hyperplane**, which nobody can picture, but the sum is the same.

A perceptron draws one straight line. So this is exactly what it can and can't do.

## Think of it like this
<!-- bite: 7113c8ad-7c3f-4461-9f72-b1843a6b0c6d -->

You may make one straight cut across a pizza. If all the pepper is on the left half and all the mushrooms are on the right, one cut separates them. If the pepper sits at the top left and bottom right, with mushrooms in the other two corners, no single cut will do it.

**Where the picture stops working.** A pizza is flat, so you only get two directions. Data can have hundreds of features, and points that can't be split in two dimensions can sometimes be split in three.

## Three small problems
<!-- bite: 295351db-75c2-4fd5-bcba-e4c6664d9cfb -->

AND, OR and XOR each take two inputs that are 0 or 1:

- **AND** is 1 when **both** inputs are 1.
- **OR** is 1 when **at least one** input is 1.
- **XOR**, short for "exclusive or", is 1 when **exactly one** input is 1.

XOR is like a light with two switches, one at the top of the stairs and one at the bottom. The light is on when exactly one switch is flipped.

![AND and OR can each be split by one straight line. XOR cannot: its crosses sit at opposite corners](../images/pc-gates.svg)

## Worked example 1: does this line separate AND?
<!-- bite: 8a583450-5729-46dc-a7a2-e6cf6666b50e -->

Test the weights $w_0 = -1.5$, $w_1 = 1$ and $w_2 = 1$ on all four points of AND. The formula is $\text{score} = w_0 + w_1x_1 + w_2x_2$, which here is $-1.5 + x_1 + x_2$.

| Point | Class | Score | Answer |
| --- | --- | --- | --- |
| (0, 0) | 0 | −1.5 | 0 |
| (0, 1) | 0 | −0.5 | 0 |
| (1, 0) | 0 | −0.5 | 0 |
| (1, 1) | 1 | 0.5 | 1 |

Every answer matches its class. One working line is all you need, so **AND is linearly separable**.

You can see this line in the first picture above. To show that classes are separable, find one line. To show that they are **not** separable, you must prove that every line fails. That is the next example.

## Worked example 2: no line can separate XOR
<!-- bite: 3c5337d6-1773-4980-872d-383acd226a7b -->

Suppose some weights did work. Then each point of XOR gives us a rule about them. Class 1 needs a score above 0, and class 0 needs a score of 0 or below.

| Point | Class | What its score must be |
| --- | --- | --- |
| (0, 0) | 0 | $w_0 \le 0$ |
| (0, 1) | 1 | $w_0 + w_2 > 0$ |
| (1, 0) | 1 | $w_0 + w_1 > 0$ |
| (1, 1) | 0 | $w_0 + w_1 + w_2 \le 0$ |

**Add the two class 1 rules.** Two numbers above 0 add up to a number above 0:

$$2w_0 + w_1 + w_2 > 0$$

**Add the two class 0 rules.** Two numbers that are 0 or below add up to 0 or below:

$$2w_0 + w_1 + w_2 \le 0$$

The left sides are the same. But one number can't be above 0 and not above 0 at the same time. So no such weights exist, and **XOR is not linearly separable**.

## What happens if you train on XOR anyway
<!-- bite: cfa6aa4c-ff40-4165-8d05-c6b2bc7df845 -->

Train a perceptron on XOR from zero, with $\eta = 1$. This is round 3:

| Point | Class | Score | Answer | Error | New $w_0$, $w_1$, $w_2$ |
| --- | --- | --- | --- | --- | --- |
| (0, 0) | 0 | 1 | 1 | −1 | 0, −1, 0 |
| (0, 1) | 1 | 0 | 0 | 1 | 1, −1, 1 |
| (1, 0) | 1 | 0 | 0 | 1 | 2, 0, 1 |
| (1, 1) | 0 | 3 | 1 | −1 | 1, −1, 0 |

Round 3 started from 1, −1, 0, and it ends at 1, −1, 0. So round 4 is exactly the same, and so is every round after it. It is like a dog chasing its tail.

## Seeing the loop
<!-- bite: dc1b8121-c1b1-4d6a-9514-949c300a879a -->

Here is the line after each of the four corrections. Each one fixes one corner and breaks another.

![One round of learning XOR. The line jumps to four different places, each one gets some corner wrong, and the next round is the same again](../images/pc-xor-loop.svg)

## The promise the perceptron makes
<!-- bite: 1eb712e5-66f0-4db3-8fd5-6ace90406ebc -->

For separable classes there is a famous result, the **perceptron convergence theorem**:

> **If the two classes are linearly separable, the perceptron learning algorithm finds a line that separates them after a finite number of corrections.**

**Finite** means that it does come to an end. It may take many rounds, but it will stop.

If the classes are **not** separable, it never stops. That is why the program in the last lesson has a limit of 20 rounds.

So "it hasn't stopped yet" proves nothing. The classes may not be separable, or they may only need more rounds.

## Which problems a perceptron can solve
<!-- bite: 3881f20d-480b-4792-bfe4-6ed3922c9bb1 -->

Exams ask for this list. A problem needs three things:

1. **Its objects can be described by numbers.** The perceptron multiplies inputs by weights, so "sweet" must become a number, such as 6 out of 10.
2. **It sorts objects into two classes, with labelled examples to learn from.** The answer is only 1 or 0, and learning needs the correct class to compare with.
3. **The two classes are linearly separable.** Otherwise the weights never settle.

Spam or not spam, from counts of certain words, often fits all three. Guessing tomorrow's temperature fails the second, because the answer isn't one of two classes.

## When no straight line works
<!-- bite: 1b9c125d-1229-424f-9b0e-ae5049bd7772 -->

Real data is often not separable. There are three common ways out:

1. **Add a new feature,** worked out from the old ones, so that a flat boundary works in the bigger space. [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel machines]] do this.
2. **Join several neurons in layers.** Each one draws a line, and the next layer combines them.
3. **Use a method that needs no straight line,** such as [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|k-nearest neighbours]] or a [[machine-learning/06-classical-ml/09-decision-trees-1|decision tree]].

If only a few points are on the wrong side, because of mistakes in the data, you can also keep the straight line and accept a few errors.

The next two examples solve XOR with the first way and then the second.

## Worked example 3: add a feature
<!-- bite: 919cf71b-26a0-4699-aaac-2dcd80186d0a -->

Give XOR a third feature, $x_3 = x_1 \times x_2$. Then use the weights $w_0 = -0.5$, $w_1 = 1$, $w_2 = 1$ and $w_3 = -2$.

The formula is $\text{score} = w_0 + w_1x_1 + w_2x_2 + w_3x_3$, which here is $-0.5 + x_1 + x_2 - 2x_3$.

| $x_1$ | $x_2$ | Class | $x_3 = x_1x_2$ | Score |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | −0.5 |
| 0 | 1 | 1 | 0 | 0.5 |
| 1 | 0 | 1 | 0 | 0.5 |
| 1 | 1 | 0 | 1 | −0.5 |

Class 1 has scores above 0, and class 0 has scores below 0. **One perceptron with three inputs solves XOR.**

## Seeing example 3
<!-- bite: 982901f0-92ed-4832-84e3-58bb767c6693 -->

The new feature lifts the point (1, 1) up, away from the others. Now a straight line fits between them.

![XOR with the new feature x3, the product of the inputs. Across is x1 plus x2 and up is x3: now one straight line has the crosses on one side and the dots on the other](../images/pc-xor-feature.svg)

## Worked example 4: join three neurons
<!-- bite: 31632e35-9254-4c43-81fd-e5caea16ab52 -->

Look at XOR in words: "at least one is 1, but not both". That is OR, but not AND. Both of those are separable, so give each its own neuron, and let a third one combine them:

- **OR neuron:** $\text{score} = -0.5 + x_1 + x_2$
- **AND neuron:** $\text{score} = -1.5 + x_1 + x_2$
- **Last neuron:** $\text{score} = -0.5 + \text{OR} - \text{AND}$

| $x_1$ | $x_2$ | OR | AND | Last score | Answer |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | −0.5 | 0 |
| 0 | 1 | 1 | 0 | 0.5 | 1 |
| 1 | 0 | 1 | 0 | 0.5 | 1 |
| 1 | 1 | 1 | 1 | −0.5 | 0 |

The answers are exactly XOR. **Three simple neurons do what one can't.**

## Seeing example 4
<!-- bite: a48934d7-7206-4f94-8d75-2e06598a62ee -->

![Two inputs feed two neurons, one that does OR and one that does AND. A third neuron takes OR minus AND and gives XOR](../images/pc-xor-net.svg)

This is a small neural network. The OR and AND neurons sit in the middle, in what is called a **hidden layer**. A network of layers like this is a **multi-layer perceptron**, or MLP.

## Common pitfalls and traps
<!-- bite: b869fc57-865a-44d4-8e44-0b1c68b3184e -->

- **Saying a perceptron can't learn OR or AND.** It can. XOR is the one it can't.
- **Thinking more training will fix XOR.** No line exists, so no amount of training finds one.
- **Trying a few lines and giving up.** Failing with some lines doesn't prove that classes aren't separable. You need an argument that covers every line.
- **Thinking that layers alone are enough.** The neurons in the middle must turn their score into 0 or 1, or bend it in some way. The next lesson shows why.

## Check your understanding
<!-- bite: 6a381db5-78cb-44cf-b432-b11417370dde -->

Try each one before you open the answer.

1. <!-- q: mcq id="d3c15ecc" -->
   Which of these can one perceptron with two inputs **not** learn?

   - [ ] AND
   - [ ] OR
   - [x] XOR
   - [ ] "Class 1 when $x_1$ is more than 5"

   <details><summary>Answer</summary>

   XOR. Its two classes sit at opposite corners, so no straight line separates them. The last option is a vertical line at 5.

   </details>

2. <!-- q: open id="5c15947c" -->
   Describe three characteristics of a problem that can be solved with the perceptron algorithm.

   <details><summary>Answer</summary>

   Its objects can be described by numbers, because the inputs are multiplied by weights. It has two classes and labelled examples, because the answer is 1 or 0 and learning compares it with the correct class. And the two classes are linearly separable, because the perceptron draws only one straight line.

   </details>

3. <!-- q: mcq id="cf4ac205" -->
   You train a perceptron on two classes that are not linearly separable. What happens?

   - [ ] It stops with a curved line
   - [ ] It stops with the best straight line
   - [x] It keeps making mistakes and never settles
   - [ ] All its weights go to 0

   <details><summary>Answer</summary>

   It never settles. Every line gets at least one example wrong, and each mistake moves the weights again. So give the training loop a limit.

   </details>

4. <!-- q: open id="a347d565" -->
   Explain how pattern recognition can still be done on data that is not linearly separable.

   <details><summary>Answer</summary>

   Add features worked out from the old ones, so that a flat boundary works in the bigger space, as kernel machines do. Or join neurons in layers, so that several lines combine into a bent boundary. Or use a method that needs no straight line, such as k-nearest neighbours or a decision tree.

   </details>

## Check your understanding: worked problems
<!-- bite: a64772cb-9269-4ba6-a06f-138ba828c28f -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="f0eea2d3" answer="0.5" accept="1/2" -->
   A perceptron for OR has $w_0 = -0.5$, $w_1 = 1$ and $w_2 = 1$. What is its score for the point (1, 0)?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{score} &= w_0 + w_1x_1 + w_2x_2 &&\text{put the values in} \\
   \text{score} &= -0.5 + 1(1) + 1(0) &&\text{multiply, then add} \\
   \text{score} &= 0.5
   \end{aligned}$$

   It is above 0, so the answer is 1, which is right for OR.

   </details>

2. <!-- q: mcq id="52f660cd" -->
   Class 1 is at (0, 0) and (2, 2). Class 0 is at (0, 2) and (2, 0). Are the classes linearly separable?

   - [ ] Yes
   - [x] No

   <details><summary>Answer</summary>

   No. Each class sits at two opposite corners of a square, just like XOR. The middle of the square, (1, 1), is halfway between the two class 1 points and also halfway between the two class 0 points. It would have to be on both sides of the line at once.

   </details>

3. <!-- q: exact id="bb44ffad" answer="-0.5" accept="-1/2" -->
   A perceptron has the three features $x_1$, $x_2$ and $x_3 = x_1 \times x_2$, with the weights $w_0 = -0.5$, $w_1 = 1$, $w_2 = 1$ and $w_3 = -2$. What is its score when $x_1 = 1$ and $x_2 = 1$?

   <details><summary>Answer</summary>

   First, $x_3 = 1 \times 1 = 1$.

   $$\begin{aligned}
   \text{score} &= w_0 + w_1x_1 + w_2x_2 + w_3x_3 &&\text{put the values in} \\
   \text{score} &= -0.5 + 1(1) + 1(1) + (-2)(1) &&\text{multiply, then add} \\
   \text{score} &= -0.5
   \end{aligned}$$

   </details>

## Practice — independent task
<!-- bite: 8be2e4ce-41f1-4cfe-954b-d4252fc123fd -->

Take `perceptron.py` from [[machine-learning/08-deep-learning/02-the-perceptron-2|The Perceptron 2]] and change the classes to XOR: 0, 1, 1, 0. Run it and watch the weights at the end of each round. Then give it the third feature, $x_1 \times x_2$, with its own weight, raise the limit to 100 rounds, and run it again.

**Done when** the first version repeats the weights `1 -1 0` from round 2 onwards, and the second version reaches a round with 0 mistakes.

## Before moving on
<!-- bite: b74d4a0a-0ccc-4e4f-970f-e66828b8ba5b -->

You're done when you can define linear separability, list the three things a problem needs, and prove that XOR can't be learned by one perceptron.

**Next:** [[machine-learning/08-deep-learning/04-neural-network-fundamentals-1|Neural Network Fundamentals 1]]. Three neurons solved XOR. Next, whole layers of them, and what each neuron does to its score before passing it on.

## Related
<!-- bite: 9526bbb8-603e-40ac-b7d4-0bdbd11820f1 -->

- [[artificial-intelligence/01-foundations/05-history-of-ai-1|History of AI 1]]: how the XOR problem helped to slow down research on neural networks.
- [[old-unilag-systems-engineering/500l/ssg-518-mock-exam-3|SSG 518 Mock Exam 3]]: a real paper with a whole question on the perceptron.

## About this lesson
<!-- bite: 3c0b8a89-083d-4311-882a-fbdd75d32dbf -->

**Level:** introductory. Lesson 3 of section 08 (deep learning), part 3 of 3 on the perceptron. It covers linear separability, the XOR proof, the convergence theorem (stated, not proved) and three ways round the limit, with four worked examples. Every number is checked by `scripts/diagrams/ml_perceptron.py`, which also draws the pictures.
