---
id: ea867fb4-d8c4-4a7b-b41c-b91f45bd87a9
---

# Learning Vector Quantization (LVQ)

LVQ classifies a point by its nearest prototype, a few points that stand for each class.

## Before you start
<!-- bite: c7dbf8ad-31c6-40a3-a327-75990331b32d -->

You should know KNN ([[machine-learning/06-classical-ml/02-k-nearest-neighbours-2|K-Nearest Neighbours 2]]) and Euclidean distance ([[machine-learning/06-classical-ml/03-distance-measures|Distance Measures]]).

After this lesson you will be able to:

- explain what a prototype is and how LVQ trains its prototypes;
- work a training step by hand: the distance to every prototype, the winner, and the move, including a wrong-class winner, several steps in a row and three features;
- move a prototype closer or away by hand with the update rule;
- give a new point a class using trained prototypes;
- compare LVQ with KNN.

## What LVQ is
<!-- bite: ea96d165-f7e4-48c9-9517-3d0f5d487aa2 -->

Learning Vector Quantization, or LVQ, was introduced by Teuvo Kohonen. It is a supervised method for classification, and it sits between two things we already know. Like KNN, it classifies a new point by finding the closest stored point. But KNN stores the whole training set, which uses a lot of memory and makes predictions slow (see [[machine-learning/06-classical-ml/02-k-nearest-neighbours-2|instance-based learning]]). LVQ instead keeps only a small set of **prototypes** (also called codebook vectors). Each prototype is a point with a class label, and it stands for a whole group of training points. Like K-Means, the prototypes move around during training, but unlike K-Means, LVQ uses the class labels to decide how they move.

Next: how LVQ trains its prototypes, step by step.

## How LVQ works
<!-- bite: 135bf0d7-880b-43f1-8269-5efe3818c8a6 -->

1. Choose how many prototypes each class gets, and start them somewhere, for example at randomly chosen training points of that class.
2. Take one training point x and find the prototype w that is closest to it (using Euclidean distance).
3. If w has the **same class** as x, move w **closer** to x.
4. If w has a **different class** from x, move w **away** from x.
5. Make the learning rate smaller after every pass, and repeat for many passes through the data.
6. To predict a new point, find its nearest prototype and give the point that prototype's class.

## A running example
<!-- bite: 3af2a445-ccdb-4efa-a7bd-c696f8fe595b -->

We will follow one training point through every step, and stop after each step to practise it. There are three prototypes, and the learning rate is α = 0.1.

| Prototype | Position | Class |
| --- | --- | --- |
| $w_1$ | (2, 2) | A |
| $w_2$ | (7, 6) | B |
| $w_3$ | (1, 7) | B |

The training point is $x = (4, 3)$, and its class is A. Step 2 says: find the prototype closest to $x$. So first we need the distance from $x$ to every prototype.

## Finding the distances
<!-- bite: 9f990237-50d1-4b83-b156-fb0042a8ccc5 -->

The Euclidean distance between $x = (x_1, x_2)$ and a prototype $w = (w_1, w_2)$ is

$$
d = \sqrt{(x_1 - w_1)^2 + (x_2 - w_2)^2}
$$

So: subtract, square each part, add, then take the square root. Do it once for each prototype:

- To $w_1 = (2, 2)$: $x - w_1 = (2, 1)$, so $d = \sqrt{4 + 1} = \sqrt{5} \approx 2.24$.
- To $w_2 = (7, 6)$: $x - w_2 = (-3, -3)$, so $d = \sqrt{9 + 9} = \sqrt{18} \approx 4.24$.
- To $w_3 = (1, 7)$: $x - w_3 = (3, -4)$, so $d = \sqrt{9 + 16} = \sqrt{25} = 5$.

## Seeing the distances
<!-- bite: 11a48218-b9cd-48af-a25b-9bad86f73648 -->

Each line is one distance from the training point to a prototype. The shortest line, 2.24, goes to $w_1$.

![The training point x at (4, 3), class A, with lines to three prototypes: 2.24 to w1 at (2, 2), class A; 4.24 to w2 at (7, 6), class B; 5 to w3 at (1, 7), class B. The line to w1 is the shortest.](../images/lvq-distances.svg)

## Check your understanding: distances
<!-- bite: 47c77011-ecca-4a17-b111-5a3d6146c3b7 -->

Try each one before you open the answer.

1. <!-- q: exact id="31de177c" answer="5" -->
   A prototype is at $w = (1, 2)$ and a training point is at $x = (4, 6)$. What is the Euclidean distance between them?

   <details><summary>Answer</summary>

   5. $x - w = (3, 4)$, and $\sqrt{9 + 16} = \sqrt{25} = 5$.

   </details>

2. <!-- q: exact id="b9fd29ff" answer="3.60555" sigfigs="3" -->
   A prototype is at $w = (3, 1)$ and a training point is at $x = (5, 4)$. What is the Euclidean distance between them?

   <details><summary>Answer</summary>

   About 3.61. $x - w = (2, 3)$, and $\sqrt{4 + 9} = \sqrt{13} \approx 3.61$.

   </details>

