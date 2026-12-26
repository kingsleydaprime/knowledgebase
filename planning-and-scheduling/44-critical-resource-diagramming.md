---
id: d117345c-07fc-474a-82b6-5de344f58812
---

# Critical Resource Diagramming

**A plan can have every job in the right order and still fail, because one person was needed in two places.**

## Before you start
<!-- bite: bdf4d1da-23b3-4418-a147-5159584e2340 -->

- You can find ES, EF, LS, LF and float: [[planning-and-scheduling/14-critical-path-method-1|Critical Path Method 1]] and [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].
- It helps to know what resource loading is: [[planning-and-scheduling/27-resources-1|Resources 1]].

**After this lesson you will be able to:**

1. Draw a critical resource diagram from a list of jobs and the people who do them.
2. Find the critical resources, the bottleneck nodes and the burst nodes.
3. Choose the best order for a person or a machine that many jobs need.
4. Say whether it pays to bring in a second one.

## What critical resource diagramming is
<!-- bite: 141678e9-e4b7-42f3-a86b-0c4252ffe742 -->

Ada is a carpenter. On Monday the plan says "make the counter", and it also says "fix the roof". Both jobs are ready, both boxes look correct, and there is only one Ada. Which job does she do first? A network of jobs can't tell you, because it never mentions her.

So let us draw the workers instead.

> **Critical resource diagramming is a method that extends the critical path method by drawing each resource unit as a node, so that the plan shows which resources depend on each other and which ones decide the finish time.**

Big sentence, small idea: put names in the boxes. Let us open the hard words:

1. **Resource unit**: one person, one machine or one tool that does work. Ada is one unit. Two carpenters are two units.
2. **Node**: a box in the diagram.
3. **Depend on**: have to wait for.

The drawing itself is called a **critical resource diagram**, or **CRD**.

![Two drawings of the same two jobs. In the activity diagram, Make counter and Fix roof have no arrow between them. In the resource diagram both boxes say Ada, and a dashed arrow joins them.](images/cr-two-ways.svg)

## Think of it like this
<!-- bite: 637cc006-f8a9-461c-885f-a6e65107f116 -->

Your house has one bathroom, and four people are leaving for work and school. Each person has their own morning: bathe, dress, eat, go. On paper, every morning takes 40 minutes. But the bathroom takes one person at a time, so the last person is late, even though nobody was slow.

If you want everybody out early, you don't tell people to eat faster. You look at the bathroom, and at who enters it first.

Where it stops matching: at home, whoever shouts loudest enters first. In a project we work out which order finishes earliest.

## Terms used in critical resource diagramming
<!-- bite: c08b676e-258e-45a1-915e-96a0a289cea6 -->

1. **Job arrow**: This is an arrow that comes from the work itself. The roof can't go up before its frame is welded.
2. **Resource arrow**: This is an arrow between two jobs of the same resource. It says "she finishes this one, then she starts that one".
3. **Critical resource**: This is a resource with a job on the critical path. If it is late, the whole project is late.
4. **Bottleneck node**: This is a node where two or more arrows meet. It waits for everybody before it.
5. **Burst node**: This is a node that two or more arrows leave. Everybody after it waits for it.
6. **Resource schedule chart**: This is a bar chart with one row for each resource instead of one row for each job.
7. **Utilisation**: This is the share of the project time that a resource spends working.

![On the left, three boxes send arrows into one box, which is a bottleneck node. On the right, one box sends arrows to three boxes, which is a burst node.](images/cr-kinds.svg)

## The food stall
<!-- bite: 3b894c92-9495-45b7-8a32-f34cfc9c2571 -->

Four people are building a food stall for a campus fair.

| Who | Job | Days | After |
| :-- | :-- | --: | :-- |
| Bayo | Weld frame | 2 | — |
| Ada | Make counter | 3 | — |
| Ada | Fix roof | 2 | Weld frame |
| Chidi | Wire lights | 1 | Fix roof |
| Dele | Paint | 2 | Make counter, Wire lights |

Ada appears twice. That is allowed: a resource gets one box for each job it does.

Now draw it:

1. Draw a box for each row, with the name on top and the job under it.
2. Draw the job arrows from the "After" column.
3. Look for names that appear twice. Ada can't do both jobs at once, so join her two boxes with a resource arrow.

Which way should Ada's arrow point? Let her make the counter first, since on day 0 there is no frame to put a roof on.

