---
id: 8f30cf1c-7fca-49b9-89be-4d889f52f180
---

# Project Scoring Models

**A project scoring model ranks candidate projects by combining the factors that matter, such as profit, risk and cost, into one score.**

## Before you start
<!-- bite: d6db16be-87f5-4cb9-8ceb-e39ad65318d4 -->

You should have read [[planning-and-scheduling/02-the-project-environment|02 — The Project Environment and Key Terms]] (portfolio).

After this lesson you will be able to:

1. compute a project's score with the formula from the 2024/25 paper;
2. rank a set of projects and choose the best ones;
3. comment, as a project manager would, on close calls and odd data.

## What a scoring model is
<!-- bite: 00711a7f-9378-4a52-922e-dc4041c89f30 -->

One contract pays more, another is surer and cheaper — how do you put them on one scale and choose?

Everything so far assumed the project had already been chosen. But before anyone draws a network, an organisation with limited money must decide *which* projects to do at all. Should the fence company take the estate contract or the school contract? Both look good in different ways: one pays more, the other is more certain.

A scoring model puts those different strengths on one scale. You pick the factors that matter, combine them in a formula, and rank the projects by the result. It is a tool of portfolio management: choosing the set of projects that best serves the organisation.

## Think of it like this
<!-- bite: 4d4cbff3-d48a-437e-898a-8f1451d33214 -->

Think of comparing bags of rice by value for money. One bag is expensive but huge, another is cheap but small, and a third is mid-priced with a reputation for cooking well every time. Shoppers mentally divide "how much dinner you get" by "what you pay", and quietly favour the reliable bag when two look close.

A scoring model is that mental division written down: strengths combined into one number per project, so a portfolio holder can rank unlike projects — an estate, a hospital, a school — against each other and pick a set.

**Where the analogy stops working.** Rice shoppers share one goal; organisations juggle strategy, risk and reputation, none of which fits in a single division. The score ranks candidates, but the comment around close calls — as this lesson's exam question demands — is where the manager earns the marks.

## Terms used in scoring models
<!-- bite: d6aca6da-6c79-4c5f-a406-5ebbdcf2f9f1 -->

1. **Score**: This is the single number a model assigns to a project, here $(P(\text{success}) + 2 \times \text{Payoff})/\text{Cost}$. Higher is better.
2. **Payoff**: This is what the project returns if it succeeds, here in millions of naira. The formula counts it double.
3. **Probability of success ($P$)**: This is the chance the project succeeds, between $0$ and $1$. In this formula it can add at most $1$ to the numerator.
4. **Portfolio**: This is the set of projects and operations an organisation chooses to run together, chosen with models like this one ([[planning-and-scheduling/02-the-project-environment|lesson 02]]).

## The formula from the paper
<!-- bite: f9cbec42-c75f-4237-8acb-f4483f321f6c -->

The 2024/25 paper (Question 1d) gives this model:

**A project's score is its probability of success plus twice its payoff, all divided by its cost.**

$$\text{Score} = \frac{P(\text{success}) + 2 \times \text{Payoff}}{\text{Cost}}$$

A higher score is better. Payoff counts double, and dividing by cost rewards projects that give more for less money.

## Seeing the four contracts ranked
<!-- bite: c0966aa6-6439-4afa-b240-65ea307431e8 -->

![Project scores ranked: School 4.30, Estate 4.16, Hospital 4.10 and Factory 3.81, with Estate and Hospital nearly tied](images/ps-scoring.svg)

The bars are worked example 1's answer drawn: School clear first, Estate and Hospital almost touching in the middle, Factory last despite its biggest payoff, because its cost drags the score down. Work the four scores below, then compare.

## Worked example 1: four fence-company contracts
<!-- bite: 5b83d58a-6ec9-4196-b10c-a9a455a756dc -->

**Formula.** $\text{Score} = (P(\text{success}) + 2 \times \text{Payoff})/\text{Cost}$, payoff and cost in millions of naira.

**Knowns:** Estate ($P 0.8$, payoff $10$, cost $5$), Hospital ($0.6$, $12$, $6$), School ($0.9$, $6$, $3$) and Factory ($0.5$, $15$, $8$) — in the next section.

**Want:** all four scores, the ranking, and the pick if two can be taken $=$ ?

## A worked example
<!-- bite: df160b63-ca1e-4364-a457-d10cb646245a -->

Four contracts the fence company is weighing, with payoff and cost in millions of naira:

1. **Estate**: P = 0.8, payoff 10, cost 5. Score = (0.8 + 20) / 5 = **4.16**.
2. **Hospital**: P = 0.6, payoff 12, cost 6. Score = (0.6 + 24) / 6 = **4.10**.
3. **School**: P = 0.9, payoff 6, cost 3. Score = (0.9 + 12) / 3 = **4.30**.
4. **Factory**: P = 0.5, payoff 15, cost 8. Score = (0.5 + 30) / 8 = **3.81**.

