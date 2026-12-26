---
id: cc24d758-e395-473e-89a8-e85bc69614b3
---

# Feasibility and the Business Case

**A good idea has to pass three questions before it gets any money: can it be built, does it pay, and will people live with it?**

## Before you start
<!-- bite: 715950e1-bffc-4b7b-bd30-3c1aed3e5d0a -->

- You know the project cycle, and what a feasibility study is: [[engineering-economics/36-capital-budgeting-2|Capital Budgeting 2]] and [[engineering-economics/37-projects-1|Projects 1]].
- You can find a present worth with a factor from the tables: [[engineering-economics/12-comparing-alternatives-2|Comparing Alternatives 2]].

**After this lesson you will be able to:**

1. Test the technical, financial and social feasibility of a project.
2. Find the weak spot of a project with a sum.
3. Write a business case of one page.
4. Say how a feasibility study differs from a business case.

## What feasibility is
<!-- bite: 88ee0242-f869-4fe8-be22-2ac6b919af04 -->

Tunde sells tomatoes in a big market in Lagos. By the third day a good part of them has gone soft. Tunde has a dream: a cold room with solar panels, where all the traders can rent space for their crates.

Everybody claps. But clapping isn't cement.

> **Feasibility is how likely it is that a project can be done, and is worth doing, with the money, people and time that there are. A feasibility study is the investigation that finds out.**

There are three main questions:

- **Technical**: can it be built and kept running?
- **Financial**: does it bring back more than it costs?
- **Social**: will the people around it accept it and gain from it?

Miss one, and the project falls. A machine that nobody can repair, a shop that loses money, a dump that the street blocks with tyres: three projects, three different missing legs.

## Think of it like this
<!-- bite: 15a6d29a-55fb-48f0-97d6-d1da0788af97 -->

It is like a pot on three stones. Three stones hold it well. Take one away, and it doesn't matter how strong the other two are: your soup is on the floor.

Where it stops matching: a stone is there or it isn't. Feasibility has shades, and a weak leg can often be mended. That is what the study is for.

## Terms used in a business case
<!-- bite: 12c7d602-97b6-4191-8a2f-423d09fece0e -->

1. **Stakeholder**: This is anybody who gains or loses by the project.
2. **Do-nothing option**: This is going on as today. It is always one of the choices.
3. **Occupancy**: This is the part of the space that is really rented.
4. **Break-even point**: This is the point at which the project just gets its money back.
5. **Assumption**: This is something that you believe but haven't proved.
6. **Sponsor**: This is the person who decides, or who gives the money.

## The first question: can it be built?
<!-- bite: 3d9804cf-6e66-4306-bd0f-287b3bcb0b7d -->

Ask these five:

1. **Size**: how big must it be?
2. **Technology**: does it already work somewhere like here, with our heat, dust and power?
3. **Inputs**: are the power, water, land and materials there every day?
4. **Skills**: who runs it, and who repairs it on a Sunday?
5. **Time and permits**: can it be ready in time, and is it allowed?

Two answers aren't good enough. "It works in Holland" says nothing about dust. And "we will find somebody" isn't the name of a technician.

## Worked example 1: how big, and how much sun?
<!-- bite: a161ed59-71bd-42b7-85a8-1f4dee3f0d7f -->

The traders want to store 240 crates. One stack holds 6 crates and needs 0.25 m² of floor. Only 60% of the floor can carry stacks, because people must walk.

**What we know:** 240 crates, 6 in a stack, 0.25 m², 0.6. **What we want:** floor $= ?$

$$\begin{aligned}
\text{floor} &= \dfrac{\text{crates}}{\text{crates in a stack}} \times \dfrac{\text{area of a stack}}{\text{part used}} &&\text{put the values in} \\
\text{floor} &= \dfrac{240}{6} \times \dfrac{0.25}{0.6} &&\text{divide the first pair} \\
\text{floor} &= 40 \times \dfrac{0.25}{0.6} &&\text{multiply on top} \\
\text{floor} &= \dfrac{10}{0.6} &&\text{divide} \\
\text{floor} &= \mathbf{16.7 \text{ m}^2}
\end{aligned}$$

