---
id: 8c524992-56dd-4f64-9795-e08f7a698b66
---

# System Dynamics: Stocks, Flows and Causal Loops

**System dynamics is a way of modelling a system by its aggregate quantities (how many students, how much money, how much water) rather than by its individual entities, with feedback loops deciding how those quantities change.**

## Before you start
<!-- bite: b7c1b2cb-8562-4b28-98f7-d772301fb374 -->

You should have read [[systems-simulation/06-types-and-components-of-simulation-models|06 — Types and Components of Simulation Models]]: the difference between discrete and continuous models.

After this lesson you will be able to:

1. draw a causal loop diagram, mark each link + or −, and say whether each loop is reinforcing or balancing;
2. turn a loop into a stock-and-flow model, $dS/dt = \text{inflow} - \text{outflow}$;
3. step a stock forward by hand with Euler's method, and find where a balancing loop settles.

## What system dynamics is
<!-- bite: b878a436-a4d5-41b6-8e0c-fcd2f6f2badd -->

How do you model a whole university, where nobody tracks one student? You track the totals instead. They change continuously, and the **feedback loops** between them decide how.

It is the continuous cousin of discrete-event simulation. Discrete-event simulation follows each customer through a queue; system dynamics asks how the total number of customers rises and falls over months or years. Use it for policy questions: what happens to the student population if admissions grow by 10% a year?

## Think of it like this
<!-- bite: ae457635-2fb4-4d1a-a39f-54f04b4a41b7 -->

A bathtub. The water in the tub is the **stock**. The tap is the **inflow** and the drain is the **outflow**. The level only changes through those two, and it rises when the tap runs faster than the drain empties.

Now add feedback: the fuller the tub, the faster the water drains, because the pressure at the drain is higher. That loop pulls the level towards a steady value. That is the whole of system dynamics in one picture.

## Stocks and flows
<!-- bite: d6854404-234c-414f-9090-7dff3ef12775 -->

1. A **stock** is an amount that builds up: students enrolled, money in an account, water in a tank. You can count it at one instant.
2. A **flow** is a rate that changes a stock: admissions per year, graduations per year. You can only measure it over time.
3. A stock changes only through its flows: $\dfrac{dS}{dt} = \text{inflow} - \text{outflow}$. This is the flow balance from lesson 05.
4. A **cloud** at the end of a flow means "from or to outside the model": we don't track where new students come from.

![Stock-and-flow diagram: the stock Students is filled by the inflow admissions, 2500 a year, and drained by the outflow graduations, students divided by 4 a year.](images/ss-06a-stock-flow.svg)

## Causal links and their signs
<!-- bite: 9750006c-8fb1-4998-8f2e-edae7dd1d8f0 -->

A **causal loop diagram** shows what affects what, with an arrow from cause to effect. Each arrow gets a sign:

- **+** when the two move the **same** way: more admissions, more students (and fewer admissions, fewer students);
- **−** when they move **opposite** ways: more crowding, fewer admissions.

A **loop** is a closed chain of arrows. Count its − links:

- an **even** number (zero included) makes a **reinforcing loop (R)**: a change feeds itself and grows, like interest on savings;
- an **odd** number makes a **balancing loop (B)**: a change is pushed back, like a thermostat.

## Worked example 1: the student population
<!-- bite: 5ae65c07-9b75-499f-925b-41fc411c2c78 -->

**Formula.** Loop type: count the − links; even means reinforcing, odd means balancing.

**What we know:** admissions raise the number of students (+). More students mean more crowding relative to capacity (+). More crowding makes the university admit fewer (−). Separately, more students mean more graduations a year (+), and graduations reduce the number of students (−). **What we want:** the type of each loop.

**Put in the values:** loop 1, admissions → students → crowding → admissions, has signs +, +, −: **one** − link, odd, so it is **balancing (B1)**. Loop 2, students → graduations → students, has +, −: one − link, so it is **balancing (B2)** too.

Both loops hold the population in check. Without them, nothing would stop it growing.

## Seeing worked example 1
<!-- bite: d364198e-7b21-48d7-9cc9-61bb3663cdec -->

![Causal loop diagram for a university: admissions raise the student population (+), the population raises crowding (+), and crowding lowers admissions (minus), a balancing loop B1; the population raises graduations (+), and graduations lower the population (minus), a second balancing loop B2.](images/ss-06a-we1-loops.svg)

## Worked example 2: stepping the stock by hand
<!-- bite: 220ed30d-7d39-4fc7-babb-e4bb4a899c2d -->

