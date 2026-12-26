---
id: e86477d4-a314-4d63-8dbe-f8eb4a471648
---

# Facility Layout

**Two factories can own the same machines and the same workers, and one of them still finishes twice as much.**

## Before you start
<!-- bite: 7ce24b7f-b489-422e-80a8-ee04a7bf54e6 -->

- You know what this subject decides: [[facility-planning/00-introduction|Introduction to Facility Planning]].
- You can add, multiply and divide decimals. That is all the maths here.

**After this lesson you will be able to:**

1. Name the four kinds of layout, and choose one for a job.
2. Work out how many machines, and how much floor, a job needs.
3. Balance a line of workers, so that nobody waits and nobody drowns.
4. Compare two layouts with one number.

## What a facility layout is
<!-- bite: 2e25099a-ae03-4d8d-88a2-4be00ddf3ca9 -->

Ngozi has rented a hall in Aba. She will sew school uniforms there. She has a store for cloth, tables for cutting, sewing machines, irons and a place for packing. Now, where does each thing go? She can push the machines in wherever they fit. Or she can think for one afternoon.

> **Facility layout is the arrangement of the departments, machines, workplaces, stores and paths inside a facility, so that people, materials and information move through it safely and at the least cost.**

"Facility" is only a big word for the place where the work is done: a factory, a hospital, a school, a shop. And the layout isn't only about machines. The paths, the toilets, the doors and the place where goods wait are all part of it.

Why does the afternoon matter? Because the cloth will walk the same road every day, for years. If the road is 30 m too long, you pay for those 30 m a thousand times a week, and nobody sends you a bill for it.

![Two plans of the same hall. In the first the road of the cloth crosses itself three times. In the second it goes round once, from the store to the packing table.](images/lay-two.svg)

## Think of it like this
<!-- bite: f547bbca-794b-4fa2-9b75-da9ee71e3b2b -->

Watch two women fry akara at two stalls. The first has the batter on her left, the pan in front of her, the paper on her right and the money box beside it. She hardly moves her feet. The second keeps the batter under the table and the paper behind her. She turns, bends and turns back, for every single customer. By evening she has sold less, and her back hurts.

Both have the same pan. Only the **places** are different.

Where it stops matching: at a stall one person does everything, and can move the bowl tomorrow. In a factory a hundred people depend on each other, and a machine that is bolted to the floor stays there.

## The principles of a good layout
<!-- bite: f19ea079-251c-4a90-baa3-7b72b6ad9bbf -->

1. **Everything fits together.** People, machines, materials and services are planned as one thing.
2. **Shortest road.** What moves most, moves least far.
3. **Flow.** Work goes forward, in the order in which it is done. It doesn't come back, and roads don't cross.
4. **Use the height too.** You rent the air above the floor as well. Shelves are cheaper than another hall.
5. **Safety and comfort.** Clear paths, light, air, and two ways out.
6. **Room to change.** Next year there will be another product.
7. **Easy to see.** A person who stands in the middle can tell what is waiting, and where.

You can't have all seven at once. The shortest road may bring the iron too close to the cloth store, and then safety wins.

How do you notice a bad layout? Heaps of half-finished work, people who walk around with empty hands, things that get lost, and roads where two trolleys meet and one must go back.

![A hall from above with seven numbered signs: one flow, a short road, no crossing, high shelves, a clear path with two exits, an empty place for later, and an open view.](images/lay-principles.svg)

## Product layout: a line for one thing
<!-- bite: 086bf769-81c5-4690-8522-f3cee94b40a4 -->

Put the machines in the order of the work, one behind the other. The product runs down the line, and each station does one small job. This is a **product layout**, also called a **line** or **flow-shop** layout. Think of sachet water, cars, or a canteen queue where you push your tray along.

- **Good:** very fast, very little waiting, easy to learn, short roads.
- **Bad:** one broken machine stops everybody. The line can make only this product. The work is boring.

Choose it when you make **a lot of one thing**.

## Process layout: put the same kind together
<!-- bite: 4c7bba83-1fc1-4419-8367-b24689398373 -->

