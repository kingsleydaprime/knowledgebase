---
id: 3442c883-36f6-4260-ad62-1e0b6afbf01d
---

# Systems of Systems and Agile Systems Engineering

**Some systems are made of other whole systems, each with its own owner, and no single person can order them all around.**

## Before you start
<!-- bite: 48394e90-3320-4874-ab96-024373f29f9b -->

- You know that a whole can do things that none of its parts can do: [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]].
- You know what an interface is, and why it needs a written agreement: [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]].
- You know the V-model, and that it doesn't fight with agile: [[systems-engineering/06-the-lifecycle-and-the-v-model|The Lifecycle and the V-Model]].

**What you will be able to do after this lesson:**

1. Tell a system of systems from one big system.
2. Count the connections between systems, with and without a shared standard.
3. Say what an enterprise is, and what must change together inside one.
4. Explain one agile cycle, and estimate how many cycles a job needs.
5. Say when short cycles fit, and when they don't.

## What a system of systems is
<!-- bite: 5dc4757c-6901-4fa8-ba66-1b8c8f4f495d -->

The bus card works well, so now the train company and the ferry company want to accept it too. Each company has its own boss, its own computers and its own money. Together, they'd give you one card for the whole city. But who is in charge?

> **A system of systems is a set of systems that each work on their own and are managed by their own owners, and that together do something none of them could do alone.**

It sounds like someone stammering, I know. Take it in three pieces. **Each works on its own:** if the ferries stop today, the buses still run. **Managed by their own owners:** the bus company can't sack the ferry captain. **Together do something new:** one card, one journey, by bus and ferry and train.

## Think of it like this
<!-- bite: 6f0069b8-3875-41d2-8656-5a6ed97bcc60 -->

You are planning a big party. There's a caterer, a DJ, a canopy company and a photographer. Each is a full business that was working before your party, and will be working after it. You don't own them. You can't tell the caterer how to fry chicken.

What *can* you do? You agree on the joins. The canopy must be up by 8 a.m., because the caterer arrives at 9. The DJ must stop for the speeches. If those agreements hold, you get something that none of them sells: a party.

**Where the picture stops working:** a party ends tonight. A system of systems goes on for years, and its members change, leave and join while it's running.

## The city that moves
<!-- bite: 4de6f7ae-576a-4030-936d-0c7bee77f500 -->

![Four systems, each in its own box with its own owner: buses, trains, ferries and the bank. All four join one shared card agreement in the middle](images/se-sos.svg)

Four systems share the card: the buses, the trains, the ferries, and the bank that holds the money. Take any one away, and the other three go on with their own work. But the thing the passenger loves, one tap from home to office, exists only when they work together.

That new thing is **emergence**: something the whole does, which none of the parts does. It is why anybody builds a system of systems at all.

## Is it one, or just a big system?
<!-- bite: 47e396da-ebf0-4a20-ad6f-afd488581621 -->

An aeroplane has millions of parts, but it is one system. How can you tell? Look for these five signs:

1. **Each part can work alone.** An aeroplane's wing can't fly by itself. A ferry company can.
2. **Each part has its own management.** Nobody above them can simply give orders.
3. **It grows bit by bit.** It is never finished. Members join and leave.
4. **The whole does something new.**
5. **The parts are usually spread out**, and they mostly swap information, not metal.

The first two are the strongest. **If the parts can work alone and are run by different owners, it's a system of systems.** If not, it's a system, however big it is.

## Who is in charge?
<!-- bite: b572e5fb-0dc7-498c-a6aa-a04659bc88da -->

It isn't always "nobody". There are four common kinds, from the most control to the least:

1. **Directed:** One body runs the whole thing on purpose, and the members follow it while they're part of it. *The city's transport office pays for all of it.*
2. **Acknowledged:** There is a shared goal and a named manager, but each member keeps its own boss and its own money. *The transport office asks, and the companies agree.*
3. **Collaborative:** The members choose to work together, with no central boss. *The companies meet every month and settle things themselves.*
4. **Virtual:** There's no central boss, and not even an agreed goal. It just grew. *Kekes, bikes and buses that happen to meet at one junction.*