3. <!-- q: gap id="d84976bf" answers="4.47214;3;3.60555" sigfigs="3" -->
   Fill in the gaps. A training point is at $x = (2, 5)$. The prototypes are $w_1 = (0, 1)$, $w_2 = (5, 5)$ and $w_3 = (4, 8)$. The distance to $w_1$ is ___, to $w_2$ is ___, and to $w_3$ is ___.

   <details><summary>Answer</summary>

   - To $w_1$: $(2, 4)$, $\sqrt{4 + 16} = \sqrt{20} \approx 4.47$.
   - To $w_2$: $(-3, 0)$, $\sqrt{9 + 0} = 3$.
   - To $w_3$: $(-2, -3)$, $\sqrt{4 + 9} = \sqrt{13} \approx 3.61$.

   </details>

## The winner and its class
<!-- bite: 1f4e5f31-7a9c-4788-80d9-bec48419cff6 -->

Back to the running example. The distances were 2.24 to $w_1$, 4.24 to $w_2$ and 5 to $w_3$. The smallest is 2.24, so **$w_1$ is the winner**. Only the winner moves; $w_2$ and $w_3$ stay where they are.

Next, compare the classes. $w_1$ is class A and $x$ is class A. They match, so $w_1$ will move **closer** to $x$ (step 3). If they didn't match, it would move **away** (step 4).

**A shortcut for finding the winner.** The squared distances were 5, 18 and 25: the same order as 2.24, 4.24 and 5. A square root never changes which number is smallest, so you can compare the squares and skip the roots. When a question asks for the distances themselves, still take the roots.

## Check your understanding: the winner
<!-- bite: 154bfd69-e1ba-40b0-8400-8f4a232cc369 -->

Try each one before you open the answer.

1. <!-- q: mcq id="858eb1cf" -->
   A training point is at $x = (5, 2)$. The prototypes are $w_1 = (1, 1)$, $w_2 = (6, 4)$ and $w_3 = (4, 1)$. Which prototype is the winner?

   - [ ] $w_1$
   - [ ] $w_2$
   - [x] $w_3$

   <details><summary>Answer</summary>

   $w_3$. The squared distances are $16 + 1 = 17$ to $w_1$, $1 + 4 = 5$ to $w_2$, and $1 + 1 = 2$ to $w_3$. The smallest is 2.

   </details>

2. <!-- q: mcq id="46ad5bd8" -->
   A training point $x = (3, 3)$ has class A. The prototypes are $w_1 = (0, 0)$ class A, $w_2 = (4, 4)$ class B and $w_3 = (3, 6)$ class A. What happens in this training step?

   - [ ] $w_3$ moves closer to $x$
   - [x] $w_2$ moves away from $x$
   - [ ] $w_2$ moves closer to $x$
   - [ ] $w_1$ moves closer to $x$

   <details><summary>Answer</summary>

   $w_2$ moves away. The squared distances are 18 to $w_1$, 2 to $w_2$ and 9 to $w_3$, so $w_2$ wins. It is class B and $x$ is class A, so it moves away. $w_3$ is the nearest prototype of class A, but only the winner moves.

   </details>

3. <!-- q: open id="6598ef50" -->
   Why can you compare squared distances instead of distances when you look for the winner?

   <details><summary>Answer</summary>

   A square root keeps the order of positive numbers: if one squared distance is smaller, its distance is smaller too. So the smallest square belongs to the same prototype as the smallest distance.

   </details>

## The LVQ update rule
<!-- bite: 25c9d324-a21b-44af-8457-15e4b4ee38c0 -->

Step 3 and step 4 move a prototype. In maths, the two moves are:

$$
w \leftarrow w + \alpha \, (x - w) \qquad \text{(same class: move closer)}
$$

$$
w \leftarrow w - \alpha \, (x - w) \qquad \text{(different class: move away)}
$$

Here α (alpha) is the **learning rate**, a small number such as 0.1 that controls how big each move is.

## Worked example 1: the winner moves closer
<!-- bite: 0ac82ca5-2f2b-4b6d-aa3b-3fba4d7c2631 -->

Back to the running example. The winner is w = $w_1$ = (2, 2), the training point is x = (4, 3), and α = 0.1. First, x − w = (2, 1).

They have the same class (both A), so w moves closer:

$$
w_{new} = (2, 2) + 0.1 \times (2, 1) = (2.2,\ 2.1)
$$

If x had been class B instead, w would move away:

$$
w_{new} = (2, 2) - 0.1 \times (2, 1) = (1.8,\ 1.9)
$$

## Seeing the two moves
<!-- bite: 497c0f32-556d-4d90-8095-1ade3f664f36 -->

The worked example, zoomed in on w. Same class: w steps a tenth of the way towards x. Different class: the same step, the other way.

![Prototype w at (2, 2) with the direction towards x at (4, 3); for the same class w moves to (2.2, 2.1), towards x; for a different class it moves to (1.8, 1.9), away from x.](../images/lvq-update.svg)

## Check your understanding: the update
<!-- bite: 40a26883-9575-40e9-9272-0b8dd4839726 -->