Put all cutting tables in one room, all sewing machines in another, all irons in a third. Each order goes only to the rooms that it needs. This is a **process layout**, also called a **functional** or **job-shop** layout. A hospital works like this: X-ray here, laboratory there, and every patient takes a different road.

- **Good:** it can make almost anything. When one machine breaks, use the one beside it.
- **Bad:** long roads, much waiting, and somebody must plan every order.

Choose it when you make **many different things, a few of each**.

![On top a product layout: five stations in a row with one straight arrow. Below a process layout: rooms with the same machines together, and two orders that take different roads.](images/lay-line-shop.svg)

## Two more: the fixed place and the cell
<!-- bite: 6a69afb1-b162-4d2e-b4d5-988766396edf -->

**Fixed-position layout:** the product is too big to move, so it stays, and the people and the tools come to it. A ship, a bridge, a house. The hard part is the timing: if the roof comes before the walls are up, it lies in the way.

**Cellular layout:** a **cell** is a small group of **different** machines that together make one **family** of similar parts. It is a tiny line inside a big shop, often bent into a U, so that one person can reach several machines. You get nearly the speed of a line, and nearly the freedom of a shop. To build cells, you first sort your products into families. That sorting is called **group technology**.

Real factories mix all four. Ngozi may have a line for white shirts, a cell for skirts and trousers, and one table in the corner for a bishop's robe. That is a **hybrid layout**.

![On the left a ship stays in the middle, and people and tools come to it. On the right a cell in the shape of a U, with a cutter, two machines and an iron round one worker.](images/lay-fixed-cell.svg)

## Which one? Count how many, and how many kinds
<!-- bite: cdc56e1c-6027-484c-800c-b0b241b68134 -->

Two questions decide nearly everything. **How many** pieces do you make (volume)? And how many **different** things (variety)?

| | Few kinds | Many kinds |
| :-- | :-- | :-- |
| **Large numbers** | product layout | cells, or a mix |
| **Small numbers** | fixed place, if it is too big to move | process layout |

You can see it in one picture. For each product, draw a bar as high as the number that you make, and put the highest bar first. This is a **P–Q chart** (product and quantity). The tall bars on the left want a line. The long, low tail on the right wants a process layout. What is in between wants cells.

![Eight products with bars from 900 down to 10 a week. The first two are marked as a line, the next three as cells, and the last three as a process layout.](images/lay-pq.svg)

## Worked example 1: three jobs, three layouts
<!-- bite: 309ca593-fc7a-4edd-a6a7-ef2cb78761b7 -->

Which layout fits, and why? (a) A plant fills 40,000 sachets of water a day, and nothing else. (b) A workshop repairs whatever people bring: fridges, fans, radios. (c) A yard builds two fishing boats a year.

**What we know:** the number and the kinds. **What we want:** the layout of each

1. **(a)** One product, a huge number: a **product layout**. Wash, fill, seal, pack, in a row.
2. **(b)** Many kinds, one of each: a **process layout**. A bench for testing, one for soldering, one for motors.
3. **(c)** Two pieces, too big to move: a **fixed-position layout**.

**Your turn.** A bakery makes 12 kinds of cake, 30 of each a day. All of them need the same mixer, oven and icing table, in this order. What would you choose?

<details><summary>Check</summary>

A **cell**. The 12 cakes are one family, because they need the same machines in the same order. Bend the mixer, the oven and the table into a U, with one or two bakers inside. A line for each cake would stand idle nearly all day.

</details>

## How many machines do we need?
<!-- bite: 3a49a791-3246-46b3-bf3f-dbea8ae1de05 -->

First add up the work: the number of pieces times the minutes for each. Then ask how many minutes one machine really gives you in a day. It never gives all of them, because it breaks down, waits and is cleaned.

$$n = \dfrac{D\,t}{60\,H\,E}$$

- $D$ is the number of pieces a day, and $t$ is the minutes for each piece.
- $H$ is the hours a day, so $60H$ is the minutes a day.
- $E$ is the **efficiency**: the part of the time in which the machine really works, from 0 to 1.

