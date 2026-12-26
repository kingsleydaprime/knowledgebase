---
id: b5260a43-2065-4655-81b5-82ded6d66564
kind: exam
minutes: 120
choose: 4
---

# SSG 525 Mock Exam 3

This paper covers a budget for new shops, a line for lamps, one forklift or two, a school in circles and lines, departments that change places, and a cold store. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

For closeness letters use A = 4, E = 3, I = 2, O = 1, U = 0, X = −1. For an ALDEP score use A = 64, E = 16, I = 4, O = 1, U = 0, X = −1024. Distances are rectilinear unless the question says something else.

## Question 1

### (a) Three sites and too little money
<!-- q: open id="1d3a0c5c" marks="7" -->

A company has ₦8 million for new shops. Site A costs 5 and brings 12 a year, site B costs 4 and brings 9, and site C costs 3 and brings 6 (all in ₦ million). List the choices that fit the budget with two or more shops, and find the best. If parts of a shop were allowed, the company would open A and three quarters of B. How much would that bring? What does this number tell you? (7 marks)

<details><summary>Solution</summary>

**What we know:** budget 8; costs 5, 4, 3; gains 12, 9, 6. **What we want:** the best gain $G = ?$, the bound $= ?$

| Shops | Cost | Fits? | Gain |
| :-- | --: | :-- | --: |
| A and B | 9 | no | – |
| A and C | 8 | yes | **18** |
| B and C | 7 | yes | 15 |
| A, B and C | 12 | no | – |

This earns (3 marks). One shop alone brings at most 12, so the best is **A and C, with 18** (1 mark).

$$\begin{aligned}
\text{bound} &= G_A + 0.75 \times G_B &&\text{put the values in} \\
\text{bound} &= 12 + 0.75 \times 9 &&\text{multiply} \\
\text{bound} &= 12 + 6.75 &&\text{add} \\
\text{bound} &= \mathbf{18.75}
\end{aligned}$$

This earns (2 marks). No choice of whole shops can ever bring more than 18.75. All gains are whole numbers, so 18 is proven to be the best (1 mark).

**Revise:** [[operations-research/07-integer-programming|Integer Programming]].

</details>

### (b) A big number, but not too big
<!-- q: open id="7b0454e4" marks="4" -->

A depot can send at most 500 loads a day, and only if it is open. Write this rule with $x$ (loads) and $y$ (open or not). A classmate writes $x \le 1{,}000{,}000\,y$. Is that wrong? Is it good? (4 marks)

<details><summary>Solution</summary>

$x \le 500y$, with $y = 0$ or $1$ (2 marks). The rule of the classmate closes the depot correctly when $y = 0$, but it forgets the limit of 500 (1 mark). Such a huge number is also bad for the computer. With fractions allowed, a tiny $y$ would be enough to send 500 loads, so the bound is weak and the search is slow (1 mark).

**Revise:** [[operations-research/07-integer-programming|Integer Programming]].

</details>

### (c) What the numbers don't say
<!-- q: open id="ca50ca5b" marks="4" -->

A program chooses the cheapest town for a new factory. Name four things about the town that you would still look at before you sign. (4 marks)

<details><summary>Solution</summary>

Any four (4 marks): electricity and water; roads, and floods in the rainy season; skilled workers nearby; safety; the law, taxes and permits; what the neighbours say about noise and smoke; room to grow; distance to customers and suppliers.

**Revise:** [[operations-research/07-integer-programming|Integer Programming]]; [[facility-planning/02-facility-layout|Facility Layout]].

</details>

## Question 2

### (a) A line for lamps
<!-- q: open id="47916d08" marks="6" -->

A line must give 300 lamps in 450 minutes. The tasks: A 0.6 min; B 0.9 min, after A; C 0.5 min, after A; D 0.7 min, after B; E 0.6 min, after C and D; F 0.4 min, after E. Find the takt time and the fewest stations. Fill the stations: always take the longest task that is ready and fits. Find the efficiency. (6 marks)

<details><summary>Solution</summary>

**What we know:** the tasks, 450 min, 300 lamps. **What we want:** $C = ?$, $n_{\min} = ?$, the stations, $E = ?$