Ranked: School 4.30, Estate 4.16, Hospital 4.10, Factory 3.81. If the company can take two, it picks **School and Estate**.

## Thinking like a project manager
<!-- bite: 1d3d949e-e5d1-47d6-b31e-120cc6a6ef5b -->

The paper asks you to comment "as the project manager", and the numbers alone don't earn those marks. Three things to say:

1. **Close calls.** Estate (4.16) and Hospital (4.10) are nearly tied. A gap that small is inside the error of the estimates, so the choice could be settled by something outside the score, such as risk, strategic fit or the client relationship.
2. **What the formula really rewards.** P(success) is at most 1, while payoff is doubled, so the score is driven almost entirely by payoff divided by cost. The chance of success barely moves it. A manager might want a model that multiplies payoff by the probability instead.
3. **Odd data.** In the 2024/25 paper several P(success) values are above 1, which a real probability can't be. Score them as given, but say so, and treat them as scores on a larger scale.

## Worked example 2: a close decision, commented on
<!-- bite: 5d096cc6-4b56-44fd-aea1-c3c83aaacfa8 -->

**Formula.** The same score formula, then the manager's three comments from the section above.

**Knowns:** three fresh candidates, payoff and cost in millions: X ($P = 0.75$, payoff $8$, cost $4$), Y ($P = 0.9$, payoff $7$, cost $3.5$) and Z ($P = 0.6$, payoff $11$, cost $6$).

**Want:** all three scores, the ranking, and the manager's comment $=$ ?

## Worked example 2 continued: the close ranking
<!-- bite: bd2f64ca-949f-42e2-831d-3381c751b390 -->

| Project | Working | Score |
|---|---|---|
| X | $(0.75 + 16)/4$ | $4.19$ |
| Y | $(0.9 + 14)/3.5$ | $\mathbf{4.26}$ |
| Z | $(0.6 + 22)/6$ | $3.77$ |

Ranking: **Y, then X, then Z**. The manager's comment: Y leads X by only $0.07$, well inside the error of the estimates, so cost certainty and strategic fit should settle Y against X; Z's large payoff does not survive its cost, and its low success chance matters more than the formula admits (worked example 3). If two projects can be taken, Y and X go forward — as a pair to be decided between, not as a settled order.

## Worked example 3: when weighting success properly flips the ranking
<!-- bite: 88fcede4-73f5-4146-8449-77dd14d28fc2 -->

**Formula.** The paper's score for comparison, against the manager's alternative $\text{Expected value per cost} = P \times \text{Payoff}/\text{Cost}$, which multiplies payoff by its chance instead of adding the chance.

**Knowns:** project A ($P = 0.5$, payoff $20$, cost $5$) and project B ($P = 0.95$, payoff $12$, cost $4$), millions throughout.

**Want:** both rankings, side by side $=$ ?

| Project | Paper score $(P + 2 \times \text{Payoff})/\text{Cost}$ | Expected value per cost $P \times \text{Payoff}/\text{Cost}$ |
|---|---|---|
| A | $(0.5 + 40)/5 = \mathbf{8.10}$ | $0.5 \times 20/5 = 2.00$ |
| B | $(0.95 + 24)/4 = 6.24$ | $0.95 \times 12/4 = \mathbf{2.85}$ |

The paper's formula ranks A first, because $P$ adds at most $1$ while the doubled payoff dominates. Weighting success into the payoff itself flips the order: B's near-certainty is worth more than A's long-shot $20$. Neither ranking is arithmetic error — they encode different attitudes to risk, which is exactly the comment the question is fishing for.

## The 2024/25 answer
<!-- bite: 033c7fc7-2394-4bad-978f-7c21b76e9549 -->

For the record, the paper's twelve projects score: project 4 at 4.96, 6 at 4.22, 3 at 4.13, 5 at 4.10, 8 and 1 at 3.43, 10 at 3.35, 9 at 2.78, 2 at 2.57, 7 at 2.55, 11 at 2.45 and 12 at 2.40. The three best are **projects 4, 6 and 3**, with 5 a very close fourth (4.10 against 4.13), the same kind of near-tie as Estate and Hospital above.

Choosing the project comes first in real life, and planning it follows. The next lesson goes back to planning with three more ways to draw a schedule.

## Common pitfalls
<!-- bite: 8d879900-13be-4022-ba1f-3e4c104003f6 -->

1. **Forgetting to double the payoff.**
2. **Dividing only the payoff by cost.** The whole top line is divided.
3. **Ranking without comment** when the question says "as the project manager".
4. **Treating a $0.07$ gap as a verdict.** Close scores are inside estimating error; say what outside the score would decide them (worked example 2).
5. **Letting the biggest payoff win by default.** Factory in worked example 1 has the largest payoff and ranks last once cost divides it — check the denominator before admiring the numerator.
6. **Silently accepting $P > 1$.** Score as given, but state that a probability above $1$ must be a scale or a mistake.

