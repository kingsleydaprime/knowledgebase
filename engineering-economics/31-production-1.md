---
id: a0feeb75-3ae3-4bb1-a637-aeaba371c21d
---

# Production 1: The Production Function and Isoquants

**You can dig the same hole with one machine or with twenty men.**

## Before you start
<!-- bite: 76bf20df-2eea-431a-add5-6fad7270db84 -->

You should have read [[engineering-economics/29-demand-1|Demand 1]], so that you can read a graph with two axes.

By the end of this lesson you can:

1. say what production and a production function are;
2. tell the short run from the long run;
3. read an isoquant;
4. find the MRTS and say why it falls;
5. give the three properties of isoquants.

## What production is
<!-- bite: 98ac5c6b-dc43-4f55-b375-b441d7957fbe -->

A baker takes flour, an oven and his own hands, and out comes bread. A bus driver takes a bus, fuel and his time, and out comes a journey. Both of them are producing.

> **Production is the process of turning inputs into output.**

**Inputs** are what you put in: workers, machines, land, materials. **Output** is what comes out: goods, or services such as transport and banking.

The link between the two is called the **production function**. It's a rule that tells you how much output you get from each set of inputs. We can write it as:

$$Q = f(L, K)$$

Read it as "output depends on labour and capital". $Q$ is the output, $L$ is labour (workers) and $K$ is capital (machines and buildings). The $f$ just means "depends on".

> **A production function is the relationship between the quantities of inputs used and the maximum output they can produce.**

Why should an engineer care? Because the inputs decide the **cost**, and the cost decides what you can sell and at what price.

## Think of it like this
<!-- bite: 814428be-6452-4978-9b39-ecc358645796 -->

You have a big pot of beans to pick. You can do it alone in two hours, or call three cousins and finish in 30 minutes. The same beans, clean at the end. You exchanged time for people.

Every factory has this kind of choice: more of one thing, less of another, and the same output.

**Where the picture stops working.** With 20 cousins in the kitchen, nobody can move. You can't exchange forever, and [[engineering-economics/32-production-2|the next lesson]] shows what goes wrong.

## Terms used in production
<!-- bite: e11383d1-3a53-4915-a3ba-2d62dc034bb0 -->

1. **Labour**: This is the work of people.
2. **Capital**: Here, this is machines, tools and buildings, not money.
3. **Fixed input**: This is an input you can't change quickly, such as the size of the building.
4. **Variable input**: This is an input you can change quickly, such as the number of workers.
5. **Isoquant**: This is also known as an **equal-product curve**. It joins all the pairs of inputs that give the same output. *Iso* means equal, and *quant* is from quantity.
6. **MRTS**: This is short for **marginal rate of technical substitution**. It is how much of one input you can give up when you get one more of the other, with the same output.

## Short run and long run
<!-- bite: 90bcb350-0112-49e3-ab61-ffe14460772e -->

A restaurant is full every Friday. This Friday, it can call two extra waiters. But it can't build a second floor before Friday.

1. **The short run** is a period in which at least one input is fixed.
2. **The long run** is a period in which every input can change.

There's no number of days in the definition. For a woman selling roasted corn, the long run may be one week: she buys a second grill. For a power station, it may be ten years.

## Isoquants
<!-- bite: d9d3afbb-8c86-4c84-b415-3866f666f8b9 -->

Suppose that a workshop wants to make 20 chairs a day. It can use many machines and few workers, or the opposite. Here are the pairs that all give 20 chairs:

| Choice | Machines (X) | Workers (Y) |
| --- | --- | --- |
| A | 1 | 12 |
| B | 2 | 8 |
| C | 3 | 5 |
| D | 4 | 3 |
| E | 5 | 2 |

Put them on a graph and join them. That's an isoquant.

![Isoquant for 20 units of output with input X on the horizontal axis and input Y on the vertical axis: points A (1, 12), B (2, 8), C (3, 5), D (4, 3) and E (5, 2) joined by a curve that slopes down and is convex to the origin, with the drops in Y of 4, 3, 2 and 1 marked between neighbouring points](images/ee-isoquant.svg)

