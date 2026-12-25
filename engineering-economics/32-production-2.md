---
id: fd36a509-b9fd-450f-9573-08507d33deb9
---

# Production 2: Diminishing Returns and Returns to Scale

**In a small kitchen, the eighth cook makes less food come out, not more.**

## Before you start
<!-- bite: 7e99bbcb-1632-43d3-9aa3-ed2c33b5a9e0 -->

You should know the short run and the long run from [[engineering-economics/31-production-1|Production 1]], and average and marginal cost from [[engineering-economics/03-cost-concepts-2|Cost Concepts 2]].

By the end of this lesson you can:

1. find the total, the average and the marginal product;
2. state the law of variable proportions and its three stages;
3. say why a sensible firm stays in stage 2;
4. use the link between marginal and average;
5. tell the three kinds of returns to scale apart.

## What diminishing returns are
<!-- bite: 3d316d0b-e5d3-417f-9bff-e2603dfb5e0a -->

A buka has one stove. One cook does everything alone, and she's slow. A second cook arrives: one chops and the other fries. Wonderful! With a third and a fourth, each does one job, and food flies out.

But there's still one stove. The sixth cook waits for her turn. The seventh only washes a spoon. And the eighth stands in everybody's way, so **less** food comes out.

Nobody is lazy. There are just too many hands for one stove.

> **The law of variable proportions states that as more and more units of one input are added to a fixed quantity of other inputs, the extra output from each added unit will eventually fall.**

It has another name: the **law of diminishing returns**. **Diminishing** means becoming smaller. Here, the cooks are the variable input, and the stove is the fixed one.

## Think of it like this
<!-- bite: 7bc9a5e0-7184-46dd-8d9c-876c7882e7b6 -->

Three people push a car that won't start. It moves. Ten people push it, and it moves faster. But 30 people? There's no space at the back. Most of them are only touching each other's shoulders.

**Where the picture stops working.** The extra people at the car do no harm. In a kitchen or a factory, they do: they block the others.

## Terms used in diminishing returns
<!-- bite: e0fd2e44-3817-4394-988f-f4f2f321bed1 -->

1. **Total product (TP)**: This is all the output, from all the workers together.
2. **Average product (AP)**: This is the output for each worker. $AP = TP \div L$, where $L$ is the number of workers.
3. **Marginal product (MP)**: This is the extra output when you add one more worker.
4. **Returns to scale**: This is what happens to the output when **all** the inputs grow together.

## Worked example 1: the buka with one stove
<!-- bite: 9f9add5e-e403-4044-97f8-b325d1e8e647 -->

**The question.** A buka has one stove. This is the number of meals it makes in a day:

| Cooks | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Meals (TP) | 9 | 32 | 63 | 96 | 125 | 144 | 147 | 128 |

Find the average product and the marginal product for each number of cooks.

**The formulas.** $AP = \dfrac{TP}{L}$ and $MP = TP(L) - TP(L - 1)$

For 5 cooks:

$$\begin{aligned}
AP &= \frac{TP}{L} &&\text{put the values in} \\
AP &= \frac{125}{5} &&\text{divide} \\
AP &= \mathbf{25}
\end{aligned}$$

$$\begin{aligned}
MP &= TP(5) - TP(4) &&\text{put the values in} \\
MP &= 125 - 96 &&\text{subtract} \\
MP &= \mathbf{29}
\end{aligned}$$

Do the same for the others:

| Cooks | TP | AP | MP |
| --- | --- | --- | --- |
| 1 | 9 | 9 | 9 |
| 2 | 32 | 16 | 23 |
| 3 | 63 | 21 | 31 |
| 4 | 96 | 24 | **33** |
| 5 | 125 | **25** | 29 |
| 6 | 144 | 24 | 19 |
| 7 | **147** | 21 | 3 |
| 8 | 128 | 16 | −19 |

![Meals a day for 1 to 8 cooks with one stove. The total rises to 147 meals at 7 cooks and falls to 128 at 8 cooks](images/ees-32-kitchen.svg)

Three things to see:

1. The MP is highest at **4 cooks**. From the fifth one, each cook adds less.
2. The AP is highest at **5 cooks**.
3. The TP is highest at **7 cooks**. The eighth takes away 19 meals.

## The three stages
<!-- bite: 76571ef2-d8d2-4965-b1bb-1a9be7832987 -->

