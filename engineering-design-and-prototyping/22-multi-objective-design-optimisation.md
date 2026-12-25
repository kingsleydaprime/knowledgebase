---
id: 28fa8277-a509-4322-b2f9-f160438d6cec
---

# Multi-Objective Design Optimisation

**Multi-objective design optimisation is improving a design when you want several good things at once, and getting more of one costs you some of another.**

## Before you start
<!-- bite: cc1843a9-e7b9-42da-9438-230acc4c4a8b -->

You should know how weights and scores work in a decision matrix ([[engineering-design-and-prototyping/13-concept-selection-3|lesson 13]]) and what a computer simulation of a part tells you ([[engineering-design-and-prototyping/20-cad-and-simulation|lesson 20]]).

After this lesson you will be able to:

1. say which designs are beaten by others, and draw the Pareto front;
2. choose one design from the front with weights or with limits;
3. explain why there is usually no single best design.

## What multi-objective design optimisation is
<!-- bite: 7b780492-3c69-49ae-81e5-af17203ceec1 -->

In CAD and simulation, we made a model of a part and the computer told us how much it bends. Change the thickness, run it again, and you get a new answer. So which thickness is the best one?

It depends on what "best" means. Say we're making the shelf of the study desk stand. We want it **light**, so a student can carry it. We also want it **stiff**, so it doesn't sag when the textbooks are on it. A thin shelf is light but it sags. A thick shelf is stiff but it's heavy.

Each thing we want is called an **objective**, which is just another word for a goal. "Multi" means many. So we have many goals, and we're looking for the designs that serve them best.

## Think of it like this
<!-- bite: 0eeca70e-b022-4d31-8b4c-3e276d5bbe6a -->

You want to travel from Lagos to Abuja. You want it cheap, and you want it fast. The flight is fast but expensive. The night bus is cheap but slow. Neither one is wrong; it depends on your pocket and your time.

But suppose a third bus costs more than the night bus *and* arrives later. Nobody should take that one! It loses on both. Optimisation throws out options like the third bus, then helps you choose between the ones that are left.

**Where the picture stops working:** you had three ways to travel. A shelf can have any thickness at all, so an engineer may have thousands of designs to compare, and a computer does the comparing.

## Why one goal is not enough
<!-- bite: b141c3cd-f99f-433e-b506-a45a6ee4171b -->

Suppose we only ask for the lightest shelf. The answer is silly: make it as thin as paper. It weighs nearly nothing, and it can't hold one book.

Now ask only for the stiffest shelf. That's silly too: a block of wood as thick as your arm.

![A graph of shelf thickness from 5 to 14 mm: the mass line rises steadily while the sag curve falls, steeply at first and then slowly](images/mo-trade-off.svg)

Look at the two lines. As the shelf gets thicker, the mass goes up and the sag comes down. We want both of them low, and they pull in opposite directions. This is called a **trade-off**: you give up some of one thing to get more of another.

## Terms used in optimisation
<!-- bite: e56e27af-b095-400a-b024-fee8e5d2d52c -->

1. **Design variable**: This is something the designer is free to choose. The thickness of the shelf is a design variable.
2. **Objective**: This is also known as a **goal**. This is something we want as small as possible or as large as possible. Mass and sag are two objectives, and we want both small.
3. **Constraint**: This is a rule the design must not break. "The shelf must not sag more than 2 mm" is a constraint. A design that breaks it is out, however good it is at everything else.
4. **Feasible design**: This is a design that keeps every constraint. "Feasible" means "it can be done".
5. **Trade-off**: This is giving up some of one objective to gain some of another.

An objective says "as low as you can go". A constraint says "not past this line". Mixing up those two is the most common mistake here.

## The standard definition
<!-- bite: 88174fe3-990c-4c58-999d-8785c653d184 -->

> **Multi-objective design optimisation is the process of finding the values of the design variables that make two or more conflicting objectives as good as possible at the same time, while satisfying all the constraints. Its result is usually a set of best compromises, called the Pareto front, rather than one best design.**

Okay, breathe. You already know nearly all of it:

1. **Values of the design variables**: how thick the shelf is.
2. **Conflicting objectives**: light and stiff, pulling against each other.
3. **Satisfying the constraints**: not breaking any rule, such as the 2 mm limit.
4. **Pareto front**: the only new one. It's named after Vilfredo Pareto, an Italian economist. It means the designs that are left after we throw out the losers. We'll find one by hand soon.