## Limits: one number, several blind spots
<!-- bite: 4c43bc89-00ea-4ed8-b4fc-f1f99bdbf77c -->

- **Success is nearly invisible in this formula.** $P$ contributes at most $1$ against a doubled payoff, so two projects with the same payoff and cost but opposite chances score almost alike — worked example 3 shows the ranking that proper weighting would give.
- **Units are the model's, not nature's.** Payoff and cost in millions make the score a per-million figure; mixing units (payoff in thousands against cost in millions) corrupts every ranking downstream.
- **Scores choose a set, not a certainty.** Close scores, odd $P$ values above $1$, and unmodelled strategy all sit outside the arithmetic. The comment *as a project manager* is part of the answer, not decoration after it.

## Check your understanding
<!-- bite: 68273c7d-0373-400d-a6dc-627f24810294 -->

Try each one before you open the answer.

1. <!-- q: exact id="1a6f3c9e" answer="4.675" sigfigs="3" -->
   A project has P(success) = 0.7, payoff N9 million and cost N4 million. What is its score with Score = (P + 2 × Payoff) / Cost?

   <details><summary>Answer</summary>

   4.675: (0.7 + 18) / 4.

   </details>

2. <!-- q: mcq id="d8e20b47" -->
   Scores: Q 3.9, R 4.4, S 4.2, T 4.19. A firm can take two projects. Which two, and what should the manager add?

   - [ ] Q and R; nothing more
   - [x] R and S; note that S and T are almost tied, so another factor could decide
   - [ ] R and T; S is too risky
   - [ ] S and T; they are closest

   <details><summary>Answer</summary>

   R (4.4) and S (4.2) score highest, but S and T differ by only 0.01, well inside estimating error, so risk or strategy could decide between them.

   </details>

3. <!-- q: open id="6c4b9f12" -->
   In the model Score = (P(success) + 2 × Payoff) / Cost, why does the probability of success hardly affect the ranking?

   <details><summary>Answer</summary>

   P(success) can add at most 1 to the top line, while the payoff is doubled and usually much larger, so the score is driven almost entirely by payoff divided by cost. Two projects with the same payoff and cost but very different chances of success score almost the same.

   </details>

4. <!-- q: open id="e3a07d85" -->
   A table lists a project's P(success) as 1.4. What should you do and say?

   <details><summary>Answer</summary>

   A probability can't exceed 1, so the figure must be a score on some larger scale or a mistake. Use it as given so the answer matches the question, but state the problem in the answer.

   </details>

## Check your understanding: worked problems
<!-- bite: bfd2e519-8780-4fbd-8b82-8cf8af425b91 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="35b61464" answer="4.56" sigfigs="3" -->
   A project has P(success) = 0.8, payoff N11 million and cost N5 million. What is its score with Score = (P + 2 × Payoff) / Cost?

   <details><summary>Answer</summary>

   **4.56**: $(0.8 + 22)/5 = 22.8/5 = 4.56$.

   </details>

2. <!-- q: mcq id="7207844c" -->
   Scores: M 4.26, N 4.19, O 3.77. Two projects can be taken. Which pair, and what should the manager add?
   - [ ] M and N; nothing more, the ranking is settled
   - [x] M and N; note M leads N by only 0.07, so risk or strategy could decide between them
   - [ ] M and O; the biggest payoff always wins
   - [ ] N and O; their costs are lowest

   <details><summary>Answer</summary>

   M and N score highest, but the $0.07$ gap is inside estimating error — a manager says so, and lets risk or strategic fit arbitrate. O's larger payoff does not survive its cost in the score (worked example 2).

   </details>

## Before moving on
<!-- bite: 3eaef8d7-3668-4ca1-b3f4-48eec577261e -->

You can score and rank projects and comment on the result as a manager. **Next:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|35 — Bar Charts, Line of Balance and Time-Location Charts]].

## Related
<!-- bite: 7f0ffdef-a348-46f9-a29d-b7b699557521 -->

- Previous: [[planning-and-scheduling/33-brooks-algorithm-2|33 — Brooks' Algorithm 2]] — scheduling the projects this lesson chooses between.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[engineering-economics/index|Engineering Economics]]: comparing projects with present worth and benefit-cost ratios.

## About this lesson
<!-- bite: 2d9f202b-0544-449d-a51d-7ea5c68f8acf -->

**Level:** Beginner to intermediate. **Covers:** the 2024/25 scoring formula, ranking, and how to comment as a project manager, plus a close-call ranking and a case where weighting success properly flips the order.

**Where it sits:** in part 8 (other planning tools).

**Source:** the author's own SSG 513 study notes, section 8. The four-contract example is added for this lesson; its scores are checked in `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, a terms list, a ranked-scores picture beside the formula, the four contracts labelled as worked example 1, two further asserted examples, pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged, and the Next hand-off to [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|lesson 35]] was verified.
