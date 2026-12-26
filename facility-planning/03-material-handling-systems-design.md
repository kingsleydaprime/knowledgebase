---
id: c46b63b0-9076-461f-ad3a-47a06424a961
---

# Material Handling Systems Design

**The best way to move a thing is not to move it at all.**

## Before you start
<!-- bite: 68cc7c22-e69e-41e8-bda2-7c62f8c4c21b -->

- You know the kinds of layout and the mark $Z = \sum f\,d$: [[facility-planning/02-facility-layout|Facility Layout]].
- You know that a machine doesn't work all of the time, so we multiply by its efficiency (same lesson).

**After this lesson you will be able to:**

1. Ask the six questions that design any handling system.
2. Pack a unit load, and count the trips that it saves.
3. Find how many trucks you need, and how fast a conveyor must run.
4. Choose between hands, a truck and a conveyor by their cost.

## What material handling is
<!-- bite: 006627d0-106e-4412-a572-419457a1e842 -->

In the last lesson we gave Ngozi a good plan for her hall. But the cloth doesn't walk by itself. Somebody lifts it, carries it, puts it down, counts it and guards it. All of that is work, and none of it makes the shirt any better.

> **Material handling is the movement, storage, control and protection of materials and products, from the time they enter a facility until they leave it.**

Four words carry this definition. **Movement** and **storage** you can see. **Control** means that you know what you have, and where. **Protection** means that it arrives whole, dry and not stolen.

And a **material handling system** is all of it together: the loads, the machines that carry them, the shelves, the people and the information. In many factories it eats a good part of the cost, and the customer pays nothing extra for it. So the first aim is to need less of it.

![A bar for the time of one shirt in the factory. A thin part is real work on the shirt. The rest is moving and waiting.](images/mat-time.svg)

## Think of it like this
<!-- bite: 559e6573-1f08-4807-9951-2229f54fa4fd -->

There is a wedding, and 300 plates of rice must go from the kitchen to the tables. You can run with one plate, 300 times. You can take a tray with ten plates, and go 30 times. You can put the big pot on a trolley, and serve at the tables. Or you put the food in the middle of the hall, and the guests come by themselves!

Each step moves the same rice with less walking. That is the whole subject.

Where it stops matching: guests don't mind a crowd. In a factory, a tray that is too big makes the next worker wait until it is full.

## Six questions before you buy anything
<!-- bite: 8a220ed0-9ed8-47cb-ab2d-b06d466d7ce0 -->

People buy a forklift and then look for something to do with it. Turn it round. Ask, in this order:

1. **Why** move it at all? Could the two machines stand side by side?
2. **What** moves? Its size, its weight, how many, and whether it is wet, hot or easy to break.
3. **Where** from, and **where** to? How far, and is there a step or a low door?
4. **When?** A few at a time all day, or everything at eight in the morning?
5. **How?** Only now do we think about hands, trolleys and machines.
6. **Who?** Who drives it, and who repairs it?

The first four describe the **material** and the **move**. Together they lead you to the **method**. This is called the **material handling equation**:

$$\text{materials} + \text{moves} = \text{methods}$$

![Three circles in a row: materials (what), moves (where and when) and methods (how and who), with a question mark "why" standing in front of them.](images/mat-equation.svg)

## Ten principles
<!-- bite: c8517806-1362-4e09-b3c6-52c250a5dde9 -->

These come from the industry's own association in the United States. Learn them in three groups.

**Before you design:**

1. **Planning**: write down what is needed, before you buy.
2. **Standardisation**: use few kinds of boxes, pallets and machines.
3. **Work**: move less, and move shorter.

**While you design:**

4. **Ergonomics**: fit the task to the person. No twisting, no lifting from the floor.
5. **Unit load**: move many as one.
6. **Space**: use the height, and keep the paths free.
7. **System**: join receiving, storing, making, packing and sending into one flow.

**For the long run:**

8. **Automation**: let machines do it where that pays.
9. **Environment**: use less energy, and use boxes again.
10. **Life cycle cost**: count everything until you scrap it, not only the price.

## The unit load: many as one
<!-- bite: 89f7d536-88d6-4ecb-9228-ea15cef94962 -->