## Worked example 1: the numbers for one shelf
<!-- bite: 72a843e3-3af8-46d4-850a-f8b95f032904 -->

Before comparing designs, we need each one's numbers. **Question:** our bamboo shelf is 600 mm long and 300 mm wide, and carries 6 kg of books. What are its mass and its sag if it's 10 mm thick?

For this shelf, a simulation gives two simple formulas. $t$ is the thickness in mm, $M$ is the mass in kg, and $d$ is the sag in the middle in mm.

![A shelf resting on two supports with books on top, its thickness marked t and the distance it bends in the middle marked d](images/mo-shelf.svg)

**What we know:** $t = 10$. **What we want:** $M = ?$ and $d = ?$

**The mass:**

$$\begin{aligned}
M &= 0.126 \times t &&\text{put the value in} \\
M &= 0.126 \times 10 &&\text{multiply} \\
M &= 1.26 \text{ kg}
\end{aligned}$$

**The sag**, where $t^3$ means $t \times t \times t$:

$$\begin{aligned}
d &= \frac{675}{t^3} &&\text{put the value in} \\
d &= \frac{675}{10^3} &&\text{work out } 10 \times 10 \times 10 \\
d &= \frac{675}{1000} &&\text{divide} \\
d &= 0.675 \text{ mm}
\end{aligned}$$

So the 10 mm shelf has a mass of about **1.3 kg** and sags about **0.7 mm**.

## Which design beats which
<!-- bite: ea5f6620-fffe-4ef5-8317-dadf7ddad671 -->

Now we can compare. When can we say one design truly *beats* another?

Design X beats design Y when both of these are true:

1. X is **at least as good** as Y on **every** goal;
2. X is **better** than Y on **at least one** goal.

The proper word is **dominates**: X dominates Y. The third bus in our travel story was dominated, because it cost more and took longer.

If X is better on one goal and Y is better on another, neither dominates. They're both still in the race.

> **The Pareto front is the set of all designs that no other design dominates.**

In simple words: a design is on the front if the only way to improve one goal is to make another goal worse.

## Worked example 2: the front of six shelves
<!-- bite: 71bae65c-ed66-442b-8918-9fc13f41a074 -->

**Question:** six shelves were simulated. We want low mass and low sag. Which ones are on the Pareto front? (MDF is a board made of pressed wood dust.)

| Design | Material and thickness | Mass (kg) | Sag (mm) |
| --- | --- | --- | --- |
| C | Bamboo, 10 mm | 1.3 | 0.7 |
| F | MDF, 9 mm | 1.2 | 3.1 |
| A | Bamboo, 6 mm | 0.8 | 3.1 |
| E | MDF, 12 mm | 1.6 | 1.3 |
| D | Bamboo, 12 mm | 1.5 | 0.4 |
| B | Bamboo, 8 mm | 1.0 | 1.3 |

**Step 1: arrange them from lightest to heaviest.** **Step 2: go down the list.** Keep a design only if its sag is lower than every sag above it.

| Design | Mass (kg) | Sag (mm) | Lowest sag above it | Keep? |
| --- | --- | --- | --- | --- |
| A | 0.8 | 3.1 | none yet | Yes |
| B | 1.0 | 1.3 | 3.1 | Yes |
| F | 1.2 | 3.1 | 1.3 | No, B beats it |
| C | 1.3 | 0.7 | 1.3 | Yes |
| D | 1.5 | 0.4 | 0.7 | Yes |
| E | 1.6 | 1.3 | 0.4 | No, B beats it |

**Check F against B:** B is lighter (1.0 against 1.2) and sags less (1.3 against 3.1). F loses on both.

**Check E against B:** they sag the same (1.3), but B is lighter (1.0 against 1.6). Equal on one and worse on the other is still a loss.

The Pareto front is **A, B, C and D**.

## Seeing the front
<!-- bite: 1232d784-bd81-493f-8a23-d54a2fb46b86 -->

Put mass along the bottom and sag up the side, and draw each design as a dot. We want both numbers low, so the best corner is the bottom left.

