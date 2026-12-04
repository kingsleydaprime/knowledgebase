---
id: f32dd9c5-f044-4229-a5ef-b26ee31c0717
---

# Rational Decision Making 3: Limits, Scales and Weights

The model is only as good as its criteria, its scale and its weights.

## Before you start
<!-- bite: bce4f24f-8c7e-4bc0-9e97-3086385943bb -->

Read [[machine-learning/11-other-architectures/08-rational-decision-making-2|Rational Decision Making 2]] first: you need the six steps and the weighted totals.

After this lesson you will be able to:

- say what the model can and can't tell you;
- score options with points, where higher is better, and pick the right winner;
- show how a change of weights can change the winner;
- link the model to rational agents in AI.

## What this part covers
<!-- bite: b02ee588-2540-43e5-ac85-003b6633593f -->

Rational Decision Making 2 followed one family through the six steps to a winner. This part tests that answer: what the numbers miss, what happens when the scale runs the other way, and how much the weights decide.

Next: what the numbers can't see.

## What the numbers can't see
<!-- bite: cfdb767f-d449-4be2-a7b9-32f6aa9a6e13 -->

Look at R, reducing family size. It scores 2.7, which is *not* the worst of the four: better storage (2.8) is worse. On these numbers, sending someone away beats buying shelves!

That isn't the model being wrong. It's the model doing exactly what it was told. Nobody added a criterion like "acceptable to the family", so the model can't see why R is unthinkable. **The model is only as good as its criteria and weights.** If a result looks crazy, check step 2 and step 3 before you trust step 6.

Also, watch the direction of the scale. Here rank 1 is best, so the lowest total wins. If you score with points where higher is better, as in [[engineering-design-and-prototyping/11-concept-selection-1|concept selection]], the highest total wins. Mixing the two up picks the worst option.

## Worked example 1: when higher is better
<!-- bite: ef23e6d7-4510-46f7-a164-af836e32c60e -->

A shop owner is choosing a generator. This time each option gets **points out of 10, where higher is better** (for price, 10 means cheapest). The weights are fuel use 0.5, price 0.3 and noise 0.2.

| Generator | Fuel (0.5) | Price (0.3) | Noise (0.2) | Total |
| --- | --- | --- | --- | --- |
| A | 8 × 0.5 = 4 | 4 × 0.3 = 1.2 | 6 × 0.2 = 1.2 | 6.4 |
| B | 5 × 0.5 = 2.5 | 9 × 0.3 = 2.7 | 7 × 0.2 = 1.4 | **6.6** |
| C | 9 × 0.5 = 4.5 | 3 × 0.3 = 0.9 | 3 × 0.2 = 0.6 | 6.0 |

With points, **the highest total wins**: generator B, at 6.6. C has the best fuel use, but it is expensive and loud. Pick the lowest by mistake, as with ranks, and you would choose C, the worst of the three.

## Seeing example 1
<!-- bite: 4ba62e89-f22e-4e78-827f-743c4a22f88e -->

Now the longest bar wins.

![Generators scored in points, higher is better: A 6.4, B 6.6, C 6.0. The highest, B, wins.](../images/rd-ex6-generators.svg)

## Worked example 2: new weights, new winner
<!-- bite: eb13b6e5-2972-46d1-b4b8-3fbd5a657ea9 -->

Go back to the family's ranks from step 5 in Rational Decision Making 2, but suppose they now care about speed as much as the long term: LS 0.4, T 0.4, C 0.2.

| Alternative | LS (0.4) | T (0.4) | C (0.2) | Total |
| --- | --- | --- | --- | --- |
| BH | 1 × 0.4 = 0.4 | 4 × 0.4 = 1.6 | 4 × 0.2 = 0.8 | 2.8 |
| S | 4 × 0.4 = 1.6 | 1 × 0.4 = 0.4 | 1 × 0.2 = 0.2 | **2.2** |
| IS | 2 × 0.4 = 0.8 | 3 × 0.4 = 1.2 | 2 × 0.2 = 0.4 | 2.4 |
| R | 3 × 0.4 = 1.2 | 2 × 0.4 = 0.8 | 3 × 0.2 = 0.6 | 2.6 |

Better storage (2.2) now wins, and the bigger home drops to last (2.8). Nothing about the options changed, only the weights. When the result matters, try a few sensible sets of weights. If the winner keeps changing, the weights are the real decision, so spend your time agreeing on them.

## Seeing example 2
<!-- bite: 3f5d624b-0389-4e79-9532-fdf2bac6a6af -->