> **A unit load is a number of items that are put together, so that they can be picked up and moved as one.**

A crate of drinks, a pallet of cement, a container on a ship. The **pallet** is a flat wooden tray that a forklift can get its forks under.

How big should it be? A big load means fewer trips. But it is heavy, it needs a machine and wide paths, and the next worker waits until it is full. So make it as big as your equipment, your doors and your patience allow.

![Loose cartons on the left. On the right the same cartons on a pallet: nine in a layer and five layers high, with a forklift.](images/mat-unit.svg)

## Worked example 1: cartons on a pallet
<!-- bite: add213ca-049d-4a46-8dfc-4f0d3835a9c7 -->

A carton is 0.4 m long, 0.3 m wide and 0.25 m high, and it weighs 10 kg. The pallet is 1.2 m by 1.0 m. The load may be 1.25 m high. How many cartons go on one pallet, what do they weigh, and how many trips do 900 cartons need?

**What we know:** the sizes, 10 kg each, 900 cartons. **What we want:** cartons in a layer $a = ?$, on a pallet $k = ?$, mass $M = ?$, trips $n = ?$

Along the 1.2 m side, $1.2 \div 0.4 = 3$ fit. Along the 1.0 m side, $1.0 \div 0.3 = 3.33$, so only 3 whole ones fit.

$$\begin{aligned}
a &= \text{along the length} \times \text{along the width} &&\text{put the values in} \\
a &= 3 \times 3 &&\text{multiply} \\
a &= 9
\end{aligned}$$

In height, $1.25 \div 0.25 = 5$ layers.

$$\begin{aligned}
k &= a \times \text{layers} &&\text{put the values in} \\
k &= 9 \times 5 &&\text{multiply} \\
k &= \mathbf{45 \text{ cartons}}
\end{aligned}$$

$$\begin{aligned}
M &= k \times \text{mass of one} &&\text{put the values in} \\
M &= 45 \times 10 &&\text{multiply} \\
M &= \mathbf{450 \text{ kg}}
\end{aligned}$$

$$\begin{aligned}
n &= \dfrac{\text{all cartons}}{k} &&\text{put the values in} \\
n &= \dfrac{900}{45} &&\text{divide} \\
n &= \mathbf{20 \text{ trips}}
\end{aligned}$$

So 900 walks become 20 drives. (Turn the cartons the other way, and only $4 \times 2 = 8$ fit in a layer. Always try both.)

## The families of equipment
<!-- bite: c90789d5-26e4-49f5-aee2-17506ed44125 -->

| Family | Examples | Good when | Weak when |
| :-- | :-- | :-- | :-- |
| **Conveyors** | belt, roller, chute, overhead chain | the same road, all day, many loads | the road changes, or it blocks the path |
| **Cranes and hoists** | bridge crane, chain block | heavy things, inside one area | many small loads |
| **Industrial trucks** | hand trolley, pallet jack, forklift | different roads, now and then | very high numbers; they need drivers and paths |
| **Automated vehicles** | AGV, warehouse robot | the same roads, day and night | rough floors, few loads |
| **Storage** | shelves, racks, AS/RS | goods must wait | – |

- **AGV** is an **automated guided vehicle**: a cart without a driver, which follows a line, a magnet or a map.
- **AS/RS** is an **automated storage and retrieval system**: tall racks with a crane between them that puts boxes away and fetches them by itself.

Don't forget the cheapest one of all: a **chute**. The load slides down, and gravity sends no bill.

![Five small drawings: a roller conveyor, a bridge crane with a hook, a forklift, a cart without a driver on a line, and tall racks with a crane.](images/mat-family.svg)

## Which family? Look at the road
<!-- bite: 2cc2a408-3ab1-40fb-8e9a-823bd3167266 -->

Two questions sort them quickly. Is the **road** always the same? And do the loads come **all the time**, or now and then?

- Same road, all the time: a **conveyor**.
- Same area, heavy, now and then: a **crane**.
- Changing roads, now and then: a **truck**.
- Same roads, long hours, medium numbers: an **AGV**.