![Six shelf designs plotted with mass across and sag up: A, B, C and D are joined by a line along the bottom left, while E and F sit above and to the right of B](images/mo-pareto-shelves.svg)

The dots nearest that corner are A, B, C and D. Join them and you have the front. E and F sit behind it.

Notice that nothing sits *in* the corner. A shelf with no mass and no sag would be lovely, but it doesn't exist.

## Choosing one design, on one page
<!-- bite: caeaf77d-b7ec-41ec-8b89-74cd603d0afc -->

The front has four shelves, but we can only build one. The maths has done its part; now somebody must say what matters more.

1. **Throw out** every design that breaks a constraint.
2. **Throw out** every design that another one dominates. What's left is the front.
3. **Pick from the front** in one of two ways:
   - **Weights:** put every goal on a scale from 0 (best) to 1 (worst), multiply by its weight, add up, and take the **lowest** total.
   - **Limits:** choose one goal as the main one, turn all the others into limits, and take the best on the main goal.

To put a value on the 0 to 1 scale:

$$\text{scaled value} = \frac{\text{value} - \text{best}}{\text{worst} - \text{best}}$$

**Traps:**

- Never add kg to mm. Scale first, then add.
- The weights add up to 1.
- Here the **lowest** total wins, because 0 is best. In the decision matrix the highest won, because a high score was good.

## Worked example 3: choosing with equal weights
<!-- bite: 1b9e955a-95f7-4d60-aad3-1a09e6e41d39 -->

**Question:** the shelf must not sag more than 2 mm. Mass and sag matter equally. Which shelf do we build?

**Step 1: the constraint.** A sags 3.1 mm, which is more than 2 mm, so A is out. That leaves B, C and D.

| Design | Mass (kg) | Sag (mm) |
| --- | --- | --- |
| B | 1.0 | 1.3 |
| C | 1.3 | 0.7 |
| D | 1.5 | 0.4 |

**Step 2: scale the goals.** For mass, the best is 1.0 and the worst is 1.5. For sag, the best is 0.4 and the worst is 1.3. The best always scales to 0 and the worst to 1, so only C needs working out.

C's mass:

$$\begin{aligned}
m &= \frac{\text{value} - \text{best}}{\text{worst} - \text{best}} &&\text{put the values in} \\
m &= \frac{1.3 - 1.0}{1.5 - 1.0} &&\text{subtract on top} \\
m &= \frac{0.3}{1.5 - 1.0} &&\text{subtract below} \\
m &= \frac{0.3}{0.5} &&\text{divide} \\
m &= 0.6
\end{aligned}$$

C's sag:

$$\begin{aligned}
s &= \frac{\text{value} - \text{best}}{\text{worst} - \text{best}} &&\text{put the values in} \\
s &= \frac{0.7 - 0.4}{1.3 - 0.4} &&\text{subtract on top} \\
s &= \frac{0.3}{1.3 - 0.4} &&\text{subtract below} \\
s &= \frac{0.3}{0.9} &&\text{divide} \\
s &= 0.333
\end{aligned}$$

| Design | Scaled mass $m$ | Scaled sag $s$ |
| --- | --- | --- |
| B | 0 | 1 |
| C | 0.6 | 0.333 |
| D | 1 | 0 |

**Step 3: weigh and add.** Equal weights that add up to 1 are 0.5 and 0.5. So $w_m = 0.5$ (for mass) and $w_s = 0.5$ (for sag).

Shelf B:

$$\begin{aligned}
\text{Total} &= (w_m \times m) + (w_s \times s) &&\text{put the values in} \\
\text{Total} &= (0.5 \times 0) + (0.5 \times 1) &&\text{multiply the first bracket} \\
\text{Total} &= 0 + (0.5 \times 1) &&\text{multiply the second bracket} \\
\text{Total} &= 0 + 0.5 &&\text{add} \\
\text{Total} &= 0.5
\end{aligned}$$

Shelf C:

$$\begin{aligned}
\text{Total} &= (w_m \times m) + (w_s \times s) &&\text{put the values in} \\
\text{Total} &= (0.5 \times 0.6) + (0.5 \times 0.333) &&\text{multiply the first bracket} \\
\text{Total} &= 0.3 + (0.5 \times 0.333) &&\text{multiply the second bracket} \\
\text{Total} &= 0.3 + 0.167 &&\text{add} \\
\text{Total} &= 0.467
\end{aligned}$$