**Euler's method** steps a stock forward in small jumps of time $\Delta t$: work out the flows from the stock now, treat them as fixed for one step, and add the net flow times $\Delta t$.

**Formula.** $S_{\text{next}} = S + \Delta t\,(\text{inflow} - \text{outflow})$. Here graduation $= S/4$ a year, because students stay four years on average.

**What we know:** $S_0 = 8000$ students, admissions 2500 a year, $\Delta t = 1$ year. **What we want:** the stock after 1, 2 and 3 years, and where it is heading.

**Put in the values:**

- Year 1: $8000 + (2500 - 2000) = \mathbf{8500}$.
- Year 2: $8500 + (2500 - 2125) = \mathbf{8875}$.
- Year 3: $8875 + (2500 - 2218.75) = \mathbf{9156.25}$.

It is heading for the level where inflow equals outflow: $2500 = S/4$, so $S = \mathbf{10\,000}$. The exact solution is $S = 10\,000 - 2000e^{-t/4}$, which gives 9055 at year 3. One-year steps run ahead of it; smaller steps get closer.

## Seeing worked example 2
<!-- bite: c03ce653-e74d-4b3e-8789-2954e404eb14 -->

![Worked example 2: Euler steps of one year take the student stock from 8000 to 8500, 8875 and 9156; the exact curve rises more slowly towards the equilibrium of 10000.](images/ss-06a-we2-euler.svg)

## Worked example 3: where two balancing loops settle
<!-- bite: f106aa0d-e4dd-4009-aca5-fcd06ee81905 -->

**Formula.** At equilibrium the stock stops changing, so inflow $=$ outflow.

**What we know:** admissions now fall as the campus fills: admissions $= 4000(1 - S/12\,000)$ a year, with capacity 12 000. Graduations $= S/4$ a year. **What we want:** the equilibrium population, and the rate of change when $S = 5000$.

**Put in the values:** set $4000(1 - S/12\,000) = S/4$, so $4000 = S/3 + S/4 = 7S/12$, giving $S = \mathbf{6857}$ students. At $S = 5000$: admissions $= 2333.3$, graduations $= 1250$, so the stock grows at $\mathbf{1083}$ **a year**, towards 6857.

The crowding loop pulls the equilibrium well below capacity: the campus never fills.

## Seeing worked example 3
<!-- bite: 5aa2c5ae-ad6f-4fcd-9466-7d01f497bb45 -->

![Worked example 3: the admissions line falls as students crowd in, the graduations line rises with students; they cross at 6857 students, where the stock stops changing.](images/ss-06a-we3-equilibrium.svg)

## Worked example 4: a reinforcing loop
<!-- bite: df1520ec-1462-466f-86a0-4f45446d077a -->

**Formula.** A reinforcing loop with growth rate $r$: $\dfrac{dP}{dt} = rP$. Euler: $P_{\text{next}} = P(1 + r\Delta t)$. Doubling time $= \ln 2 / r$.

**What we know:** a town of $P_0 = 1000$ people, where more people mean more births, and births add people: $+$, $+$, no − links, so reinforcing. Net growth $r = 3\%$ a year. **What we want:** the population after 1, 2 and 3 years, and the doubling time.

**Put in the values:** $1000 \times 1.03 = \mathbf{1030}$, then $\mathbf{1060.9}$, then $\mathbf{1092.7}$. Doubling time $= 0.693/0.03 = \mathbf{23.1}$ **years** (the "rule of 70", $70/3 = 23.3$, is a quick check).

A reinforcing loop on its own grows without limit. In a real system a balancing loop, such as housing running out, eventually takes over.

## Seeing worked example 4
<!-- bite: 1ef1ffc3-581a-4750-80f3-644f0e071e27 -->

![Worked example 4: a reinforcing loop at 3 percent a year grows 1000 to 1030, 1060.9 and 1092.7 in three years, and doubles to 2000 after about 23.1 years.](images/ss-06a-we4-growth.svg)

## From a loop diagram to a model
<!-- bite: b8c83221-6f43-459d-8b4b-c4d70d33a071 -->

1. **Find the stocks:** the things that accumulate (students).
2. **Find the flows** that fill and drain each stock (admissions, graduations, dropouts).
3. **Write each flow as a rule** from the causal links (graduations $= S/\text{average stay}$).
4. **Write the balance** $dS/dt = \text{inflow} - \text{outflow}$ for each stock.
5. **Step it forward** with Euler's method on paper, or in a tool such as Vensim, Stella or AnyLogic.

## Your turn: a bigger intake
<!-- bite: 1fa658aa-b549-4133-9f3d-947d1db9f83b -->

