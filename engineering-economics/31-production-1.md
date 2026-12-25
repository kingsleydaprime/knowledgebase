---
id: a0feeb75-3ae3-4bb1-a637-aeaba371c21d
---

# Production 1: The Production Function and Isoquants

**Production is turning inputs into output.**

## Before you start
<!-- bite: 76bf20df-2eea-431a-add5-6fad7270db84 -->

You should know demand from [[engineering-economics/29-demand-1|Demand 1]] and the cost concepts from [[engineering-economics/02-cost-concepts-1|Cost Concepts 1]].

After this lesson you will be able to:

1. define production and the production function, and explain why production links back to cost;
2. tell the short run from the long run;
3. read an isoquant, calculate the marginal rate of technical substitution (MRTS), and state the three properties of isoquants.

## What production is
<!-- bite: 98ac5c6b-dc43-4f55-b375-b441d7957fbe -->

How do ovens, bakers and flour become loaves, and what stops the 10th baker helping? Production includes services such as transport and banking, not only making physical goods.

The **production function** is the relationship between inputs and output: put in this much labour, machinery and material, get out this much product. We study it by holding some inputs fixed and varying others.

Its importance: it links cost to the amount of output. Costs govern the supply of a product, and supply with demand decides price. That is why this topic connects back to the cost concepts in [[engineering-economics/02-cost-concepts-1|lesson 02]].

## Think of it like this
<!-- bite: 814428be-6452-4978-9b39-ecc358645796 -->

A cake recipe is a production function in miniature: flour, eggs and oven time go in, a cake comes out, and doubling every ingredient doubles the cake — but doubling only the eggs ruins it. Firms face the same mapping at scale: output is determined by the input bundle, and the interesting questions are what happens when one ingredient changes (next lesson) or all of them do.

**Where the analogy stops working.** A recipe is fixed; firms substitute — more machines, fewer bakers for the same loaves. Those substitution possibilities, drawn as isoquants below, are exactly what a single recipe cannot show.

## Terms used in production
<!-- bite: e11383d1-3a53-4915-a3ba-2d62dc034bb0 -->

1. **Production**: This is turning inputs into output, including services such as transport and banking, not only physical goods.
2. **Production function**: This is the relationship between inputs used and output obtained, studied by holding some inputs fixed and varying others.
3. **Short run**: This is the period where at least one input (land, building) is fixed and others can change.
4. **Long run**: This is the period where all inputs can change.
5. **Isoquant**: This is also called an equal-product curve. It shows all combinations of two inputs producing the same output level.
6. **Marginal rate of technical substitution (MRTS)**: This is the rate one input replaces another at the margin with output unchanged: $MRTS_{XY} = -\frac{\Delta Y}{\Delta X} = \frac{MP_X}{MP_Y}$.

## Short run and long run
<!-- bite: 90bcb350-0112-49e3-ab61-ffe14460772e -->

How many inputs can change depends on how much time you have.

- **Short run:** at least one input (such as the building or land) is fixed. A bakery can hire more bakers this week, but it can't build a bigger oven room by Friday.
- **Long run:** all inputs can change. Given a year, the bakery can build that room.

[[engineering-economics/32-production-2|Lesson 32]] uses both: the law of variable proportions is a short-run idea (one input changes), and returns to scale is a long-run idea (all inputs change).

## Isoquants (equal-product curves)
<!-- bite: d9d3afbb-8c86-4c84-b415-3866f666f8b9 -->

An **isoquant** shows all the combinations of two inputs that produce the **same level of output**. It is like an indifference curve, except that output can be measured exactly.

**Example** for 20 units of output:

| Combination | Units of X | Units of Y |
| --- | --- | --- |
| A | 1 | 12 |
| B | 2 | 8 |
| C | 3 | 5 |
| D | 4 | 3 |
| E | 5 | 2 |

Think of X as machines and Y as workers. You can make 20 units with 1 machine and 12 workers, or 5 machines and 2 workers, or anything between.

## Worked example 1: reading the 20-unit isoquant
<!-- bite: 5d3711c2-2476-48e9-9a51-8442d2cac054 -->

**Formula.** $MRTS = -\frac{\Delta Y}{\Delta X}$ between neighbouring combinations.

**Knowns:** combinations A–E in the table at $Q = 20$. **Want:** each step's MRTS $=?$

