---
id: 83a30d0b-dac5-4445-a47b-65d152efd2b8
kind: exam
minutes: 120
choose: 4
---

# SSG 525 Mock Exam 2

This paper covers fire stations, a clinic with two plans, soap on pallets, a crane in a tall store, a restaurant built room by room, and a chart with a mistake in it. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

For closeness letters use A = 4, E = 3, I = 2, O = 1, U = 0, X = −1. For an ALDEP score use A = 64, E = 16, I = 4, O = 1, U = 0, X = −1024. Distances are rectilinear unless the question says something else.

## Question 1

### (a) Where to put the fire stations
<!-- q: open id="7bfaba62" marks="5" -->

A town has five districts, P, Q, R, S and T, and four possible sites. A fire engine must reach every district within 10 minutes.

| Site | Reaches | Cost (₦ million) |
| :-- | :-- | --: |
| 1 | P, Q | 5 |
| 2 | Q, R, S | 8 |
| 3 | R, T | 4 |
| 4 | P, T | 6 |

Which site must be opened in any case, and why? Find the cheapest set of sites. (5 marks)

<details><summary>Solution</summary>

**What we know:** the table. **What we want:** the cheapest cost $C = ?$

Only site 2 reaches S, so it must open (2 marks). It also reaches Q and R. Now P and T are left. Either site 4 covers both, or sites 1 and 3 do it together.

$$\begin{aligned}
C_{2,4} &= \text{site 2} + \text{site 4} &&\text{put the costs in} \\
C_{2,4} &= 8 + 6 &&\text{add} \\
C_{2,4} &= \mathbf{14}
\end{aligned}$$

$$\begin{aligned}
C_{1,2,3} &= \text{site 1} + \text{site 2} + \text{site 3} &&\text{put the costs in} \\
C_{1,2,3} &= 5 + 8 + 4 &&\text{add} \\
C_{1,2,3} &= \mathbf{17}
\end{aligned}$$

Those earn (2 marks). Open sites 2 and 4 for ₦14 million (1 mark).

**Revise:** [[operations-research/07-integer-programming|Integer Programming]].

</details>

### (b) The same as an integer program
<!-- q: open id="254f17b3" marks="6" -->

Write part (a) as an integer program. What is this kind of problem called? (6 marks)

<details><summary>Solution</summary>

$y_i = 1$ if site $i$ opens, and 0 if not (1 mark). Make $5y_1 + 8y_2 + 4y_3 + 6y_4$ as small as possible (1 mark), so that every district is reached at least once:

- P: $y_1 + y_4 \ge 1$
- Q: $y_1 + y_2 \ge 1$
- R: $y_2 + y_3 \ge 1$
- S: $y_2 \ge 1$
- T: $y_3 + y_4 \ge 1$

Those earn (3 marks). It is a **set covering** problem (1 mark).

**Revise:** [[operations-research/07-integer-programming|Integer Programming]].

</details>

### (c) Rules in the language of 0 and 1
<!-- q: open id="52724807" marks="4" -->

Write each rule with $y_1$, $y_2$, $y_3$ and $y_4$: (i) at most two sites open; (ii) sites 1 and 3 can't both open; (iii) site 2 may open only if site 1 opens; (iv) exactly one of 3 and 4 opens. (4 marks)

<details><summary>Solution</summary>

1. $y_1 + y_2 + y_3 + y_4 \le 2$ (1 mark).
2. $y_1 + y_3 \le 1$ (1 mark).
3. $y_2 \le y_1$ (1 mark).
4. $y_3 + y_4 = 1$ (1 mark).

**Revise:** [[operations-research/07-integer-programming|Integer Programming]].

</details>

## Question 2

### (a) Two plans for a clinic
<!-- q: open id="5b54ef1b" marks="6" -->

A clinic has four rooms, each 10 m by 10 m, in a square. The trips a day: registration–examination 40, examination–laboratory 25, laboratory–pharmacy 10, examination–pharmacy 30. In plan 1, registration and examination lie across the corner, and so do laboratory and pharmacy. In plan 2, registration and laboratory lie across the corner, and so do examination and pharmacy. All other pairs are side by side. Which plan is better? (6 marks)