![The food stall diagram. Bayo and Ada start. A dashed arrow joins Ada's counter to Ada's roof. The roof leads to Chidi's lights, and the lights and the counter both lead to Dele's painting.](images/cr-stall.svg)

## Reading the arrows
<!-- bite: 4e540719-c4a6-45ac-95cb-f9957430ae33 -->

Count the arrows at each box:

- **Ada, Fix roof** has two arrows coming in: from Bayo, and from her own counter. It is a bottleneck node.
- **Dele, Paint** has two coming in as well. It is also a bottleneck node.
- **Ada, Make counter** has two going out: to her roof and to Dele. It is a burst node.

Why bother to find them? A bottleneck node waits for the slowest of many people, so it is where delays gather. A burst node passes its delay to many people. So give both kinds the earliest place you can, and visit them first when you check the site.

## Worked example 1: the times of the stall
<!-- bite: c7973796-012c-469d-b114-6d86e877d9bd -->

**What we know:** the stall diagram, with times in days. **What we want:** ES, EF, LS, LF and float of every box $= ?$, and the finish $= ?$

Nothing new here. It is the same forward and backward pass:

$$ES = \max(EF \text{ of the boxes before}), \qquad EF = ES + t$$

$$LF = \min(LS \text{ of the boxes after}), \qquad LS = LF - t$$

Take the interesting box, Ada's roof. Two arrows come in:

$$\begin{aligned}
ES &= \max(EF_\text{frame},\ EF_\text{counter}) &&\text{put the values in} \\
ES &= \max(2,\ 3) &&\text{take the bigger one} \\
ES &= \mathbf{3}
\end{aligned}$$

The frame was ready on day 2. It lies there for a day, because Ada is still at the counter. An ordinary network of jobs would have said 2.

| Who | Job | $t$ | ES | EF | LS | LF | Float |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| Bayo | Weld frame | 2 | 0 | 2 | 1 | 3 | 1 |
| Ada | Make counter | 3 | 0 | 3 | 0 | 3 | **0** |
| Ada | Fix roof | 2 | 3 | 5 | 3 | 5 | **0** |
| Chidi | Wire lights | 1 | 5 | 6 | 5 | 6 | **0** |
| Dele | Paint | 2 | 6 | 8 | 6 | 8 | **0** |

The stall is ready on **day 8**.

## Who is critical?
<!-- bite: ffa291c6-5621-48b2-9efe-95a4c8ccbe8d -->

Follow the boxes with zero float: Ada, Ada, Chidi, Dele. They are the **critical resources**. Bayo has one day to spare, so he is not one of them.