> **An isoquant is a curve that shows all the combinations of two inputs that produce the same level of output.**

Every point on it gives **20 chairs**. A curve further from the corner means more output, for example 40 chairs. Many isoquants on one graph make an **isoquant map**.

## The MRTS: how many workers does one machine replace?
<!-- bite: ee993866-a246-48e4-b809-10544bb54914 -->

Move from A to B. You bring in 1 more machine, and you can do without 4 workers. So here, one machine replaces 4 workers. That's the MRTS.

$$\text{MRTS} = -\frac{\text{change in Y}}{\text{change in X}}$$

> **The marginal rate of technical substitution is the rate at which one input can be replaced by another while the output stays the same.**

The number of workers falls, so the change in Y is negative. The minus sign in front turns the answer positive.

It is also the ratio of the marginal products of the two inputs:

$$\text{MRTS} = \frac{MP_X}{MP_Y}$$

The **marginal product (MP)** of an input is the extra output from one more unit of it. If a machine adds 8 chairs and a worker adds 2, then a machine does the work of 8 ÷ 2 = 4 workers.

## Worked example 1: walking down the isoquant
<!-- bite: 5d3711c2-2476-48e9-9a51-8442d2cac054 -->

**The question.** For the 20-chair isoquant, find the MRTS for each step from A to E.

**The formula.** $\text{MRTS} = -\dfrac{\text{change in Y}}{\text{change in X}}$

$$\begin{aligned}
\text{A to B} &= -\frac{8 - 12}{2 - 1} &&\text{subtract} \\
\text{A to B} &= -\frac{-4}{1} &&\text{divide} \\
\text{A to B} &= \mathbf{4}
\end{aligned}$$

$$\begin{aligned}
\text{B to C} &= -\frac{5 - 8}{3 - 2} &&\text{subtract} \\
\text{B to C} &= -\frac{-3}{1} &&\text{divide} \\
\text{B to C} &= \mathbf{3}
\end{aligned}$$

$$\begin{aligned}
\text{C to D} &= -\frac{3 - 5}{4 - 3} &&\text{subtract} \\
\text{C to D} &= -\frac{-2}{1} &&\text{divide} \\
\text{C to D} &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
\text{D to E} &= -\frac{2 - 3}{5 - 4} &&\text{subtract} \\
\text{D to E} &= -\frac{-1}{1} &&\text{divide} \\
\text{D to E} &= \mathbf{1}
\end{aligned}$$

4, 3, 2, 1. Each new machine replaces fewer workers than the one before.

## Why the MRTS falls
<!-- bite: ee849f32-9ddf-4017-b6ed-8af9bb4504a2 -->

The first machine does the heaviest work, so it can replace 4 people. The next one takes easier work. By the fifth machine, the only jobs left are the ones that need hands and eyes, such as checking and packing. Machines are bad at those, so one machine frees only one person.

This is called the **diminishing MRTS**, and it's the reason why the curve bends.

## Worked example 2: a steeper start
<!-- bite: 72c9aaa5-61d1-4e06-beb1-fa6cbbda5d5f -->

**The question.** An isoquant for 60 units passes through these points of (machines, workers): (2, 20), (3, 15), (4, 12), (5, 10), (6, 9). Find the MRTS of the first step and of the last one. Is it diminishing?

**The formula.** $\text{MRTS} = -\dfrac{\text{change in Y}}{\text{change in X}}$

$$\begin{aligned}
\text{First step} &= -\frac{15 - 20}{3 - 2} &&\text{subtract} \\
\text{First step} &= -\frac{-5}{1} &&\text{divide} \\
\text{First step} &= \mathbf{5}
\end{aligned}$$

$$\begin{aligned}
\text{Last step} &= -\frac{9 - 10}{6 - 5} &&\text{subtract} \\
\text{Last step} &= -\frac{-1}{1} &&\text{divide} \\
\text{Last step} &= \mathbf{1}
\end{aligned}$$

![A fresh isoquant for 60 units of output: combinations (2 machines, 20 workers), (3, 15), (4, 12), (5, 10) and (6, 9) joined by a convex curve, with successive drops in workers of 5, 3, 2 and 1 per extra machine giving diminishing MRTS of 5, 3, 2 and 1](images/ee-31-fresh-isoquant.svg)

