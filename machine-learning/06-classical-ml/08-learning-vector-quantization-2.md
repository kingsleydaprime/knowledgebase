---
id: 7da2b07e-c72b-45fd-a9e5-d563493b7454
---

# Learning Vector Quantization 2: More Training Steps and Predicting

Learning Vector Quantization 1 worked one step where the winner had the right class. But what happens when it has the wrong class, step after step?

## Before you start
<!-- bite: 4838a426-d99b-4007-9d3c-6abd50ca58a8 -->

Read [[machine-learning/06-classical-ml/07-learning-vector-quantization-1|Learning Vector Quantization 1]] first: you need the update rule.

After this lesson you will be able to:

- work a training step with a wrong-class winner, several steps in a row, and three features;
- give a new point a class using trained prototypes;
- compare LVQ with KNN.

## What more training steps look like
<!-- bite: 5fb3fa3a-0bf6-4632-919a-7f364418780b -->

Learning Vector Quantization 1 worked one step where the winner had the right class. Real training meets every case: winners of the wrong class, step after step with α shrinking, and more than two features. The rule never changes; only the numbers do. Then the trained prototypes are used to classify.

Quick reminder before we start: α is the learning rate from [[machine-learning/06-classical-ml/07-learning-vector-quantization-1|Learning Vector Quantization 1]], the small number that sets how far each move goes.

Next: three worked training steps, then predicting.

## Worked example 1: the winner has the wrong class
<!-- bite: 8de60158-5081-494a-8c31-845d064b9ba0 -->

A new set-up. The prototypes are $w_1 = (1, 1)$ class A, $w_2 = (5, 5)$ class B and $w_3 = (6, 1)$ class A. The training point is $x = (4, 4)$, class A, and $\alpha = 0.2$.

**Find the winner** with squared distances:

- $w_1$: $(4-1)^2 + (4-1)^2 = 9 + 9 = 18$
- $w_2$: $(4-5)^2 + (4-5)^2 = 1 + 1 = 2$
- $w_3$: $(4-6)^2 + (4-1)^2 = 4 + 9 = 13$

$w_2$ wins with 2. **Compare classes:** $w_2$ is B and $x$ is A, so $w_2$ moves **away**. **Move it:** $x - w_2 = (-1, -1)$, so

$$
w_2 \leftarrow (5, 5) - 0.2 \times (-1, -1) = (5, 5) + (0.2, 0.2) = (5.2,\ 5.2)
$$

Subtracting a negative adds, so the prototype moves up and right, away from $x$. Notice that $w_1$ and $w_3$ are class A like $x$, but they don't move, because only the winner moves.

## Seeing example 1
<!-- bite: ace1612c-6c89-4d81-a8d8-9db058ca3c80 -->

The winner $w_2$ is class B, so its arrow points away from $x$.

![LVQ example 2: x at (4, 4) class A. Squared distances 18 to w1 (1, 1) A, 2 to w2 (5, 5) B and 13 to w3 (6, 1) A. The winner w2 has the wrong class, so an arrow shows it moving away from x, to (5.2, 5.2).](../images/lvq-ex2-wrong-class.svg)

## Worked example 2: two steps in a row
<!-- bite: 5d32554f-fae3-4e08-8dc6-be1f85c3f006 -->

Training goes through the points one at a time, and step 5 shrinks α as it goes. Start with $w_1 = (2, 2)$ class A and $w_2 = (6, 6)$ class B.

**Step 1:** $x = (4, 2)$, class A, $\alpha = 0.5$. Squared distances: 4 to $w_1$ and $4 + 16 = 20$ to $w_2$. $w_1$ wins and the classes match, so it moves closer:

$$
w_1 \leftarrow (2, 2) + 0.5 \times (2, 0) = (3, 2)
$$

**Step 2:** $x = (4, 5)$, class B, and α has shrunk to 0.25. Use the **new** $w_1 = (3, 2)$: squared distance $1 + 9 = 10$. To $w_2$: $4 + 1 = 5$. $w_2$ wins and the classes match:

$$
w_2 \leftarrow (6, 6) + 0.25 \times (-2, -1) = (6, 6) + (-0.5, -0.25) = (5.5,\ 5.75)
$$

Two things to remember: every step uses the prototypes as they are *now*, and a smaller α means a smaller step.

## Seeing example 2
<!-- bite: 5ec98ad2-ff39-464f-af98-9f32a8abaab8 -->

Step 1 moves $w_1$ halfway to its point. Step 2 moves $w_2$ only a quarter of the way, because α is smaller.

![LVQ example 3: step 1, alpha 0.5, moves w1 from (2, 2) halfway towards x = (4, 2), to (3, 2). Step 2, alpha 0.25, moves w2 from (6, 6) a quarter of the way towards x = (4, 5), to (5.5, 5.75).](../images/lvq-ex3-two-steps.svg)

## Worked example 3: three features
<!-- bite: 9358fe6e-4f5c-40f0-8731-aa3087d836bd -->

Nothing changes with more features: every sum just gets one more term. The prototypes are $w_1 = (1, 2, 3)$ class A and $w_2 = (4, 0, 2)$ class B. The training point is $x = (3, 1, 2)$, class A, and $\alpha = 0.1$.

**Winner:** to $w_1$, $4 + 1 + 1 = 6$. To $w_2$, $1 + 1 + 0 = 2$. $w_2$ wins, and it is class B, so it moves **away**.

**Move:** $x - w_2 = (-1, 1, 0)$, and

$$
w_2 \leftarrow (4, 0, 2) - 0.1 \times (-1, 1, 0) = (4.1,\ -0.1,\ 2)
$$

A coordinate can go negative. The third feature doesn't move at all, because $x$ and $w_2$ already agree on it.

## Seeing example 3
<!-- bite: 64654209-a057-478d-8cae-9eff37ac8272 -->

The bars find the winner. The table underneath does the move, one feature per column.

![LVQ example 4: squared distances from x = (3, 1, 2) class A are 2 to w2 (4, 0, 2) class B, the winner, and 6 to w1 (1, 2, 3) class A. The winner has the wrong class, so it moves away: x − w2 = (−1, 1, 0), times 0.1 is (−0.1, 0.1, 0), and w2 becomes (4.1, −0.1, 2).](../images/lvq-ex4-three-features.svg)

## Predicting a new point
<!-- bite: cf8fa941-3dd4-41db-847f-ebe536d69d9e -->

Suppose training stopped after that one step. The prototypes are now $w_1 = (2.2, 2.1)$ class A, $w_2 = (7, 6)$ class B and $w_3 = (1, 7)$ class B. A new point arrives at $(6, 5)$, and we don't know its class.

Find its nearest prototype, the same way as in training. The squared distances are $3.8^2 + 2.9^2 = 22.85$ to $w_1$, $1 + 1 = 2$ to $w_2$, and $25 + 4 = 29$ to $w_3$. The nearest is $w_2$, so the new point gets **class B**. Nothing moves when you predict.

## Seeing the prediction
<!-- bite: 8a6991bd-b9b2-499f-b17f-759d721f9021 -->

The new point's shortest line, 1.41, goes to $w_2$, so it takes $w_2$'s class.

![After training: w1 at (2.2, 2.1) class A, w2 at (7, 6) class B, w3 at (1, 7) class B. The new point at (6, 5) is 1.41 from w2, 4.78 from w1 and 5.39 from w3, so it gets class B.](../images/lvq-predict.svg)

## Check your understanding: predicting
<!-- bite: 4e992487-6039-4f66-86cd-66dca8db8d55 -->

Try each one before you open the answer.