$$\begin{aligned}
C &= \dfrac{\text{minutes a day}}{\text{pieces a day}} &&\text{put the values in} \\
C &= \dfrac{450}{300} &&\text{divide} \\
C &= \mathbf{1.5 \text{ min}}
\end{aligned}$$

This earns (1 mark). All tasks together take 3.7 minutes.

$$\begin{aligned}
n_{\min} &= \dfrac{\sum t}{C} &&\text{put the values in} \\
n_{\min} &= \dfrac{3.7}{1.5} &&\text{divide} \\
n_{\min} &= 2.47 &&\text{round up} \\
n_{\min} &= \mathbf{3 \text{ stations}}
\end{aligned}$$

This earns (1 mark).

| Station | Tasks | Time used |
| :-- | :-- | --: |
| 1 | A, B | 1.5 |
| 2 | D, C | 1.2 |
| 3 | E, F | 1.0 |

This earns (2 marks).

$$\begin{aligned}
E &= \dfrac{\sum t}{n\,C} &&\text{put the values in} \\
E &= \dfrac{3.7}{3 \times 1.5} &&\text{multiply below} \\
E &= \dfrac{3.7}{4.5} &&\text{divide} \\
E &= 0.822 &&\text{turn into per cent} \\
E &= \mathbf{82.2\%}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

### (b) Bend the line
<!-- q: sketch id="2dbc83e5" marks="5" -->

Draw a cell in the shape of a U with five machines, for one or two workers. Show the road of the parts and the place of the worker. Give two advantages of the U over a straight line. (5 marks)

<details><summary>Solution</summary>

![Five machines in the shape of a U. The parts go in at the top left and come out at the bottom left. One worker stands inside.](../../facility-planning/images/s525-m3-cell.svg)

**What to check in your drawing:**

- Five machines in the order of the work, along a U (1 mark).
- Parts go in and come out on the same side (1 mark).
- The worker stands inside the U (1 mark).

Any two (2 marks): one worker reaches several machines; when there is less work, one person can run them all; the one who puts parts in sees what comes out; short ways.

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

### (c) "Eighteen will do"
<!-- q: open id="c1593fc9" marks="4" -->

You worked out that a hall needs 18.2 machines. The manager says: "Take 18." What will happen? What are the choices? (4 marks)

<details><summary>Solution</summary>

With 18 machines the hall falls a little short every day, and the unfinished work grows (1 mark). The choices, any three (3 marks): buy 19; let 18 run a little longer each day; make each piece faster; lose less time to breakdowns, so that $E$ rises; give a few pieces to another workshop.

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

## Question 3

### (a) One forklift or two?
<!-- q: open id="3ea0f132" marks="7" -->

A forklift carries pallets over 100 m and comes back empty. It drives 50 m a minute. Picking up takes 1 minute, and so does putting down. There are 12 pallets an hour, and it is at work 80% of the time. How many forklifts are needed? How near must the two places be, so that one is enough? (7 marks)

<details><summary>Solution</summary>

**What we know:** $d = 100$ m, $v = 50$ m/min, 1 min twice, $R = 12$, $E = 0.8$. **What we want:** $T = ?$, $n = ?$, the new $d = ?$

