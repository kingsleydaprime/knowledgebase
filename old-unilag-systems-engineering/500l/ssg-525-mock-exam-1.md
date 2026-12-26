---
id: 2aab5897-e934-43b1-b8d1-d2d553de8353
kind: exam
minutes: 120
choose: 4
---

# SSG 525 Mock Exam 1

This paper covers a depot for three towns, a chair workshop, crates on a conveyor, a paint room, and sheets for a hospital. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

For closeness letters use A = 4, E = 3, I = 2, O = 1, U = 0, X = −1. For an ALDEP score use A = 64, E = 16, I = 4, O = 1, U = 0, X = −1024. Distances are rectilinear unless the question says something else.

## Question 1

### (a) Which depot shall we open?
<!-- q: open id="6f61cbdf" marks="6" -->

A water company can open a depot at A, at B, or at both. A depot at A costs ₦90,000 a week, and one at B costs ₦70,000. This table shows what it costs each week to serve a town, in thousands of naira:

| | Ikeja | Epe | Badagry |
| :-- | --: | --: | --: |
| from A | 40 | 70 | 50 |
| from B | 60 | 30 | 80 |

Every town must be served from one open depot. Find the total cost of each choice. What should the company do? (6 marks)

<details><summary>Solution</summary>

**What we know:** the opening costs 90 and 70, and the table. **What we want:** the cost $C = ?$ of each choice

$$\begin{aligned}
C_A &= \text{open} + \text{serve} &&\text{put A in} \\
C_A &= 90 + 40 + 70 + 50 &&\text{add} \\
C_A &= \mathbf{250}
\end{aligned}$$

$$\begin{aligned}
C_B &= \text{open} + \text{serve} &&\text{put B in} \\
C_B &= 70 + 60 + 30 + 80 &&\text{add} \\
C_B &= \mathbf{240}
\end{aligned}$$

With both open, each town takes the cheaper depot: Ikeja from A, Epe from B, Badagry from A.

$$\begin{aligned}
C_{AB} &= \text{open} + \text{serve} &&\text{put both in} \\
C_{AB} &= 90 + 70 + 40 + 30 + 50 &&\text{add} \\
C_{AB} &= \mathbf{280}
\end{aligned}$$

Those earn (5 marks). Open **only B**, for ₦240,000 a week (1 mark).

**Revise:** [[operations-research/07-integer-programming|Integer Programming]].

</details>

### (b) Write it as an integer program
<!-- q: open id="9fd5cbb8" marks="5" -->

Write the choice of part (a) as an integer program. Say what each variable means. (5 marks)

<details><summary>Solution</summary>

- $y_A$ and $y_B$ are 1 if the depot is open, and 0 if not. $x_{ij}$ is 1 if depot $i$ serves town $j$, and 0 if not (1 mark).
- The aim: make this as small as possible (1 mark):

$$90y_A + 70y_B + 40x_{A1} + 70x_{A2} + 50x_{A3} + 60x_{B1} + 30x_{B2} + 80x_{B3}$$

- Each town is served once: $x_{Aj} + x_{Bj} = 1$ for $j = 1, 2, 3$ (1 mark).
- Only an open depot serves: $x_{ij} \le y_i$ for every depot and town (1 mark).
- All variables are 0 or 1 (1 mark).

**Revise:** [[operations-research/07-integer-programming|Integer Programming]].

</details>

### (c) Two ways to say the same
<!-- q: open id="74bba9ba" marks="4" -->

A classmate writes $x_{A1} + x_{A2} + x_{A3} \le 3y_A$ instead of three separate rules $x_{Aj} \le y_A$. Are both right? Which one do you give to the computer, and why? (4 marks)

<details><summary>Solution</summary>

Both are right: they allow the same whole-number answers (1 mark). Give the computer the three separate rules (1 mark). While it works, it first allows fractions. With the single rule it could serve one town with $y_A = \tfrac13$, and pay only a third of the depot (1 mark). So its bound is too good to be true, and the search takes longer (1 mark).

**Revise:** [[operations-research/07-integer-programming|Integer Programming]].

</details>

## Question 2