![The food stall diagram with its times. Ada's counter, Ada's roof, Chidi's lights and Dele's painting are red, with zero float. Bayo's welding is blue, with one day of float.](images/cr-stall-times.svg)

One warning. A person is critical because of a particular job. If Ada had a third small job with four days of float, that job could wait, even though Ada is a critical resource.

## One row for each person
<!-- bite: ae2e3aca-f64c-4411-b0e1-0b7566789b9f -->

Dele asks, "Which days should I come?" He doesn't want arrows. He wants his own line on a chart. So turn the times into a **resource schedule chart**: one row for each person, with a bar for each job.

![A bar chart with one row each for Bayo, Ada, Chidi and Dele. Ada's row has two bars, from day 0 to 3 and from day 3 to 5. Dele works from day 6 to day 8.](images/cr-stall-chart.svg)

Two bars in one row must never overlap. If they do, a resource arrow is missing.

The chart also shows who stands idle. How much of the 8 days does Ada work?

$$\begin{aligned}
\text{utilisation} &= \dfrac{\text{days worked}}{\text{project days}} \times 100\% &&\text{put the values in} \\
\text{utilisation} &= \dfrac{5}{8} \times 100\% &&\text{divide} \\
\text{utilisation} &= 0.625 \times 100\% &&\text{multiply} \\
\text{utilisation} &= \mathbf{62.5\%}
\end{aligned}$$

Bayo works 2 days out of 8, which is 25%. He could serve another project from day 2.

## The method on one page
<!-- bite: 31591156-b0ca-4d00-b26d-5ff6a63ffd96 -->

1. **List** every job with who does it, how long it takes, and what comes before it.
2. **Draw** one box for each job, with the name of the resource on top.
3. **Job arrows** first, from the "After" column.
4. **Resource arrows** next: join the boxes with the same name, one after the other.
5. **Forward pass**: the biggest EF. **Backward pass**: the smallest LS.
6. **Zero float** gives the critical resources.
7. **Try the other order** for a resource with many jobs, and keep the one that finishes first.
8. **Draw the chart**, one row for each resource, and check that no bars overlap.

**Traps:**

- Two carpenters are two names. Don't join their boxes with a resource arrow.
- If the jobs already follow each other, the job arrow is enough. Don't draw a second one.
- The job that is ready first is not always the best one to do first.

## Worked example 2: turn the arrow round
<!-- bite: 3f7871bb-d904-49e1-8bea-aae260a749c7 -->

What if Ada fixes the roof first, and makes the counter after it?

**What we know:** weld 2, roof 2, counter 3, lights 1, paint 2, all in days; Ada's order is roof, then counter. **What we want:** finish $= ?$

$$\begin{aligned}
ES_\text{paint} &= \max(EF_\text{counter},\ EF_\text{lights}) &&\text{write each EF as a path of days} \\
ES_\text{paint} &= \max(2 + 2 + 3,\ 2 + 2 + 1) &&\text{add along each path} \\
ES_\text{paint} &= \max(7,\ 5) &&\text{take the bigger one} \\
ES_\text{paint} &= \mathbf{7}
\end{aligned}$$

$$\begin{aligned}
\text{finish} &= ES_\text{paint} + t_\text{paint} &&\text{put the values in} \\
\text{finish} &= 7 + 2 &&\text{add} \\
\text{finish} &= \mathbf{9 \text{ days}}
\end{aligned}$$

Same people, same jobs, and one day later. Ada stood waiting for the frame on days 0 to 2, and that time never came back.

![Two resource schedule charts. With the counter first, Ada works from day 0 to day 5 and the stall is ready on day 8. With the roof first, Ada waits two days and the stall is ready on day 9.](images/cr-order.svg)

## Your turn: food packs for a party
<!-- bite: b9b31c95-2d10-40e2-8164-098d1d6ff7e3 -->

| Who | Job | Hours | After |
| :-- | :-- | --: | :-- |
| Sade | Buy food | 2 | — |
| Funke | Wash pots | 1 | — |
| Funke | Cook rice | 3 | Buy food |
| Bola | Fry meat | 2 | Buy food |
| Sade | Pack | 1 | Cook rice, Fry meat |

Funke washes the pots before she cooks. Draw the diagram, find the times, and name the critical resources.

<details><summary>Check</summary>

Funke needs a resource arrow from Wash pots to Cook rice. Sade doesn't need one: her two jobs already follow each other through the cooking.

| Who | Job | $t$ | ES | EF | LS | LF | Float |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| Sade | Buy food | 2 | 0 | 2 | 0 | 2 | **0** |
| Funke | Wash pots | 1 | 0 | 1 | 1 | 2 | 1 |
| Funke | Cook rice | 3 | 2 | 5 | 2 | 5 | **0** |
| Bola | Fry meat | 2 | 2 | 4 | 3 | 5 | 1 |
| Sade | Pack | 1 | 5 | 6 | 5 | 6 | **0** |

The food is ready after **6 hours**. The critical resources are Sade and Funke. Cook rice and Pack are bottleneck nodes, and Buy food is a burst node.

![The food pack diagram. Sade's shopping, Funke's cooking and Sade's packing are red with zero float. A dashed arrow joins Funke's washing to her cooking.](images/cr-food.svg)

</details>

## Worked example 3: two houses, one mixer
<!-- bite: 927b7d98-7c0c-4a75-a5d3-17785e8beeb9 -->

A resource can be a machine, and it can serve two projects. A contractor has two houses and **one concrete mixer**. Each house has its own crew.

| House | Dig | Pour (mixer) | Walls |
| :-- | --: | --: | --: |
| X | 2 days | 3 days | 4 days |
| Y | 3 days | 2 days | 6 days |

House X is ready for the mixer on day 2, and house Y on day 3. Surely X goes first? Let us try both.

**What we know:** the days in the table, with one mixer. **What we want:** the finish for each order $= ?$

**X first.** The mixer leaves X on day $2 + 3 = 5$. Then house Y pours and builds:

$$\begin{aligned}
\text{finish} &= 5 + t_\text{pour} + t_\text{walls} &&\text{put in the days of Y} \\
\text{finish} &= 5 + 2 + 6 &&\text{add} \\
\text{finish} &= \mathbf{13 \text{ days}}
\end{aligned}$$

**Y first.** The mixer waits for Y until day 3, and leaves on day $3 + 2 = 5$. Then house X pours and builds:

$$\begin{aligned}
\text{finish} &= 5 + t_\text{pour} + t_\text{walls} &&\text{put in the days of X} \\
\text{finish} &= 5 + 3 + 4 &&\text{add} \\
\text{finish} &= \mathbf{12 \text{ days}}
\end{aligned}$$

House Y itself is done on day $5 + 6 = 11$, so both houses are finished by day 12.

**Y first is better**, even though the mixer stands idle for one more day at the start. Y has the longest work after the mixer, so it should leave the mixer early.

![Two resource schedule charts for the mixer and the two crews. With house X first, the walls of Y end on day 13. With house Y first, the walls of X end on day 12.](images/cr-mixer-chart.svg)

## The mixer's diagram
<!-- bite: e02c5ef6-f21d-4e8d-8b04-b7447c29d4e0 -->

Here is the better order, with Y poured first, and its times.

| Who | Job | $t$ | ES | EF | LS | LF | Float |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| Crew X | Dig X | 2 | 0 | 2 | 3 | 5 | 3 |
| Crew Y | Dig Y | 3 | 0 | 3 | 0 | 3 | **0** |
| Mixer | Pour Y | 2 | 3 | 5 | 3 | 5 | **0** |
| Mixer | Pour X | 3 | 5 | 8 | 5 | 8 | **0** |
| Crew X | Walls X | 4 | 8 | 12 | 8 | 12 | **0** |
| Crew Y | Walls Y | 6 | 5 | 11 | 6 | 12 | 1 |

![The diagram of the two houses. The red path goes from digging Y, to pouring Y, along the mixer's dashed arrow to pouring X, and then to the walls of X.](images/cr-mixer.svg)

Look at the red path. It starts in house Y and ends in house X. No work joins the two houses. The mixer does. If crew Y digs slowly, house X is late, and the people of house X will wonder what they did wrong.

## Worked example 4: should we hire a second carpenter?
<!-- bite: 2e81fa1a-298e-44ff-8d27-c4dba2f3d1c6 -->

Go back to the stall. Another carpenter, Emeka, can fix the roof while Ada makes the counter. He costs ₦15,000 more than Ada would for the same work. Each day the stall opens earlier, it earns ₦20,000. Is he worth it?

**What we know:** weld 2, roof 2, lights 1, paint 2, counter 3 (days); extra pay ₦15,000; ₦20,000 for each day saved; finish with one carpenter 8 days. **What we want:** new finish $= ?$, gain $= ?$

With two carpenters the resource arrow disappears:

$$\begin{aligned}
ES_\text{paint} &= \max(EF_\text{lights},\ EF_\text{counter}) &&\text{write the lights as a path of days} \\
ES_\text{paint} &= \max(2 + 2 + 1,\ 3) &&\text{add along the path} \\
ES_\text{paint} &= \max(5,\ 3) &&\text{take the bigger one} \\
ES_\text{paint} &= \mathbf{5}
\end{aligned}$$

Painting takes 2 days, so the stall is ready on **day 7**. That saves 1 day.

$$\begin{aligned}
\text{gain} &= \text{days saved} \times 20{,}000 - \text{extra pay} &&\text{put the values in} \\
\text{gain} &= 1 \times 20{,}000 - 15{,}000 &&\text{multiply} \\
\text{gain} &= 20{,}000 - 15{,}000 &&\text{subtract} \\
\text{gain} &= \mathbf{₦5{,}000}
\end{aligned}$$

Yes, hire him. But look at what happened to Ada:

![The stall with Emeka on the roof. The red path is now Bayo, Emeka, Chidi and Dele. Ada's counter has two days of float.](images/cr-second.svg)

She now has 2 days of float, and Bayo has become critical. When you help one critical resource, another one takes its place. So a third carpenter would save nothing at all.

## Common pitfalls
<!-- bite: 1e24d9a6-0fa7-4483-85f7-6fe4aef632a9 -->

1. **Forgetting the resource arrow.** The plan then promises 7 days with one Ada, and nobody finds out until she is late.
2. **Starting whatever is ready first.** In the mixer example, that order was a day slower. Try the other one.
3. **Adding people to a job that isn't critical.** Bayo has a day of float, so a second welder doesn't bring the finish forward.
4. **Keeping everybody busy.** A machine at 100% has no room for a surprise. The aim is an early finish, not tired workers.
5. **Forgetting to look again after a change.** Each change can move the critical path to another person.

## Check your understanding
<!-- bite: 571f2524-2217-4b08-b0ca-770d530f72d9 -->

1. <!-- q: mcq id="851d658a" -->
   What does a box stand for in a critical resource diagram?

   - [ ] A date in the project
   - [x] A resource, at one of its jobs
   - [ ] The cost of a job
   - [ ] The end of an activity

   <details><summary>Answer</summary>

   A resource at one of its jobs. A person with three jobs has three boxes.

   </details>

2. <!-- q: mcq id="90e29f1f" -->
   Two jobs have nothing to do with each other, but the same crane does both. What do you draw between them?

   - [ ] Nothing, since neither job needs the other
   - [x] A resource arrow
   - [ ] A job arrow in each direction

   <details><summary>Answer</summary>

   A resource arrow. The crane must finish one job before it starts the other.

   </details>

3. <!-- q: gap id="ca4a8e89" answers="bottleneck;burst" -->
   A node where three arrows meet is a ___ node. A node that three arrows leave is a ___ node.

   <details><summary>Answer</summary>

   Bottleneck, burst. The first waits for many, and the second keeps many waiting.

   </details>

4. <!-- q: mcq id="a653674c" -->
   In a resource schedule chart, the driver's row has a bar from day 2 to day 6 and another from day 5 to day 7. What does it tell you?

   - [ ] The driver is a critical resource
   - [ ] The driver has one day of float
   - [x] The plan can't work, because the driver is needed in two places

   <details><summary>Answer</summary>

   From day 5 to day 6 the driver has two jobs. A resource arrow is missing, so draw it and work out the times again.

   </details>

5. <!-- q: open id="ab61df3b" -->
   A manager adds a second electrician, and the project doesn't finish any earlier. Give two possible reasons.

   <details><summary>Answer</summary>

   The electrician may not have been a critical resource, so there was float already. Or the electrician was critical, but another path with the same length, or nearly the same, became critical straight away.

   </details>

## Check your understanding: worked problems
<!-- bite: f7c231c7-4877-4902-b9f0-1943803a3526 -->

1. <!-- q: exact id="fbd75048" answer="9" -->
   One plumber, Tayo, has two jobs: fix the tank (4 days, can start on day 0) and lay the pipes (3 days, can start on day 1). After the pipes, a tiler works for 2 days. Nothing follows the tank. If Tayo fixes the tank first, on what day does the tiler finish?

   <details><summary>Answer</summary>

   **What we know:** tank 4 days, pipes 3 days, tiles 2 days; Tayo does the tank first. **What we want:** finish $= ?$

   $$\begin{aligned}
   \text{finish} &= t_\text{tank} + t_\text{pipes} + t_\text{tiles} &&\text{put the values in} \\
   \text{finish} &= 4 + 3 + 2 &&\text{add} \\
   \text{finish} &= \mathbf{9 \text{ days}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="6153ecf6" answer="8" -->
   One plumber, Tayo, has two jobs: fix the tank (4 days, can start on day 0) and lay the pipes (3 days, can start on day 1). After the pipes, a tiler works for 2 days. Nothing follows the tank. If Tayo lays the pipes first, on what day is **everything** finished?

   <details><summary>Answer</summary>

   **What we know:** pipes from day 1 for 3 days, then tank 4 days and tiles 2 days side by side. **What we want:** finish $= ?$

   $$\begin{aligned}
   EF_\text{pipes} &= ES + t &&\text{put the values in} \\
   EF_\text{pipes} &= 1 + 3 &&\text{add} \\
   EF_\text{pipes} &= 4
   \end{aligned}$$

   $$\begin{aligned}
   \text{finish} &= EF_\text{pipes} + \max(t_\text{tank},\ t_\text{tiles}) &&\text{put the values in} \\
   \text{finish} &= 4 + \max(4,\ 2) &&\text{take the bigger one} \\
   \text{finish} &= 4 + 4 &&\text{add} \\
   \text{finish} &= \mathbf{8 \text{ days}}
   \end{aligned}$$

   The tiler is done on day 6, and the tank on day 8. This order is a day better than doing the tank first.

   </details>

3. <!-- q: exact id="0bb4b15f" answer="70" -->
   A crane works for 14 days in a project that lasts 20 days. What is its utilisation, in percent?

   <details><summary>Answer</summary>

   **What we know:** 14 days worked, 20 project days. **What we want:** utilisation $= ?$

   $$\begin{aligned}
   \text{utilisation} &= \dfrac{\text{days worked}}{\text{project days}} \times 100\% &&\text{put the values in} \\
   \text{utilisation} &= \dfrac{14}{20} \times 100\% &&\text{divide} \\
   \text{utilisation} &= 0.7 \times 100\% &&\text{multiply} \\
   \text{utilisation} &= \mathbf{70\%}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="fa69ff78" answer="14000" accept="14,000" -->
   Hiring a second drill costs ₦46,000. It makes a project finish 3 days earlier, and each day saved is worth ₦20,000. How much do you gain, in naira?

   <details><summary>Answer</summary>

   **What we know:** 3 days saved, ₦20,000 a day, ₦46,000 for the drill. **What we want:** gain $= ?$

   $$\begin{aligned}
   \text{gain} &= \text{days saved} \times \text{value of a day} - \text{cost} &&\text{put the values in} \\
   \text{gain} &= 3 \times 20{,}000 - 46{,}000 &&\text{multiply} \\
   \text{gain} &= 60{,}000 - 46{,}000 &&\text{subtract} \\
   \text{gain} &= \mathbf{₦14{,}000}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 87dc6f44-8848-4d9a-9740-54bb8c1b3754 -->

1. <!-- card: id="b912a035" --> What does each node of a critical resource diagram show?

   <details><summary>Answer</summary>

   One resource unit at one of its jobs, with the time the job takes.

   </details>

2. <!-- card: id="3715a881" --> When do you draw a resource arrow?

   <details><summary>Answer</summary>

   When one resource does two jobs that the work itself doesn't put in order.

   </details>

3. <!-- card: id="47b5bc0e" --> What is a critical resource?

   <details><summary>Answer</summary>

   A resource with a job on the critical path. If it is late, the project is late.

   </details>

4. <!-- card: id="dd3d90db" --> What is the difference between a bottleneck node and a burst node?

   <details><summary>Answer</summary>

   Two or more arrows meet at a bottleneck node. Two or more arrows leave a burst node.

   </details>

5. <!-- card: id="317b9a21" --> What must never happen in one row of a resource schedule chart?

   <details><summary>Answer</summary>

   Two bars overlapping. The resource would be in two places at once.

   </details>

## Practice — independent task
<!-- bite: 0b616365-4263-4ae5-bb83-a3891e812019 -->

Plan a small job that you and two other people could really do, such as cooking for a birthday or painting a room. Use at least six jobs, and give one person three of them.

1. List the jobs with names, times and what comes before each one.
2. Draw the critical resource diagram, with the resource arrows dashed.
3. Find the times and the critical resources.
4. Change the order of the busiest person's jobs, and work out the finish again.

**Done when:** no row of your resource schedule chart has overlapping bars, and you can say which order is better and by how much.

## Before moving on
<!-- bite: fa0f07d3-104b-4b07-b88a-342dc4ef5f4f -->

You are done when you can, with the lesson closed:

- [ ] Say what a box and each kind of arrow mean.
- [ ] Find the times and the critical resources of a diagram.
- [ ] Test two orders for one shared machine.
- [ ] Decide whether a second resource pays for itself.

You can now plan the work, the time, the money and the people. That is the whole subject, well done! **Next:** practise on the [[planning-and-scheduling/ssg-513-question-bank|SSG 513 question bank]].

## Related
<!-- bite: da201139-cbc5-4b46-876c-a661b3a8da27 -->

- [[planning-and-scheduling/32-brooks-algorithm-1|Brooks' Algorithm 1]]: a rule for choosing who goes first when many jobs share many workers
- [[planning-and-scheduling/29-smoothing-and-levelling|Resource Smoothing and Levelling]]: moving jobs inside their float so that fewer workers are needed at once

## About this lesson
<!-- bite: 4e230782-5df6-4939-922f-1f262cfe7613 -->

**Level:** Foundation. **Covers:** critical resource diagrams, critical resources, bottleneck and burst nodes, resource schedule charts, ordering a shared resource, and paying for a second one. Part of the LAG-SSG 565 (Techniques of Planning and Scheduling) outline in the [[unilag-ccmas-systems-engineering/index|CCMAS Systems Engineering]] course guide. The method is Adedeji Badiru's, from "Activity-resource assignments using critical resource diagramming" (*Project Management Journal*, 1993). The projects here are made up. Every answer is checked, and every picture drawn, by `scripts/diagrams/critical_resource.py`.