$$\begin{aligned}
T &= t_{\text{up}} + t_{\text{down}} + \dfrac{2d}{v} &&\text{put the values in} \\
T &= 1 + 1 + \dfrac{2 \times 100}{50} &&\text{multiply on top} \\
T &= 1 + 1 + \dfrac{200}{50} &&\text{divide} \\
T &= 1 + 1 + 4 &&\text{add} \\
T &= \mathbf{6 \text{ min}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
n &= \dfrac{R\,T}{60\,E} &&\text{put the values in} \\
n &= \dfrac{12 \times 6}{60 \times 0.8} &&\text{multiply on top} \\
n &= \dfrac{72}{60 \times 0.8} &&\text{multiply below} \\
n &= \dfrac{72}{48} &&\text{divide} \\
n &= 1.5 &&\text{round up} \\
n &= \mathbf{2 \text{ forklifts}}
\end{aligned}$$

This earns (2 marks). For one forklift, put $n = 1$:

$$\begin{aligned}
n &= \dfrac{R\,T}{60\,E} &&\text{put the values in} \\
1 &= \dfrac{12\,T}{48} &&\text{multiply both sides by 48} \\
48 &= 12\,T &&\text{divide both sides by 12} \\
T &= 4 \text{ min}
\end{aligned}$$

$$\begin{aligned}
T &= t_{\text{up}} + t_{\text{down}} + \dfrac{2d}{v} &&\text{put the values in} \\
4 &= 1 + 1 + \dfrac{2d}{50} &&\text{add} \\
4 &= 2 + \dfrac{2d}{50} &&\text{take 2 from both sides} \\
2 &= \dfrac{2d}{50} &&\text{multiply both sides by 50} \\
100 &= 2d &&\text{divide both sides by 2} \\
d &= \mathbf{50 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

### (b) How big should a load be?
<!-- q: open id="2d0aef49" marks="4" -->

What is a unit load? Give one reason to make it bigger, and two reasons not to make it too big. (4 marks)

<details><summary>Solution</summary>

Many items that are put together, so that they are picked up and moved as one (1 mark). Bigger: fewer trips (1 mark). Not too big, any two (2 marks): it needs stronger machines and floors; it needs wider paths; the next worker waits until it is full; if it falls, more is broken.

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

### (c) Backs and boxes
<!-- q: open id="fab23685" marks="4" -->

People lift boxes in your store all day. Give four rules that protect them. (4 marks)

<details><summary>Solution</summary>

Any four (4 marks): keep loads between the knees and the shoulders; keep the box close to the body; don't twist while you lift; make the boxes light; roll or push instead of carrying; change tasks and rest; keep paths clear, and keep feet and trucks apart.

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

## Question 4

### (a) Two orders for one row
<!-- q: open id="43cdad02" marks="6" -->

The loads a day: A to B 50, B to C 30, C to D 40, D to B 20. The departments stand in a row, 10 m apart. Compare the order A, B, C, D with the order A, B, D, C. Which loads go backwards in each? (6 marks)

<details><summary>Solution</summary>

**What we know:** the loads, 10 m a place. **What we want:** $Z = ?$ for each order

| Step | Loads | A B C D: $d$ | $f\,d$ | A B D C: $d$ | $f\,d$ |
| :-- | --: | --: | --: | --: | --: |
| A → B | 50 | 10 | 500 | 10 | 500 |
| B → C | 30 | 10 | 300 | 20 | 600 |
| C → D | 40 | 10 | 400 | 10 | 400 |
| D → B | 20 | 20 | 400 | 10 | 200 |

$$\begin{aligned}
Z_1 &= \sum f\,d &&\text{put the first order in} \\
Z_1 &= 500 + 300 + 400 + 400 &&\text{add} \\
Z_1 &= \mathbf{1600 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
Z_2 &= \sum f\,d &&\text{put the second order in} \\
Z_2 &= 500 + 600 + 400 + 200 &&\text{add} \\
Z_2 &= \mathbf{1700 \text{ m}}
\end{aligned}$$

Those earn (4 marks). The first order is better by 100 m (1 mark). In the first, the 20 loads from D to B go backwards. In the second, these 20 and also the 40 from C to D do (1 mark).

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

</details>

### (b) A school in circles and lines
<!-- q: sketch id="832b9262" marks="5" -->

A small school has these letters: reception–office A, office–library E, reception–toilets I, library–store O, office–generator X. All other pairs are U. Draw the relationship diagram. (5 marks)

<details><summary>Solution</summary>

![Six circles. The reception and the office are joined by four lines, office and library by three, reception and toilets by two, library and store by one. A zigzag joins the office and the generator, which is far away.](../../facility-planning/images/s525-m3-school.svg)

**What to check in your drawing:**

- Four lines between reception and office, and these two are the closest pair (1 mark).
- Three lines for E, two for I and one for O (2 marks).
- A zigzag between office and generator (1 mark), and the generator stands far away (1 mark).

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

</details>

### (c) Try them all?
<!-- q: open id="fa5c3172" marks="4" -->

A computer checks 1,000 plans a second. How long does it need for all plans with 8 departments, and with 12? ($8! = 40{,}320$ and $12! = 479{,}001{,}600$.) What do we do instead? (4 marks)

<details><summary>Solution</summary>

**What we know:** 1,000 plans a second, $8!$ and $12!$ plans. **What we want:** $t = ?$ for each

$$\begin{aligned}
t &= \dfrac{\text{plans}}{\text{plans a second}} &&\text{put $8!$ in} \\
t &= \dfrac{40{,}320}{1000} &&\text{divide} \\
t &= \mathbf{40 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
t &= \dfrac{\text{plans}}{\text{plans a second}} &&\text{put $12!$ in} \\
t &= \dfrac{479{,}001{,}600}{1000} &&\text{divide} \\
t &= \mathbf{479{,}000 \text{ s}}
\end{aligned}$$

That is about five and a half days (3 marks). Instead we use a method that finds a good plan quickly, such as pairwise exchange from several starts (1 mark).

**Revise:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]]; [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

## Question 5

### (a) Departments change places
<!-- q: open id="294cd4d1" marks="6" -->

Three departments, P, Q and R, stand in a row in this order. Each is 16 m wide, so their centroids are 16 m apart. The trips a day: P–Q 30, P–R 50, Q–R 10. Moving a load costs ₦2 a metre. Find the cost a day, and the cost after CRAFT swaps P and Q. The swap of Q and R would give ₦3,840, and the swap of P and R changes nothing. What does CRAFT do? (6 marks)

<details><summary>Solution</summary>

**What we know:** the trips, 16 m between neighbours, $c = 2$ naira a metre. **What we want:** $Z = ?$ before and after

| Pair | $f$ | Before: $d$ | $f\,d$ | P and Q swapped: $d$ | $f\,d$ |
| :-- | --: | --: | --: | --: | --: |
| P–Q | 30 | 16 | 480 | 16 | 480 |
| P–R | 50 | 32 | 1600 | 16 | 800 |
| Q–R | 10 | 16 | 160 | 32 | 320 |

$$\begin{aligned}
Z &= c\sum f\,d &&\text{put the first plan in} \\
Z &= 2 \times (480 + 1600 + 160) &&\text{add the first two} \\
Z &= 2 \times (2080 + 160) &&\text{add} \\
Z &= 2 \times 2240 &&\text{multiply} \\
Z &= \mathbf{4480 \text{ naira}}
\end{aligned}$$

$$\begin{aligned}
Z &= c\sum f\,d &&\text{put the second plan in} \\
Z &= 2 \times (480 + 800 + 320) &&\text{add the first two} \\
Z &= 2 \times (1280 + 320) &&\text{add} \\
Z &= 2 \times 1600 &&\text{multiply} \\
Z &= \mathbf{3200 \text{ naira}}
\end{aligned}$$

Those earn (5 marks). It swaps P and Q, because that saves most. Then it looks at all swaps again (1 mark).

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

### (b) Which plan does ALDEP print?
<!-- q: open id="675f3161" marks="5" -->

In plan 1 these pairs touch: one A, two E and one I. In plan 2 these pairs touch: two A, one E and one X. Find both scores. How does ALDEP choose its first department, and why does it make many plans? (5 marks)

<details><summary>Solution</summary>

**What we know:** the letters of each plan. **What we want:** $S = ?$ of each

$$\begin{aligned}
S_1 &= A + E + E + I &&\text{put the scores in} \\
S_1 &= 64 + 16 + 16 + 4 &&\text{add} \\
S_1 &= \mathbf{100}
\end{aligned}$$

$$\begin{aligned}
S_2 &= A + A + E + X &&\text{put the scores in} \\
S_2 &= 64 + 64 + 16 - 1024 &&\text{add} \\
S_2 &= \mathbf{-880}
\end{aligned}$$

Those earn (3 marks). So plan 1 is printed. ALDEP picks the first department by chance (1 mark). A single plan could be bad luck, so it makes many and prints the good ones (1 mark).

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

### (c) "The computer says so"
<!-- q: open id="f2e98328" marks="4" -->

A consultant shows two plans. Plan 1 costs ₦50.2 million a year, and plan 2 costs ₦50.6 million. The trips were guessed, and may be wrong by 10%. The workers prefer plan 2. What do you say? (4 marks)

<details><summary>Solution</summary>

The two costs differ by less than 1% (1 mark). The trips are only known to 10%, so nobody can tell which plan is really cheaper (1 mark). Then other things decide, such as what the workers prefer, safety and room to change (1 mark). If it matters, count the trips properly first (1 mark).

**Revise:** [[facility-planning/05-computerised-layout-approaches|Computerised Layout Approaches]].

</details>

## Question 6

### (a) A room with two kinds of machine
<!-- q: open id="7eb6f4bc" marks="5" -->

A workshop gets 6 lathes, which need 8 m² each, and 4 drills, which need 5 m² each. The paths take 30% of the whole room. How big must the room be? A classmate takes the floor of the machines and adds 30%. What is wrong with that? (5 marks)

<details><summary>Solution</summary>

**What we know:** 6 of 8 m², 4 of 5 m², $a = 0.3$. **What we want:** floor for machines $F = ?$, room $A = ?$

$$\begin{aligned}
F &= n_1 s_1 + n_2 s_2 &&\text{put the values in} \\
F &= 6 \times 8 + 4 \times 5 &&\text{multiply the first pair} \\
F &= 48 + 4 \times 5 &&\text{multiply the second pair} \\
F &= 48 + 20 &&\text{add} \\
F &= 68 \text{ m}^2
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
A &= \dfrac{F}{1 - a} &&\text{put the values in} \\
A &= \dfrac{68}{1 - 0.3} &&\text{subtract below} \\
A &= \dfrac{68}{0.7} &&\text{divide} \\
A &= \mathbf{97.1 \text{ m}^2}
\end{aligned}$$

This earns (3 marks). The 30% belong to the **whole** room, not to the 68 m². The classmate gets 88.4 m², which is too small (1 mark).

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]].

</details>

### (b) Faster than the belt can go
<!-- q: open id="92b694c4" marks="5" -->

A conveyor brings 720 parts an hour, 0.5 m apart. Its top speed is 10 m a minute. Find its speed now. Next year the number of parts doubles. Can the belt do it with the same distance? What is the largest distance that still works? (5 marks)

<details><summary>Solution</summary>

**What we know:** 720 an hour, which is 12 a minute; $s = 0.5$ m; at most 10 m/min. **What we want:** $v = ?$ now and later, $s = ?$

$$\begin{aligned}
v &= r\,s &&\text{put the values of today in} \\
v &= 12 \times 0.5 &&\text{multiply} \\
v &= \mathbf{6 \text{ m/min}}
\end{aligned}$$

$$\begin{aligned}
v &= r\,s &&\text{put the values of next year in} \\
v &= 24 \times 0.5 &&\text{multiply} \\
v &= \mathbf{12 \text{ m/min}}
\end{aligned}$$

Those earn (3 marks). That is more than 10, so it can't. With $v = 10$:

$$\begin{aligned}
s &= \dfrac vr &&\text{put the values in} \\
s &= \dfrac{10}{24} &&\text{divide} \\
s &= \mathbf{0.417 \text{ m}}
\end{aligned}$$

This earns (2 marks). So the parts must sit closer, at most 0.417 m apart.

**Revise:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

### (c) A cold store for fish
<!-- q: open id="3c77677d" marks="5" -->

You must plan a cold store for fish near Epe. In which order do you decide the place, the layout and the handling? Give one question that belongs to each. Why must you go back to the layout after you choose the equipment? (5 marks)

<details><summary>Solution</summary>

First the place, then the layout, then the handling (1 mark). One question each, for example: is there power day and night, and a road for lorries? (1 mark) Can the fish that came first also leave first? (1 mark) Do we use trolleys or a forklift, and can it work in the cold? (1 mark) The equipment needs paths and doors of a certain width, so it changes the layout (1 mark).

**Revise:** [[facility-planning/02-facility-layout|Facility Layout]]; [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

</details>

## About this mock exam

We hold no past paper for SSG 525, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 525 mocks together touch every topic on the course page. The places, prices and trips are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg525_mocks.py`.