Admissions rise to 3000 a year, and students now stay 5 years on average. Starting from 12 000 students, find the stock after one year (with $\Delta t = 1$) and the equilibrium.

<details><summary>Check</summary>

Year 1: $12\,000 + (3000 - 12\,000/5) = 12\,000 + 600 = 12\,600$. Equilibrium $3000 \times 5 = 15\,000$.

</details>

## Common pitfalls and limits
<!-- bite: 743f455f-cc1a-429e-a7ed-8e73eb253b15 -->

1. **Labelling a sign by the result rather than the direction.** A link is + if both move the same way, even if the effect is bad.
2. **Counting + links instead of − links.** The loop type depends on the number of − links: odd means balancing.
3. **Mixing stocks and flows.** "Students" is a stock; "students admitted per year" is a flow. Units are the check: flows carry "per year".
4. **Trusting big Euler steps.** One-year steps were 100 students ahead of the exact answer by year 3; shrink the step and compare.
5. **Using system dynamics for individuals.** It cannot tell you how long one student waits for a hostel room; that needs discrete-event simulation.

## Check your understanding
<!-- bite: be8ae257-2947-4bb1-b804-7fcedfcd9182 -->

Try each one before you open the answer.

1. <!-- q: mcq id="da2e12fe-9155-4bc6-8d9a-0c492c100a23" -->
   A loop has the signs +, −, +, −. What kind of loop is it?

   - [x] Reinforcing, because it has an even number of − links
   - [ ] Balancing, because it has − links in it
   - [ ] Balancing, because it has four links
   - [ ] Neither

   <details><summary>Answer</summary>

   Reinforcing: two − links is an even number, so the two reversals cancel and a change feeds itself.

   </details>

2. <!-- q: exact id="9e45388d-9178-481d-a7e4-e10df4e028a6" answer="570" -->
   A stock is 500, its inflow is 120 a year and its outflow is $S/10$ a year. With one Euler step of one year, what is the stock next year?

   <details><summary>Answer</summary>

   $500 + (120 - 50) = 570$.

   </details>

3. <!-- q: exact id="d8f31b28-5b8a-4777-a2d8-dc0e59c073b0" answer="540" -->
   A stock has an inflow of 90 a year and an outflow of $S/6$ a year. Where does it settle?

   <details><summary>Answer</summary>

   Where inflow equals outflow: $90 = S/6$, so $S = 540$.

   </details>

4. <!-- q: mcq id="a5fed7e0-9505-47e0-86cf-5122dc4c2d14" -->
   Which of these is a flow, not a stock?

   - [ ] The number of students enrolled
   - [ ] The money in a bank account
   - [x] The number of graduations per year
   - [ ] The water in a reservoir

   <details><summary>Answer</summary>

   Graduations per year: it is a rate, measured over time. The others can be counted at one instant.

   </details>

5. <!-- q: open id="787a09d7-d2f1-4383-b232-3f73551673e0" -->
   When would you choose system dynamics over discrete-event simulation?

   <details><summary>Answer</summary>

   When the question is about totals and long-run feedback, such as how a population or budget changes over years under a policy, rather than about individual entities waiting in queues. Discrete-event simulation suits the second kind.

   </details>

## Before moving on
<!-- bite: 381ab94e-8847-42fc-892c-338a17d73acd -->

You can draw a causal loop diagram, name each loop, write the stock-and-flow balance, and step it forward by hand. **Next:** [[systems-simulation/07-the-simulation-study-1|07 — The Simulation Study 1]]: the twelve steps of a study.

## Related
<!-- bite: b3feb2fb-1009-4f18-a4f8-55a859813c15 -->

- Previous: [[systems-simulation/06-types-and-components-of-simulation-models|06 — Types and Components of Simulation Models]].
- [[systems-simulation/05-modelling-2|05 — Modelling 2]]: the flow balance that every stock obeys.
- [[systems-simulation/45-simulating-continuous-systems|45 — Simulating Continuous Systems]]: continuous simulation, solved step by step.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 722a47b8-6561-4dbe-ac7d-d583a976816e -->

**Level:** Beginner to intermediate. **Covers:** what system dynamics is, stocks and flows, causal links and their signs, reinforcing and balancing loops, Euler steps, equilibria, and turning a loop diagram into a model.

**Where it sits:** optional lesson 06a, after [[systems-simulation/06-types-and-components-of-simulation-models|06]]; the main sequence continues at 07.

**Source:** SSG 418 study notes and the 2023/24 paper's question on a university's student population. Every number is asserted in `scripts/diagrams/systems_simulation_ssg418.py`, which also draws the pictures.