Always round **up**. Nobody sells three quarters of a machine.

![A day of 480 minutes as a bar. 384 minutes are useful, and 96 are lost to breakdowns, waiting and cleaning.](images/lay-day.svg)

## Worked example 2: Ngozi's sewing machines
<!-- bite: 5e3933e1-a2bb-4881-8288-5928cb96b6ff -->

Ngozi must make 1,200 shirts a day. Each one needs 6 minutes on a sewing machine. The hall works 8 hours, and the machines run 80% of the time. How many machines does she need?

**What we know:** $D = 1200$, $t = 6$ min, $H = 8$ h, $E = 0.8$. **What we want:** $n = ?$

$$\begin{aligned}
n &= \dfrac{D\,t}{60\,H\,E} &&\text{put the values in} \\
n &= \dfrac{1200 \times 6}{60 \times 8 \times 0.8} &&\text{multiply on top} \\
n &= \dfrac{7200}{60 \times 8 \times 0.8} &&\text{multiply the first two below} \\
n &= \dfrac{7200}{480 \times 0.8} &&\text{multiply below} \\
n &= \dfrac{7200}{384} &&\text{divide} \\
n &= 18.75 &&\text{round up} \\
n &= \mathbf{19 \text{ machines}}
\end{aligned}$$

**Your turn.** She also needs irons. Each shirt takes 2 minutes, and an iron is in use 75% of the time. How many irons?

<details><summary>Check</summary>

**What we know:** $D = 1200$, $t = 2$ min, $H = 8$ h, $E = 0.75$. **What we want:** $n = ?$

$$\begin{aligned}
n &= \dfrac{D\,t}{60\,H\,E} &&\text{put the values in} \\
n &= \dfrac{1200 \times 2}{60 \times 8 \times 0.75} &&\text{multiply on top} \\
n &= \dfrac{2400}{60 \times 8 \times 0.75} &&\text{multiply the first two below} \\
n &= \dfrac{2400}{480 \times 0.75} &&\text{multiply below} \\
n &= \dfrac{2400}{360} &&\text{divide} \\
n &= 6.67 &&\text{round up} \\
n &= \mathbf{7 \text{ irons}}
\end{aligned}$$

</details>

## Worked example 3: how much floor?
<!-- bite: 67d85bed-658f-4392-8068-dce1a3e809c9 -->

A machine doesn't only need the floor that it stands on. The worker sits there, the cloth waits on one side, and the finished work on the other. And then come the paths. Paths are given as a share $a$ of the **whole** room, so

$$A = \dfrac{n\,s}{1 - a}$$

where $s$ is the floor for one workplace with everything round it.

Each of Ngozi's 19 machines needs 1.5 m² for the machine and 2.5 m² for the worker and the cloth. The paths take 20% of the room.

**What we know:** $n = 19$, 1.5 m² and 2.5 m², $a = 0.2$. **What we want:** $s = ?$, $A = ?$

$$\begin{aligned}
s &= \text{machine} + \text{worker and cloth} &&\text{put the values in} \\
s &= 1.5 + 2.5 &&\text{add} \\
s &= 4 \text{ m}^2
\end{aligned}$$

$$\begin{aligned}
A &= \dfrac{n\,s}{1 - a} &&\text{put the values in} \\
A &= \dfrac{19 \times 4}{1 - 0.2} &&\text{multiply on top} \\
A &= \dfrac{76}{1 - 0.2} &&\text{subtract below} \\
A &= \dfrac{76}{0.8} &&\text{divide} \\
A &= \mathbf{95 \text{ m}^2}
\end{aligned}$$

Many people take 76 and add 20%, which gives 91.2. That is too little: then the paths are only a sixth of the room, not a fifth.

![One workplace of 4 square metres with machine, chair and two heaps of cloth. Beside it the room of 95 square metres: 76 for workplaces and 19 for paths.](images/lay-space.svg)

## Balancing a line: the beat
<!-- bite: 050a1530-52d9-44c8-91c0-6e2a66bb6c67 -->