**Put in the values:** A→B: $-\frac{8-12}{2-1} = \mathbf{4}$ workers per machine; B→C: $-\frac{5-8}{3-2} = \mathbf{3}$; C→D: $-\frac{3-5}{4-3} = \mathbf{2}$; D→E: $-\frac{2-3}{5-4} = \mathbf{1}$. The swaps shrink $4,3,2,1$ — MRTS diminishing along the curve drawn next.

## Drawing the isoquant
<!-- bite: 651641ac-0b0b-4bba-af12-c417e9b42fa8 -->

Plotting the five combinations gives a curve that slopes down and bends in towards the origin.

![Isoquant for 20 units of output with input X on the horizontal axis and input Y on the vertical axis: points A (1, 12), B (2, 8), C (3, 5), D (4, 3) and E (5, 2) joined by a curve that slopes down and is convex to the origin, with the drops in Y of 4, 3, 2 and 1 marked between neighbouring points](images/ee-isoquant.svg)

Look at the drops in Y between neighbouring points: 4, then 3, then 2, then 1. Each extra unit of X replaces less Y than the one before. That shrinking swap has a name.

## Worked example 2: a fresh isoquant, diminishing swaps
<!-- bite: 72c9aaa5-61d1-4e06-beb1-fa6cbbda5d5f -->

**Formula.** $MRTS = -\frac{\Delta Y}{\Delta X}$ step by step along the curve.

**Knowns:** an isoquant for $Q = 60$ through $(2,20)$, $(3,15)$, $(4,12)$, $(5,10)$, $(6,9)$ in (machines, workers). **Want:** each MRTS $=?$

**Put in the values:** drops in workers per extra machine: $20-15 = \mathbf{5}$, $15-12 = \mathbf{3}$, $12-10 = \mathbf{2}$, $10-9 = \mathbf{1}$. MRTS falls $5,3,2,1$ — diminishing, so this isoquant also bends convex to the origin, for a different output level than worked example 1's.

![A fresh isoquant for 60 units of output: combinations (2 machines, 20 workers), (3, 15), (4, 12), (5, 10) and (6, 9) joined by a convex curve, with successive drops in workers of 5, 3, 2 and 1 per extra machine giving diminishing MRTS of 5, 3, 2 and 1](images/ee-31-fresh-isoquant.svg)

## Marginal rate of technical substitution (MRTS)
<!-- bite: ee993866-a246-48e4-b809-10544bb54914 -->

The **MRTS** is the rate at which one input can replace another at the margin while output stays the same. From the table above, moving from combination A to B swaps 4 units of Y for 1 unit of X, so MRTS = 4. Then it falls to 3, 2 and 1.

It is the amount of Y given up per unit of X gained, which also equals the ratio of the two inputs' marginal products:

$$MRTS_{XY} = -\frac{\Delta Y}{\Delta X} = \frac{MP_X}{MP_Y}$$

The MRTS equals the slope of the isoquant (ignoring the minus sign), and equals the ratio of the marginal products of the two inputs. It **diminishes** as you substitute more X for Y.

The slower it falls, the easier it is to substitute the inputs. If it stays constant, the inputs are perfect substitutes (the isoquant is a straight line).

## Worked example 3: perfect substitutes, the straight-line case
<!-- bite: ed2b3710-322c-403a-83e8-d98263d162ce -->

**Formula.** Constant MRTS $\Rightarrow$ straight-line isoquant: $Y = 10 - 2X$ here.

**Knowns:** combinations $(0,10)$, $(1,8)$, $(2,6)$, $(3,4)$, $(4,2)$, $(5,0)$ in (machines, workers), all giving the same output. **Want:** each MRTS $=?$

**Put in the values:** every step drops workers by $8-10$ in magnitude $2$ per machine: MRTS $= -\frac{-2}{1} = \mathbf{2}$ at every step — never diminishing. The inputs are perfect substitutes at a constant 2-for-1 rate, and the isoquant is the straight line below, the limiting case the MRTS bite names.

![Perfect substitutes: an isoquant that is a straight line from 10 workers with no machines to 5 machines with no workers, slope minus 2, because one machine always replaces exactly 2 workers at a constant MRTS of 2](images/ee-31-straight-line.svg)

## Properties of isoquants
<!-- bite: bf1629b4-37d5-481d-a963-a688dfd0c61c -->