The cooling needs 30 kWh a day. The sun gives 5 full hours a day, and a quarter is lost on the way.

**What we know:** 30 kWh a day, 5 h, 0.75. **What we want:** panels $= ?$

$$\begin{aligned}
\text{panels} &= \dfrac{\text{energy a day}}{\text{sun hours} \times \text{part left}} &&\text{put the values in} \\
\text{panels} &= \dfrac{30}{5 \times 0.75} &&\text{multiply below} \\
\text{panels} &= \dfrac{30}{3.75} &&\text{divide} \\
\text{panels} &= \mathbf{8 \text{ kW}}
\end{aligned}$$

A room of 17 m² and 8 kW of panels: such things exist, and the market's roof is big enough. **Technically feasible**, if Tunde also finds the person who repairs the compressor.

![A cold room of 16.7 square metres with stacks of crates and a path between them, and 8 kilowatts of panels on the roof.](images/ee-44-room.svg)

## The second question: does it pay?
<!-- bite: 675505e0-792a-4734-bf52-dbffec320142 -->

Here you use the tools that you already have: payback, present worth, rate of return. But the tools are the easy part. The hard part is the numbers that go in, and most of all one number: **how many people will really come?**

So a financial study does three things:

1. It works out the answer with the numbers that you believe.
2. It finds the **break-even point**: how bad may the weakest number get?
3. It asks if you would bet your own money on staying above it.

And it asks one more thing: is there cash at every moment? A project can be good over five years and still die in month four, because salaries are paid every month.

## Worked example 2: Tunde's sums
<!-- bite: aa393be4-b2d8-40b5-ac60-ce19468dd139 -->

The room costs ₦12,000,000. A crate pays ₦200 a day, 300 days a year. Tunde believes that 70% of the 240 places will be rented. Running it costs ₦5,600,000 a year. It lasts 5 years and is then worth nothing, and money costs 20%.

**What we know:** 240 places, 0.7, ₦200, 300 days, ₦5,600,000, $(P/A, 20\%, 5) = 2.9906$. **What we want:** money left each year $A = ?$, $NPV = ?$

$$\begin{aligned}
A &= \text{places} \times \text{occupancy} \times \text{fee} \times \text{days} - \text{running} &&\text{put the values in} \\
A &= 240 \times 0.7 \times 200 \times 300 - 5600000 &&\text{multiply the first two} \\
A &= 168 \times 200 \times 300 - 5600000 &&\text{multiply the next one} \\
A &= 33600 \times 300 - 5600000 &&\text{multiply} \\
A &= 10080000 - 5600000 &&\text{subtract} \\
A &= \mathbf{4480000}
\end{aligned}$$

$$\begin{aligned}
NPV &= A \times (P/A, 20\%, 5) - \text{cost} &&\text{put the values in} \\
NPV &= 4480000 \times 2.9906 - 12000000 &&\text{multiply} \\
NPV &= 13397888 - 12000000 &&\text{subtract} \\
NPV &= \mathbf{1397888}
\end{aligned}$$

About ₦1.4 million above zero. **Financially feasible.** Or is it?

## Worked example 3: where does it break?
<!-- bite: f17a3457-8fe1-4678-88bc-2ef8d08a5e5b -->

How empty may the room be before the project loses money?

**What we know:** cost ₦12,000,000, factor 2.9906, running ₦5,600,000. A full room brings $240 \times 200 \times 300 = 14400000$ naira a year. **What we want:** occupancy at which $NPV = 0$ $= ?$

$$\begin{aligned}
A &= \dfrac{\text{cost}}{(P/A, 20\%, 5)} &&\text{put the values in} \\
A &= \dfrac{12000000}{2.9906} &&\text{divide} \\
A &= 4012573
\end{aligned}$$