On a line everybody passes the work on at the same moment, like people who dance to one drum. How long is one beat? That depends on the customer. If she wants 320 skirts in 480 minutes, then one skirt must come off the end every 1.5 minutes. This is the **takt time**, also called the **cycle time** that we may use:

$$C = \dfrac{\text{minutes a day}}{\text{pieces a day}}$$

Now share the small tasks among the stations. Two rules:

1. No station may have more work than $C$.
2. A task may start only when the tasks before it are done.

And two numbers tell you how good it is. $\sum t$ is the time of all tasks together:

$$n_{\min} = \dfrac{\sum t}{C} \text{ (rounded up)}, \qquad E = \dfrac{\sum t}{n\,C}$$

$n_{\min}$ is the fewest stations that could ever do it. $E$ is the **balance efficiency**: how much of the paid time is work. The rest is people who wait for the drum.

## Worked example 4: a line for skirts
<!-- bite: 35d19d44-a8ab-41c2-b092-9cf05284031b -->

320 skirts must be made in 480 minutes. The tasks:

| Task | Minutes | Must come after |
| :-- | --: | :-- |
| A: cut | 0.8 | – |
| B: sew the sides | 0.6 | A |
| C: sew the waist | 0.9 | A |
| D: join both | 0.5 | B, C |
| E: hem | 0.7 | D |
| F: iron | 0.7 | E |

**What we know:** the tasks, 480 min, 320 skirts. **What we want:** $C = ?$, $n_{\min} = ?$, the stations, $E = ?$

$$\begin{aligned}
C &= \dfrac{\text{minutes a day}}{\text{pieces a day}} &&\text{put the values in} \\
C &= \dfrac{480}{320} &&\text{divide} \\
C &= \mathbf{1.5 \text{ min}}
\end{aligned}$$

All six tasks together take 4.2 minutes.

$$\begin{aligned}
n_{\min} &= \dfrac{\sum t}{C} &&\text{put the values in} \\
n_{\min} &= \dfrac{4.2}{1.5} &&\text{divide} \\
n_{\min} &= 2.8 &&\text{round up} \\
n_{\min} &= \mathbf{3 \text{ stations}}
\end{aligned}$$

**Fill the stations.** Take the tasks that are ready. Give the station the longest one that still fits. When nothing fits, open the next station.

| Station | What is ready | Take | Time used | Left |
| :-- | :-- | :-- | --: | --: |
| 1 | A | A (0.8) | 0.8 | 0.7 |
| 1 | B, C | B (0.6), since C is too long | 1.4 | 0.1 |
| 2 | C | C (0.9) | 0.9 | 0.6 |
| 2 | D | D (0.5) | 1.4 | 0.1 |
| 3 | E | E (0.7) | 0.7 | 0.8 |
| 3 | F | F (0.7) | 1.4 | 0.1 |

Three stations, and three is the fewest possible. So this is the best there is.

$$\begin{aligned}
E &= \dfrac{\sum t}{n\,C} &&\text{put the values in} \\
E &= \dfrac{4.2}{3 \times 1.5} &&\text{multiply below} \\
E &= \dfrac{4.2}{4.5} &&\text{divide} \\
E &= 0.933 &&\text{turn into per cent} \\
E &= \mathbf{93.3\%}
\end{aligned}$$

![The six tasks as boxes with arrows. A and B lie in station 1, C and D in station 2, E and F in station 3. Under them three bars of 1.4 minutes below the line of 1.5.](images/lay-line-balance.svg)

## How far does everything walk?
<!-- bite: babbac3b-9799-4504-8778-bec2980a5887 -->

In a hall you can't walk through machines. You go along one path, turn, and go along the next. So we measure like a taxi in a city with straight streets:

$$d = |x_1 - x_2| + |y_1 - y_2|$$

This is the **rectilinear distance**. The two bars mean "without the minus sign". We measure from the middle of one department to the middle of the other.

Now give the whole layout one mark. For each pair of departments, multiply the number of trips $f$ by the distance $d$, and add them all up:

$$Z = \sum f\,d$$

A small $Z$ is good. It is the number of metres that the loads travel in a day.

