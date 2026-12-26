---
id: 35273631-dccf-435d-92f1-6dce48d4c86c
---

# Computerised Layout Approaches

**A computer doesn't know what a factory is, but it can try ten thousand plans before your tea gets cold.**

## Before you start
<!-- bite: 23f588aa-85a5-460e-a702-cf4060caf6f9 -->

- You can make a from-to chart and a relationship chart, and do one round of pairwise exchange: [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].
- For one section you need the power $e^{-x}$, which your calculator has.

**After this lesson you will be able to:**

1. Tell an improvement program from a construction program.
2. Do by hand one step of CRAFT, of CORELAP and of ALDEP.
3. Say how simulated annealing gets out of a bad valley.
4. Read the plan of a computer with a critical eye.

## What a computerised layout approach is
<!-- bite: 5beeac56-979d-4120-b614-55effcf9eedf -->

In the last lesson we swapped four machines by hand, and it took an evening. A real plant has twenty departments, and each round needs 190 sums. Who will do that? In the 1960s, people gave this work to the first big computers.

> **A computerised layout approach is a computer program that builds or improves a layout by following a fixed procedure, and gives each plan a score.**

The program isn't cleverer than you. It uses the same charts and the same sums. It is only fast, and it never gets bored. You bring the data and the sense. It brings the patience.

There are two families:

- **Improvement programs** need a plan to begin with. They change it step by step, until it gets no better. CRAFT is the famous one.
- **Construction programs** begin with an empty floor. They place one department after the other. CORELAP and ALDEP are the famous ones.

![On the left an old plan goes into a box and comes out better. On the right an empty floor goes in, and the departments appear one by one.](images/com-families.svg)

## Think of it like this
<!-- bite: 7bd62d1f-bbfc-47d9-9a11-d5e79afab904 -->

You want to arrange your room. One friend looks at it as it is, and says: "Swap the bed and the desk. Better? Good. Now swap the shelf and the chair." That is an improvement program.

Another friend says: "Take everything out!" Then they carry in the bed first, because it is the most important, then the desk beside the window, and so on. That is a construction program.

Where it stops matching: your friends see that the desk now blocks the door. A program sees only the numbers that you gave it.

## What you must give the computer
<!-- bite: 3be2fc2d-2417-4cac-a6ef-5f9673fbe5da -->

| It needs | CRAFT | CORELAP | ALDEP |
| :-- | :-: | :-: | :-: |
| The area of each department | ✓ | ✓ | ✓ |
| A from-to chart | ✓ | | |
| A relationship chart | | ✓ | ✓ |
| Cost to move a load one metre | ✓ | | |
| A plan to begin with | ✓ | | |

The program cuts the floor into small equal squares, and each square belongs to one department. A plan is then only a table of letters, and that is something a computer likes.

There is an old saying about computers: garbage in, garbage out. If the trips were guessed, then the "best" plan is a guess with three decimals.

![A floor of small squares, each one with the letter A, B, C or D.](images/com-grid.svg)

## CRAFT: swap, measure, repeat
<!-- bite: b636a8ec-3fe1-41d2-a684-b6ad02e69502 -->

**CRAFT** came in 1963, from Armour and Buffa. The name stands for Computerized Relative Allocation of Facilities Technique. It does pairwise exchange, just as you did:

1. Find the middle of each department, the **centroid**.
2. Work out the cost $Z = \sum f\,c\,d$, where $c$ is the cost to move one load by one metre, and $d$ is the rectilinear distance between centroids.
3. For each allowed pair, **estimate** the cost after a swap: let the two centroids change places.
4. Do the swap that saves most. Find the real new centroids.
5. Repeat, until no swap helps.

Which pairs are allowed? Those with the **same area**, or those that are **neighbours**. Two others can't be swapped without pushing everybody else about.

If $c$ is the same everywhere, you can leave it out, and $Z$ is in metres.

![The loop of CRAFT: centroids, cost, try all swaps, do the best one, and back. When nothing helps, stop.](images/com-craft.svg)

## Worked example 1: the middle of a crooked department
<!-- bite: b39042a8-c0e4-4970-a8e8-e3e03b1dbafe -->

