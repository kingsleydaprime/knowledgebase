---
id: 5a278a05-7e22-4d80-a54a-3b4880d63a58
---

# Self-Organising Systems 2: The Self-Organising Map

A self-organising map learns, without labels, to place similar data on neighbouring nodes.

## Before you start
<!-- bite: 79173241-da19-4147-9c13-2a272bd0865b -->

You should have read [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]]: local interactions, feedback loops, emergence, and the four types. The SOM update uses the same move-a-point rule as [[machine-learning/06-classical-ml/06-learning-vector-quantization-1|LVQ]], so look at that lesson if the maths feels new.

After this lesson you will be able to:

- do one training step of a self-organising map by hand;
- say which nodes move when the winner sits at the end of the chain;
- explain why the learning rate shrinks during training.

## What this part covers
<!-- bite: 50b03018-9044-4335-985a-0472fd83a794 -->

Remember the flock from part 1? No boss, simple local rules, and order emerges. In this part we see that same recipe used on purpose, right inside machine learning: the self-organising map, worked step by step.

Next: the map in words.

## The self-organising map, in words
<!-- bite: 3b17d765-0387-4038-aa59-69b7cc071c1f -->

A self-organising map (SOM) was invented by **Teuvo Kohonen**, the same person behind LVQ. It is a set of **nodes** arranged on a grid or a chain, and each node holds a point in the data space (its **weight**).

Training repeats three steps for each data point x:

1. **Find the winner.** The node whose weight is closest to x wins. The winner is also called the **best matching unit**.
2. **Move the winner** part of the way towards x, using a learning rate α (alpha).
3. **Move the winner's neighbours on the grid** towards x too, but by less.

Step 3 is the self-organising part. Because neighbours on the grid get dragged along together, nodes next to each other on the grid end up holding similar data. Nobody tells the map where things go; it is local interactions on the grid again.

## Worked example 1: a SOM step, finding the winner
<!-- bite: 3852dcd7-2211-42ab-a4bb-690027f3068c -->

Take a chain of three nodes: node 1 at (1, 1), node 2 at (3, 3) and node 3 at (5, 5). Node 2 is the neighbour of both of the others. One data point arrives: x = (4, 2). Let α = 0.5, and let neighbours move half as much as the winner, so 0.25.

First, the squared distance from x to each node:

| Node | Weight | Squared distance to (4, 2) |
| --- | --- | --- |
| 1 | (1, 1) | (4 − 1)² + (2 − 1)² = 9 + 1 = 10 |
| 2 | (3, 3) | (4 − 3)² + (2 − 3)² = 1 + 1 = 2 |
| 3 | (5, 5) | (4 − 5)² + (2 − 5)² = 1 + 9 = 10 |

Node 2 is closest, so **node 2 wins**. We can skip the square root, because the smallest squared distance is also the smallest distance.

## Worked example 1, continued: moving the nodes
<!-- bite: 3e9bb46d-a063-4ae6-8802-5b786d593cc9 -->

Every node moves with the LVQ "move closer" rule, w ← w + rate × (x − w):

1. **Node 2, the winner, rate 0.5:** (3, 3) + 0.5 × (1, −1) = **(3.5, 2.5)**.
2. **Node 1, a neighbour, rate 0.25:** (1, 1) + 0.25 × (3, 1) = **(1.75, 1.25)**.
3. **Node 3, a neighbour, rate 0.25:** (5, 5) + 0.25 × (−1, −3) = **(4.75, 4.25)**.

The whole chain bent towards x, and the winner bent the most. Repeat this for thousands of data points, shrinking α and the neighbourhood as you go, and the chain spreads out to cover the data in order.

## Seeing example 1
<!-- bite: a3232995-4a6b-4dc8-831f-4ae7999c7a05 -->

The grey chain is before, the green chain is after. Look at how the winner's pull drags its neighbours along: that is what keeps neighbouring nodes similar.

![One self-organising map step: three nodes in a chain at (1, 1), (3, 3) and (5, 5) and an input at (4, 2); the winner (3, 3) moves half way to (3.5, 2.5), and its two neighbours move a quarter of the way, to (1.75, 1.25) and (4.75, 4.25).](../images/som-update.svg)

Compare this with LVQ. LVQ moves only the winner and uses class labels. A SOM uses no labels at all, which makes it unsupervised, like [[machine-learning/06-classical-ml/26-clustering-1|clustering]].

## Worked example 2: when an end node wins
<!-- bite: 7c5d6d3c-5ac4-45b5-9c51-da4de2bedf15 -->

The same chain as example 1: node 1 at (1, 1), node 2 at (3, 3) and node 3 at (5, 5), with α = 0.5 for the winner and 0.25 for its neighbours. This time the input is x = (0, 2).

| Node | Weight | Squared distance to (0, 2) |
| --- | --- | --- |
| 1 | (1, 1) | (0 − 1)² + (2 − 1)² = 1 + 1 = 2 |
| 2 | (3, 3) | (0 − 3)² + (2 − 3)² = 9 + 1 = 10 |
| 3 | (5, 5) | (0 − 5)² + (2 − 5)² = 25 + 9 = 34 |

**Node 1 wins.** On the chain, its only neighbour is node 2:

1. **Node 1, rate 0.5:** (1, 1) + 0.5 × (−1, 1) = **(0.5, 1.5)**.
2. **Node 2, rate 0.25:** (3, 3) + 0.25 × (−3, −1) = **(2.25, 2.75)**.
3. **Node 3** is two places away on the chain, so it doesn't move: **(5, 5)**.