So the layout has already chosen half of it. A product layout has one fixed road, and asks for a conveyor. A process layout has a new road for each order, and asks for trucks. This is why you design the two together, and not one after the other.

![A square with the road from changing to fixed along the bottom, and the loads from few to many up the side. The truck is at the bottom left, the crane at the bottom right, the AGV in the middle and the conveyor at the top right.](images/mat-choose.svg)

## Worked example 2: how many forklifts?
<!-- bite: 7de18444-eaba-4f3a-a8cd-3c926f8c84fc -->

A forklift takes full pallets from packing to the gate, 60 m away, and comes back empty. It drives 80 m a minute. Picking up takes 0.5 minutes, and putting down takes 0.5 minutes. There are 40 pallets an hour, and a forklift is at work 80% of the time. How many are needed?

One full round is called a **cycle**. In an hour, one truck gives $60E$ minutes. So

$$T = t_{\text{up}} + t_{\text{down}} + \dfrac{2d}{v}, \qquad n = \dfrac{R\,T}{60\,E}$$

**What we know:** $d = 60$ m, $v = 80$ m/min, $t_{\text{up}} = t_{\text{down}} = 0.5$ min, $R = 40$ loads an hour, $E = 0.8$. **What we want:** $T = ?$, $n = ?$

$$\begin{aligned}
T &= t_{\text{up}} + t_{\text{down}} + \dfrac{2d}{v} &&\text{put the values in} \\
T &= 0.5 + 0.5 + \dfrac{2 \times 60}{80} &&\text{multiply on top} \\
T &= 0.5 + 0.5 + \dfrac{120}{80} &&\text{divide} \\
T &= 0.5 + 0.5 + 1.5 &&\text{add} \\
T &= \mathbf{2.5 \text{ min}}
\end{aligned}$$

$$\begin{aligned}
n &= \dfrac{R\,T}{60\,E} &&\text{put the values in} \\
n &= \dfrac{40 \times 2.5}{60 \times 0.8} &&\text{multiply on top} \\
n &= \dfrac{100}{60 \times 0.8} &&\text{multiply below} \\
n &= \dfrac{100}{48} &&\text{divide} \\
n &= 2.08 &&\text{round up} \\
n &= \mathbf{3 \text{ trucks}}
\end{aligned}$$

Two trucks almost manage it. That ".08" would cost Ngozi a whole forklift! So before she buys it, she asks for something cheaper. If the round took only 2.4 minutes, two would be enough. Move the packing table 4 m nearer to the gate.

![The round of a forklift as a ring: picking up 0.5, driving full 0.75, putting down 0.5 and driving empty 0.75 minutes.](images/mat-cycle.svg)

**Your turn.** Check the last claim: the distance is now 56 m. Find $T$ and $n$.

<details><summary>Check</summary>

**What we know:** $d = 56$ m, and the rest as before. **What we want:** $T = ?$, $n = ?$

$$\begin{aligned}
T &= t_{\text{up}} + t_{\text{down}} + \dfrac{2d}{v} &&\text{put the values in} \\
T &= 0.5 + 0.5 + \dfrac{2 \times 56}{80} &&\text{multiply on top} \\
T &= 0.5 + 0.5 + \dfrac{112}{80} &&\text{divide} \\
T &= 0.5 + 0.5 + 1.4 &&\text{add} \\
T &= \mathbf{2.4 \text{ min}}
\end{aligned}$$

$$\begin{aligned}
n &= \dfrac{R\,T}{60\,E} &&\text{put the values in} \\
n &= \dfrac{40 \times 2.4}{60 \times 0.8} &&\text{multiply on top} \\
n &= \dfrac{96}{60 \times 0.8} &&\text{multiply below} \\
n &= \dfrac{96}{48} &&\text{divide} \\
n &= \mathbf{2 \text{ trucks}}
\end{aligned}$$

Now both trucks are busy to the last minute, so one breakdown makes a queue. Exactly 2 is cheap, but it isn't comfortable.

</details>

## Worked example 3: how fast must the conveyor run?
<!-- bite: 3cba96a3-56cf-4dd2-8155-9a09434bf65f -->