![Two points in a hall. The straight line goes through a machine. The road goes 10 metres to the right and 10 metres up, which is 20 metres.](images/lay-distance.svg)

## Worked example 5: which plan is better?
<!-- bite: cb6c685c-7bc3-4e04-a967-e30a3156be00 -->

Ngozi's hall has four rooms, each 10 m by 10 m. Every day there are 20 trips from the store to cutting, 30 from cutting to sewing, 30 from sewing to packing, and 10 from packing to the store. In plan 1, sewing is beside the store, and cutting lies diagonally across. In plan 2, sewing and cutting have changed places.

**What we know:** the trips; rooms side by side are 10 m apart, and rooms across the corner 20 m. **What we want:** $Z = ?$ for each plan

| Trip | Trips $f$ | Plan 1: $d$ | $f\,d$ | Plan 2: $d$ | $f\,d$ |
| :-- | --: | --: | --: | --: | --: |
| store to cutting | 20 | 20 | 400 | 10 | 200 |
| cutting to sewing | 30 | 10 | 300 | 10 | 300 |
| sewing to packing | 30 | 20 | 600 | 10 | 300 |
| packing to store | 10 | 10 | 100 | 10 | 100 |

$$\begin{aligned}
Z_1 &= \sum f\,d &&\text{put plan 1 in} \\
Z_1 &= 400 + 300 + 600 + 100 &&\text{add} \\
Z_1 &= \mathbf{1400 \text{ m a day}}
\end{aligned}$$

$$\begin{aligned}
Z_2 &= \sum f\,d &&\text{put plan 2 in} \\
Z_2 &= 200 + 300 + 300 + 100 &&\text{add} \\
Z_2 &= \mathbf{900 \text{ m a day}}
\end{aligned}$$

Two rooms changed places, and 500 m a day are gone. It cost nothing, because it happened on paper.

![Two plans of four rooms. In plan 1 two of the roads run across the corner. In plan 2 the cloth goes round the square and every road is 10 metres.](images/lay-ex5.svg)

## Facility layout on one page
<!-- bite: 17f587d6-c479-4156-a5b4-60dbe31c2a67 -->

1. **Product layout:** many of one thing. **Process:** many kinds. **Fixed place:** too big to move. **Cell:** one family.
2. **Machines:** $n = \dfrac{D\,t}{60\,H\,E}$, rounded up.
3. **Floor:** $A = \dfrac{n\,s}{1 - a}$. Divide by $1 - a$; don't add $a$.
4. **Beat of a line:** $C = \dfrac{\text{minutes}}{\text{pieces}}$.
5. **Fewest stations:** $\dfrac{\sum t}{C}$, rounded up. **Efficiency:** $\dfrac{\sum t}{n\,C}$.
6. **Distance:** $|x_1 - x_2| + |y_1 - y_2|$, from middle to middle.
7. **Mark of a layout:** $Z = \sum f\,d$. Smaller is better.

**The traps:**

1. Rounding machines or stations to the nearest number. Always round up.
2. Choosing a line because it looks modern. With many kinds it stands still.
3. Counting only the floor under the machines.
4. Measuring straight through the walls.
5. Forgetting that $Z$ counts metres and nothing else. It doesn't smell the gas, and it doesn't hear the noise.

## Check your understanding
<!-- bite: 91adf89b-aaaa-4327-9853-aac5dfd46524 -->

1. <!-- q: mcq id="003a75e7" -->
   A garage repairs all kinds of cars. There is one place for paint, one for tyres and one for engines, and each car goes only where it must. Which layout is this?

   - [ ] Product layout
   - [x] Process layout
   - [ ] Fixed-position layout
   - [ ] Cellular layout

   <details><summary>Answer</summary>

   A process layout: the same kind of work is together, and each car takes its own road.

   </details>

2. <!-- q: gap id="78097d92" answers="family;U" -->
   A cell is a group of different machines that makes one ___ of similar parts. It is often bent into the shape of the letter ___, so that one person can reach several machines.

   <details><summary>Answer</summary>

   Family, U.

   </details>