Only the near end of the chain bends. Which nodes move depends on the grid, not on distances in the data.

## Seeing example 2
<!-- bite: 25592750-f5d0-4a93-b9b9-33ae5f14fc51 -->

The winner is at the end of the chain, so only one neighbour comes with it.

![Input (0, 2). Node 1 at (1, 1) wins and moves to (0.5, 1.5); node 2 moves from (3, 3) to (2.25, 2.75); node 3 stays at (5, 5).](../images/so-ex2-edge-winner.svg)

## Worked example 3: shrinking the learning rate
<!-- bite: 345c1682-caed-4f51-b863-386c343aacfb -->

In example 1, the winner moved from (3, 3) halfway to x = (4, 2). Suppose the same input comes back later, when α has shrunk to 0.25.

- **First visit, α = 0.5:** (3, 3) + 0.5 × (1, −1) = (3.5, 2.5). The distance to x falls from $\sqrt{2} \approx 1.414$ to $\sqrt{0.5} \approx 0.707$.
- **Second visit, α = 0.25:** (3.5, 2.5) + 0.25 × (0.5, −0.5) = (3.625, 2.375). The distance falls to $\sqrt{0.28125} \approx 0.530$.

The first step closed half the gap and the second only a quarter. Big early steps lay the map out roughly; small later steps fine-tune it without undoing that. That is why α shrinks during training.

## Seeing example 3
<!-- bite: 17f95e5d-363f-4f29-9c52-b2c9b2a9588d -->

Two visits from the same input: a big step, then a small one.

![The winner moves from (3, 3) to (3.5, 2.5) with α = 0.5, then to (3.625, 2.375) with α = 0.25; its distance to the input (4, 2) goes 1.414, 0.707, 0.53.](../images/so-ex3-shrinking-alpha.svg)

## Check your understanding
<!-- bite: 9bf66944-fe45-4c33-8fd4-8f2ef809d103 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5389ca36" -->
   A SOM has three nodes at (1, 5), (4, 4) and (6, 0). The data point x = (5, 1) arrives. Which node wins?

   - [ ] (1, 5)
   - [ ] (4, 4)
   - [x] (6, 0)

   <details><summary>Answer</summary>

   (6, 0). The squared distances are 16 + 16 = 32, 1 + 9 = 10 and 1 + 1 = 2, and 2 is the smallest.

   </details>

2. <!-- q: exact id="54b43d3b" answer="(3, 2)" accept="(3,2)|3, 2|3,2" -->
   A SOM winner sits at (2, 4). The data point is x = (4, 0) and the learning rate is α = 0.5. Where does the winner move to? Give it as (x, y).

   <details><summary>Answer</summary>

   (2, 4) + 0.5 × (2, −4) = (3, 2).

   </details>

3. <!-- q: mcq id="e343abb4" -->
   What makes a SOM different from LVQ?

   - [ ] A SOM moves the winner away from the data point
   - [x] A SOM uses no class labels and also moves the winner's neighbours
   - [ ] A SOM stores the whole training set

   <details><summary>Answer</summary>

   A SOM is unsupervised and drags the winner's grid neighbours along, which keeps neighbouring nodes similar. LVQ uses labels and moves only the winner.

   </details>

## Check your understanding: worked problems
<!-- bite: e473f35c-fc99-4b2a-9533-e3b365a03627 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="4e1c3b77" answer="(2, 3)" accept="(2,3)|2, 3|2,3" -->
   A SOM winner at (1, 1) moves towards the input (3, 5) with α = 0.5. Where does it end up?

   <details><summary>Answer</summary>

   (2, 3). (1, 1) + 0.5 × (2, 4) = (1, 1) + (1, 2) = (2, 3).

   </details>

2. <!-- q: mcq id="9b2f0d64" -->
   A chain of three nodes sits at (1, 1), (3, 3) and (5, 5). The input is (5, 4). Which node wins?

   - [ ] The node at (1, 1)
   - [ ] The node at (3, 3)
   - [x] The node at (5, 5)

   <details><summary>Answer</summary>

   The node at (5, 5). The squared distances are $16 + 9 = 25$, $4 + 1 = 5$ and $0 + 1 = 1$, and 1 is the smallest.

   </details>

## Before moving on
<!-- bite: ddddbb4e-3d57-489f-980c-b491af854f64 -->

You're done when you can do one SOM step by hand: find the winner, move it, and move its grid neighbours by less.

The short version: a SOM pulls the winning node and its grid neighbours towards each data point, so similar data lands close together on the map. Only grid neighbours move, and the learning rate shrinks so the map settles.

**Next:** [[machine-learning/11-other-architectures/06-self-organising-systems-3|Self-Organising Systems 3]]. The SOM is one self-organising method. Next come swarms, where many simple agents find answers together, and the places all of this is used.

## About this lesson
<!-- bite: a32648b5-349c-4c51-907d-39ec06d49717 -->

**Level:** Intermediate. Part 2 of 3 on self-organising systems. **Covers:** the self-organising map, with three worked examples (one training step by hand, an end node winning, and a shrinking learning rate). **Source:** SSG 518 (Introduction to Artificial Intelligence Systems), Module 2: Self-Organising System, class slides. The SOM steps by hand were added to make the slides' points concrete. The slides' reference for the SOM: Kohonen (1982, 2001). Example 1's picture comes from `scripts/diagrams/machine_learning.py` and examples 2 and 3 from `scripts/diagrams/ml_other_examples.py`; both assert their numbers. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