| Stage | Where it is | What happens | In the buka |
| --- | --- | --- | --- |
| **1. Increasing returns** | until the AP is highest | the AP is still rising | 1 to 5 cooks |
| **2. Diminishing returns** | until the TP is highest | the TP rises more and more slowly, and the MP falls but is still above zero | 5 to 7 cooks |
| **3. Negative returns** | after that | the TP falls, and the MP is below zero | the 8th cook |

![Total, average and marginal product against units of the variable input for TP equals 10 L squared minus L cubed: the top panel shows total product rising steeply, flattening and peaking near L equals 6.7 before falling; the bottom panel shows marginal product rising then falling through zero at L equals 6.7, and average product peaking at L equals 5 where marginal product crosses it; dashed lines at L equals 5 and L equals 6.7 divide stages 1, 2 and 3](images/ee-variable-proportions.svg)

The graph has two parts, one above the other. The top is the total. The bottom is the average and the marginal. The dashed lines separate the stages.

The law has **assumptions**: the technology stays the same, at least one input is fixed, and you can combine the inputs in different proportions.

## Why a firm stays in stage 2
<!-- bite: 7ece58e3-8da2-454c-908d-27fe8443199a -->

1. In **stage 1**, every cook you add raises the average. The stove isn't busy enough. Why would you stop there?
2. In **stage 3**, you pay a cook to reduce your food. Send her on leave, with love.
3. So the choice is in **stage 2**. Exactly where depends on the wage and on the price of a meal.

[[engineering-economics/42-input-markets-and-general-equilibrium|Lesson 42]] finds the exact number of workers.

## Worked example 2: trouble from the first worker
<!-- bite: e093b20e-81f4-411b-831f-2f4484808c8e -->

**The question.** In a small workshop, the total product is $TP = 12L - L^2$, where $L$ is the number of workers. Find the TP for 1 to 6 workers and the marginal product of each. When do diminishing returns begin?

**The formula.** Put each $L$ in $TP = 12L - L^2$, then $MP = TP(L) - TP(L - 1)$

For 2 workers:

$$\begin{aligned}
TP(2) &= 12L - L^2 &&\text{put the value in} \\
TP(2) &= 12 \times 2 - 2^2 &&\text{multiply} \\
TP(2) &= 24 - 4 &&\text{subtract} \\
TP(2) &= 20
\end{aligned}$$

| Workers | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| TP | 11 | 20 | 27 | 32 | 35 | 36 |
| MP | 11 | 9 | 7 | 5 | 3 | 1 |

![Marginal product of each worker when total product is 12L minus L squared: marginal products of 11, 9, 7, 5, 3 and 1 units for workers 1 to 6, falling from the very first worker because this production function is already in diminishing returns](images/ee-32-mp-bars.svg)

The MP falls from **the very first worker**. So don't expect every table to rise first, as in the buka.

## The marginal pulls the average
<!-- bite: 427c83c8-7e06-49ce-ab67-7824d6cd826a -->

Your CGPA is 3.50. This semester you get 4.20. What happens to your CGPA? It rises. If you get 2.90, it falls. The new score pulls the average towards itself.

The same rule is true for products and for costs:

1. If the **MP is above the AP**, the AP rises. If it's below, the AP falls.
2. So the MP crosses the AP exactly where the AP is **highest**.
3. If the **MC is below the AC**, the AC falls. If it's above, the AC rises.
4. So the MC crosses the AC exactly where the AC is **lowest**.
5. When the TP is at its **maximum**, the MP is **zero**.

![The average cost curve falls and then rises like the letter U. The marginal cost line crosses it at its lowest point](images/ees-32-u.svg)

Look at how the average cost first falls and then rises, like the letter U. It falls because the rent is shared by more units. It rises because the workers begin to crowd each other. The bottom of the U is the cheapest output for this factory.

## Worked example 3: one cheap unit
<!-- bite: ea7b2a5f-6d5f-4553-8174-eae79b96e8c9 -->

**The question.** A firm makes 100 units at an average cost of ₦50. The 101st unit costs ₦35 to make. What is the new average cost?

**The formula.** $AC = \dfrac{\text{old total cost} + MC}{\text{new output}}$

**What we know:** the old total cost is 100 × 50 = ₦5,000, and $MC$ = ₦35. **What we want:** the new $AC$ = ?