That much must be left each year. Add the running costs, and compare with a full room:

$$\begin{aligned}
\text{occupancy} &= \dfrac{A + \text{running}}{\text{income when full}} &&\text{put the values in} \\
\text{occupancy} &= \dfrac{4012573 + 5600000}{14400000} &&\text{add} \\
\text{occupancy} &= \dfrac{9612573}{14400000} &&\text{divide} \\
\text{occupancy} &= \mathbf{0.668}
\end{aligned}$$

Tunde believes in 70%, and the project dies below 67%. That is a very thin wall. If only half of the places are rented, the NPV is a loss of ₦7.2 million.

So the study has found the real question. It isn't "is a cold room a good idea?" It is **"who promises to rent?"** If 160 places are signed for before building starts, that is 67%, and the bank will sleep. And so will Tunde.

![NPV against occupancy. The line crosses zero at 67 percent. Tunde's guess of 70 percent is just above it, and 50 percent is a loss of 7.2 million naira.](images/ee-44-breakeven.svg)

## The third question: will people live with it?
<!-- bite: cbaf4eba-ea83-4b68-b784-a0cacc1f069f -->

List everybody who is touched by the project, and be honest in the last column:

| Who | Gains | Loses | What to do |
| :-- | :-- | :-- | :-- |
| Tomato traders | less waste | ₦200 a day for a crate | first week free, so that they see it |
| People who buy soft tomatoes cheaply for stew | nothing | their cheap tomatoes | hear them early |
| Porters | work with the crates | nothing | hire them for the room |
| The trader whose stall stands on the site | nothing | the place | a new stall, **before** building |
| Neighbours | jobs | noise at night | a quiet compressor |

Ask also:

- **Is it fair?** Who gains and who pays shouldn't always be two different groups.
- **Is it accepted?** Speak to the market leaders before you speak to the builder.
- **Is it safe and lawful?** Health, land, the environment.
- **Whom did we forget?** Usually the people who weren't at the meeting.

This isn't only kindness. A project that people don't want is slow, and late projects are expensive.

## Putting the three together
<!-- bite: ed953961-1149-4681-adf5-7ba3d968be68 -->

![Three gates in a row: technical, financial and social. An idea passes all three and gets money. An arrow leads back from each gate to a box called change the plan.](images/ee-44-gates.svg)

Treat them as **gates**, and not as marks to be added. A project with 10 for money and 0 for safety doesn't have an average of 5. It has a problem.

A gate has three answers:

1. **Yes**: go on.
2. **Not yet**: change the plan, and try again. Tunde could begin with half the room.
3. **No**: stop. A study that says "no" isn't a failure. It has just saved ₦12 million.

Start with the gate that is most likely to say no, and that is cheap to check. Why pay for drawings if the land isn't for sale?

## The business case
<!-- bite: e615847a-3745-463a-a584-2d2706163ac4 -->

> **A business case is the document that asks for a decision. It says why the project is worth its cost and risk, compared with the other choices.**

The feasibility study **finds out**. The business case **persuades**, with what the study found. The study is for the people who plan, and is long. The business case is for the sponsor, who has ten minutes.

On one page:

1. **The problem**, with a number. "Of every 100 crates, 30 are thrown away."
2. **The choices**: always with "do nothing", and at least one cheap one.
3. **Costs and benefits** of each.
4. **The three gates**: technical, financial, social.
5. **The risks**, and what you will do about each.
6. **What we ask for**: how much, from whom, by when.

Write number 6 first. Many business cases are beautiful, and nobody can tell what they want.

## Worked example 4: Tunde's page
<!-- bite: 821370e3-9985-4b43-a79c-ae18c2a09afc -->

**Problem.** Traders lose about ₦9,000,000 a year on soft tomatoes.

| | Do nothing | Ice boxes | Cold room |
| :-- | :-- | :-- | :-- |
| Cost at the start | ₦0 | ₦1,500,000 | ₦12,000,000 |
| Waste that it saves in a year | ₦0 | ₦1,800,000 | ₦6,300,000 |
| Technical | – | easy, but ice every day | proven; needs a technician |
| Social | people are angry already | no problem | one stall must move |

**Risk.** The room stays too empty. It needs 67% to live. **Answer:** we begin to build only when 160 places are signed for.

**We ask** the cooperative for ₦12,000,000 by 1 March, paid out after the 160 signatures.

How much of the waste would the room save? ₦6,300,000 of ₦9,000,000 is 70%. For the traders that is the number that counts, and it stands in the first half of the page.

## Common pitfalls
<!-- bite: d7ad20d9-adb0-49d4-b5a1-10dfbd91ef79 -->

1. **Starting with the answer.** "Prove that we need a cold room" isn't a study.
2. **Leaving out "do nothing".** It is the choice that you must beat.
3. **One hopeful number.** Always show the break-even point.
4. **Asking people after the building has begun.**
5. **Adding the three gates into one mark.**
6. **Hiding the assumptions.** Write them down, with who will check them.

## Check your understanding
<!-- bite: 694d0ac5-ad3f-4a77-ba63-6962a11bec8c -->

1. <!-- q: mcq id="57ab4d1b" -->
   A hospital can pay for a scanner, and patients want it. But the power fails every day, and there is no generator. Which kind of feasibility is missing?

   - [x] Technical
   - [ ] Financial
   - [ ] Social

   <details><summary>Answer</summary>

   Technical. Its input, steady power, isn't there.

   </details>

2. <!-- q: mcq id="dc415cfd" -->
   What is the difference between a feasibility study and a business case?

   - [ ] There is none
   - [x] The study finds out if it can and should be done; the business case asks somebody to decide
   - [ ] The business case comes first and is longer

   <details><summary>Answer</summary>

   The study investigates. The business case uses what it found to ask for a decision.

   </details>

3. <!-- q: gap id="ec43b6a4" answers="nothing" -->
   Every business case compares the project with the choice to do ___.

   <details><summary>Answer</summary>

   Nothing.

   </details>

4. <!-- q: mcq id="8e005805" -->
   A bridge scores 9 of 10 for money and 9 for the technical side, but a village would be cut off from its farms. What should happen?

   - [ ] Build it: the average is high
   - [x] Change the plan, for example with a crossing for the village, and look again
   - [ ] Forget the bridge for ever

   <details><summary>Answer</summary>

   Change the plan. The three are gates, so two good ones don't pay for a closed one. But "not yet" isn't "never".

   </details>

5. <!-- q: open id="9e535c1b" -->
   A friend wants to open a laundry near a hostel. Give one question for each of the three kinds of feasibility, and say which one you would check first.

   <details><summary>Answer</summary>

   Technical: is there enough water every day? Financial: how many loads a week does it need to break even? Social: do the hostel and the women who wash there now accept it? I would check the water first, because it is cheap to find out, and without it nothing else matters. Another order is fine with a reason.

   </details>

## Check your understanding: worked problems
<!-- bite: 9b2cb564-d95b-4e93-93ef-952f9eccad4a -->

1. <!-- q: exact id="aa567e26" answer="2.5" -->
   A borehole costs ₦2,000,000 and leaves ₦800,000 a year after its running costs. What is its payback period in years?

   <details><summary>Answer</summary>

   **What we know:** cost ₦2,000,000, ₦800,000 a year. **What we want:** payback $= ?$

   $$\begin{aligned}
   \text{payback} &= \dfrac{\text{cost}}{\text{money left a year}} &&\text{put the values in} \\
   \text{payback} &= \dfrac{2000000}{800000} &&\text{divide} \\
   \text{payback} &= \mathbf{2.5 \text{ years}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="42a494d7" answer="0.6" -->
   A parking place would take ₦5,000,000 a year if it were always full. Running it and paying back the loan cost ₦3,000,000 a year. What occupancy does it need to break even?

   <details><summary>Answer</summary>

   **What we know:** ₦5,000,000 when full, ₦3,000,000 of costs. **What we want:** occupancy $= ?$

   $$\begin{aligned}
   \text{occupancy} &= \dfrac{\text{costs a year}}{\text{income when full}} &&\text{put the values in} \\
   \text{occupancy} &= \dfrac{3000000}{5000000} &&\text{divide} \\
   \text{occupancy} &= \mathbf{0.6}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="bcab8a26" answer="4" -->
   A pump station needs 12 kWh a day. The sun gives 5 hours a day, and 60% of the energy arrives. How many kW of panels does it need?

   <details><summary>Answer</summary>

   **What we know:** 12 kWh, 5 h, 0.6. **What we want:** panels $= ?$

   $$\begin{aligned}
   \text{panels} &= \dfrac{\text{energy a day}}{\text{sun hours} \times \text{part left}} &&\text{put the values in} \\
   \text{panels} &= \dfrac{12}{5 \times 0.6} &&\text{multiply below} \\
   \text{panels} &= \dfrac{12}{3} &&\text{divide} \\
   \text{panels} &= \mathbf{4 \text{ kW}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: c065bf79-bd3c-4e73-8d3c-7be95a4b683a -->

1. <!-- card: id="70ca05ee" --> Name the three main kinds of feasibility, each with its question.

   <details><summary>Answer</summary>

   Technical: can it be built and kept running? Financial: does it bring back more than it costs? Social: will people accept it and gain from it?

   </details>

2. <!-- card: id="9a433a3c" --> What does a business case do that a feasibility study doesn't?

   <details><summary>Answer</summary>

   It asks a sponsor for a decision, and compares the project with the other choices.

   </details>

3. <!-- card: id="bc7faf6f" --> Which six things stand on a one-page business case?

   <details><summary>Answer</summary>

   The problem, the choices, costs and benefits, the three gates, the risks, and what is asked for.

   </details>

4. <!-- card: id="205a4edd" --> Why are the three kinds of feasibility gates and not marks to add?

   <details><summary>Answer</summary>

   Because a high mark in one can't pay for a fail in another.

   </details>

## Practice — independent task
<!-- bite: 6cf529bf-4d7d-4d03-b595-4039bd440dcb -->

Choose something that your street, school or church really talks about: a borehole, a bus, a printing shop.

1. Ask three technical questions, and find one real answer.
2. Guess the cost and the income, and work out the break-even point.
3. Make the table of who gains and who loses, with at least four rows. Talk to one of them.
4. Write the business case on one page.

**Done when:** a friend who has read only that page can say what you ask for, what it costs, and what could go wrong.

## Before moving on
<!-- bite: ae329655-6a09-4be0-889f-8845cf05c258 -->

You are done when you can, with the lesson closed:

- [ ] Name the three gates, and ask two questions for each.
- [ ] Find a break-even occupancy.
- [ ] Say how a study differs from a business case.
- [ ] List the six parts of a one-page case.

That is the last lesson of this subject, and in a way it uses all the others. **Next:** the [[engineering-economics/geg-501-question-bank|question bank]] has past exam questions, each with the lesson that teaches it. Pick three and try them without looking back.

## Related
<!-- bite: ac5f7e71-05e5-4205-9b36-89ae7fe8b8bf -->

- [[engineering-economics/27-break-even-analysis-2|Break-Even Analysis 2]]: more on the point where the loss ends
- [[engineering-economics/25-sensitivity-analysis|Sensitivity Analysis]]: finding which number matters most
- [[engineering-economics/38-projects-2|Projects 2]]: the charter and the contracts, after the "yes"

## About this lesson
<!-- bite: ec4698c2-ce04-457b-89cc-3ccd56c9acc0 -->

**Level:** Beginner to intermediate. **Covers:** technical, financial and social feasibility, break-even occupancy, the three gates, and the one-page business case. Written for BUS 430 and GET 501 in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] course guide. Tunde's market and its numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/feasibility.py`.