The less control you have, the more everything depends on the next thing: the agreements at the joins.

## Agree on the joins
<!-- bite: 5cf195ec-d93f-4ddb-bd0a-86c287d805b9 -->

You can't change the ferry company's computers. You *can* agree on what crosses between you. So the engineer of a system of systems works mostly on **standards**: written agreements about the joins that everyone follows.

For the card: how the money is written (in kobo), how a card number looks, how fast an answer must come, and who pays when something goes wrong. **Inside** its own fence, each company does as it likes.

And there are two ways to connect. Each company can make a private agreement with **every other** company. Or they can all join **one shared standard**. How much does it matter? Let's count.

## Counting the connections
<!-- bite: 3b34808e-53c1-4469-8872-33a3bf001aeb -->

Say there are $n$ systems. If each one connects to every other one, then each has $n - 1$ connections. That counts every connection twice, once from each end, so divide by 2:

$$C = \frac{n(n - 1)}{2}$$

$C$ is the number of private agreements. With one shared standard in the middle, each system needs only one connection, so there are just $n$.

![Left: five dots, each joined to every other, 10 lines. Right: five dots, each joined to one middle point, 5 lines](images/se-links.svg)

## Worked example 1: four systems
<!-- bite: 973a28a7-15ec-43bc-a2d5-78c00b88209e -->

The buses, the trains, the ferries and the bank each connect to every other one. How many agreements is that?

$$\begin{aligned}
C &= \frac{n(n - 1)}{2} &&\text{put in } n = 4 \\
&= \frac{4 \times 3}{2} &&\text{multiply} \\
&= \frac{12}{2} &&\text{divide} \\
&= \mathbf{6}
\end{aligned}$$

Check by naming them: bus–train, bus–ferry, bus–bank, train–ferry, train–bank, ferry–bank. That's six ✓. With a shared standard, it is only **4**. For four systems, there's not much in it.

![Four dots with six lines between them, and beside them four dots with four lines to one middle point](images/se-links-4.svg)

## Worked example 2: ten systems
<!-- bite: 39e70c35-faeb-47db-a0bf-7562c062e5eb -->

The idea spreads. Taxis, a parking company, two more banks, a school and a stadium join in, so there are 10.

$$\begin{aligned}
C &= \frac{n(n - 1)}{2} &&\text{put in } n = 10 \\
&= \frac{10 \times 9}{2} &&\text{multiply} \\
&= \frac{90}{2} &&\text{divide} \\
&= \mathbf{45}
\end{aligned}$$

Forty-five agreements, against **10** with a shared standard. The number of systems went up 2.5 times, and the agreements went up 7.5 times.

![Two lines on a graph. Private agreements bend upwards, reaching 45 at 10 systems. The shared standard rises slowly to 10](images/se-links-graph.svg)

## Worked example 3: one more member
<!-- bite: b63408e4-f798-4d3f-b0ff-fc7771a846db -->

An eleventh system wants to join the ten. How many **new** agreements does that take?

$$\begin{aligned}
\text{new} &= \frac{11 \times 10}{2} - \frac{10 \times 9}{2} &&\text{work out each one} \\
&= 55 - 45 &&\text{subtract} \\
&= \mathbf{10}
\end{aligned}$$

That makes sense: the newcomer must agree with each of the ten. With a shared standard, it takes **1**. So a good standard makes joining easy, and that's how a system of systems grows.

![The newcomer drawn with 10 lines to the others, and beside it the newcomer with one line to the shared standard](images/se-newcomer.svg)

## What goes wrong
<!-- bite: 550388d7-1227-477d-b1e9-7e9470597786 -->

1. **One member changes without telling the others.** The ferry company updates its computers on Sunday night. On Monday, nobody's card works on the buses. *Cure: agree how much notice a change needs, and keep the old way working for a while.*
2. **Their goals pull apart.** The bank earns more when each tap costs more, and the bus company loses. *Cure: make sure that every member gains something by staying.*
3. **Trouble spreads.** The bank's computer slows down, the readers wait for it, and the queues block the road. *Cure: each system must be able to go on alone for a while.*
4. **Nobody tests the whole.** Each one tested its own part. *Cure: agree on a shared test, with everyone's real system in it.*

