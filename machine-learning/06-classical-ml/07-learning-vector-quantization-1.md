---
id: ea867fb4-d8c4-4a7b-b41c-b91f45bd87a9
---

# Learning Vector Quantization 1: Prototypes and the Update Rule

KNN keeps every training point. But what if a few points could stand for each class instead? That's LVQ.

## Before you start
<!-- bite: c7dbf8ad-31c6-40a3-a327-75990331b32d -->

You should know KNN ([[machine-learning/06-classical-ml/05-k-nearest-neighbours-4|K-Nearest Neighbours 4]]) and Euclidean distance ([[machine-learning/06-classical-ml/06-distance-measures|Distance Measures]]).

After this lesson you will be able to:

- explain what a prototype is and how LVQ trains its prototypes;
- work one training step by hand: the distance to every prototype, the winner, and the move;
- move a prototype closer or away by hand with the update rule.

## What LVQ is
<!-- bite: ea96d165-f7e4-48c9-9517-3d0f5d487aa2 -->

Learning Vector Quantization, or LVQ, was introduced by Teuvo Kohonen. It is a supervised method for classification, and it sits between two things we already know. Like KNN, it classifies a new point by finding the closest stored point. But KNN stores the whole training set, which uses a lot of memory and makes predictions slow (see [[machine-learning/06-classical-ml/05-k-nearest-neighbours-4|instance-based learning]]). LVQ instead keeps only a small set of **prototypes** (also called codebook vectors). Each prototype is a point with a class label, and it stands for a whole group of training points. Like K-Means, the prototypes move around during training, but unlike K-Means, LVQ uses the class labels to decide how they move.

K-Means? We haven't met it yet; it comes in [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]]. For now, all you need is this: K-Means also keeps a few centre points and moves them during training, but it has no labels at all.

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

But what is α in these two formulas?

Here α (alpha) is the **learning rate**, a small number such as 0.1 that controls how big each move is.

## Seeing what α does
<!-- bite: d584d978-6f4b-476a-b891-7d1add5d5207 -->

![How the learning rate alpha sizes an LVQ move. The prototype w (2, 2) and a training point x (4, 3). Same class: w moves the fraction alpha of the way towards x: to (2.2, 2.1) with alpha 0.1, to (3, 2.5) with alpha 0.5, and all the way to x with alpha 1. Different class: it moves the same fraction away; with alpha 0.5, to (1, 1.5)](../images/sweep-lvq-alpha.svg)

The prototype $w = (2, 2)$ and a training point $x = (4, 3)$. Same class: $w$ moves the fraction $\alpha$ of the way to $x$, to $(2.2, 2.1)$ with $\alpha = 0.1$ and to $(3, 2.5)$ with $\alpha = 0.5$. Different class: the same fraction away, to $(1, 1.5)$ with $\alpha = 0.5$.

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

## Before moving on
<!-- bite: 02320c7a-3526-455e-a186-f6be4286399d -->

LVQ keeps a few labelled prototypes. In each training step, the prototype nearest the training point is the winner: it moves closer if it has the same class, and away if it doesn't, by α times the gap.

**Next:** [[machine-learning/06-classical-ml/08-learning-vector-quantization-2|Learning Vector Quantization 2]]. One step is the whole rule. Next: three more training steps with a twist each, then using the trained prototypes to predict.

## About this lesson
<!-- bite: 64011e6d-f3ef-4f22-88f8-dd4439f8e10e -->

**Level:** Intermediate. **Covers:** prototypes, the LVQ training rule, and one training step worked and practised stage by stage (distances, the winner, the move). Part 1 of 2 on LVQ. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes, except for the running example ($w_1$, $w_2$, $w_3$ and $x = (4, 3)$), which was added so each step can be worked and practised in turn. The quizzes after each step are a pilot (2026-12-01) of asking questions after every step, not only at the end. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