Shelf D:

$$\begin{aligned}
\text{Total} &= (w_m \times m) + (w_s \times s) &&\text{put the values in} \\
\text{Total} &= (0.5 \times 1) + (0.5 \times 0) &&\text{multiply the first bracket} \\
\text{Total} &= 0.5 + (0.5 \times 0) &&\text{multiply the second bracket} \\
\text{Total} &= 0.5 + 0 &&\text{add} \\
\text{Total} &= 0.5
\end{aligned}$$

The lowest total is C's, so we build **shelf C, the 10 mm bamboo**.

## Seeing the totals
<!-- bite: 4f39955c-977a-4ba9-a5e7-458d4d827a60 -->

Each bar is one shelf's total. The blue part comes from its mass and the orange part from its sag. A short bar is a good design.

![Bars of the weighted totals with equal weights: B is 0.5, all from sag; C is 0.467, made of 0.3 from mass and 0.167 from sag; D is 0.5, all from mass](images/mo-weighted-totals.svg)

B is perfect on mass and terrible on sag. D is the opposite. C is decent on both, and with equal weights the balanced design wins.

## Your turn: change the weights
<!-- bite: d15339d6-30ef-4069-9da8-e278669ade6a -->

The customer now says, "I carry this thing to class every day. Mass is what matters to me!" So the weights become 0.8 for mass and 0.2 for sag.

| Design | Scaled mass | Scaled sag |
| --- | --- | --- |
| B | 0 | 1 |
| C | 0.6 | 0.333 |
| D | 1 | 0 |

Work out the three totals on paper. Which shelf wins now?

<details><summary>Check</summary>

$\text{Total} = (w_m \times m) + (w_s \times s)$ for each shelf:

- **B:** $(0.8 \times 0) + (0.2 \times 1) = 0 + 0.2 = 0.2$
- **C:** $(0.8 \times 0.6) + (0.2 \times 0.333) = 0.48 + 0.067 = 0.547$
- **D:** $(0.8 \times 1) + (0.2 \times 0) = 0.8 + 0 = 0.8$

**Shelf B** wins, the lightest one. The shelves didn't change; only what the customer cares about changed. That's why you agree the weights with the customer *before* you see who wins.

</details>

## Worked example 4: when one goal should be high
<!-- bite: 56947d69-237f-4b01-a39e-12e431d17c78 -->

Not every goal is "as low as possible". **Question:** five solar lamps are on the table. We want a **low** cost and **many** hours of light. Which lamps are on the Pareto front?

| Lamp | Cost (₦) | Hours of light |
| --- | --- | --- |
| P | 6,000 | 4 |
| Q | 8,000 | 7 |
| R | 9,000 | 6 |
| S | 12,000 | 10 |
| T | 14,000 | 10 |

They're already arranged from cheapest to dearest. Now a lamp stays only if it gives **more** hours than every lamp above it, because here more is better.

| Lamp | Hours | Most hours above it | Keep? |
| --- | --- | --- | --- |
| P | 4 | none yet | Yes |
| Q | 7 | 4 | Yes |
| R | 6 | 7 | No, Q is cheaper and lasts longer |
| S | 10 | 7 | Yes |
| T | 10 | 10 | No, S gives the same hours for less |

The Pareto front is **P, Q and S**.

T is the tricky one. It has the joint highest hours, so it looks like a winner. But S gives the same 10 hours and costs ₦2,000 less, so there's no reason to buy T.

## Seeing the lamps
<!-- bite: aeb1e905-146a-49be-a956-b0f2d1ae6667 -->

The good corner has moved. Low cost is still to the left, but many hours is at the top, so the best corner is now the **top left**.

![Five solar lamps plotted with cost across and hours up: P, Q and S form the front along the top left, with R below Q and T to the right of S](images/mo-pareto-lamps.svg)

So before you draw a front, ask of each goal: do I want this high or low? Then mark the good corner first.

## Worked example 5: choosing with limits
<!-- bite: 064b17c4-53d3-4c74-87e2-1f182b5b1e2f -->

What if there are three goals? Drawing gets hard, but the limits method still works. **Question:** we're choosing the whole study desk stand. The customer says, "Not more than ₦15,000, and it must hold at least 10 kg. After that, give me the lightest."