$$\begin{aligned}
AC &= \frac{\text{old total} + MC}{\text{new output}} &&\text{put the values in} \\
AC &= \frac{5{,}000 + 35}{101} &&\text{add} \\
AC &= \frac{5{,}035}{101} &&\text{divide} \\
AC &= \mathbf{49.85}
\end{aligned}$$

It fell from ₦50 to **₦49.85**. One cheap unit pulled the average down a little, just as one good result pulls up your CGPA a little.

## Returns to scale
<!-- bite: d8f15c13-992b-4924-b751-7d0c84f26625 -->

So far, only the cooks changed. What if you open a kitchen twice as big, with two stoves and twice the cooks? Now **all** the inputs grow, so this is the long run.

> **Returns to scale describe how output changes when all inputs are increased in the same proportion.**

If you double everything:

1. **Constant returns:** the output also doubles.
2. **Increasing returns:** the output more than doubles. Big machines and workers with one special job each help.
3. **Decreasing returns:** the output doesn't double. The firm is too big to control, and messages get lost.

## Worked example 4: three factories double everything
<!-- bite: 5d64e252-dd72-4a2e-b74d-eb18ab58f60f -->

**The question.** Three factories each make 1,000 units. Each one doubles all its inputs. Now A makes 2,000, B makes 2,600 and C makes 1,300. What are the returns to scale of each?

**The formula.** $\text{Growth of output} = \dfrac{\text{new output}}{\text{old output}}$, compared with 2, because the inputs were multiplied by 2.

$$\begin{aligned}
\text{Factory A} &= \frac{2{,}000}{1{,}000} &&\text{divide} \\
\text{Factory A} &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
\text{Factory B} &= \frac{2{,}600}{1{,}000} &&\text{divide} \\
\text{Factory B} &= \mathbf{2.6}
\end{aligned}$$

$$\begin{aligned}
\text{Factory C} &= \frac{1{,}300}{1{,}000} &&\text{divide} \\
\text{Factory C} &= \mathbf{1.3}
\end{aligned}$$

![Returns to scale from a base output of 1,000 units when all inputs double: constant returns give 2,000 units, increasing returns give 2,600 units, and decreasing returns give only 1,300 units](images/ee-32-scale-bars.svg)

A has **constant** returns, B has **increasing** returns, and C has **decreasing** returns. Factory C should think twice before growing again.

## Diminishing returns or decreasing returns?
<!-- bite: 632ec012-22f4-4d9c-92f2-74c1d91d2c64 -->

They sound alike, and examiners know it.

| | Diminishing returns | Decreasing returns to scale |
| --- | --- | --- |
| What grows | one input | all the inputs |
| Which run | the short run | the long run |
| Example | more cooks, one stove | two full kitchens |

## Common pitfalls
<!-- bite: 18edd450-d556-447f-b417-2265da7f1ca9 -->

1. **Dividing the TP by the number of stoves.** The AP uses the **variable** input, the workers.
2. **Reading the MP of 7 cooks as 147.** That's the total. The seventh cook added 3.
3. **Saying that diminishing returns means the TP falls.** The TP still rises in stage 2, only more slowly.
4. **Ending stage 1 where the MP is highest.** It ends where the **AP** is highest.
5. **Using "diminishing returns" when all the inputs changed.** That's returns to scale.
6. **Thinking that the AC falls only when the MC falls.** The MC may already be rising. The AC falls as long as the MC is **below** it.

## Limits: fixed today isn't fixed forever
<!-- bite: f5ad5c63-672a-4224-bf57-1a1a0a69bc38 -->

1. **Buy a second stove, and the table changes.** Every number in worked example 1 is for one stove only.
2. **A new technology moves everything.** The law assumes that the method stays the same.
3. **It doesn't tell you when.** It only says that the extra output will fall **eventually**.
4. **Workers are not identical.** The law treats each cook as equally good.

## Check your understanding
<!-- bite: 8cfe7353-a4a4-4c79-901d-2f2382b3e915 -->

Try each one before you open the answer.

1. <!-- q: exact id="b67854ab" answer="22" -->
   A workshop's total product is 40 units with 3 workers and 62 units with 4 workers. What is the marginal product of the 4th worker?

   <details><summary>Answer</summary>

   MP = TP(4) − TP(3) = 62 − 40 = 22 units.

   </details>

2. <!-- q: exact id="950e5b98" answer="15.5" -->
   A workshop's total product is 62 units with 4 workers. What is the average product?

   <details><summary>Answer</summary>

   AP = TP ÷ workers = 62 ÷ 4 = 15.5 units per worker.

   </details>