1. **They slope downward from left to right.** To keep output the same, more of one input means less of the other.
2. **Two isoquants never cross.** Each one is a different output level. If they crossed, one combination of inputs would give two different outputs at once.
3. **They are convex to the origin,** because MRTS diminishes.

A curve further from the origin is a higher output, since it uses more of both inputs.

Isoquants change two inputs while output stays put. Next lesson does the opposite: change one input and watch what happens to output.

## Common pitfalls
<!-- bite: fb0c9316-666b-469f-9ae5-224130b8b963 -->

1. **Reading MRTS as output gained.** MRTS $= -\Delta Y/\Delta X$ measures workers *given up* per machine gained at constant output (worked examples 1–2). Output does not change along an isoquant.
2. **Dropping the minus sign, then misreading direction.** $\Delta Y$ is negative as $X$ rises; MRTS is reported positive. Keep the sign in the working, drop it only for the named rate.
3. **Forgetting MRTS must diminish for a normal curved isoquant.** Constant MRTS is the perfect-substitutes straight line (worked example 3), not the typical case — convexity comes from diminishing MRTS.
## Common pitfalls continued: curves and runs
<!-- bite: 1ee35705-82b9-436c-b43f-278a80eb93fb -->

4. **Calling every fixed-input situation the short run by calendar.** Short/long run is about *which inputs can change*, not months on a clock. A firm that can alter every input next week is long-run for that decision.
5. **Letting isoquants cross in your drawing.** Crossed isoquants claim one input bundle gives two outputs (property 2). If yours cross, you plotted two different technologies or made an arithmetic slip.
6. **Confusing isoquant distance with efficiency.** Further from the origin means more output from more inputs — not necessarily cheaper. Cost enters only when input prices do (later lessons).

## Limits: two inputs at a time
<!-- bite: 8ea66133-a14e-4ebd-8da5-04d7fac00ef4 -->

- **Two-input isoquants are a slice, not the factory.** Real production combines many inputs; the diagram holds all others fixed. Conclusions about substitutability are local to that slice.
- **MRTS from tables is interval arithmetic.** Worked examples 1–2 compute average swaps between listed points; the true marginal rate varies continuously along the curve between them.
- **Perfect substitutes are a limiting fiction.** Constant MRTS (worked example 3) usefully bounds the curved cases; no real machine-worker pair swaps at one rate forever.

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

Work each one out on paper first, then type your answer.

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

   Convex to the origin. Diminishing MRTS — each extra machine replaces fewer workers — flattens the curve as $X$ grows (worked example 2).

   </details>

3. <!-- q: mcq id="e381e01d" -->
   A bakery can hire extra bakers this week but cannot enlarge its oven room for a year. For decisions about bakers this week, which run is it in?

   - [ ] The long run, because bakers can change
   - [x] The short run, because the oven room (a fixed input) cannot change
   - [ ] Neither run — bakeries are not production

   <details><summary>Answer</summary>

   The short run: at least one input (the oven room) is fixed, even though labour can vary. The long run requires *all* inputs changeable.

   </details>

## Before moving on
<!-- bite: 5257d480-9eae-434c-b47c-2fec3e8e7c4b -->

You can define production and the production function, tell the short run from the long run, read an isoquant, work out the MRTS and give the properties of isoquants. **Next:** [[engineering-economics/32-production-2|Production 2]]: diminishing returns and returns to scale.

## Related
<!-- bite: 57d73d0e-ab14-430f-bb30-d8ee3d15ee32 -->

- Previous: [[engineering-economics/30-demand-2|30 — Demand 2]] — elasticity, the buyer-side responsiveness production costs must meet.
- [[engineering-economics/index|Engineering economics map]]

## About this lesson
<!-- bite: bcb1324b-e169-408b-9c74-d4af2e5048c1 -->

**Level:** Beginner. **Covers:** production and the production function, short/long run, isoquants, MRTS and isoquant properties, in three worked examples (a 20-unit isoquant with MRTS 4-3-2-1 read step by step, a fresh 60-unit isoquant charted with diminishing swaps, and the perfect-substitutes straight line), with pitfalls and limits bites and a worked-problems quiz.

**Where it sits:** part 1 of 2 on production.

**Source:** the author's own GEG 501 note, sections 11 and 14.4. The isoquant picture comes from `scripts/diagrams/engineering_economics.py`.