| Stand | Cost (₦) | Holds (kg) | Mass (kg) |
| --- | --- | --- | --- |
| J | 12,000 | 14 | 2.9 |
| K | 14,500 | 11 | 2.2 |
| L | 19,000 | 13 | 1.6 |
| M | 9,000 | 7 | 2.0 |

**Main goal:** lowest mass. **Limits:** cost at most ₦15,000; holds at least 10 kg.

| Stand | Cost at most ₦15,000? | Holds at least 10 kg? | Still in? |
| --- | --- | --- | --- |
| J | Yes | Yes | Yes |
| K | Yes | Yes | Yes |
| L | No, ₦19,000 | Yes | No |
| M | Yes | No, 7 kg | No |

J has a mass of 2.9 kg and K has 2.2 kg. The lightest one left is **stand K**.

![Bars of the masses of the four stands: L and M are greyed out for breaking a limit, and K at 2.2 kg is lighter than J at 2.9 kg](images/mo-limits.svg)

L was the lightest of all, but it broke the cost limit. This way of choosing is called the **epsilon-constraint method** in textbooks. (Epsilon, $\varepsilon$, is just the Greek letter they use for the limit.)

## How the computer does it
<!-- bite: 1f850e97-cfc8-485b-916b-f43a563bf8cd -->

We compared six shelves by hand. A real part can have ten design variables, and thousands of designs. So the CAD model, the simulation and an optimiser (a program that searches for good designs) are joined in a loop:

![A loop of four boxes: pick the values, rebuild the CAD model, simulate, then compare and keep the best, with an arrow back to the start and one out to the Pareto front](images/mo-loop.svg)

Two common ways of picking the next values:

- **Parameter sweep:** try every step in a range, such as 5 mm, 6 mm, 7 mm. Simple, but slow when there are many variables.
- **Genetic algorithm:** start with a random crowd of designs, keep the best, mix their values to make "children", and repeat. It's good at finding a whole front in one run.

The computer gives you the front. **You** still choose the design.

## Common pitfalls
<!-- bite: f6d43ea8-45ad-49bf-991a-e6e503680eb7 -->

1. **Treating a constraint as a goal.** "At most 2 mm" is a line. A shelf that sags 0.4 mm doesn't pass the rule any better than one that sags 1.3 mm.
2. **Adding raw numbers.** 1.3 kg + 0.7 mm = 2.0 of what? Scale both goals first.
3. **Forgetting which way is good.** For cost, low is good. For battery life, high is good.
4. **Saying "the best design" without saying for whom.** Every design on the front is best for somebody.
5. **Throwing out a design because it loses on one goal.** It's dominated only if a single other design is at least as good on everything.
6. **Trusting the front too much.** It comes from a simulation, so build and test the design you choose.

## Check your understanding
<!-- bite: 2cd83688-51f3-423e-9ea9-866d8deaa666 -->

Try each one before you open the answer.

1. <!-- q: mcq id="31e21a6e" -->
   A drone designer is told: "The drone must not weigh more than 2 kg. Make the flight time as long as possible." Which statement is right?

   - [ ] Both are objectives
   - [ ] The weight is the objective and the flight time is the constraint
   - [x] The weight is a constraint and the flight time is the objective
   - [ ] Both are constraints

   <details><summary>Answer</summary>

   "Must not weigh more than 2 kg" is a line the design can't cross, so it's a constraint. "As long as possible" is something to improve, so it's an objective.

   </details>

2. <!-- q: mcq id="b44dddc6" -->
   Two power banks. X costs ₦10,000 and stores 10,000 mAh. Y costs ₦14,000 and stores 20,000 mAh. We want low cost and high storage. Which one dominates?

   - [ ] X dominates Y
   - [ ] Y dominates X
   - [x] Neither dominates the other

   <details><summary>Answer</summary>

   Neither. X is cheaper but Y stores more, so each wins on one goal. Both can be on the front.

   </details>

3. <!-- q: gap id="54475ec6" answers="Pareto;dominates|beats" -->
   The set of designs left after all the losers are removed is called the ___ front. A design is on it when no other design ___ it.

   <details><summary>Answer</summary>

   The Pareto front. A design is on it when no other design dominates it, meaning no other design is at least as good on every goal and better on at least one.

   </details>