It falls from **5** to **1**, with 3 and 2 between them. **Yes**, it's diminishing, and the curve bends towards the corner.

## Worked example 3: when the line is straight
<!-- bite: ed2b3710-322c-403a-83e8-d98263d162ce -->

**The question.** A farm can weed a field with these pairs of (machines, workers): (0, 10), (1, 8), (2, 6), (3, 4), (4, 2), (5, 0). Find the MRTS of the first and the last step. What does it tell you?

**The formula.** $\text{MRTS} = -\dfrac{\text{change in Y}}{\text{change in X}}$

$$\begin{aligned}
\text{First step} &= -\frac{8 - 10}{1 - 0} &&\text{subtract} \\
\text{First step} &= -\frac{-2}{1} &&\text{divide} \\
\text{First step} &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
\text{Last step} &= -\frac{0 - 2}{5 - 4} &&\text{subtract} \\
\text{Last step} &= -\frac{-2}{1} &&\text{divide} \\
\text{Last step} &= \mathbf{2}
\end{aligned}$$

![Perfect substitutes: an isoquant that is a straight line from 10 workers with no machines to 5 machines with no workers, slope minus 2, because one machine always replaces exactly 2 workers at a constant MRTS of 2](images/ee-31-straight-line.svg)

It's **2** all the way, so the line is straight. One machine always replaces two workers. Inputs like these are called **perfect substitutes**. The farm can even do the work with only machines or only workers.

## The three properties of isoquants
<!-- bite: bf1629b4-37d5-481d-a963-a688dfd0c61c -->

Exam questions ask for these with reasons:

1. **They slope down from left to right.** If you use more of one input, you need less of the other to make the same output.
2. **They never cross.** At the crossing point, one pair of inputs would give two different outputs, for example 20 chairs and 40 chairs. The same workers and the same machines can't do both.
3. **They are convex to the origin.** The **origin** is the corner where both axes are zero, and **convex** means bent towards it. The reason is the diminishing MRTS.

## Common pitfalls
<!-- bite: fb0c9316-666b-469f-9ae5-224130b8b963 -->

1. **Losing the minus sign.** The MRTS is a positive number.
2. **Turning it upside down.** When you ask how many workers one machine replaces, the workers go on top.
3. **Forgetting to divide by the change in X.** If you moved from 4 machines to 6, divide by 2.
4. **Saying the short run is "less than one year".** It's about the inputs, not the calendar.
5. **Drawing two isoquants that cross.** That's an easy mark to lose.
6. **Thinking that all points on an isoquant cost the same.** They give the same **output**. The cost depends on the wages and on the price of the machines.

## Limits: a factory has more than two inputs
<!-- bite: 8ea66133-a14e-4ebd-8da5-04d7fac00ef4 -->

1. A graph has only two axes, so we show two inputs and keep the rest fixed.
2. A table has steps. In a real isoquant, the MRTS changes smoothly between the points.
3. Some inputs can't replace each other at all. One bus needs one driver, and a second driver doesn't help.

## Check your understanding
<!-- bite: da17058f-2e5b-4afc-a259-e3bb6e2e58b0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="04020a92" -->
   A farm can hire extra labourers this season but cannot buy more land until next year. Which period is this, for the farm?

   - [x] The short run, because land is fixed
   - [ ] The long run, because labour can change
   - [ ] Neither, because farming is not production

   <details><summary>Answer</summary>

   The short run: at least one input (land) is fixed. In the long run all inputs can change.

   </details>

2. <!-- q: exact id="ab5e584f" answer="3" -->
   An isoquant for 50 units of output passes through (2 machines, 15 workers) and (3 machines, 12 workers). What is the MRTS of machines for workers between these two points?

   <details><summary>Answer</summary>

   MRTS = −ΔY/ΔX = −(12 − 15)/(3 − 2) = 3. One more machine replaces 3 workers while output stays at 50.

   </details>