3. <!-- q: mcq id="f4a3bab7" -->
   What stops a whole product layout most easily?

   - [x] One broken machine
   - [ ] A new kind of order for one customer
   - [ ] A long path between two rooms
   - [ ] A worker who can do several jobs

   <details><summary>Answer</summary>

   One broken machine. Every station waits for the one before it.

   </details>

4. <!-- q: open id="fc07b388" -->
   Name four principles of a good layout, and say for each what goes wrong without it.

   <details><summary>Answer</summary>

   Any four, for example: shortest road (loads travel for nothing); flow in one direction (roads cross and work comes back); use of the height (you rent more floor than you need); safety (blocked paths, no second way out); room to change (every new product means a new hall); easy to see (work gets lost in heaps).

   </details>

5. <!-- q: open id="e6ea0967" -->
   Why is a hospital laid out by process and not as a line?

   <details><summary>Answer</summary>

   Every patient needs something different: one an X-ray, another blood tests, a third only a doctor. A line needs everybody to take the same steps in the same order. With rooms by kind, each patient goes only where they must, and costly machines are shared by all.

   </details>

## Check your understanding: worked problems
<!-- bite: 5efc9050-51c4-4a13-801d-84ee0d505061 -->

1. <!-- q: exact id="36d8dc85" answer="9" -->
   A workshop makes 500 chairs a day. Each one needs 6 minutes on a drill. The workshop works 8 hours, and a drill is busy 70% of the time. How many drills are needed?

   <details><summary>Answer</summary>

   **What we want:** $n = ?$

   $$\begin{aligned}
   n &= \dfrac{D\,t}{60\,H\,E} &&\text{put the values in} \\
   n &= \dfrac{500 \times 6}{60 \times 8 \times 0.7} &&\text{multiply on top} \\
   n &= \dfrac{3000}{60 \times 8 \times 0.7} &&\text{multiply the first two below} \\
   n &= \dfrac{3000}{480 \times 0.7} &&\text{multiply below} \\
   n &= \dfrac{3000}{336} &&\text{divide} \\
   n &= 8.93 &&\text{round up} \\
   n &= \mathbf{9}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="0393408c" answer="80" -->
   Twelve workplaces need 5 m² each. Paths take 25% of the whole room. How big must the room be, in m²?

   <details><summary>Answer</summary>

   **What we want:** $A = ?$

   $$\begin{aligned}
   A &= \dfrac{n\,s}{1 - a} &&\text{put the values in} \\
   A &= \dfrac{12 \times 5}{1 - 0.25} &&\text{multiply on top} \\
   A &= \dfrac{60}{1 - 0.25} &&\text{subtract below} \\
   A &= \dfrac{60}{0.75} &&\text{divide} \\
   A &= \mathbf{80 \text{ m}^2}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="0bd05817" answer="2" -->
   A line must give 210 lamps in 420 minutes. Find the takt time in minutes.

   <details><summary>Answer</summary>

   **What we want:** $C = ?$

   $$\begin{aligned}
   C &= \dfrac{\text{minutes a day}}{\text{pieces a day}} &&\text{put the values in} \\
   C &= \dfrac{420}{210} &&\text{divide} \\
   C &= \mathbf{2 \text{ min}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="ebe53ca6" answer="87.5" accept="0.875|87.5%" -->
   The tasks of a line take 7 minutes together. It has 4 stations and a takt time of 2 minutes. Find the balance efficiency in per cent.

   <details><summary>Answer</summary>

   **What we want:** $E = ?$

   $$\begin{aligned}
   E &= \dfrac{\sum t}{n\,C} &&\text{put the values in} \\
   E &= \dfrac{7}{4 \times 2} &&\text{multiply below} \\
   E &= \dfrac{7}{8} &&\text{divide} \\
   E &= 0.875 &&\text{turn into per cent} \\
   E &= \mathbf{87.5\%}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="c066508d" answer="650" -->
   Three departments have their middles at A (0, 0), B (10, 0) and C (10, 15), in metres. There are 20 trips a day from A to B, 10 from B to C, and 12 from A to C. Find $Z = \sum f\,d$ with rectilinear distances, in metres a day.

   <details><summary>Answer</summary>

   **What we want:** $Z = ?$ The distances are 10 m (A to B), 15 m (B to C) and 25 m (A to C).

   $$\begin{aligned}
   Z &= \sum f\,d &&\text{put the values in} \\
   Z &= 20 \times 10 + 10 \times 15 + 12 \times 25 &&\text{multiply the first pair} \\
   Z &= 200 + 10 \times 15 + 12 \times 25 &&\text{multiply the second pair} \\
   Z &= 200 + 150 + 12 \times 25 &&\text{multiply the third pair} \\
   Z &= 200 + 150 + 300 &&\text{add} \\
   Z &= \mathbf{650 \text{ m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: ca007ece-011e-4fa1-ae33-d0c6a993fbe7 -->

1. <!-- card: id="85fca1f9" --> Name the four kinds of layout.

   <details><summary>Answer</summary>

   Product (line), process (functional), fixed-position, and cellular.

   </details>

2. <!-- card: id="aba801d4" --> What is takt time?

   <details><summary>Answer</summary>

   The minutes that you have, divided by the pieces that the customer wants. One piece must come off the line in every takt.

   </details>

3. <!-- card: id="aec33792" --> How do you find the efficiency of a balanced line?

   <details><summary>Answer</summary>

   The time of all tasks, divided by the stations times the takt time: $E = \dfrac{\sum t}{n\,C}$.

   </details>

4. <!-- card: id="34637423" --> What is the rectilinear distance?

   <details><summary>Answer</summary>

   The distance along two streets that meet at a right angle: $|x_1 - x_2| + |y_1 - y_2|$.

   </details>

5. <!-- card: id="f099ef01" --> What does a P–Q chart show?

   <details><summary>Answer</summary>

   How many you make of each product, with the largest first. It tells you what wants a line and what wants a process layout.

   </details>

## Practice — independent task
<!-- bite: 0af012e7-84eb-44fd-be8c-57c6acc2fc1b -->

Lay out a real place: a kitchen, a barber's shop, a phone repair stall or a school library.

1. Measure it with steps, and draw it on squared paper.
2. Watch it for 20 minutes. List the places, and count the trips between each pair.
3. Work out $Z = \sum f\,d$ for the place as it is.
4. Cut the furniture out of paper, move it, and try three other plans. Work out $Z$ for each.
5. For your best plan, write down one thing that $Z$ didn't see, such as heat, noise or a blocked door.

**Done when:** you have two drawings side by side, two values of $Z$, and one sentence that you could say to the owner.

## Before moving on
<!-- bite: 162523e1-afa5-4122-9d6b-a0a3394f8927 -->

You are done when you can, with the lesson closed:

- [ ] Choose one of four layouts for a job, and give the reason.
- [ ] Find the number of machines and the floor.
- [ ] Balance a small line, and find its efficiency.
- [ ] Give two plans a mark, and say which is better.

We counted trips, and never asked what a trip **is**. Does somebody carry one shirt, or does a machine carry four hundred? **Next:** [[facility-planning/03-material-handling-systems-design|Material Handling Systems Design]].

## Related
<!-- bite: 4bf64e62-f16d-4d8d-9f17-ecfbf4d1b1a8 -->

- [[planning-and-scheduling/index|Planning and Scheduling]]: when each job is done, once you know where
- [[human-factors-and-ergonomics/index|Human Factors and Ergonomics]]: a workplace that fits the person

## About this lesson
<!-- bite: e391b454-5c88-45b7-ba75-fbd6f1a1a865 -->

**Level:** Beginner. **Covers:** facility layout, the principles of a good layout, product, process, fixed-position and cellular layouts, the P–Q chart, the number of machines, floor space, takt time and line balancing, rectilinear distance, and the flow-distance mark of a layout. Part of the SSG 525 (Facility Planning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Ngozi's factory and its numbers are made up. Every worked number is checked, and every picture drawn, by `scripts/diagrams/facility_layout.py`.