Same ranks, new weights: the order turns upside down.

![With weights LS 0.4, T 0.4 and C 0.2 the totals are BH 2.8, S 2.2, IS 2.4, R 2.6. The lowest, S, now wins.](../images/rd-ex7-weights-flip.svg)

## How this connects to AI
<!-- bite: a7329f96-a6a9-451a-9fa8-5646f56fb190 -->

An AI agent faces the same job every time it acts: several options, several things it cares about, pick one. A **rational agent** in AI is one that always chooses the action expected to give the best outcome, the way our family picked the lowest total.

The difference is where the numbers come from. Here, the family wrote down the weights and ranks themselves. In [[machine-learning/11-other-architectures/03-reinforcement-learning|reinforcement learning]], the agent learns those values from reward, by trial and error.

## Check your understanding
<!-- bite: 397fe0ba-fea4-4c5a-ae68-c982fb55e68b -->

Try each one before you open the answer.

1. <!-- q: open id="a4c73dcd" -->
   The model gives a result that everyone agrees is unacceptable. What should you check, and why?

   <details><summary>Answer</summary>

   Check the criteria (step 2) and the weights (step 3). The model only sees what it is told to care about, so an unacceptable winner usually means a criterion is missing or a weight is wrong. Also check the direction of the scale, lowest wins or highest wins.

   </details>

2. <!-- q: mcq id="9d31859a" -->
   Options are scored in points out of 10, where higher is better, and then weighted and added. Which option wins?

   - [x] The one with the highest total
   - [ ] The one with the lowest total

   <details><summary>Answer</summary>

   The highest total. With ranks, where 1 is best, the lowest total wins. Check which scale you're using before you pick.

   </details>

3. <!-- q: open id="b2bbca17" -->
   Why is it worth trying a few different sets of sensible weights before you trust the winner?

   <details><summary>Answer</summary>

   Because the weights can decide the answer on their own. If the winner changes when the weights change a little, the real decision is which weights are right, so that is what the people involved need to agree on.

   </details>

## Check your understanding: worked problems
<!-- bite: 43f4b26a-44c2-42fb-b860-42105110e599 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="0f6b8a2d" answer="7" accept="7.0" -->
   Points are out of 10, and higher is better. An option scores 7, 5 and 10 on three criteria weighted 0.5, 0.3 and 0.2. What is its weighted total?

   <details><summary>Answer</summary>

   7. $7 \times 0.5 + 5 \times 0.3 + 10 \times 0.2 = 3.5 + 1.5 + 2 = 7$.

   </details>

2. <!-- q: gap id="e5a90c71" answers="X;Y" -->
   Fill in the gaps. Ranks go from 1 (best) to 3 (worst). Option X ranks 1 on criterion P and 3 on criterion Q; option Y ranks 3 on P and 1 on Q. With weights P 0.7 and Q 0.3, the winner is ___. With weights P 0.3 and Q 0.7, the winner is ___.

   <details><summary>Answer</summary>

   X, then Y. With P 0.7: X $= 0.7 + 0.9 = 1.6$ and Y $= 2.1 + 0.3 = 2.4$, so X has the lower total. With P 0.3: X $= 0.3 + 2.1 = 2.4$ and Y $= 0.9 + 0.7 = 1.6$, so Y wins.

   </details>

## Before moving on
<!-- bite: f8b6a84c-77ff-4372-9ed8-cd27a0c3e31e -->

You're done when you can say what the model can't see, pick the winner the right way for ranks or points, and test whether the weights decide the answer.

The short version: the model is only as good as its criteria and weights. With ranks the lowest total wins; with points the highest. If changing the weights changes the winner, agreeing on the weights is the real decision.

**Next:** this is the last lesson in [[machine-learning/11-other-architectures/index|Other Architectures]]. Carry on to [[machine-learning/12-building-and-fine-tuning/index|Building and Fine-Tuning]].

## About this lesson
<!-- bite: 837c424d-5970-498b-81a7-5b63ce2a74c1 -->

**Level:** Beginner. Part 3 of 3 on rational decision making. **Covers:** the limits of the model, scoring with points where higher is better, how the weights decide the winner, and the link to rational agents in AI, with two worked examples (generators scored in points, and new weights changing the family's winner). **Source:** SSG 518 (Introduction to Artificial Intelligence), Module 4: Rational Decision Making (RDM), class slides. The worked examples, pictures and checks were added; their numbers are asserted by `scripts/diagrams/ml_other_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