### (a) Machines and floor for a chair workshop
<!-- q: open id="ac4fc695" marks="6" -->

A workshop must drill 960 chair legs a day. Each one takes 4 minutes. The workshop works 8 hours, and a drill is in use 75% of the time. One workplace with everything round it needs 6 m². The paths take 25% of the whole room. How many drills are needed, and how big is the room? (6 marks)

<details><summary>Solution</summary>

**What we know:** $D = 960$, $t = 4$ min, $H = 8$ h, $E = 0.75$, $s = 6$ m², $a = 0.25$. **What we want:** $n = ?$, $A = ?$

$$\begin{aligned}
n &= \dfrac{D\,t}{60\,H\,E} &&\text{put the values in} \\
n &= \dfrac{960 \times 4}{60 \times 8 \times 0.75} &&\text{multiply on top} \\
n &= \dfrac{3840}{60 \times 8 \times 0.75} &&\text{multiply the first two below} \\
n &= \dfrac{3840}{480 \times 0.75} &&\text{multiply below} \\
n &= \dfrac{3840}{360} &&\text{divide} \\
n &= 10.67 &&\text{round up} \\
n &= \mathbf{11 \text{ drills}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
A &= \dfrac{n\,s}{1 - a} &&\text{put the values in} \\
A &= \dfrac{11 \times 6}{1 - 0.25} &&\text{multiply on top} \\
A &= \dfrac{66}{1 - 0.25} &&\text{subtract below} \\
A &= \dfrac{66}{0.75} &&\text{divide} \\
A &= \mathbf{88 \text{ m}^2}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

### (b) Four jobs, four layouts
<!-- q: open id="106f37bc" marks="5" -->

Choose a layout for each, with one reason: (i) 30,000 bottles of malt a day, always the same; (ii) a teaching hospital; (iii) a road bridge; (iv) a tailor's shop that makes 15 kinds of shirt, all with the same four steps. What is the word for sorting products into families? (5 marks)

<details><summary>Solution</summary>

1. Product layout: one thing, a huge number (1 mark).
2. Process layout: every patient needs something different (1 mark).
3. Fixed-position layout: the bridge can't move to the workers (1 mark).
4. Cellular layout: the shirts are one family with the same steps (1 mark).

The word is **group technology** (1 mark).

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

### (c) What is wrong in this shop?
<!-- q: open id="eee26998" marks="4" -->

In a printing shop, paper lies in heaps on the path. The cutter stands at the far end, and every job goes there twice. The shelves are one metre high. The only door is behind the machine. Name four principles that are broken, and say by what. (4 marks)

<details><summary>Solution</summary>

1. Safety: paper on the path, and only one way out (1 mark).
2. Shortest road: the cutter is used most, and stands far away (1 mark).
3. Flow: jobs go back to the cutter a second time (1 mark).
4. Use of the height: low shelves waste the air above them (1 mark).

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

## Question 3

### (a) Crates on a conveyor
<!-- q: open id="dc6d0685" marks="5" -->

480 crates an hour must go from filling to the store. They sit 0.75 m apart, middle to middle, and the conveyor is 45 m long. Find its speed, the number of crates on it, and the time that one crate rides. (5 marks)

<details><summary>Solution</summary>

**What we know:** 480 an hour, $s = 0.75$ m, $L = 45$ m. **What we want:** $r = ?$, $v = ?$, $N = ?$, $t = ?$

$$\begin{aligned}
r &= \dfrac{\text{crates an hour}}{60} &&\text{put the value in} \\
r &= \dfrac{480}{60} &&\text{divide} \\
r &= 8 \text{ a minute}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
v &= r\,s &&\text{put the values in} \\
v &= 8 \times 0.75 &&\text{multiply} \\
v &= \mathbf{6 \text{ m/min}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
N &= \dfrac Ls &&\text{put the values in} \\
N &= \dfrac{45}{0.75} &&\text{divide} \\
N &= \mathbf{60 \text{ crates}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
t &= \dfrac Lv &&\text{put the values in} \\
t &= \dfrac{45}{6} &&\text{divide} \\
t &= \mathbf{7.5 \text{ min}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

### (b) Hands or a small truck?
<!-- q: sketch id="d21c7fc3" marks="6" -->

Carrying by hand costs ₦40 for each load. A small truck costs ₦9,000 a day and ₦10 for each load. Find the number of loads at which both cost the same. Then draw both costs against the number of loads, from 0 to 500, and mark which is cheaper on each side. (6 marks)

<details><summary>Solution</summary>

**What we know:** hands $40n$, truck $9000 + 10n$. **What we want:** $n = ?$

$$\begin{aligned}
\text{hands} &= \text{truck} &&\text{put the costs in} \\
40n &= 9000 + 10n &&\text{take $10n$ from both sides} \\
30n &= 9000 &&\text{divide both sides by 30} \\
n &= \mathbf{300 \text{ loads}}
\end{aligned}$$

This earns (2 marks).

![Two straight lines. The line for hands starts at zero and is steep. The line for the truck starts at 9,000 and is flatter. They cross at 300 loads and 12,000 naira.](../../facility-planning/images/s525-m1-cost.svg)

**What to check in your drawing:**

- The line for hands starts at 0, and the line for the truck at ₦9,000 (2 marks).
- They cross at 300 loads and ₦12,000 (1 mark).
- Left of 300 hands are cheaper, and right of it the truck (1 mark).

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

### (c) Before you buy the forklift
<!-- q: open id="fa7ab45a" marks="4" -->

A manager wants to buy a forklift. Which six questions should be asked first? Why does one of them come before all the others? (4 marks)

<details><summary>Solution</summary>

Why, what, where, when, how and who (3 marks). "Why" comes first, because a move that isn't needed should be taken away and not made faster (1 mark).

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

## Question 4

### (a) From routes to a chart
<!-- q: open id="95dad9fc" marks="6" -->

Three products run through four departments. Product 1 (40 loads a day) goes A → B → C → D. Product 2 (25 loads) goes A → C → B → D. Product 3 (35 loads) goes A → B → D. Make the from-to chart. Check department B. If the four stand in a row A, B, C, D, which loads go backwards? (6 marks)

<details><summary>Solution</summary>

**What we know:** the routes. **What we want:** the loads for each box, first $f_{AB} = ?$

$$\begin{aligned}
f_{AB} &= \text{product 1} + \text{product 3} &&\text{put the values in} \\
f_{AB} &= 40 + 35 &&\text{add} \\
f_{AB} &= \mathbf{75}
\end{aligned}$$

| From \ To | A | B | C | D |
| :-- | --: | --: | --: | --: |
| **A** | – | 75 | 25 | |
| **B** | | – | 40 | 60 |
| **C** | | 25 | – | 40 |
| **D** | | | | – |

This earns (4 marks). Into B come $75 + 25 = 100$ loads, and out of B go $40 + 60 = 100$, so it fits (1 mark). The 25 loads from C to B go backwards. They stand below the diagonal (1 mark).

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

</details>

### (b) The paint room
<!-- q: open id="73937d64" marks="5" -->

A small factory has these letters: office–workshop I, office–paint X, office–canteen O, workshop–paint A, workshop–canteen U, paint–canteen X. Find the total closeness rating of each. Which one do you place first, and which second? (5 marks)

<details><summary>Solution</summary>

**What we know:** the letters and their scores. **What we want:** TCR $= ?$ of each

$$\begin{aligned}
\text{TCR}_{\text{workshop}} &= I + A + U &&\text{put the scores in} \\
\text{TCR}_{\text{workshop}} &= 2 + 4 + 0 &&\text{add} \\
\text{TCR}_{\text{workshop}} &= \mathbf{6}
\end{aligned}$$

$$\begin{aligned}
\text{TCR}_{\text{office}} &= I + X + O &&\text{put the scores in} \\
\text{TCR}_{\text{office}} &= 2 - 1 + 1 &&\text{add} \\
\text{TCR}_{\text{office}} &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
\text{TCR}_{\text{paint}} &= X + A + X &&\text{put the scores in} \\
\text{TCR}_{\text{paint}} &= -1 + 4 - 1 &&\text{add} \\
\text{TCR}_{\text{paint}} &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
\text{TCR}_{\text{canteen}} &= O + U + X &&\text{put the scores in} \\
\text{TCR}_{\text{canteen}} &= 1 + 0 - 1 &&\text{add} \\
\text{TCR}_{\text{canteen}} &= \mathbf{0}
\end{aligned}$$

Those earn (4 marks). First the workshop, because its rating is the highest. Then the paint room, because of its A with the workshop (1 mark).

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

</details>

### (c) Planning in steps
<!-- q: open id="79fd2ad1" marks="4" -->

What does SLP stand for? What goes into the relationship diagram? What must be added before you can draw blocks? Why should you make more than one plan? (4 marks)

<details><summary>Solution</summary>

Systematic Layout Planning (1 mark). The flow of materials and the relationships of the activities go in (1 mark). Then come the real sizes, compared with the space that you have (1 mark). With several plans you can compare and choose. With one you can only say yes or no (1 mark).

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

</details>

## Question 5

### (a) The middle of an L
<!-- q: open id="99c22056" marks="5" -->

A department has two pieces. The first has 400 m² with its middle at (10, 10). The second has 100 m² with its middle at (25, 5). Find its centroid. (5 marks)

<details><summary>Solution</summary>

**What we know:** $A_1 = 400$, $(x_1, y_1) = (10, 10)$, $A_2 = 100$, $(x_2, y_2) = (25, 5)$. **What we want:** $\bar x = ?$, $\bar y = ?$

$$\begin{aligned}
\bar x &= \dfrac{A_1 x_1 + A_2 x_2}{A_1 + A_2} &&\text{put the values in} \\
\bar x &= \dfrac{400 \times 10 + 100 \times 25}{400 + 100} &&\text{multiply the first pair} \\
\bar x &= \dfrac{4000 + 100 \times 25}{400 + 100} &&\text{multiply the second pair} \\
\bar x &= \dfrac{4000 + 2500}{400 + 100} &&\text{add on top} \\
\bar x &= \dfrac{6500}{400 + 100} &&\text{add below} \\
\bar x &= \dfrac{6500}{500} &&\text{divide} \\
\bar x &= \mathbf{13 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
\bar y &= \dfrac{A_1 y_1 + A_2 y_2}{A_1 + A_2} &&\text{put the values in} \\
\bar y &= \dfrac{400 \times 10 + 100 \times 5}{400 + 100} &&\text{multiply the first pair} \\
\bar y &= \dfrac{4000 + 100 \times 5}{400 + 100} &&\text{multiply the second pair} \\
\bar y &= \dfrac{4000 + 500}{400 + 100} &&\text{add on top} \\
\bar y &= \dfrac{4500}{400 + 100} &&\text{add below} \\
\bar y &= \dfrac{4500}{500} &&\text{divide} \\
\bar y &= \mathbf{9 \text{ m}}
\end{aligned}$$

One mark for the formula, two for $\bar x$ and two for $\bar y$ (5 marks).

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

### (b) What CRAFT may swap
<!-- q: open id="10621b36" marks="6" -->

Four departments stand in a row in the order A, B, C, D. Their areas are 200, 300, 200 and 100 m². Which pairs may CRAFT swap, and why? Which pairs may it not swap? For which of the allowed pairs is its estimate exact? (6 marks)

<details><summary>Solution</summary>

CRAFT may swap two departments that have the same area or are neighbours (1 mark).

- Allowed: A–B, B–C and C–D as neighbours, and A–C with the same area (2 marks).
- Not allowed: A–D and B–D. They have different areas and don't touch, so the others would be pushed away (2 marks).

The estimate is exact for A–C. The areas are equal, so each one really takes the old middle of the other (1 mark).

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

### (c) Two families
<!-- q: open id="8640ecf4" marks="4" -->

What is the difference between an improvement program and a construction program? Sort CRAFT, ALDEP and CORELAP, and say which chart each one uses. (4 marks)

<details><summary>Solution</summary>

An improvement program begins with a plan and changes it. A construction program begins with an empty floor and places one department after the other (2 marks). CRAFT improves, and uses the from-to chart (1 mark). ALDEP and CORELAP construct, and use the relationship chart (1 mark).

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

## Question 6

### (a) Sheets for a hospital
<!-- q: open id="d9fa1aff" marks="7" -->

A laundry must fold and pack 400 sheets in 480 minutes. The tasks: A 0.5 min; B 0.7 min, after A; C 0.4 min, after A; D 0.6 min, after B and C; E 0.8 min, after D. Find the takt time and the fewest stations. Balance the line: always take the longest task that is ready and fits. Find the efficiency. (7 marks)

<details><summary>Solution</summary>

**What we know:** the tasks, 480 min, 400 sheets. **What we want:** $C = ?$, $n_{\min} = ?$, the stations, $E = ?$

$$\begin{aligned}
C &= \dfrac{\text{minutes a day}}{\text{pieces a day}} &&\text{put the values in} \\
C &= \dfrac{480}{400} &&\text{divide} \\
C &= \mathbf{1.2 \text{ min}}
\end{aligned}$$

This earns (1 mark). All tasks together take 3.0 minutes.

$$\begin{aligned}
n_{\min} &= \dfrac{\sum t}{C} &&\text{put the values in} \\
n_{\min} &= \dfrac{3.0}{1.2} &&\text{divide} \\
n_{\min} &= 2.5 &&\text{round up} \\
n_{\min} &= \mathbf{3 \text{ stations}}
\end{aligned}$$

This earns (2 marks).

| Station | Tasks | Time used |
| :-- | :-- | --: |
| 1 | A, B | 1.2 |
| 2 | C, D | 1.0 |
| 3 | E | 0.8 |

This earns (2 marks).

$$\begin{aligned}
E &= \dfrac{\sum t}{n\,C} &&\text{put the values in} \\
E &= \dfrac{3.0}{3 \times 1.2} &&\text{multiply below} \\
E &= \dfrac{3.0}{3.6} &&\text{divide} \\
E &= 0.833 &&\text{turn into per cent} \\
E &= \mathbf{83.3\%}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

### (b) Trolleys to the wards
<!-- q: open id="c277f165" marks="4" -->

Electric carts bring the sheets to the wards, 90 m away, and come back empty. They drive 60 m a minute. Loading takes 0.5 minutes, and so does unloading. There are 15 loads an hour, and a cart is at work 80% of the time. How many carts are needed? (4 marks)

<details><summary>Solution</summary>

**What we know:** $d = 90$ m, $v = 60$ m/min, 0.5 min twice, $R = 15$, $E = 0.8$. **What we want:** $T = ?$, $n = ?$

$$\begin{aligned}
T &= t_{\text{up}} + t_{\text{down}} + \dfrac{2d}{v} &&\text{put the values in} \\
T &= 0.5 + 0.5 + \dfrac{2 \times 90}{60} &&\text{multiply on top} \\
T &= 0.5 + 0.5 + \dfrac{180}{60} &&\text{divide} \\
T &= 0.5 + 0.5 + 3 &&\text{add} \\
T &= \mathbf{4 \text{ min}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
n &= \dfrac{R\,T}{60\,E} &&\text{put the values in} \\
n &= \dfrac{15 \times 4}{60 \times 0.8} &&\text{multiply on top} \\
n &= \dfrac{60}{60 \times 0.8} &&\text{multiply below} \\
n &= \dfrac{60}{48} &&\text{divide} \\
n &= 1.25 &&\text{round up} \\
n &= \mathbf{2 \text{ carts}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

### (c) The computer has decided
<!-- q: open id="6727d63f" marks="4" -->

A program gives a new plan for the hospital, with a score. Name four things that you check before anybody moves a bed. (4 marks)

<details><summary>Solution</summary>

Any four (4 marks): where the trips come from, and whether they are still true; the shapes of the rooms; pillars, doors, pipes and the fire law; pairs that must be apart, such as dirty and clean sheets; whether another start gives a better plan; what the nurses say; what the move costs.

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

## About this mock exam

We hold no past paper for SSG 525, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 525 mocks together touch every topic on the course page. The places, prices and trips are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg525_mocks.py`.