4. <!-- q: open id="4b101b75" -->
   Your friend says, "The computer ran the optimisation, so it will tell us the one best bicycle frame." We want the frame light, strong and cheap. Explain why your friend is wrong.

   <details><summary>Answer</summary>

   The three goals conflict. A lighter frame usually costs more or is weaker, so no single frame is best at all three. The computer gives a set of best compromises, the Pareto front. To pick one, people must decide what matters more, either with weights (strength counts more than cost) or with limits (at most ₦200,000).

   </details>

## Check your understanding: worked problems
<!-- bite: f78f44e0-57db-4c85-b483-fe9c0c578975 -->

1. <!-- q: exact id="8df39858" answer="8" accept="8 mm|8mm" -->
   A tray's sag in mm is $d = \frac{1000}{t^3}$, where $t$ is its thickness in mm. What is the sag of a tray 5 mm thick, in mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   d &= \frac{1000}{t^3} &&\text{put the value in} \\
   d &= \frac{1000}{5^3} &&\text{work out } 5 \times 5 \times 5 \\
   d &= \frac{1000}{125} &&\text{divide} \\
   d &= 8 \text{ mm}
   \end{aligned}$$

   </details>

2. <!-- q: mcq id="3a80f70d" -->
   We want a phone stand with a low price and a low mass. Which stands are on the Pareto front? Choose all that apply.

   | Stand | Price (₦) | Mass (g) |
   | --- | --- | --- |
   | 1 | 2,000 | 300 |
   | 2 | 3,000 | 200 |
   | 3 | 3,500 | 250 |
   | 4 | 5,000 | 120 |

   - [x] Stand 1
   - [x] Stand 2
   - [ ] Stand 3
   - [x] Stand 4

   <details><summary>Answer</summary>

   Going from cheapest to dearest, the masses are 300, 200, 250 and 120. Stand 3 (250 g) is not lighter than stand 2 (200 g), and it costs more, so stand 2 dominates it. The others each set a new lowest mass, so the front is stands 1, 2 and 4.

   </details>

3. <!-- q: exact id="175acf73" answer="0.4" accept="2/5" -->
   Among the designs left, the cheapest costs ₦4,000 and the dearest costs ₦9,000. Low cost is good. On a scale from 0 (best) to 1 (worst), what is the scaled value of a design that costs ₦6,000?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   c &= \frac{\text{value} - \text{best}}{\text{worst} - \text{best}} &&\text{put the values in} \\
   c &= \frac{6000 - 4000}{9000 - 4000} &&\text{subtract on top} \\
   c &= \frac{2000}{9000 - 4000} &&\text{subtract below} \\
   c &= \frac{2000}{5000} &&\text{divide} \\
   c &= 0.4
   \end{aligned}$$

   </details>

4. <!-- q: exact id="d07f4f97" answer="0.41" -->
   A design has a scaled cost of 0.2 and a scaled noise of 0.9, where 0 is best and 1 is worst. The weights are 0.7 for cost and 0.3 for noise. What is its total?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Total} &= (w_c \times c) + (w_n \times n) &&\text{put the values in} \\
   \text{Total} &= (0.7 \times 0.2) + (0.3 \times 0.9) &&\text{multiply the first bracket} \\
   \text{Total} &= 0.14 + (0.3 \times 0.9) &&\text{multiply the second bracket} \\
   \text{Total} &= 0.14 + 0.27 &&\text{add} \\
   \text{Total} &= 0.41
   \end{aligned}$$

   </details>

5. <!-- q: mcq id="a48695f3" -->
   Four rechargeable fans. The customer's limits: cost at most ₦30,000, and noise at most 50 dB. After that, the longest running time wins. Which fan do you choose?

   | Fan | Cost (₦) | Noise (dB) | Running time (hours) |
   | --- | --- | --- | --- |
   | A | 28,000 | 55 | 12 |
   | B | 25,000 | 48 | 8 |
   | C | 36,000 | 40 | 14 |
   | D | 22,000 | 45 | 6 |

   - [ ] Fan A
   - [x] Fan B
   - [ ] Fan C
   - [ ] Fan D

   <details><summary>Answer</summary>

   A is too noisy (55 dB) and C is too expensive (₦36,000), so both are out. B runs for 8 hours and D for 6, so fan B wins.

   </details>

