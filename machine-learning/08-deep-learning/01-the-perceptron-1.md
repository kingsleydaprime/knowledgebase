---
id: 98176f9e-ad6f-4fce-9cb1-4f16d9da529b
---

# The Perceptron 1: One Neuron and Its Line

**A perceptron adds up its inputs, each times a weight, and says yes if the total is above 0.**

## Before you start
<!-- bite: e9d3d9fe-2489-4b94-96c7-d841c1415c89 -->

You need only two things from school maths: working with negative numbers, and the straight line $y = mx + c$. It helps to have met sorting things into classes in [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

After this lesson you will be able to:

1. work out a perceptron's score and say which class it picks;
2. derive the slope and intercept of the line between the two classes;
3. draw that line and say which side is which, even when a weight is negative or 0.

## What a perceptron is
<!-- bite: 63882bf2-2867-433b-a37b-f086c1bf3e97 -->

You are at the market, picking mangoes. You look at two things: how sweet it smells and how soft it feels. You care about softness more. You add the two up in your head, and if the total is high enough, you buy.

A perceptron does the same thing with numbers. The standard definition is:

> **A perceptron is a single artificial neuron that multiplies each input by a weight, adds the results and a bias, and gives 1 if the total is above 0 and 0 if it is not.**

That is a mouthful, so the next part takes it word by word.

## The words in that definition
<!-- bite: 29ff97e2-01f9-4762-a469-8974ff712dcf -->

1. **Input**: a number that describes the object, such as sweetness 6. It is also called a **feature**.
2. **Weight**: a number that says how much an input matters. A bigger weight matters more.
3. **Bias**: a number added to the total, whatever the inputs are. It sets how hard it is to say yes.
4. **Artificial neuron**: a small sum inspired by a brain cell, which fires only when its signals are strong enough.

## Think of it like this
<!-- bite: a071cfa8-b55a-4bc4-8d9b-2ecddc276c6d -->

A panel of judges scores a singer. Each judge gives a mark, and some judges count more than others. The show adds up the marks and takes away the pass mark. If anything is left over, the singer goes through.

The marks are the inputs, how much each judge counts is the weight, and the pass mark is the bias, written as a negative number.

**Where the picture stops working.** On the show, people decide how much each judge counts. A perceptron finds its own weights from examples. You will see how in the next lesson.

## The score
<!-- bite: d90324e9-7334-4020-ad4a-91f10360aa9c -->

We write the inputs as $x_1$ and $x_2$, their weights as $w_1$ and $w_2$, and the bias as $w_0$. The total is called the **score**:

$$\text{score} = w_0 + w_1x_1 + w_2x_2$$

In words: start with the bias, then add each input times its weight.

Then the perceptron answers:

- **score above 0:** class 1;
- **score of 0 or below:** class 0.

Class 1 and class 0 are just names for the two groups, such as "ripe" and "not ripe". With more inputs you add more terms: $w_3x_3$, $w_4x_4$ and so on.

## Seeing one perceptron
<!-- bite: 10cfa957-139c-41a2-967d-866fe44f87c8 -->

This one judges a mango with sweetness 6 and softness 4, both out of 10. The weights are 1 and 2, and the bias is −10.

![A perceptron: sweetness 6 times weight 1, softness 4 times weight 2 and the bias minus 10 add up to 4, which is above 0, so the answer is ripe](../images/pc-neuron.svg)

Softness has the bigger weight, so it counts double.

## Worked example 1: is this mango ripe?
<!-- bite: dd6faf91-0393-4cda-a07f-52555da5d622 -->

A perceptron has $w_0 = -10$, $w_1 = 1$ (sweetness) and $w_2 = 2$ (softness). Mango A has sweetness 6 and softness 4. Mango B has sweetness 2 and softness 3. Which class is each in?

**Mango A.** We know $x_1 = 6$ and $x_2 = 4$. We want $\text{score} = ?$

$$\begin{aligned}
\text{score} &= w_0 + w_1x_1 + w_2x_2 &&\text{put the values in} \\
\text{score} &= -10 + 1(6) + 2(4) &&\text{multiply} \\
\text{score} &= -10 + 6 + 8 &&\text{add} \\
\text{score} &= 4
\end{aligned}$$

4 is above 0, so mango A is in **class 1: ripe**.

**Mango B.** We know $x_1 = 2$ and $x_2 = 3$. We want $\text{score} = ?$

$$\begin{aligned}
\text{score} &= w_0 + w_1x_1 + w_2x_2 &&\text{put the values in} \\
\text{score} &= -10 + 1(2) + 2(3) &&\text{multiply} \\
\text{score} &= -10 + 2 + 6 &&\text{add} \\
\text{score} &= -2
\end{aligned}$$

−2 is not above 0, so mango B is in **class 0: not ripe**.

## Seeing example 1
<!-- bite: 6b6b87d3-77ff-400e-b92c-c8460c2d29cb -->

Put each mango on a graph, with sweetness across and softness up.

![Mango A at sweetness 6, softness 4 is on the ripe side with score 4. Mango B at (2, 3) is on the other side with score minus 2](../images/pc-ex1-score.svg)

Every point in the shaded part has a score above 0. The edge of the shaded part is a straight line. Where does that line come from?

## Where the line comes from
<!-- bite: 53dbf681-6312-4405-b92e-314e7ceb5e02 -->

On one side of the line the score is above 0, and on the other side it is below 0. So **on the line itself, the score is exactly 0**:

$$w_0 + w_1x_1 + w_2x_2 = 0$$

This line has a name: the **decision boundary**, because the decision changes when you cross it.

To draw it, turn it into the straight line you know from school, $y = mx + c$. Here $m$ is the **slope**, how much the line goes up for each step across. And $c$ is the **intercept**, the height where the line crosses the upright axis.

## Deriving the slope and intercept
<!-- bite: 99d9dff3-ba83-4bb0-b9b5-4b3d2735c29a -->

On our graph, $x_2$ goes up the side, so it plays the part of $y$. Make it the subject:

$$\begin{aligned}
w_0 + w_1x_1 + w_2x_2 &= 0 &&\text{subtract } w_0 \text{ from both sides} \\
w_1x_1 + w_2x_2 &= -w_0 &&\text{subtract } w_1x_1 \text{ from both sides} \\
w_2x_2 &= -w_1x_1 - w_0 &&\text{divide both sides by } w_2 \\
x_2 &= -\frac{w_1}{w_2}x_1 - \frac{w_0}{w_2}
\end{aligned}$$

Put it beside $y = mx + c$ and read off the two parts:

$$\text{slope} = -\frac{w_1}{w_2} \qquad \text{intercept} = -\frac{w_0}{w_2}$$

In words: for the slope, divide the first weight by the second and change the sign. For the intercept, divide the bias by the second weight and change the sign.

The two weights alone set the slope. The bias only slides the line up or down.

## Worked example 2: draw the mango line
<!-- bite: fbe32e8c-c3c4-453a-996a-24bb041e4696 -->

Find the line for $w_0 = -10$, $w_1 = 1$ and $w_2 = 2$.

**The slope.** We want $\text{slope} = ?$

$$\begin{aligned}
\text{slope} &= -\frac{w_1}{w_2} &&\text{put the values in} \\
\text{slope} &= -\frac{1}{2}
\end{aligned}$$

**The intercept.** We want $\text{intercept} = ?$

$$\begin{aligned}
\text{intercept} &= -\frac{w_0}{w_2} &&\text{put the values in} \\
\text{intercept} &= -\frac{-10}{2} &&\text{divide} \\
\text{intercept} &= -(-5) &&\text{two minuses make a plus} \\
\text{intercept} &= 5
\end{aligned}$$

So the line is $x_2 = -\frac{1}{2}x_1 + 5$. Start at 5 on the upright axis. For every 2 steps across, go 1 down.

## Seeing example 2
<!-- bite: e6911c33-bc4b-4a2b-bdcc-2fc08e714453 -->

![The line softness = 5 minus half of sweetness: it starts at 5 and falls 1 for every 2 across](../images/pc-ex2-line.svg)

## Which side is class 1?
<!-- bite: d7d2209c-8076-412e-a365-8b7209fe91e8 -->

The line alone doesn't tell you. **Pick any point that is not on the line and work out its score.** If it is above 0, that point's side is class 1.

The easiest point is $(0, 0)$, because its score is just the bias $w_0$. In example 2 the bias is −10, so the side with $(0, 0)$ is class 0, and the other side is class 1.

## Worked example 3: a negative weight
<!-- bite: ae0e4958-d745-44f2-a328-ff90a85eabac -->

A lender looks at income ($x_1$) and debt ($x_2$), both in ₦100,000s. Debt should count **against** you, so its weight is negative: $w_0 = -2$, $w_1 = 1$, $w_2 = -1$. Class 1 means "lend". Find the line, then judge Ada (income 5, debt 1).

**The slope.** We want $\text{slope} = ?$

$$\begin{aligned}
\text{slope} &= -\frac{w_1}{w_2} &&\text{put the values in} \\
\text{slope} &= -\frac{1}{-1} &&\text{divide} \\
\text{slope} &= -(-1) &&\text{two minuses make a plus} \\
\text{slope} &= 1
\end{aligned}$$

**The intercept.** We want $\text{intercept} = ?$

$$\begin{aligned}
\text{intercept} &= -\frac{w_0}{w_2} &&\text{put the values in} \\
\text{intercept} &= -\frac{-2}{-1} &&\text{divide: minus by minus is plus} \\
\text{intercept} &= -2
\end{aligned}$$

**Ada's score.** We want $\text{score} = ?$

$$\begin{aligned}
\text{score} &= w_0 + w_1x_1 + w_2x_2 &&\text{put the values in} \\
\text{score} &= -2 + 1(5) + (-1)(1) &&\text{multiply} \\
\text{score} &= -2 + 5 - 1 &&\text{add} \\
\text{score} &= 2
\end{aligned}$$

2 is above 0, so the answer is **lend**.

## Seeing example 3
<!-- bite: 7e01e47e-fbd3-43eb-af15-616cc88836fa -->

Now the line goes up, and class 1 is **below** it.

![The line debt = income minus 2. Below it the score is above 0: (5, 1) scores 2 and gets the loan, and (3, 4) scores minus 3 and does not](../images/pc-ex3-negative.svg)

This is the trap: "above the line" doesn't always mean class 1. When $w_2$ is negative, class 1 is below. Always test a point.

## Worked example 4: when the second weight is 0
<!-- bite: ca5b6dc9-406c-4afd-a104-df675b3f46c4 -->

Take $w_0 = -6$, $w_1 = 2$ and $w_2 = 0$. The slope formula divides by $w_2$, and you can't divide by 0. So go back to the start, where the score is 0:

$$\begin{aligned}
w_0 + w_1x_1 + w_2x_2 &= 0 &&\text{put the values in} \\
-6 + 2x_1 + 0 &= 0 &&\text{add 6 to both sides} \\
2x_1 &= 6 &&\text{divide both sides by 2} \\
x_1 &= 3
\end{aligned}$$

The line is **vertical, at $x_1 = 3$**. It has no slope and no intercept.

## Seeing example 4
<!-- bite: 3aef1364-1c4d-407d-8184-64fc643e198a -->

![With the second weight 0 the line is vertical at x1 = 3](../images/pc-ex4-vertical.svg)

This makes sense: a weight of 0 means that $x_2$ doesn't matter at all. Only $x_1$ decides.

## Common pitfalls and traps
<!-- bite: e360aede-f8ca-44d6-bc09-52edbc84d7af -->

- **Forgetting the minus signs.** Both the slope and the intercept start with a minus.
- **Dividing the wrong way round.** The weight of the feature on the upright axis, $w_2$, goes at the bottom.
- **Guessing the side.** Test a point. $(0, 0)$ is quickest if the line doesn't pass through it.
- **Dropping the bias.** Without it, every line has to pass through $(0, 0)$.

## Check your understanding
<!-- bite: 08f4b5e1-e2c6-4bf0-bbf2-41ebfefe1f09 -->

Try each one before you open the answer.

1. <!-- q: mcq id="49a407a4" -->
   What does a perceptron's bias do to its line?

   - [ ] It changes the slope
   - [x] It slides the line without changing the slope
   - [ ] It makes the line curved
   - [ ] Nothing

   <details><summary>Answer</summary>

   It slides the line. The slope is $-\frac{w_1}{w_2}$, which has no $w_0$ in it. The intercept is $-\frac{w_0}{w_2}$, which does.

   </details>

2. <!-- q: gap id="3c730f96" answers="0|zero" -->
   On the line between a perceptron's two classes, the score is exactly ___.

   <details><summary>Answer</summary>

   0. On one side it is above 0, and on the other side it is below 0.

   </details>

3. <!-- q: open id="12bbdc3d" -->
   You have drawn a perceptron's line. How do you find out which side is class 1?

   <details><summary>Answer</summary>

   Pick a point that isn't on the line and work out its score. If the score is above 0, that point's side is class 1. If it is below 0, class 1 is the other side. The point (0, 0) is easiest, because its score is just the bias.

   </details>

## Check your understanding: worked problems
<!-- bite: 5f6c7a1b-a55d-42cf-b422-39b2990b896b -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="1ee86c67" answer="1" accept="one" -->
   A perceptron has $w_0 = -5$, $w_1 = 2$ and $w_2 = 1$. What is the score of the object (1, 4)?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{score} &= w_0 + w_1x_1 + w_2x_2 &&\text{put the values in} \\
   \text{score} &= -5 + 2(1) + 1(4) &&\text{multiply, then add} \\
   \text{score} &= 1
   \end{aligned}$$

   It is above 0, so the object is in class 1.

   </details>

2. <!-- q: exact id="55fd42ac" answer="-2" -->
   A perceptron has $w_0 = -8$, $w_1 = 4$ and $w_2 = 2$. What is the slope of its line?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{slope} &= -\frac{w_1}{w_2} &&\text{put the values in} \\
   \text{slope} &= -\frac{4}{2} &&\text{divide} \\
   \text{slope} &= -2
   \end{aligned}$$

   </details>

3. <!-- q: exact id="b99eb970" answer="4" -->
   A perceptron has $w_0 = -8$, $w_1 = 4$ and $w_2 = 2$. At what height does its line cross the $x_2$ axis?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{intercept} &= -\frac{w_0}{w_2} &&\text{put the values in} \\
   \text{intercept} &= -\frac{-8}{2} &&\text{divide} \\
   \text{intercept} &= 4
   \end{aligned}$$

   </details>

4. <!-- q: exact id="0fe5fb92" answer="4" accept="x1=4|x₁=4" -->
   A perceptron has $w_0 = -12$, $w_1 = 3$ and $w_2 = 0$. Its line is vertical. At what value of $x_1$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   w_0 + w_1x_1 + w_2x_2 &= 0 &&\text{put the values in} \\
   -12 + 3x_1 &= 0 &&\text{add 12 to both sides} \\
   3x_1 &= 12 &&\text{divide both sides by 3} \\
   x_1 &= 4
   \end{aligned}$$

   </details>

5. <!-- q: sketch id="570f28e2" -->
   A perceptron has $w_0 = -6$, $w_1 = 2$ and $w_2 = 3$. Draw its line on a graph with $x_1$ across and $x_2$ up. Mark the object (3, 3) and shade the class 1 side.

   <details><summary>Answer</summary>

   The slope is $-\frac{2}{3}$ and the intercept is $-\frac{-6}{3} = 2$. The object (3, 3) scores $-6 + 6 + 9 = 9$, so it is in class 1.

   ![The line through (0, 2) and (3, 0), with the point (3, 3) on the class 1 side](../images/pc-quiz-line.svg)

   **What to check in your drawing:**

   - The line crosses the $x_2$ axis at 2 and the $x_1$ axis at 3.
   - The point (3, 3) is above the line.
   - The shading is on the side of (3, 3), away from (0, 0).

   </details>

## Before moving on
<!-- bite: 6eecb501-c4c3-40af-aa6c-773bf19d673f -->

You're done when you can score an object, derive the slope and intercept from $w_0 + w_1x_1 + w_2x_2 = 0$, and say which side is class 1.

**Next:** [[machine-learning/08-deep-learning/02-the-perceptron-2|The Perceptron 2]]. Here the weights were given to you. Next, the perceptron finds them by itself, from its mistakes.

## Related
<!-- bite: d758ef42-99c9-458c-ab3c-deb07ce3a41c -->

- [[machine-learning/06-classical-ml/24-linear-models-2|Linear Models 2]]: logistic regression draws the same kind of line, but gives a probability.
- [[bio-inspired-computing/03-biological-neural-networks|Biological Neural Networks]]: the brain cell that inspired it.

## About this lesson
<!-- bite: 393513a8-2ca7-445e-8c35-90a82d2a0bc5 -->

**Level:** introductory. Lesson 1 of section 08 (deep learning), part 1 of 3 on the perceptron. It covers the score, the decision boundary, and its slope and intercept, with four worked examples. Every number is checked by `scripts/diagrams/ml_perceptron.py`, which also draws the pictures.