1. <!-- q: mcq id="90e594d4" -->
   The trained prototypes are $w_1 = (1, 1)$ class A, $w_2 = (5, 5)$ class B and $w_3 = (8, 1)$ class B. What class does LVQ give the new point $(3, 2)$?

   - [x] A
   - [ ] B

   <details><summary>Answer</summary>

   A. The squared distances are $4 + 1 = 5$ to $w_1$, $4 + 9 = 13$ to $w_2$, and $25 + 1 = 26$ to $w_3$. The nearest is $w_1$, class A.

   </details>

2. <!-- q: mcq id="5770ae94" -->
   The trained prototypes are $w_1 = (0, 4)$ class Red, $w_2 = (4, 0)$ class Green and $w_3 = (4, 4)$ class Blue. What class does LVQ give the new point $(3, 1)$?

   - [ ] Red
   - [x] Green
   - [ ] Blue

   <details><summary>Answer</summary>

   Green. The squared distances are $9 + 9 = 18$ to $w_1$, $1 + 1 = 2$ to $w_2$, and $1 + 9 = 10$ to $w_3$. The nearest is $w_2$, class Green.

   </details>

3. <!-- q: open id="7b3f05d1" -->
   In training, the winning prototype moves. Why does nothing move when LVQ predicts a new point?

   <details><summary>Answer</summary>

   A new point has no known class. LVQ moves a prototype closer or away by comparing its class with the point's class, so without the point's class there is nothing to compare. Predicting only reads the prototypes; training is what changes them.

   </details>

## Strengths and weaknesses
<!-- bite: 22c79b9a-9c00-433c-a579-dfcecc6dcc49 -->

- **Strengths:** it needs little memory (only the prototypes are stored), predictions are fast, and it is easy to understand because each prototype is a typical example of its class.
- **Weaknesses:** we must choose the number of prototypes and the learning rate, the result depends on where the prototypes start, and it needs numeric features that are scaled (see [[machine-learning/06-classical-ml/06-distance-measures|distance measures]] and [[machine-learning/03-working-with-data/02-feature-engineering-and-scaling|feature scaling]]).

**KNN compared with LVQ:** KNN stores every training point and does all the work at prediction time (a lazy learner). LVQ does its work during training and then keeps only a few prototypes, so prediction is much faster.

## Check your understanding
<!-- bite: 3dc9beca-049b-44a2-a96d-7fc6672c1704 -->

Try each one before you open the answer.

1. <!-- q: gap id="cf9996ea" answers="2;3" -->
   Fill in the gaps. w = (1, 1), x = (3, 5), α = 0.5, and they have the same class. w moves to (___, ___).

   <details><summary>Answer</summary>

   x − w = (2, 4). w + 0.5 × (2, 4) = (1, 1) + (1, 2) = (2, 3).

   </details>

2. <!-- q: gap id="78d81a09" answers="0;-1|−1" -->
   Fill in the gaps. w = (1, 1), x = (3, 5), α = 0.5, and the classes are different. w moves to (___, ___).

   <details><summary>Answer</summary>

   w − 0.5 × (2, 4) = (1, 1) − (1, 2) = (0, −1).

   </details>

3. <!-- q: mcq id="76ab273e" -->
   The nearest prototype has a different class from the training point. What does LVQ do?

   - [ ] Moves the prototype closer to the point
   - [x] Moves the prototype away from the point
   - [ ] Deletes the prototype

   <details><summary>Answer</summary>

   It moves the prototype away. Same class: closer. Different class: away.

   </details>

4. <!-- q: mcq id="d6cc93c6" -->
   How is LVQ different from K-Means?

   - [ ] LVQ doesn't move its points during training
   - [x] LVQ uses the class labels to decide how its prototypes move
   - [ ] LVQ stores the whole training set

   <details><summary>Answer</summary>

   LVQ uses the labels. Both move points around during training, but K-Means has no labels, and LVQ is supervised.

   </details>

5. <!-- q: open id="58f2799e" -->
   Why does LVQ predict faster than KNN?

   <details><summary>Answer</summary>

   KNN compares the new point with every training point. LVQ compares it only with the few prototypes it kept.

   </details>