3. <!-- q: mcq id="57a3ce7e" -->
   A firm's total product is at its maximum. What is the marginal product at that point?

   - [ ] At its maximum
   - [ ] Equal to average product
   - [x] Zero
   - [ ] Negative

   <details><summary>Answer</summary>

   Zero. TP stops rising when the extra unit adds nothing, so MP = 0 at the top of TP. After that MP is negative (stage 3).

   </details>

4. <!-- q: mcq id="c8fcd477" -->
   A firm's marginal cost is below its average cost. What is happening to average cost?

   - [x] It is falling
   - [ ] It is rising
   - [ ] It is at its minimum
   - [ ] It is constant

   <details><summary>Answer</summary>

   It is falling. The marginal pulls the average towards it, and MC cuts AC at AC's minimum.

   </details>

5. <!-- q: mcq id="642a4ffd" -->
   A factory doubles all its inputs (workers, machines, floor space and materials) and its output rises from 1,000 to 2,600 units. What does it show?

   - [ ] Constant returns to scale
   - [x] Increasing returns to scale
   - [ ] Decreasing returns to scale
   - [ ] Diminishing returns to a variable input

   <details><summary>Answer</summary>

   Increasing returns to scale: doubling all inputs more than doubled output. (Diminishing returns is about changing one input only.)

   </details>

6. <!-- q: open id="a4a0a764" -->
   Why does a rational producer operate in stage 2 of the law of variable proportions?

   <details><summary>Answer</summary>

   In stage 1 the average product is still rising, so the fixed input is not being used well and adding more of the variable input raises output per unit; the producer should keep adding. In stage 3 the marginal product is negative, so adding more of the variable input actually reduces total output. So the producer works in stage 2, where total product still rises but at a decreasing rate, and both marginal and average product are positive and falling.

   </details>

## Check your understanding: worked problems
<!-- bite: df45ed40-2a4f-4fc7-b674-a83b1b71b594 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="d6e9ee21" answer="25" -->
   A bakery's total product is 120 loaves with 5 bakers and 145 loaves with 6 bakers. What is the marginal product of the 6th baker?

   <details><summary>Answer</summary>

   $MP = TP(6) - TP(5) = 145 - 120 = \mathbf{25}$ loaves.

   </details>

2. <!-- q: exact id="538a2b60" answer="16" -->
   A workshop's total product is 96 units with 6 workers. What is the average product per worker?

   <details><summary>Answer</summary>

   $AP = \frac{96}{6} = \mathbf{16}$ units per worker.

   </details>

3. <!-- q: mcq id="19fba38b" -->
   A factory triples all its inputs (workers, machines, floor space and materials) and output rises from 1,000 to 2,400 units. What does it show?

   - [ ] Constant returns to scale
   - [ ] Increasing returns to scale
   - [x] Decreasing returns to scale
   - [ ] Diminishing returns to a variable input

   <details><summary>Answer</summary>

   Decreasing returns to scale: inputs ×3 but output only ×2.4, less than proportional. (All inputs moved together, so this is returns to scale, not diminishing returns to one input.)

   </details>

## Before moving on
<!-- bite: 1f1cc88a-0d14-43dc-9256-44cd8d6a176d -->

You can find the TP, the AP and the MP, name the three stages, and tell the two kinds of "returns" apart. If you can explain the eighth cook to your aunt who owns a buka, move on.

**Next:** [[engineering-economics/33-supply-and-market-equilibrium|Supply and Market Equilibrium]]. The buyers want a low price, and the sellers want a high one. They've never held a meeting. So who decides the price of tomatoes?

## Related
<!-- bite: a8e41dfc-690f-4f3f-8a5f-6ed7a33b4586 -->

- [[engineering-economics/31-production-1|Production 1]]: isoquants, and the short and the long run.
- [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]]: economies of scale.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 59542d8e-4f1c-47c7-929c-c739f70e0648 -->

Part 2 of 2 on production.

**Level:** Beginner.

**Covers:** total, average and marginal product, the law of variable proportions and its three stages, the link between marginal and average, and returns to scale, with four worked examples.

**Source:** the author's own GEG 501 note, sections 11 and 14.4. The table of the buka comes from $TP = 10L^2 - L^3$, and was made for this lesson.