On a conveyor, the loads sit at a fixed distance $s$ from each other, middle to middle. If $r$ loads must arrive each minute, the belt must move $r$ of these distances in a minute:

$$v = r\,s$$

600 boxes an hour go from sewing to packing. They sit 0.6 m apart, and the conveyor is 30 m long. Find the speed, the number of boxes on the belt, and the time that a box rides.

**What we know:** 600 boxes an hour, $s = 0.6$ m, $L = 30$ m. **What we want:** $r = ?$, $v = ?$, boxes on the belt $N = ?$, time $t = ?$

$$\begin{aligned}
r &= \dfrac{\text{boxes an hour}}{60} &&\text{put the value in} \\
r &= \dfrac{600}{60} &&\text{divide} \\
r &= 10 \text{ a minute}
\end{aligned}$$

$$\begin{aligned}
v &= r\,s &&\text{put the values in} \\
v &= 10 \times 0.6 &&\text{multiply} \\
v &= \mathbf{6 \text{ m/min}}
\end{aligned}$$

$$\begin{aligned}
N &= \dfrac Ls &&\text{put the values in} \\
N &= \dfrac{30}{0.6} &&\text{divide} \\
N &= \mathbf{50 \text{ boxes}}
\end{aligned}$$

$$\begin{aligned}
t &= \dfrac Lv &&\text{put the values in} \\
t &= \dfrac{30}{6} &&\text{divide} \\
t &= \mathbf{5 \text{ min}}
\end{aligned}$$

Look at the 50 boxes. They are work that you have paid for and can't sell yet. A conveyor is also a store that moves.

![A conveyor 30 metres long with boxes 0.6 metres apart, moving at 6 metres a minute.](images/mat-conveyor.svg)

## Worked example 4: hands, a truck or a conveyor?
<!-- bite: 630c7443-fc77-4833-8be6-b24706052eb3 -->

Every method has a **fixed** cost, which you pay each day even if nothing moves, and a cost for each **load**.

| Method | Fixed, a day | For each load |
| :-- | --: | --: |
| Hands and a trolley | ₦0 | ₦50 |
| Forklift | ₦6,000 | ₦20 |
| Conveyor | ₦24,000 | ₦2 |

From how many loads a day is the forklift cheaper than hands? And from how many is the conveyor cheaper than the forklift?

**What we know:** the table. **What we want:** the loads $n = ?$ at which two methods cost the same

$$\begin{aligned}
\text{hands} &= \text{forklift} &&\text{put the costs in} \\
50n &= 6000 + 20n &&\text{take $20n$ from both sides} \\
30n &= 6000 &&\text{divide both sides by 30} \\
n &= \mathbf{200 \text{ loads}}
\end{aligned}$$

$$\begin{aligned}
\text{forklift} &= \text{conveyor} &&\text{put the costs in} \\
6000 + 20n &= 24{,}000 + 2n &&\text{take $2n$ from both sides} \\
6000 + 18n &= 24{,}000 &&\text{take 6000 from both sides} \\
18n &= 18{,}000 &&\text{divide both sides by 18} \\
n &= \mathbf{1000 \text{ loads}}
\end{aligned}$$

So up to 200 loads a day use hands. From 200 to 1,000 use the forklift, and above that the conveyor. Ngozi has 300 loads. The salesman who wants to sell her a conveyor can go home.

![Cost against loads a day. The three straight lines start at 0, 6,000 and 24,000. They cross at 200 and at 1,000 loads.](images/mat-breakeven.svg)

## Worked example 5: a crane that moves two ways at once
<!-- bite: 7d05d253-756e-49c5-8874-5db1526fdf4c -->

In an AS/RS the crane drives along the rack and lifts **at the same time**. So a trip takes as long as the **slower** of the two:

$$t = \max\left(\dfrac{x}{v_x},\ \dfrac{y}{v_y}\right)$$

The crane drives at 2 m/s and lifts at 0.5 m/s. A box lies 30 m along and 6 m up. Picking up takes 10 s, and so does putting down. How long does it take to fetch the box, and how many can it fetch in an hour?