Notice that no part is broken in any of these. The failure lives between the owners.

## An enterprise
<!-- bite: dd158f00-208b-46ad-8bdf-5b1c9ecf5b55 -->

Now go inside one of those owners. The bus company isn't only buses. It is drivers, mechanics, ticket agents, rules, money, records and computers, all working for one purpose.

> **An enterprise is one or more organisations that share a mission, together with the people, processes, information and technology they use to carry it out.**

A **mission** is what the organisation is for. A **process** is the agreed steps for doing something, such as what a driver does when a reader dies. **Enterprise systems engineering** treats all of this as one system, and designs it on purpose.

A university is an enterprise. So is a hospital, and so is a government's tax service.

## Four things that must change together
<!-- bite: 82af4f97-7e5d-4fe2-93ef-1bdf902d6866 -->

Suppose the bus company stops taking cash. It buys 2,000 readers and says, "Done!" But look at all four parts:

![Four boxes round one mission: people, process, information and technology, each joined to the others](images/se-enterprise.svg)

- **Technology:** the readers. Everybody remembers these.
- **People:** the conductors who took the cash. What is their job now? Who trains them?
- **Process:** what does a driver do when a passenger has an empty card?
- **Information:** who can see the records, and how long are they kept?

Many expensive computer systems have failed because only the technology changed.

## Agile systems engineering
<!-- bite: b49a5323-38ab-4b50-826a-1fe2d7fc5aa8 -->

You can't plan all of this perfectly for three years, and then build it. The city changes, the companies change their minds, and people use the card in ways you never expected. So work in short rounds, and learn as you go.

> **Agile systems engineering is a way of building a system in short cycles, in which each cycle delivers something that works, shows it to the people who need it, and uses what was learned to plan the next one.**

**Agile** just means quick to change direction, like a good footballer. It doesn't mean "no plan". It means many small plans, each one better than the last.

Imagine two teams. One works for a year and then shows you the card. The other shows you something small every two weeks. If both misunderstood you, the first team finds out after a year, and the second after two weeks.

## One cycle
<!-- bite: fc272929-fbbe-41ab-a7e6-9c477e290743 -->

![A loop of four steps: choose, build, show, learn, and back to choose. Each trip round takes two weeks](images/se-cycle.svg)

1. **Choose.** All the wanted work sits in one list, with the most useful at the top. That list is called the **backlog**. Take from the top only what fits in one cycle.
2. **Build.** Make it, join it to the rest and test it. "Almost finished" doesn't count.
3. **Show.** Put it in front of real passengers and drivers, on one real bus.
4. **Learn.** What surprised you? Change the list, and go round again.

In software, one cycle is often called a **sprint**, and it is usually one to four weeks long. The working piece you add each time is called an **increment**.

## Worked example 4: how many cycles?
<!-- bite: e9b50dad-4687-476d-afa4-ff1051b8ee97 -->

The team gives each piece of work a size in points. The backlog holds 60 points. The team finishes 12 points in each 2-week cycle. How long will it take?

$$\begin{aligned}
\text{cycles} &= \frac{\text{points left}}{\text{points in each cycle}} &&\text{put the values in} \\
&= \frac{60}{12} &&\text{divide} \\
&= \mathbf{5}
\end{aligned}$$

That's $5 \times 2 = \mathbf{10}$ **weeks**. But then real life arrives. In the first two cycles, the team finishes only 9 points each time. So $60 - 18 = 42$ points are left, and the team's true speed is 9:

$$\begin{aligned}
\text{cycles} &= \frac{42}{9} &&\text{divide} \\
&= 4.67 &&\text{round up to a whole cycle} \\
&= \mathbf{5}
\end{aligned}$$

Two cycles are done and five more are needed: 7 cycles, or **14 weeks**. It is bad news, but you got it in week 4, while there was still time to drop something less useful.