6. <!-- q: sketch id="31e44a8b" -->
   Five pumps, each written as (cost in ₦10,000s, noise level): V (2, 9), W (4, 5), X (5, 6), Y (7, 3), Z (8, 3). We want both low. Plot them, with cost across and noise up, mark the good corner, and draw the Pareto front.

   <details><summary>Answer</summary>

   ![Five pumps plotted with cost across and noise up: V, W and Y are joined as the front, with X behind W and Z behind Y, and the good corner at the bottom left](images/mo-sketch-pumps.svg)

   **What to check in your drawing:**

   - Cost is on the bottom axis and noise on the side axis, both labelled.
   - The good corner is marked at the bottom left.
   - The front joins V, W and Y only.
   - X is off the front, because W is cheaper and quieter.
   - Z is off the front, because Y is just as quiet and cheaper.

   </details>

## Flashcards
<!-- bite: accc6fcb-188e-40a6-a558-2382f72ba87c -->

1. <!-- card: id="9da67208" --> What is the difference between an objective and a constraint?

   <details><summary>Answer</summary>

   An objective is something to make as low or as high as possible. A constraint is a line the design must not cross.

   </details>

2. <!-- card: id="ac3308af" --> When does design X dominate design Y?

   <details><summary>Answer</summary>

   When X is at least as good as Y on every goal, and better on at least one.

   </details>

3. <!-- card: id="d8c6b66f" --> What is the Pareto front?

   <details><summary>Answer</summary>

   The set of designs that no other design dominates. On it, you can only improve one goal by making another worse.

   </details>

4. <!-- card: id="19ca6002" --> How do you put a goal on a 0 (best) to 1 (worst) scale?

   <details><summary>Answer</summary>

   $\frac{\text{value} - \text{best}}{\text{worst} - \text{best}}$

   </details>

5. <!-- card: id="d6f5a1b7" --> What are the two ways to pick one design from the front?

   <details><summary>Answer</summary>

   Weights: scale the goals, weigh them, and take the lowest total. Limits: turn all goals but one into limits, then take the best on the one left.

   </details>

## Practice — independent task
<!-- bite: 683bbb43-72e4-420e-90f1-8cd33e600bd5 -->

Choose something you'd really buy: a phone, a pair of shoes, a generator.

1. Write down two goals, and say whether you want each one low or high.
2. Find at least **six** real options, and put their numbers in a table.
3. Plot them, mark the good corner, and draw the Pareto front.
4. Write one constraint, and cross out any option that breaks it.
5. Choose your weights, scale the goals, and work out the totals of the options left on the front.

**Done when** you have a plot with the front drawn, a table of totals, and one sentence that says which option you chose and what you gave up to get it.

## Before moving on
<!-- bite: a052f5d3-32a6-48e3-a120-ebb7b2fbf044 -->

You can tell an objective from a constraint, find the Pareto front from a table, and pick one design with weights or limits. **Next:** [[engineering-design-and-prototyping/23-engineering-drawings-and-dfma|23 — Engineering Drawings and DFMA]]. We've settled on a 10 mm bamboo shelf, so now we must tell a factory exactly how to make it.

## Related
<!-- bite: eee30841-ba84-421f-a565-2f5072e33255 -->

- [[engineering-design-and-prototyping/index|Engineering design and prototyping map]]
- [[operations-research/index|Operations Research]]: finding the best answer when there is one goal and many constraints.

## About this lesson
<!-- bite: 24ff4eea-47db-4db7-82f0-48ce5aaf117e -->

**Level:** Intermediate. **Covers:** objectives, constraints and design variables, dominance, the Pareto front, choosing with weights (the weighted-sum method) and with limits (the epsilon-constraint method), and optimisation joined to CAD and simulation.

**Where it sits:** in part 6 (detailed design).

**Source:** written from general engineering knowledge; the topic is on the official SSG 532 course outline, but not in the lecture notes. The shelf formulas assume typical values: bamboo at 700 kg/m³ with a stiffness (Young's modulus) of 10 GPa, MDF at 750 kg/m³ and 3 GPa, a 60 N load spread evenly, and a shelf resting on its two ends. The lamps, stands and other products are made up. Every number is checked by `scripts/diagrams/edp_optimisation_and_cam.py`.