**What we know:** $x = 30$ m, $v_x = 2$ m/s, $y = 6$ m, $v_y = 0.5$ m/s, 10 s twice. **What we want:** $t = ?$, the round $T = ?$, boxes an hour $n = ?$

$$\begin{aligned}
t &= \max\left(\dfrac{x}{v_x},\ \dfrac{y}{v_y}\right) &&\text{put the values in} \\
t &= \max\left(\dfrac{30}{2},\ \dfrac{6}{0.5}\right) &&\text{divide the first} \\
t &= \max\left(15,\ \dfrac{6}{0.5}\right) &&\text{divide the second} \\
t &= \max(15,\ 12) &&\text{take the larger} \\
t &= \mathbf{15 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
T &= 2t + \text{up} + \text{down} &&\text{put the values in} \\
T &= 2 \times 15 + 10 + 10 &&\text{multiply} \\
T &= 30 + 10 + 10 &&\text{add} \\
T &= \mathbf{50 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
n &= \dfrac{3600}{T} &&\text{put the value in} \\
n &= \dfrac{3600}{50} &&\text{divide} \\
n &= \mathbf{72 \text{ boxes an hour}}
\end{aligned}$$

If it brings a new box **on the way in** and fetches one on the way back, it never drives empty. This is a **dual command** cycle, and good systems do it whenever they can.

![A rack with a crane. The box is 30 metres along and 6 metres up. Driving takes 15 seconds and lifting takes 12, at the same time.](images/mat-asrs.svg)

## When people do the lifting
<!-- bite: 301378fe-4ee9-48a8-bdc1-1cb3e4870981 -->

Most handling in the world is still done by hands and backs. A machine that you don't own can't replace them today, but good design can:

- Keep the load between the knees and the shoulders. Nothing starts on the floor.
- Keep it close to the body, and never twist while you lift.
- Make boxes light. Many guides take about 23 to 25 kg as the most for a fit person in the best posture, and much less when the load is far away or lifted often.
- Push rather than pull, and roll rather than carry.
- Mark the paths for trucks and for feet separately.

A tired worker drops things. So here safety and cost want the same.

## Designing the system, step by step
<!-- bite: 673d806a-d8f4-4978-8d0f-05d58d51836b -->

1. **Ask why.** Take away every move that you can.
2. **List the moves** that are left: what, from where, to where, how many a day.
3. **Choose the unit load.** It decides nearly everything after it.
4. **Choose a family** for each move, from the road and the numbers.
5. **Work out the size:** the number of trucks, or the speed of the conveyor.
6. **Compare the cost**, with repairs, energy, drivers and space.
7. **Check people and safety.** Then simulate the busiest hour.
8. **Go back to the layout.** A path for forklifts needs about 3 to 4 m, and your plan may have none.

Step 8 is a loop, and it is the honest part. The layout decides the handling, and the handling changes the layout.

![Eight steps in a ring. The last one, back to the layout, leads to the first.](images/mat-steps.svg)

## Material handling on one page
<!-- bite: 158ed85e-46ff-4c40-94a1-0ae338fdcf3a -->

1. **Ask:** why, what, where, when, how, who.
2. **Unit load:** whole boxes along each side, times the layers. Try both ways round. Check the weight.
3. **Round of a truck:** $T = t_{\text{up}} + t_{\text{down}} + \dfrac{2d}{v}$. **Trucks:** $n = \dfrac{R\,T}{60\,E}$, rounded up.
4. **Conveyor:** $v = r\,s$; on the belt $N = \dfrac Ls$.
5. **Cost:** the cheaper method changes where the two costs are equal.
6. **AS/RS:** $t = \max\left(\dfrac{x}{v_x}, \dfrac{y}{v_y}\right)$.
7. **Family:** a fixed road and many loads want a conveyor; changing roads want a truck.

**The traps:**

1. Forgetting the empty way back.
2. Mixing minutes, hours and seconds.
3. Buying a machine for the best day. Work it out for the busiest **hour**.
4. Adding the two times of an AS/RS crane. It moves both ways at once.
5. Making the move faster, when it could be taken away.

## Check your understanding
<!-- bite: 04203db7-6864-42e4-8141-1c5c0646488a -->

1. <!-- q: mcq id="ff686452" -->
   Which question comes first when you design a handling system?

   - [ ] Which forklift is the cheapest?
   - [x] Does this have to be moved at all?
   - [ ] Who will drive it?
   - [ ] How fast must it go?

   <details><summary>Answer</summary>

   Why move it at all? A move that you take away costs nothing, needs no machine and hurts nobody.

   </details>

2. <!-- q: mcq id="4574056e" -->
   Bottles go from the filling machine to the packing machine, 24 hours a day, always along the same road. What fits best?

   - [x] A conveyor
   - [ ] A forklift
   - [ ] A bridge crane
   - [ ] A hand trolley

   <details><summary>Answer</summary>

   A conveyor: the road is fixed, and the loads never stop.

   </details>

3. <!-- q: gap id="0acdff7b" answers="unit" -->
   Many items that are put together, so that they move as one, are called a ___ load.

   <details><summary>Answer</summary>

   Unit. A pallet of cartons is an example.

   </details>

4. <!-- q: open id="c440a62c" -->
   Why isn't the biggest possible unit load always the best? Give two reasons.

   <details><summary>Answer</summary>

   It needs stronger machines, wider paths and stronger floors. And the next station must wait until the load is full, so more half-finished work lies about and each piece waits longer.

   </details>

5. <!-- q: open id="784fde19" -->
   Why should the layout and the handling system be designed together?

   <details><summary>Answer</summary>

   The layout fixes the roads, so it decides which equipment fits: a line asks for a conveyor, a process layout for trucks. And the equipment needs room, such as wide paths for forklifts, so it changes the layout again.

   </details>

## Check your understanding: worked problems
<!-- bite: 7773f72c-ea06-48a0-bea0-1be0c826c3e6 -->

1. <!-- q: exact id="012ff73c" answer="48" -->
   Cartons of 0.5 m by 0.3 m, 0.2 m high, go on a pallet of 1.0 m by 1.2 m. The load may be 1.2 m high. How many cartons fit, with the 0.5 m side along the 1.0 m side?

   <details><summary>Answer</summary>

   **What we want:** $k = ?$ Along 1.0 m go 2, along 1.2 m go 4, and in height go 6 layers.

   $$\begin{aligned}
   k &= \text{length} \times \text{width} \times \text{layers} &&\text{put the values in} \\
   k &= 2 \times 4 \times 6 &&\text{multiply the first two} \\
   k &= 8 \times 6 &&\text{multiply} \\
   k &= \mathbf{48}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="3dea750d" answer="3" -->
   A truck needs 4 minutes for a full round. There are 30 loads an hour, and each truck works 75% of the time. How many trucks are needed?

   <details><summary>Answer</summary>

   **What we want:** $n = ?$

   $$\begin{aligned}
   n &= \dfrac{R\,T}{60\,E} &&\text{put the values in} \\
   n &= \dfrac{30 \times 4}{60 \times 0.75} &&\text{multiply on top} \\
   n &= \dfrac{120}{60 \times 0.75} &&\text{multiply below} \\
   n &= \dfrac{120}{45} &&\text{divide} \\
   n &= 2.67 &&\text{round up} \\
   n &= \mathbf{3}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="73523b9e" answer="12" -->
   A conveyor must bring 900 parts an hour. The parts sit 0.8 m apart, middle to middle. Find the speed of the belt in metres a minute.

   <details><summary>Answer</summary>

   **What we want:** $v = ?$ 900 an hour is 15 a minute.

   $$\begin{aligned}
   v &= r\,s &&\text{put the values in} \\
   v &= 15 \times 0.8 &&\text{multiply} \\
   v &= \mathbf{12 \text{ m/min}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="12ebf268" answer="400" -->
   Method A costs ₦3,000 a day and ₦25 for each load. Method B costs ₦9,000 a day and ₦10 for each load. At how many loads a day do they cost the same?

   <details><summary>Answer</summary>

   **What we want:** $n = ?$

   $$\begin{aligned}
   \text{A} &= \text{B} &&\text{put the costs in} \\
   3000 + 25n &= 9000 + 10n &&\text{take $10n$ from both sides} \\
   3000 + 15n &= 9000 &&\text{take 3000 from both sides} \\
   15n &= 6000 &&\text{divide both sides by 15} \\
   n &= \mathbf{400}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="874e78c0" answer="20" -->
   A storage crane drives at 1.5 m/s and lifts at 0.4 m/s, both at the same time. A box lies 24 m along and 8 m up. How many seconds does the crane need to reach it?

   <details><summary>Answer</summary>

   **What we want:** $t = ?$

   $$\begin{aligned}
   t &= \max\left(\dfrac{x}{v_x},\ \dfrac{y}{v_y}\right) &&\text{put the values in} \\
   t &= \max\left(\dfrac{24}{1.5},\ \dfrac{8}{0.4}\right) &&\text{divide the first} \\
   t &= \max\left(16,\ \dfrac{8}{0.4}\right) &&\text{divide the second} \\
   t &= \max(16,\ 20) &&\text{take the larger} \\
   t &= \mathbf{20 \text{ s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 2d3e86f2-0fed-419b-98e2-aff1c5ab8be7 -->

1. <!-- card: id="47a65044" --> What is material handling?

   <details><summary>Answer</summary>

   The movement, storage, control and protection of materials and products, from the time they enter a facility until they leave it.

   </details>

2. <!-- card: id="e0823094" --> What is a unit load?

   <details><summary>Answer</summary>

   Items that are put together, so that they can be picked up and moved as one.

   </details>

3. <!-- card: id="534d66c7" --> Name the six questions of handling design.

   <details><summary>Answer</summary>

   Why, what, where, when, how, who. "Why" comes first.

   </details>

4. <!-- card: id="3cd417a6" --> How do you find the speed of a conveyor?

   <details><summary>Answer</summary>

   Loads a minute times the distance between them: $v = r\,s$.

   </details>

5. <!-- card: id="1c194a7a" --> What is an AGV?

   <details><summary>Answer</summary>

   An automated guided vehicle: a cart that drives itself along a line, magnets or a map.

   </details>

## Practice — independent task
<!-- bite: 8bcb605c-8044-4f1f-8601-ab1005651975 -->

Go to a shop, a market stall or a school kitchen on the day the goods arrive. Ask first.

1. Follow one kind of goods from the gate to the shelf. Write down every time that somebody lifts it, carries it or puts it down.
2. For each step, write the distance and the number of trips.
3. Cross out every step that could disappear.
4. Design a unit load for the rest: which box, how many, how heavy?
5. Work out the trips before and after.

**Done when:** you have two lists of steps, before and after, and can say how many metres and how many liftings a day you saved.

## Before moving on
<!-- bite: c123f4cc-734d-40d2-b4cb-51c5130d4aa0 -->

You are done when you can, with the lesson closed:

- [ ] Ask the six questions in the right order.
- [ ] Pack a pallet, and count the trips.
- [ ] Find the number of trucks and the speed of a conveyor.
- [ ] Find where one method becomes cheaper than another.

With four rooms we could try two plans and look at them. With ten rooms there are more than three million plans. How do you find a good one without trying them all? **Next:** [[facility-planning/04-analytical-layout-procedures|Analytical Layout Procedures]].

## Related
<!-- bite: 6578ec86-847f-4fd9-abb9-f5780b0d0e91 -->

- [[operations-research/18-queueing-theory|Queueing Theory]]: how long loads wait for a truck
- [[human-factors-and-ergonomics/index|Human Factors and Ergonomics]]: lifting that doesn't hurt

## About this lesson
<!-- bite: 7177f30e-a130-4ea7-a487-aa74f5fa17a9 -->

**Level:** Beginner. **Covers:** material handling and its principles, the material handling equation, unit loads, the families of equipment, truck cycles and the number of trucks, conveyor speed, break-even between methods, the travel time of an AS/RS crane, manual lifting, and the steps of a design. Part of the SSG 525 (Facility Planning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. The ten principles are those of the Material Handling Institute in the United States, in our own words. The weights and path widths are rough guides: check the rules of your country. All prices are made up. Every worked number is checked, and every picture drawn, by `scripts/diagrams/material_handling.py`.