## Check your understanding: worked problems
<!-- bite: 857a3a93-fbdc-44bb-8ab1-9372b6fb622a -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="4746f260" answers="0.5;1" -->
   Fill in the gaps. w = (0, 0), x = (2, 4), α = 0.25, same class. w moves to (___, ___).

   <details><summary>Answer</summary>

   (0.5, 1). x − w = (2, 4), and 0.25 × (2, 4) = (0.5, 1).

   </details>

2. <!-- q: gap id="06bdae75" answers="3.2;3.2" -->
   Fill in the gaps. w = (3, 3), x = (1, 1), α = 0.1, different classes. w moves to (___, ___).

   <details><summary>Answer</summary>

   (3.2, 3.2). x − w = (−2, −2). Moving away: w − 0.1 × (−2, −2) = (3.2, 3.2), further from x.

   </details>

3. <!-- q: gap id="42abdb36" answers="3;2" -->
   Fill in the gaps. w = (4, 2), x = (2, 2), α = 0.5, same class. w moves to (___, ___).

   <details><summary>Answer</summary>

   (3, 2). x − w = (−2, 0), and w + 0.5 × (−2, 0) = (3, 2): halfway to x.

   </details>

4. <!-- q: points id="042e5296" xmin="-1" xmax="4" ymin="0" ymax="6" step="1" snap="0.5" answer="2,3 0,5" labels="same class,different class" tolerance="0.25" ghost="1,4 3,2" -->
   The prototype w = (1, 4) and the training point x = (3, 2) are shown faintly, and α = 0.5. Place where w moves to if they have the same class, then where it moves to if they have different classes.

   <details><summary>Answer</summary>

   x − w = (2, −2). Same class: w + 0.5 × (2, −2) = (2, 3), halfway towards x. Different class: w − 0.5 × (2, −2) = (0, 5), the same distance away from x.

   </details>

5. <!-- q: gap id="ddd3abc9" answers="1.5;2;5.5;3.5" -->
   Fill in the gaps. An LVQ model has two prototypes: $w_1 = (1, 1)$ class A and $w_2 = (5, 3)$ class B, with $\alpha = 0.5$. Two training points arrive in turn: $x_1 = (2, 3)$ class A, then $x_2 = (4, 2)$ class A. After both, $w_1$ = (___, ___) and $w_2$ = (___, ___).

   <details><summary>Answer</summary>

   - **Point 1, $x_1 = (2, 3)$, class A.** Squared distances: 5 to $w_1$, 9 to $w_2$, so $w_1$ wins. Same class, so it moves closer: $w_1 = (1, 1) + 0.5 \times (1, 2) = (1.5, 2)$.
   - **Point 2, $x_2 = (4, 2)$, class A.** Squared distances: 6.25 to $w_1 = (1.5, 2)$, 2 to $w_2$, so $w_2$ wins. It is class B, so it moves away: $x_2 - w_2 = (-1, -1)$, and $w_2 = (5, 3) - 0.5 \times (-1, -1) = (5.5, 3.5)$.

   So $w_1 = (1.5, 2)$ and $w_2 = (5.5, 3.5)$. Use the moved $w_1$ for the second point, not the old one.

   </details>

## Before moving on
<!-- bite: 559aa7d3-c09f-48d9-be02-372457e79e7c -->

LVQ keeps a few labelled prototypes. In training, the nearest prototype moves closer to a point of its own class and away from a point of another class, every step using the prototypes as they are now. To predict, a new point takes the class of its nearest prototype.

**Next:** [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]]. KNN and LVQ both decide by distance. Decision trees use a completely different idea: they ask questions.

## About this lesson
<!-- bite: 666c7aa7-766c-4b97-adc6-bc7e9bff7081 -->

**Level:** Intermediate. **Covers:** three worked training steps (a wrong-class winner, two steps in a row with a shrinking α, three features), predicting with trained prototypes, and LVQ compared with KNN. Part 2 of 2 on LVQ. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The examples' numbers are asserted by `scripts/diagrams/ml_more_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