<details><summary>Solution</summary>

**What we know:** the trips; side by side is 10 m, across the corner is 20 m. **What we want:** $Z = ?$ of each plan

| Pair | $f$ | Plan 1: $d$ | $f\,d$ | Plan 2: $d$ | $f\,d$ |
| :-- | --: | --: | --: | --: | --: |
| registration–examination | 40 | 20 | 800 | 10 | 400 |
| examination–laboratory | 25 | 10 | 250 | 10 | 250 |
| laboratory–pharmacy | 10 | 20 | 200 | 10 | 100 |
| examination–pharmacy | 30 | 10 | 300 | 20 | 600 |

$$\begin{aligned}
Z_1 &= \sum f\,d &&\text{put plan 1 in} \\
Z_1 &= 800 + 250 + 200 + 300 &&\text{add} \\
Z_1 &= \mathbf{1550 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
Z_2 &= \sum f\,d &&\text{put plan 2 in} \\
Z_2 &= 400 + 250 + 100 + 600 &&\text{add} \\
Z_2 &= \mathbf{1350 \text{ m}}
\end{aligned}$$

Those earn (5 marks). Plan 2 is better, by 200 m a day (1 mark).

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

### (b) A line and a shop
<!-- q: sketch id="1c6d7788" marks="5" -->

Draw a product layout with four stations. Beside it, draw a process layout with three rooms, and the roads of two different orders. Write one good and one bad point under each. (5 marks)

<details><summary>Solution</summary>

![On the left four boxes in a row with one straight road. On the right three rooms, each with machines of one kind, and two roads that visit them in a different order.](../../facility-planning/images/s525-m2-layouts.svg)

**What to check in your drawing:**

- The line: stations in the order of the work, and one straight road (1 mark).
- The shop: each room holds machines of one kind (1 mark). The two orders take different roads (1 mark).

Line: fast, but one broken machine stops everything (1 mark). Shop: it can make many things, but the roads are long and orders wait (1 mark).

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

### (c) When the product can't move
<!-- q: open id="3245be30" marks="4" -->

Name the layout for building a ship. What moves, and what stays? Name two things that make this kind of work difficult. (4 marks)

<details><summary>Solution</summary>

Fixed-position layout (1 mark). The ship stays, and the people, the tools and the materials come to it (1 mark). Any two (2 marks): everything must come at the right moment; there is little room round the ship; heavy tools must be moved again and again; many teams get in each other's way; the work is often outside, in rain and sun.

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

## Question 3

### (a) Soap on pallets
<!-- q: open id="95ed0294" marks="6" -->

A carton of soap is 0.5 m long, 0.4 m wide and 0.3 m high, and weighs 12 kg. A pallet is 1.2 m by 1.0 m, and the load may be 1.5 m high. Which way round do the cartons fit best? How many go on a pallet, what do they weigh, and how many trips do 750 cartons need? (6 marks)

<details><summary>Solution</summary>

**What we know:** the sizes, 12 kg, 750 cartons. **What we want:** cartons in a layer $a = ?$, on a pallet $k = ?$, mass $M = ?$, trips $n = ?$

With the 0.4 m side along 1.2 m, 3 fit there, and 2 fit along 1.0 m, so $a = 6$. The other way round, 2 and 2 fit, so $a = 4$. The first way is better (2 marks). There are $1.5 \div 0.3 = 5$ layers.

$$\begin{aligned}
k &= a \times \text{layers} &&\text{put the values in} \\
k &= 6 \times 5 &&\text{multiply} \\
k &= \mathbf{30 \text{ cartons}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
M &= k \times \text{mass of one} &&\text{put the values in} \\
M &= 30 \times 12 &&\text{multiply} \\
M &= \mathbf{360 \text{ kg}}
\end{aligned}$$

$$\begin{aligned}
n &= \dfrac{\text{all cartons}}{k} &&\text{put the values in} \\
n &= \dfrac{750}{30} &&\text{divide} \\
n &= \mathbf{25 \text{ trips}}
\end{aligned}$$

Those earn (2 marks).

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

### (b) A crane in a tall store
<!-- q: open id="deaa4ca2" marks="5" -->

A storage crane drives at 2.5 m/s and lifts at 0.6 m/s, both at the same time. A box lies 40 m along and 9 m up. Picking up takes 8 s, and putting down takes 8 s. How long does one round take, and how many boxes can it fetch in an hour? (5 marks)

<details><summary>Solution</summary>

**What we know:** $x = 40$ m, $v_x = 2.5$ m/s, $y = 9$ m, $v_y = 0.6$ m/s, 8 s twice. **What we want:** $t = ?$, $T = ?$, $n = ?$

$$\begin{aligned}
t &= \max\left(\dfrac{x}{v_x},\ \dfrac{y}{v_y}\right) &&\text{put the values in} \\
t &= \max\left(\dfrac{40}{2.5},\ \dfrac{9}{0.6}\right) &&\text{divide the first} \\
t &= \max\left(16,\ \dfrac{9}{0.6}\right) &&\text{divide the second} \\
t &= \max(16,\ 15) &&\text{take the larger} \\
t &= \mathbf{16 \text{ s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
T &= 2t + \text{up} + \text{down} &&\text{put the values in} \\
T &= 2 \times 16 + 8 + 8 &&\text{multiply} \\
T &= 32 + 8 + 8 &&\text{add} \\
T &= \mathbf{48 \text{ s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
n &= \dfrac{3600}{T} &&\text{put the value in} \\
n &= \dfrac{3600}{48} &&\text{divide} \\
n &= \mathbf{75 \text{ boxes}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

### (c) Choose the equipment
<!-- q: open id="c76ec446" marks="4" -->

Choose the family of equipment for each, with a reason: (i) bottles from filling to packing, all day; (ii) engines of two tonnes inside one hall, a few times a day; (iii) pallets to ten different places in a yard; (iv) sacks from the first floor down to a lorry. (4 marks)

<details><summary>Solution</summary>

1. A conveyor: a fixed road, and loads without end (1 mark).
2. A crane: heavy loads inside one area, now and then (1 mark).
3. A forklift: the road changes (1 mark).
4. A chute: they slide down by themselves, for nothing (1 mark).

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

## Question 4

### (a) Three machines in a row
<!-- q: open id="a91a411b" marks="7" -->

Machines 1, 2 and 3 stand in a row in this order, with 10 m from each to the next. The trips a day, both ways together: 1–2: 20, 1–3: 50, 2–3: 10. Find $Z$. Try all three swaps, and choose the best order. (7 marks)

<details><summary>Solution</summary>

**What we know:** the trips, the row. **What we want:** $Z = ?$ for each order

$$\begin{aligned}
Z_{123} &= \sum f\,d &&\text{put the values in} \\
Z_{123} &= 20 \times 10 + 50 \times 20 + 10 \times 10 &&\text{multiply the first pair} \\
Z_{123} &= 200 + 50 \times 20 + 10 \times 10 &&\text{multiply the second pair} \\
Z_{123} &= 200 + 1000 + 10 \times 10 &&\text{multiply the third pair} \\
Z_{123} &= 200 + 1000 + 100 &&\text{add} \\
Z_{123} &= \mathbf{1300 \text{ m}}
\end{aligned}$$

This earns (2 marks).

| Swap | New order | 1–2 | 1–3 | 2–3 | $Z$ |
| :-- | :-- | --: | --: | --: | --: |
| 1 and 2 | 2, 1, 3 | 200 | 500 | 200 | **900** |
| 1 and 3 | 3, 2, 1 | 200 | 1000 | 100 | 1300 |
| 2 and 3 | 1, 3, 2 | 400 | 500 | 100 | 1000 |

This earns (4 marks). The best order is 2, 1, 3, with 900 m: machine 1 has the most trips, so it stands in the middle (1 mark).

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

</details>

### (b) Give the letters
<!-- q: open id="bc04b411" marks="4" -->

Give each pair a closeness letter, with a reason: (i) operating room and the room where the knives are made clean; (ii) kitchen and toilets; (iii) the manager's office and the store for old papers; (iv) the paint store and the welding shop. (4 marks)

<details><summary>Solution</summary>

1. A: clean knives are needed there at once (1 mark).
2. X: smell and germs (1 mark).
3. U: hardly anybody goes from one to the other (1 mark).
4. X: sparks and paint make a fire (1 mark).

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

</details>

### (c) The end of the road
<!-- q: open id="f9f4bf6e" marks="4" -->

What is a local optimum? Why may pairwise exchange stop there? Name two ways to look for something better. (4 marks)

<details><summary>Solution</summary>

A plan that no single swap can improve, though a very different plan may be better (1 mark). Pairwise exchange takes only steps that help, so it can't go over a worse plan to reach a better one (1 mark). Any two (2 marks): begin from several different plans; accept a worse step now and then, as simulated annealing does; try all plans, if there are few.

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]]; [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

## Question 5

### (a) A restaurant, room by room
<!-- q: open id="6d857a6c" marks="8" -->

A restaurant has a hall H, a kitchen K, a store S and toilets T. The letters: H–K A, H–S O, H–T I, K–S E, K–T X, S–T U. Every room is one square. Find the total closeness rating of each. Then build the plan as CORELAP does. H is placed first, and K goes to the right of it. Who comes next, and where? Where do the toilets go? (A shared side counts fully, and a corner half.) (8 marks)

<details><summary>Solution</summary>

**What we know:** the letters and scores. **What we want:** TCR $= ?$, and the best placing ratings $PR = ?$

$\text{TCR}_H = \mathbf{7}$, $\text{TCR}_K = \mathbf{6}$, $\text{TCR}_S = \mathbf{4}$, $\text{TCR}_T = \mathbf{1}$ (2 marks).

Nobody else has an A. The store has an E with the kitchen, so it is next (1 mark). Above the kitchen it shares a side with K, and a corner with H:

$$\begin{aligned}
PR_S &= \text{side} + 0.5 \times \text{corner} &&\text{put K and H in} \\
PR_S &= 3 + 0.5 \times 1 &&\text{multiply} \\
PR_S &= 3 + 0.5 &&\text{add} \\
PR_S &= \mathbf{3.5}
\end{aligned}$$

Above the hall it gets only $1 + 0.5 \times 3 = 2.5$, and to the right of the kitchen 3. So the store goes above the kitchen (2 marks).

The toilets have an I with the hall and an X with the kitchen. Left of the hall they touch only the hall, so their rating is **2**. Above or below the hall they also touch a corner of the kitchen:

$$\begin{aligned}
PR_T &= \text{side} + 0.5 \times \text{corner} &&\text{put H and K in} \\
PR_T &= 2 + 0.5 \times (-1) &&\text{multiply} \\
PR_T &= 2 - 0.5 &&\text{subtract} \\
PR_T &= \mathbf{1.5}
\end{aligned}$$

So they go to the left of the hall (3 marks).

![Four squares: the toilets, the hall and the kitchen in a row, and the store above the kitchen.](../../facility-planning/images/s525-m2-restaurant.svg)

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

### (b) Give it a score
<!-- q: open id="8563e919" marks="3" -->

Find the ALDEP score of the plan that you built in part (a). What would the score be, if the toilets were moved to the right of the kitchen? (3 marks)

<details><summary>Solution</summary>

**What we know:** H–K (A), K–S (E) and T–H (I) share a side. **What we want:** $S = ?$

$$\begin{aligned}
S_1 &= A + E + I &&\text{put the scores in} \\
S_1 &= 64 + 16 + 4 &&\text{add} \\
S_1 &= \mathbf{84}
\end{aligned}$$

This earns (2 marks). With the toilets beside the kitchen, I goes and X comes:

$$\begin{aligned}
S_2 &= A + E + X &&\text{put the scores in} \\
S_2 &= 64 + 16 - 1024 &&\text{add} \\
S_2 &= \mathbf{-944}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

### (c) A worse plan, on purpose
<!-- q: open id="067d08b2" marks="4" -->

Simulated annealing looks at a swap that makes the plan 80 m worse. The temperature is 100. With what chance does it take the swap? Why does it take worse swaps at all? (4 marks)

<details><summary>Solution</summary>

**What we know:** $\Delta = 80$ m, $T = 100$. **What we want:** $p = ?$

$$\begin{aligned}
p &= e^{-\Delta/T} &&\text{put the values in} \\
p &= e^{-80/100} &&\text{divide} \\
p &= e^{-0.8} &&\text{find the power} \\
p &= \mathbf{0.449}
\end{aligned}$$

This earns (3 marks). A worse step can lead out of a local optimum, towards a better plan on the other side (1 mark).

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

## Question 6

### (a) Is the robot cart worth it?
<!-- q: open id="590c13c5" marks="5" -->

Workers with trolleys cost ₦30 for each load. A cart that drives itself costs ₦12,000 a day and ₦6 for each load. At how many loads do both cost the same? A plant has 800 loads a day. How much does the cart save there each day? (5 marks)

<details><summary>Solution</summary>

**What we know:** hands $30n$, cart $12{,}000 + 6n$. **What we want:** $n = ?$, the saving $= ?$

$$\begin{aligned}
\text{hands} &= \text{cart} &&\text{put the costs in} \\
30n &= 12{,}000 + 6n &&\text{take $6n$ from both sides} \\
24n &= 12{,}000 &&\text{divide both sides by 24} \\
n &= \mathbf{500 \text{ loads}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{saving} &= \text{hands} - \text{cart} &&\text{put $n = 800$ in} \\
\text{saving} &= 30 \times 800 - (12{,}000 + 6 \times 800) &&\text{multiply the first pair} \\
\text{saving} &= 24{,}000 - (12{,}000 + 6 \times 800) &&\text{multiply in the bracket} \\
\text{saving} &= 24{,}000 - (12{,}000 + 4800) &&\text{add in the bracket} \\
\text{saving} &= 24{,}000 - 16{,}800 &&\text{subtract} \\
\text{saving} &= \mathbf{7200 \text{ naira a day}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

### (b) A chart with a mistake
<!-- q: open id="1f389568" marks="5" -->

A clerk counted these loads: A to B 60, A to C 20, B to C 45, B to D 10, C to D 65. Goods enter only at A and leave only at D. Check B and C. Which department has a mistake? Give two things that may have happened to the missing loads. (5 marks)

<details><summary>Solution</summary>

**What we know:** the loads. **What we want:** into and out of B $= ?$, and of C $= ?$

$$\begin{aligned}
\text{out of B} &= f_{BC} + f_{BD} &&\text{put the values in} \\
\text{out of B} &= 45 + 10 &&\text{add} \\
\text{out of B} &= \mathbf{55}
\end{aligned}$$

But 60 come in, so 5 loads are missing at **B** (2 marks).

$$\begin{aligned}
\text{into C} &= f_{AC} + f_{BC} &&\text{put the values in} \\
\text{into C} &= 20 + 45 &&\text{add} \\
\text{into C} &= \mathbf{65}
\end{aligned}$$

65 go out again, so C is right (1 mark). Any two (2 marks): the clerk missed some trips; 5 loads are still waiting in B; they were scrapped; B packs loads together, so that fewer go out.

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

</details>

### (c) P, Q, R, S, T
<!-- q: open id="068c48d8" marks="5" -->

The data for a layout are often remembered by the letters P, Q, R, S and T. Say what each letter stands for, and give an example of each for a bakery. (5 marks)

<details><summary>Solution</summary>

1. **P**, product: bread, buns and cakes (1 mark).
2. **Q**, quantity: 2,000 loaves a day (1 mark).
3. **R**, route: mix, rise, bake, cool, pack (1 mark).
4. **S**, services: toilets, water, a room for the generator (1 mark).
5. **T**, time: the bread must be ready at five in the morning (1 mark).

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

</details>

## About this mock exam

We hold no past paper for SSG 525, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 525 mocks together touch every topic on the course page. The places, prices and trips are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg525_mocks.py`.