![Points left after each cycle. The plan falls from 60 to 0 in 5 cycles. The real line falls more slowly and reaches 0 in the 7th](images/se-burndown.svg)

## When short cycles fit
<!-- bite: c1866ebd-c7cb-4596-a737-e9a92f270b1a -->

Short cycles work when it's **cheap to be wrong**. You can change a screen's colour this week and change it back next week. You can't build a bridge, ask people how it feels, and then move it.

So most big systems mix the two:

- **Fix early what is hard to change:** the shape of the card, the hole in the bus wall, the shared standard, the safety rules.
- **Leave open what is easy to change:** the screens, the reports, the messages.
- **Go fast inside, and stay steady at the joins.** Each company can change its own software every two weeks, as long as the agreed standard stays still.
- **Try hardware cheaply first.** Make a cardboard reader or a 3D-printed one, before you order 2,000.

Agile doesn't cancel the V-model either. Each cycle is a small V: say what you need, build it, and check it.

## Common pitfalls and traps
<!-- bite: 1c12e9b3-03f2-4dde-b643-b1b36f86c59f -->

1. **Calling every big system a system of systems.** Size isn't the test. Ask: can the parts work alone, and do they have different owners?
2. **Trying to give orders** in a system of systems. You can only agree, so work on the standard.
3. **Forgetting to divide by 2** when you count connections.
4. **Buying technology and calling it an enterprise change.** People, process and information must move too.
5. **"We're agile, so we don't plan or write anything down."** The joins and the safety rules still need writing down.
6. **Counting half-finished work** as finished.

## Check your understanding
<!-- bite: 71d9b01f-53fc-4e0a-9d30-cccdd9f2f8b7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="885091e8" -->
   Which of these is a system of systems?

   - [ ] A lorry with 10,000 parts
   - [x] The police, the fire service and the hospitals answering one emergency number together
   - [ ] A very large power station run by one company
   - [ ] A laptop

   <details><summary>Answer</summary>

   The emergency number. Each service works on its own and has its own managers, and together they do something new. The others are single systems, however big.

   </details>

2. <!-- q: mcq id="e9b3dd77" -->
   Five hospitals choose to share patient records. They have no central boss, but they meet every month to agree on the rules. Which kind of system of systems is it?

   - [ ] Directed
   - [ ] Acknowledged
   - [x] Collaborative
   - [ ] Virtual

   <details><summary>Answer</summary>

   Collaborative: the members work together by choice, with no central boss. In a virtual one, there wouldn't even be an agreed goal.

   </details>

3. <!-- q: gap id="b5c74771" answers="backlog;increment" -->
   In agile work, the ordered list of everything still wanted is called the ___. The working piece that one cycle adds is called an ___.

   <details><summary>Answer</summary>

   The backlog is the list. The increment is the working piece added in a cycle.

   </details>

4. <!-- q: mcq id="21f7b3f0" -->
   A team is designing a new dam and a phone app that shows its water level. Which part suits two-week cycles with real users?

   - [ ] The concrete wall
   - [x] The phone app
   - [ ] Both, equally
   - [ ] Neither

   <details><summary>Answer</summary>

   The app. It is cheap to change, and users can try it early. A concrete wall must be right the first time.

   </details>

5. <!-- q: open id="ec973561" -->
   A hospital buys a new computer system for its records. After six months, the nurses still write on paper. Use the four parts of an enterprise to say what may have been forgotten.

   <details><summary>Answer</summary>

   Only the technology changed. People: maybe nobody trained the nurses, or asked them what they needed. Process: maybe the steps for admitting a patient still use the paper form. Information: maybe the old records were never moved, so the new system looks empty.

   </details>

6. <!-- q: open id="1f928fa4" -->
   In a system of systems, why does the engineer work mostly on the standards, and not on the systems themselves?

   <details><summary>Answer</summary>

   Each system has its own owner, so the engineer can't order changes inside it. What everyone can agree on is what crosses between them. If those agreements hold, each owner can change the inside freely, and the whole still works.

   </details>