Try each one before you open the answer.

1. <!-- q: gap id="39d4a654" answers="4;1.5" -->
   Fill in the gaps. The winner is $w = (5, 1)$, the training point is $x = (1, 3)$, $\alpha = 0.25$, and they have the same class. $w$ moves to (___, ___).

   <details><summary>Answer</summary>

   (4, 1.5). $x - w = (-4, 2)$, and $w + 0.25 \times (-4, 2) = (5, 1) + (-1, 0.5) = (4, 1.5)$.

   </details>

2. <!-- q: gap id="fada5eed" answers="1;8" -->
   Fill in the gaps. The winner is $w = (2, 6)$, the training point is $x = (4, 2)$, $\alpha = 0.5$, and their classes are different. $w$ moves to (___, ___).

   <details><summary>Answer</summary>

   (1, 8). $x - w = (2, -4)$, and $w - 0.5 \times (2, -4) = (2, 6) - (1, -2) = (1, 8)$.

   </details>

3. <!-- q: points id="c4e1a9b2" xmin="-1" xmax="4" ymin="0" ymax="5" step="1" snap="0.5" answer="0.5,3.5" tolerance="0.25" ghost="1,3 3,1" -->
   The winner $w = (1, 3)$ and the training point $x = (3, 1)$ are shown faintly. $\alpha = 0.25$, and their classes are different. Place where $w$ moves to.

   <details><summary>Answer</summary>

   (0.5, 3.5). $x - w = (2, -2)$, and $w - 0.25 \times (2, -2) = (1, 3) - (0.5, -0.5) = (0.5, 3.5)$: a quarter of the gap, away from $x$.

   </details>

## Worked example 2: the winner has the wrong class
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

## Seeing example 2
<!-- bite: ace1612c-6c89-4d81-a8d8-9db058ca3c80 -->

The winner $w_2$ is class B, so its arrow points away from $x$.

![LVQ example 2: x at (4, 4) class A. Squared distances 18 to w1 (1, 1) A, 2 to w2 (5, 5) B and 13 to w3 (6, 1) A. The winner w2 has the wrong class, so an arrow shows it moving away from x, to (5.2, 5.2).](../images/lvq-ex2-wrong-class.svg)

## Worked example 3: two steps in a row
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

## Seeing example 3
<!-- bite: 5ec98ad2-ff39-464f-af98-9f32a8abaab8 -->

Step 1 moves $w_1$ halfway to its point. Step 2 moves $w_2$ only a quarter of the way, because α is smaller.

![LVQ example 3: step 1, alpha 0.5, moves w1 from (2, 2) halfway towards x = (4, 2), to (3, 2). Step 2, alpha 0.25, moves w2 from (6, 6) a quarter of the way towards x = (4, 5), to (5.5, 5.75).](../images/lvq-ex3-two-steps.svg)

## Worked example 4: three features
<!-- bite: 9358fe6e-4f5c-40f0-8731-aa3087d836bd -->

Nothing changes with more features: every sum just gets one more term. The prototypes are $w_1 = (1, 2, 3)$ class A and $w_2 = (4, 0, 2)$ class B. The training point is $x = (3, 1, 2)$, class A, and $\alpha = 0.1$.

**Winner:** to $w_1$, $4 + 1 + 1 = 6$. To $w_2$, $1 + 1 + 0 = 2$. $w_2$ wins, and it is class B, so it moves **away**.

**Move:** $x - w_2 = (-1, 1, 0)$, and

$$
w_2 \leftarrow (4, 0, 2) - 0.1 \times (-1, 1, 0) = (4.1,\ -0.1,\ 2)
$$

A coordinate can go negative. The third feature doesn't move at all, because $x$ and $w_2$ already agree on it.

## Seeing example 4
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
- **Weaknesses:** we must choose the number of prototypes and the learning rate, the result depends on where the prototypes start, and it needs numeric features that are scaled (see [[machine-learning/06-classical-ml/03-distance-measures|distance measures]] and [[machine-learning/03-working-with-data/02-feature-engineering-and-scaling|feature scaling]]).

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

LVQ keeps a few labelled prototypes. In training, the nearest prototype moves closer to a point of its own class and away from a point of another class. To predict, a new point takes the class of its nearest prototype.

**Next:** [[machine-learning/06-classical-ml/05-decision-trees-1|Decision Trees 1]]. KNN and LVQ both decide by distance. Decision trees use a completely different idea: they ask questions.

## About this lesson
<!-- bite: 64011e6d-f3ef-4f22-88f8-dd4439f8e10e -->

**Level:** Intermediate. **Covers:** prototypes, the LVQ training rule, four worked training steps (same class, wrong class, two steps in a row with a shrinking α, three features), and LVQ compared with KNN. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes, except for the running example ($w_1$, $w_2$, $w_3$ and $x = (4, 3)$), which was added so each step can be worked and practised in turn, and worked examples 2–4, whose numbers are asserted by `scripts/diagrams/ml_more_examples.py`. The quizzes after each step are a pilot (2026-12-01) of asking questions after every step, not only at the end.