A department has the shape of an L. It is made of a piece of 20 m by 10 m with its middle at (10, 5), and a piece of 10 m by 10 m with its middle at (5, 15). Where is the centroid of the whole?

The bigger piece counts for more, so weigh each middle with its area:

$$\bar x = \dfrac{A_1 x_1 + A_2 x_2}{A_1 + A_2}$$

and the same for $\bar y$.

**What we know:** $A_1 = 200$ m², $(x_1, y_1) = (10, 5)$, $A_2 = 100$ m², $(x_2, y_2) = (5, 15)$. **What we want:** $\bar x = ?$, $\bar y = ?$

$$\begin{aligned}
\bar x &= \dfrac{A_1 x_1 + A_2 x_2}{A_1 + A_2} &&\text{put the values in} \\
\bar x &= \dfrac{200 \times 10 + 100 \times 5}{200 + 100} &&\text{multiply the first pair} \\
\bar x &= \dfrac{2000 + 100 \times 5}{200 + 100} &&\text{multiply the second pair} \\
\bar x &= \dfrac{2000 + 500}{200 + 100} &&\text{add on top} \\
\bar x &= \dfrac{2500}{200 + 100} &&\text{add below} \\
\bar x &= \dfrac{2500}{300} &&\text{divide} \\
\bar x &= \mathbf{8.33 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
\bar y &= \dfrac{A_1 y_1 + A_2 y_2}{A_1 + A_2} &&\text{put the values in} \\
\bar y &= \dfrac{200 \times 5 + 100 \times 15}{200 + 100} &&\text{multiply the first pair} \\
\bar y &= \dfrac{1000 + 100 \times 15}{200 + 100} &&\text{multiply the second pair} \\
\bar y &= \dfrac{1000 + 1500}{200 + 100} &&\text{add on top} \\
\bar y &= \dfrac{2500}{200 + 100} &&\text{add below} \\
\bar y &= \dfrac{2500}{300} &&\text{divide} \\
\bar y &= \mathbf{8.33 \text{ m}}
\end{aligned}$$

![An L-shaped department made of two pieces. The centroid lies at (8.33, 8.33), nearer to the big piece.](images/com-centroid.svg)

## Worked example 2: two rounds of CRAFT
<!-- bite: 5e586a57-2a64-4afe-8644-a62e21e5e41e -->

Four departments of 200 m² each fill a hall of 40 m by 20 m. Their centroids are A (5, 10), B (20, 5), C (20, 15) and D (35, 10). The trips a day: A–B 10, A–C 20, A–D 40, B–C 5, B–D 10, C–D 30.

**What we know:** the centroids and the trips; all areas are equal, so every swap is allowed. **What we want:** the best swap, and $Z = ?$

Take each distance from the centroids:

| Pair | Trips $f$ | Distance $d$ | $f\,d$ |
| :-- | --: | --: | --: |
| A–B | 10 | 20 | 200 |
| A–C | 20 | 20 | 400 |
| A–D | 40 | 30 | 1200 |
| B–C | 5 | 10 | 50 |
| B–D | 10 | 20 | 200 |
| C–D | 30 | 20 | 600 |

$$\begin{aligned}
Z &= \sum f\,d &&\text{add the last column} \\
Z &= \mathbf{2650 \text{ m a day}}
\end{aligned}$$

Try the swap of B and D. Now B is at (35, 10) and D is at (20, 5). The new distances:

| Pair | Trips $f$ | Distance $d$ | $f\,d$ |
| :-- | --: | --: | --: |
| A–B | 10 | 30 | 300 |
| A–C | 20 | 20 | 400 |
| A–D | 40 | 20 | 800 |
| B–C | 5 | 20 | 100 |
| B–D | 10 | 20 | 200 |
| C–D | 30 | 10 | 300 |

$$\begin{aligned}
Z_{BD} &= \sum f\,d &&\text{add the last column} \\
Z_{BD} &= \mathbf{2100 \text{ m a day}}
\end{aligned}$$

The other five swaps give: A–B 2,200, A–C 2,500, A–D 2,650, B–C 2,650 and C–D 2,400. So B and D change places. In the second round, the swap of A and C brings $Z$ down to 1,950. In the third round nothing helps, and CRAFT stops.

![Three plans of the hall one after the other: 2,650, then B and D swapped with 2,100, then A and C swapped with 1,950.](images/com-ex2.svg)

## Where CRAFT goes wrong
<!-- bite: a21ccc77-7d95-4cc9-9930-c5d15bfc587c -->

- **It stops in the first valley.** You met this in the last lesson. Start it from several plans.
- **Its estimate may be wrong.** Department A is 30 m wide, and B beside it is 10 m wide. Their middles are at 15 m and 35 m. CRAFT guesses that after the swap B is at 15 and A at 35. But B now fills 0 to 10, with its middle at 5, and A fills 10 to 40, with its middle at 25! Both guesses are 10 m off. The estimate is exact only when the areas are equal.
- **It makes strange shapes.** After some swaps a department may look like a snake. You must straighten it by hand.
- **It knows only trips.** Noise and smell don't count, unless you fix a department in its place.

![Above, A is 30 metres wide with its middle at 15, and B has its middle at 35. Below, after the swap, the real middles are 5 and 25, and the guessed ones are 15 and 35.](images/com-wrong.svg)

## CORELAP: the most important one first
<!-- bite: c361bb6e-328f-410e-9b14-9708978a5b16 -->

**CORELAP** (Computerized Relationship Layout Planning, 1967) builds a plan from the relationship chart.

**Who comes next?**

1. First comes the department with the highest total closeness rating (TCR).
2. Then the one that has an A with somebody who is already placed. If there is none, look for an E, then an I, and so on.
3. When two are equal, take the one with the higher TCR.

**Where does it go?** Give each free place a **placing rating**: add up the scores with the departments beside it. A department that shares a side counts fully. One that touches only at a corner counts half. The place with the highest rating wins.

![A placed department in the middle of nine squares. The four squares at its sides are marked "full", and the four at its corners "half".](images/com-placing.svg)

## Worked example 3: CORELAP builds the clinic
<!-- bite: d536745c-17c5-4f2f-b486-857ab2424ba8 -->

Take the clinic of the last lesson, with A = 4, E = 3, I = 2, O = 1, U = 0, X = −1. The TCRs were reception 9, doctor 8, laboratory 7, pharmacy 6, generator 0. Every room is one square.

**First:** the reception, because it has the highest TCR. **Second:** the doctor, because of the A. Put the doctor to the right of the reception.

**Third:** nobody else has an A. The pharmacy has an E with the reception, and the laboratory has an E with the doctor. The laboratory has the higher TCR, so it is next. Where?

**What we know:** laboratory with reception I = 2, with doctor E = 3. **What we want:** the rating of the place above the doctor, $PR = ?$

$$\begin{aligned}
PR &= \text{side} + 0.5 \times \text{corner} &&\text{put doctor and reception in} \\
PR &= 3 + 0.5 \times 2 &&\text{multiply} \\
PR &= 3 + 1 &&\text{add} \\
PR &= \mathbf{4}
\end{aligned}$$

Above the reception it would be $2 + 0.5 \times 3 = 3.5$, and to the right of the doctor only 3. So the laboratory goes above the doctor.

**Fourth:** the pharmacy, with reception E = 3, doctor I = 2, laboratory O = 1. Above the reception it has the reception and the laboratory at its sides, and the doctor at a corner:

$$\begin{aligned}
PR &= \text{sides} + 0.5 \times \text{corner} &&\text{put the scores in} \\
PR &= 3 + 1 + 0.5 \times 2 &&\text{multiply} \\
PR &= 3 + 1 + 1 &&\text{add} \\
PR &= \mathbf{5}
\end{aligned}$$

No other place gives more. **Last:** the generator. It has an O with the laboratory and an X with the doctor. Above the laboratory it gets 1, the best that it can have.

![Five small pictures. The reception, then the doctor to the right, the laboratory above the doctor, the pharmacy above the reception, and the generator on top of the laboratory.](images/com-ex3.svg)

## ALDEP: throw the dice, many times
<!-- bite: 9e1ae46b-cd5e-4c63-a33b-d1bac0e3afe9 -->

**ALDEP** (Automated Layout Design Program, 1967) goes another way. It picks the first department **by chance**. Then it looks for one with an A or an E to it, and so on. If there is none, it picks by chance again. It fills the floor in strips, down one and up the next, like somebody who mows a lawn. This is the **sweep**, and you choose how wide the strips are.

Then it gives the plan a score. For each pair of departments that touch, add:

| A | E | I | O | U | X |
| --: | --: | --: | --: | --: | --: |
| 64 | 16 | 4 | 1 | 0 | −1024 |

One X costs more than any good pair can bring. And then ALDEP begins again with another first department. It makes many plans, and prints only the good ones. **You** choose.

So CORELAP looks for one best plan, and ALDEP gives you a pile of good ones.

![A floor in four strips. The path goes down the first strip, up the second, down the third and up the fourth.](images/com-sweep.svg)

## Worked example 4: score a plan as ALDEP does
<!-- bite: 00a5e5ba-36c7-45e1-aa55-6a68a49ac522 -->

Score the clinic from example 3. Then somebody moves the generator from the laboratory's side to the doctor's side. Score that too.

**What we know:** these pairs share a side: reception–doctor A, doctor–laboratory E, reception–pharmacy E, laboratory–pharmacy O, laboratory–generator O. **What we want:** the score $S = ?$ of each plan

$$\begin{aligned}
S_1 &= A + E + E + O + O &&\text{put the scores in} \\
S_1 &= 64 + 16 + 16 + 1 + 1 &&\text{add} \\
S_1 &= \mathbf{98}
\end{aligned}$$

In the second plan the pair laboratory–generator (O) is gone, and doctor–generator (X) has come:

$$\begin{aligned}
S_2 &= A + E + E + O + X &&\text{put the scores in} \\
S_2 &= 64 + 16 + 16 + 1 - 1024 &&\text{add} \\
S_2 &= \mathbf{-927}
\end{aligned}$$

One noisy neighbour, and the plan is dead. That is what the big number is for.

![Two plans of the clinic. With the generator on top of the laboratory the score is 98. With the generator beside the doctor it is minus 927.](images/com-ex4.svg)

## Simulated annealing: sometimes accept a worse plan
<!-- bite: 3b9aea50-4e26-48f4-a773-c2f87a356cf7 -->

How do we get out of a valley that isn't the deepest? When a smith lets hot metal cool **slowly**, its atoms have time to find good places. That is called annealing, and the method copies it.

Try a random swap. If it is better, take it. If it is **worse** by $\Delta$, take it anyway, with the chance

$$p = e^{-\Delta/T}$$

$T$ is called the temperature. It is only a number that you turn down slowly. While it is hot, nearly everything is allowed, and the plan jumps about. When it is cold, only better plans are taken.

Modern programs use this, or cousins of it, such as **genetic algorithms**, which breed good plans with each other. See [[operations-research/13-heuristics-and-metaheuristics|Heuristics and Metaheuristics]].

![A curve with two valleys. While it is hot, the ball jumps over the hill between them. When it is cold, it stays in the deep one.](images/com-anneal.svg)

## Worked example 5: out of the valley
<!-- bite: 813ec325-1656-4d27-8031-a923133a572d -->

In the last lesson we got stuck at the order 1, 4, 3, 2 with 2,400 m. The swap of 1 and 2 gives 2,500 m, which is worse. How likely is it that annealing takes it at $T = 200$, and at $T = 20$?

**What we know:** the old plan 2,400 m, the new one 2,500 m, so $\Delta = 100$ m. **What we want:** $p = ?$ at each temperature

$$\begin{aligned}
p &= e^{-\Delta/T} &&\text{put $T = 200$ in} \\
p &= e^{-100/200} &&\text{divide} \\
p &= e^{-0.5} &&\text{find the power} \\
p &= \mathbf{0.607}
\end{aligned}$$

$$\begin{aligned}
p &= e^{-\Delta/T} &&\text{put $T = 20$ in} \\
p &= e^{-100/20} &&\text{divide} \\
p &= e^{-5} &&\text{find the power} \\
p &= \mathbf{0.0067}
\end{aligned}$$

So while it is hot, the worse step is taken about 6 times in 10. When it is cold, it is taken less than once in 100. And look where the step leads. From 2, 4, 3, 1 swap 1 and 3, and you stand at 2, 4, 1, 3 with **2,300 m**: the best of all. The road to the best plan went over a worse one.

## A program that swaps and starts again
<!-- bite: 165f6747-644e-48cd-bb87-ae86e05fc6d8 -->

Save this as `layout_swap.py`. It does pairwise exchange, as CRAFT does for equal areas, and begins from 20 random orders:

```python
# layout_swap.py: pairwise exchange with random starts
import random
from itertools import combinations

trips = {(1, 2): 10, (1, 3): 30, (1, 4): 50, (2, 3): 20, (2, 4): 30, (3, 4): 20}


def cost(order):
    """Metres a day, with 10 m between neighbours in the row."""
    return sum(f * 10 * abs(order.index(a) - order.index(b)) for (a, b), f in trips.items())


def swap(order, a, b):
    return [b if x == a else a if x == b else x for x in order]


def improve(order):
    """Take the best swap again and again, until none helps."""
    while True:
        best = min((swap(order, a, b) for a, b in combinations(order, 2)), key=cost)
        if cost(best) >= cost(order):
            return order
        order = best


print("one start:", improve([1, 2, 3, 4]), cost(improve([1, 2, 3, 4])))
random.seed(1)
ends = [improve(random.sample([1, 2, 3, 4], 4)) for _ in range(20)]
print("20 starts:", min(ends, key=cost), cost(min(ends, key=cost)))
```

The first line should end with 2,400, and the second with 2,300. Put in the trips of your own shop, and it works for ten machines just as well.

## Before you believe the plan
<!-- bite: c9c317c1-8b0f-4079-9dde-c48404e46190 -->

A program prints a plan with a score, and it looks final. It isn't. Check:

1. **The data.** Are the trips counted or guessed? Are they next year's trips too?
2. **The shapes.** Can people really work in that long thin room?
3. **What it doesn't know:** pillars, doors, drains, light, the fire law, the people who quarrel.
4. **The start.** Does another starting plan give nearly the same score?
5. **How sure is the winner?** If two plans differ by 1%, and the trips are only known to 10%, then they are equal. Take the one that people like better.

Today the program draws in 3D, and you can walk through the plan and **simulate** a working day in it before you buy a brick. Even so, somebody who has worked on that floor for twenty years should look at it. They will find the mistake in five minutes.

## Computerised layout on one page
<!-- bite: 2d382d1b-faf5-4939-aa77-072e54a9cc52 -->

1. **CRAFT:** improvement. From-to chart, a starting plan, $Z = \sum f\,c\,d$ between centroids. Swaps equal areas or neighbours.
2. **CORELAP:** construction. REL chart. Highest TCR first; place by the highest placing rating.
3. **ALDEP:** construction. REL chart. A random start, a sweep, many plans with scores 64, 16, 4, 1, 0, −1024.
4. **Centroid:** $\bar x = \dfrac{A_1 x_1 + A_2 x_2}{A_1 + A_2}$.
5. **Annealing:** a worse step is taken with the chance $p = e^{-\Delta/T}$.
6. None of them promises the best plan. Begin from several starts, and let people judge.

**The traps:** giving CRAFT no starting plan; thinking that a CRAFT estimate is exact when the areas differ; comparing scores of two programs that use different numbers for the letters; and believing a plan because a computer drew it.

## Check your understanding
<!-- bite: e0af1ad6-13ff-440e-8a8c-c567e0bb789d -->

1. <!-- q: mcq id="762a3f61" -->
   Which program needs a layout to begin with?

   - [x] CRAFT
   - [ ] CORELAP
   - [ ] ALDEP
   - [ ] All three

   <details><summary>Answer</summary>

   CRAFT. It improves a plan. The other two build one from an empty floor.

   </details>

2. <!-- q: mcq id="df885680" -->
   Which two departments may CRAFT swap?

   - [ ] Any two
   - [x] Two with the same area, or two that are neighbours
   - [ ] Only two with an A between them
   - [ ] Only the largest and the smallest

   <details><summary>Answer</summary>

   Two with the same area, or two neighbours. Any other swap would push further departments out of their places.

   </details>

3. <!-- q: gap id="a56d30e9" answers="chance|random;score" -->
   ALDEP picks its first department by ___, makes many plans, and gives each one a ___.

   <details><summary>Answer</summary>

   Chance, score.

   </details>

4. <!-- q: open id="033fee03" -->
   Give two weak points of CRAFT, and say what you do about each.

   <details><summary>Answer</summary>

   Any two: it stops at a local optimum (start from several plans); its estimate is wrong for unequal areas (find the real centroids after each swap); it makes odd shapes (straighten them by hand); it sees only trips (fix some departments, and check the relationship chart yourself).

   </details>

5. <!-- q: open id="0e7a6741" -->
   Why does simulated annealing accept a worse plan now and then, and why does it do this less and less?

   <details><summary>Answer</summary>

   A worse step can lead out of a local optimum, over the hill, into a deeper valley. Later, when it has found a good valley, it should stay there and go down to the bottom, so the temperature falls and worse steps become rare.

   </details>

## Check your understanding: worked problems
<!-- bite: fae159dc-f838-4700-bc34-ffccf8115769 -->

1. <!-- q: exact id="11c55448" answer="12" -->
   A department has two pieces: 300 m² with its middle at $x = 10$ m, and 100 m² with its middle at $x = 18$ m. Find the $x$ of its centroid, in metres.

   <details><summary>Answer</summary>

   **What we want:** $\bar x = ?$

   $$\begin{aligned}
   \bar x &= \dfrac{A_1 x_1 + A_2 x_2}{A_1 + A_2} &&\text{put the values in} \\
   \bar x &= \dfrac{300 \times 10 + 100 \times 18}{300 + 100} &&\text{multiply the first pair} \\
   \bar x &= \dfrac{3000 + 100 \times 18}{300 + 100} &&\text{multiply the second pair} \\
   \bar x &= \dfrac{3000 + 1800}{300 + 100} &&\text{add on top} \\
   \bar x &= \dfrac{4800}{300 + 100} &&\text{add below} \\
   \bar x &= \dfrac{4800}{400} &&\text{divide} \\
   \bar x &= \mathbf{12 \text{ m}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="a786e4b3" answer="600" -->
   Three departments of equal area have centroids P (0, 0), Q (10, 0) and R (20, 0). The trips a day: P–Q 5, P–R 30, Q–R 20. CRAFT looks at the swap of Q and R. What is the new $Z$, in metres a day?

   <details><summary>Answer</summary>

   **What we want:** $Z = ?$ Now R is at 10 and Q is at 20, so P–Q is 20 m, P–R 10 m and Q–R 10 m.

   $$\begin{aligned}
   Z &= \sum f\,d &&\text{put the values in} \\
   Z &= 5 \times 20 + 30 \times 10 + 20 \times 10 &&\text{multiply the first pair} \\
   Z &= 100 + 30 \times 10 + 20 \times 10 &&\text{multiply the second pair} \\
   Z &= 100 + 300 + 20 \times 10 &&\text{multiply the third pair} \\
   Z &= 100 + 300 + 200 &&\text{add} \\
   Z &= \mathbf{600 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="e1f19b4e" answer="5" -->
   In CORELAP a free place has a department with an A (4) at one side, and one with an I (2) at a corner. A corner counts half. Find the placing rating.

   <details><summary>Answer</summary>

   **What we want:** $PR = ?$

   $$\begin{aligned}
   PR &= \text{side} + 0.5 \times \text{corner} &&\text{put the scores in} \\
   PR &= 4 + 0.5 \times 2 &&\text{multiply} \\
   PR &= 4 + 1 &&\text{add} \\
   PR &= \mathbf{5}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="fd431170" answer="85" -->
   In a plan these pairs touch: one A, one E, one I, one O and two U. Find its ALDEP score.

   <details><summary>Answer</summary>

   **What we want:** $S = ?$

   $$\begin{aligned}
   S &= A + E + I + O + U + U &&\text{put the scores in} \\
   S &= 64 + 16 + 4 + 1 + 0 + 0 &&\text{add} \\
   S &= \mathbf{85}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="e609ecf5" answer="0.223" sigfigs="3" -->
   A swap makes a plan worse by 60 m. The temperature is 40. With what chance does simulated annealing take it?

   <details><summary>Answer</summary>

   **What we want:** $p = ?$

   $$\begin{aligned}
   p &= e^{-\Delta/T} &&\text{put the values in} \\
   p &= e^{-60/40} &&\text{divide} \\
   p &= e^{-1.5} &&\text{find the power} \\
   p &= \mathbf{0.223}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 0b8004fa-0329-4f60-8bdd-90bf63be6f81 -->

1. <!-- card: id="a6259e64" --> Improvement or construction: CRAFT, CORELAP, ALDEP?

   <details><summary>Answer</summary>

   CRAFT improves a plan. CORELAP and ALDEP build one from nothing.

   </details>

2. <!-- card: id="ea4e9b85" --> What does CRAFT do in each round?

   <details><summary>Answer</summary>

   It estimates the cost of every allowed swap by changing the centroids, does the swap that saves most, and finds the new centroids.

   </details>

3. <!-- card: id="b6e9d280" --> What is the placing rating in CORELAP?

   <details><summary>Answer</summary>

   The sum of the closeness scores with the departments beside a free place. A shared side counts fully, and a corner half.

   </details>

4. <!-- card: id="44c1aed8" --> Why does ALDEP give X the score −1024?

   <details><summary>Answer</summary>

   So that one forbidden pair ruins any plan, however good the rest is.

   </details>

5. <!-- card: id="71881112" --> With what chance does simulated annealing take a worse plan?

   <details><summary>Answer</summary>

   $p = e^{-\Delta/T}$: small when the plan is much worse, or when the temperature is low.

   </details>

## Practice — independent task
<!-- bite: c6012217-52e2-4d1a-9d89-0428b06e1c9a -->

1. Take the from-to chart from the practice of [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]], or make one for six machines in a row.
2. Put the trips into `layout_swap.py`, and change the starting order to yours.
3. Run it with 1, 5 and 50 random starts, and write down the best $Z$ each time.
4. Draw the best plan. Mark everything that the program couldn't know.
5. Change it by hand until you would sign it, and work out $Z$ again.

**Done when:** you have the $Z$ of your first plan, of the program's plan and of your final plan, and one sentence that explains why the last one isn't the lowest.

## Before moving on
<!-- bite: 7a0b0c5d-62e1-4f24-8882-2ce96c984d05 -->

You are done when you can, with the lesson closed:

- [ ] Say which data each of the three programs needs.
- [ ] Do one round of CRAFT by hand.
- [ ] Place the first three departments as CORELAP does.
- [ ] Explain a local optimum, and two ways out of it.

Everything so far happened **inside** the walls. But in which town should the walls stand? **Next:** [[facility-planning/06-facility-location-1-site-selection|Facility Location 1: Site Selection]].

## Related
<!-- bite: c4a923f5-3699-470e-b6eb-b1e48a515ca1 -->

- [[operations-research/13-heuristics-and-metaheuristics|Heuristics and Metaheuristics]]: annealing, genetic algorithms and their relatives
- [[operations-research/22-simulation|Simulation]]: let a working day run through the plan

## About this lesson
<!-- bite: a6083faa-3962-45bb-9a77-5d2d91057304 -->

**Not run yet:** `layout_swap.py` was written but not run on its own. The two costs that it should print were checked by a separate script.

**Level:** Intermediate. **Covers:** improvement and construction programs, the data they need, CRAFT with centroids and swaps, CORELAP with the total closeness and placing ratings, ALDEP with its sweep and scores, simulated annealing, a small Python program, and how to judge a computer's plan. Part of the SSG 525 (Facility Planning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. CORELAP and ALDEP are shown in a simplified form, with rooms of one square each. The departments and trips are made up. Every worked number is checked, and every picture drawn, by `scripts/diagrams/computer_layout.py`.