## Check your understanding: worked problems
<!-- bite: 82369b0a-bdb9-4db2-8145-93dcb0caed97 -->

1. <!-- q: exact id="23b50fb5" answer="15" -->
   Six universities want to share library books. Each one makes a private agreement with every other one. How many agreements is that?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   C &= \frac{n(n - 1)}{2} &&\text{put in } n = 6 \\
   &= \frac{6 \times 5}{2} &&\text{multiply, then divide} \\
   &= \mathbf{15}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="f388cdda" answer="54" -->
   Twelve banks are each connected to every other one. They move to one shared standard, so that each has just one connection. How many **fewer** connections are there?

   <details><summary>Answer</summary>

   Before: $\dfrac{12 \times 11}{2} = 66$. After: 12. So there are $66 - 12 = \mathbf{54}$ fewer.

   </details>

3. <!-- q: exact id="6f9c8ae7" answer="12" accept="12 weeks" -->
   A team has 50 points of work left, and finishes 14 points in each 3-week cycle. In how many weeks will it be done, counting whole cycles?

   <details><summary>Answer</summary>

   $\dfrac{50}{14} = 3.57$, so it needs 4 whole cycles. That is $4 \times 3 = \mathbf{12}$ weeks.

   </details>

4. <!-- q: sketch id="2e6e1379" -->
   Draw one agile cycle as a loop, with its four steps in order.

   <details><summary>Answer</summary>

   ![A loop of four steps: choose, build, show, learn, and back to choose](images/se-cycle.svg)

   **What to check:**

   - The order is choose, build, show, learn.
   - An arrow goes from learn back to choose, so it's a loop and not a line.

   </details>

## Flashcards
<!-- bite: 8acc06ac-d0c5-439b-836f-8780631c2839 -->

1. <!-- card: id="e6811cbc" --> What is a system of systems?

   <details><summary>Answer</summary>

   Systems that each work on their own and have their own owners, and that together do something none could do alone.

   </details>

2. <!-- card: id="fe112f56" --> Name the four kinds of system of systems, from most control to least.

   <details><summary>Answer</summary>

   Directed, acknowledged, collaborative, virtual.

   </details>

3. <!-- card: id="4f8c5c92" --> How many connections join $n$ systems, if each connects to every other one?

   <details><summary>Answer</summary>

   $\dfrac{n(n - 1)}{2}$. With one shared standard, it is only $n$.

   </details>

4. <!-- card: id="730b1ac9" --> What four parts of an enterprise must change together?

   <details><summary>Answer</summary>

   People, process, information and technology.

   </details>

5. <!-- card: id="c0559c26" --> What are the four steps of an agile cycle?

   <details><summary>Answer</summary>

   Choose, build, show, learn.

   </details>

## Before moving on
<!-- bite: 738d5949-f41f-4171-9f6d-0182cef8b985 -->

You are done when you can, with the lesson closed:

- [ ] Give the two strongest signs of a system of systems, with an example.
- [ ] Show that 10 systems need 45 private agreements, but only 10 with a shared standard.
- [ ] Explain why buying readers isn't enough to change a bus company.
- [ ] Draw one agile cycle, and say what the backlog is.

You now have the whole toolkit, from the first vague need to a city full of systems that work together. **Next:** use all of it at once, against the clock, in the mock exams of [[unilag-ccmas-systems-engineering/100l/lag-ssg-152-introduction-to-systems-engineering|Introduction to Systems Engineering]].

## Related
<!-- bite: a8b8adb8-243a-4d7c-ae1e-fd1ebcede0a0 -->

- [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]]
- [[systems-engineering/06-the-lifecycle-and-the-v-model|The Lifecycle and the V-Model]]
- [[software-engineering/02-the-software-development-lifecycle|The Software Development Lifecycle]]

## About this lesson
<!-- bite: 03271d68-f77e-4078-bf0c-4d9e69eb571b -->

**Level:** Foundation. **Covers:** the signs and the four kinds of system of systems, counting connections, enterprises, the agile cycle, estimating cycles, and mixing agile with fixed hardware. The city and its numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/systems_engineering_100.py`.