3. <!-- q: mcq id="35ed42ba" -->
   Why are isoquants convex to the origin?

   - [ ] Because output rises along them
   - [x] Because the MRTS diminishes
   - [ ] Because inputs are perfect substitutes
   - [ ] Because two isoquants never cross

   <details><summary>Answer</summary>

   Because the MRTS diminishes: each extra unit of X replaces less Y than the one before, so the curve flattens out.

   </details>

4. <!-- q: mcq id="0ea93ea5" -->
   Along an isoquant, the MRTS stays at exactly 2 everywhere. What does that tell you about the two inputs?

   - [ ] They cannot be substituted at all
   - [x] They are perfect substitutes, and the isoquant is a straight line
   - [ ] The firm is in the long run
   - [ ] Output is rising along the isoquant

   <details><summary>Answer</summary>

   They are perfect substitutes: one unit of X always replaces 2 of Y, so the isoquant is a straight line.

   </details>

5. <!-- q: gap id="ee1fb520" answers="marginal products|marginal product" -->
   Fill in the gap. The MRTS equals the slope of the isoquant, and it also equals the ratio of the ___ of the two inputs.

   <details><summary>Answer</summary>

   Marginal products: $\text{MRTS} = \text{MP}_X / \text{MP}_Y$.

   </details>

6. <!-- q: open id="d1031a06" -->
   Why can two isoquants never cross?

   <details><summary>Answer</summary>

   Each isoquant shows one level of output. If two crossed, the crossing point would be one combination of inputs giving two different outputs at the same time, which is impossible with the same technology.

   </details>

## Check your understanding: worked problems
<!-- bite: 3c49597c-895c-4cad-a166-08dcaf3c7bef -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="67f2b434" answer="2" -->
   An isoquant passes through $(4 \text{ machines}, 18 \text{ workers})$ and $(6 \text{ machines}, 14 \text{ workers})$. What is the MRTS of machines for workers between these points?

   <details><summary>Answer</summary>

   $MRTS = -\frac{\Delta Y}{\Delta X} = -\frac{14-18}{6-4} = \frac{4}{2} = \mathbf{2}$ workers per machine.

   </details>

2. <!-- q: mcq id="e9c0b054" -->
   Along an isoquant, MRTS falls from 6 to 3 to 1 as machines replace workers. What shape is the isoquant?

   - [ ] A straight line
   - [x] Convex to the origin, because MRTS diminishes
   - [ ] Concave to the origin
   - [ ] Vertical

   <details><summary>Answer</summary>

   Convex to the origin. Diminishing MRTS, each extra machine replaces fewer workers, flattens the curve as $X$ grows.

   </details>

3. <!-- q: mcq id="e381e01d" -->
   A bakery can hire extra bakers this week but cannot enlarge its oven room for a year. For decisions about bakers this week, which run is it in?

   - [ ] The long run, because bakers can change
   - [x] The short run, because the oven room (a fixed input) cannot change
   - [ ] Neither run, bakeries are not production

   <details><summary>Answer</summary>

   The short run: at least one input (the oven room) is fixed, even though labour can vary. The long run requires *all* inputs changeable.

   </details>

## Before moving on
<!-- bite: 5257d480-9eae-434c-b47c-2fec3e8e7c4b -->

You can read an isoquant and say how many workers a machine replaces. If you can explain why the fifth machine replaces fewer people than the first, move on.

**Next:** [[engineering-economics/32-production-2|Production 2]]. Here we changed two inputs together. What if the kitchen stays the same, and you only keep adding cooks?

## Related
<!-- bite: 57d73d0e-ab14-430f-bb30-d8ee3d15ee32 -->

- [[engineering-economics/02-cost-concepts-1|Cost Concepts 1]]: fixed and variable, in money.
- [[engineering-economics/42-input-markets-and-general-equilibrium|Input Markets and General Equilibrium]]: how many workers to employ, and at what wage.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: bcb1324b-e169-408b-9c74-d4af2e5048c1 -->

Part 1 of 2 on production.

**Level:** Beginner.

**Covers:** production, the production function, the short and the long run, isoquants, the MRTS and the properties of isoquants, with three worked examples.

**Source:** the author's own GEG 501 note, sections 11 and 14.4. The amounts are made-up numbers.
