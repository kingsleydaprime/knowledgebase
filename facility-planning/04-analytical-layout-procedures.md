---
id: 8a717be4-41e2-47f6-83fe-001de89d5144
---

# Analytical Layout Procedures

**You can find a good layout with a pencil and a table, long before anybody moves a machine.**

## Before you start
<!-- bite: 462f641b-779f-4888-9533-225448296d12 -->

- You can find the mark $Z = \sum f\,d$ of a plan: [[facility-planning/02-facility-layout|Facility Layout]].
- You know what a unit load and a trip are: [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

**After this lesson you will be able to:**

1. Make a from-to chart from the routes of the products.
2. Make a relationship chart for the things that you can't count in trips.
3. Follow the steps of Systematic Layout Planning.
4. Improve a plan by swapping two departments, and say why that may stop too early.

## What an analytical layout procedure is
<!-- bite: c138f974-264c-4b58-adcc-3ff17c62f47c -->

Last time we left with a problem: ten departments and ten places give 3,628,800 plans. If you look at one every second, day and night, you need six weeks. So we need a method that walks straight towards a good plan.

> **An analytical layout procedure is a step-by-step method that uses data on the flow and the closeness of departments to build, compare and improve layouts.**

"Analytical" only means that you take the problem apart and work with numbers. You don't say "I feel the iron should be here". You say "80 trolleys a day go from sewing to ironing, so these two must be neighbours."

Every procedure asks the same three things. Who needs whom? Which plan follows from that? Can one small change make it better?

![Three boxes in a row: who needs whom, draw a plan, make it better. An arrow leads from the last one back to itself.](images/ana-three.svg)

## Think of it like this
<!-- bite: 9bc1ebb3-5433-43d4-b447-f8da908f9fc3 -->

You must seat 60 people at a wedding. You know that Aunty Bisi talks to her sister all evening, so they sit together. Two uncles haven't spoken since 2009, so they sit far apart. The old people sit near the door, and nobody sits beside the loudspeaker.

You don't try all the ways to seat 60 people. You begin with the pairs that matter most, and then you swap a few chairs.

Where it stops matching: guests are all the same size. Departments aren't, and a big one may not fit where you want it.

## The from-to chart: who sends how much to whom
<!-- bite: 015cef15-50ce-47b7-ace7-50791d046e0f -->

Begin with the **route** of each product: the departments that it visits, in order. Then make a table with a row and a column for each department. In the box in row A and column B write the loads that go from A to B. That is the **from-to chart**.

Read it like this: go in at the left ("from"), and come out at the top ("to"). The box from A to B isn't the same as the box from B to A.

One warning. Count in the **same unit load** everywhere. Ten trolleys and ten single buttons aren't both "10".

![A small from-to chart. A finger goes in at row B and up to column C, where 90 stands.](images/ana-fromto.svg)

## Worked example 1: from three routes to one chart
<!-- bite: 183120cb-2c1b-48ac-aca5-07fed77ac3da -->

A furniture workshop in Enugu has five departments: A (store), B (saw), C (drill), D (paint) and E (packing). Three products run through it:

| Product | Loads a day | Route |
| :-- | --: | :-- |
| chairs | 50 | A → B → C → E |
| tables | 30 | A → C → D → E |
| shelves | 40 | A → B → D → B → C → E |

**What we know:** the routes. **What we want:** the loads for each box of the chart, first $f_{AB} = ?$

Take one route at a time, and add its loads in each box that it passes. From A to B go the chairs and the shelves:

$$\begin{aligned}
f_{AB} &= \text{chairs} + \text{shelves} &&\text{put the values in} \\
f_{AB} &= 50 + 40 &&\text{add} \\
f_{AB} &= \mathbf{90}
\end{aligned}$$

From C to E go the same two, and nothing else, so $f_{CE} = \mathbf{90}$. Do this for every step:

| From \ To | A | B | C | D | E |
| :-- | --: | --: | --: | --: | --: |
| **A** | – | 90 | 30 | | |
| **B** | | – | 90 | 40 | |
| **C** | | | – | 30 | 90 |
| **D** | | 40 | | – | 30 |
| **E** | | | | | – |

**Check it.** Everything that comes into B must leave it. Into B: $90 + 40 = 130$. Out of B: $90 + 40 = 130$. Good.

![The five departments as circles with arrows between them. The thickest arrows are A to B, B to C and C to E.](images/ana-ex1.svg)

## What the chart tells you about a line
<!-- bite: d5603676-7261-4c19-8e4a-00c78b0bb755 -->

Suppose that you put the departments in one row, in the order A, B, C, D, E. Then the chart speaks:

- Boxes **right beside** the diagonal are trips to the neighbour. Good.
- Boxes **far above** the diagonal are jumps over other departments.
- Boxes **below** the diagonal are trips backwards. This is called **backtracking**, and it is the worst, because it runs against everything else.

So a good order brings the big numbers close to the diagonal, and above it.

In our chart the box D to B with 40 loads lies below the diagonal: the shelves go back to the saw after they were painted. Before you change the layout, ask the question of the last lesson: **why**? Perhaps you can saw everything before you paint.

![The chart with coloured boxes. Beside the diagonal they are green, further away yellow, and below the diagonal red.](images/ana-diagonal.svg)

## Worked example 2: two orders for one line
<!-- bite: 3021801f-beec-4f36-a45f-1c1f0bee5224 -->

The five departments stand in a row, 10 m from one middle to the next. Compare the order A, B, C, D, E with the order A, D, B, C, E.

**What we know:** the chart above, 10 m a place. **What we want:** $Z = ?$ for each order

The distance is 10 m for a neighbour, 20 m for the one after it, and so on.

| Pair | Loads | A B C D E: $d$ | $f\,d$ | A D B C E: $d$ | $f\,d$ |
| :-- | --: | --: | --: | --: | --: |
| A → B | 90 | 10 | 900 | 20 | 1800 |
| A → C | 30 | 20 | 600 | 30 | 900 |
| B → C | 90 | 10 | 900 | 10 | 900 |
| B → D | 40 | 20 | 800 | 10 | 400 |
| D → B | 40 | 20 | 800 | 10 | 400 |
| C → D | 30 | 10 | 300 | 20 | 600 |
| C → E | 90 | 20 | 1800 | 10 | 900 |
| D → E | 30 | 10 | 300 | 30 | 900 |

$$\begin{aligned}
Z_1 &= \sum f\,d &&\text{add the first column} \\
Z_1 &= \mathbf{6400 \text{ m a day}}
\end{aligned}$$

$$\begin{aligned}
Z_2 &= \sum f\,d &&\text{add the second column} \\
Z_2 &= \mathbf{6800 \text{ m a day}}
\end{aligned}$$

The first order is better, by 400 m. Did you expect that? The second one saves 900 m on C to E, but it loses 900 m on A to B, and more elsewhere. That is why we count.

**Your turn.** Try the order A, B, D, C, E. Is it better than 6,400?

<details><summary>Check</summary>

**What we want:** $Z = ?$ The distances are A–B 10, A–C 30, B–C 20, B–D 10 (both ways), C–D 10, C–E 10, D–E 20.

$$\begin{aligned}
Z &= \sum f\,d &&\text{put the values in} \\
Z &= 900 + 900 + 1800 + 400 + 400 + 300 + 900 + 600 &&\text{add} \\
Z &= \mathbf{6200 \text{ m a day}}
\end{aligned}$$

Yes, by 200 m.

</details>

## The relationship chart: what trips can't tell
<!-- bite: c9c2c8be-af79-44af-b3ef-1e3cbfd21e28 -->

No trolley goes from the paint room to the canteen. So the from-to chart says 0, and the canteen may stand anywhere. But nobody wants to eat in the smell of paint!

For such things we use letters. A **relationship chart** (or **REL chart**) gives each **pair** of departments a letter for how close they should be, and a number for the reason.

| Letter | Meaning | A common score |
| :-- | :-- | --: |
| **A** | absolutely necessary | 4 |
| **E** | especially important | 3 |
| **I** | important | 2 |
| **O** | ordinary | 1 |
| **U** | unimportant | 0 |
| **X** | not wanted: keep apart | −1 or much less |

They go down like the vowels: A, E, I, O, U, and then X. Be mean with the A's. If every pair is "absolutely necessary", the chart says nothing. A usual rule is at most about 5% A, 10% E, 15% I and 20% O.

The scores are a choice, not a law of nature. Some people give X a score of −1, and others −10 or −1024. Always say which ones you use.

![A relationship chart for five departments. The boxes are turned like diamonds, and each one holds the letter of one pair.](images/ana-rel.svg)

## Worked example 3: who goes first?
<!-- bite: c4566622-16a2-4ff9-a13e-2839f42a2018 -->

Here are the letters of a small clinic:

| Pair | Letter | | Pair | Letter |
| :-- | :-- | :-- | :-- | :-- |
| reception – doctor | A | | doctor – laboratory | E |
| reception – laboratory | I | | doctor – pharmacy | I |
| reception – pharmacy | E | | doctor – generator | X |
| reception – generator | U | | laboratory – pharmacy | O |
| laboratory – generator | O | | pharmacy – generator | U |

Which room should you place first? Add up the scores of each room. The sum is its **total closeness rating**, TCR. Use A = 4, E = 3, I = 2, O = 1, U = 0, X = −1.

**What we know:** the letters and the scores. **What we want:** TCR $= ?$ for each room

$$\begin{aligned}
\text{TCR}_{\text{reception}} &= A + I + E + U &&\text{put the scores in} \\
\text{TCR}_{\text{reception}} &= 4 + 2 + 3 + 0 &&\text{add} \\
\text{TCR}_{\text{reception}} &= \mathbf{9}
\end{aligned}$$

$$\begin{aligned}
\text{TCR}_{\text{doctor}} &= A + E + I + X &&\text{put the scores in} \\
\text{TCR}_{\text{doctor}} &= 4 + 3 + 2 - 1 &&\text{add} \\
\text{TCR}_{\text{doctor}} &= \mathbf{8}
\end{aligned}$$

In the same way: laboratory $2 + 3 + 1 + 1 = 7$, pharmacy $3 + 2 + 1 + 0 = 6$, generator $0 - 1 + 1 + 0 = 0$.

So put the **reception** in the middle, and the doctor right beside it, because they have an A. Then the pharmacy and the laboratory. The generator comes last, and as far from the doctor as you can.

![The five rooms of the clinic. The reception is in the middle with the doctor beside it by four lines. The generator stands far away, with a zigzag line to the doctor.](images/ana-clinic.svg)

## The relationship diagram: draw it before you measure it
<!-- bite: b2ded28d-d629-4807-9beb-389f644f251a -->

Now turn the letters into a picture. Draw each department as a circle of the same size. Join them:

- A: four lines, E: three lines, I: two lines, O: one line, U: nothing.
- X: a zigzag line, like a spring that pushes them apart.

Think of the lines as rubber bands. Move the circles until the thick bands are short, the thin ones may be long, and the zigzags are stretched. This is the **relationship diagram**.

Then give each circle its real size. A department of 200 m² gets twice the paper of one with 100 m². Now you have the **space relationship diagram**. From here it is a small step to a **block layout**, which shows each department as a block inside the walls.

![Three pictures: circles with lines, the same circles as squares in their real size, and the squares pushed together inside the walls.](images/ana-diagram.svg)

## Systematic Layout Planning: all of it in order
<!-- bite: 4b2a7e1e-35b8-4fd5-8729-96ae4dc8306d -->

An American engineer, Richard Muther, put these pieces into one procedure. It is called **Systematic Layout Planning**, or **SLP**, and people still use it.

1. **Collect the data:** products, quantities, routes, services, time. (P, Q, R, S, T.)
2. **Flow:** the from-to chart.
3. **Activities:** the relationship chart.
4. **Relationship diagram:** put both together.
5. **Space needed**, compared with the **space that you have**.
6. **Space relationship diagram.**
7. **Limits and changes:** pillars, doors, the law, money, safety.
8. **Several plans**, never just one.
9. **Compare and choose:** by $Z$, by cost, and by the things without a number.

Step 8 is the one that people skip. With one plan you can only say yes or no. With three you can think.

![The steps of SLP as a flow chart. Flow and activities join in the diagram, space joins next, then limits, then several plans and one choice.](images/ana-slp.svg)

## Worked example 4: improve a plan by swapping
<!-- bite: 691ca3f9-5158-4b6d-b8c6-0a451c7dfbde -->

Four machines, 1, 2, 3 and 4, stand in a row, with 10 m from each to the next. The trips, both ways together: 1–2: 10, 1–3: 30, 1–4: 50, 2–3: 20, 2–4: 30, 3–4: 20. Begin with the order 1, 2, 3, 4. Swap two machines at a time, and always take the swap that saves most. This is called **pairwise exchange**.

**What we know:** the trips, the row. **What we want:** a better order, $Z = ?$

| Pair | Trips $f$ | Distance $d$ | $f\,d$ |
| :-- | --: | --: | --: |
| 1–2 | 10 | 10 | 100 |
| 1–3 | 30 | 20 | 600 |
| 1–4 | 50 | 30 | 1500 |
| 2–3 | 20 | 10 | 200 |
| 2–4 | 30 | 20 | 600 |
| 3–4 | 20 | 10 | 200 |

$$\begin{aligned}
Z_{1234} &= \sum f\,d &&\text{add the last column} \\
Z_{1234} &= \mathbf{3200 \text{ m}}
\end{aligned}$$

Now try all six swaps:

| Swap | New order | $Z$ |
| :-- | :-- | --: |
| 1 and 2 | 2, 1, 3, 4 | 2900 |
| 1 and 3 | 3, 2, 1, 4 | 2600 |
| 1 and 4 | 4, 2, 3, 1 | 2900 |
| 2 and 3 | 1, 3, 2, 4 | 2900 |
| 2 and 4 | 1, 4, 3, 2 | **2400** |
| 3 and 4 | 1, 2, 4, 3 | 2900 |

The best swap is 2 and 4, so the plan is now 1, 4, 3, 2 with 2,400 m. Then do the same again from there. The six swaps give 2,500, 2,600, 2,500, 2,500, 3,200 and 2,500. Nothing is below 2,400, so we stop.

![Bars for the starting plan with 3,200 and for the six swaps. The lowest bar is the swap of 2 and 4 with 2,400.](images/ana-swap.svg)

## Is it the best, or only the end of the road?
<!-- bite: 3ea0db26-a9db-4ef0-a355-41a8238dba03 -->

Pairwise exchange stops when no single swap helps. Is that the best plan of all? With four machines we can look, because there are only 24 orders. And there it is: the order 2, 4, 1, 3 needs only **2,300 m**. We stopped 100 m too early, and nothing told us!

Imagine that you walk down into a valley in thick fog. You always step downwards, and when every step goes up, you stop. You are at **a** lowest point. Is it the lowest one? You can't see. A plan that no small change can improve is called a **local optimum**. The best of all is the **global optimum**.

What to do about it:

1. Begin again from another plan, a few times, and keep the best.
2. Sometimes accept a worse step, to get out of the hole.
3. For small problems, try them all, or use the exact method of [[operations-research/07-integer-programming|integer programming]].

The problem of putting $n$ departments into $n$ places at the least $Z$ has a name: the **quadratic assignment problem**. Nobody knows a quick exact method for it, and even with 30 departments it can bring a computer to its knees.

![A curve with two valleys. A ball rests in the first valley, which isn't the deepest one.](images/ana-local.svg)

## Analytical layout on one page
<!-- bite: b0572eb1-7329-4c10-ae80-27b260fcf101 -->

1. **From-to chart:** loads from the row to the column. What goes in must come out.
2. **A line:** big numbers near the diagonal; below it is backtracking.
3. **REL chart:** A, E, I, O, U, X. **TCR:** the sum of the scores. The highest goes in the middle.
4. **Diagram:** circles and lines, then real sizes, then blocks inside the walls.
5. **SLP:** data, flow, activities, diagram, space, limits, several plans, choice.
6. **Pairwise exchange:** try all swaps, take the best, repeat until nothing helps.
7. The end is a **local optimum**, which may not be the best of all.

**The traps:**

1. Mixing up "from" and "to".
2. Counting only one direction, when loads go both ways.
3. Giving an A to everything.
4. Adding loads of different sizes.
5. Forgetting the pairs with no trips but a big X.

## Check your understanding
<!-- bite: afb173f4-e9eb-4db7-a461-6390e1b76e3c -->

1. <!-- q: mcq id="cc316dff" -->
   Departments stand in a row in the order of the chart. Where do you find the trips that go backwards?

   - [ ] On the diagonal
   - [ ] Just above the diagonal
   - [x] Below the diagonal
   - [ ] In the last column

   <details><summary>Answer</summary>

   Below the diagonal: there the "from" stands later in the row than the "to". It is called backtracking.

   </details>

2. <!-- q: gap id="58b4b2eb" answers="A;X" -->
   In a relationship chart the letter ___ means that two departments absolutely must be close, and the letter ___ means that they must be kept apart.

   <details><summary>Answer</summary>

   A, X.

   </details>

3. <!-- q: mcq id="fba28c0a" -->
   Pairwise exchange has stopped. What do you know for sure?

   - [ ] This is the best plan of all
   - [x] No swap of two departments makes it better
   - [ ] Every other plan is worse
   - [ ] The from-to chart was wrong

   <details><summary>Answer</summary>

   Only that no single swap helps. It is a local optimum, and a very different plan may still be better.

   </details>

4. <!-- q: open id="720b4e6d" -->
   Why do we need a relationship chart, if we already have a from-to chart? Give an example.

   <details><summary>Answer</summary>

   The from-to chart only counts loads. Some reasons have no loads: noise, smell, danger, shared staff, or people who must see each other. Example: no trolley goes between the welding shop and the paint store, but they must be far apart because of fire.

   </details>

5. <!-- q: open id="ad72ae2a" -->
   Name the steps of Systematic Layout Planning in order.

   <details><summary>Answer</summary>

   Collect the data; flow of materials; relationships of the activities; relationship diagram; space needed against space at hand; space relationship diagram; limits and changes; several plans; compare and choose.

   </details>

## Check your understanding: worked problems
<!-- bite: 38f73a45-67c2-41a2-a76e-6a41f69736bf -->

1. <!-- q: exact id="b77e93fa" answer="85" -->
   Product 1 (60 loads a day) goes P → Q → R. Product 2 (25 loads) goes P → R → Q → R. How many loads a day go from Q to R?

   <details><summary>Answer</summary>

   **What we want:** $f_{QR} = ?$ Both products take this step once.

   $$\begin{aligned}
   f_{QR} &= \text{product 1} + \text{product 2} &&\text{put the values in} \\
   f_{QR} &= 60 + 25 &&\text{add} \\
   f_{QR} &= \mathbf{85}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="418113d8" answer="1100" -->
   Machines A, B and C stand in a row in this order, 10 m from one to the next. The trips a day: A to B 30, B to C 40, C to A 20. Find $Z$ in metres a day.

   <details><summary>Answer</summary>

   **What we want:** $Z = ?$

   $$\begin{aligned}
   Z &= \sum f\,d &&\text{put the values in} \\
   Z &= 30 \times 10 + 40 \times 10 + 20 \times 20 &&\text{multiply the first pair} \\
   Z &= 300 + 40 \times 10 + 20 \times 20 &&\text{multiply the second pair} \\
   Z &= 300 + 400 + 20 \times 20 &&\text{multiply the third pair} \\
   Z &= 300 + 400 + 400 &&\text{add} \\
   Z &= \mathbf{1100 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="31267027" answer="1300" -->
   The same three machines and trips, but now in the order C, A, B. Find $Z$ in metres a day.

   <details><summary>Answer</summary>

   **What we want:** $Z = ?$ Now A–B is 10 m, B–C is 20 m and C–A is 10 m.

   $$\begin{aligned}
   Z &= \sum f\,d &&\text{put the values in} \\
   Z &= 30 \times 10 + 40 \times 20 + 20 \times 10 &&\text{multiply the first pair} \\
   Z &= 300 + 40 \times 20 + 20 \times 10 &&\text{multiply the second pair} \\
   Z &= 300 + 800 + 20 \times 10 &&\text{multiply the third pair} \\
   Z &= 300 + 800 + 200 &&\text{add} \\
   Z &= \mathbf{1300 \text{ m}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="c275ada4" answer="8" -->
   A department has the letters A, E, O, U and one more O with the scores A = 4, E = 3, I = 2, O = 1, U = 0. A sixth letter is X with −1. Find its total closeness rating.

   <details><summary>Answer</summary>

   **What we want:** TCR $= ?$

   $$\begin{aligned}
   \text{TCR} &= A + E + O + U + O + X &&\text{put the scores in} \\
   \text{TCR} &= 4 + 3 + 1 + 0 + 1 - 1 &&\text{add} \\
   \text{TCR} &= \mathbf{8}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="c49c2faf" answer="120" -->
   In how many ways can five departments be put into five places?

   <details><summary>Answer</summary>

   **What we want:** the number of plans $N = ?$

   $$\begin{aligned}
   N &= n! &&\text{put $n = 5$ in} \\
   N &= 5 \times 4 \times 3 \times 2 \times 1 &&\text{multiply the first two} \\
   N &= 20 \times 3 \times 2 \times 1 &&\text{multiply the first two} \\
   N &= 60 \times 2 \times 1 &&\text{multiply the first two} \\
   N &= 120 \times 1 &&\text{multiply} \\
   N &= \mathbf{120}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: c6d91b06-eee4-49eb-874c-132efe4c0538 -->

1. <!-- card: id="44866a06" --> What is a from-to chart?

   <details><summary>Answer</summary>

   A table that shows how many loads go from each department (row) to each other department (column).

   </details>

2. <!-- card: id="0dc6f243" --> What do the letters A, E, I, O, U, X mean?

   <details><summary>Answer</summary>

   Absolutely necessary, especially important, important, ordinary, unimportant, not wanted.

   </details>

3. <!-- card: id="7b35f2b8" --> What is the total closeness rating?

   <details><summary>Answer</summary>

   The sum of the scores of all letters that a department has. The highest one is placed first.

   </details>

4. <!-- card: id="199b5416" --> What is pairwise exchange?

   <details><summary>Answer</summary>

   Swap two departments at a time, keep the swap that saves most, and repeat until no swap helps.

   </details>

5. <!-- card: id="440c19cf" --> What is a local optimum?

   <details><summary>Answer</summary>

   A plan that no small change can improve, though a very different plan may be better.

   </details>

## Practice — independent task
<!-- bite: 6ef26b88-44d5-4939-89ef-9bf4ccd2147d -->

Use the place from the practice of [[facility-planning/02-facility-layout|Facility Layout]], or choose a clinic, a canteen or a hostel.

1. Write a from-to chart for at least five areas, from 30 minutes of watching.
2. Write a relationship chart for the same areas, with a reason for every A, E and X.
3. Work out the TCR of each, and draw the relationship diagram.
4. Give the circles their real sizes, and fit them inside the walls in two different ways.
5. Work out $Z$ for both, and try three swaps on the better one.

**Done when:** you have both charts, two block layouts, and a short note that says which one you choose and what made you choose it.

## Before moving on
<!-- bite: 71288d43-4a1b-43a9-9cdb-034c5caf5c79 -->

You are done when you can, with the lesson closed:

- [ ] Turn routes into a from-to chart, and check it.
- [ ] Read backtracking from the chart.
- [ ] Find the TCR of each department, and place the first two.
- [ ] Do one round of pairwise exchange.

One round for four machines took six sums. For twenty departments it takes 190, and then you begin again. That is a job for somebody who never gets tired. **Next:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

## Related
<!-- bite: 82a0d4d4-8e45-4334-a6e4-be2f313e2a8e -->

- [[operations-research/07-integer-programming|Integer Programming]]: the exact way, for small problems and for choosing a site
- [[operations-research/05-assignment-problem|Assignment Problem]]: when the places don't influence each other

## About this lesson
<!-- bite: b56d4767-7101-41cb-841f-591a03e94488 -->

**Level:** Intermediate. **Covers:** from-to charts, backtracking, relationship charts, the total closeness rating, relationship and space diagrams, Systematic Layout Planning, pairwise exchange, local optima and the quadratic assignment problem. Part of the SSG 525 (Facility Planning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. The workshop, the clinic and their numbers are made up. Every worked number is checked, and every picture drawn, by `scripts/diagrams/analytical_layout.py`.
